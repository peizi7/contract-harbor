import json
import shutil
from pathlib import Path
from typing import Dict

from contract_harbor.models import ValidationReport
from contract_harbor.storage.paths import default_state_dir, safe_name


class QuarantineStore:
    def __init__(self, root: Path = None):
        self.root = Path(root) if root else default_state_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    def quarantine(self, report: ValidationReport) -> Dict[str, str]:
        source = Path(report.data_path)
        folder = self.root / "quarantine" / safe_name(report.dataset)
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / source.name
        metadata = folder / ("%s.report.json" % source.name)
        if source.exists():
            shutil.copy2(str(source), str(target))
        metadata.write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return {"data": str(target), "metadata": str(metadata)}

