import unittest

from contract_harbor.config import load_contract
from contract_harbor.io import read_data_batch
from contract_harbor.storage import SnapshotStore
from tests.helpers import EXAMPLES, temp_dir


class StorageTests(unittest.TestCase):
    def test_snapshot_round_trip(self):
        with temp_dir() as directory:
            contract = load_contract(str(EXAMPLES / "order_contract.json"))
            batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))
            store = SnapshotStore(directory)
            store.save_schema(contract, batch)
            payload = store.load_schema(contract)
            self.assertEqual(payload["dataset"], "partner_orders")
            self.assertIn("order_id", payload["columns"])


if __name__ == "__main__":
    unittest.main()

