from typing import Iterable

from contract_harbor.models import Finding, RuleResult


def _penalty(finding: Finding) -> int:
    if finding.severity == "error":
        return 12
    if finding.severity == "warning":
        return 5
    return 1


def score_results(results: Iterable[RuleResult]) -> int:
    score = 100
    for result in results:
        if result.passed:
            continue
        for finding in result.findings:
            score -= _penalty(finding)
    return max(0, min(100, score))


def passed_results(results: Iterable[RuleResult]) -> bool:
    for result in results:
        for finding in result.findings:
            if finding.severity == "error":
                return False
    return True

