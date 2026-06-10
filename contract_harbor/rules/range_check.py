from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import coerce_value, is_blank


class RangeCheckRule(ValidationRule):
    name = "range_check"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        findings: List[Finding] = []
        checked = 0
        for column in contract.columns:
            has_range = column.minimum is not None or column.maximum is not None or column.enum
            if not has_range or column.name not in batch.columns:
                continue
            for row_index, record in enumerate(batch.records, start=1):
                raw_value = record.get(column.name)
                if is_blank(raw_value):
                    continue
                if column.enum and str(raw_value) not in column.enum:
                    findings.append(
                        Finding(
                            code="enum_violation",
                            message="Column '%s' value is outside allowed enum" % column.name,
                            severity=self.spec.severity,
                            row=row_index,
                            column=column.name,
                            value=raw_value,
                        )
                    )
                    continue
                ok, coerced = coerce_value(raw_value, column.kind)
                if not ok or not isinstance(coerced, (int, float)):
                    continue
                checked += 1
                if column.minimum is not None and coerced < column.minimum:
                    findings.append(
                        Finding("below_minimum", "Value is below minimum", self.spec.severity, row_index, column.name, raw_value)
                    )
                if column.maximum is not None and coerced > column.maximum:
                    findings.append(
                        Finding("above_maximum", "Value is above maximum", self.spec.severity, row_index, column.name, raw_value)
                    )
        return self.result(not findings, findings, {"checked_values": checked})

