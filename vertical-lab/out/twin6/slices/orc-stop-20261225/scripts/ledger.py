"""Fill a pack's MANIFEST.csv box/onedrive columns from the uploader's JSON lines: a bundle (and every member in it)
is marked kept on Box when Box's reported SHA-1 of the stored file equals the local file's SHA-1 (whose sha256
equals the manifest's), and on OneDrive when OneDrive's reported size equals the file's (no hash comes back
through the request link). Writes OUT.csv and prints a summary.
  python ledger.py PACK_MANIFEST.csv OUT.csv UPLOAD.jsonl [...]"""
import csv, json, os, sys
man, out = sys.argv[1], sys.argv[2]
# a bundle uploaded as "<pack>.<bundle>" (because another pack has a bundle of the same name) counts for <bundle> when
# <pack> is the name of the folder that holds PACK_MANIFEST.csv
label = os.path.basename(os.path.dirname(os.path.abspath(man)))
best = {}
for p in sys.argv[3:]:
    for ln in open(p):
        r = json.loads(ln)
        ok = r.get("hash_match") if r["service"] == "box" else r.get("size_match")
        if not ok:
            continue
        nm = r["name"]; alias = nm.startswith(label + ".")
        k = (r["service"], nm[len(label) + 1:] if alias else nm)
        if k in best: continue
        if r["service"] == "box":
            v = (f"kept{' as ' + nm if alias else ''}: SHA-1 {r['sha1']} matches, sha256 {r['sha256'][:16]}… "
                 f"({r.get('utc', '')})")
        else:
            v = f"size-checked: {r['bytes']} bytes match; local quickXorHash {r.get('quickXorHash', '')} ({r.get('utc', '')})"
        best[k] = (v, r["sha256"])
rows = list(csv.DictReader(open(man))); cols = list(rows[0].keys())
nb = {"box": 0, "onedrive": 0}; total = 0; bad = []
for r in rows:
    if r["kind"] != "bundle": continue
    total += 1; name = r["file"].split("/")[-1]
    for svc in ("box", "onedrive"):
        v = best.get((svc, name))
        if v and v[1] == r["sha256"]:
            r[svc] = v[0]; nb[svc] += 1
        elif v:
            bad.append((svc, name))
bund = {r["file"]: r for r in rows if r["kind"] == "bundle"}
for r in rows:
    if r["kind"] != "bundle" and r.get("bundle") in bund:
        for svc in ("box", "onedrive"):
            r[svc] = "in " + r["bundle"].split("/")[-1] + (" (kept)" if svc == "box" and bund[r["bundle"]][svc].startswith("kept") else
                                                          (" (size-checked)" if svc == "onedrive" and bund[r["bundle"]][svc] else " (not copied)"))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
print(f"{man.split('/')[-2] if '/' in man else man}: {total} bundles; Box kept {nb['box']}, OneDrive size-checked {nb['onedrive']}; sha256 mismatches {bad}")
