import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from contract_harbor.cli import build_parser, main
from tests.helpers import EXAMPLES, temp_dir


class CliInspectAndErrorTests(unittest.TestCase):
    def test_parser_accepts_serve_command(self):
        parser = build_parser()
        args = parser.parse_args(["serve", "--host", "127.0.0.1", "--port", "9999"])
        self.assertEqual(args.command, "serve")
        self.assertEqual(args.port, 9999)

    def test_inspect_prints_contract_details(self):
        with temp_dir() as directory:
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main(["inspect", "--state-dir", directory, "--contract", str(EXAMPLES / "order_contract.json")])
            self.assertEqual(code, 0)
            self.assertIn("daily_order_feed", stdout.getvalue())

    def test_validate_writes_markdown_output_to_console(self):
        with temp_dir() as directory:
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                code = main(
                    [
                        "validate",
                        "--state-dir",
                        directory,
                        "--contract",
                        str(EXAMPLES / "order_contract.json"),
                        "--data",
                        str(EXAMPLES / "orders_valid.csv"),
                        "--format",
                        "markdown",
                    ]
                )
            self.assertEqual(code, 0)
            self.assertIn("Validation Report", stdout.getvalue())

    def test_missing_contract_returns_error_code(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["inspect", "--contract", str(EXAMPLES / "missing.json")])
        self.assertEqual(code, 1)
        self.assertIn("does not exist", stderr.getvalue())

    def test_invalid_data_returns_error_code_one(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(
                [
                    "validate",
                    "--contract",
                    str(EXAMPLES / "order_contract.json"),
                    "--data",
                    str(EXAMPLES / "missing.csv"),
                ]
            )
        self.assertEqual(code, 1)
        self.assertIn("Data file does not exist", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

