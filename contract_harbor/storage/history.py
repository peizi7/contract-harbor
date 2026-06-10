import json
from pathlib import Path
from typing import Dict, List

from contract_harbor.models import ValidationReport
from contract_harbor.storage.paths import default_state_dir, safe_name


class HistoryStore:
    def __init__(self, root: Path = None):
        self.root = Path(root) if root else default_state_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    def append(self, report: ValidationReport) -> Path:
        path = self.root / ("%s-history.jsonl" % safe_name(report.dataset))
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(report.to_dict(), sort_keys=True) + "\n")
        return path

    def load(self, dataset: str, limit: int = 20) -> List[Dict[str, object]]:
        path = self.root / ("%s-history.jsonl" % safe_name(dataset))
        if not path.exists():
            return []
        rows: List[Dict[str, object]] = []
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line))
        return rows[-limit:]
