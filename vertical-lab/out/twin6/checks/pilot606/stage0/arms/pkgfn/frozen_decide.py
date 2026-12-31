"""``pkgfn_authors``'s decision on frozen data (PR 606, stage 0): bofn7's own rows at one of issue 605's frozen
decisions (``out/twin6/checks/bofn605/paired/freeze/conventional/flaime_al_s1_d180.pkl.xz``: the conventional lab,
seed 1, day 185.5; 43 CALPHAD, 37 powder, 24 part and 14 property rows), through ``PKGFNAuthors.pk_decide`` (the
authors' network, posterior-mean maximizer and pKGFN node choice), N times in a row with the chosen group's mapping
into the domain. The live twin's run did not reach its first network decision in this session's time (the shared
runner was at a load of 15 on 4 cores); this exercises the decision itself at the twin's real sizes.

The inventory is read from the rows, since a frozen record has no view: ``P`` every composition with a CALPHAD row,
``R`` every lot's powder row (W, CALPHAD, its powder), ``T`` every part row with no property row at the same design
(an untested build). Costs: CALPHAD $1, a new design the frozen cost line's median over ``P``'s compositions, a
reprint $900, a test $270 (``campaign.estimate``'s EDM fee 150 + 120 at the generous stock; a stand-in here). The
search is the ``reduced`` preset; ``PKGFN_MAX_ITEMS`` caps each group's items (test only). Everything is simulated.

    python out/twin6/checks/pilot606/stage0/arms/pkgfn/frozen_decide.py [N]
"""
import json
import lzma
import os
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ.setdefault("PKGFN_MAX_ITEMS", "3")
import twin  # noqa: E402,F401
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bofn7 as BF  # noqa: E402
from twin.opt import pkgfn_authors_s0 as PK  # noqa: E402

N_DEC = int(sys.argv[1]) if len(sys.argv) > 1 else 2
SRC = ROOT / "out/twin6/checks/bofn605/paired/freeze/conventional/flaime_al_s1_d180.pkl.xz"
rec = pickle.load(lzma.open(SRC))
c0 = time.process_time()
pl = PK.make("pkgfn_authors", "flaime_al", 1)
pl._setup_opt()
dom = pl.dom
assert [nd.name for nd in pl.nodes] == [n for n, _, _ in rec["nodes"]], "bofn7's nodes changed"
assert list(dom.names) == list(rec["names"])


class _D:
    cu_ref = None


N = BF.NetData(pl.nodes, _D())
for name, (U, Pa, Y) in rec["rows"].items():
    for u, pa, y in zip(U, Pa, Y):
        N.add(name, u, pa, y)
E = dom.E
cost = AO.CostModel(rec["cost"]["c0"], np.array(rec["cost"]["s"]))


def inventory():
    inv = {}
    U, Pa, Y = rec["rows"]["c_kou"]
    Y2 = rec["rows"]["c_tl"][2]
    seen, rows, items = set(), [], []
    for u, y1, y2 in zip(U, Y, Y2):
        k = tuple(np.round(np.asarray(u)[:E] * dom.hi, 3))
        if k in seen:
            continue
        seen.add(k)
        rows.append(list(np.asarray(u)[:E]) + [y1, y2])
        items.append(k)
    inv["P"] = (rows, items)
    U, Pa, Y = rec["rows"]["p_ox"]
    Ys = rec["rows"]["p_sat"][2]
    inv["R"] = ([list(np.asarray(u)[:E]) + list(pa) + [y1, y2] for u, pa, y1, y2 in zip(U, Pa, Y, Ys)],
                [f"lot{i}" for i in range(len(U))])
    Ut = {tuple(np.round(np.asarray(u), 9)) for u in rec["rows"]["ys"][0]}
    U, Pa, Y = rec["rows"]["log_por"]
    Yc = rec["rows"]["log_crack"][2]
    rows, items = [], []
    for i, (u, pa, lp, lc) in enumerate(zip(U, Pa, Y, Yc)):
        if tuple(np.round(np.asarray(u), 9)) in Ut:
            continue
        u = np.asarray(u)
        rows.append(list(u[pl.pk_print]) + list(u[:E]) + list(pa[:2]) + [lp, lc])
        items.append(f"build{i}")
    inv["T"] = (rows, items)
    if PK.MAX_ITEMS:
        inv = {g: (r[:PK.MAX_ITEMS], it[:PK.MAX_ITEMS]) for g, (r, it) in inv.items()}
    return inv


out = []
for i in range(N_DEC):
    t0 = time.process_time()
    s0 = {k: dict(x) for k, x in PK.STATS.items()}
    inv = inventory()
    Zp = [np.r_[np.array(k), np.zeros(dom.P)] for k in inv["P"][1]]
    for z in Zp:
        z[E:] = dom.from_unit(np.full((1, dom.d), 0.5))[0][E:]
    gcost = {"C": 1.0, "P": float(np.median(cost(np.array(Zp)))), "R": BF.REUSE_USD, "T": 270.0}
    group, gi, new_x, vals, z_best, r = pl.pk_decide(N, _D(), inv, gcost, 50_000.0)
    x = new_x.detach().reshape(-1).numpy()
    r["chosen_input"] = [round(float(t), 5) for t in x]
    if group == "C":
        z = z_best.copy()
        z[:E] = np.clip(x[:E], 0, 1) * dom.hi
        zg, changed, fb = pl.to_domain(z)
        r["mapped"] = dict(changed=changed, fallback=fb, violations_before=dom.check_exact(z),
                           comp={e: round(float(zg[dom.ix[e]]), 3) for e in dom.elements if zg[dom.ix[e]] > 0},
                           exact_ok=not dom.check_exact(zg), on_grid=bool(np.allclose(zg[:E], np.round(zg[:E], 3))))
    r["cpu_s"] = round(time.process_time() - t0, 1)
    r["evals"] = {k: PK.STATS[k]["evals"] - s0.get(k, {}).get("evals", 0) for k in PK.STATS}
    r["search_s"] = {k: round(PK.STATS[k]["s"] - s0.get(k, {}).get("s", 0.0), 1) for k in PK.STATS}
    # map every group's candidate too, for the record (C's composition into the domain)
    print("DECISION", i, json.dumps(r, default=str), flush=True)
    out.append(r)
    pl.n_dec += 1
print(json.dumps(dict(source=str(SRC.relative_to(ROOT)), n=len(out), total_cpu_s=round(time.process_time() - c0, 1),
                      counts={k: pl.counts[k] for k in pl.counts if k.startswith(("pk_", "mapped"))},
                      stats=PK.STATS, vendored=PK.V.source, shims=list(PK.V.shims))))
(HERE / "frozen_decisions.json").write_text(json.dumps(out, indent=1, default=str))
