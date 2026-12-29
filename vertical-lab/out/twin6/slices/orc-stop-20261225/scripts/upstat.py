"""How many of a pack's bundles each service has verified so far.  python upstat.py LABEL TOTAL BOX.jsonl OD.jsonl [OD2.jsonl]"""
import json, os, sys
label, total = sys.argv[1], int(sys.argv[2]); ok = {"box": set(), "onedrive": set()}; gb = {"box": 0, "onedrive": 0}
for p in sys.argv[3:]:
    if not os.path.exists(p): continue
    for ln in open(p):
        r = json.loads(ln)
        if r["name"].endswith(".tar.zst") and (r.get("hash_match") if r["service"] == "box" else r.get("size_match")):
            if r["name"] not in ok[r["service"]]: ok[r["service"]].add(r["name"]); gb[r["service"]] += r["bytes"] / 1e9
print(f"{label}: Box {len(ok['box'])}/{total} ({gb['box']:.1f} GB), OneDrive {len(ok['onedrive'])}/{total} ({gb['onedrive']:.1f} GB)")
