import json
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def temp_dir():
    return tempfile.TemporaryDirectory()


def write_json(path: Path, payload):
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def write_text(path: Path, content: str):
    path.write_text(content, encoding="utf-8")
    return path

