import unittest

from contract_harbor.server.openapi import openapi_document
from contract_harbor.utils.tabulate import render_table


class OpenApiAndUtilityTests(unittest.TestCase):
    def test_openapi_document_lists_validate_endpoint(self):
        document = openapi_document()
        self.assertEqual(document["openapi"], "3.0.3")
        self.assertIn("/validate", document["paths"])
        self.assertIn("post", document["paths"]["/validate"])

    def test_openapi_validate_schema_requires_contract_and_data(self):
        document = openapi_document()
        schema = document["paths"]["/validate"]["post"]["requestBody"]["content"]["application/json"]["schema"]
        self.assertIn("contract", schema["required"])
        self.assertIn("data", schema["required"])

    def test_render_table_aligns_headers_and_rows(self):
        table = render_table(["name", "score"], [["orders", 100], ["refunds", 9]])
        self.assertIn("name", table)
        self.assertIn("orders", table)
        self.assertIn("refunds", table)

    def test_render_table_handles_empty_rows(self):
        table = render_table(["name", "score"], [])
        self.assertIn("name", table)
        self.assertIn("----", table)


if __name__ == "__main__":
    unittest.main()

