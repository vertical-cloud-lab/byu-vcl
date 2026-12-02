"""A short overview of the vertical lab, about 80 seconds: what the lab is, not its latest progress. The whole lab and
its floor laid out for safety, a quick pass through the stations along the alloy route, then the whole lab at speed.
Every shot but the last is cut from round 19's long-form, and each is named in a sparse caption.

Sterling, PR #390 (2026-12-02): "recut the 1:14 overview (Wv_pjhXhscs) the way you recut the highlight. Take its
station shots from PR #318's newest long-form, round 19's IGm5YZ55c0I, so the safety batch's props are on the floor,
and add a short safety shot if it fits without breaking YouTube's 10 s chapter rule. Times: safety/handoffs.md § PR #390
on #318's branch at 0b3a493 gives round 19's times. Verify every shot frame against frame, as framecheck did. Prep is
known to be 2.4 s early in the recipe: use the timeline offset you found ... Upload unlisted, say which edition it
supersedes ..."

The first edition (2026-11-30, from round 16's long-form, YWbplBXPC84; on YouTube as Wv_pjhXhscs, and before its
closing shot was rendered, -TYKu-9WcVo) is this file at c942b60. Its outputs stay in out/highlight/2026-11-30-overview/,
and so does its closing shot, rendered by overview_speed.py, which this edition uses again from there. This edition's
outputs go to out/highlight/2026-12-02-overview/.

What it shares with highlight.py: the source table, `fetch` (720p HLS segments through a lab Pi's SOCKS proxy,
frame-exact windows), `sheets`, `bandscan`, `framecheck`, the encoder and the long-form's band style. What differs:

- **Captions name the station and nothing else**: no model names, no figures. One line each.
- **No numbers on screen where they dominate the frame.** The station shots keep the long-form's picture, with its
  small status panel, but each is trimmed to the instrument at work, before a data panel (a pattern, a curve, an image)
  comes up.
- **No title card**: the first shot names the lab. A short end card says what the video is and links the full one.
- **YouTube chapters by pairs of stations.** YouTube shows chapters only if every one is at least 10 s, and the
  stations are 5-7 s each, so a chapter is a pair of them (`chapter` opens one; the shots after it, up to the next,
  belong to it). `build` refuses a cut with a chapter under 10 s between its whole-second stamps.

Where the times come from: each part's start in out/longform.json, round 16's (this branch) against round 19's (at
0b3a493 on PR #318's branch). Nothing before the alloy route moved; its chapters 1 and 2 are 107.4 s later (round 17's
and 18's set-up, services and safety clips); everything after the atomizer's turnaround is 19 frames later again (its
BN clip, drawn at 20 fps in round 15, is 0.63 s longer at round 19's 15). These are the offsets the recipe's shots
take too, except prep, which the recipe matched by caption and put 2.4 s early (the 2026-12-01 edition's framecheck).
`framecheck` tests every shot against round 16's, frame against frame. Round 19 cut every clip these shots come from
back out of round 18's video (it drew only the turnaround, floor cleaning, the machining cell and the finale again), so
`samecheck` also compares each shot with round 18's frames: the same frames, and what round 19's extra encode costs.

    ssh -D 127.0.0.1:1080 -N -f <user>@<pi>                       # any lab Pi this run can reach
    python3 highlight_overview.py fetch --was --same             # round 19's windows; round 16's and round 18's too
    python3 highlight_overview.py framecheck                     # each shot against round 16's -> check/
    python3 highlight_overview.py samecheck                      # each shot against round 18's -> check/
    python3 highlight_overview.py sheets                         # 2 fps contact sheets, to set in/out points
    python3 highlight_overview.py bandscan                       # each band covers the long-form's own band
    python3 highlight_overview.py build                          # -> out/highlight/2026-12-02-overview/
    python3 highlight_overview.py upload --privacy unlisted
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import highlight as HL  # noqa: E402  (fetch, windows, checks, the encoder and the long-form's card and band style)
import longform as L  # noqa: E402

EDITION = "2026-12-02-overview"
OUT = HERE / "out" / "highlight" / EDITION
NAME = "vertical_lab_overview_2026-12-02"
W, H, FPS = HL.W, HL.H, HL.FPS
XFADE = 0.5
END_S = 5.0
SRC = "r19"
PREV = dict(edition="2026-11-30-overview", id="Wv_pjhXhscs", first="-TYKu-9WcVo", script="c942b60")
CHAPTER_MIN = 10                                # YouTube: every chapter at least 10 s, or none is shown

# Each part of the long-form these shots sit in, and how much later it starts than in round 16 and in round 18
# (out/longform.json in each round): see the docstring.
OFFSETS = {"setup": (0.0, 0.0), "safety": (None, 0.0), "alloy12": (3222 / 30, 0.0),
           "after_turnaround": (3241 / 30, 19 / 30)}

# t0/t1/still: seconds in round 19's long-form. was: the same shot in round 16 (the 2026-11-30 edition's t0, t1 and
# still), for `framecheck`. The shots after the turnaround carry four decimals: 3241 frames is 108.0333 s, and a window
# starts on the first frame after its start, so 108.03 lands a frame early (framecheck's first pass: a lag of 1 frame). seg: its stretch of the long-form (OFFSETS). band_top: where our band starts (it covers the
# long-form's own caption band, measured by `bandscan`). chapter: the YouTube chapter this shot opens. title: the
# station, bold; caption: what is there, in plain words.
SHOTS = [
    dict(key="lab", seg="setup", t0=155.6, t1=166.4, still=165.6, band_top=642, was=("r16", 155.6, 166.4, 165.6),
         chapter="The vertical cloud lab and its safety layout", title="The vertical cloud lab",
         caption="A 3-D design study at BYU: instruments on trays in vertical lift modules, worked by arms on "
                 "mobile bases"),
    # new: the walk round the safety batch (PRs #470-#487, round 17's render), its floor from above. The camera holds
    # from the cut at 583.2 to 591.47, where it starts its flight to exit W and the label names #477
    dict(key="safety", seg="safety", t0=584.5, t1=591.0, still=588.0, band_top=642,
         title="Safety", caption="exits, gas cylinders, extinguishers and chemical cabinets, placed around the floor"),
    dict(key="charge", seg="alloy12", t0=1273.2, t1=1280.4, still=1275.4, band_top=618,
         was=("r16", 1165.8, 1173.0, 1168.0),
         chapter="Charge and atomize", title="Charge", caption="powder doser, balance and vacuum press"),
    dict(key="atomize", seg="alloy12", t0=1827.55, t1=1833.05, still=1831.4, band_top=594,
         was=("r16", 1720.15, 1725.65, 1724.0),
         title="Atomize", caption="ultrasonic atomizer"),
    dict(key="sieve", seg="after_turnaround", t0=2969.0333, t1=2974.0333, still=2973.0333,
         was=("r16", 2861.0, 2866.0, 2865.0),
         chapter="Sieve and print", title="Sieve and print", caption="sieve shaker"),
    dict(key="print", seg="after_turnaround", t0=3156.5333, t1=3163.5333, still=3160.0333,
         was=("r16", 3048.5, 3054.5, 3052.0),
         title="Sieve and print", caption="laser powder-bed printer"),
    dict(key="powder", seg="after_turnaround", t0=3252.0333, t1=3259.0333, still=3253.0333,
         was=("r16", 3144.0, 3151.0, 3145.0),
         chapter="Powder checks, machining and tensile", title="Powder checks", caption="X-ray diffraction"),
    dict(key="tensile", seg="after_turnaround", t0=3713.5333, t1=3720.5333, still=3714.0333, band_top=618,
         was=("r16", 3605.5, 3612.5, 3606.0),
         title="Machining and tensile", caption="tensile tester and its heated chamber"),
    dict(key="prep", seg="after_turnaround", t0=4002.0333, t1=4009.0333, still=4005.5333,
         was=("r16", 3894.0, 3901.0, 3897.5),
         chapter="Sample prep and characterization", title="Sample prep", caption="grinder-polisher"),
    dict(key="characterize", seg="after_turnaround", t0=4144.0333, t1=4151.0333, still=4148.0333,
         was=("r16", 4036.0, 4043.0, 4040.0),
         title="Characterization", caption="tabletop electron microscope"),
    # rendered (overview_speed.py, for the 2026-11-30 edition), not cut: t0/t1/still are seconds of the render
    dict(key="speed", render="2026-11-30-overview/speed_render.mp4", t0=0.0, t1=11.2, still=3.6,
         chapter="The whole lab at speed", title="The whole lab at speed",
         caption="the arms at work between the stations and the lift modules"),
]
BAND_TOP = HL.BAND_TOP
# The recipe's times for prep (safety/handoffs.md § PR #390 at 0b3a493): its highlight shot, 2.4 s early.
RECIPE_PREP = dict(t0=3999.64, t1=4011.84, still=4001.5, ours=(4002.03, 4014.23, 4003.9))


def hl(s: dict, src: str | None = None, prefix: str = "ov_") -> dict:
    """The shot as highlight.py's fetch, windows and checks see it: cached under its own name, so the overview's
    windows and the highlight's don't overwrite each other."""
    return dict(s, key=f"{prefix}{s['key']}", name=s["key"], src=src or SRC)


def r18_times(s: dict) -> tuple[float, float, float]:
    """The shot's times in round 18's long-form, where round 19 cut its frames from."""
    d = OFFSETS[s["seg"]][1]
    return round(s["t0"] - d, 3), round(s["t1"] - d, 3), round(s["still"] - d, 3)


def same_shots() -> list[dict]:
    """Round 18's windows of the same shots (cached as r18_<key>), for `samecheck`."""
    out = []
    for s in SHOTS:
        if s.get("render"):
            continue
        t0, t1, still = r18_times(s)
        o = dict(hl(s, "r18", "r18_"), t0=t0, t1=t1, still=still)
        o.pop("was", None)                      # round 16's windows are fetched once, for the shots themselves
        out.append(o)
    return out


def expected() -> dict:
    """Each shot's times by the timeline offset (round 16's moved by its stretch's offset), for `framecheck`."""
    out = {}
    for s in SHOTS:
        if s.get("was"):
            d = OFFSETS[s["seg"]][0]
            out[s["key"]] = tuple(round(x + d, 4) for x in s["was"][1:])
    return out


def band(s: dict, top: int | None = None) -> Image.Image:
    """The long-form's caption band (light, under a navy rule): the station in bold, then what is there, on one line if
    it fits and under it if it doesn't."""
    top = s.get("band_top", BAND_TOP) if top is None else top
    im = Image.new("RGB", (W, H - top), (244, 245, 247))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 1), fill=L.BLUE)
    fb, fc = L.font(26, bold=True), L.font(22)
    sep = "  ·  "
    x, room = 28, W - 56
    cap = s.get("caption", "")
    one = d.textlength(s["title"], font=fb) + d.textlength(sep + cap, font=fc) <= room
    if one or not cap:
        y = 2 + ((H - top - 2) - int(fb.size * 1.25)) // 2
        d.text((x, y), s["title"], font=fb, fill=L.BLUE)
        if cap:
            d.text((x + d.textlength(s["title"], font=fb), y + 4), sep + cap, font=fc, fill=L.INK)
        return im
    fb = L.font(24, bold=True)
    y = 2 + ((H - top - 2) - int(fb.size * 1.3) - int(fc.size * 1.3)) // 2
    d.text((x, y), s["title"], font=fb, fill=L.BLUE)
    d.text((x, y + int(fb.size * 1.3)), cap, font=fc, fill=L.INK)
    return im


def window(s: dict) -> tuple[Path, float]:
    """The shot's source and the source time its first frame is at: a rendered clip, or highlight.py's window."""
    if s.get("render"):
        p = HERE / "out" / "highlight" / s["render"]
        if not p.exists():
            raise SystemExit(f"{p} missing: run `xvfb-run -a python3 overview_speed.py` first")
        return p, 0.0
    return HL.window(hl(s))


def part_shot(s: dict, tmp: Path) -> Path:
    src, start = window(s)
    bp = tmp / f"band_{s['key']}.png"
    band(s).save(bp)
    dur = s["t1"] - s["t0"]
    dst = tmp / f"shot_{s['key']}.mp4"
    HL.run("ffmpeg", "-v", "error", "-y", "-ss", f"{s['t0'] - start:.3f}", "-i", src, "-i", bp, "-filter_complex",
           f"[0:v]fps={FPS},format=rgb24[v];[v][1:v]overlay=0:{s.get('band_top', BAND_TOP)},"
           f"format=yuv420p[o]", "-map", "[o]", "-t", f"{dur:.3f}", *HL.x264(12, "veryfast"), dst)
    return dst


def still(s: dict) -> Image.Image:
    src, start = window(s)
    im = HL.frame(src, s["still"] - start)
    im.paste(band(s), (0, s.get("band_top", BAND_TOP)))
    return im


def end_card() -> Image.Image:
    r19 = HL.SOURCES[SRC]
    return L.card_image("The vertical cloud lab", "A 3-D animation of a design study, not footage of a working lab",
                        ["Instruments on powered trays in Kardex vertical lift modules; robot arms on mobile bases "
                         "carry the work between them and the floor machines.",
                         f"The full tour, station by station: youtu.be/{r19['id']}",
                         "Code and notes: github.com/vertical-cloud-lab/byu-vcl, folder vertical-lab"])


def timeline() -> tuple[list[float], float]:
    """Each part's start in the cut (the shots, then the end card) and the cut's length: 0.5 s dissolves."""
    durs = [s["t1"] - s["t0"] for s in SHOTS] + [END_S]
    starts, t = [], 0.0
    for i, d in enumerate(durs):
        starts.append(t)
        t += d - (XFADE if i < len(durs) - 1 else 0)
    return starts, t


def chapters(starts: list[float], total: float) -> list[tuple[str, str, float]]:
    """The description's chapters: (stamp, name, seconds to the next stamp). Refuses one under CHAPTER_MIN."""
    out = []
    for s, t in zip(SHOTS, starts):
        if s.get("chapter"):
            out.append([HL.stamp(t), s["chapter"], t])
    if not out or out[0][2] != 0.0 or len(out) < 3:
        raise SystemExit("YouTube's chapters need a first stamp at 0:00 and at least three")
    secs = [int(round(c[2])) for c in out] + [int(total)]
    for i, c in enumerate(out):
        c[2] = secs[i + 1] - secs[i]
        if c[2] < CHAPTER_MIN:
            raise SystemExit(f"chapter {c[1]!r} at {c[0]} is {c[2]} s: YouTube needs {CHAPTER_MIN} s or more")
    return [tuple(c) for c in out]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stills").mkdir(exist_ok=True)
    tmp = HL.CACHE / "build_overview"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    starts, total = timeline()
    chaps = chapters(starts, total)
    parts = []
    for s in SHOTS:
        parts.append((part_shot(s, tmp), s["t1"] - s["t0"]))
        print(f"  {s['key']}: {s['t1'] - s['t0']:.2f} s", flush=True)
    end_card().save(tmp / "end.png")
    parts.append((tmp / "end.mp4", END_S))
    HL.part_card(tmp / "end.png", END_S, parts[-1][0])

    inputs, chain, prev = [], [], "[0:v]"
    for p, _ in parts:
        inputs += ["-i", p]
    for i in range(1, len(parts)):
        out = f"[x{i}]" if i < len(parts) - 1 else "[out]"
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={starts[i]:.3f}{out}")
        prev = out
    mp4 = OUT / f"{NAME}.mp4"
    HL.run("ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", "[out]",
           *HL.x264(20, "slow"), "-profile:v", "high", "-movflags", "+faststart", mp4)

    stills = []
    for n, s in enumerate(SHOTS, 1):
        p = OUT / "stills" / f"{n:02d}_{s['key']}.png"
        still(s).save(p, optimize=True)
        stills.append(p)
    cols = 4
    rows = (len(stills) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480 + (cols + 1) * 8, rows * 270 + (rows + 1) * 8), (246, 247, 249))
    for n, p in enumerate(stills):
        sheet.paste(Image.open(p).resize((480, 270), Image.LANCZOS), (8 + (n % cols) * 488, 8 + (n // cols) * 278))
    sheet.save(OUT / "overview_sheet.png", optimize=True)

    rec = json.loads((OUT / "overview.json").read_text()) if (OUT / "overview.json").exists() else {}
    src = HL.SOURCES[SRC]
    rec.update({
        "name": NAME, "edition": EDITION, "seconds": round(total, 2), "size": [W, H], "fps": FPS, "built":
        dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {"video": f"https://www.youtube.com/watch?v={src['id']}", "itag": src["itag"],
                   "title": src["title"], "length": src["length"], "pr": src["pr"]},
        "request": "https://github.com/vertical-cloud-lab/byu-vcl/pull/390 (2026-12-02)",
        "supersedes": f"out/highlight/{PREV['edition']}/overview.json (round 16, "
                      f"https://www.youtube.com/watch?v={PREV['id']})",
        "checks": "check/framecheck.json (each shot against round 16's), check/samecheck.json (against round 18's)",
        "mp4_sha256": HL.sha256(mp4), "mp4_bytes": mp4.stat().st_size,
        "chapters": [{"stamp": c[0], "chapter": c[1], "seconds": c[2]} for c in chaps],
        "parts": [
            {"part": s["key"], "title": s["title"], "caption": s["caption"], "start_s": round(starts[i], 2),
             "seconds": round(s["t1"] - s["t0"], 2), **({"chapter": s["chapter"]} if s.get("chapter") else {}),
             **({"render": f"out/highlight/{s['render']}", "render_s": [s["t0"], s["t1"]],
                 "script": "overview_speed.py"}
                if s.get("render") else
                {"src_s": [s["t0"], s["t1"]], "src_link": HL.url(SRC, s["t0"]),
                 "round18_s": list(r18_times(s)[:2]),
                 **({"was": {"src": s["was"][0], "src_s": [s["was"][1], s["was"][2]], "still_src_s": s["was"][3]}}
                    if s.get("was") else {})}),
             "still": f"stills/{i + 1:02d}_{s['key']}.png", "still_src_s": s["still"]}
            for i, s in enumerate(SHOTS)] + [
            {"part": "end card", "start_s": round(starts[-1], 2), "seconds": END_S}],
    })
    (OUT / "overview.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(f"{mp4}: {total:.1f} s, {mp4.stat().st_size / 1e6:.1f} MB")
    for c in chaps:
        print(f"  {c[0]} {c[1]} ({c[2]} s)")


# ===================================================================================================== checks
def framecheck():
    """highlight.py's framecheck on these shots: round 19 against round 16, and against the timeline offset."""
    HL.framecheck(shots=[hl(s) for s in SHOTS if s.get("was")], out=OUT / "check", recipe=expected(),
                  recipe_doc="the timeline offset: each part's start in out/longform.json, round 16's (this branch) "
                             "against round 19's (0b3a493 on PR #318's branch): 0 before the alloy route, +107.4 s "
                             "through its chapter 2, +108.03 s after the atomizer's turnaround")


def samecheck(n: int = 8):
    """Each shot against the same shot in round 18's long-form, which round 19 cut its frames from: the lag that lines
    the two up (frame-to-frame change at 30 fps), then at n moments in the shot, full frames: the mean difference, the
    PSNR of round 19's frame against round 18's, and the sharpness of each (the mean absolute Laplacian, full frame,
    the caption band left out). Writes check/samecheck.json."""
    import numpy as np
    out = OUT / "check"
    out.mkdir(parents=True, exist_ok=True)

    def lap(a):
        g = a.astype(np.float32).mean(axis=2)
        return float(np.abs(4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]).mean())

    recs = []
    for s, o in zip([x for x in SHOTS if not x.get("render")], same_shots()):
        (sn, an), (so, ao) = HL.window(hl(s)), HL.window(o)
        fo, fn = HL._gray(so, ao, fps=30), HL._gray(sn, an, fps=30)
        mo, mn = np.abs(np.diff(fo, axis=0)).mean(axis=(1, 2)), np.abs(np.diff(fn, axis=0)).mean(axis=(1, 2))
        base = int(round((ao - o["t0"] - (an - s["t0"])) * 30))
        best = None
        for lag in range(-15, 16):
            sh = base + lag
            i0, i1 = max(0, -sh), min(len(mo), len(mn) - sh)
            if i1 - i0 < 120:
                continue
            dif = float(np.abs(fo[i0 + 1:i1 + 1] - fn[i0 + 1 + sh:i1 + 1 + sh]).mean())
            if best is None or dif < best[1]:
                best = (lag, dif)
        lag = best[0]
        rows = []
        for k in range(n):
            t = s["t0"] + (k + 0.5) * (s["t1"] - s["t0"]) / n
            a = np.asarray(HL.frame(sn, t - an).crop((0, 0, W, 590)), np.int16)
            b = np.asarray(HL.frame(so, t - (s["t0"] - o["t0"]) - lag / 30 - ao).crop((0, 0, W, 590)), np.int16)
            mse = float(((a - b) ** 2).mean())
            rows.append((float(np.abs(a - b).mean()), 10 * np.log10(255 ** 2 / max(mse, 1e-6)), lap(a), lap(b)))
        r = np.array(rows)
        rec = dict(key=s["key"], round19_s=[s["t0"], s["t1"]], round18_s=[o["t0"], o["t1"]], lag_frames=lag,
                   lined_up_small_diff=round(best[1], 2), mean_diff=round(float(r[:, 0].mean()), 2),
                   psnr_db=round(float(r[:, 1].mean()), 1), sharpness_round19=round(float(r[:, 2].mean()), 2),
                   sharpness_round18=round(float(r[:, 3].mean()), 2),
                   sharpness_ratio=round(float(r[:, 2].mean() / r[:, 3].mean()), 3))
        recs.append(rec)
        print(f"{s['key']:13s} lag {lag:+d} fr  diff {rec['mean_diff']:5.2f}  PSNR {rec['psnr_db']:4.1f} dB  sharpness "
              f"r19 {rec['sharpness_round19']:5.2f} / r18 {rec['sharpness_round18']:5.2f} = {rec['sharpness_ratio']:.3f}",
              flush=True)
    (out / "samecheck.json").write_text(json.dumps(
        {"what": samecheck.__doc__.split("\n\n")[0].replace("\n", " "),
         "sources": {"r18": HL.SOURCES["r18"]["id"], "r19": HL.SOURCES["r19"]["id"]}, "shots": recs},
        indent=1, ensure_ascii=False) + "\n")


# ===================================================================================================== upload
def description(rec: dict, commit: str) -> str:
    src = HL.SOURCES[SRC]
    lines = ["BYU's vertical cloud lab in under a minute and a half: the whole lab and its floor, laid out for safety; "
             "the stations along its alloy route; then the lab at speed. A 3-D animation of a design study, not "
             "footage of a working lab.",
             "",
             f"It replaces the 30 November cut, from an older long-form: https://www.youtube.com/watch?v={PREV['id']}",
             ""]
    lines += [f"{c['stamp']} {c['chapter']}" for c in rec["chapters"]]
    lines += ["",
              "Instruments sit on powered trays inside Kardex vertical lift modules, which bring a tray to an opening "
              "when it is needed; robot arms on mobile bases work at the openings and at the machines on the floor. "
              "The alloy route runs from weighing out powders to atomizing, sieving and printing, checking the "
              "powder, machining and testing, sample prep and characterization.",
              "",
              "The safety layout on the floor (exits, a bank of gas cylinders, extinguishers for metal fires, chemical "
              "cabinets, a visitors' bay) is a design, not an installation.",
              "",
              f"The full tour, station by station: https://www.youtube.com/watch?v={src['id']}",
              "",
              f"Cut with https://github.com/{HL.REPO}/blob/{commit}/vertical-lab/highlight_overview.py from that "
              "video as YouTube serves it; the closing shot is rendered from the 3-D lab with "
              f"https://github.com/{HL.REPO}/blob/{commit}/vertical-lab/overview_speed.py",
              f"Code and notes: https://github.com/{HL.REPO}/tree/{commit}/vertical-lab",
              f"PR: https://github.com/{HL.REPO}/pull/390"]
    return "\n".join(lines)


def upload(privacy: str = "unlisted", notify: bool = False):
    import youtube_upload as Y
    from googleapiclient.http import MediaFileUpload
    sys.path.insert(0, str(HERE.parent))
    from youtube.yt_service import get_youtube_service, with_triggering_link

    rec = json.loads((OUT / "overview.json").read_text())
    mp4 = OUT / f"{NAME}.mp4"
    digest = HL.sha256(mp4)
    if digest != rec["mp4_sha256"]:
        raise SystemExit("the MP4 isn't the one overview.json records: build again")
    for v in rec.get("youtube", []):
        if v["sha256"] == digest:
            print(f"already up: https://www.youtube.com/watch?v={v['id']}")
            return v["id"]
    starts, total = timeline()
    chapters(starts, total)                     # refuses a chapter under 10 s
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    yt = get_youtube_service("upload")
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != Y.CHANNEL:
        raise SystemExit(f"the token is for channel {me}, not {Y.CHANNEL}")
    title = "The vertical cloud lab: an overview (3-D, December 2026)"
    assert len(title) <= 100, len(title)
    desc = with_triggering_link(description(rec, commit))
    if len(desc.encode()) > 5000 or "<" in desc or ">" in desc:
        raise SystemExit(f"the description is {len(desc.encode())} bytes or has angle brackets; YouTube takes "
                         "5,000 bytes at most and no < or >")
    body = {"snippet": {"title": title, "description": desc, "tags": Y.TAGS + ["overview", "lab safety"],
                        "categoryId": "28", "defaultLanguage": "en"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True}}
    req = yt.videos().insert(part="snippet,status", body=body, notifySubscribers=notify,
                             media_body=MediaFileUpload(str(mp4), mimetype="video/mp4", chunksize=8 << 20,
                                                        resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"uploaded {status.progress():.0%}", flush=True)
    vid = resp["id"]
    rec.setdefault("youtube", []).append(dict(
        id=vid, url=f"https://www.youtube.com/watch?v={vid}", sha256=digest, privacy=privacy, title=title,
        notified_subscribers=notify, description_commit=commit, supersedes=PREV["id"],
        uploaded=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    (OUT / "overview.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    (OUT / "youtube_description.txt").write_text(desc + "\n")
    print(f"https://www.youtube.com/watch?v={vid}")
    return vid


def use_shots(only: set | None = None, was: bool = False, same: bool = False, extra: list | None = None):
    """Point highlight.py's fetch, sheets and bandscan at these shots (cut ones only), under their cache names."""
    HL.SHOTS = [hl(s) for s in SHOTS if not s.get("render") and (not only or s["key"] in only)]
    if same:
        HL.SHOTS += [o for o in same_shots() if not only or o["name"] in only]
    HL.SHOTS += extra or []


# The walk round the safety batch, whole, to choose the safety shot from (round 17's render; round 19 cut it from round
# 18's video).
WALK = dict(key="ov_walk", name="walk", src=SRC, t0=583.3, t1=650.8, still=588.0, band_top=642,
            title="Safety", caption="")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["fetch", "framecheck", "samecheck", "sheets", "walk", "bandscan", "build",
                                    "upload", "bands"])
    ap.add_argument("keys", nargs="*", help="only these shots (fetch, sheets)")
    ap.add_argument("--proxy", default="socks5h://127.0.0.1:1080")
    ap.add_argument("--rate", default="1200K")
    ap.add_argument("--privacy", default="unlisted", choices=["public", "unlisted", "private"])
    ap.add_argument("--notify", action="store_true", help="notify the channel's subscribers (upload)")
    ap.add_argument("--was", action="store_true", help="fetch round 16's windows of the shots too (framecheck)")
    ap.add_argument("--same", action="store_true", help="fetch round 18's windows of the shots too (samecheck)")
    a = ap.parse_args()
    only = set(a.keys) or None
    if a.cmd == "fetch":
        use_shots(only, same=a.same, extra=[WALK] if not only or "walk" in only else [])
        HL.fetch(a.proxy, a.rate, None, a.was)
    elif a.cmd == "framecheck":
        framecheck()
    elif a.cmd == "samecheck":
        samecheck()
    elif a.cmd == "sheets":
        use_shots(only)
        HL.sheets(None, fps=2.0, cols=12)
    elif a.cmd == "walk":                       # the walk round at 2 fps, to choose the safety shot
        HL.SHOTS = [WALK]
        HL.sheets(None, fps=2.0, cols=12)
    elif a.cmd == "bandscan":
        use_shots(only)
        HL.bandscan()
    elif a.cmd == "bands":
        (HL.CACHE / "bands").mkdir(parents=True, exist_ok=True)
        for s in SHOTS:
            band(s).save(HL.CACHE / "bands" / f"ov_{s['key']}.png")
        end_card().save(HL.CACHE / "bands" / "ov_end.png")
        print(HL.CACHE / "bands")
    elif a.cmd == "build":
        build()
    else:
        upload(a.privacy, a.notify)
