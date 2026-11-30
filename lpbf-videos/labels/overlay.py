#!/usr/bin/env python3
"""Labels for video 1, drawn as a layer over the finished frames. They are never part of the 3-D scene, so the same
layer goes over any render that keeps video 1's cameras frame for frame: the stage-1 render or the Unreal one.

    python labels/overlay.py resolve --base out/clean/video1_build.mp4
        labels/v1_labels.json + the per-shot tracks (.cache/labels/, from track_v1.py) -> labels/v1_overlay.json
    python labels/overlay.py draw --base out/clean/video1_build.mp4 --out out/clean/video1_build_labeled.mp4
        labels/v1_overlay.json over a base video, composited by ffmpeg
    python labels/overlay.py alpha --out out/clean/video1_labels.mov
        the layer alone, with alpha (ProRes 4444), for an editor
    python labels/overlay.py sheet --base ... --out sheet.jpg
        a contact sheet: one labelled frame from the middle of each label, to check them

resolve works out, for every label and every frame it is on screen, where it goes:
  when      its frames, from DAL's own step captions (the text video1_build switches off), kit label events or frame
            numbers, held for at least `min_s` so it can be read
  anchor    the 3-D bounds of the parts or meshes it names, from the track, projected with the recorded camera
  where     beside the anchor, never over it, on the side where the text-free frame is emptiest (background and floor),
            kept on one side for the whole label so it doesn't jump, and clear of the other labels on screen
The text-free render is read only to see where the frame is empty. v1_overlay.json is committed, so `draw` needs only
that file and a base video.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CACHE = Path(os.environ.get("LPBF_LABELS_CACHE", ROOT / ".cache" / "labels"))
SPEC = HERE / "v1_labels.json"
RESOLVED = HERE / "v1_overlay.json"
CHAPTERS = ("intro", "kit", "chamber", "parts", "module", "process", "tray")    # video1_build.CHAPTER_NAMES
if os.environ.get("V1_CHAPTERS"):        # a draft over some chapter clips (out/v1/<chapter>.mp4) instead of the whole
    CHAPTERS = tuple(os.environ["V1_CHAPTERS"].split(","))
FPS = 30
XFADE = 12                  # video1_build.join(): a 0.4 s cross-fade between chapters
W0, H0 = 1920, 1080         # v1_overlay.json is in pixels of this frame; draw scales to the base video
BG_BOTTOM, BG_TOP = (247, 249, 251), (223, 230, 238)    # render_low.Scene's gradient background
MW, MH = 192, 108           # the size the text-free frames are read at, to find empty space

warnings.filterwarnings("ignore", "All-NaN", RuntimeWarning)


# ================================================================================================ the tracks
class Track:
    """One chapter's track from track_v1.py, frame by frame."""

    def __init__(self, name):
        d = np.load(CACHE / f"v1_{name}.npz")
        m = json.loads((CACHE / f"v1_{name}.json").read_text())
        self.name, self.N = name, int(m["n_frames"])
        self.f0, self.cam, self.cap, self.pb, self.eb = d["frame"], d["cam"], d["cap"], d["pb"], d["eb"]
        self.end = np.append(self.f0[1:], self.N)
        self.strings, self.parts, self.keys = m["strings"], m["parts"], m["extra_keys"]
        self.events, self.zones = m["events"], m["zones"]
        self.shot = np.clip(np.searchsorted(self.f0, np.arange(self.N), side="right") - 1, 0, len(self.f0) - 1)

    def runs(self, field, text):
        """[a, b) frame runs of the shots whose caption title (field 0) or sub (field 1) contains text."""
        out = []
        for s in range(len(self.f0)):
            if text in self.strings[self.cap[s, field]]:
                a, b = int(self.f0[s]), int(self.end[s])
                if out and out[-1][1] == a:
                    out[-1][1] = b
                else:
                    out.append([a, b])
        return out

    def event(self, kind, name):
        for e in self.events:
            if e["kind"] == kind and e["name"] == name:
                return e
        return None

    def bounds(self, a):
        """(S, 6) world bounds of what an anchor names, per shot; NaN where none of it is drawn."""
        S = len(self.f0)
        boxes = []
        if "parts" in a or "group" in a:
            idx = [i for i, p in enumerate(self.parts)
                   if (("parts" in a and any(k in p["name"] for k in a["parts"]))
                       or ("group" in a and p["group"] in a["group"]))
                   and not any(x in p["name"] for x in a.get("exclude", []))]
            if not idx:
                raise SystemExit(f"{self.name}: no part matches {a}")
            boxes.append(self.pb[:, idx, :].astype(float))
        if "extra" in a:
            # a key ending in * is a prefix ("kit-*"); anything else names one mesh key exactly
            ks = [j for j, k in enumerate(self.keys)
                  if any((k.startswith(x[:-1]) if x.endswith("*") else k == x) for x in a["extra"])]
            if not ks:
                raise SystemExit(f"{self.name}: no extra mesh matches {a['extra']}")
            boxes.append(self.eb[:, ks, :].astype(float))
        if "zone" in a:
            z = next(z for z in self.zones if z["cat"] == a["zone"])
            boxes.append(np.broadcast_to(np.asarray(z["bounds"], float), (S, 1, 6)))
        if "point" in a:
            p = np.asarray(a["point"], float)
            boxes.append(np.broadcast_to(np.repeat(p, 2), (S, 1, 6)))
        B = np.concatenate(boxes, axis=1)
        return np.stack([np.nanmin(B[..., 0], 1), np.nanmax(B[..., 1], 1), np.nanmin(B[..., 2], 1),
                         np.nanmax(B[..., 3], 1), np.nanmin(B[..., 4], 1), np.nanmax(B[..., 5], 1)], 1)


def timeline(tracks):
    """Each chapter's first frame in the joined video, and the joined length."""
    off, t = {}, 0
    for k, c in enumerate(CHAPTERS):
        off[c] = t
        t += tracks[c].N - XFADE
    return off, t + XFADE


def project(cam, P, W=W0, H=H0):
    """VTK's camera (perspective, vertical view angle; or parallel) applied to points P (k, 3): pixels (k, 2), depth."""
    pos, foc, up = cam[0:3], cam[3:6], cam[6:9]
    f = foc - pos
    f = f / np.linalg.norm(f)
    r = np.cross(f, up)
    r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.asarray(P, float) - pos
    x, y, z = d @ r, d @ u, d @ f
    if cam[10] > 0.5:
        nx, ny = x / (cam[11] * W / H), y / cam[11]
    else:
        t = math.tan(math.radians(cam[9]) / 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            nx, ny = x / (z * t * W / H), y / (z * t)
    return np.stack([(nx + 1) * W / 2, (1 - ny) * H / 2], 1), z


def corners(b):
    return np.array([[b[i], b[2 + j], b[4 + k]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)


def screen_rect(cam, b, target=(0.5, 0.5, 0.5)):
    """The screen rectangle (x0, y0, x1, y1) round a world box, and the projection of the point the leader ends on
    (target: fractions of the box along x, y, z; its centre by default); None if it is not in front of the camera."""
    if not np.all(np.isfinite(b)):
        return None, None
    pts, z = project(cam, corners(b))
    if np.any(z <= 1.0):
        return None, None
    c, _ = project(cam, [[b[0] + (b[1] - b[0]) * target[0], b[2] + (b[3] - b[2]) * target[1],
                          b[4] + (b[5] - b[4]) * target[2]]])
    return (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()), c[0]


# ================================================================================================ empty space
def background(h=MH):
    t = (np.arange(h)[::-1] / max(1, h - 1))[:, None]
    return np.asarray(BG_BOTTOM, float) * (1 - t) + np.asarray(BG_TOP, float) * t


def busy_maps(base, total):
    """Where each text-free frame shows something: (total, MH, MW) bool. Background and floor count as empty. The floor
    is the light, smooth, unsaturated part of the frame; a part's faces are darker or carry edges and shading. Kept in
    .cache/labels/ for as long as the base video is the same file."""
    st = Path(base).stat()
    cache = CACHE / f"busy_{Path(base).stem}_{st.st_size}_{int(st.st_mtime)}.npz"
    if cache.exists():
        d = np.load(cache)
        if int(d["total"]) == total:
            return np.unpackbits(d["bits"], count=total * MH * MW).reshape(total, MH, MW).astype(bool)
    out = _busy_maps(base, total)
    np.savez_compressed(cache, bits=np.packbits(out.ravel()), total=total)
    return out


def _busy_maps(base, total):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(base), "-vf", f"scale={MW}:{MH}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    bg = background()
    out = np.ones((total, MH, MW), bool)
    for i in range(total):
        buf = p.stdout.read(MW * MH * 3)
        if len(buf) < MW * MH * 3:
            print(f"busy_maps: the base ends at frame {i} of {total}", file=sys.stderr)
            break
        a = np.frombuffer(buf, np.uint8).reshape(MH, MW, 3).astype(float)
        diff = np.abs(a - bg[:, None, :]).max(2)
        lum = a @ [0.299, 0.587, 0.114]
        sat = a.max(2) - a.min(2)
        gy, gx = np.gradient(lum)
        grad = np.hypot(gx, gy)
        floor = (lum > 226) & (sat < 14) & (grad < 3.0)
        out[i] = (diff > 10) & ~floor
    p.stdout.close()
    p.wait()
    return out


def path_busy(m, p, c, n=14):
    """How much of a leader from label box p to point c crosses drawn pixels (its last quarter, where it reaches the
    part, does not count)."""
    x, y = (p[0] + p[2]) / 2, (p[1] + p[3]) / 2
    dx, dy = c[0] - x, c[1] - y
    if not (np.isfinite(dx) and np.isfinite(dy)) or abs(dx) + abs(dy) < 1:
        return 0.0
    tx = ((p[2] - p[0]) / 2) / abs(dx) if abs(dx) > 1e-6 else float("inf")
    ty = ((p[3] - p[1]) / 2) / abs(dy) if abs(dy) > 1e-6 else float("inf")
    t0 = min(tx, ty, 1.0)
    ts = t0 + (0.75 - 0.75 * t0) * np.linspace(0, 1, n)
    xs = np.clip(((x + dx * ts) * MW / W0).astype(int), 0, MW - 1)
    ys = np.clip(((y + dy * ts) * MH / H0).astype(int), 0, MH - 1)
    return float(m[ys, xs].mean())


class Integral:
    """Summed-area table of one busy map, for the busy fraction under any rectangle in O(1)."""

    def __init__(self, m):
        self.s = np.pad(m.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))

    def frac(self, r):
        sx, sy = MW / W0, MH / H0
        x0, y0 = int(np.clip(math.floor(r[0] * sx), 0, MW)), int(np.clip(math.floor(r[1] * sy), 0, MH))
        x1, y1 = int(np.clip(math.ceil(r[2] * sx), 0, MW)), int(np.clip(math.ceil(r[3] * sy), 0, MH))
        if x1 <= x0 or y1 <= y0:
            return 1.0
        s = self.s
        return (s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]) / ((x1 - x0) * (y1 - y0))


# ================================================================================================ the style
class Style:
    def __init__(self, st, k=1.0):
        self.k = k
        self.font_px = st["font_px"] * k
        self.font = font(st.get("font", []), round(self.font_px))
        self.padx, self.pady, self.radius = st["pad_x"] * k, st["pad_y"] * k, st["radius"] * k
        self.fill, self.text = tuple(st["fill"]), tuple(st["text"])
        self.line, self.halo = tuple(st["line"]), tuple(st["halo"])
        self.line_w, self.dot_r = st["line_w"] * k, st["dot_r"] * k
        self.gap, self.margin = st["gap"] * k, st["margin"] * k
        self.fade = int(st["fade_frames"])

    def size(self, text):
        """The pill's width and height in pixels."""
        l, t, r, b = self.font.getbbox(text)
        asc, desc = self.font.getmetrics()
        return r - l + 2 * self.padx, asc + desc * 0.35 + 2 * self.pady


def font(names, px):
    for n in list(names) + ["/usr/share/fonts/truetype/lato/Lato-Semibold.ttf",
                            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(n).exists():
            return ImageFont.truetype(n, px)
    return ImageFont.load_default(px)


def pill_image(sty, text, ss=3):
    """One label's pill (rounded box, soft shadow, text), drawn at ss times and scaled down: RGBA, and its padding."""
    w, h = sty.size(text)
    sh = round(6 * sty.k)                                     # room for the shadow
    W, H = round(w) + 2 * sh, round(h) + 2 * sh
    big = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    shadow = Image.new("RGBA", big.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([sh * ss, (sh + 2 * sty.k) * ss, (sh + w) * ss, (sh + h + 2 * sty.k) * ss],
                                             radius=sty.radius * ss, fill=(0, 0, 0, 70))
    big = Image.alpha_composite(big, shadow.filter(ImageFilter.GaussianBlur(4 * sty.k * ss)))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([sh * ss, sh * ss, (sh + w) * ss, (sh + h) * ss], radius=sty.radius * ss, fill=sty.fill)
    f = font_for(sty, ss)
    l, t, r, b = f.getbbox(text)
    asc, desc = f.getmetrics()
    tx = (sh + sty.padx) * ss - l
    ty = (sh + sty.pady) * ss + (h - 2 * sty.pady) * ss / 2 - (asc + desc * 0.35) / 2
    d.text((tx, ty), text, font=f, fill=sty.text)
    return big.resize((W, H), Image.LANCZOS), sh


_FONTS = {}


def font_for(sty, ss):
    key = (id(sty), ss)
    if key not in _FONTS:
        _FONTS[key] = font([sty.font.path], round(sty.font_px * ss))
    return _FONTS[key]


# ================================================================================================ resolve
SIDES = {          # direction from the anchor's box to the label's centre, and a small preference
    "N": ((0, -1), 0.00), "S": ((0, 1), 0.06), "E": ((1, 0), 0.03), "W": ((-1, 0), 0.03),
    "NE": ((1, -1), 0.04), "NW": ((-1, -1), 0.04), "SE": ((1, 1), 0.08), "SW": ((-1, 1), 0.08),
}


def pill_at(side, R, w, h, gap):
    """The label's box for one side of anchor box R."""
    (dx, dy), _ = SIDES[side]
    cx = (R[0] + R[2]) / 2 if dx == 0 else (R[2] + gap + w / 2 if dx > 0 else R[0] - gap - w / 2)
    cy = (R[1] + R[3]) / 2 if dy == 0 else (R[3] + gap + h / 2 if dy > 0 else R[1] - gap - h / 2)
    if dx and dy:                                    # a corner: tuck in towards the box a little
        cx -= dx * gap * 0.5
        cy -= dy * gap * 0.5
    return [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]


def clamp(r, m, W=W0, H=H0):
    w, h = r[2] - r[0], r[3] - r[1]
    x0 = min(max(r[0], m), W - m - w)
    y0 = min(max(r[1], m), H - m - h)
    return [x0, y0, x0 + w, y0 + h]


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0.0, w) * max(0.0, h)


def smooth(rects, valid, half, seg=None):
    """Centred moving average of the rectangles over +/- half frames (valid ones only, and only within the same
    segment between camera cuts, so a cut stays a cut)."""
    out = rects.copy()
    n = len(rects)
    for i in range(n):
        if not valid[i]:
            continue
        a, b = max(0, i - half), min(n, i + half + 1)
        v = valid[a:b].copy()
        if seg is not None:
            v &= seg[a:b] == seg[i]
        out[i] = rects[a:b][v].mean(0)
    return out


def window(lab, T):
    """The label's frames [a, b) in its chapter."""
    w = lab["when"]
    if "frames" in w:
        a, b = w["frames"]
        a, b = (a if a >= 0 else T.N + a), (b if b > 0 else T.N + b)
    elif "sub" in w or "title" in w:
        field, text = (1, w["sub"]) if "sub" in w else (0, w["title"])
        runs = T.runs(field, text)
        if not runs:
            raise SystemExit(f"{lab['text']}: no caption in {T.name} contains {text!r}")
        a, b = runs[w.get("run", 0)]
        if "until_sub" in w:
            r2 = T.runs(1, w["until_sub"])
            if not r2:
                raise SystemExit(f"{lab['text']}: no caption in {T.name} contains {w['until_sub']!r}")
            b = max(r[1] for r in r2) if w.get("until_last") else next((r[1] for r in r2 if r[1] > a), r2[-1][1])
    elif "event" in w:
        e = T.event("add", w["event"])
        a = e["frame"] if e else 0
        r = T.event("remove", w["event"])
        b = r["frame"] if r else T.N
    else:
        raise SystemExit(f"{lab['text']}: no 'when'")
    if w.get("at") == "end":            # from the end of the step: a part that flies in is labelled once it has landed
        a = b - round(w.get("lead_s", 0.1) * FPS)
    a += round(w.get("start_s", 0.0) * FPS)
    b += round(w.get("end_s", 0.0) * FPS)
    if "dur_s" in w:
        b = a + round(w["dur_s"] * FPS)
    else:
        b = max(b, a + round(w.get("min_s", DEFAULTS["min_s"]) * FPS))
    if "max_s" in w:
        b = min(b, a + round(w["max_s"] * FPS))
    # nothing during the cross-fades between chapters: a label starts after its chapter has faded in and ends before
    # the next one fades in
    lo = XFADE if T.name != CHAPTERS[0] else 0
    hi = T.N - (XFADE if T.name != CHAPTERS[-1] else 0)
    return max(lo, a), min(hi, b)


DEFAULTS = dict(min_s=1.8, min_run=15, leader_below=0.3, max_speed=26.0, cut_px=80.0)


def runs_of(mask):
    """[s0, s1) runs of True in a boolean array."""
    out, s0 = [], None
    for j, v in enumerate(mask):
        if v and s0 is None:
            s0 = j
        elif not v and s0 is not None:
            out.append((s0, j))
            s0 = None
    if s0 is not None:
        out.append((s0, len(mask)))
    return out


def resolve(args):
    spec = json.loads(SPEC.read_text())
    DEFAULTS.update(spec.get("defaults", {}))
    sty = Style(spec["style"])
    tracks = {c: Track(c) for c in CHAPTERS}
    off, total = timeline(tracks)
    print(f"timeline: {total} frames ({total / FPS:.1f} s); chapters at "
          + ", ".join(f"{c} {off[c]}" for c in CHAPTERS), flush=True)
    busy = busy_maps(args.base, total) if args.base else np.zeros((total, MH, MW), bool)
    integ = {}

    def I(g):
        if g not in integ:
            integ[g] = Integral(busy[g])
        return integ[g]

    occupied = {}        # global frame -> the boxes of the labels already placed there, to keep clear of
    out = []
    for lab in spec["labels"]:
        if lab["chapter"] not in tracks:
            continue
        T = tracks[lab["chapter"]]
        a, b = window(lab, T)
        anchor = lab["anchor"]
        B = T.bounds(anchor)
        w, h = sty.size(lab["text"])
        frames = np.arange(a, b)
        R = np.full((len(frames), 4), np.nan)
        C = np.full((len(frames), 2), np.nan)
        for j, f in enumerate(frames):
            s = T.shot[f]
            r, c = screen_rect(T.cam[s], B[s], anchor.get("target", (0.5, 0.5, 0.5)))
            if r is not None:
                R[j], C[j] = r, c
        valid = np.isfinite(R[:, 0])
        # on screen: at least min_inside of the anchor's box inside the frame (any of it, by default)
        area = np.where(valid, (R[:, 2] - R[:, 0]) * (R[:, 3] - R[:, 1]), np.nan)
        cut = np.where(valid, (np.clip(R[:, 2], 0, W0) - np.clip(R[:, 0], 0, W0))
                       * (np.clip(R[:, 3], 0, H0) - np.clip(R[:, 1], 0, H0)), 0.0)
        with np.errstate(invalid="ignore", divide="ignore"):
            frac = np.where(valid, cut / np.maximum(area, 1e-9), 0.0)
        inside = valid & (cut > 0) & (frac >= float(anchor.get("min_inside", 0.0)))
        # and still enough to read: a label fades out while its part sweeps across the frame (a whip pan, a part
        # flying in) and comes back once it settles. A jump lasting a frame or two is a camera cut, not motion: the
        # label jumps with it, and nothing is smoothed across it
        ctr = np.stack([(R[:, 0] + R[:, 2]) / 2, (R[:, 1] + R[:, 3]) / 2], 1)
        step = np.zeros(len(frames))
        both = inside[1:] & inside[:-1]
        step[1:][both] = np.hypot(*(ctr[1:] - ctr[:-1])[both].T)
        fast = step > float(lab.get("max_speed", DEFAULTS["max_speed"]))
        seg = np.zeros(len(frames), int)
        for s0, s1 in runs_of(fast):
            if s1 - s0 <= 2 and step[s0:s1].max() > DEFAULTS["cut_px"]:
                fast[s0:s1] = False
                seg[s0:] += 1
        # sustained motion, judged on a few frames' average so one quick frame does not blink the label
        sm = smooth(ctr, inside & ~np.isin(np.arange(len(frames)), np.where(np.diff(seg) > 0)[0] + 1), 2, seg)
        v = np.zeros(len(frames))
        ok2 = inside[1:] & inside[:-1] & (seg[1:] == seg[:-1])
        v[1:][ok2] = np.hypot(*(sm[1:] - sm[:-1])[ok2].T)
        inside &= ~(fast & (v > float(lab.get("max_speed", DEFAULTS["max_speed"])) * 0.8))
        # runs on screen shorter than min_run frames are dropped, so nothing flickers; so is a short piece at either
        # end of a run that a camera cut cuts off (the label leaves or arrives on the cut instead)
        min_run = int(lab.get("min_run", DEFAULTS["min_run"]))
        keep = np.zeros(len(frames), bool)
        soft = np.zeros(len(frames), bool)       # where a run starts or ends without a cut: these ends fade
        for s0, s1 in runs_of(inside):
            cuts = [j for j in range(s0 + 1, s1) if seg[j] != seg[j - 1]]
            edges = [s0] + cuts + [s1]
            pieces = list(zip(edges[:-1], edges[1:]))
            while pieces and pieces[0][1] - pieces[0][0] < min_run:
                pieces.pop(0)
            while pieces and pieces[-1][1] - pieces[-1][0] < min_run:
                pieces.pop()
            if not pieces or pieces[-1][1] - pieces[0][0] < min_run:
                continue
            a0, a1 = pieces[0][0], pieces[-1][1]
            keep[a0:a1] = True
            soft[a0] = a0 == s0
            soft[a1 - 1] = soft[a1 - 1] or a1 == s1
        if not keep.any():
            print(f"  {lab['text']!r}: never on screen long enough in {lab['chapter']} {a}-{b}; skipped", flush=True)
            continue
        half = int(anchor.get("smooth", 4))
        Rs = smooth(R, keep, half, seg)
        Cs = smooth(C, keep, half, seg)
        # the box to keep clear of, clipped to the frame (a box larger than the frame cannot be avoided)
        Rc = Rs.copy()
        Rc[:, [0, 2]] = np.clip(Rc[:, [0, 2]], 0, W0)
        Rc[:, [1, 3]] = np.clip(Rc[:, [1, 3]], 0, H0)
        leader = lab.get("leader", "auto")
        if leader == "auto":
            size = np.maximum(Rc[keep, 2] - Rc[keep, 0], Rc[keep, 3] - Rc[keep, 1])
            leader = bool(np.median(size) < DEFAULTS["leader_below"] * H0)
        sides = lab.get("sides")
        pref = {sd: 0.03 * k for k, sd in enumerate(sides)} if sides else {sd: v[1] for sd, v in SIDES.items()}
        # with a leader, a label may also stand further out, where the frame is empty; without one it stays close
        gaps = [sty.gap * m for m in (1.0, 2.4, 4.0)] if leader else [sty.gap * 0.45]
        best = None
        samp = [j for j in range(0, len(frames), 2) if keep[j]]
        for side, gap in ((sd, gp) for sd in pref for gp in gaps):
            cost = pref[side] + 0.06 * gaps.index(gap)
            for j in samp:
                g = off[T.name] + frames[j]
                p = clamp(pill_at(side, Rc[j], w, h, gap), sty.margin)
                pa = w * h
                cost += (8.0 * overlap(p, Rc[j]) / pa + 2.0 * I(g).frac(p)
                         + 6.0 * sum(overlap(p, q) for q in occupied.get(g, [])) / pa
                         + (1.5 * path_busy(busy[g], p, Cs[j]) if leader else 0.0)
                         + 0.6 * math.hypot((p[0] + p[2]) / 2 - Cs[j, 0], (p[1] + p[3]) / 2 - Cs[j, 1]) / H0) / len(samp)
            if best is None or cost < best[0]:
                best = (cost, side, gap)
        side, gap = best[1], best[2]
        P = np.full((len(frames), 4), np.nan)
        for j, f in enumerate(frames):
            if not keep[j]:
                continue
            g = off[T.name] + int(f)
            p = clamp(pill_at(side, Rc[j], w, h, gap), sty.margin)
            # pushed off another label already on screen: slide away from it along y
            for q in occupied.get(g, []):
                if overlap(p, q) > 0:
                    dy = (q[3] - p[1] + 6) if (p[1] + p[3]) / 2 > (q[1] + q[3]) / 2 else -(p[3] - q[1] + 6)
                    p = clamp([p[0], p[1] + dy, p[2], p[3] + dy], sty.margin)
            P[j] = [(p[0] + p[2]) / 2, (p[1] + p[3]) / 2, Cs[j, 0], Cs[j, 1]]
        P = smooth(P, keep, 3, seg)         # the slide-aways and the clamp can step
        for j, f in enumerate(frames):
            if keep[j]:
                x, y = P[j, 0], P[j, 1]
                occupied.setdefault(off[T.name] + int(f), []).append([x - w / 2, y - h / 2, x + w / 2, y + h / 2])
        fade = sty.fade
        alpha = np.zeros(len(frames))
        for s0, s1 in runs_of(keep):
            j = np.arange(s0, s1)
            fin = (j - s0 + 1) / fade if soft[s0] else np.ones(len(j))
            fout = (s1 - j) / fade if soft[s1 - 1] else np.ones(len(j))
            alpha[s0:s1] = np.minimum(1.0, np.minimum(fin, fout))
        track = [[int(off[T.name] + f)] + ([round(float(v), 1) for v in P[j]] + [round(float(alpha[j]), 3)] if keep[j] else [])
                 for j, f in enumerate(frames)]
        out.append(dict(id=lab.get("id", lab["text"]), text=lab["text"], chapter=lab["chapter"],
                        start=int(off[T.name] + a), end=int(off[T.name] + b), side=side,
                        leader=bool(leader), track=track))
        on = keep.sum() / FPS
        print(f"  {lab['text']!r:34} {lab['chapter']:8} {(off[T.name] + a) / FPS:6.1f}-{(off[T.name] + b) / FPS:6.1f} s "
              f"on {on:4.1f} s  side {side:2} {'leader' if leader else '      '} cost {best[0]:.2f}", flush=True)
    res = dict(video="video1_build", fps=FPS, frames=int(total), size=[W0, H0], chapters={c: int(off[c]) for c in CHAPTERS},
               style=spec["style"], labels=out)
    RESOLVED.write_text(json.dumps(res, separators=(",", ":")) + "\n")
    print(f"{RESOLVED}: {len(out)} labels", flush=True)


# ================================================================================================ draw
class Layer:
    """Draws the resolved labels frame by frame, at the base video's size."""

    def __init__(self, res, W, H):
        self.W, self.H, self.k = W, H, H / res["size"][1]
        self.sx, self.sy = W / res["size"][0], H / res["size"][1]
        self.sty = Style(res["style"], self.k)
        self.labels = res["labels"]
        self.pills = {}
        self.by_frame = {}
        for li, lab in enumerate(self.labels):
            for row in lab["track"]:
                if len(row) > 1:
                    self.by_frame.setdefault(row[0], []).append((li, row))
            self.pills[li] = pill_image(self.sty, lab["text"])
        self.empty = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def frame(self, g):
        items = self.by_frame.get(g)
        if not items:
            return None
        img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        for li, row in items:
            lab = self.labels[li]
            al = row[5]
            if al <= 0:
                continue
            x, y, ax, ay = row[1] * self.sx, row[2] * self.sy, row[3] * self.sx, row[4] * self.sy
            pill, sh = self.pills[li]
            pw, ph = pill.size[0] - 2 * sh, pill.size[1] - 2 * sh
            if lab["leader"]:
                self.leader(img, (x, y, pw, ph), (ax, ay), al)
            p = pill
            if al < 1:
                p = pill.copy()
                p.putalpha(p.getchannel("A").point(lambda v: int(v * al)))
            img.alpha_composite(p, (int(round(x - pw / 2 - sh)), int(round(y - ph / 2 - sh))))
        return img

    def leader(self, img, box, a, al, ss=4):
        """A thin line from the label's edge to the anchor, ending in a dot, anti-aliased (drawn at ss times)."""
        x, y, pw, ph = box
        ax, ay = a
        dx, dy = ax - x, ay - y
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return
        # where the line leaves the label's box
        tx = (pw / 2) / abs(dx) if abs(dx) > 1e-6 else float("inf")
        ty = (ph / 2) / abs(dy) if abs(dy) > 1e-6 else float("inf")
        t0 = min(tx, ty)
        if t0 >= 1.0 - (self.sty.dot_r * 2) / math.hypot(dx, dy):
            return                                     # the anchor is at or inside the label's edge: no line
        sx, sy = x + dx * t0, y + dy * t0
        r = self.sty.dot_r
        pad = r + 3 * self.k
        x0, y0 = int(math.floor(min(sx, ax) - pad)), int(math.floor(min(sy, ay) - pad))
        x1, y1 = int(math.ceil(max(sx, ax) + pad)), int(math.ceil(max(sy, ay) + pad))
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(self.W, x1), min(self.H, y1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        big = Image.new("RGBA", ((x1 - x0) * ss, (y1 - y0) * ss), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        P = [((sx - x0) * ss, (sy - y0) * ss), ((ax - x0) * ss, (ay - y0) * ss)]
        hw = self.sty.line_w + 2.2 * self.k
        d.line(P, fill=self.sty.halo, width=max(1, round(hw * ss)))
        d.ellipse([P[1][0] - (r + 1.6 * self.k) * ss, P[1][1] - (r + 1.6 * self.k) * ss,
                   P[1][0] + (r + 1.6 * self.k) * ss, P[1][1] + (r + 1.6 * self.k) * ss], fill=self.sty.halo)
        d.line(P, fill=self.sty.line, width=max(1, round(self.sty.line_w * ss)))
        d.ellipse([P[1][0] - r * ss, P[1][1] - r * ss, P[1][0] + r * ss, P[1][1] + r * ss], fill=self.sty.line)
        patch = big.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        if al < 1:
            patch.putalpha(patch.getchannel("A").point(lambda v: int(v * al)))
        img.alpha_composite(patch, (x0, y0))


def probe(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    import re
    m = re.search(r"Video: .*?, (\d{2,5})x(\d{2,5})", out)
    return int(m.group(1)), int(m.group(2))


def count_frames(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    import re
    m = re.findall(r"frame=\s*(\d+)", out)
    return int(m[-1]) if m else None


def draw(args):
    res = json.loads(RESOLVED.read_text())
    W, H = probe(args.base) if args.base else (W0, H0)
    layer = Layer(res, W, H)
    total = res["frames"]
    if args.base:
        n = count_frames(args.base)
        if n != total:
            # the layer is timed frame for frame: a base of another length (chapters not joined with video1_build's
            # 0.4 s cross-fades, another frame rate) puts every label in the wrong place
            print(f"WARNING: {args.base} has {n} frames; the layer is for video 1 joined as video1_build.join() "
                  f"does it ({total} frames at {FPS} fps)", file=sys.stderr)
    if args.alpha:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(args.out)]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(args.base), "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[v]", "-map", "[v]",
               "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf), "-r", str(FPS),
               "-movflags", "+faststart", str(args.out)]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    empty = layer.empty.tobytes()
    for g in range(total):
        img = layer.frame(g)
        p.stdin.write(empty if img is None else img.tobytes())
        if g % 600 == 0:
            print(f"  frame {g} / {total}", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print(f"{args.out}: {total} frames", flush=True)


def sheet(args):
    """One frame from the middle of each label, base plus layer, in a grid, to check placement and legibility."""
    res = json.loads(RESOLVED.read_text())
    W, H = probe(args.base)
    layer = Layer(res, W, H)
    picks = ([int(v) for v in args.at.split(",")] if args.at
             else [(lab["start"] + lab["end"]) // 2 for lab in res["labels"]])
    tw = 640
    th = round(tw * H / W)
    cols = 4
    rows = math.ceil(len(picks) / cols)
    out = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    # one pass over the base: the picked frames come out in order
    order = sorted(set(picks))
    sel = "+".join(f"eq(n\\,{g})" for g in order)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(args.base), "-vf", f"select='{sel}'", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    frames = {}
    for g in order:
        raw = p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        frames[g] = raw
    p.stdout.close()
    p.wait()
    for k, g in enumerate(picks):
        if g not in frames:
            continue
        base = Image.frombytes("RGB", (W, H), frames[g]).convert("RGBA")
        lay = layer.frame(g)
        if lay is not None:
            base.alpha_composite(lay)
        out.paste(base.convert("RGB").resize((tw, th), Image.LANCZOS), ((k % cols) * tw, (k // cols) * th))
    out.save(args.out, quality=88)
    print(f"{args.out}: {len(picks)} frames", flush=True)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("resolve", "draw", "alpha", "sheet"))
    ap.add_argument("--base", default="", help="the text-free video 1 (any render with its cameras)")
    ap.add_argument("--out", default="")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--at", default="", help="sheet: these frames (comma-separated) instead of each label's middle")
    args = ap.parse_args(argv)
    args.alpha = args.what == "alpha"
    if args.what == "resolve":
        resolve(args)
    elif args.what in ("draw", "alpha"):
        draw(args)
    else:
        sheet(args)


if __name__ == "__main__":
    main(sys.argv[1:])
