import unittest

from contract_harbor.config import load_contract
from contract_harbor.engine.lineage_builder import build_lineage, lineage_impact
from contract_harbor.engine.sampler import deterministic_sample, failing_record_sample, stable_record_key, summarize_sample
from contract_harbor.io import read_data_batch
from tests.helpers import EXAMPLES


class SamplerAndLineageTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract(str(EXAMPLES / "order_contract.json"))
        self.batch = read_data_batch(str(EXAMPLES / "orders_valid.csv"))

    def test_stable_record_key_is_repeatable(self):
        first = stable_record_key(self.batch.records[0])
        second = stable_record_key(dict(reversed(list(self.batch.records[0].items()))))
        self.assertEqual(first, second)

    def test_deterministic_sample_respects_size(self):
        sample = deterministic_sample(self.batch, size=2)
        self.assertEqual(len(sample), 2)
        self.assertEqual(sample, deterministic_sample(self.batch, size=2))

    def test_failing_record_sample_uses_one_based_rows(self):
        sample = failing_record_sample(self.batch, [1, 3], size=10)
        self.assertEqual(sample[0]["order_id"], "O-1001")
        self.assertEqual(sample[1]["order_id"], "O-1003")

    def test_summarize_sample_truncates_long_values(self):
        summary = summarize_sample([{"value": "x" * 100}])
        self.assertTrue(str(summary[0]["value"]).endswith("..."))

    def test_build_lineage_contains_file_and_warehouse(self):
        graph = build_lineage(self.contract, self.batch)
        payload = graph.to_dict()
        node_names = {node["name"] for node in payload["nodes"]}
        self.assertIn(str(self.batch.path), node_names)
        self.assertIn("partner_orders_warehouse", node_names)

    def test_lineage_impact_walks_downstream_edges(self):
        graph = build_lineage(self.contract, self.batch)
        impacted = lineage_impact(graph, str(self.batch.path))
        self.assertIn("partner_orders_staging", impacted)
        self.assertIn("partner_orders_warehouse", impacted)


if __name__ == "__main__":
    unittest.main()

