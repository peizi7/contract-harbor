from http.server import BaseHTTPRequestHandler
from typing import Callable, Tuple
from urllib.parse import urlparse

from contract_harbor.engine.service import ValidationService
from contract_harbor.errors import ContractHarborError
from contract_harbor.server.requests import parse_query, read_json_body
from contract_harbor.server.openapi import openapi_document
from contract_harbor.server.responses import error_response, json_response


Response = Tuple[int, list, bytes]


class HarborRequestHandler(BaseHTTPRequestHandler):
    service_factory: Callable[[], ValidationService] = ValidationService

    def _send(self, response: Response):
        status, headers, body = response
        self.send_response(status)
        for key, value in headers:
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A003
        return

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send(json_response({"status": "ok"}))
            return
        if parsed.path == "/openapi.json":
            self._send(json_response(openapi_document()))
            return
        if parsed.path == "/inspect":
            self._send(self._inspect())
            return
        self._send(error_response("Not found", status=404))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/validate":
            self._send(self._validate())
            return
        self._send(error_response("Not found", status=404))

    def _inspect(self) -> Response:
        try:
            query = parse_query(self)
            contract = query.get("contract")
            if not contract:
                return error_response("Missing contract query parameter")
            service = self.service_factory()
            return json_response(service.inspect_contract(contract))
        except (ContractHarborError, ValueError) as exc:
            return error_response(str(exc))

    def _validate(self) -> Response:
        try:
            payload = read_json_body(self)
            contract = payload.get("contract")
            data = payload.get("data")
            if not contract or not data:
                return error_response("Body must include contract and data paths")
            service = self.service_factory()
            report = service.validate(
                contract_path=contract,
                data_path=data,
                output_path=payload.get("output"),
                update_snapshot=bool(payload.get("update_snapshot", False)),
                max_rows=int(payload.get("max_rows", 10000)),
            )
            return json_response(report.to_dict(), status=200 if report.passed else 422)
        except (ContractHarborError, ValueError) as exc:
            return error_response(str(exc))
