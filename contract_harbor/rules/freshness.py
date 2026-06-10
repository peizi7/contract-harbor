import time
from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule


class FreshnessRule(ValidationRule):
    name = "freshness"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        max_age_hours = int(self.spec.options.get("max_age_hours", contract.freshness_hours))
        age_hours = (time.time() - batch.modified_epoch) / 3600.0
        findings: List[Finding] = []
        if age_hours > max_age_hours:
            findings.append(
                Finding(
                    code="stale_file",
                    message="File age %.2f hours exceeds limit %s" % (age_hours, max_age_hours),
                    severity=self.spec.severity,
                )
            )
        return self.result(not findings, findings, {"age_hours": round(age_hours, 3), "max_age_hours": max_age_hours})

