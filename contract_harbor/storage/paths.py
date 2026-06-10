from pathlib import Path


def default_state_dir() -> Path:
    return Path.cwd() / ".contract-harbor"


def safe_name(value: str) -> str:
    allowed = []
    for char in value:
        if char.isalnum() or char in {"-", "_", "."}:
            allowed.append(char)
        else:
            allowed.append("_")
    return "".join(allowed).strip("_") or "default"

