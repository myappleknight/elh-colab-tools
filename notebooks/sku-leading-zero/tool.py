"""商品貨號前導零與固定寬度字串檢查工具。純標準庫離線運算，不連網亦不呼叫 ELH 服務，絕不自動猜補遺失數字。"""
import csv
import io
import re

SCIENTIFIC_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?[eE][+-]?\d+$")


def check_sku_leading_zeros(
    text,
    sku_column="貨號",
    expected_width=5,
    delimiter=",",
    allow_alphanumeric=True,
):
    """以純字串讀取 CSV 並檢查指定貨號欄位的長度與前導零完整性，不修改原始值。"""
    if not isinstance(text, str):
        raise ValueError("CSV 輸入必須為文字字串")
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in "\r\n\0":
        raise ValueError("分隔符號必須為單一非換行字元")
    if not isinstance(sku_column, str) or not sku_column.strip():
        raise ValueError("貨號欄位名稱不可為空白")
    if type(expected_width) is not int or not (1 <= expected_width <= 64):
        raise ValueError("預期寬度必須為 1 至 64 之間的整數")
    if not isinstance(allow_alphanumeric, bool):
        raise ValueError("allow_alphanumeric 必須為布林值")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("CSV 輸入超過 5 MiB 上限")

    target_col = sku_column.strip()
    issues = []
    issue_count = 0
    blank_line_count = 0
    records = 0
    valid_sku_count = 0
    preserved_leading_zero_count = 0
    alphanumeric_valid_count = 0
    width = None
    sku_index = None
    previous_end = 0

    def add_issue(kind, record, start, end, raw_value=""):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({
                "kind": kind,
                "record": record,
                "physical_start": start,
                "physical_end": end,
                "raw_value": raw_value,
                "observed_length": len(raw_value),
            })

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
                    add_issue("empty_header", records, start, reader.line_num, "")
                if len(set(headers)) != len(headers):
                    add_issue("duplicate_header", records, start, reader.line_num, "")
                if target_col in headers:
                    sku_index = headers.index(target_col)
                else:
                    add_issue("missing_sku_column", records, start, reader.line_num, target_col)
                continue

            if len(row) != width:
                add_issue("column_count", records, start, reader.line_num, "")
                continue
            if sku_index is None:
                continue

            raw_sku = row[sku_index]
            trimmed = raw_sku.strip()
            if raw_sku != trimmed:
                add_issue("surrounding_whitespace", records, start, reader.line_num, raw_sku)
                continue
            if trimmed == "":
                add_issue("empty_sku", records, start, reader.line_num, raw_sku)
                continue
            if SCIENTIFIC_RE.match(trimmed):
                add_issue("scientific_notation_corrupted", records, start, reader.line_num, raw_sku)
                continue

            is_digits = trimmed.isascii() and trimmed.isdigit()
            if is_digits:
                if len(trimmed) < expected_width:
                    add_issue("suspected_stripped_leading_zero", records, start, reader.line_num, raw_sku)
                elif len(trimmed) > expected_width:
                    add_issue("unexpected_length", records, start, reader.line_num, raw_sku)
                else:
                    valid_sku_count += 1
                    if trimmed.startswith("0"):
                        preserved_leading_zero_count += 1
            else:
                if not allow_alphanumeric:
                    add_issue("non_numeric_sku", records, start, reader.line_num, raw_sku)
                elif not all(ch.isascii() and (ch.isalnum() or ch in "-_") for ch in trimmed):
                    add_issue("invalid_sku_characters", records, start, reader.line_num, raw_sku)
                elif len(trimmed) != expected_width:
                    add_issue("unexpected_length", records, start, reader.line_num, raw_sku)
                else:
                    valid_sku_count += 1
                    alphanumeric_valid_count += 1
    except csv.Error:
        add_issue("csv_syntax", records + 1, previous_end + 1, reader.line_num, "")

    if width is None:
        add_issue("empty_file", 0, 0, reader.line_num, "")

    return {
        "valid": issue_count == 0,
        "sku_column": target_col,
        "expected_width": expected_width,
        "data_records": max(records - 1, 0),
        "valid_sku_count": valid_sku_count,
        "preserved_leading_zero_count": preserved_leading_zero_count,
        "alphanumeric_valid_count": alphanumeric_valid_count,
        "issue_count": issue_count,
        "issues": issues,
        "blank_line_count": blank_line_count,
        "report_truncated": issue_count > 100,
        "note": "僅按原始字串檢查長度與字元，不猜測或自動補回遺失的前導零",
    }
