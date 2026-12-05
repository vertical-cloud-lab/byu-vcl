#!/usr/bin/env python3
"""Renders one stretch of frames of a video 2-4 script, so a long video can be drawn by several processes at once.

    SEG_FROM=2400 SEG_UNTIL=3300 xvfb-run -a -s "-screen 0 1920x1080x24" python render_segment.py video4b_print.py seg1
    ... (one process per stretch) ...
    printf "file '%s'\\n" out/clean/seg*.mp4 > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4

The script runs its whole timeline (every drive, IK solve and door), but only frames SEG_FROM <= n < SEG_UNTIL are
drawn and encoded, to out/clean/<name>.mp4, so the pieces join frame-exact with a stream copy. A held frame that
straddles a boundary is split at it. Drawing is most of the cost: a piece starting late spends a few minutes timing the
frames before it.
"""
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lpbfvid import base  # noqa: E402,F401  (PR 318's path and the text-free switches, before scene loads)
import scene  # noqa: E402

script, name = sys.argv[1], sys.argv[2]
FROM, UNTIL = int(os.environ.get("SEG_FROM", "0")), int(os.environ.get("SEG_UNTIL", "1000000000"))
init0, snap0 = scene.Scene.__init__, scene.Scene.snap
LAST = [None]


class Done(Exception):
    pass


def init(self, scene_name, *a, **k):
    init0(self, name, *a, **k)


def snap(self, n=1):
    LAST[0] = self
    if self.n >= UNTIL:
        raise Done
    a, b = self.n, self.n + n
    lo, hi = max(a, FROM), min(b, UNTIL)
    if lo >= hi:
        self.n = b
        return None
    self.n = lo
    out = snap0(self, hi - lo)
    self.n = b
    return out


scene.Scene.__init__, scene.Scene.snap = init, snap
sys.argv = [script]
try:
    runpy.run_path(str(HERE / script), run_name="__main__")
except Done:
    LAST[0].save()
