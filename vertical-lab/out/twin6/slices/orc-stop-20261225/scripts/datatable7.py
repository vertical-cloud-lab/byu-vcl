"""ORC session 427-52681185319's data table for the final report: one row per pack (where its bundles are on ORC,
bundles, GB, saves, the pack MANIFEST.csv's sha256 as uploaded to Box, bundles kept on Box, saves still only on ORC),
from the ledgers (ledger.py's output) and the original manifests.
  python datatable7.py LABEL=LEDGER.csv:ORIG_MANIFEST.csv:WHAT [...]"""
import csv, hashlib, sys
print("| Pack | What | Bundles on ORC | Bundles | GB | Saves | Manifest sha256 | Box (SHA-1 kept) | Saves only on ORC |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
T = [0, 0.0, 0, 0, 0, 0.0]
for a in sys.argv[1:]:
    label, rest = a.split("=", 1); led, orig, what = rest.split(":", 2)
    rows = list(csv.DictReader(open(led)))
    b = [r for r in rows if r["kind"] == "bundle"]; gb = sum(int(r["bytes"]) for r in b) / 1e9
    kept = {r["file"] for r in b if r.get("box", "").startswith("kept")}
    sv = [r for r in rows if r["kind"] in ("ckpt_kept", "ckpt_live")]
    only = [r for r in sv if r["bundle"] not in kept]
    where = "home `~/`" if b and b[0]["orc"].startswith("~/") else "archive area" if b and b[0]["orc"].startswith("archive:") else "?"
    ms = hashlib.sha256(open(orig, "rb").read()).hexdigest()[:12]
    ogb = sum(int(r["bytes"]) for r in only) / 1e9
    for i, x in enumerate((len(b), gb, len(sv), len(kept), len(only), ogb)): T[i] += x
    print(f"| `{label}` | {what} | {where} | {len(b)} | {gb:.1f} | {len(sv)} | `{ms}…` | {len(kept)}/{len(b)} | "
          f"{len(only)}{f' ({ogb:.1f} GB)' if only else ''} |")
print(f"| **total** | | | {T[0]} | {T[1]:.1f} | {T[2]:,} | | {T[3]}/{T[0]} | {T[4]}{f' ({T[5]:.1f} GB)' if T[4] else ''} |")
