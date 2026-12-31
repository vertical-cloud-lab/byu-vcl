"""Do this session's runs reproduce the runs PRs 652 and 656 committed? (Same code, same seeds, same pins.)

    python check_repro_msnt606.py REF_RUNS.json [--results DIR] [--out repro606.md]

REF_RUNS.json holds the committed runs' purchase sequences, taken from digital-alloy-lab with `git show` (not
copied into this repository): {"<source>|k<kappa>|<kind>|<seed>": {"rows": [[spent, best_validated, action], ...]}}
with source pr656 (library-reference/results, b9c08a0), pr652 (rerun-651/results-opt, a14314c) or stored
(results/, the talk's runs). A run "matches" when its spend sequence and its best tested alloy at every purchase are
the same to 1e-9; otherwise the table gives its final best against the committed one.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# this session's method -> (source, kind) of the committed runs made by the same code
SAME_CODE = {
    "random": [("pr656", "random_stored"), ("stored", "random")],
    "ax_bo": [("pr656", "ax_ei")],
    "tiered": [("pr656", "tiered_lib")],
    "bofn_reuse": [("pr656", "bofn_reuse_lib")],
    "ei": [("pr652", "ei_nofloor")],
    "pkgfn_twin": [("pr652", "pkgfn")],
}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--out", default=str(HERE / "analysis" / "repro606.md"))
    a = ap.parse_args(argv)
    ref = json.loads(Path(a.ref).read_text())
    rows = []
    for p in sorted(Path(a.results).glob("k*/*.json")):
        d = json.loads(p.read_text())
        m, k, s = d["method"], float(d["kappa"]), int(d["seed"])
        for src, kind in SAME_CODE.get(m, []):
            r = ref.get(f"{src}|k{k:g}|{kind}|{s}")
            if r is None:
                continue
            mine = [(x["spent"], x["best_validated"]) for x in d["rows"] if x.get("action") != "end"]
            theirs = [(x[0], x[1]) for x in r["rows"]]
            same = len(mine) == len(theirs) and all(abs(a1 - b1) < 1e-9 and abs(a2 - b2) < 1e-9 for (a1, a2), (b1, b2) in zip(mine, theirs))
            rows.append((m, k, s, src, kind, same, mine[-1][1], theirs[-1][1], len(mine), len(theirs)))
    L = ["# Reproduction of the committed runs", "",
         "Same code, seed and kappa as a run committed in digital-alloy-lab; \"same\" means the same spend sequence and the same "
         "best tested alloy after every purchase (to 1e-9).", "",
         "| Method here | Committed as | kappa | Runs compared | Same | Different (final best here / committed) |", "|---|---|---|---|---|---|"]
    groups = {}
    for m, k, s, src, kind, same, a1, b1, n1, n2 in rows:
        groups.setdefault((m, src, kind, k), []).append((s, same, a1, b1, n1, n2))
    for (m, src, kind, k), v in sorted(groups.items()):
        diff = [f"s{s}: {a1:.4f} / {b1:.4f} ({n1} vs {n2} rows)" for s, same, a1, b1, n1, n2 in v if not same]
        L.append(f"| {m} | {src} `{kind}` | {k:g} | {len(v)} | {sum(1 for x in v if x[1])} | {'; '.join(diff) or '–'} |")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
