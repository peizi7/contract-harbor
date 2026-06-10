import unittest

from contract_harbor.config import load_contract
from contract_harbor.errors import ContractLoadError
from tests.helpers import EXAMPLES


class ConfigTests(unittest.TestCase):
    def test_loads_example_contract(self):
        contract = load_contract(str(EXAMPLES / "order_contract.json"))
        self.assertEqual(contract.name, "daily_order_feed")
        self.assertEqual(contract.dataset, "partner_orders")
        self.assertGreaterEqual(len(contract.columns), 6)
        self.assertIn("order_id", contract.required_columns())

    def test_rejects_missing_file(self):
        with self.assertRaises(ContractLoadError):
            load_contract(str(EXAMPLES / "missing.json"))


if __name__ == "__main__":
    unittest.main()

