import csv
from pathlib import Path
from typing import List, Tuple

from contract_harbor.errors import DataReadError
from contract_harbor.models import Record


def read_csv_records(path: Path, max_rows: int = 10000) -> Tuple[List[Record], List[str], List[str]]:
    warnings: List[str] = []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            sample = handle.read(4096)
            handle.seek(0)
            dialect = csv.Sniffer().sniff(sample) if sample.strip() else csv.excel
            reader = csv.DictReader(handle, dialect=dialect)
            if not reader.fieldnames:
                raise DataReadError("CSV file has no header row")
            columns = [name.strip() for name in reader.fieldnames if name is not None]
            records: List[Record] = []
            for row_number, row in enumerate(reader, start=1):
                if row_number > max_rows:
                    warnings.append("Row limit reached at %s rows" % max_rows)
                    break
                records.append({key.strip(): value for key, value in row.items() if key is not None})
            return records, columns, warnings
    except csv.Error as exc:
        raise DataReadError("CSV parsing failed: %s" % exc)
    except OSError as exc:
        raise DataReadError("Cannot read CSV file: %s" % exc)

