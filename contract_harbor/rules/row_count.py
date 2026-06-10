from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class RowCountRule(ValidationRule):
    name = "row_count"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        minimum = self.spec.options.get("minimum")
        maximum = self.spec.options.get("maximum")
        findings: List[Finding] = []
        if minimum is not None and batch.row_count < int(minimum):
            findings.append(
                Finding(
                    code="row_count_below_minimum",
                    message="Row count %s is below minimum %s" % (batch.row_count, minimum),
                    severity=self.spec.severity,
                )
            )
        if maximum is not None and batch.row_count > int(maximum):
            findings.append(
                Finding(
                    code="row_count_above_maximum",
                    message="Row count %s is above maximum %s" % (batch.row_count, maximum),
                    severity=self.spec.severity,
                )
            )
        return self.result(not findings, findings, {"row_count": batch.row_count, "minimum": minimum, "maximum": maximum})

