import unittest

from contract_harbor.cli import main
from tests.helpers import EXAMPLES, temp_dir


class CliTests(unittest.TestCase):
    def test_validate_returns_zero_for_valid_file(self):
        with temp_dir() as directory:
            code = main(
                [
                    "validate",
                    "--state-dir",
                    directory,
                    "--contract",
                    str(EXAMPLES / "order_contract.json"),
                    "--data",
                    str(EXAMPLES / "orders_valid.csv"),
                ]
            )
            self.assertEqual(code, 0)

    def test_validate_returns_two_for_invalid_file(self):
        with temp_dir() as directory:
            code = main(
                [
                    "validate",
                    "--state-dir",
                    directory,
                    "--contract",
                    str(EXAMPLES / "order_contract.json"),
                    "--data",
                    str(EXAMPLES / "orders_invalid.csv"),
                ]
            )
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()

