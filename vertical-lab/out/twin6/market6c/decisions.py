"""What round 6c's trade-off rule buys used on this folder's market (summary.csv), item by item, in expectation.

    python out/twin6/market6c/decisions.py [--against OLD_SUMMARY.csv]      # decisions.md and decisions.json

The rule is ``twin.round6c.used_rule6c`` (notes 14.1): the saving *s* (a share of the new price, net of the expected
dud and fault), the expected days sooner *d*, the binding weight *w*, and the score s/0.20 + w*d/15 (buy at 2 or more,
with d >= -30). ``--against`` adds the decision on another market (round 6's copy, before the refresh). The decisions
don't depend on the seed: a run draws only whether a unit bought used is a dud or faulty, and its leads. Everything
is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))


def decide(summary: Path) -> dict:
    from twin import round6c as R6C
    m = R6C.load_market6c(summary)
    s = R6C.build_schedule6c(0, "parallel", dict(used=True), market=m)
    return s["used_rule"]


def main(argv):
    from twin import econ as E
    names = {it.key: it.name for it in E.items("vertical_lab")}
    capex = {it.key: it.capex for it in E.items("vertical_lab")}
    new = decide(HERE / "summary.csv")
    old = decide(Path(argv[argv.index("--against") + 1])) if "--against" in argv else None
    rows = []
    for k, r in sorted(new.items(), key=lambda kv: (-kv[1]["bought_used"], -kv[1]["score"])):
        o = (old or {}).get(k)
        rows.append(dict(item=k, name=names.get(k, k), capex_new=capex.get(k), market=r["market"], used_ok=r["used_ok"],
                         w=r["w"], saving=r["saving"], days_sooner=r["days_sooner"], score=r["score"], p_dud=r["p_dud"],
                         p_fault=r["p_fault"], how=r["how"], bought_used=r["bought_used"],
                         options=r["options"], before=None if o is None else dict(
                             bought_used=o["bought_used"], saving=o["saving"], days_sooner=o["days_sooner"],
                             score=o["score"])))
    (HERE / "decisions.json").write_text(json.dumps(dict(made_by="python out/twin6/market6c/decisions.py"
                                                         + (" --against <round 6's summary.csv>" if old else ""),
                                                         rows=rows), indent=1) + "\n")
    n_used = sum(r["bought_used"] for r in rows)
    L = ["# What round 6c's trade-off rule buys used", "",
         f"Made by `python out/twin6/market6c/decisions.py`{' --against' if old else ''} on this folder's "
         "`summary.csv` (round 6's survey refreshed on 2026-12-05). In expectation, item by item, for the automated "
         "lab (the conventional lab buys nothing). *s*: the expected saving as a share of the new price, net of the "
         "chance of a dud and of a repairable fault; *d*: the expected days sooner it is online (negative: later); *w*: "
         "the days' weight by how much the station binds; score = *s*/0.20 + *w*·*d*/15, bought at 2 or more with "
         "*d* ≥ −30 (notes 14.1). Pickup: collected ourselves within North America, where that scores better than "
         f"freight. {n_used} of {len(rows)} items are bought used. Everything is simulated.", "",
         "| Item | New price | Used market | w | s | d (days) | Score | P(dud) | P(fault) | How | Bought used |"
         + (" Before the refresh: bought / s / d |" if old else ""),
         "|---|---|---|---|---|---|---|---|---|---|---|" + ("---|" if old else "")]
    for r in rows:
        b = r["before"]
        L.append(f"| {r['name']} (`{r['item']}`) | ${(r['capex_new'] or 0) / 1e3:,.0f}k | {r['market']} | "
                 f"{r['w']:.2f} | {r['saving']:+.2f} | {r['days_sooner']:+.0f} | {r['score']:.2f} | "
                 f"{r['p_dud']:.3f} | {r['p_fault']:.2f} | {r['how']} | {'**yes**' if r['bought_used'] else 'no'} |"
                 + (f" {'yes' if b['bought_used'] else 'no'} / {b['saving']:+.2f} / {b['days_sooner']:+.0f} |"
                    if b else (" - |" if old else "")))
    (HERE / "decisions.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
