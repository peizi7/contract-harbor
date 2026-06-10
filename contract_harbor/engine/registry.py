from typing import Dict, Type

from contract_harbor.models import RuleSpec
from contract_harbor.rules import (
    AcceptedColumnsRule,
    CompletenessRule,
    CrossFieldRule,
    DistributionShiftRule,
    FileSizeRule,
    FreshnessRule,
    MonotonicTimeRule,
    PiiGuardRule,
    RangeCheckRule,
    RegexCheckRule,
    RequiredColumnsRule,
    RowCountRule,
    SchemaDriftRule,
    TypeCheckRule,
    UniquenessRule,
    ValidationRule,
)


RULES: Dict[str, Type[ValidationRule]] = {
    "accepted_columns": AcceptedColumnsRule,
    "completeness": CompletenessRule,
    "cross_field": CrossFieldRule,
    "distribution_shift": DistributionShiftRule,
    "file_size": FileSizeRule,
    "required_columns": RequiredColumnsRule,
    "type_check": TypeCheckRule,
    "range_check": RangeCheckRule,
    "regex_check": RegexCheckRule,
    "uniqueness": UniquenessRule,
    "pii_guard": PiiGuardRule,
    "freshness": FreshnessRule,
    "row_count": RowCountRule,
    "monotonic_time": MonotonicTimeRule,
    "schema_drift": SchemaDriftRule,
}


def build_rule(spec: RuleSpec) -> ValidationRule:
    rule_cls = RULES.get(spec.name)
    if rule_cls is None:
        raise KeyError("Unknown validation rule '%s'" % spec.name)
    return rule_cls(spec)


def available_rules():
    return sorted(RULES.keys())
