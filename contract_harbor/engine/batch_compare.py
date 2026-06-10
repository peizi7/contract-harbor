from typing import Dict, List

from contract_harbor.models.profile import BatchProfile


def compare_profiles(previous: BatchProfile, current: BatchProfile) -> Dict[str, object]:
    previous_columns = {column.name: column for column in previous.columns}
    current_columns = {column.name: column for column in current.columns}
    added = sorted(set(current_columns) - set(previous_columns))
    removed = sorted(set(previous_columns) - set(current_columns))
    changed_types: List[Dict[str, str]] = []
    changed_blank_rates: List[Dict[str, object]] = []
    for name in sorted(set(previous_columns) & set(current_columns)):
        before = previous_columns[name]
        after = current_columns[name]
        if before.observed_type != after.observed_type:
            changed_types.append({"column": name, "before": before.observed_type, "after": after.observed_type})
        if abs(before.blank_rate - after.blank_rate) >= 0.2:
            changed_blank_rates.append(
                {
                    "column": name,
                    "before": round(before.blank_rate, 6),
                    "after": round(after.blank_rate, 6),
                }
            )
    return {
        "added_columns": added,
        "removed_columns": removed,
        "changed_types": changed_types,
        "changed_blank_rates": changed_blank_rates,
        "row_count_delta": current.row_count - previous.row_count,
    }

