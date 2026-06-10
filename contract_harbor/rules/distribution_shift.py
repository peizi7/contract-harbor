from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import coerce_value, is_blank


class DistributionShiftRule(ValidationRule):
    name = "distribution_shift"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        baselines = self.spec.options.get("baselines", {})
        tolerance = float(self.spec.options.get("relative_tolerance", 0.5))
        findings: List[Finding] = []
        metrics = {}
        if not isinstance(baselines, dict):
            return self.result(False, [Finding("invalid_rule_options", "baselines option must be an object", "error")])
        for column, expected in baselines.items():
            values = self._numbers(list(batch.iter_values(column)))
            if not values:
                continue
            observed = sum(values) / float(len(values))
            metrics[column] = {"observed_mean": observed, "expected_mean": expected}
            if expected == 0:
                shifted = abs(observed) > tolerance
            else:
                shifted = abs(observed - float(expected)) / abs(float(expected)) > tolerance
            if shifted:
                findings.append(
                    Finding(
                        code="distribution_shift",
                        message="Column '%s' mean shifted beyond tolerance" % column,
                        severity=self.spec.severity,
                        column=column,
                        value=observed,
                    )
                )
        return self.result(not findings, findings, metrics)

    def _numbers(self, values):
        numbers = []
        for value in values:
            if is_blank(value):
                continue
            ok, coerced = coerce_value(value, "number")
            if ok and coerced is not None:
                numbers.append(coerced)
        return numbers

