"""PR 606 stage 0 (plan606.md section 5, search limits): do ``tiered``'s and ``expert``'s candidates lie inside the
model-based planners' search limits?

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/arms/domain_s0.py [seeds=0-7] [trace=PATH ...]   # -> domain_s0.json, .md

The limits are ``arms_s0.planner_domain``: ``acqopt.Domain`` (every element's bound, the 0.05 wt% floor, the element
counts, the caps and copper's rules, every process setting's limits) with aluminum's mineral-burden cap (``bo7``'s MBS
<= 0.174) and copper's 1,250 degC liquidus cap on the open node (round 8), checked exactly on the lab's 0.001 wt% grid
(``arms_s0.outside_domain``). For each seed and campaign:

* ``tiered``: the 256 designs its first screen draws (``Space.sample``, as ``policies3._Tiered3.propose`` draws them,
  same seed stream), all of them and the ones the node passes (the ones it can make);
* ``expert``: its first meeting's known systems (the reference alloys, repaired to the space, at the group's standard
  settings) and the next 60 candidates its one-factor-at-a-time moves offer, screened by its node (``ExpertS0``);
* ``trace=``: the designs a finished run made (each lot's composition and atomizer settings with each build's or
  deposit's settings), from a run's ``.trace.json.xz``.

Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections          # noqa: E402
import json                 # noqa: E402
import lzma                 # noqa: E402
import re                   # noqa: E402
import sys                  # noqa: E402
from pathlib import Path    # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]
sys.path.insert(0, str(LAB))
KEYS = ("flaime_al", "onr_cu")


def _kind(msg: str) -> str:
    """A broken limit's kind, without its numbers."""
    return re.sub(r"[-+]?\d+(\.\d+)?(e[-+]?\d+)?", "#", msg)


def _tally(key, designs):
    from twin.opt import arms_s0
    bad = arms_s0.outside_domain(key, designs)
    c = collections.Counter(_kind(m) for b in bad for m in set(b))
    return dict(n=len(designs), outside=sum(1 for b in bad if b), limits=dict(c.most_common()))


def tiered(seed, key):
    from twin.opt import arms_s0
    p = arms_s0.make("tiered", key, seed).inner
    cands = p.space.sample(p.N_SCREEN, seed=int(p.rng.integers(1 << 30)))
    passed = [d for d in cands if p.passes(arms_s0.screened(key, seed, p.space.composition(d)), p.space.composition(d))]
    return dict(screened=_tally(key, cands), passed=_tally(key, passed))


def expert(seed, key, n_next=60):
    from twin.opt import arms_s0
    p = arms_s0._expert_cls()(key, seed)
    p.bind(None)
    fams = p._family_bases()
    p.families = fams[1:]
    p._set_base(fams[0], float("-inf"))
    nxt = []
    for _ in range(n_next):
        d = p._next()
        if d is None:
            break
        p.tried.add(p._key(d))
        nxt.append(d)
    return dict(known=_tally(key, fams), moves=_tally(key, nxt))


def from_trace(path):
    tr = json.load(lzma.open(path, "rt"))
    out = {}
    for key in KEYS:
        ds = []
        for x in tr["campaigns"][key]["designs"]:
            comp = {e: float(w) for e, w in x["design"].items()}
            for L in x.get("lots") or []:
                parts = [B for B in (x.get("builds") or []) if B.get("lot") == L["id"]] or [None]
                for B in parts:
                    d = dict(comp)
                    d.update({k: float(v) for k, v in (L.get("proc") or {}).items()})
                    if B is not None:
                        prm = B["params"] if isinstance(B["params"], dict) else B["params"][0]
                        d.update({k: float(v) for k, v in prm.items() if isinstance(v, (int, float))})
                    ds.append(d)
        from twin.opt import arms_s0
        names = [v.name for v in arms_s0.planner_domain(key).proc]
        ok = [d for d in ds if all(n in d for n in names)]
        out[key] = dict(_tally(key, ok), skipped_partial=len(ds) - len(ok))
    return out


def main(argv):
    kv = dict(a.split("=", 1) for a in argv if "=" in a and not a.startswith("trace="))
    traces = [a.split("=", 1)[1] for a in argv if a.startswith("trace=")]
    a, _, b = kv.get("seeds", "0-7").partition("-")
    from twin import bench6 as B6        # noqa: F401
    from twin.opt import arms_s0
    arms_s0.set_screen("pilot")
    rows = []
    for seed in range(int(a), int(b or a) + 1):
        for key in KEYS:
            r = dict(seed=seed, key=key, tiered=tiered(seed, key), expert=expert(seed, key))
            rows.append(r)
            print(json.dumps(r), flush=True)
    tr = {str(t): from_trace(t) for t in traces}
    for t, r in tr.items():
        print(t, json.dumps(r), flush=True)
    (HERE / "domain_s0.json").write_text(json.dumps(dict(rows=rows, traces=tr), indent=1))
    lines = ["| campaign | seed | tiered: screened outside | tiered: passed outside | expert: known systems outside | "
             "expert: moves outside | limits broken |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lim = collections.Counter()
        for part in (r["tiered"]["screened"], r["expert"]["known"], r["expert"]["moves"]):
            lim.update(part["limits"])
        t, e = r["tiered"], r["expert"]
        lines.append(f"| {r['key']} | {r['seed']} | {t['screened']['outside']}/{t['screened']['n']} | "
                     f"{t['passed']['outside']}/{t['passed']['n']} | {e['known']['outside']}/{e['known']['n']} | "
                     f"{e['moves']['outside']}/{e['moves']['n']} | "
                     f"{'; '.join(f'{k} ({v})' for k, v in lim.most_common()) or '-'} |")
    for t, r in tr.items():
        for key, x in r.items():
            lines.append(f"| {key} | run {Path(t).name} | made: {x['outside']}/{x['n']} | | | | "
                         f"{'; '.join(f'{k} ({v})' for k, v in x['limits'].items()) or '-'} |")
    (HERE / "domain_s0.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
