"""AI 影片成本計算器之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import estimate_ai_video_cost


class VideoCostTests(unittest.TestCase):
    def test_per_second_and_per_clip_decimal_precision(self):
        # 5 支 6 秒影片 = 30 秒；每秒 10 點 = 300 點；1.5 倍抽卡 -> ceil(7.5)=8 支 = 48 秒 = 480 點
        res_sec = estimate_ai_video_cost(
            target_clips=5,
            clip_seconds="6",
            billing_unit="per_second",
            credits_per_unit="10",
            price_per_credit="0.35",
            expected_reroll_multiplier="1.5",
            currency="TWD",
        )
        self.assertEqual(res_sec["base_no_reroll"], {"credits": "300.00", "amount": "105.00"})
        self.assertEqual(res_sec["estimated_total_generations"], 8)
        self.assertEqual(res_sec["with_expected_rerolls"]["credits"], "480.00")
        self.assertEqual(res_sec["with_expected_rerolls"]["amount"], "168.00")

        res_clip = estimate_ai_video_cost(
            target_clips=5,
            clip_seconds="6",
            billing_unit="per_clip",
            credits_per_unit="50",
            price_per_credit="0.20",
            expected_reroll_multiplier="1",
            currency="USD",
        )
        self.assertEqual(res_clip["base_no_reroll"], {"credits": "250.00", "amount": "50.00"})
        self.assertEqual(res_clip["with_expected_rerolls"]["extra_reroll_cost"], "0.00")

    def test_zero_clips_and_boundary_rejections(self):
        zero = estimate_ai_video_cost(0, "5")
        self.assertEqual(zero["with_expected_rerolls"]["amount"], "0.00")

        with self.assertRaises(ValueError):
            estimate_ai_video_cost(5, 0)
        with self.assertRaises(ValueError):
            estimate_ai_video_cost(5, "5", price_per_credit="-1")
        with self.assertRaises(ValueError):
            estimate_ai_video_cost(5, "5", price_per_credit=0.35)  # 拒絕 float
        with self.assertRaises(ValueError):
            estimate_ai_video_cost(5, "5", expected_reroll_multiplier="0.8")

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
