from typing import Dict, List

from contract_harbor.models import Contract


def lint_contract(contract: Contract) -> List[Dict[str, str]]:
    issues: List[Dict[str, str]] = []
    if not contract.owner:
        issues.append({"level": "error", "code": "missing_owner", "message": "Contract owner is required."})
    if contract.freshness_hours <= 0:
        issues.append({"level": "error", "code": "invalid_freshness", "message": "Freshness must be positive."})
    declared = set()
    for column in contract.columns:
        if column.name in declared:
            issues.append({"level": "error", "code": "duplicate_column", "message": column.name})
        declared.add(column.name)
        if column.minimum is not None and column.maximum is not None and column.minimum > column.maximum:
            issues.append({"level": "error", "code": "invalid_range", "message": column.name})
        if column.enum and column.kind not in {"string", "integer"}:
            issues.append({"level": "warning", "code": "enum_on_non_categorical", "message": column.name})
    rule_names = [rule.name for rule in contract.rules]
    if "required_columns" not in rule_names:
        issues.append({"level": "warning", "code": "missing_required_columns_rule", "message": "Recommended rule missing."})
    if "type_check" not in rule_names:
        issues.append({"level": "warning", "code": "missing_type_check_rule", "message": "Recommended rule missing."})
    return issues

