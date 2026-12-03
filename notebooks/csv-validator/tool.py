"""CSV structure checks for small UTF-8 inputs. No network or ELH service."""
import csv
import io


def validate_csv(text, delimiter=","):
    if not isinstance(text, str):
        raise ValueError("CSV input must be text")
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in "\r\n\0":
        raise ValueError("Delimiter must be one non-newline character")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("CSV input exceeds 5 MiB")
    errors = []
    warnings = []
    error_count = 0
    blank_count = 0
    records = 0
    width = None
    previous_end = 0

    def add_error(kind, record, start, end):
        nonlocal error_count
        error_count += 1
        if len(errors) < 100:
            errors.append({"kind": kind, "record": record,
                           "physical_start": start, "physical_end": end})

    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""),
                        delimiter=delimiter, strict=True)
    try:
        for row in reader:
            start = previous_end + 1
            previous_end = reader.line_num
            if not row:
                blank_count += 1
                if len(warnings) < 100:
                    warnings.append({"kind": "blank_line", "physical_start": start})
                continue
            records += 1
            if width is None:
                width = len(row)
                names = [name.strip() for name in row]
                if any(not name for name in names):
                    add_error("empty_header", records, start, reader.line_num)
                if len(set(names)) != len(names):
                    add_error("duplicate_header", records, start, reader.line_num)
            elif len(row) != width:
                add_error("column_count", records, start, reader.line_num)
    except csv.Error:
        add_error("csv_syntax", records + 1, previous_end + 1, reader.line_num)
    if width is None:
        add_error("empty_file", 0, 0, reader.line_num)
    return {"valid": error_count == 0, "columns": width or 0,
            "data_records": max(records - 1, 0), "errors": errors,
            "error_count": error_count, "warnings": warnings,
            "blank_line_count": blank_count,
            "report_truncated": error_count > 100 or blank_count > 100}
