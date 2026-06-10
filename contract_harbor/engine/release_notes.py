from typing import Dict, List


def build_contract_release_notes(diff: Dict[str, object]) -> str:
    lines: List[str] = []
    lines.append("# Contract Change Notes")
    lines.append("")
    compatibility = diff.get("compatibility", "unknown")
    lines.append("Compatibility: `%s`" % compatibility)
    lines.append("")
    _section(lines, "Added Columns", diff.get("added_columns", []))
    _section(lines, "Removed Columns", diff.get("removed_columns", []))
    changed = diff.get("changed_columns", [])
    lines.append("## Changed Columns")
    if changed:
        for item in changed:
            lines.append("- `%s`" % item.get("column"))
            changes = item.get("changes", {})
            for key, values in changes.items():
                lines.append("  - `%s`: `%s` -> `%s`" % (key, values.get("before"), values.get("after")))
    else:
        lines.append("- None")
    lines.append("")
    rule_changes = diff.get("rule_changes", {})
    lines.append("## Rule Changes")
    for key in ["added", "removed", "common"]:
        values = rule_changes.get(key, [])
        lines.append("- %s: %s" % (key, ", ".join(values) if values else "None"))
    return "\n".join(lines)


def _section(lines: List[str], title: str, values: List[str]) -> None:
    lines.append("## %s" % title)
    if values:
        for value in values:
            lines.append("- `%s`" % value)
    else:
        lines.append("- None")
    lines.append("")

