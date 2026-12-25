"""Cu 'fast' arm (funnel): which made designs came from the funnel's own 256-design screen and which from the HPC
stream (no 'sim' booking of their own)."""
import json, lzma, sys, glob, collections
from pathlib import Path
EV = Path(__file__).resolve().parents[1] / "twin6" / "events"
files = sys.argv[1:] or sorted(glob.glob(str(EV / "r6*_fast_*_s0.json.xz")))
for f in files:
    log = json.load(lzma.open(f))
    simd, made, first_made = set(), set(), {}
    nodes = collections.Counter()
    for e in log["events"]:
        if e.get("campaign") != "onr_cu" or e.get("design") is None:
            continue
        nodes[(e.get("node"), e.get("what"))] += 0
        if e.get("node") == "sim":
            simd.add(e["design"])
        if e.get("what") in ("powder", "atomize") or (e.get("node") in ("powder",)):
            made.add(e["design"])
            first_made.setdefault(e["design"], e["t0_h"])
    whats = collections.Counter((e.get("node"), e.get("what")) for e in log["events"] if e.get("campaign") == "onr_cu")
    print(Path(f).name, "own-screen sims:", len(simd), "designs with powder:", len(made),
          "of which own-screen:", len(made & simd), "stream:", len(made - simd))
    if f == files[0]:
        print("  booking kinds (node, what) top:", whats.most_common(12))
