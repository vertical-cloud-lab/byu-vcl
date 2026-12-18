#!/usr/bin/env python3
"""Flatten a Bambu Studio system preset (follow "inherits" up the chain) and apply overrides."""
import json, sys, pathlib
ROOT = pathlib.Path(__import__("os").environ.get("BBL_PROFILES", "/tmp/bambu/squashfs-root/resources/profiles/BBL"))
def find(kind, name):
    p = ROOT / kind / (name + ".json")
    if p.exists():
        return p
    for q in (ROOT / kind).rglob("*.json"):
        try:
            if json.loads(q.read_text()).get("name") == name:
                return q
        except Exception:
            pass
    raise FileNotFoundError(kind + "/" + name)
def flat(kind, name):
    d = json.loads(find(kind, name).read_text())
    if d.get("inherits"):
        base = flat(kind, d["inherits"])
        base.update(d)
        d = base
    return d
kind, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
over = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
d = flat(kind, name)
d.update(over)
d.pop("inherits", None)
d["from"] = "system" if not over else "User"
d["name"] = name if not over else name + " (deck-fit)"
if over:
    d["inherits"] = name
json.dump(d, open(out, "w"), indent=1)
print(out, len(d), "keys")
