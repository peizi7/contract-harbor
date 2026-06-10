from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class RequiredColumnsRule(ValidationRule):
    name = "required_columns"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        actual = set(batch.columns)
        findings: List[Finding] = []
        for column in contract.required_columns():
            if column not in actual:
                findings.append(
                    Finding(
                        code="missing_required_column",
                        message="Required column '%s' is missing" % column,
                        severity=self.spec.severity,
                        column=column,
                    )
                )
        return self.result(
            passed=not findings,
            findings=findings,
            metrics={"expected": len(contract.required_columns()), "actual": len(actual)},
        )

