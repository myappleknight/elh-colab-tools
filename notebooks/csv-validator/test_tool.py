import json
import unittest
from pathlib import Path
from tool import validate_csv

class CsvTests(unittest.TestCase):
    def test_multiline_and_escaped_quotes(self):
        text = 'id,note\r\n001,"line1\r\nline2, ""quoted"""\r\n'
        result = validate_csv(text)
        self.assertTrue(result["valid"])
        self.assertEqual(result["data_records"], 1)

    def test_width_physical_lines(self):
        result = validate_csv('id,note\n001,"two\nlines"\n002\n')
        self.assertFalse(result["valid"])
        self.assertEqual(result["errors"][0], {"kind": "column_count", "record": 3, "physical_start": 4, "physical_end": 4})

    def test_bad_quotes_and_headers(self):
        for text in ('a,b\n1,"unclosed', 'a,a\n1,2', 'a,\n1,2', ""):
            with self.subTest(text=text):
                self.assertFalse(validate_csv(text)["valid"])

    def test_blank_bom_and_tab(self):
        self.assertTrue(validate_csv("\ufeffa\tb\n001\t2\n", "\t")["valid"])
        self.assertEqual(validate_csv("\na,b\n\n1,2\n")["blank_line_count"], 2)

    def test_invalid_inputs_and_limits(self):
        for text, delimiter in [(None, ","), ("a", ""), ("a", "\n"), ("x" * (5 * 1024 * 1024 + 1), ",")]:
            with self.subTest(delimiter=delimiter):
                with self.assertRaises(ValueError):
                    validate_csv(text, delimiter)

    def test_truncated_error_report_still_invalid(self):
        result = validate_csv("a,b\n" + "1\n" * 120)
        self.assertEqual(result["error_count"], 120)
        self.assertEqual(len(result["errors"]), 100)
        self.assertFalse(result["valid"])
        self.assertTrue(result["report_truncated"])

    def test_notebook_contains_same_implementation(self):
        data = json.loads(Path(__file__).with_name("notebook.ipynb").read_text(encoding="utf-8"))
        source = "".join(data["cells"][1]["source"])
        self.assertEqual(source, Path(__file__).with_name("tool.py").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
