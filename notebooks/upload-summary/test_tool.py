"""上傳資料彙總匯出工具之單元測試與可重讀匯出／Notebook 同步驗證。"""
import csv
import io
import json
import unittest
from decimal import Decimal
from pathlib import Path
from tool import summarize_and_export_csv


class UploadSummaryTests(unittest.TestCase):
    def test_group_decimal_and_rereadable_csv_export(self):
        text = (
            "單號,分類,金額\n"
            "0001,辦公耗材,120.50\n"
            "0002,辦公耗材,79.50\n"
            "0003,,50.00\n"
            "0004,雲端服務,bad\n"
        )
        res = summarize_and_export_csv(text, group_column="分類", amount_column="金額", id_column="單號")
        self.assertFalse(res["valid"])  # 有一筆 bad 金額
        self.assertEqual(res["valid_rows"], 3)
        self.assertEqual(res["empty_group_rows"], 1)
        self.assertEqual(res["grand_total"], "250.00")
        self.assertEqual(res["groups"][0]["first_id_preserved"], "0001")

        # 驗證匯出的 CSV 可無損重讀且加總相符
        reread = list(csv.DictReader(io.StringIO(res["csv_export"])))
        self.assertEqual(len(reread), 2)
        self.assertEqual(reread[0]["首筆單號樣本"], "0001")
        re_sum = sum(Decimal(r["金額合計"]) for r in reread)
        self.assertEqual(str(re_sum), "250.00")

    def test_missing_column_or_empty_raises(self):
        with self.assertRaises(ValueError):
            summarize_and_export_csv("")
        with self.assertRaises(ValueError):
            summarize_and_export_csv("甲,乙\n1,2\n", group_column="不存在", amount_column="乙")

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
