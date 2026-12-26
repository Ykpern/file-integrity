"""Run a simulated filesystem integrity audit with revision baselines, change classification, and SHA-256 evidence for every altered entry."""
from integrity_scanner import scan, compare
from pathlib import Path
from tempfile import TemporaryDirectory

def base_run(data):
    with TemporaryDirectory() as d:
        root = Path(d)

        def apply(entries):
            for name, value in entries.items():
                p = (root / name).resolve()
                if not p.is_relative_to(root) or p == root:
                    raise ValueError('Unsafe path')
                if value is None:
                    p.unlink(missing_ok=True)
                else:
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(value, encoding='utf-8')
        apply(data['baseline'])
        before = scan(root)
        apply(data['changes'])
        after = scan(root)
        delta = compare(before, after)
        evidence = {k: {'before': before.get(k), 'after': after.get(k)} for k in sorted(set().union(*delta.values()))}
        return {'delta': delta, 'evidence': evidence, 'baseline_count': len(before), 'current_count': len(after), 'clean': not any(delta.values())}


from merkle_manifest import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
