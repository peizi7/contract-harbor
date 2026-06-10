import json
import unittest
from pathlib import Path

from contract_harbor.engine.reporter import report_to_json, report_to_markdown, write_report
from contract_harbor.engine.service import ValidationService
from contract_harbor.storage.history import HistoryStore
from tests.helpers import EXAMPLES, temp_dir


class ReporterHistoryTests(unittest.TestCase):
    def _report(self, directory):
        service = ValidationService(directory)
        return service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))

    def test_report_to_json_is_parseable(self):
        with temp_dir() as directory:
            payload = json.loads(report_to_json(self._report(directory)))
            self.assertEqual(payload["dataset"], "partner_orders")
            self.assertTrue(payload["passed"])

    def test_report_to_json_can_be_compact(self):
        with temp_dir() as directory:
            text = report_to_json(self._report(directory), pretty=False)
            self.assertNotIn("\n  ", text)
            self.assertIn("partner_orders", text)

    def test_report_to_markdown_lists_rules(self):
        with temp_dir() as directory:
            markdown = report_to_markdown(self._report(directory))
            self.assertIn("Contract Harbor Validation Report", markdown)
            self.assertIn("type_check", markdown)
            self.assertIn("Passed", markdown)

    def test_write_report_uses_markdown_suffix(self):
        with temp_dir() as directory:
            output = Path(directory) / "report.md"
            write_report(self._report(directory), str(output))
            self.assertIn("Validation Report", output.read_text(encoding="utf-8"))

    def test_write_report_defaults_to_json_for_unknown_suffix(self):
        with temp_dir() as directory:
            output = Path(directory) / "report.out"
            write_report(self._report(directory), str(output))
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["score"], 100)

    def test_history_load_returns_recent_limit(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            for _ in range(3):
                service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            rows = HistoryStore(Path(directory)).load("partner_orders", limit=2)
            self.assertEqual(len(rows), 2)


if __name__ == "__main__":
    unittest.main()

