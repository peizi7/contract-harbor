from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class SchemaDriftRule(ValidationRule):
    name = "schema_drift"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        expected = set(contract.column_map().keys())
        actual = set(batch.columns)
        findings: List[Finding] = []
        allow_extra = bool(self.spec.options.get("allow_extra_columns", False))
        for column in sorted(expected - actual):
            findings.append(
                Finding(
                    code="contract_column_absent",
                    message="Contract column '%s' is not present in data" % column,
                    severity=self.spec.severity,
                    column=column,
                )
            )
        if not allow_extra:
            for column in sorted(actual - expected):
                findings.append(
                    Finding(
                        code="unexpected_column",
                        message="Data contains unexpected column '%s'" % column,
                        severity=self.spec.severity,
                        column=column,
                    )
                )
        return self.result(
            not findings,
            findings,
            {"expected_columns": len(expected), "actual_columns": len(actual), "allow_extra_columns": allow_extra},
        )

