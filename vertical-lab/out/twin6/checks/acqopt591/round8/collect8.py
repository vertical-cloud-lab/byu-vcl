"""Copy round 8's paired year into the repo, every log included, losslessly compressed (issue 591, round 8, item 7).

    python out/twin6/checks/acqopt591/round8/collect8.py /tmp/r8/paired out/twin6/checks/acqopt591/round8/paired

- ``runs/``: each run's row (``NAME.row.pkl.xz``), trace (``NAME.trace.json.xz``) and recommendations
  (``NAME.rec.json``), as ``run8.py`` wrote them.
- ``logs/``: each run's console log (``log_NAME.txt``), the queues' state and console logs (``queue_*.json``,
  ``queue_*.out``) and ``stopped.json`` (runs stopped for time), as written.
- ``logs/decisions/NAME/CAMPAIGN.decisions.jsonl.xz``: the planner's decision log, one record a search (xz of the
  file as written).
- ``logs/decisions/NAME/CAMPAIGN.snapshots.tar.xz``: the model inputs of every search (``dNNNNN.npz``: every quantity's
  rows, the baseline, the pending designs and the "made" classifier's rows on the day). Each snapshot is re-saved
  uncompressed (``np.savez``) into one tar, so xz's window shares the rows that successive snapshots repeat; the arrays
  are bit-identical to the originals (checked here on every file). About 90 MB of ``.npz`` packs to well under 1 MB.
- ``logs/aborted_threads/``: the first start of the year (16:33-16:53 UTC), stopped because every run started four
  OpenBLAS threads on a 4-core machine; the same layout. Nothing from it is in the results.

Everything is simulated.
"""
import io
import lzma
import shutil
import sys
import tarfile
from pathlib import Path

import numpy as np


def pack_snapshots(src: Path, out: Path) -> int:
    files = sorted(src.glob("d*.npz"))
    if not files:
        return 0
    if out.exists() and out.stat().st_mtime >= max(f.stat().st_mtime for f in files):
        with lzma.open(out, "rb") as xz, tarfile.open(fileobj=xz, mode="r") as tar:     # packed and checked before
            if sorted(m.name for m in tar.getmembers()) == [f.name for f in files]:
                return len(files)
    with lzma.open(out, "wb", preset=6) as xz, tarfile.open(fileobj=xz, mode="w") as tar:
        for f in files:
            z = np.load(f, allow_pickle=False)
            b = io.BytesIO()
            np.savez(b, **{k: z[k] for k in z.files})
            data = b.getvalue()
            ti = tarfile.TarInfo(f.name)
            ti.size, ti.mtime = len(data), int(f.stat().st_mtime)
            tar.addfile(ti, io.BytesIO(data))
    n = 0
    with lzma.open(out, "rb") as xz, tarfile.open(fileobj=xz, mode="r") as tar:     # check: bit-identical arrays
        for m in tar.getmembers():
            a = np.load(io.BytesIO(tar.extractfile(m).read()), allow_pickle=False)
            b = np.load(src / m.name, allow_pickle=False)
            assert sorted(a.files) == sorted(b.files), m.name
            for k in b.files:
                assert a[k].dtype == b[k].dtype and a[k].shape == b[k].shape, (m.name, k)
                assert a[k].tobytes() == b[k].tobytes(), (m.name, k)
            n += 1
    assert n == len(files), (n, len(files))
    return n


def collect_logs(src: Path, dst: Path) -> list:
    """Console logs, queue files and every run's decision logs from ``src`` into ``dst``."""
    dst.mkdir(parents=True, exist_ok=True)
    done = []
    for f in sorted(src.iterdir()):
        if f.is_file() and (f.name.startswith(("log_", "queue_")) or f.name == "stopped.json"):
            shutil.copy2(f, dst / f.name)
    for d in sorted(src.glob("logs_*")):
        name = d.name[len("logs_"):]
        for c in sorted(p for p in d.iterdir() if p.is_dir()):
            camp = c.name.split("_")[0] + "_" + c.name.split("_")[1]            # flaime_al / onr_cu
            o = dst / "decisions" / name
            j = c / "decisions.jsonl"
            if j.exists() or any(c.glob("d*.npz")):
                o.mkdir(parents=True, exist_ok=True)
            if j.exists():
                with open(j, "rb") as fi, lzma.open(o / f"{camp}.decisions.jsonl.xz", "wb", preset=9) as fo:
                    shutil.copyfileobj(fi, fo)
            n = pack_snapshots(c, o / f"{camp}.snapshots.tar.xz")
            done.append((name, camp, j.exists(), n))
    return done


def main(argv):
    src, out = Path(argv[0]), Path(argv[1])
    runs = out / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    k = 0
    for f in sorted(src.iterdir()):
        if f.is_file() and f.name.endswith((".row.pkl.xz", ".trace.json.xz", ".rec.json")):
            shutil.copy2(f, runs / f.name)
            k += 1
    print("runs:", k, "files")
    for name, camp, has_j, n in collect_logs(src, out / "logs"):
        print("logs:", name, camp, "decisions" if has_j else "no decision log", n, "snapshots")
    ab = src / "aborted_threads"
    if ab.exists():
        for name, camp, has_j, n in collect_logs(ab, out / "logs" / "aborted_threads"):
            print("aborted:", name, camp, "decisions" if has_j else "no decision log", n, "snapshots")
    tot = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print("total", round(tot / 1e6, 1), "MB in", out)


if __name__ == "__main__":
    main(sys.argv[1:])
