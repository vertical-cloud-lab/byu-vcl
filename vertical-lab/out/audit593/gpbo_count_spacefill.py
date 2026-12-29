"""Count, per campaign, how many new designs GP-BO started before its 4th final result (GPBO3's `len(obs) < 4` branch:
space-filling Sobol picks), and how many after. Reads committed event logs only."""
import json, lzma, sys
from pathlib import Path
VL = Path(str(__import__("pathlib").Path(__file__).resolve().parents[2]))
files = sorted((VL / "out/twin6/events").glob("r6c_conventional_external_gpbo_generous_s*.json.xz"))
for f in files:
    d = json.load(lzma.open(f))
    for k in ("flaime_al", "onr_cu"):
        start = {}
        for e in d["events"]:
            if e["campaign"] == k and e.get("node") == "powder" and e.get("design") is not None:
                start.setdefault(e["design"], e["t0_h"])
        dem = sorted(r["t_h"] for r in d["results"] if r["campaign"] == k and r["type"] == "demonstrated")
        t4 = dem[3] if len(dem) >= 4 else float("inf")
        before = sum(1 for t in start.values() if t < t4)
        print(f.name, k, "designs started:", len(start), "| demonstrated:", len(dem),
              "| 4th result on day", round(t4 / 24, 1) if t4 < 1e18 else None,
              "| started before it:", before, "(8 of them the initial design)")

print("--- where the demonstrated results came from (designs started before vs after the 4th result)")
for f in files:
    d = json.load(lzma.open(f))
    print(f.name, "horizon_days", d["meta"].get("horizon_days"))
    for k in ("flaime_al", "onr_cu"):
        start = {}
        for e in d["events"]:
            if e["campaign"] == k and e.get("node") == "powder" and e.get("design") is not None:
                start.setdefault(e["design"], e["t0_h"])
        dem = sorted((r for r in d["results"] if r["campaign"] == k and r["type"] == "demonstrated"), key=lambda r: r["t_h"])
        t4 = dem[3]["t_h"] if len(dem) >= 4 else float("inf")
        pre = [r for r in dem if start.get(r["design"], 0) < t4]
        post = [r for r in dem if start.get(r["design"], 0) >= t4]
        bp = max((r["u_true"] for r in pre), default=None); bq = max((r["u_true"] for r in post), default=None)
        print(f"  {k}: results from pre-model designs {len(pre)} (best u_true {bp}), from model picks {len(post)} (best {bq})")
