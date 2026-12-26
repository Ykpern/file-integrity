import argparse
import hashlib
import json
from pathlib import Path

def scan(root):
    root = Path(root).resolve()
    results = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            with path.open("rb") as file:
                results[path.relative_to(root).as_posix()] = hashlib.file_digest(file, "sha256").hexdigest()
    return results

def compare(before, after):
    return {"added": sorted(after.keys() - before.keys()),
            "deleted": sorted(before.keys() - after.keys()),
            "changed": sorted(k for k in before.keys() & after.keys() if before[k] != after[k])}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["baseline","verify"])
    p.add_argument("directory", type=Path)
    p.add_argument("baseline", type=Path)
    a = p.parse_args()
    if a.baseline.resolve().is_relative_to(a.directory.resolve()):
        p.error("Keep baseline outside the monitored directory")
    current = scan(a.directory)
    if a.action == "baseline":
        with a.baseline.open("x", encoding="utf-8") as f:
            json.dump(current, f, indent=2)
    else:
        print(json.dumps(compare(json.loads(a.baseline.read_text()),current), indent=2))
