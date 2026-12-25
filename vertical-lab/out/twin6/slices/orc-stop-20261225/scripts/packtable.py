"""The transfer README's pack table, from the ledgers (pack manifests with box/onedrive filled by ledger.py).
  python packtable.py LABEL=LEDGER.csv:JOB:WHAT [...]   prints a markdown table and the totals"""
import csv, sys
print("| Pack (ORC job) | What | Bundles | GB | Saves | Box kept (SHA-1) | OneDrive size-checked |")
print("| --- | --- | --- | --- | --- | --- | --- |")
T = [0, 0, 0, 0, 0]
for a in sys.argv[1:]:
    label, rest = a.split("=", 1); path, job, what = rest.split(":", 2)
    rows = list(csv.DictReader(open(path)))
    b = [r for r in rows if r["kind"] == "bundle"]
    gb = sum(int(r["bytes"]) for r in b) / 1e9
    saves = sum(1 for r in rows if r["kind"] in ("ckpt_kept", "ckpt_live"))
    box = sum(1 for r in b if r.get("box", "").startswith("kept"))
    od = sum(1 for r in b if r.get("onedrive", "").startswith("size-checked"))
    for i, x in enumerate((len(b), gb, saves, box, od)): T[i] += x
    print(f"| `{label}` (`{job}`) | {what} | {len(b)} | {gb:.3f} | {saves} | {box} | {od} |")
print(f"| **total** | | {T[0]} | {T[1]:.3f} | {T[2]} | {T[3]} | {T[4]} |")
