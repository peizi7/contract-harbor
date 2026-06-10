from typing import Iterable, List


def render_table(headers: List[str], rows: Iterable[List[object]]) -> str:
    materialized = [[str(cell) for cell in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in materialized:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))
    lines = []
    lines.append(" | ".join(_pad(headers[index], widths[index]) for index in range(len(headers))))
    lines.append(" | ".join("-" * widths[index] for index in range(len(headers))))
    for row in materialized:
        lines.append(" | ".join(_pad(row[index], widths[index]) for index in range(len(headers))))
    return "\n".join(lines)


def _pad(value: str, width: int) -> str:
    return value + (" " * (width - len(value)))

