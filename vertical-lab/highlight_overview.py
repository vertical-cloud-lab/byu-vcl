"""A short overview of the vertical lab, 60 to 90 seconds: what the lab is, not its latest progress. The whole lab, a
quick pass through the stations along the alloy route, then the whole lab at speed, every shot cut from round 16's
long-form and named in a sparse caption.

Sterling, PR #390 (2026-11-30): "Cut a short, overview-only version of the vertical lab highlight: 60 to 90 seconds
that shows what the lab is, not the latest progress. Keep: an establishing shot of the whole lab (the VLM tower, the
stations around it, the mobile arms moving trays), a quick pass through the stations along the alloy route (charge,
atomize, sieve and print, powder checks, machining and tensile, sample prep, characterization), and the whole lab at
speed to close. Leave out: the digital-twin figures, the real-lab (DAL) footage, the "what's new" shots ... and any
numbers. Short captions naming each station are fine; keep them sparse. Draw from round 16's long-form (YWbplBXPC84)
and the existing highlight.py route rather than re-rendering. Upload it to YouTube unlisted ..."

It reuses highlight.py: the same source table, `fetch` (round 16's 720p HLS segments through a lab Pi's SOCKS proxy,
frame-exact windows), `sheets`, the encoder and the long-form's band style. What differs:

- **Captions name the station and nothing else**: no model names, no figures. One line each.
- **No numbers on screen where they dominate the frame.** The station shots keep the long-form's picture, with its
  small status panel, but each is trimmed to the instrument at work, before a data panel (a pattern, a curve, an image)
  comes up. The time-lapse is all counters (made so far, upkeep, a chart), so its 3-D view alone is cropped out of the
  frame and scaled to fill it (`crop`), and the long-form's "first year" card is left out.
- **No title card**: the first shot names the lab. A short end card says what the video is and links the full one.

**The closing shot is rendered, not cut** (Sterling, PR #390, 2026-11-30: "the closing 'whole lab at speed' shot has a
bad view angle. The crop of round 16's time-lapse is a close, enlarged corner ... Re-render that shot from the scene
code rather than cropping the long-form: a wide, elevated three-quarter view like the opening fly-through, with both
lift modules fully in frame ... The arms on their mobile bases should visibly move between stations and the lift
modules during it, sped up. No counters, panels or figures in frame; the caption bar stays as it is. Render natively
at 1280 x 720"). `overview_speed.py` renders it from the set-up movie's lab, with no text on it, into this edition's
folder (`speed_render.mp4`); the shot (`render`) takes it from there, and the band goes on as on the others. The first
upload (-TYKu-9WcVo) had the crop; its shot table is in git history (82c769a).

    ssh -D 127.0.0.1:1080 -N -f <user>@<pi>                           # any lab Pi this run can reach
    python3 highlight_overview.py fetch --proxy socks5h://127.0.0.1:1080
    xvfb-run -a python3 overview_speed.py                              # the closing shot, rendered and checked
    python3 highlight_overview.py sheets                               # 2 fps contact sheets, to set in/out points
    python3 highlight_overview.py bandscan                             # each band covers the long-form's own band
    python3 highlight_overview.py build                                # -> out/highlight/2026-11-30-overview/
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
import highlight as HL  # noqa: E402  (fetch, windows, the encoder and the long-form's card and band style)
import longform as L  # noqa: E402

EDITION = "2026-11-30-overview"
OUT = HERE / "out" / "highlight" / EDITION
NAME = "vertical_lab_overview_2026-11-30"
W, H, FPS = HL.W, HL.H, HL.FPS
XFADE = 0.5
END_S = 5.0
SRC = "r16"

# t0/t1/still: seconds in round 16's long-form. band_top: where our band starts (it covers the long-form's own caption
# band, measured by `bandscan`). crop: (x, y, w, h) of the source frame shown, scaled to the full frame (the time-lapse,
# whose counters and panels are left out). title: the station, bold; caption: what is there, in plain words.
SHOTS = [
    dict(key="lab", t0=155.6, t1=166.4, still=165.6, band_top=642,
         title="The vertical cloud lab",
         caption="A 3-D design study at BYU: instruments on trays in vertical lift modules, worked by arms on "
                 "mobile bases"),
    dict(key="charge", t0=1165.8, t1=1173.0, still=1168.0, band_top=618,
         title="Charge", caption="powder doser, balance and vacuum press"),
    dict(key="atomize", t0=1720.15, t1=1725.65, still=1724.0, band_top=594,
         title="Atomize", caption="ultrasonic atomizer"),
    dict(key="sieve", t0=2861.0, t1=2866.0, still=2865.0,
         title="Sieve and print", caption="sieve shaker"),
    dict(key="print", t0=3048.5, t1=3054.5, still=3052.0,
         title="Sieve and print", caption="laser powder-bed printer"),
    dict(key="powder", t0=3144.0, t1=3151.0, still=3145.0,
         title="Powder checks", caption="X-ray diffraction"),
    dict(key="tensile", t0=3605.5, t1=3612.5, still=3606.0, band_top=618,
         title="Machining and tensile", caption="tensile tester and its heated chamber"),
    dict(key="prep", t0=3894.0, t1=3901.0, still=3897.5,
         title="Sample prep", caption="grinder-polisher"),
    dict(key="characterize", t0=4036.0, t1=4043.0, still=4040.0,
         title="Characterization", caption="tabletop electron microscope"),
    # rendered (overview_speed.py), not cut: t0/t1/still are seconds of the render
    dict(key="speed", render="speed_render.mp4", t0=0.0, t1=11.2, still=3.6,
         title="The whole lab at speed", caption="the arms at work between the stations and the lift modules"),
]
BAND_TOP = HL.BAND_TOP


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


def shot_vf(s: dict) -> str:
    """The source frame as the cut shows it: as it was, or its crop scaled to the full frame."""
    if s.get("crop"):
        x, y, w, h = s["crop"]
        return f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,"
    return ""


def window(s: dict) -> tuple[Path, float]:
    """The shot's source and the source time its first frame is at: a rendered clip, or highlight.py's window."""
    if s.get("render"):
        p = OUT / s["render"]
        if not p.exists():
            raise SystemExit(f"{p} missing: run `xvfb-run -a python3 overview_speed.py` first")
        return p, 0.0
    return HL.window(s)


def part_shot(s: dict, tmp: Path) -> Path:
    src, start = window(s)
    bp = tmp / f"band_{s['key']}.png"
    band(s).save(bp)
    dur = s["t1"] - s["t0"]
    dst = tmp / f"shot_{s['key']}.mp4"
    HL.run("ffmpeg", "-v", "error", "-y", "-ss", f"{s['t0'] - start:.3f}", "-i", src, "-i", bp, "-filter_complex",
           f"[0:v]fps={FPS},{shot_vf(s)}format=rgb24[v];[v][1:v]overlay=0:{s.get('band_top', BAND_TOP)},"
           f"format=yuv420p[o]", "-map", "[o]", "-t", f"{dur:.3f}", *HL.x264(12, "veryfast"), dst)
    return dst


def still(s: dict) -> Image.Image:
    src, start = window(s)
    im = HL.frame(src, s["still"] - start)
    if s.get("crop"):
        x, y, w, h = s["crop"]
        im = im.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)
    im.paste(band(s), (0, s.get("band_top", BAND_TOP)))
    return im


def end_card() -> Image.Image:
    r16 = HL.SOURCES["r16"]
    return L.card_image("The vertical cloud lab", "A 3-D animation of a design study, not footage of a working lab",
                        ["Instruments on powered trays in Kardex vertical lift modules; robot arms on mobile bases "
                         "carry the work between them and the floor machines.",
                         f"The full tour, station by station: youtu.be/{r16['id']}",
                         "Code and notes: github.com/vertical-cloud-lab/byu-vcl, folder vertical-lab"])


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stills").mkdir(exist_ok=True)
    tmp = HL.CACHE / "build_overview"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    parts = []
    for s in SHOTS:
        parts.append((part_shot(s, tmp), s["t1"] - s["t0"]))
        print(f"  {s['key']}: {s['t1'] - s['t0']:.2f} s", flush=True)
    end_card().save(tmp / "end.png")
    parts.append((tmp / "end.mp4", END_S))
    HL.part_card(tmp / "end.png", END_S, parts[-1][0])

    starts, t = [], 0.0
    for i, (_, d) in enumerate(parts):
        starts.append(t)
        t += d - (XFADE if i < len(parts) - 1 else 0)
    total = t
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
    r16 = HL.SOURCES[SRC]
    rec.update({
        "name": NAME, "edition": EDITION, "seconds": round(total, 2), "size": [W, H], "fps": FPS, "built":
        dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {"video": f"https://www.youtube.com/watch?v={r16['id']}", "itag": r16["itag"],
                   "title": r16["title"], "length": r16["length"], "pr": r16["pr"]},
        "request": "https://github.com/vertical-cloud-lab/byu-vcl/pull/390 (2026-11-30)",
        "mp4_sha256": HL.sha256(mp4), "mp4_bytes": mp4.stat().st_size,
        "parts": [
            {"part": s["key"], "title": s["title"], "caption": s["caption"], "start_s": round(starts[i], 2),
             "seconds": round(s["t1"] - s["t0"], 2),
             **({"render": s["render"], "render_s": [s["t0"], s["t1"]], "script": "overview_speed.py"}
                if s.get("render") else {"src_s": [s["t0"], s["t1"]], "src_link": HL.url(SRC, s["t0"])}),
             "still": f"stills/{i + 1:02d}_{s['key']}.png", "still_src_s": s["still"],
             **({"crop": list(s["crop"])} if s.get("crop") else {})}
            for i, s in enumerate(SHOTS)] + [
            {"part": "end card", "start_s": round(starts[-1], 2), "seconds": END_S}],
    })
    (OUT / "overview.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(f"{mp4}: {total:.1f} s, {mp4.stat().st_size / 1e6:.1f} MB")


def description(rec: dict, commit: str) -> str:
    r16 = HL.SOURCES[SRC]
    lines = ["BYU's vertical cloud lab in about a minute: the whole lab, the stations along its alloy route, then the "
             "lab at speed. A 3-D animation of a design study, not footage of a working lab.", ""]
    seen = set()
    for p in rec["parts"]:
        if "title" not in p or p["title"] in seen:
            continue
        seen.add(p["title"])
        lines.append(f"{HL.stamp(p['start_s'])} {p['title']}")
    lines += ["",
              "Instruments sit on powered trays inside Kardex vertical lift modules, which bring a tray to an opening "
              "when it is needed; robot arms on mobile bases work at the openings and at the machines on the floor. "
              "The alloy route runs from weighing out powders to atomizing, sieving and printing, checking the "
              "powder, machining and testing, sample prep and characterization.",
              "",
              f"The full tour, station by station: https://www.youtube.com/watch?v={r16['id']}",
              "",
              f"Cut with https://github.com/{HL.REPO}/blob/{commit}/vertical-lab/highlight_overview.py from that "
              "video as YouTube serves it; the closing shot is rendered from the same 3-D lab with "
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
    for v in rec.get("youtube", []):
        if v["sha256"] == digest:
            print(f"already up: https://www.youtube.com/watch?v={v['id']}")
            return v["id"]
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    yt = get_youtube_service("upload")
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != Y.CHANNEL:
        raise SystemExit(f"the token is for channel {me}, not {Y.CHANNEL}")
    title = "The vertical cloud lab in a minute: an overview (3-D)"
    desc = with_triggering_link(description(rec, commit))
    body = {"snippet": {"title": title, "description": desc, "tags": Y.TAGS + ["overview"],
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
        notified_subscribers=notify, description_commit=commit,
        uploaded=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    (OUT / "overview.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    (OUT / "youtube_description.txt").write_text(desc + "\n")
    print(f"https://www.youtube.com/watch?v={vid}")
    return vid


def use_shots():
    """highlight.py's fetch, sheets and bandscan read its SHOTS: point them at these (all cut from round 16)."""
    HL.SHOTS = [dict(s, src=SRC) for s in SHOTS if not s.get("render")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["fetch", "sheets", "bandscan", "build", "upload", "bands"])
    ap.add_argument("keys", nargs="*", help="only these shots (fetch, sheets)")
    ap.add_argument("--proxy", default="socks5h://127.0.0.1:1080")
    ap.add_argument("--rate", default="1200K")
    ap.add_argument("--privacy", default="unlisted", choices=["public", "unlisted", "private"])
    ap.add_argument("--notify", action="store_true", help="notify the channel's subscribers (upload)")
    a = ap.parse_args()
    only = set(a.keys) or None
    use_shots()
    if a.cmd == "fetch":
        HL.fetch(a.proxy, a.rate, only)
    elif a.cmd == "sheets":
        HL.sheets(only, fps=2.0, cols=12)
    elif a.cmd == "bandscan":
        HL.SHOTS = [s for s in HL.SHOTS if not s.get("crop")]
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
