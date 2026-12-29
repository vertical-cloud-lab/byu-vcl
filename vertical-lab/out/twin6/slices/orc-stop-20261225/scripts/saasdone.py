#!/usr/bin/env python3
# ORC session 427-51741765495: the run ids with a row in each SAAS plan's job worktrees on ORC (read-only), one per line.
import json, sys
from pathlib import Path
H = Path.home() / "vcl_hpc" / "twin6"
for plan in ("saas_orc", "saas_max", "saas_bofn"):
    ids = set()
    for f in (H / plan / "jobs").glob("job-*/vertical-lab/out/twin6/runs/*.jsonl"):
        if f.name.endswith(".errors.jsonl"): continue
        for ln in f.read_text().splitlines():
            if ln.strip():
                try: r = json.loads(ln)
                except Exception: continue
                import re
                m = re.search(r"events/(.+?)\.json(?:\.xz)?$", r.get("events_file") or "")
                ids.add(m.group(1) if m else "?")
    for i in sorted(ids): print(plan, i)
