from integrity_scanner import scan, compare
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as directory:
    p = Path(directory)
    (p / 'a').write_text('hello')
    (p / 'b').write_text('old')
    before = scan(p)
    (p / 'a').write_text('changed')
    (p / 'b').unlink()
    (p / 'c').write_text('new')
    assert compare(before, scan(p)) == {'added': ['c'], 'deleted': ['b'], 'changed': ['a']}
print('Integrity test passed')
