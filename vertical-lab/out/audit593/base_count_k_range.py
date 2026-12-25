"""Designs something was done with (event logs) whose number of alloying elements is outside the space's k_range,
and which break any Space.check rule (composition only), per arm (seed 0 of each group, or all files given)."""
import json, lzma, sys, glob, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import spaces as S
EV = Path(__file__).resolve().parents[1] / "twin6" / "events"
files = sys.argv[1:] or sorted(glob.glob(str(EV / "r6*_s0.json.xz")))
tot = collections.defaultdict(collections.Counter)
for f in files:
    log = json.load(lzma.open(f))
    name = Path(f).name.split("_s0")[0]
    pol = [p for p in ("fast", "bofn3_saas", "bofn3", "pkgfn3", "expert", "saasbo", "gpbo") if f"_{p}_" in Path(f).name][0]
    made = collections.defaultdict(set)
    for e in log["events"]:
        if e.get("design") is not None and e.get("node") in ("powder", "blend", "ded_small", "print") :
            made[e["campaign"]].add(str(e["design"]))
    for key, sp in (("flaime_al", S.AL), ("onr_cu", S.CU)):
        D = log["designs"].get(key, {})
        for did in made[key]:
            comp = D.get(did)
            if comp is None:
                continue
            k = sum(1 for e, w in comp.items() if e != sp.balance and w > 0)
            d = {e: comp.get(e, 0.0) for e in sp.elements}
            bad = sp.check(d)
            c = tot[(pol, key)]
            c["made"] += 1
            if k < sp.k_range[0]:
                c["k_below"] += 1
            if k > sp.k_range[1]:
                c["k_above"] += 1
            if bad:
                c["check_fails"] += 1
for key in sorted(tot):
    print(key, dict(tot[key]))
