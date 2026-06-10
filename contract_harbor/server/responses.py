import json
from typing import Any, Dict


def json_response(payload: Dict[str, Any], status: int = 200):
    body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ]
    return status, headers, body


def error_response(message: str, status: int = 400):
    return json_response({"error": message}, status=status)

