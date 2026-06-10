from typing import Any, Dict, Iterable, List

from contract_harbor.models.profile import BatchProfile, ColumnProfile
from contract_harbor.models.records import DataBatch
from contract_harbor.utils import coerce_value, is_blank


def _sample(values: Iterable[Any], limit: int = 5) -> List[Any]:
    examples: List[Any] = []
    seen = set()
    for value in values:
        if is_blank(value):
            continue
        key = str(value)
        if key in seen:
            continue
        seen.add(key)
        examples.append(value)
        if len(examples) >= limit:
            break
    return examples


def _observed_type(values: List[Any]) -> str:
    non_blank = [value for value in values if not is_blank(value)]
    if not non_blank:
        return "empty"
    kinds = ["integer", "number", "boolean", "datetime"]
    for kind in kinds:
        if all(coerce_value(value, kind)[0] for value in non_blank):
            return kind
    return "string"


def _numeric_bounds(values: List[Any], kind: str):
    if kind not in {"integer", "number"}:
        return None, None
    numbers = []
    for value in values:
        ok, coerced = coerce_value(value, "number")
        if ok and coerced is not None:
            numbers.append(coerced)
    if not numbers:
        return None, None
    return min(numbers), max(numbers)


def profile_batch(batch: DataBatch) -> BatchProfile:
    profiles: List[ColumnProfile] = []
    for column in batch.columns:
        values = [record.get(column) for record in batch.records]
        observed = _observed_type(values)
        minimum, maximum = _numeric_bounds(values, observed)
        distinct = len({str(value) for value in values if not is_blank(value)})
        blanks = sum(1 for value in values if is_blank(value))
        profiles.append(
            ColumnProfile(
                name=column,
                observed_type=observed,
                total=len(values),
                blanks=blanks,
                distinct=distinct,
                examples=_sample(values),
                minimum=minimum,
                maximum=maximum,
            )
        )
    return BatchProfile(row_count=batch.row_count, column_count=len(batch.columns), columns=profiles)


def profile_to_column_map(profile: BatchProfile) -> Dict[str, ColumnProfile]:
    return {column.name: column for column in profile.columns}

