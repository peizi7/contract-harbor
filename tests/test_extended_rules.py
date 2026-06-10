import unittest
from pathlib import Path

from contract_harbor.config import load_contract
from contract_harbor.io import read_data_batch
from contract_harbor.models import RuleSpec
from contract_harbor.rules import CompletenessRule, FileSizeRule, RegexCheckRule, RowCountRule
from tests.helpers import EXAMPLES, temp_dir, write_text


class ExtendedRuleTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract(str(EXAMPLES / "order_contract.json"))
        self.valid_batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        self.invalid_batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))

    def test_completeness_passes_valid_data(self):
        result = CompletenessRule(RuleSpec("completeness", options={"threshold": 1.0})).evaluate(
            self.contract, self.valid_batch
        )
        self.assertTrue(result.passed)
        self.assertEqual(result.metrics["order_id"], 1.0)

    def test_completeness_finds_sparse_required_column(self):
        result = CompletenessRule(RuleSpec("completeness", options={"threshold": 0.9})).evaluate(
            self.contract, self.invalid_batch
        )
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "completeness_below_threshold")

    def test_file_size_rule_passes_inside_bounds(self):
        result = FileSizeRule(RuleSpec("file_size", options={"minimum_bytes": 1, "maximum_bytes": 10000})).evaluate(
            self.contract, self.valid_batch
        )
        self.assertTrue(result.passed)
        self.assertGreater(result.metrics["byte_size"], 1)

    def test_file_size_rule_flags_too_small_file(self):
        result = FileSizeRule(RuleSpec("file_size", options={"minimum_bytes": 999999})).evaluate(
            self.contract, self.valid_batch
        )
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "file_size_below_minimum")

    def test_row_count_rule_flags_low_count(self):
        result = RowCountRule(RuleSpec("row_count", options={"minimum": 10})).evaluate(self.contract, self.valid_batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "row_count_below_minimum")

    def test_row_count_rule_flags_high_count(self):
        result = RowCountRule(RuleSpec("row_count", options={"maximum": 1})).evaluate(self.contract, self.valid_batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "row_count_above_maximum")

    def test_regex_rule_passes_configured_identifiers(self):
        result = RegexCheckRule(
            RuleSpec("regex_check", options={"patterns": {"order_id": r"^O-[0-9]{4}$"}})
        ).evaluate(self.contract, self.valid_batch)
        self.assertTrue(result.passed)
        self.assertEqual(result.metrics["checked_values"], 3)

    def test_regex_rule_finds_bad_identifier(self):
        with temp_dir() as directory:
            path = Path(directory) / "bad.csv"
            write_text(
                path,
                "order_id,customer_id,order_total,currency,placed_at,is_priority\n"
                "BAD,C-2001,10,USD,2026-06-09T10:15:00,true\n",
            )
            batch = read_data_batch(str(path))
            result = RegexCheckRule(
                RuleSpec("regex_check", options={"patterns": {"order_id": r"^O-[0-9]{4}$"}})
            ).evaluate(self.contract, batch)
            self.assertFalse(result.passed)
            self.assertEqual(result.findings[0].code, "regex_mismatch")


if __name__ == "__main__":
    unittest.main()

