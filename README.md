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
