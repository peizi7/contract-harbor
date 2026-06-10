import json
from pathlib import Path
from typing import Dict, List

from contract_harbor.models import Contract, DataBatch
from contract_harbor.storage.paths import default_state_dir, safe_name


class SnapshotStore:
    def __init__(self, root: Path = None):
        self.root = Path(root) if root else default_state_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    def snapshot_path(self, contract: Contract) -> Path:
        return self.root / ("%s-%s-schema.json" % (safe_name(contract.dataset), safe_name(contract.version)))

    def save_schema(self, contract: Contract, batch: DataBatch) -> Path:
        payload = {
            "contract": contract.name,
            "version": contract.version,
            "dataset": contract.dataset,
            "columns": list(batch.columns),
            "format": batch.format_name,
            "row_count": batch.row_count,
        }
        path = self.snapshot_path(contract)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return path

    def load_schema(self, contract: Contract) -> Dict[str, object]:
        path = self.snapshot_path(contract)
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def compare_columns(self, contract: Contract, columns: List[str]) -> Dict[str, List[str]]:
        previous = self.load_schema(contract)
        previous_columns = set(previous.get("columns", []))
        current_columns = set(columns)
        return {
            "added": sorted(current_columns - previous_columns),
            "removed": sorted(previous_columns - current_columns),
        }
