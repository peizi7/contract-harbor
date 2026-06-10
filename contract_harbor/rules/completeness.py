from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import is_blank


class CompletenessRule(ValidationRule):
    name = "completeness"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        threshold = float(self.spec.options.get("threshold", 0.95))
        columns = self.spec.options.get("columns") or contract.required_columns()
        findings: List[Finding] = []
        metrics = {}
        for column in columns:
            if column not in batch.columns:
                continue
            values = list(batch.iter_values(column))
            if not values:
                completeness = 0.0
            else:
                present = sum(1 for value in values if not is_blank(value))
                completeness = present / float(len(values))
            metrics[column] = round(completeness, 6)
            if completeness < threshold:
                findings.append(
                    Finding(
                        code="completeness_below_threshold",
                        message="Column '%s' completeness %.3f is below %.3f" % (column, completeness, threshold),
                        severity=self.spec.severity,
                        column=column,
                    )
                )
        return self.result(not findings, findings, metrics)

