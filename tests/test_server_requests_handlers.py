import json
import unittest
from types import SimpleNamespace
from urllib.parse import quote

from contract_harbor.server.app import build_handler
from contract_harbor.server.requests import parse_query, read_json_body
from contract_harbor.server.responses import error_response, json_response


class _Body:
    def __init__(self, payload):
        self.payload = payload

    def read(self, length):
        return self.payload[:length]


class ServerRequestsHandlersTests(unittest.TestCase):
    def test_parse_query_returns_last_value(self):
        handler = SimpleNamespace(path="/inspect?contract=a&contract=b")
        self.assertEqual(parse_query(handler)["contract"], "b")

    def test_parse_query_decodes_escaped_path(self):
        handler = SimpleNamespace(path="/inspect?contract=%s" % quote("examples/order contract.json"))
        self.assertEqual(parse_query(handler)["contract"], "examples/order contract.json")

    def test_read_json_body_parses_object(self):
        payload = json.dumps({"contract": "a", "data": "b"}).encode("utf-8")
        handler = SimpleNamespace(headers={"Content-Length": str(len(payload))}, rfile=_Body(payload))
        self.assertEqual(read_json_body(handler)["data"], "b")

    def test_read_json_body_returns_empty_for_no_body(self):
        handler = SimpleNamespace(headers={}, rfile=_Body(b""))
        self.assertEqual(read_json_body(handler), {})

    def test_read_json_body_rejects_array(self):
        payload = b"[]"
        handler = SimpleNamespace(headers={"Content-Length": str(len(payload))}, rfile=_Body(payload))
        with self.assertRaises(ValueError):
            read_json_body(handler)

    def test_json_response_contains_valid_json(self):
        status, headers, body = json_response({"ok": True})
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body.decode("utf-8"))["ok"])
        self.assertTrue(any(key == "Content-Length" for key, value in headers))

    def test_error_response_wraps_message(self):
        status, headers, body = error_response("nope", status=404)
        self.assertEqual(status, 404)
        self.assertEqual(json.loads(body.decode("utf-8"))["error"], "nope")

    def test_build_handler_returns_configured_subclass(self):
        handler_cls = build_handler("state")
        self.assertTrue(hasattr(handler_cls, "service_factory"))


if __name__ == "__main__":
    unittest.main()

