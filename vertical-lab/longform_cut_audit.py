"""Round 21: audits of the long-form as assembled, the MP4 itself rather than the clips it is cut from.

``longform.py`` checks the parts before they are joined: each clip's collision and prop audits (the checks chapter's
table), the captions' fit, every safety topic named in a caption, and where each part's frames come from. This reads the
joined file, ``out/mp4/vertical_lab_longform.mp4``, and asks what those can't:

1. **The file**: its size, frame rate and length, against ``out/longform.json``.
2. **Every video part is the file it names**: two frames of each part, taken from the cut at 30 % and 70 % of the part,
   against the source's frames within 0.15 s of the same moments, put through the build's own scale and pad
   (``longform.normalise``); the best match counts. PSNR of 30 dB or more is a match; a wrong file, a shifted cut or a
   stale cache gives 10-20. Parts with a badge or a caption band are compared above the band and clear of the badge.
3. **Black or frozen stretches**: ``blackdetect`` and ``freezedetect`` over the whole film at 5 frames a second. A
   freeze inside a title card or a still is by design; one inside a moving clip is reported with the clip and its time,
   and the clip's own file is sampled over the same stretch: a hold it has too is the file's (a slow 2-D animation's
   pause, a figure held under its narration), and only a hold it doesn't have fails the check.
4. **The sound**: EBU R128 over the whole film against the build's target (-16 LUFS, true peak -1.5 dBTP), and the
   narration's subtitle file: every line inside the film and none overlapping the next.
5. **The chapters**: YouTube's rules (the first at 0:00, at least three, each at least 10 s), and the description's
   length with the triggering link that ``youtube/yt_service.py`` appends.

Writes ``out/longform_cut_audit.json`` and prints one line per check.

    python3 longform_cut_audit.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CUT = OUT / "mp4" / "vertical_lab_longform.mp4"
META = OUT / "longform.json"
REPORT = OUT / "longform_cut_audit.json"
W, H = 1280, 720
BAND = 86                            # longform.BAND at 720p: the caption band's height under an "ext" part
PSNR_MATCH = 30.0
FREEZE_S = 15.0                      # a moving clip held this long or longer is reported
TARGET_LUFS, TARGET_TP = -16.0, -1.5


def ffprobe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,duration",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def frames(path: Path, t: float, n: int = 1, vf: str | None = None) -> list[np.ndarray]:
    """``n`` frames from ``t`` seconds on, each W x H RGB (after ``vf``, if given)."""
    args = ["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(path), "-frames:v", str(n)]
    if vf:
        args += ["-vf", vf]
    args += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    k = len(raw) // (W * H * 3)
    if not k:
        raise ValueError(f"no frame at {t:.2f} s in {path.name}")
    return [np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3], np.uint8).reshape(H, W, 3) for i in range(k)]


def frame(path: Path, t: float, vf: str | None = None) -> np.ndarray:
    return frames(path, t, 1, vf)[0]


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = float(np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2))
    return 99.0 if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


def source_vf(kind: str) -> str:
    """The build's own scale and pad (``longform.normalise``), without the fps filter: one frame is asked for."""
    if kind == "ext":
        h = H - BAND
        return (f"scale={W}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
                f"pad={W}:{H}:(ow-iw)/2:({h}-ih)/2:color=0xF6F7F9,setsar=1")
    return (f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=white,setsar=1")


def region(kind: str) -> tuple[slice, slice]:
    """Where a part's own frames show: all of it for a plain clip; above the band and below the badge otherwise."""
    if kind == "mp4":
        return slice(0, H), slice(0, W)
    if kind == "ext":
        return slice(80, H - BAND - 10), slice(0, W)
    return slice(90, H - 160), slice(0, W)                       # footage: the badge at the top, a caption at the bottom


def source_file(src: str, tmp: Path) -> Path | None:
    """The part's source: a path under vertical-lab/, or ``<commit>:<path>`` for a file read out of git."""
    if ":" in src and not src.startswith("out/"):
        commit, path = src.split(":", 1)
        dst = tmp / Path(path).name
        if not dst.exists():
            r = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, cwd=HERE)
            if r.returncode:
                return None
            dst.write_bytes(r.stdout)
        return dst
    p = HERE / src
    return p if p.exists() else None


def match_parts(meta: dict) -> list[dict]:
    rows = []
    with tempfile.TemporaryDirectory(prefix="cut_audit_") as td:
        tmp = Path(td)
        for p in meta["parts"]:
            if p["kind"] not in ("mp4", "ext", "footage") or not p.get("src"):
                continue
            src = source_file(p["src"], tmp)
            row = dict(start_s=p["start_s"], seconds=p["seconds"], kind=p["kind"], src=p["src"], chapter=p["chapter"])
            if src is None:
                rows.append(dict(row, ok=False, why="source not found"))
                continue
            ys, xs = region(p["kind"])
            vals = []
            for f in (0.3, 0.7):
                off = p["seconds"] * f
                a = frame(CUT, p["start_s"] + off)[ys, xs]
                # the source's frames from 0.15 s before to 0.15 s after: the part's start is rounded to 0.01 s and a
                # clip drawn at 15 fps is shown at 30, so in a fast clip (the time-lapse) one frame off is another picture
                near = frames(src, off - 0.15, 10, source_vf(p["kind"]))
                vals.append(round(float(max(psnr(a, b[ys, xs]) for b in near)), 1))
            rows.append(dict(row, psnr_db=vals, ok=bool(min(vals) >= PSNR_MATCH)))
            print(f"  {'ok ' if rows[-1]['ok'] else 'BAD'} {min(vals):5.1f} dB  {p['start_s']:7.1f} s  {p['src']}",
                  flush=True)
    return rows


def part_at(meta: dict, t: float) -> dict | None:
    for p in meta["parts"]:
        if p["start_s"] <= t < p["start_s"] + p["seconds"]:
            return p
    return None


def held_in_source(p: dict, start: float, seconds: float) -> dict:
    """Whether the part's own file holds as still over the same stretch: a hold the cut only passes on (a slow 2-D
    animation's pauses, a figure held under its narration) rather than one the joining made. The stretch is sampled
    once a second in the cut and in the file at the same offsets, and each sample compared with the first (PSNR);
    the file holds too if its least-alike sample is within 3 dB of the cut's. (``freezedetect`` on the file alone is
    no test: on a slowly changing picture its answer depends on which frames its 5 fps sampling lands on.)"""
    with tempfile.TemporaryDirectory(prefix="cut_audit_") as td:
        src = source_file(p["src"], Path(td))
        if src is None:
            return dict(in_source=False, why="source not found")
        ys, xs = region(p["kind"])
        n = max(3, int(seconds) + 1)
        offs = [start - p["start_s"] + i * seconds / (n - 1) for i in range(n)]
        offs = [min(max(o, 0.0), p["seconds"] - 0.05) for o in offs]
        cut = [frame(CUT, p["start_s"] + o)[ys, xs] for o in offs]
        own = [frame(src, o, source_vf(p["kind"]))[ys, xs] for o in offs]
        cut_db = round(float(min(psnr(cut[0], f) for f in cut[1:])), 1)
        own_db = round(float(min(psnr(own[0], f) for f in own[1:])), 1)
        return dict(in_source=own_db >= cut_db - 3.0, cut_least_alike_db=cut_db, file_least_alike_db=own_db)


def black_and_frozen(meta: dict) -> dict:
    vf = f"fps=5,scale=320:180,blackdetect=d=0.4:pix_th=0.08,freezedetect=n=-50dB:d={FREEZE_S}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(CUT), "-an", "-vf", vf, "-f", "null", "-"],
                       capture_output=True, text=True)
    log = r.stderr
    black = [dict(start_s=float(a), end_s=float(b)) for a, b in
             re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", log)]
    starts = [float(v) for v in re.findall(r"freeze_start: ([\d.]+)", log)]
    durs = [float(v) for v in re.findall(r"freeze_duration: ([\d.]+)", log)]
    frozen = []
    for s, d in zip(starts, durs + [None] * (len(starts) - len(durs))):
        d = d if d is not None else meta["seconds"] - s
        p = part_at(meta, s + 0.5)
        by_design = bool(p and p["kind"] in ("card", "still", "outro"))
        row = dict(start_s=round(s, 1), seconds=round(d, 1), kind=p["kind"] if p else None,
                   src=(p.get("src") if p else None), by_design=by_design, in_source=False)
        if not by_design and p is not None:
            row.update(held_in_source(p, s, d))
        frozen.append(row)
    for b in black:
        p = part_at(meta, b["start_s"] + 0.1)
        b.update(kind=p["kind"] if p else None, src=p.get("src") if p else None)
    return dict(black=black, frozen=frozen)


def loudness() -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(CUT), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+)", tail).group(1))   # noqa: E731
    return dict(integrated_lufs=get("I"), lra_lu=get("LRA"), true_peak_dbtp=get("Peak"))


def srt_lines(path: Path) -> list[tuple[float, float]]:
    def s(x):
        h, m, rest = x.split(":")
        sec, ms = rest.split(",")
        return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
    return [(s(a), s(b)) for a, b in re.findall(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)", path.read_text())]


def main() -> int:
    meta = json.loads(META.read_text())
    report = dict(file=str(CUT.relative_to(HERE)), built=meta.get("built"))
    info = ffprobe(CUT)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    dur = float(info["format"]["duration"])
    report["container"] = dict(width=v["width"], height=v["height"], fps=round(int(num) / int(den), 3),
                               video_codec=v["codec_name"], audio_codec=a["codec_name"] if a else None,
                               seconds=round(dur, 2), bytes=int(info["format"]["size"]),
                               meta_seconds=meta["seconds"],
                               ok=(v["width"], v["height"]) == (W, H) and abs(dur - meta["seconds"]) < 1.0
                               and a is not None)
    print(f"file: {v['width']} x {v['height']}, {report['container']['fps']} fps, {dur:.1f} s against "
          f"{meta['seconds']} s, audio {report['container']['audio_codec']}", flush=True)

    print("frames of each video part against its source:", flush=True)
    parts = match_parts(meta)
    report["parts"] = dict(checked=len(parts), matched=sum(r["ok"] for r in parts),
                           lowest_psnr_db=min((min(r["psnr_db"]) for r in parts if r.get("psnr_db")), default=None),
                           rows=parts)
    print(f"parts: {report['parts']['matched']} of {len(parts)} match their source "
          f"(lowest {report['parts']['lowest_psnr_db']} dB)", flush=True)

    bf = black_and_frozen(meta)
    moving = [f for f in bf["frozen"] if not f["by_design"]]
    made = [f for f in moving if not f["in_source"]]                # a hold the source doesn't have: the cut's own
    report["black_and_frozen"] = dict(bf, black_count=len(bf["black"]), frozen_in_moving_parts=len(moving),
                                      frozen_in_source=len(moving) - len(made), frozen_by_the_cut=len(made),
                                      frozen_by_design=len(bf["frozen"]) - len(moving))
    print(f"black stretches (0.4 s or more): {len(bf['black'])}; frozen {FREEZE_S:.0f} s or more: "
          f"{len(bf['frozen']) - len(moving)} in cards and stills (by design), {len(moving)} in moving parts, of "
          f"which {len(moving) - len(made)} hold still in the part's own file too", flush=True)
    for f in moving:
        print(f"  held {f['seconds']} s at {f['start_s']} s in {f['src']}"
              f"{' (so does the file itself)' if f['in_source'] else ' (NOT in the file itself)'}", flush=True)

    ld = loudness()
    ld["ok"] = abs(ld["integrated_lufs"] - TARGET_LUFS) <= 1.0 and ld["true_peak_dbtp"] <= TARGET_TP + 0.5
    report["loudness"] = ld
    print(f"loudness: {ld['integrated_lufs']} LUFS (target {TARGET_LUFS}), true peak {ld['true_peak_dbtp']} dBTP "
          f"(target {TARGET_TP}), LRA {ld['lra_lu']} LU", flush=True)

    srt = OUT / "longform_narration.srt"
    lines = srt_lines(srt) if srt.exists() else []
    overlaps = [i for i in range(1, len(lines)) if lines[i][0] < lines[i - 1][1] - 1e-3]
    outside = [i for i, (s, e) in enumerate(lines) if s < 0 or e > dur + 0.05]
    report["narration"] = dict(lines=len(lines), meta_lines=meta.get("narration", {}).get("lines"),
                               overlapping=len(overlaps), outside_film=len(outside),
                               ok=bool(lines) and not overlaps and not outside
                               and len(lines) == meta.get("narration", {}).get("lines"))
    print(f"narration: {len(lines)} subtitle lines ({report['narration']['meta_lines']} placed), "
          f"{len(overlaps)} overlapping, {len(outside)} outside the film", flush=True)

    ch = meta["youtube_chapters"]
    gaps = [round(ch[i + 1]["start_s"] - ch[i]["start_s"], 1) for i in range(len(ch) - 1)] + \
           [round(dur - ch[-1]["start_s"], 1)]
    sys.path.insert(0, str(HERE))
    import longform
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    desc = longform.description(meta, commit)
    link = 110                                        # "Requested in <comment URL>": about 100 bytes and a newline
    report["chapters"] = dict(count=len(ch), first_at_zero=ch[0]["start_s"] == 0, shortest_s=min(gaps),
                              description_bytes=len(desc.encode()), with_link_bytes=len(desc.encode()) + link,
                              ok=ch[0]["start_s"] == 0 and len(ch) >= 3 and min(gaps) >= 10
                              and len(desc.encode()) + link <= 5000)
    print(f"chapters: {len(ch)}, the first at {ch[0]['stamp']}, the shortest {min(gaps)} s; description "
          f"{len(desc.encode())} bytes ({len(desc.encode()) + link} with the link, of 5,000)", flush=True)

    report["ok"] = all(report[k]["ok"] for k in ("container", "loudness", "narration", "chapters")) and \
        report["parts"]["matched"] == report["parts"]["checked"] and not bf["black"] and not made
    REPORT.write_text(json.dumps(report, indent=1) + "\n")
    print(f"{'all checks pass' if report['ok'] else 'SOME CHECKS FAIL'}: {REPORT.relative_to(HERE)}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
