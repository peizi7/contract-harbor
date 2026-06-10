import unittest

from contract_harbor.config import load_contract
from contract_harbor.engine.policy import AcceptancePolicy
from contract_harbor.engine.profiler import profile_batch, profile_to_column_map
from contract_harbor.engine.service import ValidationService
from contract_harbor.io import read_data_batch
from tests.helpers import EXAMPLES, temp_dir


class ProfilerAndPolicyTests(unittest.TestCase):
    def test_profile_infers_numeric_and_boolean_columns(self):
        batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
        profile = profile_batch(batch)
        columns = profile_to_column_map(profile)
        self.assertEqual(columns["order_total"].observed_type, "number")
        self.assertEqual(columns["is_priority"].observed_type, "boolean")
        self.assertEqual(columns["order_total"].distinct, 3)

    def test_profile_records_blank_rate(self):
        batch = read_data_batch(str(EXAMPLES / "orders_invalid.csv"))
        profile = profile_batch(batch)
        columns = profile_to_column_map(profile)
        self.assertGreater(columns["customer_id"].blank_rate, 0)

    def test_acceptance_policy_accepts_clean_report(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            decision = AcceptancePolicy().decide(report)
            self.assertEqual(decision.status, "accept")

    def test_acceptance_policy_rejects_error_report(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_invalid.csv"))
            decision = AcceptancePolicy().decide(report)
            self.assertEqual(decision.status, "reject")
            self.assertIn("invalid_type", decision.blockers)

    def test_report_summary_contains_profile_and_decision(self):
        with temp_dir() as directory:
            service = ValidationService(directory)
            report = service.validate(str(EXAMPLES / "order_contract.json"), str(EXAMPLES / "orders_valid.csv"))
            self.assertIn("profile", report.summary)
            self.assertIn("decision", report.summary)


if __name__ == "__main__":
    unittest.main()

