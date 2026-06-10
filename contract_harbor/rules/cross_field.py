from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import coerce_value, is_blank


class CrossFieldRule(ValidationRule):
    name = "cross_field"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        checks = self.spec.options.get("checks", [])
        findings: List[Finding] = []
        if not isinstance(checks, list):
            return self.result(False, [Finding("invalid_rule_options", "checks option must be a list", "error")])
        for check in checks:
            findings.extend(self._evaluate_check(batch, check))
        return self.result(not findings, findings, {"checks": len(checks)})

    def _evaluate_check(self, batch: DataBatch, check) -> List[Finding]:
        findings: List[Finding] = []
        left = check.get("left")
        right = check.get("right")
        operator = check.get("operator", "<=")
        if not left or not right:
            return findings
        for row_index, record in enumerate(batch.records, start=1):
            left_value = record.get(left)
            right_value = record.get(right)
            if is_blank(left_value) or is_blank(right_value):
                continue
            ok_left, left_number = coerce_value(left_value, "number")
            ok_right, right_number = coerce_value(right_value, "number")
            if not ok_left or not ok_right:
                continue
            if not self._compare(left_number, right_number, operator):
                findings.append(
                    Finding(
                        code="cross_field_violation",
                        message="Expected %s %s %s" % (left, operator, right),
                        severity=self.spec.severity,
                        row=row_index,
                        column="%s,%s" % (left, right),
                        value="%s,%s" % (left_value, right_value),
                    )
                )
        return findings

    def _compare(self, left: float, right: float, operator: str) -> bool:
        if operator == "<":
            return left < right
        if operator == "<=":
            return left <= right
        if operator == ">":
            return left > right
        if operator == ">=":
            return left >= right
        if operator == "==":
            return left == right
        if operator == "!=":
            return left != right
        return True

