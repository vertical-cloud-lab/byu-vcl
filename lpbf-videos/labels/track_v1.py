#!/usr/bin/env python3
"""Records what video 1's labels are placed from, shot by shot, without drawing a pixel: the camera, the world bounds
of every visible part and every extra mesh (stock blanks, cutters, the bench), and the captions and kit labels that
DAL's build renderer would have drawn.

    xvfb-run -a -s "-screen 0 1920x1080x24" python labels/track_v1.py all        # into .cache/labels/v1_<chapter>.*
    xvfb-run -a -s "-screen 0 1920x1080x24" python labels/track_v1.py kit tray   # just those chapters

It runs video1_build.py itself, unchanged, with --record-only, and stands in for its stage-2 recorder
(lpbfvid/vtkrecord.py): video1_build calls the recorder after each shot's state is applied and advances its frame
counter on every hold, so the frame numbers here are the chapter clip's own. Nothing is drawn, so a chapter takes
about as long as building its model and its machining cuts.

DAL's renderer is the source of the names. video1_build switches its text off; here it is captured instead:
  captions     render_build's Stage.caption(title, sub): the chapter heading and the step being shown, per shot
  kit labels   the zone labels chapter_kit puts on the floor, with their 3-D points, and when they come and go
  kit zones    every category's footprint on the floor, from kit_layout, so a label can sit beside its zone

Output per chapter, in .cache/labels/ (git-ignored; overlay.py reads it):
  v1_<chapter>.npz   frame (S,) first frame of each shot, n (S,) frames it is held, cam (S, 12) position, focal point,
                     view-up, view angle, parallel flag, parallel scale; cap (S, 2) indices into strings; pb (S, P, 6)
                     each part's world bounds (NaN when not drawn); eb (S, K, 6) the same for each extra key
  v1_<chapter>.json  the strings, part names / groups / tags / steps, extra keys, kit label events, kit zones
"""
from __future__ import annotations

import json
import os
import runpy
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CACHE = Path(os.environ.get("LPBF_LABELS_CACHE", ROOT / ".cache" / "labels"))
CHAPTERS = ("intro", "kit", "chamber", "parts", "module", "process", "tray")


def _union(bounds):
    b = np.asarray(bounds, float).reshape(-1, 6)
    return [b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max(), b[:, 4].min(), b[:, 5].max()]


class Tracker:
    """Takes VtkRecorder's place (same constructor, record(n), frame, save()). video1_build makes it in run(), right
    after the stage is built and before the chapter starts, so this is where the capture hooks go in."""

    def __init__(self, plotter, root, name, fps, size):
        import pyvista as pv
        st = sys._getframe(1).f_locals["st"]           # run()'s stage: the recorder is only handed st.pl
        self.st, self.pl, self.name, self.fps, self.size = st, plotter, name, fps, list(size)
        self.frame = 0
        self.rows = []
        self.strings = {"": 0}
        self.events = []
        self.zones = []
        RB = sys.modules["render_build"]
        me = self

        # captions: video1_build replaced Stage.caption with a no-op; keep the text on the stage instead (its _shot
        # draws nothing from it)
        def caption(stage, text, sub=""):
            stage.title, stage.sub = text, sub or ""

        RB.Stage.caption = caption
        st.title, st.sub = "", ""

        # kit zone labels: a 3-D point and a name each, added as a zone fills in and removed at the chapter's end
        def add_point_labels(pl, points, labels, *a, name=None, **k):
            me.events.append(dict(frame=me.frame, kind="add", name=name, points=np.asarray(points, float).tolist(),
                                  labels=[str(s) for s in labels]))

        pv.Plotter.add_point_labels = add_point_labels
        remove = pv.Plotter.remove_actor

        def remove_actor(pl, actor, *a, **k):
            if isinstance(actor, str) and actor.startswith("kitlab"):
                me.events.append(dict(frame=me.frame, kind="remove", name=actor))
            return remove(pl, actor, *a, **k)

        pv.Plotter.remove_actor = remove_actor
        layout = RB.kit_layout

        def kit_layout(stage, z0=0.0):
            zones, offs, labels, size = layout(stage, z0)
            for z, (pt, text) in zip(zones, labels):
                b = [np.asarray(it["b"], float) + np.repeat(np.asarray(it["off"], float), 2) for it in z["items"]]
                me.zones.append(dict(cat=z["c"], title=z["title"], label=text, label_point=list(map(float, pt)),
                                     bounds=_union(b) if b else None))
            return zones, offs, labels, size

        RB.kit_layout = kit_layout

    def _s(self, text):
        return self.strings.setdefault(text, len(self.strings))

    def record(self, n=1):
        st, c = self.st, self.pl.camera
        cam = [*map(float, c.position), *map(float, c.focal_point), *map(float, c.up), float(c.view_angle),
               float(bool(c.parallel_projection)), float(c.parallel_scale)]
        pb = np.full((len(st.parts), 6), np.nan, np.float32)
        for i, (a, e, s, p) in st.sc.actors.items():
            if a.GetVisibility() and a.GetProperty().GetOpacity() > 0.02:
                pb[i] = a.GetBounds()
        eb = {}
        for key, acts in st.extra.items():
            bs = [a.GetBounds() for a in acts if a.GetVisibility() and a.GetProperty().GetOpacity() > 0.02
                  and a.GetMapper() is not None and a.GetMapper().GetInput() is not None
                  and a.GetMapper().GetInput().GetNumberOfPoints()]
            if bs:
                eb[key] = _union(bs)
        self.rows.append((self.frame, n, cam, (self._s(st.title), self._s(st.sub)), pb, eb))
        self.frame += n

    def save(self):
        CACHE.mkdir(parents=True, exist_ok=True)
        S, P = len(self.rows), len(self.st.parts)
        keys = sorted({k for r in self.rows for k in r[5]})
        kix = {k: j for j, k in enumerate(keys)}
        eb = np.full((S, len(keys), 6), np.nan, np.float32)
        for s, r in enumerate(self.rows):
            for k, b in r[5].items():
                eb[s, kix[k]] = b
        np.savez_compressed(
            CACHE / f"{self.name}.npz",
            frame=np.asarray([r[0] for r in self.rows], np.int32), n=np.asarray([r[1] for r in self.rows], np.int32),
            cam=np.asarray([r[2] for r in self.rows], np.float64), cap=np.asarray([r[3] for r in self.rows], np.int32),
            pb=np.stack([r[4] for r in self.rows]) if S else np.zeros((0, P, 6), np.float32), eb=eb)
        parts = [dict(name=p.name, group=p.group, tags=sorted(p.tags) if p.tags else [], step=p.step) for p in self.st.parts]
        meta = dict(name=self.name, fps=self.fps, size=self.size, n_frames=self.frame, shots=S,
                    strings=sorted(self.strings, key=self.strings.get), parts=parts, extra_keys=keys,
                    events=self.events, zones=self.zones)
        (CACHE / f"{self.name}.json").write_text(json.dumps(meta, indent=0, default=float))
        print(f"track: {CACHE / self.name} ({self.frame} frames, {S} shots, {len(keys)} extra keys)", flush=True)


def one(chapter):
    """One chapter in this process: video1_build.py with --record-only and this tracker as its recorder."""
    sys.path.insert(0, str(ROOT))
    import lpbfvid.vtkrecord as VR
    VR.VtkRecorder = Tracker
    sys.argv = ["video1_build.py", chapter, "--record", str(CACHE), "--record-only"]
    runpy.run_path(str(ROOT / "video1_build.py"), run_name="__main__")


def main(argv):
    if len(argv) >= 2 and argv[0] == "--one":
        return one(argv[1])
    todo = list(CHAPTERS) if not argv or argv == ["all"] else argv
    jobs = int(os.environ.get("TRACK_JOBS", "2"))
    live, failed = {}, []
    t0 = time.time()
    while todo or live:
        while todo and len(live) < jobs:
            c = todo.pop(0)
            live[c] = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--one", c])
        for c, p in list(live.items()):
            if p.poll() is not None:
                del live[c]
                if p.returncode:
                    failed.append(c)
        time.sleep(0.5)
    print(f"tracked in {time.time() - t0:.0f} s" + (f"; failed: {', '.join(failed)}" if failed else ""), flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
