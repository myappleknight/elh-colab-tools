"""合成商品單行資料固定分隔符拆分教學工具。純標準庫離線演示，嚴格區隔付費排版核心功能。"""


def split_synthetic_dm_lines(
    text,
    separator="/",
    expected_fields=("品牌", "品名", "規格", "參考價"),
):
    """將以固定分隔符串接的合成商品單行文字拆分為欄位並檢查缺欄或多欄，不含智慧斷詞與排版匯出。"""
    if not isinstance(text, str):
        raise ValueError("輸入資料必須為文字字串")
    if (
        not isinstance(separator, str)
        or len(separator) != 1
        or separator in "\r\n\0 "
    ):
        raise ValueError("分隔符號必須為單一非空白、非換行字元")
    if not isinstance(expected_fields, (list, tuple)) or not (2 <= len(expected_fields) <= 10):
        raise ValueError("預期欄位清單必須包含 2 至 10 個欄位名稱")
    clean_fields = []
    for f in expected_fields:
        if not isinstance(f, str) or not f.strip():
            raise ValueError("欄位名稱必須為非空白字串")
        clean_fields.append(f.strip())
    if len(set(clean_fields)) != len(clean_fields):
        raise ValueError("預期欄位名稱不可重複")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("輸入文字超過 5 MiB 上限")

    cleaned_text = text.lstrip("\ufeff")
    lines = cleaned_text.splitlines()
    field_count = len(clean_fields)
    parsed_items = []
    issues = []
    valid_count = 0
    issue_count = 0
    blank_line_count = 0
    comment_line_count = 0

    def add_issue(kind, line_number, raw_line, observed_parts, detail):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({
                "kind": kind,
                "physical_line": line_number,
                "observed_field_count": observed_parts,
                "expected_field_count": field_count,
                "detail": detail,
                "raw_line": raw_line[:200],
            })

    for line_no, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            blank_line_count += 1
            continue
        if stripped.startswith("#"):
            comment_line_count += 1
            continue

        parts = [part.strip() for part in raw_line.split(separator)]
        if len(parts) < field_count:
            missing_names = clean_fields[len(parts):]
            add_issue(
                "missing_fields",
                line_no,
                raw_line,
                len(parts),
                f"欄位數不足，尾端缺少 {len(missing_names)} 欄（預期順序：{', '.join(clean_fields)}）",
            )
            continue
        if len(parts) > field_count:
            add_issue(
                "extra_fields",
                line_no,
                raw_line,
                len(parts),
                f"欄位數超出預期，內容可能內含分隔符 '{separator}'",
            )
            continue

        empty_cols = [clean_fields[i] for i, val in enumerate(parts) if val == ""]
        if empty_cols:
            add_issue(
                "empty_field_value",
                line_no,
                raw_line,
                len(parts),
                f"空白欄位：{', '.join(empty_cols)}",
            )
            continue

        valid_count += 1
        if len(parsed_items) < 200:
            item = {"physical_line": line_no}
            for col_name, val in zip(clean_fields, parts):
                item[col_name] = val
            parsed_items.append(item)

    if valid_count == 0 and issue_count == 0:
        add_issue("empty_input", 0, "", 0, "未讀入任何有效商品行")

    return {
        "valid": issue_count == 0,
        "scope": "narrow_educational_fixed_delimiter_only",
        "separator": separator,
        "expected_fields": clean_fields,
        "valid_item_count": valid_count,
        "issue_count": issue_count,
        "blank_line_count": blank_line_count,
        "comment_line_count": comment_line_count,
        "parsed_items": parsed_items,
        "issues": issues,
        "items_truncated": valid_count > 200,
        "issues_truncated": issue_count > 100,
        "boundary_notice": "本教學僅示範固定分隔符文字拆分與缺欄檢查；不包含智慧斷詞、圖片配對或商業排版檔匯出。",
    }
