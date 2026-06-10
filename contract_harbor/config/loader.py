import json
from pathlib import Path
from typing import Any, Dict

from contract_harbor.config.normalizer import normalize_contract
from contract_harbor.errors import ContractLoadError
from contract_harbor.models import Contract


def load_contract(path: str) -> Contract:
    contract_path = Path(path)
    if not contract_path.exists():
        raise ContractLoadError("Contract file does not exist: %s" % contract_path)
    if contract_path.suffix.lower() != ".json":
        raise ContractLoadError("Only JSON contract files are supported")
    try:
        payload = json.loads(contract_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ContractLoadError("Invalid JSON contract: %s" % exc)
    if not isinstance(payload, dict):
        raise ContractLoadError("Contract root must be an object")
    return normalize_contract(payload)


def load_contract_dict(path: str) -> Dict[str, Any]:
    return load_contract(path).to_dict()

