from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List


Record = Dict[str, Any]


@dataclass
class DataBatch:
    path: Path
    format_name: str
    records: List[Record]
    columns: List[str]
    byte_size: int
    modified_epoch: float
    warnings: List[str] = field(default_factory=list)

    @property
    def row_count(self) -> int:
        return len(self.records)

    def iter_values(self, column: str) -> Iterable[Any]:
        for record in self.records:
            yield record.get(column)

    def preview(self, limit: int = 5) -> List[Record]:
        return self.records[:limit]

