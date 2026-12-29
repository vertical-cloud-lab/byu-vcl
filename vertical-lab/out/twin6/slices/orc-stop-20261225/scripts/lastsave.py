#!/usr/bin/env python3
# ORC session 427-51741765495: for each run still going in a running task of saas_max, saas_orc and bound_max, its
# newest kept save (UTC stamp and simulated day from keep/ckpt and the waves' ids.log) and its previous ones, so a run
# that has not saved at the end of its recent waves stands out. Read-only; prints no paths.
import re, subprocess
from pathlib import Path
H = Path.home() / "vcl_hpc"
q = subprocess.run(["squeue", "--me", "-h", "-o", "%i|%j|%T"], capture_output=True, text=True).stdout
SAVE = re.compile(r"(\S+): stopped at day ([0-9.]+) and saved")
for ln in sorted(q.splitlines()):
    jid, name, st = ln.split("|")
    plan = name[6:]
    if plan not in ("saas_max", "saas_orc", "bound_max") or "_" not in jid: continue
    arr, k = jid.split("_")
    log = (H / "logs" / f"twin6-{plan}_{arr}_{k}.out").read_text(errors="replace")
    i = log.rfind(" ids, "); seg = log[log.rfind("\n", 0, i) + 1:]
    ended = {l.split(":")[0].strip() for l in seg.splitlines()[1:] if ":" in l and ("stopped at day" in l or "ERROR" in l or " Al " in l)}
    plan_json = next((H / "twin6" / plan).glob("*.json"))
    import json
    runs = next(j["runs"] for j in json.load(open(plan_json))["jobs"] if int(j["job"]) == int(k))
    days = {}
    for lg in sorted((H / "twin6" / plan / "keep" / "logs" / f"job-{k}").glob("*/ids.log")):
        for m in SAVE.finditer(lg.read_text(errors="replace")):
            days.setdefault(m.group(1).split()[-1], []).append((lg.parent.name, m.group(2)))
    for r in runs:
        if r in ended: continue
        d = H / "twin6" / plan / "keep" / "ckpt" / f"job-{k}" / r
        stamps = sorted(p.name.split(".")[0] for p in d.glob("*.ckpt.xz")) if d.exists() else []
        if not stamps: continue
        dd = days.get(r, [])
        print(f"{plan} {jid} {r}: {len(stamps)} saves; newest {stamps[-1]} (day {dd[-1][1] if dd else '?'}); before: {', '.join(stamps[-4:-1])}")
