import json
from pathlib import Path
from typing import List, Tuple

from contract_harbor.errors import DataReadError
from contract_harbor.models import Record


def read_jsonl_records(path: Path, max_rows: int = 10000) -> Tuple[List[Record], List[str], List[str]]:
    records: List[Record] = []
    columns = set()
    warnings: List[str] = []
    try:
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if line_number > max_rows:
                    warnings.append("Row limit reached at %s rows" % max_rows)
                    break
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except ValueError as exc:
                    raise DataReadError("Invalid JSON at line %s: %s" % (line_number, exc))
                if not isinstance(row, dict):
                    raise DataReadError("JSONL line %s must be an object" % line_number)
                records.append(row)
                columns.update(str(key) for key in row.keys())
    except OSError as exc:
        raise DataReadError("Cannot read JSONL file: %s" % exc)
    return records, sorted(columns), warnings

