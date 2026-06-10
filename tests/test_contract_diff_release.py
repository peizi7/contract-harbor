import copy
import unittest

from contract_harbor.config import load_contract, normalize_contract
from contract_harbor.engine.contract_diff import classify_compatibility, diff_contracts
from contract_harbor.engine.release_notes import build_contract_release_notes
from tests.helpers import EXAMPLES


class ContractDiffTests(unittest.TestCase):
    def test_added_optional_column_requires_review(self):
        old = load_contract(str(EXAMPLES / "order_contract.json"))
        payload = old.to_dict()
        payload["columns"].append({"name": "channel", "kind": "string", "required": False})
        new = normalize_contract(payload)
        diff = diff_contracts(old, new)
        self.assertEqual(diff["compatibility"], "review")
        self.assertIn("channel", diff["added_columns"])

    def test_removed_column_is_breaking(self):
        old = load_contract(str(EXAMPLES / "order_contract.json"))
        payload = old.to_dict()
        payload["columns"] = payload["columns"][:-1]
        new = normalize_contract(payload)
        diff = diff_contracts(old, new)
        self.assertEqual(diff["compatibility"], "breaking")

    def test_changed_column_kind_is_breaking(self):
        old = load_contract(str(EXAMPLES / "order_contract.json"))
        payload = copy.deepcopy(old.to_dict())
        payload["columns"][0]["kind"] = "integer"
        new = normalize_contract(payload)
        diff = diff_contracts(old, new)
        self.assertEqual(diff["compatibility"], "breaking")

    def test_release_notes_include_sections(self):
        notes = build_contract_release_notes(
            {
                "compatibility": "review",
                "added_columns": ["channel"],
                "removed_columns": [],
                "changed_columns": [],
                "rule_changes": {"added": ["regex_check"], "removed": [], "common": ["type_check"]},
            }
        )
        self.assertIn("Contract Change Notes", notes)
        self.assertIn("Added Columns", notes)
        self.assertIn("regex_check", notes)

    def test_compatibility_helper_accepts_no_changes(self):
        self.assertEqual(classify_compatibility([], [], []), "compatible")


if __name__ == "__main__":
    unittest.main()

