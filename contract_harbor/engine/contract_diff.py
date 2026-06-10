from typing import Dict, List

from contract_harbor.models import Contract


def _column_signature(contract: Contract) -> Dict[str, Dict[str, object]]:
    return {column.name: column.to_dict() for column in contract.columns}


def diff_contracts(old: Contract, new: Contract) -> Dict[str, object]:
    old_columns = _column_signature(old)
    new_columns = _column_signature(new)
    added = sorted(set(new_columns) - set(old_columns))
    removed = sorted(set(old_columns) - set(new_columns))
    changed: List[Dict[str, object]] = []
    for name in sorted(set(old_columns) & set(new_columns)):
        before = old_columns[name]
        after = new_columns[name]
        field_changes = {}
        for key in sorted(set(before) | set(after)):
            if before.get(key) != after.get(key):
                field_changes[key] = {"before": before.get(key), "after": after.get(key)}
        if field_changes:
            changed.append({"column": name, "changes": field_changes})
    return {
        "name_changed": old.name != new.name,
        "version_changed": old.version != new.version,
        "dataset_changed": old.dataset != new.dataset,
        "added_columns": added,
        "removed_columns": removed,
        "changed_columns": changed,
        "rule_changes": diff_rules(old, new),
        "compatibility": classify_compatibility(added, removed, changed),
    }


def diff_rules(old: Contract, new: Contract) -> Dict[str, List[str]]:
    old_rules = {rule.name for rule in old.rules}
    new_rules = {rule.name for rule in new.rules}
    return {
        "added": sorted(new_rules - old_rules),
        "removed": sorted(old_rules - new_rules),
        "common": sorted(old_rules & new_rules),
    }


def classify_compatibility(added: List[str], removed: List[str], changed: List[Dict[str, object]]) -> str:
    if removed:
        return "breaking"
    for item in changed:
        changes = item.get("changes", {})
        if "kind" in changes or "required" in changes:
            return "breaking"
    if added or changed:
        return "review"
    return "compatible"

