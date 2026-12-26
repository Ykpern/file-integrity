# File Integrity Monitor

[![Tests](https://github.com/Ykpern/file-integrity/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/file-integrity/actions/workflows/tests.yml)

A file integrity baseline makes filesystem changes auditable even when timestamps or filenames alone are not enough. This is a defensive, local demonstration of detecting new, modified and removed content.

## How it works

The scanner hashes file bytes with SHA-256 and compares a new inventory to a baseline. The independent Merkle manifest hashes names and content at the leaves and combines adjacent digests into a root; changed leaves identify the affected names, while an unchanged file retains its digest.

### Merkle manifest construction

The independent integrity check constructs roots from sorted filename/content leaves, then compares the leaf maps to identify changed and unchanged paths.

```mermaid
flowchart TD
    A["Baseline file map"] --> B["Apply added, replaced and removed values"]
    A --> C["Hash sorted baseline leaves"]
    B --> D["Hash sorted current leaves"]
    C --> E["Initialize baseline tree independently"]
    D --> F["Initialize current tree independently"]
    E --> G{"Current tree has multiple nodes at level?"}
    F --> G
    G -->|Yes| H["Duplicate odd tail and hash adjacent pairs"]
    H --> G
    G -->|No| I["Record root for each manifest"]
    C --> J["Compare baseline and current leaf maps"]
    D --> J
    J --> K["Changed and unchanged paths"]
    I --> L["Integrity evidence"]
    K --> L
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/file-integrity.git
cd file-integrity
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Use the committed examples directory as a harmless monitored tree. Keep the baseline outside it, and choose a new baseline filename if one already exists.

```sh
python integrity_scanner.py baseline ./examples baseline.json
python integrity_scanner.py verify ./examples baseline.json
```

## Input and sample results

`baseline` maps filenames to text; `changes` adds or replaces values, with null representing deletion.

| Field | Shape in the fixture |
| --- | --- |
| `baseline` | object (3 keys) |
| `changes` | object (3 keys) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "baseline": {
    "a.txt": "old",
    "b.txt": "remove",
    "untouched.txt": "same"
  },
  "changes": {
    "a.txt": "new",
    "b.txt": null,
    "nested/c.txt": "added"
  }
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `clean` | Whether the main comparison found changes | `false` |
| `delta` | Added, modified and removed paths | `{"added": ["nested/c.txt"], "deleted": ["b.txt"], "changed": ["a.txt"]}` |
| `engineering_analysis.unchanged` | Paths whose leaf digest did not change | `["untouched.txt"]` |

The `engineering_analysis` section comes from `merkle_manifest.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change a single text file and add a nested path; examine the root change and individual evidence.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`integrity_scanner.py`](integrity_scanner.py) | Scan and compare hashes. |
| [`integrity_audit.py`](integrity_audit.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`merkle_manifest.py`](merkle_manifest.py) | Build Merkle manifest roots. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Added, deleted and modified files in an isolated temporary directory.

The scenario and `merkle_manifest.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_merkle_manifest.py`](test_merkle_manifest.py) pins the following sample expectations (excerpt):

```python
self.assertNotEqual(report['baseline_root'], report['current_root'])
self.assertEqual(report['unchanged'], ['untouched.txt'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_integrity_scanner.py
python test_integrity_audit.py
python test_server.py
python test_merkle_manifest.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a point-in-time integrity check, not a real-time endpoint agent or protected baseline signing system.

A natural next step would be to protect baselines and audit logs, add scheduled scans and more extensive filesystem safety checks.
