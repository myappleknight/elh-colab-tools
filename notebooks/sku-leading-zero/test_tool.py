"""商品貨號前導零檢查工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import check_sku_leading_zeros


class SkuLeadingZeroTests(unittest.TestCase):
    def test_preserves_leading_zero_and_flags_short_numeric(self):
        text = "貨號,品名\n00123,合成商品甲\n123,合成商品乙\n"
        result = check_sku_leading_zeros(text, sku_column="貨號", expected_width=5)
        self.assertFalse(result["valid"])
        self.assertEqual(result["valid_sku_count"], 1)
        self.assertEqual(result["preserved_leading_zero_count"], 1)
        self.assertEqual(result["issue_count"], 1)
        self.assertEqual(result["issues"][0]["kind"], "suspected_stripped_leading_zero")
        self.assertEqual(result["issues"][0]["raw_value"], "123")

    def test_empty_and_alphanumeric_handling(self):
        text = "貨號,品名\nA0123,混排正常\n,空白異常\nAB12,混排過短\n"
        res_allow = check_sku_leading_zeros(text, expected_width=5, allow_alphanumeric=True)
        self.assertEqual(res_allow["alphanumeric_valid_count"], 1)
        self.assertEqual([i["kind"] for i in res_allow["issues"]], ["empty_sku", "unexpected_length"])

        res_strict = check_sku_leading_zeros("貨號\nA0123\n", expected_width=5, allow_alphanumeric=False)
        self.assertFalse(res_strict["valid"])
        self.assertEqual(res_strict["issues"][0]["kind"], "non_numeric_sku")

    def test_scientific_notation_and_whitespace(self):
        text = "貨號\n1.23E+04\n 00123\n0012345\n"
        result = check_sku_leading_zeros(text, expected_width=5)
        self.assertEqual(
            [i["kind"] for i in result["issues"]],
            ["scientific_notation_corrupted", "surrounding_whitespace", "unexpected_length"],
        )

    def test_missing_column_and_csv_syntax(self):
        missing = check_sku_leading_zeros("編號,品名\n00123,甲\n", sku_column="貨號", expected_width=5)
        self.assertFalse(missing["valid"])
        self.assertEqual(missing["issues"][0]["kind"], "missing_sku_column")

        bad_csv = check_sku_leading_zeros('貨號,品名\n00123,"未閉合引號', expected_width=5)
        self.assertFalse(bad_csv["valid"])
        self.assertEqual(bad_csv["issues"][0]["kind"], "csv_syntax")

    def test_invalid_arguments_and_size_limit(self):
        with self.assertRaises(ValueError):
            check_sku_leading_zeros(None)
        with self.assertRaises(ValueError):
            check_sku_leading_zeros("貨號\n00123\n", expected_width=0)
        with self.assertRaises(ValueError):
            check_sku_leading_zeros("貨號\n00123\n", expected_width=True)
        with self.assertRaises(ValueError):
            check_sku_leading_zeros("x" * (5 * 1024 * 1024 + 1))

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
