from pathlib import Path
from typing import Dict

from contract_harbor.io.detector import detect_format


def probe_file(path: str) -> Dict[str, object]:
    file_path = Path(path)
    stat = file_path.stat()
    return {
        "path": str(file_path),
        "name": file_path.name,
        "suffix": file_path.suffix.lower(),
        "format": detect_format(str(file_path)),
        "byte_size": stat.st_size,
        "modified_epoch": stat.st_mtime,
        "is_empty": stat.st_size == 0,
    }

