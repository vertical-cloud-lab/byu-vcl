#!/usr/bin/env python3
"""v3's final cut (issue 577): the Unreal lab frames under graphics_v3's overlays, with narration_v3.wav (or the mix
with H1a's own sound) -> final_v3.mp4 (1920 x 1080, 30 fps, H.264 + AAC, 2:54.6) and final_v3.srt beside it.

Every frame is graphics_v3.compose(t, lab frame), the same compositor as the fallback cut (compose_v3.py), so the
two cuts share every overlay, fade and timing. Only the lab frame differs:

* a lab shot v3 keeps from v2 (L1, L2, L4, L5, L6b, Y1-C2): v2's Unreal part (``--parts-v2``: v2_L1.mp4 ... v2_C2.mp4
  from render_v2.sbatch, the polish 3 renders), at the v2 frame the time map gives (timemap_v3.v2_frame). These are
  graded for the years' day and night first (../../video-dec18-v2/unreal/grade_v2.py, polish 2), as v2's final cut was;
* a new shot (H1b, L3, L6a): v3's Unreal part (``--parts-v3``: v3_H1b.mp4, v3_L3.mp4, v3_L6a.mp4 from
  render_v3.sbatch), record frame = v3 frame - the shot's first v3 frame + the part's first record frame;
* a 2D shot (W1-W3, H1a, H2, L6c): drawn by graphics_v3, no lab frame.

A lab frame that no part has is taken whole from ``--fallback`` (the PyVista cut, overlays already on), and the report
(compose_report.json) says which frames came from where.

    python3 compose_final_v3.py --parts-v2 /tmp/v3u/parts_v2 --parts-v3 /tmp/v3u/parts_v3 \\
        --fallback /tmp/v3/fallback_v3_r4.mp4 --out /tmp/v3u/final_v3.mp4
    # H1a with its own sound (footage_v3_sound.json): set the footage and the mix, and the matching fallback
    V3_FOOTAGE=footage_v3_sound.json python3 compose_final_v3.py ... --audio ../narration_v3_sound.wav \\
        --fallback /tmp/v3/fallback_v3_r4_sound.mp4 --out /tmp/v3u/final_v3_sound.mp4
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = HERE.parent
V2U = V3.parent / "video-dec18-v2" / "unreal"
for p in (str(V3), str(V2U), str(V3.parent / "video-dec18-v2")):
    if p not in sys.path:
        sys.path.insert(0, p)
import timemap_v3 as TM  # noqa: E402

FPS = TM.FPS
N = int(round(TM.TOTAL * FPS))
F0_V2 = 2265                                 # v2's record frame 0 (compose_final_v2.F0)
# v3's record (record_v3.py, index.json "shots"): the part's record frames and its first v3 frame
PARTS_V3 = {"_H1b": (0, 384, 1134), "_L3": (384, 600, 2652), "_L6a": (600, 816, 3276)}
SHEET_T = [5.0, 32.0, 44.0, 70.0, 92.5, 104.0, 114.5, 140.0, 162.0]
# stills: H1b's cutaway and its spray, L3's stream and plate, L3's cup, L6a's cut, L6a's pick, and two of v2's
STILL_T = [41.0, 47.0, 90.5, 94.5, 110.5, 114.0, 104.0, 140.0]


def overlay_inputs():
    """sha256 of what graphics_v3.compose draws from, besides H1a's footage spec (which has a stamp of its own): the
    code and data at the top of video-dec18-v3 and video-dec18-v2 (the overlays, the time map, numbers_v3.json, the
    cues narrate_v3.py measured into shots_v3.json, the cameras the labels follow) and v1's twin track. Left out: the
    checks and the variants' narration notes, which draw nothing, and the footage specs, whose stamp is H1a's own
    (H1a is drawn again when its spec changes, its notes included)."""
    import hashlib
    files = [f for d in (V3, V3.parent / "video-dec18-v2") for f in sorted(d.iterdir())
             if f.suffix in (".py", ".json") and f.name not in ("checks_v3.json", "checks_v2.json")
             and not (f.suffix == ".json" and f.name.startswith(("footage_v3", "narration_v3")))]
    files.append(V3.parent / "video-dec18" / "twin_track.json")
    h = hashlib.sha256()
    for f in files:
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def lab_src(n, v2_lab, v3_lab):
    """(kind, path) of the lab frame behind v3's frame n: kind is "graphic" (no lab frame), "v2" or "v3"."""
    import graphics_v3 as G3
    t = n / FPS
    if G3.frame_is_graphic(t):
        return "graphic", None
    if TM.shot3(t) in TM.NEW_SHOTS:
        return "v3", Path(v3_lab) / f"lab_{n:05d}.png"
    return "v2", Path(v2_lab) / f"lab_{TM.v2_frame(n):05d}.png"


def _one(args):
    """(n, source, kind, made now): a frame made before keeps its source, since a newer lab frame would have removed
    it, so the report says where every frame came from on a second run too."""
    n, v2_lab, v3_lab, fb, frames = args
    import graphics_v3 as G3
    p = Path(frames) / f"f_{n:05d}.jpg"
    kind, lp = lab_src(n, v2_lab, v3_lab)
    src = "graphic" if kind == "graphic" else (f"unreal_{kind}" if lp.exists() else "fallback")
    if p.exists():
        return n, src, kind, False
    t = n / FPS
    if src == "graphic":
        im = G3.compose(t, None)
    elif src == "fallback":
        from PIL import Image
        im = Image.open(Path(fb) / f"fb_{n:05d}.jpg").convert("RGB")
    else:
        im = G3.compose(t, lp)
    im.save(p, quality=94, subsampling=0)
    return n, src, kind, True


def main():
    import compose_final_v2 as CF2
    import compose_v3 as C3
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--parts-v2", default="/tmp/v3u/parts_v2", help="v2_<shot>.mp4 from render_v2.sbatch")
    ap.add_argument("--parts-v3", default="/tmp/v3u/parts_v3", help="v3_<shot>.mp4 from render_v3.sbatch")
    ap.add_argument("--fallback", default=None, help="the PyVista cut, for any lab frame no part has")
    ap.add_argument("--work", default="/tmp/v3u/compose")
    ap.add_argument("--out", default="/tmp/v3u/final_v3.mp4")
    ap.add_argument("--audio", default=str(V3 / "narration_v3.wav"))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--no-grade", action="store_true", help="skip v2's day and night grade of Y2 and Y3")
    ap.add_argument("--sheet", default=None, help="default: contact_sheet_unreal_v3[_<footage variant>].jpg here")
    ap.add_argument("--stills", default=str(HERE / "stills"))
    a = ap.parse_args()
    work = Path(a.work)
    # the fallback's frames, one folder per fallback cut, so a later cut passed to the same --work is read afresh
    fb = work / (f"fb_{Path(a.fallback).stem}" if a.fallback else "fb")
    v2w, v3_lab, frames = work / "v2", work / "v3", work / "frames"
    v2_lab = v2w / "lab"
    for d in (v2_lab, v2w / "frames", v3_lab, fb, frames):
        d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    # the v2 frames v3 uses, and the parts that hold them
    need_v2 = sorted({TM.v2_frame(n) for n in range(N) if lab_src(n, v2_lab, v3_lab)[0] == "v2"})
    have = {}
    for tag, (r0, r1) in CF2.PARTS.items():
        g0, g1 = F0_V2 + r0, F0_V2 + r1
        if not any(g0 <= g < g1 for g in need_v2):
            continue
        p = Path(a.parts_v2) / f"v2{tag}.mp4"
        if p.exists() and not (v2_lab / f"lab_{g0:05d}.png").exists():
            CF2.extract(p, v2_lab, g0, "lab", count=r1 - r0)
        have[f"v2{tag}"] = sum(1 for g in range(g0, g1) if (v2_lab / f"lab_{g:05d}.png").exists())
    for tag, (r0, r1, n0) in PARTS_V3.items():
        p = Path(a.parts_v3) / f"v3{tag}.mp4"
        if p.exists() and not (v3_lab / f"lab_{n0:05d}.png").exists():
            CF2.extract(p, v3_lab, n0, "lab", count=r1 - r0)
        have[f"v3{tag}"] = sum(1 for n in range(n0, n0 + r1 - r0) if (v3_lab / f"lab_{n:05d}.png").exists())
    if not a.no_grade:
        import grade_v2
        grade_v2.main(str(v2w))         # grades v2/lab in place, once (v2/graded.json); v2/frames stays empty
    # the overlays: frames made before any change to what they draw from (new numbers, a moved label) are made again;
    # no lab frame dates them
    sig, stamp_o = overlay_inputs(), frames / "overlay_inputs.txt"
    if not stamp_o.exists() or stamp_o.read_text() != sig:
        old = sorted(frames.glob("f_*.jpg"))
        for f in old:
            f.unlink()
        if old:
            print(f"overlays: their inputs changed (or were not recorded) since {len(old)} frames were made; "
                  "all made again", flush=True)
        stamp_o.write_text(sig)
    # H1a is drawn from the footage spec (footage_v3.json, or the one V3_FOOTAGE names), and no lab frame dates it:
    # if these frames were made with another spec (the other version of H1a, in the same --work), draw H1a again
    import footage_v3 as FV
    spec = json.dumps({"file": FV.SPEC_PATH.name, "spec": FV.SPEC}, sort_keys=True)
    stamp = frames / "footage_spec.json"
    if not stamp.exists() or stamp.read_text() != spec:
        h0, h1 = (int(round(x * FPS)) for x in TM.SPAN3["H1a"])
        gone = 0
        for n in range(h0, h1):
            f = frames / f"f_{n:05d}.jpg"
            if f.exists():
                f.unlink()
                gone += 1
        stamp.write_text(spec)
        print(f"footage: {FV.SPEC_PATH.name}; H1a drawn again ({gone} frames made with another spec or none)", flush=True)
    need = [n for n in range(N) if lab_src(n, v2_lab, v3_lab)[0] != "graphic" and not lab_src(n, v2_lab, v3_lab)[1].exists()]
    if need:
        if not a.fallback:
            raise SystemExit(f"{len(need)} lab frames missing (e.g. {need[:3]}) and no --fallback")
        if not (fb / f"fb_{need[0]:05d}.jpg").exists():
            CF2.extract(a.fallback, fb, 0, "fb", "jpg")
    # composited frames whose source is newer than they are (a part added or graded since, or another fallback cut)
    # are made again
    for n in range(N):
        f = frames / f"f_{n:05d}.jpg"
        kind, lp = lab_src(n, v2_lab, v3_lab)
        if not f.exists() or lp is None:
            continue
        srcf = lp if lp.exists() else fb / f"fb_{n:05d}.jpg"
        if srcf.exists() and srcf.stat().st_mtime > f.stat().st_mtime:
            f.unlink()
    print(f"parts: {have}; {len(need)} lab frames from the fallback ({time.time() - t0:.0f} s)", flush=True)
    import graphics_v3 as G3
    G3.footage_frames()                 # H1a's frames, once, before the workers start
    src, made = {}, 0
    with Pool(a.jobs) as pool:
        for i, (n, s, k, m) in enumerate(pool.imap_unordered(
                _one, [(n, str(v2_lab), str(v3_lab), str(fb), str(frames)) for n in range(N)], chunksize=8)):
            src[n] = s
            made += m
            if (i + 1) % 1000 == 0:
                print(f"{i + 1}/{N} frames, {time.time() - t0:.0f} s", flush=True)
    cmd = [CF2.ffmpeg(), "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "f_%05d.jpg"),
           "-i", str(a.audio), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-metadata:s:a:0", "language=eng",
           # no subtitle track inside (v2's reason); final_v3.srt ships beside the video
           "-t", f"{TM.TOTAL:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    shutil.copyfile(V3 / "narration_v3.srt", Path(a.out).with_suffix(".srt"))
    runs, cur = [], None
    for n in range(N):
        s = src.get(n, "?")
        if cur is None or s != cur[2]:
            if cur:
                runs.append(cur)
            cur = [n, n, s]
        else:
            cur[1] = n
    runs.append(cur)
    sheet = a.sheet or str(HERE / ("contact_sheet_unreal_v3" + (f"_{FV.VARIANT}" if FV.VARIANT else "") + ".jpg"))
    C3.contact_sheet(frames, sheet, SHEET_T)
    st = Path(a.stills)
    st.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    for t in STILL_T:
        n = int(round(t * FPS))
        Image.open(frames / f"f_{n:05d}.jpg").save(st / f"final_t{t:05.1f}.jpg", quality=88)
    rep = dict(out=a.out, audio=Path(a.audio).name, footage=FV.SPEC_PATH.name, frames=N, seconds=round(time.time() - t0, 1), parts_frames=have,
               fallback_frames=sum(1 for s in src.values() if s == "fallback"), made_now=made,
               kept_from_before=N - made,
               sources=[dict(first=r[0], last=r[1], t0=round(r[0] / FPS, 2), t1=round((r[1] + 1) / FPS, 2), source=r[2])
                        for r in runs])
    print(json.dumps({k: v for k, v in rep.items() if k != "sources"}, indent=1))
    (work / "compose_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
