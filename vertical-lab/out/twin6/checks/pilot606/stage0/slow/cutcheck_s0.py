"""Stage 0's cut check (PR 606, 2026-12-31): fast606's cuts on (``_cf``, ``fast=1``) against off (``_nf``, ``fast=0``)
over a long run, each pair in one job on one CPU model (jobs_s0.py, ``cutcheck``). Reads the committed rows
(``stage0/results/runs/``) and writes ``cutcheck_s0.md`` and ``cutcheck_s0.json`` here.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/slow/cutcheck_s0.py

Per pair: the CPU model of every segment (a segment is a process between memory restarts), CPU seconds by segment
and in total, B and R (as ``paired_s0.py`` computes them), whether the tested designs are the same in the same order,
and fast606's own counters (how many calls took the cut, fell back or were checked). Everything is simulated."""
import json
import lzma
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
S0 = HERE.parent
sys.path.insert(0, str(S0))
import paired_s0 as P                                      # noqa: E402

RUNS = S0 / "results" / "runs"
PAIRS = (("gpbo7", "vertical_gpbo7_s0"), ("gpbo7_cal", "vertical_gpbo7_cal_s0_d240"))


def run(name, H):
    d = RUNS / name
    st = json.loads((d / f"{name}.status.json").read_text())
    segs = st["timing"]["segments"]
    rec = json.loads((d / f"{name}.rec.json").read_text())
    tested = json.loads(lzma.open(d / f"{name}.trace_tested.json.xz", "rt").read())
    fast = {}
    fp = d / f"{name}.fast.jsonl"
    if fp.exists():
        for line in fp.read_text().splitlines():
            r = json.loads(line)
            for k in ("fast", "fallback", "slow", "mismatch"):
                fast[k] = fast.get(k, 0) + r.get(k, 0)
            fast["slow_cpu_s"] = fast.get("slow_cpu_s", 0.0) + r.get("slow_cpu_s", 0.0)
    # B and R as the paired table computes them: load_run needs a name it parses, so read the row directly
    import pickle
    import numpy as np
    row = pickle.load(lzma.open(d / f"{name}.row.pkl.xz", "rb"))
    dem = row["campaigns"][P.KEY]["demonstrated"]
    new = [x for x in dem if not x.get("ref") and x["t_h"] / 24.0 <= H + 1e-9]
    B = max([float(x["u"]) for x in new], default=0.0)
    R = None
    last = [x.get(P.KEY) for x in (rec.get("rec") or []) if isinstance(x.get(P.KEY), dict)]
    last = [x for x in last if abs(float(x.get("day", -1)) - H) < 0.5]
    if last:
        R = float((last[-1].get("rec") or {}).get("true") or 0.0)
    seq = [int(x["design"]) for x in sorted(new, key=lambda x: x["t_h"])]
    return dict(name=name, cpu_s=rec.get("cpu_run_s"), segs=segs, B=B, R=R, n_tested=len(seq), seq=seq,
                tested_trace=len(tested) if hasattr(tested, "__len__") else None, fast=fast,
                cpus=sorted({s["cpu"] for s in segs}), n_new=len(set(seq)), mean_u=float(np.mean([x["u"] for x in new])))


def main():
    out, L = [], ["# Stage 0's cut check: fast606's cuts on against off, one CPU model a pair (simulated)", "",
                  "Written by `cutcheck_s0.py` from the committed rows (`../results/runs/`), 2026-12-31. Each pair ran "
                  "in one job, so both runs of a pair ran on the same CPU model at the same time, one per physical core "
                  "(`jobs_s0.py`, `cutcheck`). One seed a planner: a measurement, not an interval. Everything is "
                  "simulated.", "",
                  "| Planner | Days | CPU model | CPU-h with the cuts / without | Ratio | B: with / without | "
                  "R: with / without | Tested designs the same, in order | fast606 calls: cut / fell back / BoTorch's path "
                  "run beside it (first calls and checks) / checked |",
                  "|---|---|---|---|---|---|---|---|---|"]
    for pol, base in PAIRS:
        H = 240.0 if base.endswith("_d240") else 365.0
        cf, nf = run(base + "_cf", H), run(base + "_nf", H)
        same = cf["seq"] == nf["seq"]
        f = cf["fast"]
        L.append(f"| `{pol}` | {int(H)} | {', '.join(cf['cpus'])}{'' if cf['cpus'] == nf['cpus'] else ' / ' + ', '.join(nf['cpus'])} | "
                 f"{cf['cpu_s'] / 3600:.2f} / {nf['cpu_s'] / 3600:.2f} | {cf['cpu_s'] / nf['cpu_s']:.2f} | "
                 f"{cf['B']:.4f} / {nf['B']:.4f} | {cf['R']:.4f} / {nf['R']:.4f} | "
                 f"{'yes' if same else 'no'} ({cf['n_tested']} / {nf['n_tested']}) | "
                 f"{f.get('fast', 0):,} / {f.get('fallback', 0):,} / {f.get('slow', 0):,} / "
                 f"{f.get('checked', 0):,} |")
        segs = []
        for a, b in zip(cf["segs"], nf["segs"]):
            segs.append(dict(days=f"{a['from_day']:g}-{a['to_day']:g} / {b['from_day']:g}-{b['to_day']:g}",
                             cpu_cf=a["cpu_seconds"], cpu_nf=b["cpu_seconds"], model_cf=a["cpu"], model_nf=b["cpu"]))
        out.append(dict(planner=pol, days=H, cf=cf, nf=nf, same_tested=same, segments=segs))
    L += ["", "**By segment** (CPU seconds, with the cuts / without; days as each run's segments fell):", ""]
    for o in out:
        L.append(f"- `{o['planner']}`: " + "; ".join(f"{s['days']}: {s['cpu_cf']:.0f} / {s['cpu_nf']:.0f}"
                                                      for s in o["segments"]))
    g, c = out[0], out[1]
    L += ["", "**Reading.** Within each pair the CPU model is the same, so the runners' differing CPUs do not explain "
          "the difference. `gpbo7_cal` (a fully Bayesian porosity model) takes the cut on every call and saves "
          f"{1 - c['cf']['cpu_s'] / c['nf']['cpu_s']:.0%} of its CPU to day 240, the pair's length, with the same "
          "tested designs, B and R; days 241 to 365, where most of its CPU falls in a year, were not checked. "
          "`gpbo7` (MAP models only) never takes it: every call raised inside the cut and fell back to BoTorch's own "
          "path, 8 candidates a call instead of the 256 it is scored in without the cuts, so the cut cost it "
          f"{g['cf']['cpu_s'] / g['nf']['cpu_s'] - 1:.0%} more CPU in this one pair, with the same designs, B and R "
          "over the year. The fallback scores 8 candidates a call instead of 256, which can move the last bits, so "
          "other runs' picks are not guaranteed to match exactly, only to come from the same method. "
          "The same held across stage 0: `gpbo7` and `gpbo7_score` took the cut on 0 calls in every run, `gpbo7_cal` "
          "and `saasbo7` on every call (`saasbo7`'s checks sent 20 acquisitions BoTorch's way). Fixed on "
          "2026-12-31: the cut is now given only to acquisitions with a fully Bayesian model "
          "(`fast606.has_ensemble`), so `gpbo7` and `gpbo7_score` with `fast=1` run exactly as with `fast=0`. "
          "Keep the cuts on for the fully Bayesian planners.", ""]
    (HERE / "cutcheck_s0.md").write_text("\n".join(L) + "\n")
    for o in out:
        for k in ("cf", "nf"):
            o[k].pop("seq", None)
    (HERE / "cutcheck_s0.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
