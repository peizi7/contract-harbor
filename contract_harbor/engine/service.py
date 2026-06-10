from pathlib import Path
from typing import Optional

from contract_harbor.config import load_contract
from contract_harbor.engine.context import ValidationContext
from contract_harbor.engine.evaluator import ContractEvaluator
from contract_harbor.engine.reporter import write_report
from contract_harbor.errors import ValidationExecutionError
from contract_harbor.io import read_data_batch
from contract_harbor.models import ValidationReport
from contract_harbor.storage import HistoryStore, SnapshotStore


class ValidationService:
    def __init__(self, state_dir: Optional[str] = None):
        root = Path(state_dir) if state_dir else None
        self.history = HistoryStore(root)
        self.snapshots = SnapshotStore(root)
        self.evaluator = ContractEvaluator()

    def validate(
        self,
        contract_path: str,
        data_path: str,
        output_path: Optional[str] = None,
        update_snapshot: bool = False,
        max_rows: int = 10000,
    ) -> ValidationReport:
        contract = load_contract(contract_path)
        batch = read_data_batch(data_path, max_rows=max_rows)
        if batch.format_name not in contract.allowed_formats:
            raise ValidationExecutionError("Format '%s' is not allowed by contract" % batch.format_name)
        context = ValidationContext(contract=contract, batch=batch, update_snapshot=update_snapshot)
        report = self.evaluator.evaluate(context)
        self.history.append(report)
        if update_snapshot and report.passed:
            self.snapshots.save_schema(contract, batch)
        if output_path:
            write_report(report, output_path)
        return report

    def inspect_contract(self, contract_path: str):
        contract = load_contract(contract_path)
        return {
            "contract": contract.to_dict(),
            "rules": [rule.name for rule in contract.enabled_rules()],
            "history": self.history.load(contract.dataset),
            "snapshot": self.snapshots.load_schema(contract),
        }

