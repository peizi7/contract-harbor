from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class LineageNode:
    name: str
    kind: str
    owner: str = ""
    attributes: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        return {
            "name": self.name,
            "kind": self.kind,
            "owner": self.owner,
            "attributes": dict(self.attributes),
        }


@dataclass(frozen=True)
class LineageEdge:
    source: str
    target: str
    relation: str

    def to_dict(self) -> Dict[str, str]:
        return {"source": self.source, "target": self.target, "relation": self.relation}


@dataclass
class LineageGraph:
    nodes: List[LineageNode] = field(default_factory=list)
    edges: List[LineageEdge] = field(default_factory=list)

    def add_node(self, node: LineageNode) -> None:
        if node.name not in {existing.name for existing in self.nodes}:
            self.nodes.append(node)

    def add_edge(self, edge: LineageEdge) -> None:
        self.edges.append(edge)

    def downstream_of(self, name: str) -> List[str]:
        return [edge.target for edge in self.edges if edge.source == name]

    def upstream_of(self, name: str) -> List[str]:
        return [edge.source for edge in self.edges if edge.target == name]

    def to_dict(self) -> Dict[str, object]:
        return {
            "nodes": [node.to_dict() for node in self.nodes],
            "edges": [edge.to_dict() for edge in self.edges],
        }

