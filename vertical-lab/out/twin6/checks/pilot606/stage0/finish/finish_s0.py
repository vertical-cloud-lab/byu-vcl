"""PR 606 stage 0: the pilot's last run, ``vertical_gpbo7_cal_s6``, carried on from its day-358 save to day 365 on the
session's own runner, and filed with the pilot's other 119 runs.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/finish/finish_s0.py RUN_DIR

RUN_DIR is the run's directory after ``pilot606.py vertical gpbo7_cal 6 365 RUN_DIR legacy=1 inday=1 fast=1``,
started from a copy of the pilot's artifact ``pilot606-vertical_gpbo7_cal_s6`` (run 52771220842; its checkpoint at day
358, 113,755,540 bytes). ``legacy=1``: the pilot's import order, noise handling and recommendation rule; ``inday=1``:
it may stop and save inside a simulated day; ``fast=1``: fast606's cuts (exact in algebra; the picks kept, below).

It writes, as fetch606.extract does for the other runs, ``results/runs/vertical_gpbo7_cal_s6/`` (row, recommendations,
status, restarts, console logs as ``*_log.txt``, the memory log compressed, the trace's tested designs), and here
``finish_s0.json``: each decision of days 358-365 the pilot's own jobs had also logged before they were stopped,
compared pick by pick (the pilot's stuck attempts logged days 359.17-359.33 twice, on two runners), the decision
times, and the run's CPU. Everything is simulated."""
import json
import lzma
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
NAME = "vertical_gpbo7_cal_s6"
PILOT_LINES = 265            # decisions.jsonl lines in the pilot's artifact (the stuck attempts' included)


def main(run_dir):
    src = Path(run_dir)
    dst = PILOT / "results" / "runs" / NAME
    dst.mkdir(parents=True, exist_ok=True)
    for f in (f"{NAME}.row.pkl.xz", f"{NAME}.rec.json", f"{NAME}.status.json", f"{NAME}.restarts.jsonl"):
        shutil.copy2(src / f, dst / f)
    for f in sorted(src.glob("console_*.log")):
        shutil.copy2(f, dst / (f.name[:-4] + "_log.txt"))
    with lzma.open(dst / f"{NAME}.mem.jsonl.xz", "wb", preset=9) as fh:
        fh.write((src / f"{NAME}.mem.jsonl").read_bytes())
    t = json.load(lzma.open(src / f"{NAME}.trace.json.xz", "rt"))
    t["campaigns"] = {k: dict(c, designs=[d for d in c["designs"] if d.get("lots") or d.get("builds")
                                          or d.get("tests")])
                      for k, c in t["campaigns"].items()}
    t["extract"] = "designs with a lot, a build or a test only (fetch606.extract); finished by PR 606's stage 0"
    with lzma.open(dst / f"{NAME}.trace_tested.json.xz", "wt", preset=9) as fh:
        json.dump(t, fh)

    out = dict(name=NAME, run_dir=str(src), decisions=[], compared=[])
    for camp in sorted((src / f"logs_{NAME}").iterdir()):
        f = camp / "decisions.jsonl"
        if not f.exists():
            continue
        L = [json.loads(x) for x in open(f) if x.strip()]
        n0 = PILOT_LINES if camp.name.startswith("flaime_al") else 0
        old, new = L[:n0], L[n0:]
        for r in new:
            out["decisions"].append(dict(campaign=r["campaign"], idx=r["idx"], day=r["day"], wall_s=r["wall_s"],
                                         n_base=r.get("n_base")))
            for o in (o for o in old if o["idx"] == r["idx"]):
                pa = [np.asarray(p["z"], float) for p in r["picks"]]
                pb = [np.asarray(p["z"], float) for p in o["picks"]]
                same = len(pa) == len(pb) and all(np.array_equal(a, b) for a, b in zip(pa, pb))
                out["compared"].append(dict(idx=r["idx"], day=r["day"], same_picks=bool(same),
                                            wall_s_pilot=o["wall_s"], wall_s_cut=r["wall_s"]))
    st = json.loads((src / f"{NAME}.status.json").read_text())
    rec = json.loads((src / f"{NAME}.rec.json").read_text())
    out["status"] = st.get("status")
    out["cpu_run_s_all_segments"] = rec.get("cpu_run_s")
    seg = (st.get("timing") or {}).get("segments") or []
    out["last_segment"] = seg[-1] if seg else None
    (HERE / "finish_s0.json").write_text(json.dumps(out, indent=1, default=str))
    same = sum(c["same_picks"] for c in out["compared"])
    print(f"{NAME}: {len(out['decisions'])} decisions on days 358-365; compared with the pilot's attempts: "
          f"{same} of {len(out['compared'])} the same picks; status {out['status']}")


if __name__ == "__main__":
    main(sys.argv[1])
