from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class AcceptedColumnsRule(ValidationRule):
    name = "accepted_columns"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        optional = set(self.spec.options.get("optional", []))
        expected = set(contract.column_map().keys()) | optional
        findings: List[Finding] = []
        for column in batch.columns:
            if column not in expected:
                findings.append(
                    Finding(
                        code="column_not_accepted",
                        message="Column '%s' is not accepted by contract policy" % column,
                        severity=self.spec.severity,
                        column=column,
                    )
                )
        return self.result(not findings, findings, {"accepted_columns": len(expected)})

