import json
import unittest
from pathlib import Path

from contract_harbor.engine.service import ValidationService
from tests.helpers import EXAMPLES, temp_dir


class ServiceTests(unittest.TestCase):
    def test_valid_file_passes_and_writes_history(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            self.assertTrue(report.passed)
            history = service.history.load("partner_orders")
            self.assertEqual(len(history), 1)

    def test_invalid_file_returns_findings(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            self.assertFalse(report.passed)
            self.assertGreater(len(report.all_findings()), 1)

    def test_writes_json_report(self):
        with temp_dir() as directory:
            output = Path(directory) / "report.json"
            service = ValidationService(directory)
            service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"), output_path=str(output))
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["dataset"], "partner_orders")


if __name__ == "__main__":
    unittest.main()

