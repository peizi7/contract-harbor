from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    kind: str
    required: bool = True
    nullable: bool = False
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    enum: List[str] = field(default_factory=list)
    pii: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "kind": self.kind,
            "required": self.required,
            "nullable": self.nullable,
            "minimum": self.minimum,
            "maximum": self.maximum,
            "enum": list(self.enum),
            "pii": self.pii,
        }


@dataclass(frozen=True)
class RuleSpec:
    name: str
    enabled: bool = True
    severity: str = "error"
    options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "enabled": self.enabled,
            "severity": self.severity,
            "options": dict(self.options),
        }


@dataclass(frozen=True)
class Contract:
    name: str
    version: str
    dataset: str
    owner: str
    columns: List[ColumnSpec]
    rules: List[RuleSpec]
    freshness_hours: int = 24
    allowed_formats: List[str] = field(default_factory=lambda: ["csv", "jsonl"])
    metadata: Dict[str, Any] = field(default_factory=dict)

    def column_map(self) -> Dict[str, ColumnSpec]:
        return {column.name: column for column in self.columns}

    def required_columns(self) -> List[str]:
        return [column.name for column in self.columns if column.required]

    def enabled_rules(self) -> List[RuleSpec]:
        return [rule for rule in self.rules if rule.enabled]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "dataset": self.dataset,
            "owner": self.owner,
            "freshness_hours": self.freshness_hours,
            "allowed_formats": list(self.allowed_formats),
            "columns": [column.to_dict() for column in self.columns],
            "rules": [rule.to_dict() for rule in self.rules],
            "metadata": dict(self.metadata),
        }

