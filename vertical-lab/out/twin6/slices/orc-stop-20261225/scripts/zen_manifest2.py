"""(zen_manifest2: a bundle may come from several source bundles, listed with "; ".) Write a Zenodo batch's MANIFEST.csv: the re-wrapped bundles (and docs) in STAGE, their members (members.csv from
zenodo_prep.py), each tied to its source bundle and that bundle's sha256 in the source pack manifests.
  python zen_manifest.py STAGE MEMBERS.csv BATCH SOURCE_MANIFEST.csv [...]"""
import csv, hashlib, os, sys
from pathlib import Path
stage, members, batch = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
src = {}
for m in sys.argv[4:]:
    for r in csv.DictReader(open(m)):
        if r["kind"] == "bundle":
            src[r["file"].split("/")[-1]] = r
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
cols = ["file", "bytes", "sha256", "kind", "bundle", "raw_sha256", "orc_sha256", "source_bundle", "source_bundle_sha256", "zenodo_batch"]
rows = []
mem = list(csv.DictReader(open(members)))
from collections import defaultdict as _dd
srcb = _dd(set)
for r in mem: srcb[r["zen_bundle"]].add(r["source_bundle"])
for p in sorted(stage.iterdir()):
    if p.name in ("MANIFEST.csv", "REVIEW.json", ".zenodo.json"): continue
    sbs = sorted(srcb.get(p.name, set())); sb = "; ".join(sbs)
    rows.append(dict(file=p.name, bytes=p.stat().st_size, sha256=sha(p), kind="bundle" if p.name.startswith("zen-") else "doc",
                     bundle="", raw_sha256="", orc_sha256="", source_bundle=sb,
                     source_bundle_sha256="; ".join(src.get(x, {}).get("sha256", "") for x in sbs), zenodo_batch=batch))
for r in mem:
    rows.append(dict(file=r["member"], bytes=r["bytes"], sha256=r["sha256"], kind="member", bundle=r["zen_bundle"],
                     raw_sha256=r["raw_sha256"], orc_sha256=r["orc_sha256"], source_bundle=r["source_bundle"],
                     source_bundle_sha256=src.get(r["source_bundle"], {}).get("sha256", ""), zenodo_batch=batch))
with open(stage / "MANIFEST.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
nb = sum(1 for r in rows if r["kind"] == "bundle")
print(f"MANIFEST.csv: {nb} bundles, {sum(1 for r in rows if r['kind'] == 'doc')} docs, {len(mem)} members, "
      f"{sum(int(r['bytes']) for r in rows if r['kind'] != 'member')/1e9:.2f} GB; missing source sha256: "
      f"{sum(1 for r in rows if r['kind'] == 'bundle' and not r['source_bundle_sha256'])}")
