from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import parse_datetime


class MonotonicTimeRule(ValidationRule):
    name = "monotonic_time"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        column = self.spec.options.get("column")
        if not column:
            return self.result(True, metrics={"skipped": "no column configured"})
        findings: List[Finding] = []
        previous = None
        checked = 0
        for row_index, record in enumerate(batch.records, start=1):
            parsed = parse_datetime(record.get(column))
            if parsed is None:
                continue
            checked += 1
            if previous is not None and parsed < previous:
                findings.append(
                    Finding(
                        code="timestamp_not_monotonic",
                        message="Timestamp is earlier than the previous row",
                        severity=self.spec.severity,
                        row=row_index,
                        column=column,
                        value=record.get(column),
                    )
                )
            previous = parsed
        return self.result(not findings, findings, {"checked_values": checked, "column": column})

