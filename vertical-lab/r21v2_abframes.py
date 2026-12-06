"""Round 21 V2 (#516): the before and after of the floor work, frame for frame. Renders chosen frames of a render job
(render_r21's table) in a given checkout, drawing nothing else (as r21v2_survey.py runs a job), so that the same frames
from two checkouts can be compared pixel for pixel.

    xvfb-run -a python3 r21v2_abframes.py JOB TREE auto OUTDIR        # every frame with a changed area in the frustum
    xvfb-run -a python3 r21v2_abframes.py JOB TREE FRAMES.json OUTDIR # {"scene name": [frame index, ...]}
    -> OUTDIR/<scene>_<frame>.png and OUTDIR/cams.json
    python3 r21v2_abframes.py compare BEFORE_DIR AFTER_DIR [OUT.json]  # the share of pixels that differ, frame by frame

TREE is a checkout's root (this one, or `git worktree add --detach /tmp/base b9d49e4` with .cache, lab_models/.cache
and multidoser/chain-carousel-v4 linked in from here: the caches are keyed by content, so the two can share them).
AB_AREA / AB_MIN: only the frames where that area's share of the frame is at least AB_MIN, every third.
R21V2_NO_SHIFT=1 turns off VTK's coordinate shift-and-scale on the GPU (a diagnostic: it is set from each mesh's bounds,
so a merged mesh that gains a part elsewhere rounds all its points differently in float32).
"""
import json, os, runpy, sys, time


def compare(before: str, after: str) -> dict:
    """The two checkouts' renders of the same frames: per frame the share of pixels (above the caption bar) that differ
    by more than 10 in any channel, and whether the cameras matched."""
    import numpy as np
    from PIL import Image
    cb, ca = json.load(open(f"{before}/cams.json")), json.load(open(f"{after}/cams.json"))
    rows = []
    for k in sorted(set(cb) & set(ca), key=lambda k: (k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1]))):
        a = np.asarray(Image.open(f"{before}/{k}.png")).astype(int)
        b = np.asarray(Image.open(f"{after}/{k}.png")).astype(int)
        d = (np.abs(a - b).max(axis=2) > 10)[: int(a.shape[0] * 0.86)]
        same = all(np.allclose(x, y, atol=1e-3) for x, y in zip(cb[k][:3], ca[k][:3]))
        rows.append({"frame": k, "sub_step": ca[k][4], "same_camera": bool(same), "pixels_changed": round(float(d.mean()), 5)})
    changed = [r for r in rows if r["pixels_changed"] > 0]
    return {"frames_compared": len(rows), "frames_changed": len(changed),
            "worst": max(rows, key=lambda r: r["pixels_changed"]) if rows else None,
            "only_before": sorted(set(cb) - set(ca)), "only_after": sorted(set(ca) - set(cb)), "frames": rows}


if len(sys.argv) > 1 and sys.argv[1] == "compare":     # r21v2_abframes.py compare BEFORE_DIR AFTER_DIR [OUT.json]
    res = compare(sys.argv[2], sys.argv[3])
    print(json.dumps({k: v for k, v in res.items() if k != "frames"}, indent=1))
    if len(sys.argv) > 4:
        json.dump(res, open(sys.argv[4], "w"), indent=1)
    sys.exit(0)

job, tree, frames_json, outdir = sys.argv[1:5]
HERE = os.path.join(tree, "vertical-lab")
sys.path.insert(0, HERE)
os.chdir(HERE)
os.makedirs(outdir, exist_ok=True)
AUTO = frames_json == "auto"           # every frame where a changed area is in the frustum
WANT = {} if AUTO else {k: set(v) for k, v in json.load(open(frames_json)).items()}

import render_r21  # noqa: F401,E402
import render_r16 as R  # noqa: E402

argv, env, _, fps, _ = R.JOBS[job]
for k, v in env.items():
    os.environ[k] = v
os.environ.update({"PREVIEW": "1", "VIZ3D_SIZE": "1280x720", "VIZ3D_FPS": os.environ.get("SURVEY_FPS", "5")})
for k in ("VIZ3D_AUDIT", "VIZ3D_HD"):
    os.environ.pop(k, None)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import scene  # noqa: E402
if os.environ.get("R21V2_NO_SHIFT") == "1":
    from vtkmodules.vtkRenderingOpenGL2 import vtkOpenGLVertexBufferObject
    vtkOpenGLVertexBufferObject.GlobalCoordShiftAndScaleEnabledOff()

BLANK = Image.new("RGB", (16, 9))
CAMS = {}
orig_init = scene.Scene.__init__


AREAS = [(11000.0, 12900.0, -3600.0, 1800.0, 0.0, 3000.0), (7700.0, 9950.0, -9050.0, -6600.0, 0.0, 2600.0),
         (-9200.0, -7550.0, -9700.0, -8950.0, 0.0, 900.0)]
GRIDS = [np.stack(np.meshgrid(np.linspace(b[0], b[1], 7), np.linspace(b[2], b[3], 7), np.linspace(b[4], b[5], 3)),
                  -1).reshape(-1, 3) for b in AREAS]


def in_view(sc) -> bool:
    p, f, u = (np.array(v, float) for v in sc.cam)
    fw = f - p
    if np.linalg.norm(fw) < 1e-6:
        return False
    fw /= np.linalg.norm(fw)
    r = np.cross(fw, u)
    if np.linalg.norm(r) < 1e-9:
        return False
    r /= np.linalg.norm(r)
    up = np.cross(r, fw)
    t = np.tan(np.radians(sc.view_angle) / 2)
    for g in GRIDS:
        d = g - p
        z = d @ fw
        ok = z > 50.0
        if not ok.any():
            continue
        xn = (d @ r)[ok] / (z[ok] * t * 16.0 / 9.0)
        yn = (d @ up)[ok] / (z[ok] * t)
        if ((np.abs(xn) <= 1.0) & (np.abs(yn) <= 0.86)).any():
            return True
    return False


AB_AREA, AB_MIN = int(os.environ.get("AB_AREA", "-1")), float(os.environ.get("AB_MIN", "0"))


def share_of(sc, g) -> float:
    p, f, u = (np.array(v, float) for v in sc.cam)
    fw = f - p
    fw /= max(np.linalg.norm(fw), 1e-9)
    r = np.cross(fw, u)
    if np.linalg.norm(r) < 1e-9:
        return 0.0
    r /= np.linalg.norm(r)
    up = np.cross(r, fw)
    t = np.tan(np.radians(sc.view_angle) / 2)
    d = g - p
    z = d @ fw
    ok = z > 50.0
    if not ok.any():
        return 0.0
    xn = (d @ r)[ok] / (z[ok] * t * 16.0 / 9.0)
    yn = (d @ up)[ok] / (z[ok] * t)
    if not ((np.abs(xn) <= 1.0) & (np.abs(yn) <= 0.86)).any():
        return 0.0
    xc, yc = np.clip(xn, -1, 1), np.clip(yn, -1, 0.86)
    return float((xc.max() - xc.min()) * (yc.max() - yc.min()) / (2 * 1.86))


def grab(sc):
    if AB_AREA >= 0:
        key = f"{sc.name}_{sc.n}"
        if key not in CAMS and share_of(sc, GRIDS[AB_AREA]) >= AB_MIN and sc.n % 3 == 0:
            img = np.asarray(sc.render_base())[..., :3]
            Image.fromarray(img).save(f"{outdir}/{key}.png")
            CAMS[key] = [list(map(float, v)) for v in sc.cam] + [float(sc.view_angle), str(sc.label)]
        return
    want = WANT.get(sc.name, set())
    key = f"{sc.name}_{sc.n}"
    if (in_view(sc) if AUTO else sc.n in want) and key not in CAMS:
        img = np.asarray(sc.render_base())[..., :3]
        Image.fromarray(img).save(f"{outdir}/{key}.png")
        CAMS[key] = [list(map(float, v)) for v in sc.cam] + [float(sc.view_angle), str(sc.label)]


def init(self, name, *a, **kw):
    orig_init(self, name, *a, **kw)
    self.name = name
    self.frame_hooks.append(grab)


def snap(self, n=1):
    grab(self)
    self.n += n
    return BLANK


def save(self):
    try:
        self.pl.close()
    except Exception:  # noqa: BLE001
        pass
    return "/tmp/none"


scene.Scene.__init__ = init
scene.Scene.snap = snap
scene.Scene.save = save
t0 = time.time()
sys.argv = list(argv)
try:
    runpy.run_path(argv[0], run_name="__main__")
    print("ran to the end", round(time.time() - t0), "s", flush=True)
except BaseException as ex:  # noqa: BLE001
    print("stopped:", type(ex).__name__, str(ex)[:300], round(time.time() - t0), "s", flush=True)
json.dump(CAMS, open(f"{outdir}/cams.json", "w"), indent=1)
print("frames", len(CAMS), flush=True)
os._exit(0)
