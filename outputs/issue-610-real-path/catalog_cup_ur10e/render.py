"""Render, encode and upload the redone clip from redo.py's plan (out/plan.npz) and checks (out/checks.json).

    xvfb-run -a python redo.py render [a:b]    # PNG frames, 1280 x 720 -> $REDO_FRAMES (/tmp/redo_frames)
    python redo.py encode                      # out/catalog_cup_ur10e_real.mp4 and out/contact_sheet.png
    python redo.py upload                      # unlisted; writes out/youtube.json

Everything drawn moves as the plan says: the arm's links and the gripper's parts from the plan's joint angles and
gripper opening, the pot with the gripper while it is held. The planned path of the pads' center is drawn in the
scene (orange: done; pale: still to come). A body in a collision the checks found is drawn red, with a banner.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np

import redo as Rd

W, H = 1280, 720
OUT = Rd.OUT
NAME = "catalog_cup_ur10e_real"
DIR_CONE = np.array([0.62, -0.70, 0.36])
DIR_STAND = np.array([-0.45, -0.80, 0.40])
RED = (0.86, 0.12, 0.10)
WIDE = ((1450.0, -3350.0, 1650.0), (-540.0, -540.0, 40.0))     # DAL's whole-cell camera (storyboard_v.WIDE)
IW, IH = 400, 225


def _font(size, bold=False):
    import matplotlib
    from PIL import ImageFont
    d = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"
    return ImageFont.truetype(str(d / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def load():
    z = np.load(OUT / "plan.npz")
    chk = json.loads((OUT / "checks.json").read_text())
    hits = {}                                   # frame -> {body names to draw red}
    banners = {}                                # frame -> text
    for p in chk["problems"]:
        m = re.search(r"frames (\d+)-(\d+)", p["where"])
        m2 = re.match(r"(\S+) touches (.+)$", p["what"])
        if p["kind"].endswith("collision") and m and m2:
            a, b = m2.group(1), m2.group(2)
            for i in range(int(m.group(1)), int(m.group(2)) + 1):
                hits.setdefault(i, set()).update({a, b})
                banners[i] = f"COLLISION found by the check: {pretty(a)} touches the {b}"
    return z, chk, hits, banners


def pretty(body):
    return {"g_right_inner_knuckle": "2F-85's right inner knuckle", "g_left_inner_knuckle": "2F-85's left inner knuckle"
            }.get(body, body.replace("g_", "2F-85 ").replace("_", " "))


def cameras(tcp, n):
    """Per frame (pos, focal): the focus follows the pads' center, smoothed over 2.2 s; the view turns from the
    cone's side to the stand's as the focus moves left (DAL's two close-up directions)."""
    k = int(2.2 * Rd.FPS)
    pad = np.vstack([np.repeat(tcp[:1], k, 0), tcp, np.repeat(tcp[-1:], k, 0)])
    ker = np.hanning(2 * k + 1)
    ker /= ker.sum()
    foc = np.column_stack([np.convolve(pad[:, j], ker, mode="valid") for j in range(3)])[:n]
    out = []
    for f in foc:
        t = min(max(float(f[0]) / -1200.0, 0.0), 1.0)
        t = t * t * (3 - 2 * t)
        d = DIR_CONE * (1 - t) + DIR_STAND * t
        d /= np.linalg.norm(d)
        f2 = f + np.array([0.0, 0.0, 120.0])
        out.append((f2 + d * 1800.0, f2))
    return out


class Scene:
    def __init__(self, size=(W, H)):
        import pyvista as pv
        ua, S, SB, CU = Rd.mods()
        self.pv = pv
        c = Rd.cell(S)
        self.R = Rd.Robot(ua, c["base"])
        self.pl = pv.Plotter(off_screen=True, window_size=size)
        self.pl.set_background("white")
        self.pl.enable_anti_aliasing("fxaa")
        self.static = {}
        for n, m, col, op, approx in Rd.static_scene(S, SB):
            self.static[n] = (self.pl.add_mesh(m, color=col, opacity=op, smooth_shading=True), col)
        self.body = {}
        for k, items in self.R.meshes().items():
            self.body[k] = [(self.pl.add_mesh(m, color=col, smooth_shading=True, specular=spec), col)
                            for m, col, spec in items]
        self.pot = [self.pl.add_mesh(m, color=col, smooth_shading=True, specular=0.35)
                    for _, m, col in Rd.pot_meshes(S)]
        self.pl.add_light(pv.Light(position=(-500, -3000, 2500), focal_point=(-500, -600, 0), intensity=0.35))

    def frame(self, z, i, cam, hits, tcp, angle=30.0):
        pv = self.pv
        q, gap = z["q"][i], float(z["gap"][i])
        P = self.R.poses(q, gap)
        red = hits.get(i, set())
        for k, acts in self.body.items():
            for a, col in acts:
                a.user_matrix = P[k]
                a.prop.color = RED if k in red else col
        for n, (a, col) in self.static.items():
            a.prop.color = RED if n in red else col
        T = z["pot"][i]
        for a in self.pot:
            if np.isnan(T).any():
                a.SetVisibility(False)
            else:
                a.SetVisibility(True)
                a.user_matrix = T
        kw = dict(render=False, render_lines_as_tubes=True)
        if i > 0:
            self.pl.add_mesh(pv.lines_from_points(tcp[:i + 1]), color=(0.93, 0.45, 0.05), line_width=5,
                             name="done", **kw)
        self.pl.add_mesh(pv.lines_from_points(tcp[i:] if i < len(tcp) - 1 else tcp[-2:]),
                         color=(0.98, 0.78, 0.55), line_width=3, opacity=0.8, name="todo", **kw)
        self.pl.camera_position = [tuple(cam[0]), tuple(cam[1]), (0, 0, 1)]
        self.pl.camera.view_angle = angle
        self.pl.render()
        return self.pl.screenshot(None, return_img=True)


LEGEND = [
    ("Makers' CAD", ["UR10e: Universal Robots ROS 2 description", "2F-85: Robotiq, via ros2_robotiq_gripper",
                     "D405 camera: Intel's published size"]),
    ("Lab CAD (DAL PR 647 at 2698066)", ["cone, cup, clamp, support, pedestal, stand"]),
    ("Approximate", ["tool changer (a 63 x 30 mm disc)", "D405 bracket", "clamp lever, latch and hinge sizes",
                     "stand nests; room boxes (schematic)"]),
    ("Path", ["orange: pads' center, done; pale: to come"]),
]


def overlay(img, z, i, banners, chk):
    from PIL import Image, ImageDraw
    im = Image.fromarray(img).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_t, f_s, f_b, f_l = _font(22, True), _font(17), _font(15, True), _font(13)
    # top left: what this is
    d.rectangle((0, 0, W, 40), fill=(255, 255, 255, 215))
    d.text((14, 8), "A fixed UR10e takes the catalog cup's pot out (redo of cgjIHmbLaeo, digital-alloy-lab PR 647)",
           font=f_s, fill=(20, 20, 20, 255))
    d.rounded_rectangle((W - 232, 7, W - 12, 33), 6, fill=(90, 58, 140, 235))
    d.text((W - 222, 11), "SIMULATION, 3-D render", font=f_b, fill=(255, 255, 255, 255))
    # legend, top right
    y = 50
    lw = 330
    h = 18 + sum(20 + 17 * len(v) for _, v in LEGEND)
    d.rounded_rectangle((W - lw - 12, y, W - 12, y + h), 8, fill=(255, 255, 255, 220), outline=(180, 180, 180, 255))
    y += 9
    for head, items in LEGEND:
        d.text((W - lw, y), head, font=f_b, fill=(40, 40, 40, 255))
        y += 20
        for it in items:
            d.text((W - lw + 10, y), it, font=f_l, fill=(60, 60, 60, 255))
            y += 17
    # caption band
    cap, why = str(z["label"][i]).split("\t")
    step = int(z["step"][i])
    d.rectangle((0, H - 78, W, H), fill=(255, 255, 255, 225))
    d.text((16, H - 70), f"{step}/6  {cap}", font=f_t, fill=(20, 20, 20, 255))
    d.text((16, H - 38), why, font=f_s, fill=(70, 70, 70, 255))
    t = i / Rd.FPS
    d.text((W - 92, H - 34), f"{t:5.1f} s", font=f_s, fill=(90, 90, 90, 255))
    d.text((20, H - 78 - IH - 8), "Whole cell", font=f_b, fill=(60, 60, 60, 255))
    if i in banners:
        tw = d.textlength(banners[i], font=f_b)
        d.rounded_rectangle((14, 52, 14 + tw + 26, 88), 6, fill=(200, 30, 25, 235))
        d.text((26, 60), banners[i], font=f_b, fill=(255, 255, 255, 255))
    return np.asarray(Image.alpha_composite(im, ov).convert("RGB"))


def title_card(chk):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(im)
    d.text((70, 70), "The catalog cup's pot out, with the real UR10e and 2F-85", font=_font(34, True), fill=(20, 20, 20))
    lines = [
        "Simulation, not a recording. A redo of part of cgjIHmbLaeo (digital-alloy-lab PR 647) to one rule:",
        "the actual planned path, with the actual arm, gripper, fixture and parts, in 3-D.",
        "",
        "Arm and gripper: the makers' CAD (Universal Robots, Robotiq). Cup, clamp, support and machine: DAL's CAD.",
        "Path: DAL's planned tool path, solved again for the real gripper. The original's two cross-fades:",
        "the first is a planned joint move (RRT-Connect, checked at 1 degree steps), the second isn't needed.",
        f"Checked before rendering, every one of {chk['frames']} frames: collisions, joint limits, reach, the pot's tilt.",
        "",
        "Problems found:",
    ]
    y = 130
    for ln in lines:
        d.text((70, y), ln, font=_font(19), fill=(50, 50, 50))
        y += 27
    import textwrap
    for k, p in enumerate(chk["problems"], 1):
        what = Rd.nice(p["what"])
        col = (160, 30, 25) if "not fixed" in p["fixed"] else (50, 50, 50)
        for j, ln in enumerate(textwrap.wrap(f"{k}. {p['kind']}: {what} ({p['fixed']})", 128)):
            d.text((90 if j == 0 else 112, y), ln, font=_font(16), fill=col)
            y += 21
        y += 3
    return np.asarray(im)


def render(rng=None):
    import imageio.v2 as iio
    z, chk, hits, banners = load()
    n = len(z["q"])
    a, b = (0, n) if not rng else (int(x) if x else d for x, d in zip(rng.split(":"), (0, n)))
    tcp = z["tcp"]
    cams = cameras(tcp, n)
    Rd.FRAMES.mkdir(parents=True, exist_ok=True)
    sc = Scene()
    sw = Scene((IW, IH))
    for i in range(a, b):
        img = sc.frame(z, i, cams[i], hits, tcp)
        wide = sw.frame(z, i, WIDE, hits, tcp, angle=30.0)
        img = img.copy()
        x0, y0 = 14, H - 78 - IH - 12
        img[y0 - 2:y0 + IH + 2, x0 - 2:x0 + IW + 2] = (120, 120, 120)
        img[y0:y0 + IH, x0:x0 + IW] = wide[:, :, :3]
        iio.imwrite(Rd.FRAMES / f"f{i:05d}.png", overlay(img, z, i, banners, chk))
        if i % 50 == 0:
            print("frame", i, flush=True)
    if a == 0:
        iio.imwrite(Rd.FRAMES / "title.png", title_card(chk))


def encode():
    import imageio.v2 as iio
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    z, chk, _, _ = load()
    n = len(z["q"])
    # the title card held 6 s, then the frames
    lst = Rd.FRAMES / "list.txt"
    with open(lst, "w") as f:
        f.write(f"file '{Rd.FRAMES / 'title.png'}'\nduration 6\n")
        for i in range(n):
            f.write(f"file '{Rd.FRAMES / f'f{i:05d}.png'}'\nduration {1 / Rd.FPS:.6f}\n")
        f.write(f"file '{Rd.FRAMES / f'f{n - 1:05d}.png'}'\n")
    mp4 = OUT / f"{NAME}.mp4"
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-r", str(Rd.FPS),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "medium", "-movflags",
                    "+faststart", str(mp4)], check=True)
    # contact sheet: six frames
    from PIL import Image
    picks = np.linspace(0, n - 1, 8).astype(int)[1:-1]
    ims = [Image.open(Rd.FRAMES / f"f{i:05d}.png").resize((640, 360)) for i in picks]
    sheet = Image.new("RGB", (1280, 1080), "white")
    for k, im in enumerate(ims):
        sheet.paste(im, ((k % 2) * 640, (k // 2) * 360))
    sheet.save(OUT / "contact_sheet.png")
    print(mp4, mp4.stat().st_size // 1024, "KB")


def description(chk):
    probs = "\n".join(f"{k}. {p['kind']} ({p['where']}): {Rd.nice(p['what'])} ({p['fixed']})."
                      for k, p in enumerate(chk["problems"], 1))
    return f"""Simulation, not a recording: a 3-D render of a planned robot motion. A redo of part of {Rd.ORIGINAL} (digital-alloy-lab PR 647): a fixed UR10e takes the full pot of the all-catalog collection cup out from under the atomizer's cone, slides it out on the support, lifts it and sets it in the stand.

The rule it follows (byu-vcl issue 610): the actual planned path, with the actual arm, gripper, fixture and parts, in 3-D; collisions and reach checked before rendering, and the problems listed.

What is real CAD: the UR10e (Universal Robots' ROS 2 description) and the Robotiq 2F-85 (ros2_robotiq_gripper), both BSD-3-Clause, at pinned commits; the cone, cup, clamp, support, pedestal and stand are digital-alloy-lab's CAD at 2698066.
What is approximate: the tool changer (drawn as a 63 x 30 mm disc), the D405 camera's bracket, the clamp's lever, latch and hinge sizes (estimates), the stand's nests and the room's schematic boxes.
The path: DAL's planned tool path (robot/catalog/clamp_ur.py), with every frame solved again for the real gripper. The original's first cross-fade (lever to pot) is a planned joint move here (RRT-Connect, every edge checked at 1 degree steps); its second (lift to carry) isn't needed, since the carry works on the lift's own arm configuration.

Checked before rendering, on all {chk['frames']} frames (FCL on the drawn meshes): the arm against itself, the arm, changer, gripper and camera against everything else, the held pot, joint limits, reach and the open pot's tilt (at most {chk['max_tilt_deg']} deg).

Problems found (times match the clock in the clip's bottom right corner, which starts after the 6 s title):
{probs}

Not in this clip: opening the clamp (the original's steps 1-2), capping the pot and the clean pot's return.
Code and checks: https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-610-20261229-2054/outputs/issue-610-real-path/catalog_cup_ur10e"""


def upload():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "youtube"))
    from yt_service import upload_video
    chk = json.loads((OUT / "checks.json").read_text())
    title = "Catalog cup: the real UR10e and 2F-85 take the pot out, on the planned path (simulation, redo)"
    desc = description(chk)
    r = upload_video(str(OUT / f"{NAME}.mp4"), title=title, description=desc, privacy="unlisted")
    vid = r["id"] if isinstance(r, dict) else r
    (OUT / "youtube.json").write_text(json.dumps(dict(id=vid, url=f"https://www.youtube.com/watch?v={vid}",
                                                      title=title, description=desc, privacy="unlisted"), indent=1))
    print("uploaded", vid)


# ------------------------------------------------------------------------------------------------ before and after
ZONE_COL = {"never": (0.85, 0.10, 0.10), "fixed": (0.95, 0.35, 0.30), "in use": (0.95, 0.75, 0.10),
            "if it swings": (0.95, 0.50, 0.10)}


def _zone_meshes():
    import pyvista as pv
    out = []
    for zn, (kind, g, rule) in Rd.zones().items():
        if kind == "box":
            x0, x1, y0, y1, z0, z1 = g
            if rule == "fixed":                       # the walkway: a thin slab on the floor, not a 2.7 m wall
                z1 = z0 + 40.0
                x0, x1, y0 = max(x0, -2600.0), min(x1, 1400.0), max(y0, -1900.0)
            if rule == "never":
                x1 = min(x1, 900.0)
            m = pv.Box((x0, x1, y0, y1, z0, z1))
        else:
            r, z0, z1 = g
            m = pv.Cylinder(center=(0, 0, (z0 + z1) / 2), direction=(0, 0, 1), radius=r, height=z1 - z0,
                            resolution=64)
        out.append((zn, m, ZONE_COL[rule], 0.10 if rule == "fixed" else 0.16))
    return out


def stills():
    """Before (DAL's older machine) and after (the measured rePowder, with the zones), at the frames the recheck is
    about: the whole cell, wrist 1 at the chamber, and the grasp. Needs out/recheck_dal.json and
    out/recheck_repowder.json (redo.py recheck, run with REDO_MACHINE=dal and without). -> out/recheck_*.png"""
    from PIL import Image, ImageDraw
    z = np.load(OUT / "plan.npz")
    tcp = z["tcp"]
    res = {m: json.loads((OUT / f"recheck_{m}.json").read_text()) for m in ("dal", "repowder")}
    w, h = 800, 520
    imgs = {}
    for mach in ("dal", "repowder"):
        Rd.MACHINE = mach
        sc = Scene((w, h))
        zact = []
        if mach != "dal":
            for zn, m, col, op in _zone_meshes():
                zact.append(sc.pl.add_mesh(m, color=col, opacity=op, smooth_shading=False))
        hits = {}
        for p in res[mach]["problems"]:
            m = re.search(r"frames (\d+)-(\d+)", p["where"])
            m2 = re.match(r"(\S+) touches (.+)$", p["what"])
            if p["kind"].endswith("collision") and m and m2:
                for i in range(int(m.group(1)), int(m.group(2)) + 1):
                    hits.setdefault(i, set()).update({m2.group(1), m2.group(2)})
        P90 = sc.R.poses(z["q"][90], float(z["gap"][90]))
        f90 = P90["wrist1"][:3, 3]
        f330 = np.asarray(tcp[330], float)
        f237 = np.asarray(tcp[237], float)
        views = {
            "wide": (700, (np.array([1500.0, -3000.0, 1500.0]), np.array([-560.0, -620.0, -60.0])), 34.0),
            "wrist1": (90, (f90 + np.array([0.80, -0.45, 0.40]) * 1100.0, f90), 30.0),
            "zone": (237, (f237 + np.array([-0.35, -0.85, 0.40]) * 1500.0, f237 + np.array([-60.0, 0.0, 0.0])), 32.0),
            "grasp": (330, (f330 + np.array([0.70, -0.62, 0.36]) * 950.0, f330 + np.array([60.0, 0.0, -40.0])), 30.0),
        }
        for v, (i, cam, ang) in views.items():
            for a in zact:
                a.SetVisibility(v != "grasp")         # the grasp is seen from the right, through the zone: hide it
            imgs[(mach, v)] = sc.frame(z, i, cam, hits, tcp, angle=ang)[:, :, :3].copy()
        sc.pl.close()
    f_t, f_s = _font(20, True), _font(15)
    notes = notes_for(res)
    for v in ("wide", "wrist1", "zone", "grasp"):
        sheet = Image.new("RGB", (2 * w + 12, h + 96), "white")
        d = ImageDraw.Draw(sheet)
        for k, mach in enumerate(("dal", "repowder")):
            x = k * (w + 12)
            sheet.paste(Image.fromarray(imgs[(mach, v)]), (x, 66))
            head = ("Before: DAL's older machine (2698066)" if mach == "dal" else
                    f"After: the measured rePowder ({Rd.REPOWDER_SHA[:7]}), with the zones")
            d.text((x + 10, 8), head, font=f_t, fill=(20, 20, 20))
            d.text((x + 10, 36), notes[(mach, v)], font=f_s, fill=(70, 70, 70))
        d.text((10, h + 72), notes[("caption", v)], font=f_s, fill=(90, 90, 90))
        sheet.save(OUT / f"recheck_{v}.png")
        print("wrote", OUT / f"recheck_{v}.png")


def notes_for(res):
    """One line per image: the numbers the recheck found there."""
    def cl(m, key):
        c = res[m]["clearance_mm"].get(key)
        return f"{c['mm']} mm, {c['body']} to {c['to']}" if c else "-"

    def zone(name):
        return res["repowder"]["zones_moving"].get(name, {})

    def nhit(m):
        return sum(1 for p in res[m]["problems"] if p["kind"].endswith("collision") and "frames" in p["where"])

    so = zone("stay-out zone right of the couplings (Audrey, Dec 30)")
    b = res["repowder"].get("base_mark_a", [None, None, None])
    return {
        ("dal", "wide"): f"Frame 700, the carry. Base 1050 mm in front of the cone's axis. {nhit('dal')} collision run(s).",
        ("repowder", "wide"): f"Same path and base. Red slab: the walkway, past 400 mm. {nhit('repowder')} collision run(s).",
        ("caption", "wide"): f"The pedestal (base at x {b[0]:.0f}, y {b[1]:.0f}, z {b[2]:.0f} mm from Mark A) and the stand "
                             "stand in the walkway: the base is ruled out, whatever the checks say.",
        ("dal", "wrist1"): f"Frame 90, backing off the lever. Wrist 1 to DAL's estimated chamber: "
                           f"{res['dal']['wrist1_chamber']['frame90']} mm",
        ("repowder", "wrist1"): f"Same frame. Wrist 1 to the measured chamber: "
                                f"{res['repowder']['wrist1_chamber']['frame90']} mm (step 2's least: "
                                f"{res['repowder']['wrist1_chamber']['step2'][0]} mm)",
        ("caption", "wrist1"): "DAL's chamber was an estimated box; the measured one has its front at y -120 and its "
                               "underside 179 mm above the KF face.",
        ("dal", "zone"): "Frame 237, the planned joint move: it comes down right of the cone. Nothing there.",
        ("repowder", "zone"): f"Same frame, inside the stay-out zone: frames {so.get('first')}-{so.get('last')}, up to "
                              f"{so.get('deepest_mm')} mm in",
        ("caption", "zone"): "Red box: Audrey's stay-out zone, everything right of the couplings (x > 66 mm) down to the "
                             "floor. Yellow: the handles' sweep. The RRT-Connect move was planned before the zone existed.",
        ("dal", "grasp"): f"Frame 330, the reach-in. Gripper: {cl('dal', '3 changer, gripper and camera')}",
        ("repowder", "grasp"): f"Same frame: unchanged. Gripper: {cl('repowder', '3 changer, gripper and camera')}",
        ("caption", "grasp"): "Red: the collision both checks find, the 2F-85's right inner knuckle on the clamp's fixed "
                              "half and bracket (frames 318-370). The grasp has to change. (Zones hidden in this view.)",
    }
