"""The copy list a later session resumes from: every save kept on ORC (keepcheck.py CSVs), its priority, and whether
it is copied off ORC (the pack manifests say which bundle holds it; the ledgers say whether that bundle is kept on
Box, by SHA-1, and size-checked on OneDrive).
Priority: 1 each run's newest save (stopped plans and saas_bofn), 2 each finished tier2-5 run's newest save,
3 four evenly spaced saves a run (oldest and newest included), 4 the rest.
  python resume_list.py OUT.csv --saves S1.csv [S2.csv ...] --ledgers L1.csv [L2.csv ...]"""
import csv, sys
from collections import defaultdict
a = sys.argv[2:]; i = a.index("--ledgers")
saves_csv, ledgers = a[1:i], a[i + 1:]
held = {}
for L in ledgers:
    for r in csv.DictReader(open(L)):
        if r["kind"] in ("ckpt_kept", "ckpt_live"):
            p = r["file"].split("/")          # <plan>/job-<k>/checkpoints/<run>/<stamp>.ckpt.xz
            if len(p) >= 5:
                key = (p[0], p[1].replace("job-", ""), p[3], p[4].split(".")[0])
                held[key] = (r["bundle"].split("/")[-1], r.get("box", ""), r.get("onedrive", ""))
rows = []
for S in saves_csv:
    rows += list(csv.DictReader(open(S)))
FIN = {"tier2_orc", "tier3_orc", "tier4_orc", "tier5_orc"}
runs = defaultdict(list)
for r in rows:
    runs[(r["plan"], r["job"], r["run_id"])].append(r)
out = []
for key, rs in runs.items():
    rs.sort(key=lambda r: r["saved_utc"]); n = len(rs)
    spaced = {round(j * (n - 1) / 3) for j in range(4)} if n > 1 else {0}
    for j, r in enumerate(rs):
        pr = (2 if r["plan"] in FIN else 1) if j == n - 1 else (3 if j in spaced else 4)
        h = held.get((r["plan"], r["job"], r["run_id"], r["saved_utc"]))
        out.append(dict(priority=pr, plan=r["plan"], job=r["job"], run_id=r["run_id"], saved_utc=r["saved_utc"], day=r["day"],
                        bytes=r["bytes"], sha256=r["sha256"], orc=r["path"], bundle=h[0] if h else "",
                        box="kept" if h and h[1].startswith("in ") and h[1].endswith("(kept)") else "",
                        onedrive="size-checked" if h and "size-checked" in h[2] else "",
                        status="copied" if h and h[1].endswith("(kept)") else "only on ORC"))
out.sort(key=lambda r: (r["priority"], r["plan"], int(r["job"] or 0), r["run_id"], r["saved_utc"]))
with open(sys.argv[1], "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0].keys())); w.writeheader(); w.writerows(out)
from collections import Counter
c = Counter((r["priority"], r["status"]) for r in out); gb = defaultdict(float)
for r in out: gb[(r["priority"], r["status"])] += int(r["bytes"]) / 1e9
for k in sorted(c): print(f"priority {k[0]} {k[1]}: {c[k]} saves, {gb[k]:.1f} GB")
