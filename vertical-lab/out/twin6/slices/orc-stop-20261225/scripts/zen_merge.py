"""Merge a Zenodo batch's per-job bundles into one bundle per plan and kind, because a Zenodo record holds at most
100 files (counting the files every later version carries over). Members are copied unchanged, and each one's
sha256 is checked against members.csv (the bytes the gate already scanned).
  python zen_merge.py OUT_DIR MEMBERS.csv MEMBERS_OUT.csv ZEN_BUNDLE [...]
Output names: zen-<plan>-records.<stamp>.tar.zst (rows, events, logs, records) and zen-<plan>-saves.<stamp>.tar.zst."""
import csv, hashlib, re, sys, tarfile, time
from collections import defaultdict
from pathlib import Path
import zstandard as zstd
out, mem_in, mem_out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
mem = list(csv.DictReader(open(mem_in))); want = {(r["zen_bundle"], r["member"]): r for r in mem}
SAVE_STAMPS = {"20261225T073742Z"}
groups = defaultdict(list)
for b in sys.argv[4:]:
    b = Path(b); m = re.match(r"zen-(.+?)-(job-\d+|plan)\.(\d{8}T\d{6}Z)\.tar\.zst$", b.name)
    plan, stamp = m.group(1), m.group(3)
    groups[f"zen-{plan}-{'saves' if stamp in SAVE_STAMPS else 'records'}.{stamp}.tar.zst"].append(b)
rows = []; bad = 0
for name, bs in sorted(groups.items()):
    t0 = time.time(); n = 0
    with open(out / name, "wb") as fo:
        wr = zstd.ZstdCompressor(level=6, threads=4).stream_writer(fo, closefd=False)
        tout = tarfile.open(fileobj=wr, mode="w|", format=tarfile.GNU_FORMAT)
        for b in sorted(bs):
            with open(b, "rb") as fi:
                tin = tarfile.open(fileobj=zstd.ZstdDecompressor().stream_reader(fi, read_across_frames=True), mode="r|")
                for ti in tin:
                    if not ti.isfile(): continue
                    data = tin.extractfile(ti).read(); h = hashlib.sha256(data).hexdigest()
                    r = want.get((b.name, ti.name))
                    if not r or r["sha256"] != h: bad += 1; print(f"MISMATCH {b.name}!{ti.name}", flush=True); continue
                    import io
                    tout.addfile(ti, io.BytesIO(data)); n += 1
                    rows.append(dict(r, zen_bundle=name, was_bundle=b.name))
        tout.close(); wr.close()
    print(f"{name}: {len(bs)} bundles, {n} members, {(out / name).stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s", flush=True)
cols = list(mem[0].keys()) + ["was_bundle"]
with open(mem_out, "w", newline="") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
print(f"{len(groups)} merged bundles, {len(rows)} members, {bad} mismatches (of {len(mem)} in members.csv)")
