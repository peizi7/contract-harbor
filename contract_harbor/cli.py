import argparse
import json
import sys

from contract_harbor.engine.reporter import report_to_json, report_to_markdown
from contract_harbor.engine.service import ValidationService
from contract_harbor.errors import ContractHarborError
from contract_harbor.server.app import run_server


def _add_common(parser):
    parser.add_argument("--state-dir", default=None, help="Directory for validation history and schema snapshots")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="contract-harbor", description="Validate data files against data contracts")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="Validate one data file")
    _add_common(validate)
    validate.add_argument("--contract", required=True, help="Path to contract JSON")
    validate.add_argument("--data", required=True, help="Path to CSV or JSONL data file")
    validate.add_argument("--output", default=None, help="Optional report path (.json or .md)")
    validate.add_argument("--format", choices=["json", "markdown"], default="json", help="Console output format")
    validate.add_argument("--update-snapshot", action="store_true", help="Persist schema snapshot after passing validation")
    validate.add_argument("--max-rows", type=int, default=10000, help="Maximum rows to inspect")

    inspect = subparsers.add_parser("inspect", help="Inspect a contract and local history")
    _add_common(inspect)
    inspect.add_argument("--contract", required=True, help="Path to contract JSON")

    serve = subparsers.add_parser("serve", help="Run the lightweight HTTP API")
    _add_common(serve)
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8128)

    return parser


def _handle_validate(args) -> int:
    service = ValidationService(args.state_dir)
    report = service.validate(
        contract_path=args.contract,
        data_path=args.data,
        output_path=args.output,
        update_snapshot=args.update_snapshot,
        max_rows=args.max_rows,
    )
    if args.format == "markdown":
        print(report_to_markdown(report))
    else:
        print(report_to_json(report))
    return 0 if report.passed else 2


def _handle_inspect(args) -> int:
    service = ValidationService(args.state_dir)
    print(json.dumps(service.inspect_contract(args.contract), indent=2, sort_keys=True))
    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            return _handle_validate(args)
        if args.command == "inspect":
            return _handle_inspect(args)
        if args.command == "serve":
            run_server(args.host, args.port, args.state_dir)
            return 0
    except ContractHarborError as exc:
        print("contract-harbor: %s" % exc, file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

