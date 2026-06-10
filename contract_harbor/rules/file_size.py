from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class FileSizeRule(ValidationRule):
    name = "file_size"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        minimum = self.spec.options.get("minimum_bytes")
        maximum = self.spec.options.get("maximum_bytes")
        findings: List[Finding] = []
        if minimum is not None and batch.byte_size < int(minimum):
            findings.append(
                Finding(
                    code="file_size_below_minimum",
                    message="File size %s is below minimum %s" % (batch.byte_size, minimum),
                    severity=self.spec.severity,
                )
            )
        if maximum is not None and batch.byte_size > int(maximum):
            findings.append(
                Finding(
                    code="file_size_above_maximum",
                    message="File size %s is above maximum %s" % (batch.byte_size, maximum),
                    severity=self.spec.severity,
                )
            )
        return self.result(not findings, findings, {"byte_size": batch.byte_size})

