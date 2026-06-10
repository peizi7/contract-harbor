from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List


@dataclass
class Finding:
    code: str
    message: str
    severity: str = "error"
    row: int = -1
    column: str = ""
    value: Any = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "code": self.code,
            "message": self.message,
            "severity": self.severity,
        }
        if self.row >= 0:
            data["row"] = self.row
        if self.column:
            data["column"] = self.column
        if self.value is not None:
            data["value"] = self.value
        return data


@dataclass
class RuleResult:
    rule_name: str
    passed: bool
    findings: List[Finding] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_name": self.rule_name,
            "passed": self.passed,
            "findings": [finding.to_dict() for finding in self.findings],
            "metrics": dict(self.metrics),
        }


@dataclass
class ValidationReport:
    contract_name: str
    contract_version: str
    dataset: str
    data_path: str
    generated_at: datetime
    passed: bool
    score: int
    row_count: int
    file_format: str
    results: List[RuleResult]
    summary: Dict[str, Any] = field(default_factory=dict)

    def all_findings(self) -> List[Finding]:
        findings: List[Finding] = []
        for result in self.results:
            findings.extend(result.findings)
        return findings

    def to_dict(self) -> Dict[str, Any]:
        return {
            "contract_name": self.contract_name,
            "contract_version": self.contract_version,
            "dataset": self.dataset,
            "data_path": self.data_path,
            "generated_at": self.generated_at.isoformat(),
            "passed": self.passed,
            "score": self.score,
            "row_count": self.row_count,
            "file_format": self.file_format,
            "summary": dict(self.summary),
            "results": [result.to_dict() for result in self.results],
        }

