import json
from urllib import request


def validate_remote(base_url: str, contract: str, data: str):
    payload = json.dumps({"contract": contract, "data": data}).encode("utf-8")
    req = request.Request(
        base_url.rstrip("/") + "/validate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))

