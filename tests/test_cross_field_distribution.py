import unittest
from pathlib import Path

from contract_harbor.config import load_contract
from contract_harbor.io import read_data_batch
from contract_harbor.models import RuleSpec
from contract_harbor.rules.cross_field import CrossFieldRule
from contract_harbor.rules.distribution_shift import DistributionShiftRule
from tests.helpers import EXAMPLES, temp_dir, write_text


class CrossFieldAndDistributionTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract(str(EXAMPLES / "order_contract.json"))

    def _batch(self, content):
        directory = temp_dir()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "metrics.csv"
        write_text(path, content)
        return read_data_batch(str(path))

    def test_cross_field_passes_when_left_is_lower(self):
        batch = self._batch("order_id,customer_id,order_total,currency,placed_at,is_priority,net,gross\n"
                            "O-1001,C-2001,10,USD,2026-06-09T10:15:00,true,9,10\n")
        result = CrossFieldRule(
            RuleSpec("cross_field", options={"checks": [{"left": "net", "right": "gross", "operator": "<="}]})
        ).evaluate(self.contract, batch)
        self.assertTrue(result.passed)

    def test_cross_field_reports_violation(self):
        batch = self._batch("order_id,customer_id,order_total,currency,placed_at,is_priority,net,gross\n"
                            "O-1001,C-2001,10,USD,2026-06-09T10:15:00,true,12,10\n")
        result = CrossFieldRule(
            RuleSpec("cross_field", options={"checks": [{"left": "net", "right": "gross", "operator": "<="}]})
        ).evaluate(self.contract, batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "cross_field_violation")

    def test_distribution_shift_passes_within_tolerance(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = DistributionShiftRule(
            RuleSpec("distribution_shift", options={"baselines": {"order_total": 240}, "relative_tolerance": 2.0})
        ).evaluate(self.contract, batch)
        self.assertTrue(result.passed)

    def test_distribution_shift_fails_outside_tolerance(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = DistributionShiftRule(
            RuleSpec("distribution_shift", options={"baselines": {"order_total": 1}, "relative_tolerance": 0.1})
        ).evaluate(self.contract, batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "distribution_shift")

    def test_cross_field_ignores_non_numeric_values(self):
        batch = self._batch("order_id,customer_id,order_total,currency,placed_at,is_priority,net,gross\n"
                            "O-1001,C-2001,10,USD,2026-06-09T10:15:00,true,n/a,10\n")
        result = CrossFieldRule(
            RuleSpec("cross_field", options={"checks": [{"left": "net", "right": "gross", "operator": "<="}]})
        ).evaluate(self.contract, batch)
        self.assertTrue(result.passed)


if __name__ == "__main__":
    unittest.main()

