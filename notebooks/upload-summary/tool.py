"""使用者上傳 CSV 分組彙總與可重讀標準 CSV 匯出工具。文字 ID 不轉數值，金額採 Decimal 精確計算。"""
import csv
import io
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def summarize_and_export_csv(
    text,
    group_column="分類",
    amount_column="金額",
    id_column=None,
    delimiter=",",
):
    """對 CSV 依指定欄位分組精確加總，保留原始文字鍵值並產生可再次由 csv.reader 無損重讀之匯出內容。"""
    if not isinstance(text, str):
        raise ValueError("CSV 輸入必須為文字字串")
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in "\r\n\0":
        raise ValueError("分隔符號必須為單一非換行字元")
    if not isinstance(group_column, str) or not group_column.strip():
        raise ValueError("group_column 不可為空白")
    if not isinstance(amount_column, str) or not amount_column.strip():
        raise ValueError("amount_column 不可為空白")
    if id_column is not None and (not isinstance(id_column, str) or not id_column.strip()):
        raise ValueError("id_column 若指定則不可為空白")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("CSV 輸入超過 5 MiB 上限")

    g_col = group_column.strip()
    a_col = amount_column.strip()
    i_col = id_column.strip() if id_column else None

    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), delimiter=delimiter, strict=True)
    headers = None
    g_idx = a_idx = i_idx = None
    groups = {}
    group_order = []
    issues = []
    issue_count = 0
    empty_group_rows = 0
    valid_rows = 0
    previous_end = 0

    def add_issue(kind, line_no, detail):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({"kind": kind, "physical_line": line_no, "detail": detail})

    try:
        for row in reader:
            start = previous_end + 1
            previous_end = reader.line_num
            if not row:
                continue
            if headers is None:
                headers = [h.strip() for h in row]
                for needed, label in ((g_col, "group_column"), (a_col, "amount_column")):
                    if needed not in headers:
                        raise ValueError(f"找不到指定欄位 {label}：'{needed}'")
                g_idx = headers.index(g_col)
                a_idx = headers.index(a_col)
                if i_col:
                    if i_col not in headers:
                        raise ValueError(f"找不到指定欄位 id_column：'{i_col}'")
                    i_idx = headers.index(i_col)
                continue

            if len(row) != len(headers):
                add_issue("column_count", start, f"預期 {len(headers)} 欄，實際 {len(row)} 欄")
                continue

            raw_group = row[g_idx].strip()
            if raw_group == "":
                empty_group_rows += 1
                group_key = "（未填寫）"
            else:
                group_key = raw_group

            raw_amt = row[a_idx].strip().replace(",", "")
            try:
                amt = Decimal(raw_amt)
                if not amt.is_finite():
                    raise InvalidOperation
            except InvalidOperation:
                add_issue("invalid_amount", start, f"無法解析為十進位金額：'{row[a_idx]}'")
                continue

            valid_rows += 1
            if group_key not in groups:
                groups[group_key] = {"count": 0, "sum": Decimal("0"), "sample_id": None}
                group_order.append(group_key)
            groups[group_key]["count"] += 1
            groups[group_key]["sum"] += amt
            if i_idx is not None and groups[group_key]["sample_id"] is None:
                # 原樣保留文字型編號（如前導零 00123），絕不轉為數值
                groups[group_key]["sample_id"] = row[i_idx]
    except csv.Error:
        add_issue("csv_syntax", previous_end + 1, "CSV 引號或換行語法錯誤")

    if headers is None:
        raise ValueError("CSV 檔案為空白")

    summary_rows = []
    grand_total = Decimal("0")
    out_buf = io.StringIO(newline="")
    writer = csv.writer(out_buf, lineterminator="\n")
    export_headers = [g_col, "有效筆數", "金額合計", "金額平均"]
    if i_col:
        export_headers.append(f"首筆{i_col}樣本")
    writer.writerow(export_headers)

    for g_key in group_order:
        info = groups[g_key]
        cnt = info["count"]
        total_q = info["sum"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        avg_q = (info["sum"] / Decimal(cnt)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        grand_total += total_q
        item = {
            "group": g_key,
            "valid_count": cnt,
            "sum_amount": str(total_q),
            "mean_amount": str(avg_q),
        }
        csv_row = [g_key, str(cnt), str(total_q), str(avg_q)]
        if i_col:
            item["first_id_preserved"] = info["sample_id"]
            csv_row.append(info["sample_id"] or "")
        summary_rows.append(item)
        writer.writerow(csv_row)

    return {
        "valid": issue_count == 0,
        "group_column": g_col,
        "amount_column": a_col,
        "valid_rows": valid_rows,
        "empty_group_rows": empty_group_rows,
        "group_count": len(summary_rows),
        "grand_total": str(grand_total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "groups": summary_rows,
        "issue_count": issue_count,
        "issues": issues,
        "csv_export": out_buf.getvalue(),
    }
