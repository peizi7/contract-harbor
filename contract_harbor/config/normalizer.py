from typing import Any, Dict, List

from contract_harbor.errors import ContractLoadError
from contract_harbor.models import ColumnSpec, Contract, RuleSpec


SUPPORTED_TYPES = {"string", "integer", "number", "boolean", "date", "datetime"}


def _require_text(payload: Dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ContractLoadError("Contract field '%s' must be a non-empty string" % key)
    return value.strip()


def _normalize_column(raw: Dict[str, Any]) -> ColumnSpec:
    if not isinstance(raw, dict):
        raise ContractLoadError("Each column must be an object")
    name = _require_text(raw, "name")
    kind = _require_text(raw, "kind").lower()
    if kind not in SUPPORTED_TYPES:
        raise ContractLoadError("Column '%s' has unsupported kind '%s'" % (name, kind))
    enum = raw.get("enum", [])
    if enum is None:
        enum = []
    if not isinstance(enum, list):
        raise ContractLoadError("Column '%s' enum must be a list" % name)
    return ColumnSpec(
        name=name,
        kind=kind,
        required=bool(raw.get("required", True)),
        nullable=bool(raw.get("nullable", False)),
        minimum=raw.get("minimum"),
        maximum=raw.get("maximum"),
        enum=[str(item) for item in enum],
        pii=bool(raw.get("pii", False)),
    )


def _normalize_rule(raw: Dict[str, Any]) -> RuleSpec:
    if not isinstance(raw, dict):
        raise ContractLoadError("Each rule must be an object")
    name = _require_text(raw, "name")
    severity = str(raw.get("severity", "error")).lower()
    if severity not in {"info", "warning", "error"}:
        raise ContractLoadError("Rule '%s' has invalid severity" % name)
    options = raw.get("options", {})
    if not isinstance(options, dict):
        raise ContractLoadError("Rule '%s' options must be an object" % name)
    return RuleSpec(
        name=name,
        enabled=bool(raw.get("enabled", True)),
        severity=severity,
        options=dict(options),
    )


def normalize_contract(payload: Dict[str, Any]) -> Contract:
    columns_raw = payload.get("columns")
    if not isinstance(columns_raw, list) or not columns_raw:
        raise ContractLoadError("Contract must define at least one column")
    columns = [_normalize_column(raw) for raw in columns_raw]
    seen = set()
    for column in columns:
        if column.name in seen:
            raise ContractLoadError("Duplicate column '%s'" % column.name)
        seen.add(column.name)

    rules_raw = payload.get("rules", [])
    if not isinstance(rules_raw, list):
        raise ContractLoadError("Contract rules must be a list")
    rules: List[RuleSpec] = [_normalize_rule(raw) for raw in rules_raw]
    if not rules:
        rules = [
            RuleSpec("required_columns"),
            RuleSpec("type_check"),
            RuleSpec("range_check"),
            RuleSpec("completeness"),
            RuleSpec("uniqueness"),
            RuleSpec("pii_guard"),
            RuleSpec("schema_drift"),
        ]

    allowed_formats = payload.get("allowed_formats", ["csv", "jsonl"])
    if not isinstance(allowed_formats, list):
        raise ContractLoadError("allowed_formats must be a list")

    return Contract(
        name=_require_text(payload, "name"),
        version=str(payload.get("version", "1.0")),
        dataset=_require_text(payload, "dataset"),
        owner=_require_text(payload, "owner"),
        freshness_hours=int(payload.get("freshness_hours", 24)),
        allowed_formats=[str(item).lower() for item in allowed_formats],
        columns=columns,
        rules=rules,
        metadata=dict(payload.get("metadata", {})),
    )
