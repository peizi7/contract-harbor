import unittest
from pathlib import Path

from contract_harbor.config import load_contract
from contract_harbor.io import read_data_batch
from contract_harbor.models import RuleSpec
from contract_harbor.rules.accepted_columns import AcceptedColumnsRule
from contract_harbor.rules.monotonic_time import MonotonicTimeRule
from tests.helpers import EXAMPLES, temp_dir, write_text


class RemainingRuleTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract(str(EXAMPLES / "order_contract.json"))

    def test_accepted_columns_passes_declared_schema(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = AcceptedColumnsRule(RuleSpec("accepted_columns")).evaluate(self.contract, batch)
        self.assertTrue(result.passed)
        self.assertEqual(result.metrics["accepted_columns"], 6)

    def test_accepted_columns_allows_configured_optional_column(self):
        with temp_dir() as directory:
            path = Path(directory) / "optional.csv"
            write_text(
                path,
                "order_id,customer_id,order_total,currency,placed_at,is_priority,load_id\n"
                "O-1001,C-2001,10,USD,2026-06-09T10:15:00,true,L1\n",
            )
            batch = read_data_batch(str(path))
            result = AcceptedColumnsRule(
                RuleSpec("accepted_columns", options={"optional": ["load_id"]})
            ).evaluate(self.contract, batch)
            self.assertTrue(result.passed)

    def test_accepted_columns_rejects_unexpected_column(self):
        batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))
        result = AcceptedColumnsRule(RuleSpec("accepted_columns")).evaluate(self.contract, batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "column_not_accepted")

    def test_monotonic_time_passes_sorted_rows(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = MonotonicTimeRule(
            RuleSpec("monotonic_time", options={"column": "placed_at"})
        ).evaluate(self.contract, batch)
        self.assertTrue(result.passed)
        self.assertEqual(result.metrics["checked_values"], 3)

    def test_monotonic_time_reports_reversed_rows(self):
        with temp_dir() as directory:
            path = Path(directory) / "reversed.csv"
            write_text(
                path,
                "order_id,customer_id,order_total,currency,placed_at,is_priority\n"
                "O-1001,C-2001,10,USD,2026-06-09T11:15:00,true\n"
                "O-1002,C-2002,10,USD,2026-06-09T10:15:00,true\n",
            )
            batch = read_data_batch(str(path))
            result = MonotonicTimeRule(
                RuleSpec("monotonic_time", options={"column": "placed_at"})
            ).evaluate(self.contract, batch)
            self.assertFalse(result.passed)
            self.assertEqual(result.findings[0].code, "timestamp_not_monotonic")

    def test_monotonic_time_skips_when_no_column_configured(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = MonotonicTimeRule(RuleSpec("monotonic_time")).evaluate(self.contract, batch)
        self.assertTrue(result.passed)
        self.assertIn("skipped", result.metrics)

    def test_accepted_columns_reports_all_unexpected_columns(self):
        batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))
        result = AcceptedColumnsRule(RuleSpec("accepted_columns")).evaluate(self.contract, batch)
        columns = [finding.column for finding in result.findings]
        self.assertEqual(columns, ["secret_token"])
        self.assertEqual(result.metrics["accepted_columns"], 6)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].severity, "error")


if __name__ == "__main__":
    unittest.main()
