"""繁體中文字幕行長、中英混排、標點禁則與 Emoji 寬度預覽工具。保留時間碼且不覆寫原檔。"""
import re
import unicodedata

LEADING_FORBIDDEN = set("，。！？；：、）》」』】〕,.!?;:)]}")
TRAILING_FORBIDDEN = set("（《「『【〔([{")
TOKEN_RE = re.compile(r"[A-Za-z0-9_'-]+|\s+|.")


def char_visual_units(ch):
    """以啟發式規則估算單一 Unicode 字元之全形等效寬度單位（1 全形中文字 = 1.0）。"""
    code = ord(ch)
    if ch in ("\u200d", "\ufe0e", "\ufe0f") or 0x1F3FB <= code <= 0x1F3FF:
        return 0.0
    if unicodedata.combining(ch) > 0:
        return 0.0
    if code >= 0x1F000 or 0x2600 <= code <= 0x27BF:
        return 1.0
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return 1.0
    return 0.5


def measure_visual_units(line):
    """計算單行字幕之啟發式視覺寬度單位。"""
    return round(sum(char_visual_units(ch) for ch in line), 2)


def suggest_wrapped_lines(text_line, max_units):
    """在不拆斷半形英文單詞與盡量避開行首禁則標點的前提下，產生預覽分行建議。"""
    tokens = TOKEN_RE.findall(text_line.strip())
    if not tokens:
        return []
    lines = []
    current = ""
    current_units = 0.0
    for tok in tokens:
        if not current and tok.isspace():
            continue
        tok_units = sum(char_visual_units(c) for c in tok)
        if current and (current_units + tok_units > max_units):
            if len(tok) == 1 and tok in LEADING_FORBIDDEN:
                current += tok
                lines.append(current.rstrip())
                current = ""
                current_units = 0.0
                continue
            lines.append(current.rstrip())
            if tok.isspace():
                current = ""
                current_units = 0.0
            else:
                current = tok
                current_units = tok_units
        else:
            current += tok
            current_units += tok_units
    if current.strip():
        lines.append(current.rstrip())
    return lines


def preview_cjk_subtitle_lines(text, max_units_per_line=16.0, max_lines_per_cue=2):
    """預覽 SRT 或純文字字幕每段之視覺寬度、標點禁則與建議斷行，原樣保留時間碼。"""
    if not isinstance(text, str):
        raise ValueError("字幕輸入必須為文字字串")
    if isinstance(max_units_per_line, bool) or not isinstance(max_units_per_line, (int, float)):
        raise ValueError("max_units_per_line 必須為數值")
    if not (4.0 <= float(max_units_per_line) <= 60.0):
        raise ValueError("max_units_per_line 須介於 4 至 60 之間")
    if type(max_lines_per_cue) is not int or not (1 <= max_lines_per_cue <= 6):
        raise ValueError("max_lines_per_cue 須為 1 至 6 之間的整數")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("字幕輸入超過 5 MiB 上限")

    cleaned = text.lstrip("\ufeff").strip()
    if not cleaned:
        raise ValueError("字幕內容不可為空白")

    raw_blocks = re.split(r"\r?\n(?:\s*\r?\n)+", cleaned)
    is_srt = any(len(b.splitlines()) >= 2 and "-->" in b.splitlines()[1] for b in raw_blocks)

    cues_preview = []
    issues = []
    issue_count = 0
    overlong_cue_count = 0
    max_units = float(max_units_per_line)

    def add_issue(kind, cue_no, detail):
        nonlocal issue_count
        issue_count += 1
        if len(issues) < 100:
            issues.append({"kind": kind, "cue": cue_no, "detail": detail})

    if is_srt:
        cue_list = []
        for idx, blk in enumerate(raw_blocks, start=1):
            lines = [ln.rstrip("\r") for ln in blk.splitlines()]
            if len(lines) >= 2 and "-->" in lines[1]:
                cue_list.append((lines[0].strip(), lines[1].strip(), lines[2:]))
            else:
                cue_list.append((str(idx), None, lines))
    else:
        cue_list = [
            (str(idx), None, [ln.strip()])
            for idx, ln in enumerate(cleaned.splitlines(), start=1)
            if ln.strip()
        ]

    for cue_no, (cue_id, timestamp, body_lines) in enumerate(cue_list, start=1):
        line_units = [measure_visual_units(ln) for ln in body_lines]
        if any(u > max_units for u in line_units):
            overlong_cue_count += 1
            add_issue("line_too_long", cue_no, f"單行最大視覺寬度 {max(line_units)} 超過上限 {max_units}")
        if len(body_lines) > max_lines_per_cue:
            add_issue("too_many_lines", cue_no, f"單段字幕共 {len(body_lines)} 行，超過上限 {max_lines_per_cue} 行")
        for ln in body_lines:
            stripped = ln.strip()
            if stripped and stripped[0] in LEADING_FORBIDDEN:
                add_issue("leading_forbidden_punctuation", cue_no, f"行首出現避頭標點 '{stripped[0]}'")
            if stripped and stripped[-1] in TRAILING_FORBIDDEN:
                add_issue("trailing_forbidden_punctuation", cue_no, f"行尾出現避尾標點 '{stripped[-1]}'")

        suggested = []
        for ln in body_lines:
            if measure_visual_units(ln) > max_units:
                suggested.extend(suggest_wrapped_lines(ln, max_units))
            else:
                suggested.append(ln)

        if len(cues_preview) < 150:
            cues_preview.append({
                "cue_id": cue_id,
                "timestamp": timestamp,
                "original_lines": body_lines,
                "line_visual_units": line_units,
                "suggested_lines": suggested,
            })

    return {
        "valid": issue_count == 0,
        "format": "srt" if is_srt else "plain_lines",
        "max_units_per_line": max_units,
        "max_lines_per_cue": max_lines_per_cue,
        "cue_count": len(cue_list),
        "overlong_cue_count": overlong_cue_count,
        "issue_count": issue_count,
        "issues": issues,
        "cues_preview": cues_preview,
        "preview_truncated": len(cue_list) > 150 or issue_count > 100,
        "limitation_notice": "視覺寬度以中文字/Emoji=1.0、半形英數=0.5 啟發式估算，實際像素寬度仍依播放器字型與渲染設定而異；原始時間碼保持不變。",
    }
