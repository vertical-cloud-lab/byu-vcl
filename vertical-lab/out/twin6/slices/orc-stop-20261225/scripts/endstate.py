#!/usr/bin/env python3
# ORC session 427-51741765495: every twin6 task of the six stopped plans (listed below), its Slurm state and times
# (sacct, UTC) and how its runs ended according to its Slurm log's last attempt: stopped and saved, finished with a
# row, error, not started, still going. Read-only; prints no paths.
import re, subprocess, time
from pathlib import Path
from datetime import datetime, timezone, timedelta
T = {"decade_pkgfn3": "16682602_1 16682602_3 16683422_2", "decade_bofn3": "16682643_1 16682643_2 16683498_3",
     "tier1b_orc": "16682796_1 16682796_2 16682796_4 16682796_5 16682796_6 16682796_8 16683662_3 16683662_7",
     "saas_max": "16685256_1 16685256_3 16687064_2 16689243_4", "saas_orc": "16682062_1 16690430_3 16698873_6",
     "bound_max": "16700169_3 16700169_5 16701688_1 16701688_2 16701688_6 16703292_4"}
H = Path.home() / "vcl_hpc"
ids = ",".join(t for v in T.values() for t in v.split())
out = subprocess.run(["sacct", "-X", "-n", "-P", "-j", ids, "-o", "JobID,State,Start,End,Elapsed"], capture_output=True, text=True).stdout
acct = {}
def utc(s):   # sacct prints ORC local time (MST, UTC-7)
    if not re.match(r"\d{4}-", s): return s
    return (datetime.strptime(s, "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)).strftime("%d %b %H:%M")
for ln in out.splitlines():
    jid, st, s, e, el = ln.split("|")
    acct[jid] = (st.split()[0], utc(s), utc(e), el)
print("plan | task | state | start UTC | end UTC | elapsed | to run | stopped+saved | finished | error | not started | going | days saved")
tot = [0] * 6
for plan, v in T.items():
    for t in v.split():
        arr, k = t.split("_")
        log = H / "logs" / f"twin6-{plan}_{arr}_{k}.out"
        n = stopped = fin = err = notst = 0; days = []
        if log.exists():
            txt = log.read_text(errors="replace"); i = txt.rfind(" ids, ")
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
        st, s, e, el = acct.get(t, ("?", "", "", ""))
        if st not in ("RUNNING", "PENDING"): going_s = f"{going} (task ended)" if going else "0"
        else: going_s = str(going)
        for j, x in enumerate((n, stopped, fin, err, notst, going)): tot[j] += x
        print(" | ".join(str(x) for x in (plan, t, st, s, e, el, n, stopped, fin, err, notst, going_s, ", ".join(days))))
print("totals: to run %d, stopped+saved %d, finished %d, error %d, not started %d, going %d" % tuple(tot))
