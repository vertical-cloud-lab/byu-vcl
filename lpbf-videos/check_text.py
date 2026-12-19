#!/usr/bin/env python3
"""Looks for text in a rendered video: OCR on evenly spaced frames, plus a contact sheet to check by eye.

    python check_text.py out/clean/video2_install.mp4 [--every 2.0] [--sheet out/check/video2_install.png]

Every `--every` seconds a full-size frame is read with tesseract (sparse-text mode). A word counts as found if it has
three or more letters or digits and tesseract is at least 80 % sure of it; on CAD renders most hits are edges and
bolt patterns, so each one is listed with its time for a person to look at. The contact sheet (one frame per
`--every` seconds, 320 px wide) is the check by eye that goes with it. Needs ffmpeg and tesseract on PATH.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WORD = re.compile(r"^[A-Za-z0-9]{3,}$")


def frames(video: Path, every: float, tmp: Path) -> list[Path]:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-vf", f"fps=1/{every}",
                    str(tmp / "f_%05d.png")], check=True)
    return sorted(tmp.glob("f_*.png"))


def ocr(png: Path, min_conf: float) -> list[tuple[str, float]]:
    env = dict(os.environ, OMP_THREAD_LIMIT="1")     # one thread each: tesseract's own threads thrash a busy machine
    out = subprocess.run(["tesseract", str(png), "stdout", "--psm", "11", "tsv"], capture_output=True, text=True,
                         env=env).stdout
    hits = []
    for row in csv.DictReader(out.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
        word, conf = (row.get("text") or "").strip(), float(row.get("conf") or -1)
        if conf >= min_conf and WORD.match(word):
            hits.append((word, conf))
    return hits


def sheet(tmp: Path, dst: Path, n: int, cols: int = 8):
    dst.parent.mkdir(parents=True, exist_ok=True)
    rows = max(1, -(-n // cols))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "1", "-i", str(tmp / "f_%05d.png"), "-vf",
                    f"scale=320:-2,tile={cols}x{rows}:padding=3:color=white", "-frames:v", "1", str(dst)], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("video", type=Path)
    ap.add_argument("--every", type=float, default=2.0, help="seconds between checked frames")
    ap.add_argument("--min-conf", type=float, default=80.0)
    ap.add_argument("--sheet", type=Path, default=None, help="write a contact sheet of the checked frames here")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2, help="frames read side by side")
    a = ap.parse_args()
    for tool in ("ffmpeg", "tesseract"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not on PATH")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        pngs = frames(a.video, a.every, tmp)
        found = 0
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            results = list(ex.map(lambda p: ocr(p, a.min_conf), pngs))
        for k, hits in enumerate(results):
            if hits:
                found += 1
                t = (k + 0.5) * a.every
                print(f"  {t:7.1f} s: " + ", ".join(f"{w} ({c:.0f})" for w, c in hits), flush=True)
        if a.sheet:
            sheet(tmp, a.sheet, len(pngs))
        print(f"{a.video.name}: {len(pngs)} frames read, {found} with OCR hits", flush=True)


if __name__ == "__main__":
    main()
