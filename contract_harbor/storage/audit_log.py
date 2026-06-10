import json
from pathlib import Path
from typing import List

from contract_harbor.models.audit import AuditEvent
from contract_harbor.storage.paths import default_state_dir, safe_name


class AuditLog:
    def __init__(self, root: Path = None):
        self.root = Path(root) if root else default_state_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, dataset: str) -> Path:
        return self.root / ("%s-audit.jsonl" % safe_name(dataset))

    def append(self, event: AuditEvent) -> Path:
        path = self._path(event.dataset)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event.to_dict(), sort_keys=True) + "\n")
        return path

    def read(self, dataset: str, limit: int = 50) -> List[dict]:
        path = self._path(dataset)
        if not path.exists():
            return []
        rows: List[dict] = []
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line))
        return rows[-limit:]

    def filter_by_type(self, dataset: str, event_type: str) -> List[dict]:
        return [row for row in self.read(dataset, limit=1000) if row.get("event_type") == event_type]

