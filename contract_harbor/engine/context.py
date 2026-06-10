from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from contract_harbor.models import Contract, DataBatch


@dataclass
class ValidationContext:
    contract: Contract
    batch: DataBatch
    report_dir: Optional[Path] = None
    update_snapshot: bool = False

    def storage_key(self) -> str:
        clean_dataset = self.contract.dataset.replace("/", "_").replace(" ", "_")
        return "%s-%s" % (clean_dataset, self.contract.version)

