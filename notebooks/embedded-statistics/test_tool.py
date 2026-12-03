"""內嵌合法樣本統計工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import analyze_sample_records


class EmbeddedStatisticsTests(unittest.TestCase):
    def test_denominator_excludes_missing_and_reconciles(self):
        sample = [
            {"industry": "資訊服務", "amount_twd": "100"},
            {"industry": "資訊服務", "amount_twd": "300"},
            {"industry": "資訊服務", "amount_twd": None},       # 缺值不補 0！平均應為 200 而非 133.33
            {"industry": "餐飲零售", "amount_twd": "500"},
            {"industry": "餐飲零售", "amount_twd": "-50"},       # 負值異常
            {"industry": "餐飲零售", "amount_twd": "bad_text"},  # 格式異常
        ]
        res = analyze_sample_records(sample)
        self.assertTrue(res["reconciliation_passed"])
        self.assertEqual(res["total_records"], 6)
        self.assertEqual(res["valid_denominator"], 3)
        self.assertEqual(res["missing_count"], 1)
        self.assertEqual(res["invalid_or_negative_count"], 2)
        self.assertEqual(res["exact_sum"], "900.00")
        self.assertEqual(res["mean"], "300.00")
        self.assertEqual(res["median"], "300.00")

    def test_all_missing_returns_null_mean_not_zero(self):
        res = analyze_sample_records([{"industry": "甲", "amount_twd": ""}])
        self.assertEqual(res["valid_denominator"], 0)
        self.assertIsNone(res["mean"])
        self.assertTrue(res["reconciliation_passed"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            analyze_sample_records([])
        with self.assertRaises(ValueError):
            analyze_sample_records(["not_a_dict"])

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
