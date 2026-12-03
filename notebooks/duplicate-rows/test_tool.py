"""CSV 重複列檢查工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import inspect_duplicate_rows


class DuplicateRowsTests(unittest.TestCase):
    def test_full_row_exact_vs_normalized(self):
        text = "貨號,品名\nA01,茶杯\nA01,茶杯\na01,茶杯 \n"
        exact = inspect_duplicate_rows(text)
        self.assertFalse(exact["valid"])
        self.assertEqual(exact["duplicate_row_count"], 1)
        norm = inspect_duplicate_rows(text, trim_whitespace=True, case_insensitive=True)
        self.assertEqual(norm["duplicate_row_count"], 2)

    def test_key_columns_and_empty_key_policies(self):
        text = "貨號,品名\n,未填甲\n,未填乙\n002,乙\n001,甲\n002,乙改\n"
        res_ignore = inspect_duplicate_rows(text, key_columns=["貨號"], empty_key_policy="ignore")
        self.assertEqual(res_ignore["skipped_empty_key_count"], 2)
        self.assertEqual(res_ignore["duplicate_groups"][0]["key_preview"], ["002"])

        res_flag = inspect_duplicate_rows(text, key_columns=["貨號"], empty_key_policy="flag_error")
        self.assertEqual(res_flag["issue_count"], 2)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            inspect_duplicate_rows(None)
        with self.assertRaises(ValueError):
            inspect_duplicate_rows("a,b\n1,2\n", empty_key_policy="bad")

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
