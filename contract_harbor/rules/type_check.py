from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import coerce_value, is_blank


class TypeCheckRule(ValidationRule):
    name = "type_check"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        findings: List[Finding] = []
        checked = 0
        for column in contract.columns:
            if column.name not in batch.columns:
                continue
            for row_index, record in enumerate(batch.records, start=1):
                value = record.get(column.name)
                if is_blank(value):
                    if column.required and not column.nullable:
                        findings.append(
                            Finding(
                                code="null_not_allowed",
                                message="Column '%s' cannot be blank" % column.name,
                                severity=self.spec.severity,
                                row=row_index,
                                column=column.name,
                                value=value,
                            )
                        )
                    continue
                ok, _ = coerce_value(value, column.kind)
                checked += 1
                if not ok:
                    findings.append(
                        Finding(
                            code="invalid_type",
                            message="Column '%s' expected %s" % (column.name, column.kind),
                            severity=self.spec.severity,
                            row=row_index,
                            column=column.name,
                            value=value,
                        )
                    )
        return self.result(not findings, findings, {"checked_values": checked})

