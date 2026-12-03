"""合成商品資料簡易斷字教學工具之單元測試與商業邊界／Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import split_synthetic_dm_lines


class DmBasicSplitTests(unittest.TestCase):
    def test_valid_fixed_delimiter_lines_and_comments(self):
        text = "# 合成教學範例\n合成牧場 / 鮮乳優格 / 500g / 120\n\n範例工坊 / 烘焙堅果 / 250g / 199\n"
        result = split_synthetic_dm_lines(text)
        self.assertTrue(result["valid"])
        self.assertEqual(result["valid_item_count"], 2)
        self.assertEqual(result["blank_line_count"], 1)
        self.assertEqual(result["comment_line_count"], 1)

    def test_missing_extra_and_empty_fields(self):
        text = "合成牌 / 燕麥奶 / 900ml\n合成牌 / 買一送一 / 濾掛咖啡 / 10入 / 150\n合成牌 /  / 300g / 85\n"
        result = split_synthetic_dm_lines(text)
        self.assertFalse(result["valid"])
        self.assertEqual(
            [i["kind"] for i in result["issues"]],
            ["missing_fields", "extra_fields", "empty_field_value"],
        )

    def test_empty_or_invalid_inputs(self):
        self.assertEqual(split_synthetic_dm_lines(" \n# 註解\n")["issues"][0]["kind"], "empty_input")
        with self.assertRaises(ValueError):
            split_synthetic_dm_lines("a/b", separator=" ")
        with self.assertRaises(ValueError):
            split_synthetic_dm_lines("a/b", expected_fields=["同名", "同名"])

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
