import unittest

from contract_harbor.engine.registry import available_rules, build_rule
from contract_harbor.models import ColumnSpec, Contract, RuleSpec
from contract_harbor.models.lineage import LineageEdge, LineageGraph, LineageNode


class RegistryAndModelTests(unittest.TestCase):
    def test_available_rules_include_extended_rules(self):
        rules = available_rules()
        self.assertIn("regex_check", rules)
        self.assertIn("file_size", rules)
        self.assertIn("cross_field", rules)

    def test_build_rule_rejects_unknown_rule(self):
        with self.assertRaises(KeyError):
            build_rule(RuleSpec("missing_rule"))

    def test_column_spec_to_dict_preserves_enum(self):
        column = ColumnSpec("currency", "string", enum=["USD"])
        payload = column.to_dict()
        self.assertEqual(payload["enum"], ["USD"])
        self.assertFalse(payload["pii"])

    def test_contract_helpers_return_maps_and_enabled_rules(self):
        contract = Contract(
            name="test",
            version="1",
            dataset="dataset",
            owner="owner",
            columns=[ColumnSpec("id", "string"), ColumnSpec("note", "string", required=False)],
            rules=[RuleSpec("required_columns"), RuleSpec("type_check", enabled=False)],
        )
        self.assertEqual(contract.required_columns(), ["id"])
        self.assertEqual(list(contract.column_map().keys()), ["id", "note"])
        self.assertEqual([rule.name for rule in contract.enabled_rules()], ["required_columns"])

    def test_lineage_graph_avoids_duplicate_nodes(self):
        graph = LineageGraph()
        graph.add_node(LineageNode("a", "source"))
        graph.add_node(LineageNode("a", "source"))
        self.assertEqual(len(graph.nodes), 1)

    def test_lineage_graph_tracks_upstream_and_downstream(self):
        graph = LineageGraph()
        graph.add_edge(LineageEdge("a", "b", "feeds"))
        graph.add_edge(LineageEdge("b", "c", "feeds"))
        self.assertEqual(graph.downstream_of("a"), ["b"])
        self.assertEqual(graph.upstream_of("c"), ["b"])


if __name__ == "__main__":
    unittest.main()

