"""Stage 0, slow day 359: the stuck run's decision log, day by day.

    python out/twin6/checks/pilot606/stage0/slow/bursts606.py ART_DIR OUT_JSON

Reads ``ART_DIR/logs_vertical_gpbo7_cal_s6/flaime_al_gpbo7_cal_s6/decisions.jsonl`` (one record per full search of
the aluminum planner; a resumed job appends the searches it repeats, so a decision index can appear more than once:
the last record of each index is the one the saved run kept) and ``ART_DIR/vertical_gpbo7_cal_s6.mem.jsonl`` (one
line per simulated day). Writes, per simulated day from 300: the searches, their hours, the designs in flight at
each, the seconds each took, and the job time the day cost. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ART, OUT = Path(sys.argv[1]), Path(sys.argv[2])
recs = [json.loads(x) for x in (ART / "logs_vertical_gpbo7_cal_s6" / "flaime_al_gpbo7_cal_s6" /
                                "decisions.jsonl").open()]
last = {}
for r in recs:
    last[r["idx"]] = r
rep = len(recs) - len(last)
by = defaultdict(list)
for i in sorted(last):
    r = last[i]
    by[int(r["day"])].append(r)
mem = [json.loads(x) for x in (ART / "vertical_gpbo7_cal_s6.mem.jsonl").open()]
cpu_day = {}
for a, b in zip(mem, mem[1:]):
    if b["day"] == a["day"] + 1 and b["cpu_s"] >= a["cpu_s"]:   # same process both ends
        cpu_day[int(a["day"])] = round(b["cpu_s"] - a["cpu_s"], 1)
rows = []
for d in range(300, max(by) + 1):
    L = by.get(d, [])
    hours = [round((r["day"] - d) * 24.0, 2) for r in L]
    gaps = [round(h2 - h1, 2) for h1, h2 in zip(hours, hours[1:])]
    rows.append(dict(day=d, searches=len(L), hours=hours, hourly_run=sum(1 for g in gaps if g <= 1.01),
                     pending=[r["pending"] for r in L], n_base=[r["n_base"] for r in L],
                     wall_s=[round(r["wall_s"]) for r in L], wall_sum_s=round(sum(r["wall_s"] for r in L)),
                     cpu_day_s=cpu_day.get(d)))
bursts = [r for r in rows if r["hourly_run"] >= 2]
out = dict(records=len(recs), decisions=len(last), repeated_records=rep, days=rows,
           burst_days=[r["day"] for r in bursts],
           summary=dict(mean_searches_per_day=round(sum(r["searches"] for r in rows) / len(rows), 2),
                        mean_wall_per_search_s=round(sum(r["wall_sum_s"] for r in rows) /
                                                     max(sum(r["searches"] for r in rows), 1)),
                        max_searches_in_a_day=max(r["searches"] for r in rows)))
OUT.write_text(json.dumps(out, indent=1))
for r in rows:
    print(f"day {r['day']}: {r['searches']} searches at hours {r['hours']}, pending {r['pending']}, "
          f"s {r['wall_s']} (sum {r['wall_sum_s']}), day cpu {r['cpu_day_s']}")
print("burst days (2+ searches an hour apart):", out["burst_days"], "| repeated records:", rep)
print(json.dumps(out["summary"]))
