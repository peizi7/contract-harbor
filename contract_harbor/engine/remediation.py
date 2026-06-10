from typing import Dict, List

from contract_harbor.models import Finding, ValidationReport


REMEDIATION_HINTS: Dict[str, str] = {
    "missing_required_column": "Map or restore the missing upstream field before loading this dataset.",
    "null_not_allowed": "Backfill the value or mark the column nullable in the contract after owner approval.",
    "invalid_type": "Fix source serialization or add an explicit type conversion step before validation.",
    "below_minimum": "Check source system calculations and confirm the contract range is still valid.",
    "above_maximum": "Review outliers and decide whether to cap, reject, or update the allowed range.",
    "enum_violation": "Normalize the value to an accepted code or add the new code through contract review.",
    "duplicate_key": "Deduplicate by primary key before ingestion or change the key definition.",
    "unexpected_sensitive_column": "Remove the sensitive field or declare it as approved PII with handling notes.",
    "contract_column_absent": "Coordinate producer and consumer schemas before accepting the file.",
    "unexpected_column": "Add the column to the contract only after confirming downstream compatibility.",
    "stale_file": "Confirm scheduler health and regenerate the latest extract.",
    "row_count_below_minimum": "Investigate upstream extraction filters or partial delivery.",
    "row_count_above_maximum": "Verify the file is not a duplicate accumulation or wrong partition.",
    "regex_mismatch": "Update the producer formatting logic or contract pattern.",
    "completeness_below_threshold": "Backfill missing values or adjust the completeness threshold.",
}


def suggest_for_finding(finding: Finding) -> str:
    return REMEDIATION_HINTS.get(finding.code, "Review the source record and contract owner notes.")


def build_remediation_plan(report: ValidationReport) -> List[Dict[str, object]]:
    actions: List[Dict[str, object]] = []
    for finding in report.all_findings():
        actions.append(
            {
                "code": finding.code,
                "severity": finding.severity,
                "column": finding.column,
                "row": finding.row if finding.row >= 0 else None,
                "suggestion": suggest_for_finding(finding),
            }
        )
    return actions

