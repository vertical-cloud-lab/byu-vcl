"""The floor-space segment without its explainer text (Sterling, PR 406, 2026-11-30): the preview's 3-D renders and
plans (floorspace_cut.py), with no titles, captions, panels, numbers, areas, percentages, tables, axis labels, legends
or end card. The only text left is a large label naming each layout: the lab on screen in the 3-D part (and the
conventional lab's footprint once the vertical floor is down), and each plan and each row in the side-by-side.

What carried the comparison in numbers is carried by shapes: the plans at one scale, as before, and under each plan a
bar as long as its area (one scale for all six), grey for its whole floor and, from f9, blue for the floor machines'
block (the same in the vertical lab and both layouts for robots) and tan for the rest. A green outline picks out the
plan the narration is on. Emerald Cloud Lab's beat (f10) was text alone, so it is cut: the segment ends 2.5 s after
f9. The 3-D part is the preview's, frame for frame.

Two cuts of one picture: narrated (the preview's lines f1-f9, levelled as before) and silent (a silent track).

    cd vertical-lab
    python -m twin.video.floorspace_textfree stills 3 33 60 76 90 98 106 116      # -> /tmp/fstf/
    python -m twin.video.floorspace_textfree final    # out/floorspace/floorspace_textfree{,_silent}.mp4 (needs
                                                      # /tmp/fs3d/lab3d.mp4, floorspace3d.py's renders)
    python -m twin.video.floorspace_textfree mux      # the two cuts again from /tmp/fstf/video.mp4 (picture copied)
    python -m twin.video.floorspace_textfree mux out/floorspace/floorspace_textfree_silent.mp4   # the narrated cut
                                                      # from the committed silent one
    python -m twin.video.floorspace_textfree sheet    # out/floorspace/sheet_textfree.png
    python -m twin.video.floorspace_textfree meta COMMIT [NARRATED_VIDEO_ID]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import floorspace_cut as FC
from . import floorspace_story as FSS
from . import style as ST

OUTD = FC.OUTD
PH = FSS.PH
FPS = FC.FPS
TMP = Path("/tmp/fstf")
NARRATED = "floorspace_textfree.mp4"
SILENT = "floorspace_textfree_silent.mp4"

# the only words on screen
STAGE = {"conv": "Conventional lab", "flat": "Automated, same floor plan", "vert": "Vertical lab"}
FOOTPRINT = "Conventional lab"                     # the old footprint, once the vertical floor is down
ROWS = ("Same equipment", "Same capacity")
PLAN = {"conventional": ("Conventional lab",), "flat": ("Automated,", "same floor plan"),
        "robots": ("Automated,", "laid out for robots"), "vertical": ("Vertical lab",),
        "capacity": ("Shuttle trays, laid out flat",), "vertical2": ("Vertical lab",)}
WORDS = frozenset([*STAGE.values(), FOOTPRINT, *ROWS, *(s for v in PLAN.values() for s in v)])

# sizes (px at 1920 x 1080): read on a phone, a 1080p frame is about 0.07 mm a pixel
F_STAGE, F_ROW, F_PLAN = 56, 52, 44
DARK = FC.DARK
GREEN = (10, 140, 35)
BAR_K = 1.0                                        # px per m2, every bar
BAR_H = 30
GREY = (128, 132, 138)                             # a bar's whole floor
BLUE = FC.COL["machine"]                           # the floor machines' block (the plans' floor-machine blue)
TAN = FC.BAR["benches, shelves and Shuttles"]      # the rest: benchtop positions, Shuttles, their aisles
# the side-by-side, top to bottom
Y = dict(row1=92, lab1=(170, 222), plan1=282, row2=604, lab2=(684,), plan2=744)


class CutTF(FC.Cut):
    """The preview's Cut with the text taken out. Cut.T and Cut.lines are this cut's."""

    def __init__(self):
        super().__init__()
        f9 = next(ln for ln in self.lines if ln["id"] == "f9")
        self.T = round(f9["t1"] + 2.5, 1)
        self.lines = [ln for ln in self.lines if ln["t1"] <= self.T]
        self.cut_lines = ["f10"]

    # ------------------------------------------------------------------------------------------------ 3-D overlays
    def overlay(self, base: np.ndarray, t: float) -> np.ndarray:
        img = Image.fromarray(base).convert("RGBA")
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # the layout on screen, top left: each label out, then the next in, at a phase change
        spans = (("conv", -1.0, PH["flat"]), ("flat", PH["flat"], PH["vert"]), ("vert", PH["vert"], 1e9))
        f = ST.font(F_STAGE, bold=True)
        for ph, t0, t1 in spans:
            a = min(1.0 if t0 < 0 else ST.ramp(t, t0, t0 + 0.5), 1.0 - ST.ramp(t, t1 - 0.5, t1))
            if a <= 0:
                continue
            s = STAGE[ph]
            w = d.textlength(s, font=f)
            x0, y0 = ST.px(36), ST.px(30)
            self.panel(d, (x0, y0, x0 + w + ST.px(52), y0 + ST.px(F_STAGE + 34)), a)
            self.text(d, (x0 + ST.px(26), y0 + ST.px(17 + F_STAGE / 2)), s, f, a=a, anchor="lm")
        # the conventional lab's footprint, named, once the vertical floor is down: in the old floor's strip south of
        # the vertical lab, in the middle of the part of it on screen (the camera closes in, so it slides off)
        a_fp = ST.window(t, PH["vert"] + 19.0, PH["plans"] + 0.2, 0.6)
        if a_fp > 0:
            cam = self.S.camera(t)
            cx0, cy0, cx1, cy1 = self.S.conv.envelope
            vx0, vy0, vx1, vy1 = self.S.vert.envelope
            xc = (vx0 + vx1) / 2
            q_top, q_bot = FSS.project(cam, [(xc, vy0, 0.0), (xc, cy0, 0.0)])
            fr = ST.font(F_PLAN, bold=True)
            w = d.textlength(FOOTPRINT, font=fr)
            hh = ST.px(F_PLAN + 22)
            y_bot = min(q_bot[1], ST.px(1080 - 8))
            if y_bot - q_top[1] >= hh + ST.px(12):
                qx, qy = (q_top[0] + q_bot[0]) / 2, (q_top[1] + y_bot) / 2
                bx = (qx - w / 2 - ST.px(18), qy - hh / 2, qx + w / 2 + ST.px(18), qy + hh / 2)
                d.rounded_rectangle(bx, ST.px(10), fill=(120, 70, 56, int(230 * a_fp)))
                self.text(d, (qx, qy), FOOTPRINT, fr, a=a_fp, anchor="mm")
        img.alpha_composite(lay)
        return np.asarray(img.convert("RGB"))

    # ------------------------------------------------------------------------------------------------ the plans
    def geometry(self):
        """The preview's scale (the first row sets it), the plans placed for big labels and a bar under each.
        -> (k px/mm, {name: (x, y)}, {name: width px}, the bars' y in each row)."""
        k, _, hA, hB = self.plans_geometry()
        env = {n: l.envelope for n, l in self.lays.items()}
        wid = {n: (e[2] - e[0]) * k for n, e in env.items()}
        wid["vertical2"] = wid["vertical"]
        gap = 1800.0 * k
        pos, x = {}, 46.0
        for n in FC.ROW_A:
            pos[n] = (x, float(Y["plan1"]))
            x += wid[n] + gap
        pos["capacity"] = (46.0, float(Y["plan2"]))
        pos["vertical2"] = (46.0 + wid["capacity"] + gap, float(Y["plan2"]))
        bars = (Y["plan1"] + hA + 18, Y["plan2"] + hB + 18)
        return k, pos, wid, bars

    def bar_parts(self) -> dict:
        """Each plan's bar: its whole floor (m2) and, where a layout has one, the floor machines' block (m2)."""
        mb = self.cap["machine_block"]["area_m2"]
        r, sc = self.rows, self.cap["same_capacity"]
        return {"conventional": (r["conventional"]["area_m2"], None), "flat": (r["flat"]["area_m2"], None),
                "robots": (r["robots"]["area_m2"], mb), "vertical": (r["vertical"]["area_m2"], mb),
                "capacity": (sc["flat"]["area_m2"], mb), "vertical2": (sc["vertical"]["area_m2"], mb)}

    def beats(self) -> dict:
        """When each shape comes in (s), from the lines' own times."""
        f8, f11, f9 = (self.t0(x) for x in ("f8", "f11", "f9"))
        f11b = f11 + 7.6                                   # "And by capacity, ..." (the preview's second row)
        settle = PH["plans"] + 6.6                         # the four plans are in
        return dict(f8=f8, f11=f11, f11b=f11b, f9=f9, bars1=max(f8 + 0.8, settle - 0.4), rowB=f11b - 1.2,
                    bars2=f11b + 0.6, split=f9 + 0.5)

    def _label(self, d, x, y_lines, lines, size, a, fill=DARK):
        """Lines bottom-aligned to the band y_lines gives (one line sits on the band's last line)."""
        f = ST.font(size, bold=True)
        for s, y in zip(lines, y_lines[len(y_lines) - len(lines):]):
            self.text(d, (x, y), s, f, fill=fill, a=a)

    def plans(self, t: float) -> np.ndarray:
        img = Image.new("RGBA", (1920, 1080), (*FC.PLAN_BG, 255))
        k1, pos, wid, ybar = self.geometry()
        b = self.beats()
        u = ST.ramp(t, PH["plans"] + 2.6, PH["plans"] + 5.4)
        # the vertical lab: from the top view's scale and place to its slot in the first row
        kv = self.k_top + (k1 - self.k_top) * u
        ox = self.o_top[0] + (pos["vertical"][0] - self.o_top[0]) * u
        oy = self.o_top[1] + (pos["vertical"][1] - self.o_top[1]) * u
        img.alpha_composite(self.plan_layer("vertical", kv), (int(round(ox)), int(round(oy))))
        for i, n in enumerate(("conventional", "flat", "robots")):
            self._fade_in(img, n, k1, pos[n], ST.ramp(t, PH["plans"] + 3.8 + 0.4 * i, PH["plans"] + 5.6 + 0.4 * i))
        aB = ST.ramp(t, b["rowB"], b["f11b"])
        self._fade_in(img, "capacity", k1, pos["capacity"], aB)
        self._fade_in(img, "vertical", k1, pos["vertical2"], aB)
        d = ImageDraw.Draw(img)
        # the labels: the rows' and each plan's
        a1 = ST.ramp(t, PH["plans"] + 5.2, PH["plans"] + 6.2)
        if a1 > 0:
            self.text(d, (46, Y["row1"]), ROWS[0], ST.font(F_ROW, bold=True), fill=DARK, a=a1)
            for n in FC.ROW_A:
                self._label(d, pos[n][0], Y["lab1"], PLAN[n], F_PLAN, a1)
        if aB > 0:
            self.text(d, (46, Y["row2"]), ROWS[1], ST.font(F_ROW, bold=True), fill=DARK, a=aB)
            for n in ("capacity", "vertical2"):
                self._label(d, pos[n][0], Y["lab2"], PLAN[n], F_PLAN, aB)
        # the bars: each plan's floor at one scale; from f9, the floor machines' block apart
        parts = self.bar_parts()
        split = ST.ramp(t, b["split"], b["split"] + 1.4)
        for row, names, t_in in ((0, FC.ROW_A, b["bars1"]), (1, ("capacity", "vertical2"), b["bars2"])):
            for i, n in enumerate(names):
                g = ST.ramp(t, t_in + 0.15 * i, t_in + 0.15 * i + 1.2)
                if g <= 0:
                    continue
                whole, mb = parts[n]
                x0, y0 = pos[n][0], ybar[row]
                w = whole * BAR_K * g
                d.rectangle((x0, y0, x0 + w, y0 + BAR_H), fill=(*GREY, 255))
                if mb is not None and split > 0 and g >= 1:
                    wm = mb * BAR_K
                    d.rectangle((x0, y0, x0 + wm, y0 + BAR_H), fill=(*BLUE, int(255 * split)))
                    d.rectangle((x0 + wm, y0, x0 + w, y0 + BAR_H), fill=(*TAN, int(255 * split)))
        # the plan the narration is on: the vertical lab (f8), the layout for robots (f11), the vertical lab by
        # capacity (f11's second sentence)
        hi = (("vertical", 0, ST.window(t, b["bars1"] + 0.6, b["f11"], 0.5)),
              ("robots", 0, ST.window(t, b["f11"] + 0.3, b["rowB"], 0.5)),
              ("vertical2", 1, ST.window(t, b["bars2"] + 0.8, b["f9"], 0.5)))
        for n, row, a in hi:
            if a <= 0:
                continue
            x0, y0 = pos[n]
            d.rounded_rectangle((x0 - 12, y0 - 12, x0 + wid[n] + 12, ybar[row] + BAR_H + 12), 14,
                                outline=(*GREEN, int(255 * a)), width=5)
        return np.asarray(img.convert("RGB"))


# ============================================================================================ build
def _encode(cut: CutTF, vid: Path):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                            "-framerate", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf",
                            "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(vid)], stdin=subprocess.PIPE)
    src = FC.frames_3d()
    cur, cur_i = None, -1
    n = int(round(cut.T * FPS))
    t0 = time.time()
    for i in range(n):
        t = i / FPS
        base = None
        if t < FSS.T3D_END:
            want = int(t * 15 + 1e-6)
            while cur_i < want:
                try:
                    cur = next(src)
                    cur_i += 1
                except StopIteration:
                    break
            base = cur
        enc.stdin.write(np.ascontiguousarray(cut.frame(t, base)).tobytes())
        if (i + 1) % 300 == 0:
            print(f"cut: {i + 1}/{n} frames, {time.time() - t0:.0f} s", flush=True)
    enc.stdin.close()
    enc.wait()
    return n


def final():
    cut = CutTF()
    TMP.mkdir(parents=True, exist_ok=True)
    vid = TMP / "video.mp4"
    n = _encode(cut, vid)
    mux(cut, vid, n)


def mux(cut: CutTF | None = None, vid: Path = TMP / "video.mp4", n: int | None = None, outd: Path = OUTD):
    """The two cuts from one encoded picture, copied: narrated and silent; their subtitles and record. vid can be the
    committed silent cut, whose picture is the narrated cut's: `mux out/floorspace/floorspace_textfree_silent.mp4`
    rebuilds the narrated cut from git alone (and leaves the silent one as it is)."""
    cut = cut or CutTF()
    vid = Path(vid)
    n = n or int(round(cut.T * FPS))
    TMP.mkdir(parents=True, exist_ok=True)
    outd.mkdir(parents=True, exist_ok=True)
    wav = FC.audio(cut, TMP / "narration.wav")
    out = outd / NARRATED
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)
    # the silent cut: the same picture and a silent track of the same length, for a narrator's own voice
    out2 = outd / SILENT
    if vid.resolve() != out2.resolve():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-f", "lavfi", "-i",
                        "anullsrc=channel_layout=stereo:sample_rate=48000", "-map", "0:v:0", "-map", "1:a:0", "-c:v",
                        "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out2)],
                       check=True)
    FC.srt(cut, outd / "floorspace_textfree.srt")
    rec = dict(files=dict(narrated=out.name, silent=out2.name), seconds=cut.T, frames=n, fps=FPS, size=[1920, 1080],
               render_fps_3d=15, built_from="the preview's code (floorspace_cut.Cut) with floorspace_textfree.CutTF's "
                                            "overlays and plans",
               words_on_screen=sorted(WORDS),
               cut=dict(lines=cut.cut_lines, from_s=round(cut.T, 1), to_s=PH["end"],
                        why="Emerald Cloud Lab's beat (f10) was a text panel alone"),
               bars=dict(px_per_m2=BAR_K, parts={name: dict(whole_m2=w, machine_block_m2=m)
                                                  for name, (w, m) in cut.bar_parts().items()}),
               beats={k: round(v, 2) for k, v in cut.beats().items()},
               lines=[dict(id=ln["id"], t0=round(ln["t0"], 2), t1=round(ln["t1"], 2), text=ln["text"])
                      for ln in cut.lines], phases=PH)
    (outd / "floorspace_textfree.json").write_text(json.dumps(rec, indent=1) + "\n")
    print("wrote", out, out2, flush=True)


def stills(ts):
    """Moments of the cut on a 3-D base: the render at that time if floorspace3d's renders are there (the joined
    lab3d.mp4, or its test stills), else grey."""
    cut = CutTF()
    TMP.mkdir(parents=True, exist_ok=True)
    want = {int(t * 15 + 1e-6): t for t in ts if t < FSS.T3D_END}
    got = {}
    if want and FC.F3D.exists():
        for i, fr in enumerate(FC.frames_3d()):
            if i in want:
                got[want[i]] = fr.copy()
            if i > max(want):
                break
    for t in ts:
        base = got.get(t)
        png = FC.F3D.parent / f"test_{t:05.1f}.png"
        if base is None and png.exists():
            base = np.asarray(Image.open(png).convert("RGB"))
        if base is None and t < PH["plans"]:
            base = np.full((1080, 1920, 3), 200, np.uint8)
        Image.fromarray(cut.frame(t, base)).save(TMP / f"still_{t:05.1f}.png")
        print("still", t, flush=True)


SHEET_T = (2.0, 24.0, 40.0, 53.0, 61.0, 68.0, 76.0, 84.0, 88.0, 92.0, 98.0, 105.0, 110.0, 116.0, 122.0, 129.0)


def sheet():
    """Sixteen moments of the text-free cut in a 4 x 4 grid, each with its time (the sheet's, not the video's)."""
    out = OUTD / SILENT
    tiles = []
    for t in SHEET_T:
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1", "-f",
                            "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (1920, 1080), b[:1920 * 1080 * 3]).resize((480, 270), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        s = f"{int(t // 60)}:{t % 60:04.1f}"
        d.rectangle((0, 248, 70, 270), fill=(0, 0, 0))
        d.text((6, 251), s, fill=(255, 255, 255), font=ST.font(15))
        tiles.append(im)
    sh = Image.new("RGB", (1920, 1080), (0, 0, 0))
    for i, im in enumerate(tiles):
        sh.paste(im, ((i % 4) * 480, (i // 4) * 270))
    sh.save(OUTD / "sheet_textfree.png")
    print("wrote", OUTD / "sheet_textfree.png")


def latest_preview() -> str:
    """The newest upload of the preview with the numbers on screen (out/youtube.json)."""
    rec = json.loads((OUTD.parent / "youtube.json").read_text())["videos"]["floorspace/floorspace_preview.mp4"]
    return max(rec, key=lambda v: v["uploaded"])["id"]


def meta(commit: str, narrated_id: str | None = None):
    """Both cuts' YouTube metadata; the silent one links the narrated one once it is up (narrated_id), and both link
    the newest preview with the numbers on screen."""
    cut = CutTF()
    c, r, v = (cut.rows[n] for n in ("conventional", "robots", "vertical"))
    cp = cut.cap
    fl, vv, pc = cp["same_capacity"]["flat"], cp["same_capacity"]["vertical"], cp["percent"]
    body = f"""The same equipment (today's 43 instruments) laid out four ways: a conventional lab, the same floor plan automated, automated and laid out for robots, and the vertical lab. Then the same capacity (the two Shuttles' 45 trays) laid out flat beside the vertical lab. Each bar under a plan is that layout's floor area, all at one scale; blue is the floor machines' block, the same in the vertical lab and both layouts for robots. Design layouts, not built labs.

The figures behind it (not on screen): {c['area_sqft']:,} sq ft for the conventional lab, {r['area_sqft']:,} laid out for robots and {v['area_sqft']:,} for the vertical lab, which needs {pc['vertical_vs_conventional']} % less floor than the conventional lab and {pc['vertical_vs_robots']} % less than the layout for robots. For the same capacity, {fl['area_sqft']:,} sq ft laid out flat against the vertical lab's {vv['area_sqft']:,}: {pc['vertical_vs_flat_capacity']} % less, {vv['positions_per_1000_sqft']:.1f} against {fl['positions_per_1000_sqft']:.1f} tray positions per 1,000 sq ft.

The areas include the safety rules' floor (PR 318's safety docs, 2026-12-01): 36 in of working space in front of each Shuttle's disconnect, and 2.0 m aisles where robots and people share them. Before them the vertical lab needed {cut.js['before_safety']['percent']['vertical_vs_conventional']} % less than the conventional lab.

The version with the numbers on screen: https://www.youtube.com/watch?v={latest_preview()}

Code and notes: https://github.com/vertical-cloud-lab/byu-vcl/tree/{commit}/vertical-lab (twin/video/floorspace_textfree.py, notes/twin_floorspace.md)."""
    tags = ["vertical lab", "self-driving lab", "lab automation", "floor space", "Kardex", "MiR250"]
    for fn, title, extra in (
            ("youtube_meta_textfree.json", "Floor space: four labs, the same equipment and the same capacity "
                                           "(labels only, narrated)",
             "Narration: Kokoro v1.0 (open weights), voice af_heart. "),
            ("youtube_meta_textfree_silent.json", "Floor space: four labs, the same equipment and the same capacity "
                                                  "(labels only, silent)",
             "Silent, for a narrator's own voice: the same picture as the narrated cut" +
             (f" (https://www.youtube.com/watch?v={narrated_id}). " if narrated_id else ". "))):
        desc = (f"A preview segment for review (unlisted), with no on-screen text but the layouts' names. {extra}" + body)
        js = dict(title=title, description=desc, tags=tags, categoryId="28", privacy="unlisted", commit=commit)
        (OUTD / fn).write_text(json.dumps(js, indent=1) + "\n")
        print("wrote", OUTD / fn)


if __name__ == "__main__":
    cmd = sys.argv[1] if sys.argv[1:] else "final"
    if cmd == "final":
        final()
    elif cmd == "mux":
        mux(vid=Path(sys.argv[2]) if sys.argv[2:] else TMP / "video.mp4")
    elif cmd == "stills":
        stills([float(v) for v in sys.argv[2:]])
    elif cmd == "sheet":
        sheet()
    elif cmd == "meta":
        meta(sys.argv[2] if sys.argv[2:] else "HEAD", sys.argv[3] if sys.argv[3:] else None)
    else:
        raise SystemExit(__doc__)
