# File Integrity Monitor

Generate a SHA-256 baseline for a directory and compare future scans for added, changed and deleted files. Use only on directories you own or administer.

## Run

```sh
python app.py baseline ./sample baseline.json
python app.py verify ./sample baseline.json
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Defensive filesystem monitoring

Scan files and stream SHA-256 digests into a baseline dictionary; compare keys and hashes against a later scan.

## Data contract and behavior

The baseline is a JSON map from normalized relative path to digest. Keep it outside the monitored directory.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Added, deleted and modified files in an isolated temporary directory.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Protect baselines and audit logs, add scheduled scans and more extensive filesystem safety checks.
