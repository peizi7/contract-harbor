from pathlib import Path

from contract_harbor.errors import DataReadError
from contract_harbor.io.csv_reader import read_csv_records
from contract_harbor.io.detector import detect_format
from contract_harbor.io.jsonl_reader import read_jsonl_records
from contract_harbor.models import DataBatch


def read_data_batch(path: str, max_rows: int = 10000) -> DataBatch:
    data_path = Path(path)
    if not data_path.exists():
        raise DataReadError("Data file does not exist: %s" % data_path)
    format_name = detect_format(str(data_path))
    if format_name == "csv":
        records, columns, warnings = read_csv_records(data_path, max_rows=max_rows)
    elif format_name == "jsonl":
        records, columns, warnings = read_jsonl_records(data_path, max_rows=max_rows)
    else:
        raise DataReadError("Unsupported format: %s" % format_name)
    stat = data_path.stat()
    return DataBatch(
        path=data_path,
        format_name=format_name,
        records=records,
        columns=columns,
        byte_size=stat.st_size,
        modified_epoch=stat.st_mtime,
        warnings=warnings,
    )

