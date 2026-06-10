from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


SENSITIVE_HINTS = {"ssn", "password", "token", "secret", "credit_card", "card_number"}


class PiiGuardRule(ValidationRule):
    name = "pii_guard"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        allowed_pii = {column.name for column in contract.columns if column.pii}
        declared = set(contract.column_map().keys())
        findings: List[Finding] = []
        for column in batch.columns:
            lower = column.lower()
            if column in allowed_pii:
                continue
            if column not in declared and any(hint in lower for hint in SENSITIVE_HINTS):
                findings.append(
                    Finding(
                        code="unexpected_sensitive_column",
                        message="Unexpected sensitive-looking column '%s'" % column,
                        severity=self.spec.severity,
                        column=column,
                    )
                )
        return self.result(not findings, findings, {"allowed_pii_columns": sorted(allowed_pii)})

