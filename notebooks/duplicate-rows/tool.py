"""CSV 重複列與指定鍵值重複組檢查工具。優先回報重複位置而不默默刪列，純標準庫離線運算。"""
import csv
import io


def inspect_duplicate_rows(
    text,
    key_columns=None,
    delimiter=",",
    trim_whitespace=False,
    case_insensitive=False,
    empty_key_policy="ignore",
):
    """檢查 CSV 整列或指定欄位組合的重複情形，保留原始出現順序與實體行號。"""
    if not isinstance(text, str):
        raise ValueError("CSV 輸入必須為文字字串")
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in "\r\n\0":
        raise ValueError("分隔符號必須為單一非換行字元")
    if not isinstance(trim_whitespace, bool) or not isinstance(case_insensitive, bool):
        raise ValueError("正規化選項必須為布林值")
    if empty_key_policy not in {"ignore", "flag_error", "group"}:
        raise ValueError("empty_key_policy 必須為 ignore、flag_error 或 group")
    if key_columns is not None:
        if not isinstance(key_columns, (list, tuple)) or not key_columns:
            raise ValueError("key_columns 若指定則必須為非空欄位清單")
        if any(not isinstance(c, str) or not c.strip() for c in key_columns):
            raise ValueError("key_columns 內不可含空白欄位名稱")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("CSV 輸入超過 5 MiB 上限")

    issues = []
    issue_count = 0
    blank_line_count = 0
    skipped_empty_key_count = 0
    records = 0
    width = None
    headers = []
    key_indices = []
    previous_end = 0
    groups = {}
    group_order = []

    def add_issue(kind, record, start, end, detail=""):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({
                "kind": kind,
                "record": record,
                "physical_start": start,
                "physical_end": end,
                "detail": detail,
            })

    def normalize_cell(val):
        out = val.strip() if trim_whitespace else val
        if case_insensitive:
            out = out.casefold()
        return out

    reader = csv.reader(
        io.StringIO(text.lstrip("\ufeff"), newline=""),
        delimiter=delimiter,
        strict=True,
    )
    try:
        for row in reader:
            start = previous_end + 1
            previous_end = reader.line_num
            if not row:
                blank_line_count += 1
                continue
            records += 1
            if width is None:
                width = len(row)
                headers = [col.strip() for col in row]
                if any(not h for h in headers):
                    add_issue("empty_header", records, start, reader.line_num, "標頭含空白名稱")
                if len(set(headers)) != len(headers):
                    add_issue("duplicate_header", records, start, reader.line_num, "標頭名稱重複")
                if key_columns is None:
                    key_indices = list(range(width))
                else:
                    target_names = [c.strip() for c in key_columns]
                    missing = [c for c in target_names if c not in headers]
                    if missing:
                        add_issue("missing_key_column", records, start, reader.line_num, ", ".join(missing))
                    else:
                        key_indices = [headers.index(c) for c in target_names]
                continue

            if len(row) != width:
                add_issue("column_count", records, start, reader.line_num, f"預期 {width} 欄，實際 {len(row)} 欄")
                continue
            if not key_indices:
                continue

            raw_key_values = [row[idx] for idx in key_indices]
            if all(v.strip() == "" for v in raw_key_values):
                if empty_key_policy == "ignore":
                    skipped_empty_key_count += 1
                    continue
                if empty_key_policy == "flag_error":
                    add_issue("empty_key", records, start, reader.line_num, "比對鍵值全為空白")
                    continue

            norm_key = tuple(normalize_cell(v) for v in raw_key_values)
            if norm_key not in groups:
                groups[norm_key] = {
                    "key_preview": list(raw_key_values),
                    "entries": [],
                }
                group_order.append(norm_key)
            groups[norm_key]["entries"].append((records, start))
    except csv.Error:
        add_issue("csv_syntax", records + 1, previous_end + 1, reader.line_num, "CSV 引號或語法錯誤")

    if width is None:
        add_issue("empty_file", 0, 0, reader.line_num, "檔案無任何資料列")

    duplicate_groups = []
    duplicate_group_count = 0
    duplicate_row_count = 0
    for k in group_order:
        entries = groups[k]["entries"]
        if len(entries) > 1:
            duplicate_group_count += 1
            duplicate_row_count += len(entries) - 1
            if len(duplicate_groups) < 100:
                duplicate_groups.append({
                    "key_preview": groups[k]["key_preview"],
                    "occurrences": len(entries),
                    "first_record": entries[0][0],
                    "first_physical_line": entries[0][1],
                    "duplicate_records": [e[0] for e in entries[1:]],
                    "duplicate_physical_lines": [e[1] for e in entries[1:]],
                })

    active_keys = headers if key_columns is None else [c.strip() for c in key_columns]
    return {
        "valid": issue_count == 0 and duplicate_row_count == 0,
        "mode": "full_row" if key_columns is None else "key_columns",
        "key_columns": active_keys,
        "normalization": {
            "trim_whitespace": trim_whitespace,
            "case_insensitive": case_insensitive,
            "empty_key_policy": empty_key_policy,
        },
        "data_records": max(records - 1, 0),
        "unique_group_count": len(group_order),
        "duplicate_group_count": duplicate_group_count,
        "duplicate_row_count": duplicate_row_count,
        "skipped_empty_key_count": skipped_empty_key_count,
        "duplicate_groups": duplicate_groups,
        "issue_count": issue_count,
        "issues": issues,
        "blank_line_count": blank_line_count,
        "report_truncated": duplicate_group_count > 100 or issue_count > 100,
        "note": "僅報告重複群組與列號供人工核對，不會自動刪除任何資料列",
    }
