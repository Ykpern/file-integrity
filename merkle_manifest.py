"""Merkle-tree manifest roots and changed-leaf verification."""

import hashlib

def manifest(files):
    return {name: hashlib.sha256((name+"\0"+value).encode()).hexdigest()
            for name,value in sorted(files.items())}
def root(leaves):
    level = [bytes.fromhex(x) for x in leaves.values()]
    if not level:
        return hashlib.sha256(b"").hexdigest()
    while len(level)>1:
        if len(level)%2: level.append(level[-1])
        level = [hashlib.sha256(level[i]+level[i+1]).digest() for i in range(0,len(level),2)]
    return level[0].hex()
def analyze(data):
    before = dict(data["baseline"])
    after = dict(before)
    for name,value in data["changes"].items():
        if value is None: after.pop(name,None)
        else: after[name]=value
    a,b=manifest(before),manifest(after)
    return {"baseline_root":root(a),"current_root":root(b),
            "changed":sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)),
            "unchanged":sorted(k for k in a.keys()&b.keys() if a[k]==b[k])}
