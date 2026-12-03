"""SRT 時間碼診斷工具之單元測試與 Notebook 同步驗證。"""
import json
import unittest
from pathlib import Path
from tool import validate_srt_timestamps


class SrtTimestampTests(unittest.TestCase):
    def test_valid_srt_blocks(self):
        srt = "1\n00:00:01,000 --> 00:00:03,500\n首句\n\n2\n00:00:03,500 --> 00:00:06,000\n次句\n"
        result = validate_srt_timestamps(srt)
        self.assertTrue(result["valid"])
        self.assertEqual(result["valid_cue_count"], 2)

    def test_negative_overlap_reverse_and_dot_separator(self):
        srt = (
            "00:00:05.000 --> 00:00:08,000\n漏序號與小數點\n\n"
            "3\n00:00:07,200 --> 00:00:06,500\n重疊負時長\n\n"
            "4\n00:00:04,000 --> 00:00:04,500\n"
        )
        result = validate_srt_timestamps(srt)
        kinds = [i["kind"] for i in result["issues"]]
        for expected in ("missing_index", "dot_millisecond_separator", "negative_duration", "overlapping_cue", "out_of_order_cue", "empty_subtitle_text"):
            self.assertIn(expected, kinds)

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(validate_srt_timestamps(" \n ")["issues"][0]["kind"], "empty_file")
        with self.assertRaises(ValueError):
            validate_srt_timestamps(None)

    def test_notebook_contains_same_implementation(self):
        nb_path = Path(__file__).with_name("notebook.ipynb")
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
