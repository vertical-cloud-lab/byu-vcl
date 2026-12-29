"""The final report's data table: one row per pack (bundles, GB, saves, the pack MANIFEST.csv's sha256 as uploaded,
Box kept / OneDrive size-checked counts, Zenodo), from the ledgers and the original manifests.
  python datatable.py LABEL=LEDGER.csv:ORIG_MANIFEST.csv:WHAT:ZENODO [...]"""
import csv, hashlib, sys
print("| Pack | What | Bundles | GB | Saves | Manifest sha256 | Box (SHA-1 kept) | OneDrive (size-checked) | Zenodo |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
T = [0, 0.0, 0, 0, 0]
for a in sys.argv[1:]:
    label, rest = a.split("=", 1); led, orig, rest2 = rest.split(":", 2); what, zen = rest2.rsplit(":", 1)
    rows = list(csv.DictReader(open(led)))
    b = [r for r in rows if r["kind"] == "bundle"]; gb = sum(int(r["bytes"]) for r in b) / 1e9
    sv = sum(1 for r in rows if r["kind"] in ("ckpt_kept", "ckpt_live"))
    box = sum(1 for r in b if r.get("box", "").startswith("kept")); od = sum(1 for r in b if r.get("onedrive", "").startswith("size-checked"))
    ms = hashlib.sha256(open(orig, "rb").read()).hexdigest()[:12]
    for i, x in enumerate((len(b), gb, sv, box, od)): T[i] += x
    print(f"| `{label}` | {what} | {len(b)} | {gb:.1f} | {sv} | `{ms}…` | {box}/{len(b)} | {od}/{len(b)} | {zen} |")
print(f"| **total** | | {T[0]} | {T[1]:.1f} | {T[2]} | | {T[3]} | {T[4]} | |")
