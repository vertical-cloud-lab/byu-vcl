# ORC session 427-51741765495: for each running or pending twin6 task of the six stopped plans, how its runs have ended
# so far (stopped and saved / finished with a row / error / not started) and how many are still going. Reads the task's
# Slurm log only. Prints no paths.
import os, re, subprocess, sys, time
from pathlib import Path
PLANS = ["tier1b_orc", "bound_max", "decade_pkgfn3", "decade_bofn3", "saas_orc", "saas_max"]
H = Path.home() / "vcl_hpc"
q = subprocess.run(["squeue", "--me", "-h", "-o", "%i|%j|%T|%M|%l|%S"], capture_output=True, text=True).stdout
rows = []
for ln in q.splitlines():
    jid, name, st, el, lim, start = ln.split("|")
    if not name.startswith("twin6-"): continue
    plan = name[6:]
    if plan not in PLANS: continue
    m = re.match(r"(\d+)_(\d+)$", jid)
    if not m:
        rows.append((plan, jid, st, el, "-", "-", "-", "-", "-", "-")); continue
    arr, k = m.groups()
    log = H / "logs" / f"twin6-{plan}_{arr}_{k}.out"
    n = stopped = fin = err = notst = 0; days = []
    if log.exists():
        txt = log.read_text(errors="replace")
        # only the last attempt (a requeue appends)
        i = txt.rfind(" ids, ")
        seg = txt[txt.rfind("\n", 0, i) + 1:] if i >= 0 else ""
        mm = re.match(r"(\d+) ids, (\d+) already done, (\d+) to run", seg)
        if mm: n = int(mm.group(3))
        for l in seg.splitlines()[1:]:
            if ": stopped at day " in l:
                stopped += 1; days.append(re.search(r"stopped at day ([\d.]+)", l).group(1))
            elif ": ERROR " in l: err += 1
            elif ": not started" in l: notst += 1
            elif re.search(r": Al -?[\d.]+", l): fin += 1
    going = n - stopped - fin - err - notst
    mt = time.strftime("%H:%MZ", time.gmtime(log.stat().st_mtime)) if log.exists() else "-"
    rows.append((plan, jid, st, el, n, stopped, fin, err, going, mt))
print("plan | task | state | elapsed | to run | stopped+saved | finished | error | still going | log updated")
for r in sorted(rows): print(" | ".join(str(x) for x in r))
print("tasks:", len(rows), " runs still going:", sum(r[8] for r in rows if isinstance(r[8], int)))
