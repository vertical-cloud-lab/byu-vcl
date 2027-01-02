"""Round 21, part 4 (#303, PR #318): the highlight and the one-minute overview, recut from round 21's kept files.

Sterling (PR #318, 2026-12-06): "Cut both from the kept files, never from a YouTube copy. Prefer each shot's own round 21
clip file in the dataset (r21/m1/, r21/m2/, r21/v2/ to r21/v5/) over the joined long-form, so nothing is encoded twice
... Check both cuts with longform_cut_audit.py (or the same checks scaled down) ... Upload both public without
notifying subscribers ... keep both files in the dataset under r21/v8/".

Every earlier edition (highlight.py, highlight_overview.py) cut its shots out of a long-form as YouTube serves it: the
clip's render was encoded, then joined into the long-form and encoded again, then re-encoded by YouTube, then cut and
encoded once more. This edition takes each shot's frames straight from the clip file round 21's long-form
(x6InOLb7cOE) plays, kept in byu-vcl/vertical-lab-renders and named per part in out/longform_provenance.md:

- **Which frames**: out/r21_highlight_map.json (r21_highlight_map.py), each shot of the last editions (the highlight's
  2026-12-01 times in round 18's long-form, the overview's 2026-12-02 times in round 19's) carried by its sub-step to
  the same moment of round 21's render, and checked against the old edition's still and the kept long-form.
- **No second lossy encode**: each part is cut frame-exact (by frame number, at the clip's own rate, every frame shown
  twice at 30 fps as the long-form does), the band laid over it in YUV, and written lossless (x264 -qp 0). The parts are
  joined with 0.5 s dissolves and encoded once (x264 CRF 18). The stills come from the source frames.
- **What has no round 21 clip**: the real atomizer (the committed excerpts and photo, as before); the floor-space shot
  and the verdict (PR #406's text-free cut at 6246a38 and PR #410's card, out/longform_verdict.png, both as round 21's
  long-form plays them); the overview's closing shot (out/highlight/2026-11-30-overview/speed_render.mp4, rendered from
  round 16's scene by overview_speed.py). The digital twin's three shots are gone: its round 5 preview (Ty6njW-GF74) is
  on YouTube only, and PR #410's answer supersedes its like-for-like claim.
- **Narrated**, unlike every earlier edition: one short line a shot (the overview, one a pair of stations), written for
  the cut and spoken as the long-form's are (Kokoro v1.0 af_heart at 0.96, longform.SAY and IPA, each line levelled to
  -18 dBFS RMS), the track brought to -16 LUFS and -1.5 dBTP (two-pass loudnorm), subtitles beside it. Each line is
  heard back by faster-whisper, from its own WAV and from the finished MP4.

    python3 highlight_r21.py fetch                      # the kept files, sha256-checked, and PR #406's cut from git
    python3 highlight_r21.py bandscan                   # where each clip's own caption band starts over each shot
    python3 highlight_r21.py build highlight            # -> out/highlight/2026-12-06/
    python3 highlight_r21.py build overview             # -> out/highlight/2026-12-06-overview/
    python3 highlight_r21.py audit highlight            # -> check/cut_audit.json, check/contact_sheet.png
    python3 highlight_r21.py narration-check highlight  # -> check/narration_check.json, check/lines.ogg
    python3 highlight_r21.py keep highlight             # -> byu-vcl/vertical-lab-renders r21/v8/, out/r21v8.json
    python3 highlight_r21.py upload highlight --privacy public   # notifySubscribers=False; after a passing audit
    python3 highlight_r21.py youtube-record             # both uploads into out/youtube.json, superseded_by set
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import highlight as HL  # noqa: E402  (the band and card style, the real lab's part)
import highlight_overview as OV  # noqa: E402  (the overview's band)
import longform as L  # noqa: E402  (the voice, its respellings, the card)

W, H, FPS = 1280, 720, 30
XFADE = 0.5
CACHE = HL.CACHE
KEPT = CACHE / "r21"
REPO = "vertical-cloud-lab/byu-vcl"
LONGFORM = dict(id="x6InOLb7cOE", length="1:37:40", file="r21/v5/vertical_lab_longform.mp4",
                title="round 21's long-form")
PR406 = dict(commit="6246a38", path="vertical-lab/out/floorspace/floorspace_textfree_silent.mp4",
             sha256="e3526e37a3f4b636", file=CACHE / "pr406" / "floorspace_textfree_silent.mp4")
VERDICT = HERE / "out" / "longform_verdict.png"
SPEED = HERE / "out" / "highlight" / "2026-11-30-overview" / "speed_render.mp4"
LOSSLESS = ["-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-threads", os.environ.get("FFMPEG_THREADS", "4")]
LEAD = 0.45                                     # a line starts this long after its part does (past the dissolve)
GAP = 0.6                                       # at least this between two lines
CHAPTER_MIN = 10
ARM = HL.ARM

CUTS = {
    "highlight": dict(edition="2026-12-06", name="vertical_lab_highlight_2026-12-06", record="highlight.json",
                      prev=dict(edition="2026-12-01", id="q08kX-WFmWQ"), title_s=5.0, end_s=7.0),
    "overview": dict(edition="2026-12-06-overview", name="vertical_lab_overview_2026-12-06", record="overview.json",
                     prev=dict(edition="2026-12-02-overview", id="RR4JHfYZnk0"), title_s=0.0, end_s=5.0),
}
# What this edition supersedes (Sterling's list): every earlier highlight and overview on the channel.
SUPERSEDES = {"highlight": ["q08kX-WFmWQ", "b3kamYpyCpo", "lnpVq8JvnJM", "Br2IlDjcysY"],
              "overview": ["RR4JHfYZnk0", "Wv_pjhXhscs", "-TYKu-9WcVo"]}


def out_dir(cut: str) -> Path:
    return HERE / "out" / "highlight" / CUTS[cut]["edition"]


def run(*args, **kw):
    return subprocess.run([str(a) for a in args], check=True, **kw)


def sha256(p: Path) -> str:
    return HL.sha256(p)


# ===================================================================================================== the shots
# Each shot: `map` names its row in out/r21_highlight_map.json (the kept file and its frames); `say` is its line.
# Band text as the 2026-12-01 edition had it, but for the doser (round 21 draws powder-doser's v12) and US spelling.
HIGHLIGHT = [
    dict(key="charge", map="charge", sec="The alloy route", tag="1/7", title="The charge", arm=ARM, band_min=618,
         caption="powder-doser's chain carousel v12 · A&D HR-202i balance · Specac Atlas Autotouch 15T vacuum press",
         what="An empty 5N Al cup from the rack to the doser's shuttle; module 6 docks, and its auger doses Si into "
              "the cup on the balance. Round 21's v12 docks more slowly, so the shot is 16.8 s, not 11.",
         say="First, the charge. The arm sets an empty aluminum cup on the doser's shuttle; the silicon module docks, "
             "and its auger doses into the cup on the balance."),
    dict(key="atomize", map="atomize", sec="The alloy route", tag="2/7", title="Melt and atomize",
         arm="arms: two UR12e on MiR250s", caption="AMAZEMET rePowder ultrasonic atomizer, cut open for the pour",
         what="Both arms on the plate's landing stage; the melt pours onto the vibrating plate and atomizes.",
         say="Both arms work the atomizer. The melt pours onto the vibrating plate, and the droplets freeze into "
             "powder in the argon."),
    dict(key="sieve", map="sieve", sec="The alloy route", tag="3/7", title="Sieve and print", arm=ARM,
         caption="Retsch AS 200 sieve shaker, in a downdraft enclosure",
         what="The stack sieves under its clamped lid, drawn see-through; each fraction tinted under a legend.",
         say="The arm runs the sieve shaker on its own. Each size fraction stays on its sieve, and the fine cut goes "
             "to the printer."),
    dict(key="powder", map="powder", sec="The alloy route", tag="4/7", title="The powder, checked", arm=ARM,
         caption="Rigaku MiniFlex benchtop powder XRD, its housing drawn see-through",
         what="The holder in, the door shut; the scan; the pattern (computed, not measured).",
         say="A sample of the powder goes into the X-ray diffractometer. The pattern shown is computed, not "
             "measured."),
    dict(key="tensile", map="tensile", sec="The alloy route", tag="5/7", title="Depowder, cut, heat treat, test",
         arm=ARM, caption="Instron 68FM-100 · 3119-608 environmental chamber · AVE 2 video extensometer",
         what="A bar in the grips, the chamber cut away, the pull (curve illustrative), broken.",
         say="The printed bars are cut off, heat treated and pulled apart. The stress-strain curve is illustrative, "
             "from a data sheet."),
    dict(key="prep", map="prep", sec="The alloy route", tag="6/7", title="Sample prep", arm=ARM,
         caption="LECO PX500 grinder-polisher and its magazine of pre-loaded discs",
         what="The arm puts the 320-grit disc on the magnetic platen; the pistons press the mounts down.",
         say="Sections are mounted and polished. Each grit gets its own disc, since no robot has been shown "
             "re-papering one."),
    dict(key="characterize", map="characterize", sec="The alloy route", tag="7/7", title="Characterizing the build",
         arm=ARM, caption="Hitachi TM4000PlusII tabletop SEM · Oxford Instruments AZtecOne EDS",
         what="The conductive mount into the SEM's grounded holder cup; pump-down; a BSE image (illustrative).",
         say="Then the electron microscope: the arm sets the mount in its grounded cup, and the chamber pumps down "
             "for imaging."),
    dict(key="real", kind="real",
         say="This part is real: the lab's own atomizer in October, the melt through the furnace port, the jet "
             "atomizing, and its powder, sieved."),
    dict(key="plate", map="plate", sec="New in the lab", tag="", title="Automating the atomizer (#353)", arm=ARM,
         caption="The arm swaps rePowder's ultrasonic plate: the old one off its M8 stud to its labeled slot, "
                 "a W-coated plate on",
         what="One of eight atomizer turnaround clips: the old plate slid off its stud, the new one slid on.",
         say="Between runs, an arm swaps the atomizer's ultrasonic plate: the old one slides off its stud, and a "
             "coated one goes on."),
    dict(key="coupling", map="coupling", sec="New in the lab", tag="", title="Services on every tray", arm="",
         caption="Stäubli CombiTac dock: power, Ethernet, air, N2 and chilled water mate in a set order; each powered "
                 "tray has a UPS",
         what="The dock's head comes in; the last 15 mm of the electrical frame at Staubli's mating speed.",
         say="Each tray docks to its services. Earth makes first, and power is switched on only once every contact "
             "is home."),
    dict(key="safety", map="safety", sec="New in the lab", tag="", title="Safety assets (#379)", arm="",
         caption="Amerex B570 Class D extinguishers, 30 lb of Super D: on every MiR250 in an 811 bracket, and at each "
                 "powder station",
         what="The B570 strapped into its 811 bracket on the MiR250's cabinet, ready for anyone near the robot.",
         say="A metal powder fire needs a Class D extinguisher, so every mobile base carries one, and so does each "
             "powder station."),
    dict(key="batch", map="batch", sec="New in rounds 17-21", tag="", title="The safety batch (#470-#487)", arm="",
         caption="Eighteen safety topics in one floor layout: exits, the gas bank, Class D posts and kits, the chemical "
                 "corner, the visitor bay",
         what="The floor from above with every prop of the batch, each checked against the MiR250s' docks, lanes and "
              "turning circles (round 21's render, V5).",
         say="Eighteen more safety topics share one floor layout: the exits, the gas cylinders, the chemical cabinets "
             "and a bay for visitors."),
    dict(key="floor", map="floor", sec="New in the lab", tag="", title="Cleaning the floor (#369)",
         arm="unit 3: UR12e on a MiR250",
         caption="Unit 3 squeegees the floor on a Nilfisk CFM 118EXP explosion-proof vacuum's hose, then its camera "
                 "checks the color",
         what="Two lanes of the squeegee along the atomizer's front, then the color check (NFPA 484).",
         say="A third unit cleans the floor along the atomizer's front. A visible spill stays a person's job."),
    dict(key="waste", map="waste", sec="New in the lab", tag="", title="Waste (#371)", arm="a person, not an arm",
         caption="A person changes the 118EXP's liner: sealed in place, lifted out to the Al-family pail. Powder waste "
                 "never rides a MiR250",
         what="Vacuum unplugged, head off, the liner sealed in place and carried to its family's pail.",
         say="Changing the vacuum's liner is a person's job too: sealed where it is, then set in its pail. Powder "
             "never rides a robot."),
    dict(key="scaleup", map="scaleup", sec="New in the lab", tag="", title="Scaling up", arm="",
         caption="EOS M 400-4: four lasers on one 400 x 400 mm build, two Sentinel-1 antenna brackets after RUAG's "
                 "case study (shape ours)",
         what="The EOS's four lasers on the case study's two brackets, drawn see-through.",
         say="An alloy that passes the route goes on to a large printer with four lasers, here building two antenna "
             "brackets."),
    # PR #406's text-free cut as round 21's long-form plays it (chapter 22): the four layouts side by side
    dict(key="floorspace", kind="ext", sec="Floor space", tag="", title="Four layouts, the same instruments (#406)",
         arm="design layouts", t0=85.5, t1=97.5, still=92.0,
         caption="43 instruments laid out four ways: 3,145 sq ft in the vertical lab, against 4,280 for a conventional "
                 "lab and 4,290 laid out flat for robots",
         what="PR #406's text-free cut, 85.5-97.5 s: the four layouts side by side, each bar its floor area.",
         say="Side by side, the vertical lab needs twenty-seven percent less floor for the same instruments, but its "
             "lift modules need a high bay."),
    dict(key="verdict", kind="still", sec="The verdict", tag="", title="Is the vertical lab worth it? (#410)",
         arm="a queue model of the twin", seconds=13.0,
         caption="For the lab the twin simulates, no: the robots are 1-2 % busy, so transport never binds; floor is "
                 "the one real gain",
         what="PR #410's answer (#407), the card round 21's long-form shows for 34 s.",
         say="Is it worth it? For the lab the twin simulates, a queue model says no. The robots are rarely busy, and "
             "floor is the one real gain."),
    dict(key="lab", map="lab", sec="", tag="", title="The whole lab at speed: a model year, month by month", arm="",
         band_until=10.38,
         caption="Two 30 ft Kardex Shuttle XP 500s, the floor machines, two UR12e arms on MiR250s and unit 3, the "
                 "floor cleaner",
         what="The counters run to the first year's totals, then the long-form's own 'first year' card.",
         say="The whole lab at speed: a model year, month by month. All of it is a model, not a measurement, and the "
             "code is public."),
]
OVERVIEW = [
    dict(key="lab", map="lab", chapter="The vertical cloud lab and its safety layout", title="The vertical cloud lab",
         caption="A 3-D design study at BYU: instruments on trays in vertical lift modules, worked by arms on "
                 "mobile bases",
         say="The vertical cloud lab, a design study at BYU: instruments on trays in vertical lift modules, worked by "
             "arms on mobile bases."),
    dict(key="safety", map="safety", title="Safety",
         caption="exits, gas cylinders, extinguishers and chemical cabinets, placed around the floor",
         say="Its floor is laid out for safety."),
    dict(key="charge", map="charge", chapter="Charge and atomize", title="Charge",
         caption="powder doser, balance and vacuum press",
         say="The alloy route begins with a charge weighed out by a powder doser, then the melt is atomized into "
             "powder."),
    dict(key="atomize", map="atomize", title="Atomize", caption="ultrasonic atomizer"),
    dict(key="sieve", map="sieve", chapter="Sieve and print", title="Sieve and print", caption="sieve shaker",
         say="The powder is sieved, and the fine cut is printed into tensile bars."),
    dict(key="print", map="print", title="Sieve and print", caption="laser powder-bed printer"),
    dict(key="powder", map="powder", chapter="Powder checks, machining and tensile", title="Powder checks",
         caption="X-ray diffraction",
         say="The powder is checked by X-ray diffraction, and the bars are cut off and pulled apart."),
    dict(key="tensile", map="tensile", title="Machining and tensile", caption="tensile tester and its heated chamber"),
    dict(key="prep", map="prep", chapter="Sample prep and characterization", title="Sample prep",
         caption="grinder-polisher",
         say="Sections are polished, then imaged in a tabletop electron microscope."),
    dict(key="characterize", map="characterize", title="Characterization", caption="tabletop electron microscope"),
    dict(key="speed", kind="render", chapter="The whole lab at speed", title="The whole lab at speed",
         caption="the arms at work between the stations and the lift modules", t0=0.0, t1=11.2, still=3.6,
         band_top=642,
         say="And the whole lab at speed: the arms moving between the stations and the lift modules."),
]
END_SAY = {"overview": "All of it is a design, drawn in 3-D."}
TITLE_SAY = {"highlight": "The vertical cloud lab, as of December 2026."}


def map_rows() -> dict:
    return {(r["cut"], r["key"]): r for r in json.loads((HERE / "out" / "r21_highlight_map.json").read_text())}


def shots(cut: str) -> list[dict]:
    """The cut's shots, each with its source: file, first and end frame (end exclusive), still frame and rate."""
    rows = map_rows()
    out = []
    for s in (HIGHLIGHT if cut == "highlight" else OVERVIEW):
        s = dict(s)
        if s.get("map"):
            r = rows[(cut, s["map"])]
            s.update(file=KEPT / r["file"].split("/", 1)[1], kept=r["file"], sha256=r["sha256"], fps=r["fps"],
                     f0=r["t0_frame"], f1=r["t1_frame"], fs=r["still_frame"], longform_s=[r["t0_21"], r["t1_21"]],
                     part_start_21=r["part_start_21"], clip=r["clip"], was=[r["t0"], r["t1"]],
                     was_source=("round 18's long-form (ivSOQAFFWHM)" if cut == "highlight"
                                 else "round 19's long-form (IGm5YZ55c0I)"),
                     matched_by=(r.get("matched_by") or {}).get("t0"))
            s["seconds"] = (s["f1"] - s["f0"]) / s["fps"]
        elif s.get("kind") == "real":
            old = next(x for x in HL.SHOTS if x["key"] == "real")
            s = dict(old, **s)
            s["seconds"] = HL.dur(s)
        elif s.get("kind") == "ext":
            s.update(file=PR406["file"], fps=30.0, f0=int(round(s["t0"] * 30)), f1=int(round(s["t1"] * 30)),
                     fs=int(round(s["still"] * 30)), kept=f"{PR406['commit']}:{PR406['path']}")
            s["seconds"] = (s["f1"] - s["f0"]) / 30
        elif s.get("kind") == "render":
            s.update(file=SPEED, fps=30.0, f0=0, f1=int(round(s["t1"] * 30)), fs=int(round(s["still"] * 30)),
                     kept="out/highlight/2026-11-30-overview/speed_render.mp4")
            s["seconds"] = s["t1"] - s["t0"]
        elif s.get("kind") == "still":
            s.update(file=VERDICT, kept="out/longform_verdict.png")
        out.append(s)
    return out


# ===================================================================================================== fetch
def fetch():
    """The kept clip files of both cuts (byu-vcl/vertical-lab-renders, each sha256-checked against out/r21<run>.json)
    and PR #406's cut (git, at its commit)."""
    from huggingface_hub import hf_hub_download
    want = sorted({r["file"] for r in json.loads((HERE / "out" / "r21_highlight_map.json").read_text())})
    for rel in want:
        run_, name = rel.split("/")[1], rel.split("/", 2)[2]
        e = json.loads((HERE / "out" / f"r21{run_}.json").read_text())["files"][name]
        dst = KEPT / run_ / name
        if dst.exists() and sha256(dst) == e["sha256"]:
            print(f"{rel}: ok (cached)")
            continue
        p = hf_hub_download("byu-vcl/vertical-lab-renders", e["hf"]["path"], repo_type="dataset",
                            token=os.environ["HF_TOKEN"], revision=e["hf"].get("revision") or None,
                            cache_dir=str(CACHE / "hf_cache"))
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst)
        got = sha256(dst)
        print(f"{rel}: {'ok' if got == e['sha256'] else 'SHA256 MISMATCH'}")
        if got != e["sha256"]:
            raise SystemExit(f"{rel}: sha256 {got[:12]} against {e['sha256'][:12]}")
    f = PR406["file"]
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(run("git", "show", f"{PR406['commit']}:{PR406['path']}", capture_output=True, cwd=HERE).stdout)
    print(f"PR #406's cut: sha256 {sha256(f)[:16]} ({'ok' if sha256(f).startswith(PR406['sha256']) else 'MISMATCH'})")


# ===================================================================================================== frames
def frames(path: Path, k0: int, n: int, fps: float, vf: str | None = None) -> list[np.ndarray]:
    """n frames from frame k0 at the file's own rate (frame-exact: seek half a frame early), RGB."""
    w_h = None
    args = ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, (k0 - 0.5) / fps):.5f}", "-i", str(path), "-frames:v", str(n)]
    if vf:
        args += ["-vf", vf]
    args += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    if vf and "scale=" in vf:
        m = re.search(r"scale=(\d+):(\d+)", vf)
        w_h = (int(m.group(1)), int(m.group(2)))
    if w_h is None:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
        w_h = tuple(int(v) for v in r.stdout.strip().split(",")[:2])
    fw, fh = w_h
    k = len(raw) // (fw * fh * 3)
    return [np.frombuffer(raw[i * fw * fh * 3:(i + 1) * fw * fh * 3], np.uint8).reshape(fh, fw, 3) for i in range(k)]


def frame_img(path: Path, k: int, fps: float) -> Image.Image:
    return Image.fromarray(frames(path, k, 1, fps)[0].copy())


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = float(np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2))
    return 99.0 if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


# ===================================================================================================== bands
def rule_rows(fr: np.ndarray, y0: int = 520) -> int | None:
    """The first row (from y0 down) of a full-width navy rule: the long-form's caption band starts there."""
    sub = fr[y0:].astype(int)
    for y in range(sub.shape[0]):
        row = sub[y]
        if (row[:, 2] - row[:, 0]).mean() > 60 and row[:, 2].mean() > 110:
            return y0 + y
    return None


def bandscan(cut: str | None = None, verbose: bool = True) -> dict:
    """Where each clip's own caption band starts over each shot's frames (sampled at 5 fps): our band's top is two rows
    above the highest, and no lower than the shot's band_min (room for its text). -> check/bandscan.json per cut."""
    res = {}
    for c in ([cut] if cut else list(CUTS)):
        rows = {}
        for s in shots(c):
            if not s.get("map"):
                continue
            step = max(1, int(round(s["fps"] / 5)))
            seen = []
            until = s.get("band_until")
            n_until = s["f1"] - s["f0"] if until is None else min(s["f1"] - s["f0"], int(until * s["fps"]))
            fr = frames(s["file"], s["f0"], n_until, s["fps"])
            for i in range(0, len(fr), step):
                seen.append(rule_rows(fr[i]))
            tops = sorted({t for t in seen if t})
            top = (min(tops) - 2) if tops else 642
            top = min(top, s.get("band_min", 642), 642)
            top -= top % 2
            rows[s["key"]] = dict(rules=tops, frames_sampled=len(seen), without_rule=sum(1 for t in seen if not t),
                                  band_top=top)
            if verbose:
                print(f"{c:9s} {s['key']:13s} rules at {tops} ({rows[s['key']]['without_rule']} of {len(seen)} "
                      f"samples without one) -> band_top {top}", flush=True)
        d = out_dir(c) / "check"
        d.mkdir(parents=True, exist_ok=True)
        (d / "bandscan.json").write_text(json.dumps(rows, indent=1) + "\n")
        res[c] = rows
    return res


def band_tops(cut: str) -> dict:
    p = out_dir(cut) / "check" / "bandscan.json"
    return {k: v["band_top"] for k, v in json.loads(p.read_text()).items()} if p.exists() else bandscan(cut)[cut]


def band_img(cut: str, s: dict, top: int) -> Image.Image:
    if cut == "highlight":
        return HL.band(dict(s, band_top=top))
    return OV.band(dict(s, band_top=top))


# ===================================================================================================== parts
FIT_TOP = 618                                   # the floor-space cut and the verdict: fitted above a 102 px band
FIT_W = int(round(1920 * FIT_TOP / 1080 / 2) * 2)
FIT_X = (W - FIT_W) // 4 * 2                    # even: pad rounds an odd x down for 4:2:0 (91 -> 90)


def bg_of(im: Image.Image) -> tuple[int, int, int]:
    a = np.asarray(im.convert("RGB"))
    return tuple(int(v) for v in np.median(np.concatenate([a[-6:, :40].reshape(-1, 3), a[-6:, -40:].reshape(-1, 3)]),
                                           axis=0))


def part_clip(cut: str, s: dict, top: int, tmp: Path) -> Path:
    """A shot from its kept file: frames f0 to f1 (exclusive) at the file's rate, each shown 30/fps times, the band laid
    over the clip's own in YUV (so the picture above it is the file's, bit for bit), written lossless."""
    bp = tmp / f"band_{s['key']}.png"
    band_img(cut, s, top).save(bp)
    n30 = int(round(s["seconds"] * FPS))
    until = s.get("band_until")
    en = f":enable='lt(t,{until:.3f})'" if until else ""
    dst = tmp / f"part_{s['key']}.mkv"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, (s['f0'] - 0.5) / s['fps']):.5f}", "-i", s["file"],
        "-i", bp, "-filter_complex",
        f"[0:v]setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[v];[1:v]format=yuva420p[b];"
        f"[v][b]overlay=0:{top}:format=yuv420{en}[o]", "-map", "[o]", "-frames:v", str(n30), *LOSSLESS, dst)
    return dst


def ext_image(fr: Image.Image, color: tuple) -> Image.Image:
    bg = Image.new("RGB", (W, H), color)
    bg.paste(fr.resize((FIT_W, FIT_TOP), Image.LANCZOS), (FIT_X, 0))
    return bg


def part_ext(cut: str, s: dict, tmp: Path) -> Path:
    """PR #406's cut, scaled whole into the frame above the band, on its own background."""
    color = bg_of(frame_img(s["file"], s["f0"], s["fps"]))
    s["bg"] = color
    bp = tmp / f"band_{s['key']}.png"
    band_img(cut, s, FIT_TOP).save(bp)
    hexc = "0x%02X%02X%02X" % color
    n30 = s["f1"] - s["f0"]
    dst = tmp / f"part_{s['key']}.mkv"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{(s['f0'] - 0.5) / 30:.5f}", "-i", s["file"], "-i", bp,
        "-filter_complex",
        f"[0:v]setpts=PTS-STARTPTS,fps={FPS},scale={FIT_W}:{FIT_TOP}:flags=lanczos,"
        f"pad={W}:{H}:{FIT_X}:0:color={hexc},setsar=1,format=yuv420p[v];[1:v]format=yuva420p[b];"
        f"[v][b]overlay=0:{FIT_TOP}:format=yuv420[o]", "-map", "[o]", "-frames:v", str(n30), *LOSSLESS, dst)
    return dst


def verdict_image(cut: str, s: dict) -> Image.Image:
    card = Image.open(s["file"]).convert("RGB")
    color = card.getpixel((card.width // 2, card.height - 4))
    w = int(round(card.width * FIT_TOP / card.height / 2) * 2)
    im = Image.new("RGB", (W, H), color)
    im.paste(card.resize((w, FIT_TOP), Image.LANCZOS), ((W - w) // 2, 0))
    im.paste(band_img(cut, s, FIT_TOP), (0, FIT_TOP))
    return im


def part_still(png: Path, seconds: float, dst: Path) -> Path:
    run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", FPS, "-i", png, "-frames:v",
        str(int(round(seconds * FPS))), *LOSSLESS, dst)
    return dst


def part_real(s: dict, tmp: Path) -> Path:
    """The real lab's part as highlight.py builds it (committed excerpts and photo), written lossless."""
    keep = HL.x264
    HL.x264 = lambda crf, preset: LOSSLESS                       # noqa: E731
    try:
        p = HL.part_real(s, tmp)
    finally:
        HL.x264 = keep
    return p


def cards(cut: str) -> tuple[Image.Image | None, Image.Image]:
    lf = f"youtu.be/{LONGFORM['id']}"
    if cut == "highlight":
        title = L.card_image("The vertical cloud lab, as of 6 December 2026",
                             "The alloy route, the safety batch, floor space and the verdict",
                             ["Every 3-D shot is cut from the clip file round 21's long-form plays, not from a "
                              "video copy: seven of the alloy route, seven of what the lab model gained, the floor-space "
                              "comparison and PR #410's answer, then the whole lab at speed. One shot is of the lab's "
                              "own atomizer.",
                              "Apart from the real atomizer, a 3-D animation of a design study, not footage of a working "
                              "lab. Narrated by a synthetic voice."])
        end = L.card_image("The full videos", "Where every shot comes from",
                           [f"The lab, start to finish (round 21, {LONGFORM['length']}): {lf}",
                            "The floor-space comparison is PR #406's; the verdict is PR #410's queue model of the "
                            "digital twin.",
                            "Code and notes: github.com/vertical-cloud-lab/byu-vcl (folder vertical-lab/, PRs #318, "
                            "#390, #406, #410); the atomizer's real runs: vertical-cloud-lab/digital-alloy-lab.",
                            "The narration is a synthetic voice (Kokoro, an open text-to-speech model)."])
        return title, end
    end = L.card_image("The vertical cloud lab", "A 3-D animation of a design study, not footage of a working lab",
                       ["Instruments on powered trays in Kardex vertical lift modules; robot arms on mobile bases "
                        "carry the work between them and the floor machines.",
                        f"The full tour, station by station: {lf}",
                        "Code and notes: github.com/vertical-cloud-lab/byu-vcl, folder vertical-lab"])
    return None, end


# ===================================================================================================== timeline
def timeline(cut: str) -> tuple[list[dict], float]:
    """The cut's parts in order (a title card for the highlight, the shots, an end card) with each one's start and
    length in the cut: 0.5 s dissolves between them."""
    c = CUTS[cut]
    parts = []
    if c["title_s"]:
        parts.append(dict(key="title card", kind="card", seconds=c["title_s"]))
    for s in shots(cut):
        parts.append(dict(s, kind=s.get("kind", "clip")))
    parts.append(dict(key="end card", kind="card", seconds=c["end_s"]))
    t = 0.0
    for i, p in enumerate(parts):
        p["start_s"] = round(t, 4)
        t += p["seconds"] - (XFADE if i < len(parts) - 1 else 0)
    return parts, round(t, 4)


def chapters(cut: str, parts: list[dict], total: float) -> list[dict]:
    """YouTube's chapters: the highlight one a shot (the title card folded into the first), the overview one a pair of
    stations. Refuses one under CHAPTER_MIN between whole-second stamps, or fewer than three."""
    out = []
    for i, p in enumerate(parts):
        if p["kind"] == "card":
            continue
        if cut == "highlight":
            name = f"{p['sec']}: {(p['tag'] + ' ') if p.get('tag') else ''}{p['title']}" if p.get("sec") else p["title"]
            out.append(dict(t=0.0 if not out else p["start_s"], name=name))
        elif p.get("chapter"):
            out.append(dict(t=p["start_s"], name=p["chapter"]))
    secs = [int(round(c["t"])) for c in out] + [int(total)]
    for i, c in enumerate(out):
        c["stamp"] = HL.stamp(c["t"])
        c["seconds"] = secs[i + 1] - secs[i]
        if c["seconds"] < CHAPTER_MIN:
            raise SystemExit(f"chapter {c['name']!r} at {c['stamp']} is {c['seconds']} s: YouTube needs "
                             f"{CHAPTER_MIN} s or more")
    if len(out) < 3 or out[0]["t"] != 0.0:
        raise SystemExit("YouTube's chapters need a first stamp at 0:00 and at least three")
    return out


# ===================================================================================================== narration
def lines(cut: str, parts: list[dict]) -> list[dict]:
    """Each line and where its part starts in the cut; `verbatim` if narration.json has the same words."""
    known = {ln["text"] for ln in json.loads(L.NARRATION.read_text())}
    out = []
    for p in parts:
        text = None
        if p["key"] == "title card":
            text = TITLE_SAY.get(cut)
        elif p["key"] == "end card":
            text = END_SAY.get(cut)
        else:
            text = p.get("say")
        if text:
            out.append(dict(part=p["key"], text=text, chapter=cut, at=round(p["start_s"] + LEAD, 3),
                            part_end=round(p["start_s"] + p["seconds"], 3), verbatim=text in known))
    return out


def narration_track(cut: str, parts: list[dict], total: float, wav: Path) -> list[dict]:
    """Every line spoken (longform.tts: Kokoro from phonemes, cached), levelled to longform.LINE_RMS_DB, placed at its
    part's start plus LEAD (later if the line before is still going, by GAP) in one mono WAV of the cut's length."""
    import soundfile as sf
    rows = lines(cut, parts)
    paths = L.tts(rows)
    track = np.zeros(int((total + 1.0) * L.SR), np.float32)
    free, placed = 0.0, []
    for r, p in zip(rows, paths):
        y, sr = sf.read(str(p), dtype="float32")
        rms, peak = float(np.sqrt(np.mean(y ** 2))) + 1e-9, float(np.abs(y).max()) + 1e-9
        y = y * min(10 ** (L.LINE_RMS_DB / 20) / rms, 0.89 / peak)
        t = max(r["at"], free + GAP)
        i0 = int(round(t * sr))
        track[i0:i0 + len(y)] += y[:max(0, len(track) - i0)]
        free = t + len(y) / sr
        placed.append(dict(r, t=round(t, 3), end=round(free, 3), seconds=round(len(y) / sr, 2),
                           wav_sha256=sha256(p)[:16], phonemes=L.phonemes(r["text"])))
    sf.write(str(wav), track[:int(total * L.SR)], L.SR)
    return placed


def loudnorm(wav: Path, dst: Path) -> dict:
    """EBU R128 to -16 LUFS integrated, -1.5 dBTP, two passes (measure, then linear where the peaks allow)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
          f"linear=true:print_format=json")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(wav), "-af", af, "-ar", "48000",
                        "-c:a", "pcm_s16le", str(dst)], capture_output=True, text=True, check=True)
    m2 = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    return dict(first_pass=m, second_pass=m2)


def srt(placed: list[dict]) -> str:
    return "".join(f"{k + 1}\n{L.srt_stamp(r['t'])} --> {L.srt_stamp(r['end'])}\n{r['text']}\n\n"
                   for k, r in enumerate(placed))


# ===================================================================================================== build
def still_image(cut: str, s: dict, top: int | None) -> Image.Image:
    if s.get("map") or s.get("kind") == "render":
        im = frame_img(s["file"], s["fs"], s["fps"])
        im.paste(band_img(cut, s, top), (0, top))
        return im
    if s.get("kind") == "ext":
        im = ext_image(frame_img(s["file"], s["fs"], 30), s.get("bg") or (226, 227, 221))
        im.paste(band_img(cut, s, FIT_TOP), (0, FIT_TOP))
        return im
    if s.get("kind") == "still":
        return verdict_image(cut, s)
    bg, (vx, vw, vh) = HL.real_background(s)                    # the real lab: its frame at s["still"]
    t, acc = s["still"], 0.0
    for f, a, b in s["clips"]:
        if t < acc + (b - a):
            r = run("ffmpeg", "-v", "error", "-ss", f"{a + t - acc:.3f}", "-i", HERE / f, "-frames:v", "1", "-vf",
                    f"scale={vw}:{vh}:flags=lanczos", "-f", "image2pipe", "-vcodec", "png", "-", capture_output=True)
            bg.paste(Image.open(BytesIO(r.stdout)).convert("RGB"), (vx, HL.REAL_TOP))
            break
        acc += b - a
    return bg


def stills_and_sheet(cut: str, parts: list[dict] | None = None):
    """Each shot's still from its source frame (out/highlight/<edition>/stills/NN_<key>.png), and the sheet of them."""
    od = out_dir(cut)
    (od / "stills").mkdir(parents=True, exist_ok=True)
    if parts is None:                           # from the record: the band tops the build used
        parts, _ = timeline(cut)
        tops = {r["part"]: r.get("band_top") for r in json.loads((od / CUTS[cut]["record"]).read_text())["parts"]}
        for p in parts:
            p["band_top"] = tops.get(p["key"])
    stills = []
    for i, p in enumerate([p for p in parts if p["kind"] != "card"], 1):
        sp = od / "stills" / f"{i:02d}_{p['key']}.png"
        still_image(cut, p, p.get("band_top")).save(sp, optimize=True)
        stills.append(sp)
        p["still_png"] = f"stills/{sp.name}"
    cols = 4
    rows_ = (len(stills) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480 + (cols + 1) * 8, rows_ * 270 + (rows_ + 1) * 8), (246, 247, 249))
    for n, sp in enumerate(stills):
        sheet.paste(Image.open(sp).resize((480, 270), Image.LANCZOS), (8 + (n % cols) * 488, 8 + (n // cols) * 278))
    sheet.save(od / f"{cut}_sheet.png", optimize=True)


def build(cut: str):
    c = CUTS[cut]
    od = out_dir(cut)
    (od / "stills").mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"build_r21_{cut}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    parts, total = timeline(cut)
    chaps = chapters(cut, parts, total)
    tops = band_tops(cut)
    title, end = cards(cut)
    files = []
    for p in parts:
        if p["key"] == "title card":
            title.save(tmp / "title.png")
            f = part_still(tmp / "title.png", p["seconds"], tmp / "part_title.mkv")
        elif p["key"] == "end card":
            end.save(tmp / "end.png")
            f = part_still(tmp / "end.png", p["seconds"], tmp / "part_end.mkv")
        elif p.get("map"):
            p["band_top"] = tops[p["key"]]
            f = part_clip(cut, p, p["band_top"], tmp)
        elif p["kind"] == "render":
            p["band_top"] = p.get("band_top", 642)
            f = part_clip(cut, p, p["band_top"], tmp)
        elif p["kind"] == "ext":
            p["band_top"] = FIT_TOP
            f = part_ext(cut, p, tmp)
        elif p["kind"] == "still":
            p["band_top"] = FIT_TOP
            verdict_image(cut, p).save(tmp / "verdict.png")
            f = part_still(tmp / "verdict.png", p["seconds"], tmp / "part_verdict.mkv")
        else:                                                   # the real lab
            p["band_top"] = p.get("band_top", HL.BAND_TOP)
            f = part_real(p, tmp)
        n = int(run("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                    "stream=nb_read_frames", "-of", "csv=p=0", f, capture_output=True, text=True).stdout.strip())
        want = int(round(p["seconds"] * FPS))
        if n != want:
            raise SystemExit(f"{p['key']}: {n} frames, expected {want}")
        files.append(f)
        print(f"  {p['key']:13s} {p['start_s']:7.2f} s  {p['seconds']:5.2f} s  {n} frames", flush=True)

    # the narration: placed, levelled, -16 LUFS; subtitles beside the MP4
    wav = tmp / "narration.wav"
    placed = narration_track(cut, parts, total, wav)
    wav48 = tmp / "narration_48k.wav"
    ln = loudnorm(wav, wav48)
    name = c["name"]
    (od / f"{name}.srt").write_text(srt(placed))

    inputs, chain, prev = [], [], "[v0]"
    for i, f in enumerate(files):
        inputs += ["-i", f]
        # one timebase for every part (the real lab's is an MP4, the rest MKV), frame-exact stamps at 30 fps
        chain.append(f"[{i}:v]settb=AVTB,setpts=N/{FPS}/TB,format=yuv420p[v{i}]")
    for i in range(1, len(files)):
        o = f"[x{i}]" if i < len(files) - 1 else "[out]"
        chain.append(f"{prev}[v{i}]xfade=transition=fade:duration={XFADE}:offset={parts[i]['start_s']:.4f}{o}")
        prev = o
    mp4 = od / f"{name}.mp4"
    run("ffmpeg", "-v", "error", "-y", *inputs, "-i", wav48, "-filter_complex", ";".join(chain), "-map", "[out]",
        "-map", f"{len(files)}:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-r", str(FPS), "-threads", os.environ.get("FFMPEG_THREADS", "4"),
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{total:.4f}", "-movflags", "+faststart", mp4)

    stills_and_sheet(cut, parts)

    rec_p = od / c["record"]
    rec = json.loads(rec_p.read_text()) if rec_p.exists() else {}
    rec.update({
        "name": name, "edition": c["edition"], "seconds": round(total, 2), "size": [W, H], "fps": FPS,
        "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "script": "highlight_r21.py",
        "request": "https://github.com/vertical-cloud-lab/byu-vcl/pull/318 (2026-12-06, round 21, part 4)",
        "source": {"longform": f"https://www.youtube.com/watch?v={LONGFORM['id']}",
                   "longform_file": f"byu-vcl/vertical-lab-renders: {LONGFORM['file']}",
                   "method": "each shot's frames from the kept clip file round 21's long-form plays "
                             "(out/longform_provenance.md), by frame number; parts lossless, one final encode "
                             "(x264 CRF 18, slow)",
                   "map": "out/r21_highlight_map.json (r21_highlight_map.py), checked in out/r21_highlight_check.json"},
        "supersedes": SUPERSEDES[cut],
        "previous_edition": f"out/highlight/{c['prev']['edition']}/{c['record']} "
                            f"(https://www.youtube.com/watch?v={c['prev']['id']})",
        "mp4_sha256": sha256(mp4), "mp4_bytes": mp4.stat().st_size,
        "audio": {"voice": f"Kokoro v1.0 {L.VOICE}, speed {L.SPEED}", "lines": len(placed),
                  "spoken_s": round(sum(r["end"] - r["t"] for r in placed), 1), "line_rms_dbfs": L.LINE_RMS_DB,
                  "loudnorm": {"target": "I -16 LUFS, TP -1.5 dBTP, LRA 11",
                               "measured_in": {k: ln["first_pass"][k] for k in ("input_i", "input_tp", "input_lra")},
                               "out": {k: ln["second_pass"][k] for k in ("output_i", "output_tp", "output_lra",
                                                                       "normalization_type")}},
                  "srt": f"{name}.srt", "codec": "AAC 160 kb/s, 48 kHz"},
        "narration": [{k: r[k] for k in ("part", "text", "t", "end", "seconds", "verbatim")} for r in placed],
        "chapters": [{"stamp": ch["stamp"], "chapter": ch["name"], "seconds": ch["seconds"]} for ch in chaps],
        "parts": [part_record(p) for p in parts],
    })
    rec_p.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(f"{mp4}: {total:.2f} s, {mp4.stat().st_size / 1e6:.1f} MB; {len(placed)} lines; "
          f"loudnorm out {ln['second_pass']['output_i']} LUFS ({ln['second_pass']['normalization_type']})")
    for ch in chaps:
        print(f"  {ch['stamp']} {ch['name']} ({ch['seconds']} s)")


def part_record(p: dict) -> dict:
    r = {"part": p["key"], "kind": p["kind"], "start_s": round(p["start_s"], 3), "seconds": round(p["seconds"], 3)}
    for k in ("sec", "tag", "title", "arm", "caption", "chapter", "what", "say", "band_top", "band_until",
              "still_png"):
        if p.get(k) not in (None, ""):
            r[k] = p[k]
    if p.get("map"):
        r["source"] = {"file": f"byu-vcl/vertical-lab-renders: {p['kept']}", "sha256": p["sha256"], "fps": p["fps"],
                       "frames": [p["f0"], p["f1"] - 1], "still_frame": p["fs"], "clip": p["clip"],
                       "in_longform_s": p["longform_s"],
                       "in_longform_link": f"https://youtu.be/{LONGFORM['id']}?t={int(p['longform_s'][0])}",
                       "was": {"source": p["was_source"], "s": p["was"]}, "matched_by": p["matched_by"]}
    elif p["kind"] == "ext":
        r["source"] = {"file": p["kept"], "sha256": sha256(p["file"]), "fps": 30, "frames": [p["f0"], p["f1"] - 1],
                       "still_frame": p["fs"], "in_longform": "chapter 'Floor space' (1:33:15), the same file"}
    elif p["kind"] == "render":
        r["source"] = {"file": p["kept"], "sha256": sha256(p["file"]), "fps": 30, "frames": [p["f0"], p["f1"] - 1],
                       "still_frame": p["fs"], "script": "overview_speed.py (round 16's scene, 2026-11-30)"}
    elif p["kind"] == "still":
        r["source"] = {"file": p["kept"], "sha256": sha256(p["file"]),
                       "in_longform": "PR #410's verdict (1:35:25), the same card"}
    elif p["kind"] == "real":
        r["source"] = {"clips": [list(x) for x in p["clips"]], "photo": p["photo"], "badges": list(p["badges"])}
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["fetch", "bandscan", "build", "stills", "audit", "narration-check", "sheet",
                                    "keep", "upload", "youtube-record", "lines"])
    ap.add_argument("cut", nargs="?", choices=list(CUTS))
    ap.add_argument("--privacy", default="public", choices=["public", "unlisted", "private"])
    a = ap.parse_args()
    if a.cmd == "fetch":
        fetch()
    elif a.cmd == "bandscan":
        bandscan(a.cut)
    elif a.cmd == "build":
        build(a.cut)
    elif a.cmd == "stills":
        stills_and_sheet(a.cut)
    elif a.cmd == "lines":
        parts, total = timeline(a.cut)
        for ln in lines(a.cut, parts):
            print(ln)
    else:
        import highlight_r21_check as C
        getattr(C, a.cmd.replace("-", "_"))(a.cut, **({"privacy": a.privacy} if a.cmd == "upload" else {}))
