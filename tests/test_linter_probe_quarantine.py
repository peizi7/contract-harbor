import unittest

from contract_harbor.config import load_contract, normalize_contract
from contract_harbor.config.linter import lint_contract
from contract_harbor.engine.service import ValidationService
from contract_harbor.io.probe import probe_file
from contract_harbor.storage.quarantine import QuarantineStore
from tests.helpers import EXAMPLES, temp_dir


class LinterProbeQuarantineTests(unittest.TestCase):
    def test_linter_accepts_example_contract_without_errors(self):
        contract = load_contract(str(EXAMPLES / "order_contract.json"))
        issues = lint_contract(contract)
        self.assertFalse([issue for issue in issues if issue["level"] == "error"])

    def test_linter_flags_invalid_range(self):
        contract = load_contract(str(EXAMPLES / "order_contract.json"))
        payload = contract.to_dict()
        payload["columns"][2]["minimum"] = 99
        payload["columns"][2]["maximum"] = 1
        broken = normalize_contract(payload)
        issues = lint_contract(broken)
        self.assertIn("invalid_range", {issue["code"] for issue in issues})

    def test_probe_file_reports_format_and_size(self):
        payload = probe_file(str(EXAMPLES / "orders_valid.csv"))
        self.assertEqual(payload["format"], "csv")
        self.assertGreater(payload["byte_size"], 0)
        self.assertFalse(payload["is_empty"])

    def test_quarantine_store_copies_failed_file_and_metadata(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            store = QuarantineStore(directory)
            paths = store.quarantine(report)
            self.assertTrue(paths["data"].endswith("orders_invalid.csv"))
            self.assertTrue(paths["metadata"].endswith(".report.json"))


if __name__ == "__main__":
    unittest.main()

