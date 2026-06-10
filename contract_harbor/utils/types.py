from typing import Any, Tuple

from contract_harbor.utils.dates import parse_datetime


def is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def coerce_value(value: Any, kind: str) -> Tuple[bool, Any]:
    if is_blank(value):
        return True, None
    if kind == "string":
        return True, str(value)
    if kind == "integer":
        try:
            text = str(value).strip()
            if "." in text:
                return False, value
            return True, int(text)
        except (TypeError, ValueError):
            return False, value
    if kind == "number":
        try:
            return True, float(value)
        except (TypeError, ValueError):
            return False, value
    if kind == "boolean":
        text = str(value).strip().lower()
        if text in {"true", "1", "yes", "y"}:
            return True, True
        if text in {"false", "0", "no", "n"}:
            return True, False
        return False, value
    if kind in {"date", "datetime"}:
        parsed = parse_datetime(value)
        return parsed is not None, parsed
    return False, value

