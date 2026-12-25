# Summarize a slice's .errors.jsonl: per entry, its keys other than the traceback, and the traceback's last line.
import json, sys
from pathlib import Path
for f in sys.argv[1:]:
    lines = Path(f).read_text().splitlines()
    print(f"== {Path(f).name}: {len(lines)} entries")
    for i, ln in enumerate(lines):
        e = json.loads(ln)
        tb = str(e.get("error", ""))
        last = [x for x in tb.strip().splitlines() if x.strip()][-1:] or [""]
        other = {k: (v if not isinstance(v, str) or len(v) < 120 else v[:120]) for k, v in e.items() if k != "error"}
        print(f"  {i}: {other} | {last[0][:160]}")
