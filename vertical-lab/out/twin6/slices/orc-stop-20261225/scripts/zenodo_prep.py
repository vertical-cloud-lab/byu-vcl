"""ORC session 427-51741765495: re-wrap twin_archive.py bundles for the public (Zenodo) copy. The lab's redaction gate
(vertical-cloud-lab/.github redaction_gate.py) opens .tar(.zst) bundles and scans their text members, but refuses an
.xz member that isn't itself a tar. So each bundle is rebuilt with every .xz member decompressed: text (event logs,
staged event logs) is stored plain, where the gate scans it, and a save (.ckpt.xz) is stored zstd-compressed
(.ckpt.zst), which the gate opens and skips as binary. Nothing else changes; the decompressed bytes are identical.
  python zenodo_prep.py OUT_DIR SOURCE_MANIFEST.csv BUNDLE.tar.zst [BUNDLE ...]
Writes OUT_DIR/<bundle> (same name, prefixed "zen-") and appends rows to OUT_DIR/members.csv: zen bundle, member as
stored, bytes, sha256, raw_sha256 (decompressed content), orc_sha256 (the file on ORC), source bundle."""
import csv, hashlib, io, lzma, os, sys, tarfile, time
from pathlib import Path
import zstandard as zstd
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
src_man = {r["file"]: r for r in csv.DictReader(open(sys.argv[2]))}
mem = out / "members.csv"
new = not mem.exists()
fh_m = open(mem, "a", newline=""); w = csv.writer(fh_m)
if new:
    w.writerow(["zen_bundle", "member", "bytes", "sha256", "raw_sha256", "orc_sha256", "source_bundle", "source_member"])
cctx_ckpt = zstd.ZstdCompressor(level=12, threads=4)
SKIP_STAGED_EVENTS = os.environ.get("SKIP_STAGED_EVENTS") == "1"
skipped = []
for b in sys.argv[3:]:
    b = Path(b); t0 = time.time()
    dst = out / ("zen-" + b.name)
    n = nx = 0
    with open(b, "rb") as fi, open(dst, "wb") as fo:
        rd = zstd.ZstdDecompressor().stream_reader(fi, read_across_frames=True)
        wr = zstd.ZstdCompressor(level=6, threads=4).stream_writer(fo, closefd=False)
        tin = tarfile.open(fileobj=rd, mode="r|")
        tout = tarfile.open(fileobj=wr, mode="w|", format=tarfile.GNU_FORMAT)
        for m in tin:
            if not m.isfile():
                continue
            if SKIP_STAGED_EVENTS and "/stage/events/" in m.name:
                skipped.append(m.name); continue     # identical (sha256) to the run's events/ copy, also in this bundle
            data = tin.extractfile(m).read(); n += 1
            orig = src_man.get(m.name, {})
            orc_sha = orig.get("orc_sha256") or orig.get("sha256") or hashlib.sha256(data).hexdigest()
            name, raw_sha = m.name, ""
            if m.name.endswith(".xz"):
                raw = lzma.decompress(data); nx += 1
                raw_sha = hashlib.sha256(raw).hexdigest()
                if m.name.endswith(".ckpt.xz"):
                    data = cctx_ckpt.compress(raw); name = m.name[:-3] + ".zst"
                else:
                    data = raw; name = m.name[:-3]
                del raw
            ti = tarfile.TarInfo(name); ti.size, ti.mtime, ti.mode = len(data), m.mtime, 0o644
            ti.uid = ti.gid = 0; ti.uname = ti.gname = ""
            tout.addfile(ti, io.BytesIO(data))
            w.writerow([dst.name, name, len(data), hashlib.sha256(data).hexdigest(), raw_sha, orc_sha, b.name, m.name])
        tout.close(); wr.close()
    fh_m.flush()
    if skipped:
        with open(out / "skipped.txt", "a") as fs:
            fs.writelines(f"{b.name}!{x}\n" for x in skipped)
        skipped.clear()
    print(f"{dst.name}: {n} members ({nx} re-wrapped), {b.stat().st_size/1e6:.1f} -> {dst.stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s", flush=True)
