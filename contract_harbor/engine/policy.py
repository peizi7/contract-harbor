from dataclasses import dataclass
from typing import List

from contract_harbor.models import ValidationReport


@dataclass
class AcceptanceDecision:
    status: str
    reason: str
    blockers: List[str]

    def to_dict(self):
        return {"status": self.status, "reason": self.reason, "blockers": list(self.blockers)}


class AcceptancePolicy:
    def __init__(self, warning_score_floor: int = 85, reject_score_floor: int = 70):
        self.warning_score_floor = warning_score_floor
        self.reject_score_floor = reject_score_floor

    def decide(self, report: ValidationReport) -> AcceptanceDecision:
        error_findings = [finding for finding in report.all_findings() if finding.severity == "error"]
        warning_findings = [finding for finding in report.all_findings() if finding.severity == "warning"]
        if error_findings:
            return AcceptanceDecision(
                status="reject",
                reason="One or more error-level contract checks failed.",
                blockers=sorted({finding.code for finding in error_findings}),
            )
        if report.score < self.reject_score_floor:
            return AcceptanceDecision(
                status="reject",
                reason="Quality score is below reject floor.",
                blockers=["score_below_reject_floor"],
            )
        if warning_findings or report.score < self.warning_score_floor:
            return AcceptanceDecision(
                status="review",
                reason="Only warnings remain, but human review is required before ingestion.",
                blockers=sorted({finding.code for finding in warning_findings}) or ["score_below_warning_floor"],
            )
        return AcceptanceDecision(status="accept", reason="All blocking checks passed.", blockers=[])

