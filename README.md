# File Integrity Monitor

A file integrity baseline makes filesystem changes auditable even when timestamps or filenames alone are not enough. This is a defensive, local demonstration of detecting new, modified and removed content.

[![Tests](https://github.com/Ykpern/file-integrity/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/file-integrity/actions/workflows/tests.yml)

## A baseline with four outcomes

`a.txt` changes, `b.txt` disappears, `nested/c.txt` is added, and `untouched.txt` remains identical. The report marks the inventory unclean and lists the affected paths rather than returning only a root mismatch.

| Evidence in report | Observed value |
| --- | --- |
| Whether the main comparison found changes (`clean`) | `false` |
| Added, modified and removed paths (`delta`) | `{"added": ["nested/c.txt"], "deleted": ["b.txt"], "changed": ["a.txt"]}` |
| Paths whose leaf digest did not change (`engineering_analysis.unchanged`) | `["untouched.txt"]` |

`baseline` maps filenames to text; `changes` adds or replaces values, with null representing deletion.

Input from [`examples/scenario.json`](examples/scenario.json):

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

## File hashes and a Merkle summary

The scanner hashes file bytes with SHA-256 and compares a new inventory to a baseline. The independent Merkle manifest hashes names and content at the leaves and combines adjacent digests into a root; changed leaves identify the affected names, while an unchanged file retains its digest.

A root comparison is a coarse integrity signal; leaf-level comparisons explain what differs. Including names in the leaf representation makes the manifest sensitive to path changes as well as content.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`integrity_scanner.py`](integrity_scanner.py) | Scan and compare hashes | `scan`, `compare` |
| [`integrity_audit.py`](integrity_audit.py) | Evidence and changed paths (scenario orchestration) | `base_run`, `run` |
| [`merkle_manifest.py`](merkle_manifest.py) | Build Merkle manifest roots | `manifest`, `root`, `analyze` |

## Boundaries of the checks

This is a point-in-time integrity check, not a real-time endpoint agent or protected baseline signing system.

Further work: Protect baselines and audit logs, add scheduled scans and more extensive filesystem safety checks.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/file-integrity.git
cd file-integrity
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Use the committed examples directory as a harmless monitored tree. Keep the baseline outside it, and choose a new baseline filename if one already exists.

```sh
python integrity_scanner.py baseline ./examples baseline.json
python integrity_scanner.py verify ./examples baseline.json
```

## Verification and regression cases

[`test_merkle_manifest.py`](test_merkle_manifest.py) checks the sample invariants, including:

```python
self.assertNotEqual(report['baseline_root'], report['current_root'])
self.assertEqual(report['unchanged'], ['untouched.txt'])
```

Core checks: Added, deleted and modified files in an isolated temporary directory.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_integrity_scanner.py
python test_integrity_audit.py
python test_server.py
python test_merkle_manifest.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Change a single text file and add a nested path; examine the root change and individual evidence.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
