from typing import Dict, List, Tuple

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class UniquenessRule(ValidationRule):
    name = "uniqueness"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        key_columns = self.spec.options.get("columns") or contract.metadata.get("primary_key") or []
        if isinstance(key_columns, str):
            key_columns = [key_columns]
        findings: List[Finding] = []
        if not key_columns:
            return self.result(True, metrics={"skipped": "no key columns configured"})
        seen: Dict[Tuple[object, ...], int] = {}
        for row_index, record in enumerate(batch.records, start=1):
            key = tuple(record.get(column) for column in key_columns)
            if key in seen:
                findings.append(
                    Finding(
                        code="duplicate_key",
                        message="Duplicate key %s first seen at row %s" % (key, seen[key]),
                        severity=self.spec.severity,
                        row=row_index,
                        column=",".join(key_columns),
                        value="|".join(str(item) for item in key),
                    )
                )
            else:
                seen[key] = row_index
        return self.result(not findings, findings, {"key_columns": key_columns, "unique_keys": len(seen)})

