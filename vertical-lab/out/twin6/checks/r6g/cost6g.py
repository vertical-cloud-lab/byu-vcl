"""Round 6g (PR 427, 2026-12-18): what each round 6g group's run costs, for its slices plans (notes 18.6).

    python out/twin6/checks/r6g/cost6g.py [PILOT_ROWS_DIR]     # cost6g.json beside this file (bench6.r6g_costs reads it)

Each group of the round 6g experiments (``g_arms``, ``g_arms_cap``, ``g_dec_none``, ``g_dec_slow``, ``g_batch``,
``g_decide``) gets CPU seconds on the runner that timed round 6 (``seconds``, with ``seconds_high``), and how they were
found (pilots shorter than two years are left out: a network's cost a day grows with its rows):

* the conventional planner (``expert``): its two-year pilots on this runner (PILOT_ROWS_DIR: the seeds run, their median
  and largest CPU seconds), scaled by days to the group's horizon; with no pilot, the heuristic's own rows in the same
  lab (tier 1b, five years: the heuristic makes at least as many alloys, so it is the larger);
* the conventional lab's BOFN and pKGFN with round 6g's switches: the larger of tier 1b's own rows (round 6c, five
  years: the median and the largest) and the two-year pilots scaled by days, times 1.25 for the GP work of the larger
  nodes the switches give them (seconds_high 1.5). The pilots are those run with every round 6g switch on (keepsim and
  atomstd, as the plans run), or, for a policy with none, its keepsim pilots from before atomstd; each row reports its
  switches (``r6.r6g.switches``). A run longer than a wave is carried on by checkpoint, so an estimate only packs the
  jobs;
* the automated lab's BOFN and pKGFN with round 6g's switches: round 6f's cost model for the same group without them
  (checks/r6f/cost6f.json), unchanged. keepsim gives the networks the prints they lost while candidates waited, most of
  them before the automated lab's own cell is up, when the nodes are small; atomstd gives them more printable aluminum
  lots throughout, so this may be low, with the same proviso.

Everything is simulated.
"""
from __future__ import annotations

import glob
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))


def _rows(pattern):
    out = []
    for f in sorted(glob.glob(str(ROOT / "out" / "twin6" / "runs" / pattern))):
        with open(f) as fh:
            out += [json.loads(x) for x in fh if x.strip()]
    return out


def _cpu(r):
    return float(r["timing"].get("cpu_seconds") or r["seconds"])


def _late(rec, pol):
    """Tier 1's late rate a day (median, 75th percentile) for the automated lab's ``pol`` (checks/r6c/cost.json)."""
    for k, v in (rec.get("late_rate") or {}).items():
        if pol in k and "vertical" in k:
            if isinstance(v, dict):
                return float(v.get("median") or v.get("p50")), float(v.get("p75") or v.get("median"))
            return float(v[0]), float(v[1])
    raise SystemExit(f"no late rate for {pol} in checks/r6c/cost.json")


def main(argv):
    from twin import bench6 as B
    every = set(B.R6G_KEYS)
    pil, full = {}, {}
    if argv:
        for f in sorted(Path(argv[0]).glob("*.json")):
            r = json.loads(f.read_text())
            c = r["cfg"]
            if not (c.get("opts") or {}).get("r6g") or int(r["days_run"]) < 730:
                continue
            sw = ((r.get("r6") or {}).get("r6g") or {}).get("switches") or {}
            on = {k for k, v in sw.items() if v} >= every
            pil.setdefault((c["lab"], c["policy"]), []).append((int(r["days_run"]), _cpu(r), on))
    for k, v in pil.items():                    # a network's pilots with every switch on, if it has any (the plans')
        full[k] = k[1] in ("bofn3", "pkgfn3") and any(x[2] for x in v)
        if full[k]:
            pil[k] = [x for x in v if x[2]]
    tier1b = {}
    for r in _rows("arms.slice-tier1b-*.jsonl"):
        c = r["cfg"]
        tier1b.setdefault((c["lab"], c["policy"]), []).append(_cpu(r))
    r6f = json.loads((ROOT / "out" / "twin6" / "checks" / "r6f" / "cost6f.json").read_text())["groups"]
    groups = {}
    names = ("g_arms", "g_arms_cap", "g_dec_none", "g_dec_slow", "g_batch", "g_decide")
    import lzma
    capped = {}
    with lzma.open(ROOT / "out" / "twin6" / "runs" / "arms_pre.jsonl.xz", "rt") as fh:
        for x in fh:
            r = json.loads(x)
            c = r["cfg"]
            if c["lab"] == "vertical" and c["stock"] == "reorder":
                capped.setdefault(c["policy"], []).append(_cpu(r))
    late = json.loads((ROOT / "out" / "twin6" / "checks" / "r6c" / "cost.json").read_text())
    for name in names:
        for c in B.EXPERIMENTS[name]:
            if c["seed"] != 0:
                continue
            g = B.group_key(c)
            D = int(c["days"])
            lab, pol = c["lab"], c["policy"]
            if pol == "expert":
                p = pil.get((lab, pol))
                if p:
                    sec = [s * D / d for d, s, _ in p]
                    est = dict(seconds=round(statistics.median(sec), 1), seconds_high=round(max(sec), 1),
                               how=f"its two-year pilots on this runner ({len(p)} seeds; median and largest CPU "
                                   f"seconds), times {D}/730 days")
                else:
                    t = tier1b[(lab, "fast")]
                    est = dict(seconds=round(statistics.median(t) * D / 1826, 1), seconds_high=round(max(t) * D / 1826, 1),
                               how=f"the heuristic's own rows in the {lab} lab (tier 1b, five years: median and largest "
                                   f"CPU seconds), times {D}/1826 days")
            elif lab == "conventional":
                t = tier1b[(lab, pol)]
                cand = [statistics.median(t) * D / 1826]
                hi = [max(t) * D / 1826]
                how = f"tier 1b's own rows (median and largest CPU seconds, five years, times {D}/1826)"
                p = pil.get((lab, pol))
                if p:
                    sec = [s * D / d for d, s, _ in p]
                    cand.append(statistics.median(sec))
                    hi.append(max(sec))
                    kind = ("with every round 6g switch on" if full.get((lab, pol))
                            else "with keepsim, before atomstd")
                    how += f" or its {len(p)} two-year pilots {kind}, times {D}/730 days, the larger"
                est = dict(seconds=round(1.25 * max(cand), 1), seconds_high=round(1.5 * max(hi), 1),
                           how=how + ", times 1.25 for the larger nodes round 6g's switches give the networks "
                                     "(seconds_high: the largest, times 1.5)")
            elif not B.heavy(c):                    # the automated lab's networks, capped (``g_arms_cap``)
                t = capped[pol]
                lr = _late(late, pol)
                est = dict(seconds=round(statistics.median(t) + lr[0] * (D - 730), 1),
                           seconds_high=round(max(t) + lr[1] * (D - 730), 1),
                           how=f"tier 1's own two-year runs of the automated lab's {pol}, capped (arms_pre, reorder "
                               f"stock: median and largest CPU seconds), then {D - 730} days at tier 1's late rate "
                               f"({lr[0]:g} CPU-s a day; its 75th percentile, {lr[1]:g}, for seconds_high: "
                               f"checks/r6c/cost.json)")
            else:
                g0 = g.replace("r6g_", "r6c_", 1)
                e = r6f.get(g0)
                if e is None:
                    raise SystemExit(f"no round 6f estimate for {g0}")
                est = dict(seconds=e["seconds"], seconds_high=e.get("seconds_high", e["seconds"]),
                           how="round 6f's cost model for the same group without round 6g's switches "
                               "(checks/r6f/cost6f.json; atomstd's extra prints may make it low): " + e["how"])
            est["seconds_2y"] = round(est["seconds"] * 730 / D, 1)
            groups[g] = est
    rec = dict(made_by="python out/twin6/checks/r6g/cost6g.py" + (f" {argv[0]}" if argv else ""),
               what=__doc__.strip().splitlines()[0],
               pilots={f"{k[0]} {k[1]}": [dict(days=d, cpu_seconds=c, every_switch=bool(o)) for d, c, o in v]
                       for k, v in sorted(pil.items())}, groups=groups)
    (HERE / "cost6g.json").write_text(json.dumps(rec, indent=1) + "\n")
    for g, e in groups.items():
        print(f"{g}: {e['seconds'] / 3600:.2f} h (high {e['seconds_high'] / 3600:.2f} h)")


if __name__ == "__main__":
    main(sys.argv[1:])
