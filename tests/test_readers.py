import unittest

from contract_harbor.io import detect_format, read_data_batch
from tests.helpers import EXAMPLES


class ReaderTests(unittest.TestCase):
    def test_detects_supported_formats(self):
        self.assertEqual(detect_format("sample.csv"), "csv")
        self.assertEqual(detect_format("sample.jsonl"), "jsonl")

    def test_reads_csv_batch(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        self.assertEqual(batch.format_name, "csv")
        self.assertEqual(batch.row_count, 3)
        self.assertIn("order_total", batch.columns)

    def test_reads_jsonl_batch(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.jsonl"))
        self.assertEqual(batch.format_name, "jsonl")
        self.assertEqual(batch.row_count, 2)
        self.assertIn("currency", batch.columns)


if __name__ == "__main__":
    unittest.main()

