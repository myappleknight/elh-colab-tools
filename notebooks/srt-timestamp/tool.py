"""SRT 字幕時間碼、編號順序、時間重疊與空字幕診斷工具。純標準庫離線診斷，不自動重排或修改原檔。"""
import re

SRT_ARROW_RE = re.compile(
    r"^\s*(\d{2}):(\d{2}):(\d{2})([,.])(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})([,.])(\d{3})\s*$"
)


def parse_hms_ms(hh, mm, ss, ms):
    """將時、分、秒、毫秒字串轉為總毫秒數；若分秒超出範圍回傳 None。"""
    h, m, s, milli = int(hh), int(mm), int(ss), int(ms)
    if m >= 60 or s >= 60:
        return None
    return ((h * 3600 + m * 60 + s) * 1000) + milli


def validate_srt_timestamps(text):
    """逐塊診斷 SRT 字幕之編號、時間碼格式、負時長、逆序、重疊與空白正文，回傳繁體中文原因。"""
    if not isinstance(text, str):
        raise ValueError("SRT 輸入必須為文字字串")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("SRT 輸入超過 5 MiB 上限")

    cleaned = text.lstrip("\ufeff")
    raw_lines = cleaned.splitlines()

    blocks = []
    current_lines = []
    block_start_line = None
    for idx, line in enumerate(raw_lines, start=1):
        if line.strip() == "":
            if current_lines:
                blocks.append((block_start_line, list(current_lines)))
                current_lines = []
                block_start_line = None
        else:
            if block_start_line is None:
                block_start_line = idx
            current_lines.append(line)
    if current_lines:
        blocks.append((block_start_line, list(current_lines)))

    issues = []
    issue_count = 0
    valid_cue_count = 0
    previous_start_ms = None
    previous_end_ms = None
    previous_cue_number = None

    def add_issue(kind, block_no, line_no, reason):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({
                "kind": kind,
                "block": block_no,
                "physical_line": line_no,
                "reason": reason,
            })

    if not blocks:
        add_issue("empty_file", 0, 0, "檔案不含任何字幕區塊")
        return {
            "valid": False,
            "cue_blocks": 0,
            "valid_cue_count": 0,
            "issue_count": issue_count,
            "issues": issues,
            "report_truncated": False,
            "note": "僅診斷時間碼與結構問題，不會自動重排編號或平移時間軸",
        }

    for block_no, (start_line, lines) in enumerate(blocks, start=1):
        block_had_error = False
        first = lines[0].strip()

        if "-->" in first:
            add_issue("missing_index", block_no, start_line, "缺少字幕序號行，首行直接為時間碼")
            block_had_error = True
            ts_line = first
            ts_line_no = start_line
            text_lines = lines[1:]
        else:
            if not (first.isascii() and first.isdigit() and int(first) >= 1):
                add_issue("invalid_index", block_no, start_line, f"字幕序號 '{first}' 非正整數")
                block_had_error = True
            else:
                cue_num = int(first)
                expected_num = 1 if previous_cue_number is None else previous_cue_number + 1
                if cue_num != expected_num:
                    add_issue("non_sequential_index", block_no, start_line, f"字幕序號不連續：預期 {expected_num}，實際為 {cue_num}")
                    block_had_error = True
                previous_cue_number = cue_num

            if len(lines) < 2:
                add_issue("missing_timestamp_line", block_no, start_line, "字幕區塊只有序號，缺少時間碼與正文")
                continue
            ts_line = lines[1].strip()
            ts_line_no = start_line + 1
            text_lines = lines[2:]

        match = SRT_ARROW_RE.match(ts_line)
        if not match:
            add_issue("invalid_timestamp_format", block_no, ts_line_no, f"時間碼格式不符：'{ts_line[:80]}'")
            block_had_error = True
        else:
            h1, m1, s1, sep1, ms1, h2, m2, s2, sep2, ms2 = match.groups()
            if sep1 == "." or sep2 == ".":
                add_issue("dot_millisecond_separator", block_no, ts_line_no, "毫秒分隔符誤用小數點 '.'，標準 SRT 須使用半形逗號 ','")
                block_had_error = True
            start_ms = parse_hms_ms(h1, m1, s1, ms1)
            end_ms = parse_hms_ms(h2, m2, s2, ms2)
            if start_ms is None or end_ms is None:
                add_issue("out_of_range_time", block_no, ts_line_no, "分鐘或秒數超出 00–59 合法範圍")
                block_had_error = True
            else:
                if end_ms < start_ms:
                    add_issue("negative_duration", block_no, ts_line_no, "結束時間早於開始時間（負時長）")
                    block_had_error = True
                elif end_ms == start_ms:
                    add_issue("zero_duration", block_no, ts_line_no, "開始與結束時間相同（零時長）")
                    block_had_error = True

                if previous_end_ms is not None:
                    if start_ms < previous_start_ms:
                        add_issue("out_of_order_cue", block_no, ts_line_no, "開始時間早於上一段字幕開始時間（時間軸逆序）")
                        block_had_error = True
                    elif start_ms < previous_end_ms:
                        overlap_ms = previous_end_ms - start_ms
                        add_issue("overlapping_cue", block_no, ts_line_no, f"與上一段結束時間重疊 {overlap_ms} 毫秒")
                        block_had_error = True

                previous_start_ms = start_ms
                if previous_end_ms is None or end_ms > previous_end_ms:
                    previous_end_ms = end_ms

        if not text_lines or all(t.strip() == "" for t in text_lines):
            add_issue("empty_subtitle_text", block_no, ts_line_no, "字幕正文為空白")
            block_had_error = True

        if not block_had_error:
            valid_cue_count += 1

    return {
        "valid": issue_count == 0,
        "cue_blocks": len(blocks),
        "valid_cue_count": valid_cue_count,
        "issue_count": issue_count,
        "issues": issues,
        "report_truncated": issue_count > 100,
        "note": "僅診斷時間碼與結構問題，不會自動重排編號或平移時間軸",
    }
