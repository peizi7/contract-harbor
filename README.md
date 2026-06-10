# Contract Harbor

Contract Harbor is a data intake quality gate for teams that receive recurring
CSV and JSONL files from partners, vendors, or internal pipelines. It validates
files against a versioned data contract before the files are moved into a
warehouse or downstream workflow.

The project is intentionally small enough to inspect, but it is structured like
a maintained service:

- A reusable validation engine with pluggable rules.
- A CLI for batch validation and report export.
- A lightweight HTTP API for integration with schedulers or upload portals.
- File readers, manifest parsing, snapshot storage, and history tracking.
- Unit tests and sample contracts for local verification.

## Typical Use Case

A data operations team receives daily customer order extracts. Before loading
them into analytics tables, the team needs to verify that required columns are
present, data types are stable, identifiers are unique, values stay in accepted
ranges, and no unexpected sensitive fields appear.

Contract Harbor gives the team a repeatable check that can fail fast, emit a
machine-readable report, and keep enough history to detect schema drift.

## Quick Start

```powershell
python -m contract_harbor validate --contract examples/order_contract.json --data examples/orders_valid.csv
python -m contract_harbor inspect --contract examples/order_contract.json
python -m contract_harbor serve --host 127.0.0.1 --port 8128
```

Run the test suite:

```powershell
python -m unittest discover -s tests
```

## Project Layout

- `contract_harbor/config`: contract loading and normalization.
- `contract_harbor/io`: file detection and record readers.
- `contract_harbor/rules`: validation rule implementations.
- `contract_harbor/engine`: orchestration, scoring, and report generation.
- `contract_harbor/storage`: local history and schema snapshot persistence.
- `contract_harbor/server`: HTTP request handling.
- `tests`: unit and integration tests.

## Development Tasks This Repo Supports

This repository can naturally produce real development work, including:

- Add a new validation rule, such as regex checks or foreign-key checks.
- Change the report format while preserving CLI and HTTP compatibility.
- Fix edge cases in CSV type inference or malformed JSONL handling.
- Add persistence backends beyond local files.
- Refactor the server to support authentication or multipart upload.
- Expand tests for drift detection, freshness windows, and failure scoring.

