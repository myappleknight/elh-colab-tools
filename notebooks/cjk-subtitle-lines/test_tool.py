"""繁中字幕行長預覽工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import measure_visual_units, preview_cjk_subtitle_lines


class CjkSubtitleLinesTests(unittest.TestCase):
    def test_mixed_cjk_english_and_emoji_width(self):
        self.assertEqual(measure_visual_units("測試ABCD🚀"), 5.0)
        self.assertEqual(measure_visual_units("👍🏽"), 1.0)

    def test_preserves_srt_timestamps_and_forbidden_punct(self):
        srt = (
            "1\n"
            "00:00:01,000 --> 00:00:04,500\n"
            "這是一段包含 Python 教學與超長繁體中文說明的測試字幕內容需要預覽斷行（\n"
            "，第二行開頭有逗號\n"
        )
        result = preview_cjk_subtitle_lines(srt, max_units_per_line=14.0)
        self.assertFalse(result["valid"])
        self.assertEqual(result["cues_preview"][0]["timestamp"], "00:00:01,000 --> 00:00:04,500")
        kinds = [i["kind"] for i in result["issues"]]
        self.assertIn("line_too_long", kinds)
        self.assertIn("trailing_forbidden_punctuation", kinds)
        self.assertIn("leading_forbidden_punctuation", kinds)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            preview_cjk_subtitle_lines("")
        with self.assertRaises(ValueError):
            preview_cjk_subtitle_lines("字幕", max_units_per_line=True)

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
