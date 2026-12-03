"""中英混排旁白腳本字數與片長區間估算工具。區分中文字符與英文單詞語速，非實際配音音檔量測。"""
import math
import re
import unicodedata

EN_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")


def format_mm_ss(seconds):
    """將秒數轉為 MM:SS 字串。"""
    total = max(0, int(round(seconds)))
    minutes, secs = divmod(total, 60)
    return f"{minutes:02d}:{secs:02d}"


def is_spoken_cjk_char(ch):
    """判斷是否為需發音計時之東亞文字（排除標點、空白與符號）。"""
    cat = unicodedata.category(ch)
    if not cat.startswith("L"):
        return False
    return unicodedata.east_asian_width(ch) in ("W", "F")


def estimate_script_duration(
    text,
    cjk_chars_per_minute=220,
    en_words_per_minute=145,
    pause_seconds_per_paragraph=0.6,
    variance_ratio=0.15,
):
    """分別統計中文字數、英文詞數與段落停頓，輸出快讀／基準／慢讀片長估算區間。"""
    if not isinstance(text, str):
        raise ValueError("腳本輸入必須為文字字串")
    if isinstance(cjk_chars_per_minute, bool) or not isinstance(cjk_chars_per_minute, (int, float)) or not (60 <= cjk_chars_per_minute <= 500):
        raise ValueError("中文每分鐘字數須介於 60 至 500")
    if isinstance(en_words_per_minute, bool) or not isinstance(en_words_per_minute, (int, float)) or not (50 <= en_words_per_minute <= 400):
        raise ValueError("英文每分鐘詞數須介於 50 至 400")
    if isinstance(pause_seconds_per_paragraph, bool) or not isinstance(pause_seconds_per_paragraph, (int, float)) or not (0 <= pause_seconds_per_paragraph <= 10):
        raise ValueError("段落停頓秒數須介於 0 至 10")
    if isinstance(variance_ratio, bool) or not isinstance(variance_ratio, (int, float)) or not (0 <= variance_ratio <= 0.5):
        raise ValueError("語速波動比例須介於 0 至 0.5")
    if len(text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("腳本輸入超過 5 MiB 上限")

    cleaned = text.lstrip("\ufeff").strip()
    if not cleaned:
        return {
            "cjk_char_count": 0,
            "en_word_count": 0,
            "paragraph_count": 0,
            "estimated_seconds": {"fast_min": 0.0, "baseline": 0.0, "slow_max": 0.0},
            "formatted_mm_ss": {"fast_min": "00:00", "baseline": "00:00", "slow_max": "00:00"},
            "assumptions": {
                "cjk_chars_per_minute": cjk_chars_per_minute,
                "en_words_per_minute": en_words_per_minute,
                "pause_seconds_per_paragraph": pause_seconds_per_paragraph,
            },
            "note": "此為文稿字數區間估算，非實際配音音檔量測。",
        }

    paragraphs = [p.strip() for p in re.split(r"\r?\n(?:\s*\r?\n)*", cleaned) if p.strip()]
    cjk_count = sum(1 for ch in cleaned if is_spoken_cjk_char(ch))
    # 將東亞寬字元替換為空白後再擷取半形英數單詞，避免黏連誤判
    ascii_projection = "".join(" " if is_spoken_cjk_char(ch) else ch for ch in cleaned)
    en_words = EN_WORD_RE.findall(ascii_projection)
    en_count = len(en_words)

    cjk_secs = (cjk_count / float(cjk_chars_per_minute)) * 60.0
    en_secs = (en_count / float(en_words_per_minute)) * 60.0
    pause_secs = max(0, len(paragraphs) - 1) * float(pause_seconds_per_paragraph)
    baseline = round(cjk_secs + en_secs + pause_secs, 2)
    fast_min = round(baseline * (1.0 - float(variance_ratio)), 2)
    slow_max = round(math.ceil(baseline * (1.0 + float(variance_ratio)) * 100) / 100.0, 2)

    return {
        "cjk_char_count": cjk_count,
        "en_word_count": en_count,
        "paragraph_count": len(paragraphs),
        "estimated_seconds": {
            "fast_min": fast_min,
            "baseline": baseline,
            "slow_max": slow_max,
        },
        "formatted_mm_ss": {
            "fast_min": format_mm_ss(fast_min),
            "baseline": format_mm_ss(baseline),
            "slow_max": format_mm_ss(slow_max),
        },
        "assumptions": {
            "cjk_chars_per_minute": cjk_chars_per_minute,
            "en_words_per_minute": en_words_per_minute,
            "pause_seconds_per_paragraph": pause_seconds_per_paragraph,
            "variance_ratio": variance_ratio,
        },
        "note": "此為文稿字數區間估算，非實際配音音檔量測。",
    }
