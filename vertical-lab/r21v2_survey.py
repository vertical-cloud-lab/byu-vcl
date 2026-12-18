"""Round 21 V2 (#516): which whole-lab jobs the floor work changes, without rendering them. A camera survey of one
render job (render_r21's table): its scene is built and its steps run with no frame drawn (Scene.snap does nothing),
the camera of every frame logged; then

1. which of the changed areas (AREAS: the ICP-MS station's corner with the east e-stop and EPO, the BN coating station
   with its two MiR stops, the EOS's landing table's old and new places) come into the frame, a frustum test that
   leaves occlusion out, as each area's projected box's share of the frame above the caption bar;
2. for the two stations, at each sub-step's best view of them, that frame rendered with the station and with its actors
   hidden (setup_lab.Floor's groups wh_icpms:, wh_bn_station:, wh_bnhood:), and the share of pixels that differ.

    xvfb-run -a python3 r21v2_survey.py JOB [OUTDIR]       # -> OUTDIR/JOB.json (default /tmp/r21v2_survey)
    xvfb-run -a python3 r21v2_survey.py finale [OUTDIR]    # the timelapse's pan -> OUTDIR/finale.json
    python3 r21v2_survey.py summary SURVEY_DIR AB_DIR      # every JOB.json and AB_DIR/JOB_compare.json (from
                                                           #   r21v2_abframes.py compare) -> out/r21v2_survey.json

SURVEY_FPS (5) is the frame rate the steps run at: the cameras' paths, sampled. Where 2 is unclear,
r21v2_abframes.py renders the frames in view on two checkouts and compares them. The timelapse (finale) draws its own
frames and has no steps: its pan is timelapse.cam_at, tested directly (notes/round21_v2.md).
"""
import json, os, runpy, sys, time
from pathlib import Path

HERE = str(Path(__file__).resolve().parent)
sys.path.insert(0, HERE)
os.chdir(HERE)
job = sys.argv[1]


def summary(survey_dir: str, ab_dir: str) -> None:
    """out/r21v2_survey.json: each job's survey (frames logged; per changed area the frames in view and the largest share
    of the frame; per station the A/B's largest share of pixels changed), its before/after where one was run, and the
    verdict: a job's picture changes if its before/after has a changed frame (counted with VTK's shift-and-scale off where
    that was run: `frames_changed_without_shift_and_scale`), or, with no before/after, its A/B does. A compare file's own
    `verdict` overrides that (ch7: a change only under the caption bar, so in the text-free copy only)."""
    import glob
    jobs, area_keys = {}, None
    for f in sorted(glob.glob(f"{survey_dir}/*.json")):
        d = json.load(open(f))
        name = d.get("job") or Path(f).stem
        if name == "finale":
            pan = d.get("pan", d)
            jobs[name] = {"pan": {fr: (v["pixels_changed"] if "pixels_changed" in v else {k: x[1] for k, x in v.items()})
                                  for fr, v in pan.items()}}
            ab = max((x for v in jobs[name]["pan"].values() for x in v.values()), default=0.0)
            jobs[name]["verdict"] = "changes" if ab > 0 else "no change"
            continue
        if "areas" not in d:
            continue
        area_keys = area_keys or list(d["areas"])
        row = {"frames_logged": d["frames_logged"], "survey_fps": d.get("fps"),
               "in_view": {k: {"frames": v["frames_in_view"], "max_share_of_frame": v["max_share_of_frame"]}
                           for k, v in d["areas"].items()},
               "ab": {sc: {k: v.get("max_pixels_changed", 0.0) for k, v in st.items() if isinstance(v, dict)}
                      for sc, st in d["ab"].items() if isinstance(st, dict)}}
        ab = max((x for st in row["ab"].values() for x in st.values()), default=0.0)
        cmp_p = Path(ab_dir) / f"{name}_compare.json"
        if cmp_p.exists():
            c = json.load(open(cmp_p))
            row["before_after"] = {k: c[k] for k in ("frames_compared", "frames_changed", "worst")}
            n_changed = c.get("frames_changed_without_shift_and_scale", c["frames_changed"])
            if "frames_changed_without_shift_and_scale" in c:
                row["before_after"]["frames_changed_without_shift_and_scale"] = n_changed
            row["before_after"]["note"] = c.get("note", "")
            row["verdict"] = c.get("verdict") or ("changes" if n_changed else "no change")
        else:
            row["verdict"] = "changes" if ab > 0 else "no change"
        jobs[name] = row
    out = {"issue": "#516 (round 21, render run V2)", "areas": area_keys, "jobs": jobs,
           "changes": sorted(k for k, v in jobs.items() if v["verdict"] == "changes"),
           "no_change": sorted(k for k, v in jobs.items() if v["verdict"] == "no change"),
           "other": {k: v["verdict"] for k, v in sorted(jobs.items()) if v["verdict"] not in ("changes", "no change")}}
    path = Path(HERE) / "out" / "r21v2_survey.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print("->", path.relative_to(HERE), "changes:", out["changes"], "no change:", out["no_change"], "other:", out["other"])
    sys.exit(0)


if job == "summary":
    summary(sys.argv[2], sys.argv[3])
outdir = sys.argv[2] if len(sys.argv) > 2 else "/tmp/r21v2_survey"
os.makedirs(outdir, exist_ok=True)


def finale_pan() -> None:
    """The finale (timelapse.py) draws its frames itself along timelapse.cam_at's pan, so its scene is setup_lab.build's
    and the A/B is taken at six points of the pan (1,313 frames at 15 fps)."""
    os.environ.setdefault("VLAB_ONLY_TRAYS", "")
    os.environ["VIZ3D_SIZE"] = "1280x720"
    import numpy as np
    import lab
    import setup_lab as SL
    import timelapse as TL
    sc = SL.build(lab.meshes(), SL.load_all(), mp4=False, name="finale_ab")[0]
    sc.apply()
    n, out = 1313, {}
    groups = {"ICP-MS station": ("wh_icpms:",), "BN coating station": ("wh_bn_station:", "wh_bnhood:")}
    for f in (0, n // 4, n // 2, 3 * n // 4, int(0.85 * n), n - 1):
        sc.cam = TL.cam_at(f, n)
        a = np.asarray(sc.render_base())[..., :3].astype(int)
        row = {}
        for g, pre in groups.items():
            names = [k for k in sc.actors if str(sc.group_of.get(k, "")).startswith(pre)]
            keep = {k: sc.alpha.get(k, 1.0) for k in names}
            for k in names:
                sc.alpha[k] = 0.0
            b = np.asarray(sc.render_base())[..., :3].astype(int)
            for k, v in keep.items():
                sc.alpha[k] = v
            row[g] = round(float((np.abs(a - b).max(axis=2)[: int(a.shape[0] * 0.86)] > 10).mean()), 5)
        out[str(f)] = {"camera": [list(map(float, v)) for v in sc.cam], "pixels_changed": row}
        print(f, row, flush=True)
    json.dump({"job": "finale", "pan": out}, open(f"{outdir}/finale.json", "w"), indent=1)
    os._exit(0)


if job == "finale":
    finale_pan()

import render_r21  # noqa: F401,E402  (the job table)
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

LOG = []          # (scene name, frame index, pos, focal, up, view angle, label)
AB = {}           # scene name -> {station: [...]}
BLANK = Image.new("RGB", (16, 9))
orig_init = scene.Scene.__init__
ASPECT = 16.0 / 9.0
AREAS = {   # world boxes (x0, x1, y0, y1, z0, z1), mm
    "ICP-MS station (rack E bays 2-3, its stops, post, shower, O2 monitor; the east e-stop and EPO, old post and wall)":
        (11000.0, 12900.0, -3600.0, 1800.0, 0.0, 3000.0),
    "BN coating station (and MiR 1's two stops)": (7700.0, 9950.0, -9050.0, -6600.0, 0.0, 2600.0),
    "the EOS's landing table (old and new places)": (-9200.0, -7550.0, -9700.0, -8950.0, 0.0, 900.0),
}
STATIONS = {   # area key -> the group prefixes of the station's own actors in setup_lab.Floor
    list(AREAS)[0]: ("wh_icpms:",),
    list(AREAS)[1]: ("wh_bn_station:", "wh_bnhood:"),
}
GRIDS = {k: np.stack(np.meshgrid(np.linspace(b[0], b[1], 7), np.linspace(b[2], b[3], 7), np.linspace(b[4], b[5], 3)),
                     -1).reshape(-1, 3) for k, b in AREAS.items()}


def share(entry, key):
    """The area's projected box as a share of the frame above the caption bar; 0 if no sample point is in view."""
    _, _, p, f, u, va, _ = entry[:7]
    p, f, u = np.array(p), np.array(f), np.array(u)
    fw = f - p
    nf = np.linalg.norm(fw)
    if nf < 1e-6:
        return 0.0
    fw /= nf
    r = np.cross(fw, u)
    if np.linalg.norm(r) < 1e-9:
        return 0.0
    r /= np.linalg.norm(r)
    up = np.cross(r, fw)
    d = GRIDS[key] - p
    z = d @ fw
    ok = z > 50.0
    if not ok.any():
        return 0.0
    t = np.tan(np.radians(va) / 2)
    xn = (d @ r)[ok] / (z[ok] * t * ASPECT)
    yn = (d @ up)[ok] / (z[ok] * t)
    ins = (np.abs(xn) <= 1.0) & (np.abs(yn) <= 0.86)          # the caption bar covers the bottom 14 %
    if not ins.any():
        return 0.0
    xc, yc = np.clip(xn, -1, 1), np.clip(yn, -1, 0.86)
    return float((xc.max() - xc.min()) * (yc.max() - yc.min()) / (2 * 1.86))


def rec(sc, n=1):
    p, f, u = (tuple(float(x) for x in v) for v in sc.cam)
    LOG.append((sc.name, sc.n, p, f, u, float(sc.view_angle), str(sc.label), n))


def init(self, name, *a, **kw):
    orig_init(self, name, *a, **kw)
    self.name = name
    self.frame_hooks.append(lambda sc: rec(sc))


def snap(self, n=1):
    if not LOG or LOG[-1][2:5] != tuple(tuple(float(x) for x in v) for v in self.cam):
        rec(self, n)
    self.n += n
    return BLANK


def ab(self):
    """At save(), the plotter still open: render each station's best views with and without it."""
    out = {}
    entries = [e for e in LOG if e[0] == self.name]
    for key, prefixes in STATIONS.items():
        names = [n for n in self.actors if str(self.group_of.get(n, "")).startswith(prefixes)]
        if not names:
            out[key] = {"actors": 0}
            continue
        best = {}
        for e in entries:
            s = share(e, key)
            if s > 0 and s > best.get(e[6], (0, None))[0]:
                best[e[6]] = (s, e)
        picks = sorted(best.values(), key=lambda t: -t[0])[:8]
        res = []
        cam0, va0 = self.cam, self.view_angle
        for s, e in picks:
            self.cam = [e[2], e[3], e[4]]
            self.view_angle = e[5]
            a = np.asarray(self.render_base())[..., :3].astype(np.int16)
            keep = {n: self.alpha.get(n, 1.0) for n in names}
            for n in names:
                self.alpha[n] = 0.0
            b = np.asarray(self.render_base())[..., :3].astype(np.int16)
            for n, v in keep.items():
                self.alpha[n] = v
            h = a.shape[0]
            diff = np.abs(a - b).max(axis=2)[: int(h * 0.86)] > 10
            res.append({"sub_step": e[6], "frame": e[1], "frustum_share": round(s, 4),
                        "pixels_changed": round(float(diff.mean()), 5)})
        self.cam, self.view_angle = cam0, va0
        out[key] = {"actors": len(names), "checked": res,
                    "max_pixels_changed": max([r["pixels_changed"] for r in res], default=0.0)}
    AB[self.name] = out


def save(self):
    try:
        ab(self)
    except Exception as ex:  # noqa: BLE001
        AB[self.name] = {"error": f"{type(ex).__name__}: {ex}"[:300]}
    try:
        self.pl.close()
    except Exception:  # noqa: BLE001
        pass
    return "/tmp/none"


def finish():
    res = {"job": job, "argv": argv, "fps": os.environ["VIZ3D_FPS"], "frames_logged": len(LOG), "areas": {}, "ab": AB}
    for key in AREAS:
        hits, best, labels, scenes = 0, 0.0, [], set()
        for e in LOG:
            s = share(e, key)
            if s <= 0:
                continue
            hits += 1
            scenes.add(e[0])
            best = max(best, s)
            if e[6] not in labels:
                labels.append(e[6])
        top = {}
        for e in LOG:
            sh = share(e, key)
            if sh > 0 and sh > top.get((e[0], e[6]), (0.0, None))[0]:
                top[(e[0], e[6])] = (sh, e[1])
        res["areas"][key] = {"frames_in_view": hits, "max_share_of_frame": round(best, 4), "sub_steps": labels,
                             "scenes": sorted(scenes),
                             "picks": [{"scene": k[0], "sub_step": k[1], "frame": v[1], "share": round(v[0], 4)}
                                       for k, v in sorted(top.items(), key=lambda t: -t[1][0])]}
    with open(f"{outdir}/{job}.json", "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k[:24]: (v["frames_in_view"], v["max_share_of_frame"]) for k, v in res["areas"].items()}),
          flush=True)
    print(json.dumps({s: {k[:24]: v.get("max_pixels_changed", v) for k, v in d.items()} if isinstance(d, dict) else d
                      for s, d in AB.items()}), flush=True)
    os._exit(0)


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
finish()
