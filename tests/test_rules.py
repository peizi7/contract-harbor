import unittest

from contract_harbor.config import load_contract
from contract_harbor.io import read_data_batch
from contract_harbor.models import RuleSpec
from contract_harbor.rules import RangeCheckRule, TypeCheckRule, UniquenessRule
from tests.helpers import EXAMPLES


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract(str(EXAMPLES / "order_contract.json"))

    def test_type_rule_passes_valid_data(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        result = TypeCheckRule(RuleSpec("type_check")).evaluate(self.contract, batch)
        self.assertTrue(result.passed)

    def test_range_rule_finds_invalid_currency_and_total(self):
        batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))
        result = RangeCheckRule(RuleSpec("range_check")).evaluate(self.contract, batch)
        codes = {finding.code for finding in result.findings}
        self.assertIn("below_minimum", codes)
        self.assertIn("enum_violation", codes)

    def test_uniqueness_finds_duplicate_key(self):
        batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))
        result = UniquenessRule(RuleSpec("uniqueness", options={"columns": ["order_id"]})).evaluate(self.contract, batch)
        self.assertFalse(result.passed)
        self.assertEqual(result.findings[0].code, "duplicate_key")


if __name__ == "__main__":
    unittest.main()

