import json
import unittest
from pathlib import Path

from contract_harbor.config import load_contract
from contract_harbor.engine.remediation import build_remediation_plan, suggest_for_finding
from contract_harbor.engine.service import ValidationService
from contract_harbor.engine.task_catalog import built_in_task_catalog
from contract_harbor.io import read_data_batch
from contract_harbor.models import Finding
from contract_harbor.storage import SnapshotStore
from contract_harbor.storage.quarantine import QuarantineStore
from tests.helpers import EXAMPLES, temp_dir


class IntegrationWorkflowTests(unittest.TestCase):
    def test_valid_workflow_can_update_snapshot_and_inspect_it(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(
                str(EXAMPLES / "order_contract.json"),
                str(EXAMPLES / "orders_valid.csv"),
                update_snapshot=True,
            )
            self.assertTrue(report.passed)
            inspected = service.inspect_contract(str(EXAMPLES / "order_contract.json"))
            self.assertEqual(inspected["snapshot"]["dataset"], "partner_orders")
            self.assertIn("order_id", inspected["snapshot"]["columns"])

    def test_invalid_workflow_can_be_quarantined_with_metadata(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            paths = QuarantineStore(directory).quarantine(report)
            self.assertTrue(Path(paths["data"]).exists())
            self.assertTrue(Path(paths["metadata"]).exists())
            payload = json.loads(Path(paths["metadata"]).read_text(encoding="utf-8"))
            self.assertFalse(payload["passed"])

    def test_remediation_plan_matches_report_findings(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            plan = build_remediation_plan(report)
            codes = {item["code"] for item in plan}
            self.assertIn("invalid_type", codes)
            self.assertIn("duplicate_key", codes)
            self.assertTrue(all(item["suggestion"] for item in plan))

    def test_unknown_finding_has_generic_remediation(self):
        suggestion = suggest_for_finding(Finding("unknown_code", "unknown"))
        self.assertIn("Review", suggestion)

    def test_snapshot_compare_reports_added_and_removed_columns(self):
        with temp_dir() as directory:
            contract = load_contract(str(EXAMPLES / "order_contract.json"))
            batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
            store = SnapshotStore(directory)
            store.save_schema(contract, batch)
            comparison = store.compare_columns(contract, ["order_id", "new_column"])
            self.assertIn("new_column", comparison["added"])
            self.assertIn("customer_id", comparison["removed"])

    def test_task_catalog_contains_multiple_task_types(self):
        tasks = built_in_task_catalog()
        categories = {task.category for task in tasks}
        self.assertGreaterEqual(len(tasks), 5)
        self.assertIn("bug_fix", categories)
        self.assertIn("feature", categories)
        self.assertIn("api_change", categories)

    def test_task_catalog_entries_are_serializable(self):
        payload = [task.to_dict() for task in built_in_task_catalog()]
        encoded = json.dumps(payload)
        self.assertIn("likely_files", encoded)
        self.assertIn("verification", encoded)

    def test_inspect_contract_reports_history_after_validation(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            inspected = service.inspect_contract(str(EXAMPLES / "order_contract.json"))
            self.assertEqual(len(inspected["history"]), 1)
            self.assertEqual(inspected["rules"][0], "required_columns")

    def test_jsonl_workflow_uses_same_contract_rules(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.jsonl"))
            self.assertTrue(report.passed)
            self.assertEqual(report.file_format, "jsonl")
            self.assertEqual(report.row_count, 2)

    def test_report_summary_decision_is_reject_for_invalid_workflow(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            self.assertEqual(report.summary["decision"]["status"], "reject")
            self.assertTrue(report.summary["decision"]["blockers"])

    def test_report_summary_decision_is_accept_for_valid_workflow(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            self.assertEqual(report.summary["decision"]["status"], "accept")
            self.assertEqual(report.summary["decision"]["blockers"], [])

    def test_profile_is_embedded_in_service_report(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            profile = report.summary["profile"]
            self.assertEqual(profile["row_count"], 3)
            self.assertEqual(profile["column_count"], 6)
            self.assertTrue(profile["columns"])


if __name__ == "__main__":
    unittest.main()

