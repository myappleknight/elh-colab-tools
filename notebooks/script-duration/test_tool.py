"""片長與腳本字數估算工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import estimate_script_duration


class ScriptDurationTests(unittest.TestCase):
    def test_cjk_english_mixed_and_paragraphs(self):
        # 11 個中文字（不含標點）+ 2 個英文詞（Python, API），2 個段落（1 次段落停頓 1.0 秒）
        text = "歡迎使用測試工具，學習 Python API！\n\n立即開始。"
        res = estimate_script_duration(
            text,
            cjk_chars_per_minute=220,
            en_words_per_minute=120,
            pause_seconds_per_paragraph=1.0,
            variance_ratio=0.1,
        )
        # 15 個中文字：歡迎使用測試工具學習(10) + 立即開始(4) = 14 字
        self.assertEqual(res["cjk_char_count"], 14)
        self.assertEqual(res["en_word_count"], 2)
        self.assertEqual(res["paragraph_count"], 2)
        self.assertGreater(res["estimated_seconds"]["slow_max"], res["estimated_seconds"]["fast_min"])

    def test_empty_script_and_invalid_speeds(self):
        empty = estimate_script_duration("   \n  ")
        self.assertEqual(empty["estimated_seconds"]["baseline"], 0.0)
        self.assertEqual(empty["formatted_mm_ss"]["baseline"], "00:00")

        with self.assertRaises(ValueError):
            estimate_script_duration("測試", cjk_chars_per_minute=10)
        with self.assertRaises(ValueError):
            estimate_script_duration("測試", en_words_per_minute=True)

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
