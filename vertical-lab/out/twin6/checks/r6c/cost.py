"""Round 6c: what a day past two years costs, from tier 1's own rows (runs/arms_pre.jsonl.xz).

    python out/twin6/checks/r6c/cost.py          # writes cost.json beside it

A run that a job stopped at its time limit and a later job carried on records each job's share (``timing.segments``:
the CPU, the simulated days and the CPU seconds). A segment that starts on day 560 or later and covers at least 20 days
gives that run's late rate, CPU seconds a simulated day, in the reference runner's seconds (an AMD EPYC 7763 is 2.1
times as slow as the 9V45 and 9V74 runners: twin/bench6.py plan ``--speed``). In the automated lab BOFN's and pKGFN's
rates stop growing after about day 560: their GP nodes reach the 600 points a node keeps (twin/opt/gp.py ``max_n``:
the newest half and a random half of the rest), and the stream's cost is the same every day. twin/bench6.py
``timings`` prices a round 6c run past two years at its arm's median late rate (``late_rate``); the 75th percentile
is the high case. The heuristic, the funnel and the conventional lab's networks cost about the same every day: they
scale by days. Everything is simulated.
"""
import json
import lzma
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = HERE.parents[1] / "runs" / "arms_pre.jsonl.xz"
SLOW = {"7763": 2.1}


def norm(cpu: str) -> float:
    return next((f for k, f in SLOW.items() if k in (cpu or "")), 1.0)


def main():
    rows = [json.loads(l) for l in lzma.open(ROWS, "rt")]
    out = dict(what=__doc__.strip().splitlines()[0], made_by="python out/twin6/checks/r6c/cost.py",
               rows=str(ROWS.relative_to(HERE.parents[2])), min_from_day=560, min_days=20, slow=SLOW, arms={})
    for pol in ("fast", "bofn3", "pkgfn3"):
        for lab in ("vertical", "conventional"):
            for stock in ("reorder", "lean"):
                rs = [x for x in rows if x["cfg"]["lab"] == lab and x["cfg"]["policy"] == pol
                      and x["cfg"]["stock"] == stock]
                tot, late = [], []
                for x in rs:
                    seg = x["timing"].get("segments")
                    if seg:
                        tot.append(sum(s["cpu_seconds"] / norm(s["cpu"]) for s in seg))
                        for s in seg:
                            if s["from_day"] >= 560 and s["to_day"] - s["from_day"] >= 20:
                                late.append(s["cpu_seconds"] / norm(s["cpu"]) / (s["to_day"] - s["from_day"]))
                    else:
                        tot.append(x["timing"]["cpu_seconds"] / norm(x["env"].get("cpu", "")))
                tot.sort()
                late.sort()
                rec = dict(n=len(rs), seconds_2y_median=round(st.median(tot), 1),
                           seconds_2y_p75=round(tot[int(0.75 * (len(tot) - 1))], 1))
                if len(late) >= 5:
                    rec.update(late_n=len(late), late_rate_median=round(st.median(late), 1),
                               late_rate_p75=round(late[int(0.75 * (len(late) - 1))], 1),
                               late_rate_max=round(late[-1], 1))
                out["arms"][f"{pol}/{lab}/{stock}"] = rec
    # the rate a round 6c arm is priced at: both stock rules' segments together (generous stock buys no more often)
    out["late_rate"] = {}
    for pol in ("bofn3", "pkgfn3"):
        v = []
        for x in rows:
            if x["cfg"]["lab"] == "vertical" and x["cfg"]["policy"] == pol:
                for s in x["timing"].get("segments") or []:
                    if s["from_day"] >= 560 and s["to_day"] - s["from_day"] >= 20:
                        v.append(s["cpu_seconds"] / norm(s["cpu"]) / (s["to_day"] - s["from_day"]))
        v.sort()
        out["late_rate"][f"{pol}/vertical"] = dict(n=len(v), median=round(st.median(v), 1),
                                                   p75=round(v[int(0.75 * (len(v) - 1))], 1), max=round(v[-1], 1))
    (HERE / "cost.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["late_rate"]))
    for k, v in out["arms"].items():
        print(k, v)


if __name__ == "__main__":
    main()
