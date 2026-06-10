from pathlib import Path

from contract_harbor.errors import DataReadError


def detect_format(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix == ".csv":
        return "csv"
    if suffix in {".jsonl", ".ndjson"}:
        return "jsonl"
    raise DataReadError("Unsupported data file extension: %s" % suffix)

