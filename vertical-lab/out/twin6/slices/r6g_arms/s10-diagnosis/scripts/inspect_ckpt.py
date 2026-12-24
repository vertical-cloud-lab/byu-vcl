"""Inspect the s10 checkpoint: run id, days, segments, the loop's hour and step, the campaigns' state."""
import sys, time, json
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
import os
os.environ.setdefault("TWIN_PIN", "portable")
from twin import repro  # noqa: F401  (the pin is applied on import, as bench6 does)
from twin import ckpt6
t0 = time.time()
st = ckpt6.load(sys.argv[1])
print("load s", round(time.time() - t0, 1))
print("keys", sorted(st))
print("run_id", st["run_id"], "days", st["days"])
print("segments", json.dumps(st["segments"], indent=1))
print("gp", st["gp"])
tw = st["tw"]
L = tw._loop
print("loop g", L["g"], "day", L["g"] / 24.0, "step", L["step"], "q", len(L["q"]), "ends", len(L["ends"]))
print("thk", L.get("thk"))
print("dirty", L["dirty"], "last", L["last"])
print("held", {k: {c: len(v) for c, v in d.items()} for k, d in L["held"].items()})
print("type", type(tw).__name__, "h", tw.h)
for k, c in tw.campaigns.items():
    print("==", k, type(c).__name__, "policy", type(c.policy).__name__)
    print("  demonstrated", len(c.demonstrated), "designs", len(c.designs), "pending", len(c.pending))
    pol = c.policy
    for attr in ("nodes", "net", "gps"):
        if hasattr(pol, attr):
            print("  policy has", attr)
    print("  policy attrs", sorted(a for a in vars(pol))[:80])
