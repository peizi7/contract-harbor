import re
from typing import List

from contract_harbor.models import Contract, DataBatch, Finding, RuleResult
from contract_harbor.rules.base import ValidationRule
from contract_harbor.utils import is_blank


class RegexCheckRule(ValidationRule):
    name = "regex_check"

    def evaluate(self, contract: Contract, batch: DataBatch) -> RuleResult:
        patterns = self.spec.options.get("patterns", {})
        findings: List[Finding] = []
        if not isinstance(patterns, dict):
            findings.append(Finding("invalid_rule_options", "patterns option must be an object", "error"))
            return self.result(False, findings)
        compiled = {column: re.compile(pattern) for column, pattern in patterns.items()}
        checked = 0
        for column, pattern in compiled.items():
            if column not in batch.columns:
                continue
            for row_index, record in enumerate(batch.records, start=1):
                value = record.get(column)
                if is_blank(value):
                    continue
                checked += 1
                if not pattern.match(str(value)):
                    findings.append(
                        Finding(
                            code="regex_mismatch",
                            message="Column '%s' does not match required pattern" % column,
                            severity=self.spec.severity,
                            row=row_index,
                            column=column,
                            value=value,
                        )
                    )
        return self.result(not findings, findings, {"checked_values": checked, "pattern_columns": sorted(compiled.keys())})

