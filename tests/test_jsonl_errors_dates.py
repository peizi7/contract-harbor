import unittest
from pathlib import Path

from contract_harbor.errors import DataReadError
from contract_harbor.io import read_data_batch
from contract_harbor.utils.dates import parse_datetime
from contract_harbor.utils.types import coerce_value, is_blank
from tests.helpers import temp_dir, write_text


class JsonlErrorsAndDateTests(unittest.TestCase):
    def test_jsonl_reader_rejects_invalid_json(self):
        with temp_dir() as directory:
            path = Path(directory) / "bad.jsonl"
            write_text(path, "{bad json}\n")
            with self.assertRaises(DataReadError):
                read_data_batch(str(path))

    def test_jsonl_reader_rejects_non_object_line(self):
        with temp_dir() as directory:
            path = Path(directory) / "bad.jsonl"
            write_text(path, "[1, 2, 3]\n")
            with self.assertRaises(DataReadError):
                read_data_batch(str(path))

    def test_jsonl_reader_applies_row_limit(self):
        with temp_dir() as directory:
            path = Path(directory) / "rows.jsonl"
            write_text(path, '{"a": 1}\n{"a": 2}\n{"a": 3}\n')
            batch = read_data_batch(str(path), max_rows=2)
            self.assertEqual(batch.row_count, 2)
            self.assertTrue(batch.warnings)

    def test_parse_datetime_accepts_common_formats(self):
        self.assertIsNotNone(parse_datetime("2026-06-09"))
        self.assertIsNotNone(parse_datetime("2026/06/09"))
        self.assertIsNotNone(parse_datetime("2026-06-09T10:15:00Z"))

    def test_parse_datetime_returns_none_for_bad_value(self):
        self.assertIsNone(parse_datetime("not a date"))
        self.assertIsNone(parse_datetime(""))
        self.assertIsNone(parse_datetime(None))

    def test_type_coercion_handles_blank_values(self):
        self.assertTrue(is_blank(""))
        self.assertTrue(coerce_value("", "integer")[0])
        self.assertIsNone(coerce_value("", "integer")[1])

    def test_type_coercion_rejects_decimal_integer(self):
        ok, value = coerce_value("1.2", "integer")
        self.assertFalse(ok)
        self.assertEqual(value, "1.2")


if __name__ == "__main__":
    unittest.main()

