from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class ColumnProfile:
    name: str
    observed_type: str
    total: int
    blanks: int
    distinct: int
    examples: List[Any] = field(default_factory=list)
    minimum: Any = None
    maximum: Any = None

    @property
    def blank_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return self.blanks / float(self.total)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "observed_type": self.observed_type,
            "total": self.total,
            "blanks": self.blanks,
            "blank_rate": round(self.blank_rate, 6),
            "distinct": self.distinct,
            "examples": list(self.examples),
            "minimum": self.minimum,
            "maximum": self.maximum,
        }


@dataclass
class BatchProfile:
    row_count: int
    column_count: int
    columns: List[ColumnProfile]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "row_count": self.row_count,
            "column_count": self.column_count,
            "columns": [column.to_dict() for column in self.columns],
        }

