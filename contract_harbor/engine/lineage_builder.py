from contract_harbor.models import Contract, DataBatch
from contract_harbor.models.lineage import LineageEdge, LineageGraph, LineageNode


def build_lineage(contract: Contract, batch: DataBatch) -> LineageGraph:
    graph = LineageGraph()
    source_name = contract.metadata.get("source", "external_file")
    staging_name = "%s_staging" % contract.dataset
    warehouse_name = "%s_warehouse" % contract.dataset
    graph.add_node(LineageNode(source_name, "source", contract.owner))
    graph.add_node(LineageNode(str(batch.path), "file", contract.owner, {"format": batch.format_name}))
    graph.add_node(LineageNode(staging_name, "staging_table", contract.owner))
    graph.add_node(LineageNode(warehouse_name, "warehouse_table", contract.owner))
    graph.add_edge(LineageEdge(source_name, str(batch.path), "exports"))
    graph.add_edge(LineageEdge(str(batch.path), staging_name, "validated_into"))
    graph.add_edge(LineageEdge(staging_name, warehouse_name, "loaded_into"))
    for column in contract.columns:
        column_node = "%s.%s" % (warehouse_name, column.name)
        graph.add_node(LineageNode(column_node, "column", contract.owner, {"kind": column.kind}))
        graph.add_edge(LineageEdge(warehouse_name, column_node, "contains"))
    return graph


def lineage_impact(graph: LineageGraph, changed_column: str):
    impacted = []
    frontier = [changed_column]
    seen = set()
    while frontier:
        current = frontier.pop(0)
        if current in seen:
            continue
        seen.add(current)
        downstream = graph.downstream_of(current)
        impacted.extend(downstream)
        frontier.extend(downstream)
    return impacted

