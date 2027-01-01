"""PR 606 stage 0: the paired check of the noise fixes inside the planners, new against the pilot's version.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/paired_s0.py [RUNS_DIR]     # -> paired_s0.json, paired_s0.md (here)

``RUNS_DIR`` (default ``stage0/results/runs``, as ``results/fetch_s0.py`` commits them) holds one directory a run, as ``ci/stage0_606.yml`` uploads them (the artifact
``stage0-NAME`` unpacked into ``RUNS_DIR/NAME``). A pair is the same lab, planner, seed and horizon with
``noise=fixed`` (``NAME``) and ``noise=pilot`` (``NAME`` with ``_pn``); both ran under part 2's recommendation rule
and stage 0's job script, so they differ only in the planners' noise handling.

**A test for faults, not a verdict on the methods** (Sterling, 2026-12-30). What it looks for:

* runs that raised, never finished or never decided, and decisions that stopped (the planners' counters);
* a new version that does clearly worse than the pilot's on the same seeds: a 90 % paired t-interval of new minus old
  wholly on the bad side, for B (the best new alloy's true utility by the horizon), days and dollars to T90
  (``plan/reach/target606.py``'s rule: 90 % of the seed's oracle, reached only by a test whose true utility clears it,
  misses at the horizon and the lab's cap), R (the true utility of part 2's recommendation at the horizon) and the
  share of tested new alloys that truly fail;
* the share of new alloys that truly fail should not rise: V1 makes the planners' feasibility a new build's, which
  should make them more careful, not less.

A flag is a reason to look, not a finding: with 4-8 seeds and seven planners, one of the many intervals can fall on
the bad side by chance. The truth is read only to score. Everything is simulated.
"""
import json
import lzma
import math
import pickle
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
VL = HERE.parents[4]
sys.path.insert(0, str(VL))                                # rows unpickle against twin/
sys.path.insert(0, str(PILOT / "plan" / "reach"))
import target606 as T                                      # noqa: E402  (target_values, reach, the caps)

KEY = "flaime_al"
NAME_RE = re.compile(r"^(vertical|conventional)_(.+?)(_pn)?_s(\d+)(?:_d(\d+))?(?:_scr(\w+))?$")
CAP = {"vertical": 1.4e6, "conventional": 0.3e6}           # target606's caps (the pilot's year-end spend, rounded up)


def parse(name):
    m = NAME_RE.match(name)
    if not m:
        return None
    lab, arm, pn, seed, days, scr = m.groups()
    return dict(lab=lab, arm=arm, variant="pilot" if pn else "fixed", seed=int(seed),
                hz=int(days) if days else None, screen=scr or "pilot")


def load_run(d: Path):
    name = d.name
    p = parse(name)
    if p is None:
        return None
    st = json.loads((d / f"{name}.status.json").read_text()) if (d / f"{name}.status.json").exists() else {}
    out = dict(name=name, **p, status=st.get("status", "none"), day=st.get("day"))
    row_p = d / f"{name}.row.pkl.xz"
    if not row_p.exists():
        memx = d / f"{name}.mem.jsonl.xz"
        if memx.exists():
            lines = [json.loads(x) for x in lzma.open(memx, "rt").read().splitlines() if x.strip()]
            out["mem_day"] = lines[-1].get("day") if lines else None
        return out
    with lzma.open(row_p, "rb") as fh:
        row = pickle.load(fh)
    H = float(p["hz"] or st.get("day") or 365)
    out["H"] = H
    c = row["campaigns"][KEY]
    dem = c["demonstrated"]
    new = sorted((x for x in dem if not x.get("ref") and x["t_h"] / 24.0 <= H + 1e-9), key=lambda x: x["t_h"])
    tests = [(x["t_h"] / 24.0, float(x["spent"]), float(x["u"]), int(x["design"])) for x in new]
    tv = T.target_values(p["seed"], KEY)["T90"]
    h = T.reach(tests, tv)
    out.update(B=max([u for _, _, u, _ in tests], default=0.0), n_new=len({t[3] for t in tests}),
               fail=(float(np.mean([u <= 0.0 for _, _, u, _ in tests])) if tests else None),
               T90=tv, reached=h is not None, days=min(h[0], H) if h else H,
               usd=min(h[1], CAP[p["lab"]]) if h else CAP[p["lab"]], spent=float(c["spent"]))
    rec_p = d / f"{name}.rec.json"
    if rec_p.exists():
        R = json.loads(rec_p.read_text())
        last = [x.get(KEY) for x in (R.get("rec") or []) if isinstance(x.get(KEY), dict)]
        last = [x for x in last if abs(float(x.get("day", -1)) - H) < 0.5]
        r = (last[-1].get("rec") if last else None) or {}
        out["R"] = float(r.get("true") or 0.0) if last else 0.0
        out["cpu_h"] = (R.get("cpu_run_s") or 0.0) / 3600.0
    mem = d / f"{name}.mem.jsonl"
    memx = d / f"{name}.mem.jsonl.xz"                      # as committed (stage0/results/fetch_s0.py)
    if mem.exists() or memx.exists():
        txt = mem.read_text() if mem.exists() else lzma.open(memx, "rt").read()
        lines = [json.loads(x) for x in txt.splitlines() if x.strip()]
        cnt = (lines[-1].get("counts") or {}).get(KEY, {}) if lines else {}
        out["mem_day"] = lines[-1].get("day") if lines else None
        # the random arms count filter calls, not decisions (``bo7.RandomFiltered``: ``filt_calls``; stage 0 flagged
        # every random_filtered run as never deciding before this, 2026-12-31)
        out["decisions"] = (cnt.get("decisions") or 0) + (cnt.get("filt_calls") or 0) if cnt else None
    return out


def _rel(p):
    try:
        return str(Path(p).resolve().relative_to(VL))
    except ValueError:
        return str(p)


def ci90(x):
    x = np.asarray([v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))], float)
    if len(x) < 2:
        return (float(x.mean()) if len(x) else None, None, None, len(x))
    m, s = float(x.mean()), float(x.std(ddof=1))
    h = stats.t.ppf(0.95, len(x) - 1) * s / math.sqrt(len(x))
    return (m, m - h, m + h, len(x))


# measure, the direction that is worse for the new version (+1: larger is worse)
MEASURES = (("B", -1), ("days", +1), ("usd", +1), ("R", -1), ("fail", +1))


def main(argv):
    root = Path(argv[0]) if argv else HERE / "results" / "runs"
    dirs = sorted(p for p in root.iterdir() if p.is_dir())
    runs = [r for r in (load_run(d) for d in dirs) if r]
    other = [d.name for d in dirs if parse(d.name) is None]
    rerun = HERE / "faults" / "fault3" / "runs"        # a rerun with fault 3's fix replaces a run that raised
    if not argv and rerun.exists():
        for d in sorted(p for p in rerun.iterdir() if p.is_dir()):
            r = load_run(d)
            raised = [x for x in runs if r and x["name"] == r["name"] and x["status"] == "none"]
            if r and r["status"] == "done" and raised:
                runs = [x for x in runs if x["name"] != r["name"]] + [dict(r, rerun_of=raised[0].get("mem_day"))]
    by = {(r["lab"], r["arm"], r["seed"], float(r.get("H") or r["hz"] or 365), r["screen"], r["variant"]): r
          for r in runs}
    groups = sorted({k[:2] + (k[3],) for k in by if k[5] == "fixed" and k[4] == "pilot"})
    res, flags = [], []
    for r in runs:
        if r.get("rerun_of") is not None:
            flags.append(f"`{r['name']}`: raised on day {r['rerun_of']:g} of its hosted run (fault 3); rerun with the "
                         f"fix from its day-315 checkpoint (`faults/fault3/runs/`), which this table uses")
        if r["status"] != "done":
            if r["status"] == "none":                     # no status file: it raised (the console log has why)
                last = r.get("mem_day")
                flags.append(f"`{r['name']}`: raised before finishing" + (f" (its last memory record: day {last:g})" if last else "")
                             + "; see stage0/faults/faults_s0.md")
            else:
                flags.append(f"`{r['name']}`: {r['status']}" + (f" at day {r['day']}" if r.get("day") else ""))
        elif r.get("decisions") == 0 and r["arm"] not in ("random_uniform",):
            flags.append(f"`{r['name']}`: no decisions by its horizon")
    for lab, arm, days in groups:
        pairs = []
        for (l2, a2, s, d2, scr, v), r in by.items():
            if (l2, a2, d2, scr, v) == (lab, arm, days, "pilot", "fixed"):
                o = by.get((lab, arm, s, days, "pilot", "pilot"))
                if o and r.get("B") is not None and o.get("B") is not None:
                    pairs.append((s, r, o))
        if not pairs:
            continue
        g = dict(lab=lab, arm=arm, days=int(days or 365), seeds=sorted(s for s, _, _ in pairs), measures={})
        for m, worse in MEASURES:
            dif = [(r.get(m) - o.get(m)) if (r.get(m) is not None and o.get(m) is not None) else None
                   for _, r, o in pairs]
            mean, lo, hi, n = ci90(dif)
            new = [r.get(m) for _, r, _ in pairs if r.get(m) is not None]
            old = [o.get(m) for _, _, o in pairs if o.get(m) is not None]
            g["measures"][m] = dict(new=float(np.mean(new)) if new else None, old=float(np.mean(old)) if old else None,
                                    diff=mean, lo=lo, hi=hi, n=n)
            if lo is not None and ((worse > 0 and lo > 0) or (worse < 0 and hi < 0)):
                flags.append(f"{lab} `{arm}` (day {g['days']}): new minus old {m} {mean:+.3g} [{lo:+.3g}, {hi:+.3g}], "
                             f"on the worse side")
        g["reached"] = dict(new=sum(r["reached"] for _, r, _ in pairs), old=sum(o["reached"] for _, _, o in pairs),
                            n=len(pairs))
        g["cpu_h"] = dict(new=float(np.mean([r.get("cpu_h") or 0 for _, r, _ in pairs])),
                          old=float(np.mean([o.get("cpu_h") or 0 for _, _, o in pairs])))
        res.append(g)
    paired_names = set()
    for (l2, a2, s, d2, scr, v), r in by.items():
        o = by.get((l2, a2, s, d2, scr, "pilot" if v == "fixed" else "fixed"))
        if o is not None:
            paired_names |= {r["name"], o["name"]}
    unpaired = sorted(r["name"] for r in runs if r["name"] not in paired_names)
    out = dict(runs=runs, groups=res, flags=flags, unpaired=unpaired)
    (HERE / "paired_s0.json").write_text(json.dumps(out, indent=1, default=str))
    L = ["# Stage 0: the noise fixes inside the planners, new against the pilot's version (paired)", "",
         "Written by `paired_s0.py`. Each row pairs the same lab, planner, seed and horizon run twice under stage 0's "
         "job script and part 2's recommendation rule, with the planners' noise handling new (`noise=fixed`: V1 + V2 "
         "+ V3) and the pilot's (`noise=pilot`). A test for faults, not a verdict on the methods. Differences are new "
         "minus old with 90 % paired t-intervals. B: the best new alloy's true utility by the horizon. Days and "
         "dollars to T90 (90 % of the seed's oracle; misses count at the horizon and the lab's cap). R: the true "
         "utility of part 2's recommendation at the horizon. Fail: the share of tested new alloys whose true utility "
         "is 0. Everything is simulated.", "",
         "**Rows replaced on 2026-12-31** (`results/superseded/README.md`): the 24 `random_filtered` runs, rerun with "
         "aluminum's mineral-burden cap (fault 2), and `vertical_bofn7_pn_s3_d240`, rerun with fault 3's fix (run "
         "52954273732, code 0adfdbd). The table reads `results/runs/`, which holds the replacements; the old rows are "
         "in `results/superseded/`.", "",
         f"{len(runs)} runs read from `{_rel(root)}`; {sum(r['status'] == 'done' for r in runs)} finished. Not in this "
         f"table: {len(other)} runs whose names are not a pair's ({', '.join(f'`{n}`' for n in other)}; the speed "
         "cut's check is `cutcheck_s0.md`), and "
         f"{len(unpaired)} runs with no partner of the other noise variant ({', '.join(f'`{n}`' for n in unpaired)}: "
         "the full-year cost check, the new arms and the screen cases).", "",
         "| Lab | Planner | Day | Seeds | B: new / old / diff [90 %] | Days to T90: diff [90 %] | $k to T90: diff [90 %] "
         "| R: diff [90 %] | Fail share: new / old | Reached T90: new / old | CPU-h a run: new / old |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]

    def f(x, k=3):
        return "–" if x is None else f"{x:+.{k}f}"

    for g in res:
        M = g["measures"]
        b, dd, uu, rr, ff = M["B"], M["days"], M["usd"], M["R"], M["fail"]
        L.append(f"| {g['lab']} | `{g['arm']}` | {g['days']} | {len(g['seeds'])} | "
                 f"{b['new']:.3f} / {b['old']:.3f} / {f(b['diff'])} [{f(b['lo'])}, {f(b['hi'])}] | "
                 f"{f(dd['diff'], 0)} [{f(dd['lo'], 0)}, {f(dd['hi'], 0)}] | "
                 f"{f(uu['diff'] and uu['diff'] / 1e3, 0)} [{f(uu['lo'] and uu['lo'] / 1e3, 0)}, "
                 f"{f(uu['hi'] and uu['hi'] / 1e3, 0)}] | "
                 f"{f(rr['diff'])} [{f(rr['lo'])}, {f(rr['hi'])}] | "
                 f"{(ff['new'] or 0):.2f} / {(ff['old'] or 0):.2f} | {g['reached']['new']} / {g['reached']['old']} of "
                 f"{g['reached']['n']} | {g['cpu_h']['new']:.2f} / {g['cpu_h']['old']:.2f} |")
    L += ["", "**Flags** (a reason to look, not a finding):", ""]
    L += [f"- {x}" for x in flags] or ["- none"]
    (HERE / "paired_s0.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
