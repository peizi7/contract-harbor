import json
from pathlib import Path
from typing import List

from contract_harbor.models import ValidationReport


def report_to_json(report: ValidationReport, pretty: bool = True) -> str:
    indent = 2 if pretty else None
    return json.dumps(report.to_dict(), indent=indent, sort_keys=True)


def report_to_markdown(report: ValidationReport) -> str:
    lines: List[str] = []
    lines.append("# Contract Harbor Validation Report")
    lines.append("")
    lines.append("- Dataset: `%s`" % report.dataset)
    lines.append("- Contract: `%s` version `%s`" % (report.contract_name, report.contract_version))
    lines.append("- Data path: `%s`" % report.data_path)
    lines.append("- File format: `%s`" % report.file_format)
    lines.append("- Rows checked: `%s`" % report.row_count)
    lines.append("- Score: `%s`" % report.score)
    lines.append("- Passed: `%s`" % report.passed)
    lines.append("")
    lines.append("| Rule | Passed | Findings |")
    lines.append("|------|--------|----------|")
    for result in report.results:
        lines.append("| %s | %s | %s |" % (result.rule_name, result.passed, len(result.findings)))
    lines.append("")
    for result in report.results:
        if not result.findings:
            continue
        lines.append("## %s" % result.rule_name)
        for finding in result.findings:
            location = ""
            if finding.row >= 0:
                location += " row %s" % finding.row
            if finding.column:
                location += " column `%s`" % finding.column
            lines.append("- [%s] %s%s" % (finding.severity, finding.message, location))
        lines.append("")
    return "\n".join(lines)


def write_report(report: ValidationReport, output: str) -> Path:
    path = Path(output)
    if path.suffix.lower() == ".md":
        content = report_to_markdown(report)
    else:
        content = report_to_json(report)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

