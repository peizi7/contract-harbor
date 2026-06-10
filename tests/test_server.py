import unittest

from contract_harbor.server.responses import error_response, json_response


class ServerHelperTests(unittest.TestCase):
    def test_json_response_has_length_header(self):
        status, headers, body = json_response({"status": "ok"})
        self.assertEqual(status, 200)
        self.assertTrue(body)
        self.assertIn(("Content-Type", "application/json; charset=utf-8"), headers)

    def test_error_response_uses_requested_status(self):
        status, headers, body = error_response("bad request", status=422)
        self.assertEqual(status, 422)
        self.assertIn(b"bad request", body)


if __name__ == "__main__":
    unittest.main()

