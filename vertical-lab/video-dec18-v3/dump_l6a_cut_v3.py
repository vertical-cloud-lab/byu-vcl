"""L6a's cut, frame by frame, for the overlays: run inside the scene server (animatic.py serve) with ProgramV3 loaded:

    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<this folder>\"); import dump_l6a_cut_v3 as D; print(D.run(A, \"<this folder>/l6a_cut_v3.json\"))"}' 600

For every frame of L6a it writes where the wire is (its x, world mm) and that frame's sparks (world mm, x y z), from
ProgramV3.edm_state and ProgramV3.spark_points: the same seeded sparks the render draws. The sparks sit in the cut,
behind the bars, where neither render shows them well, so graphics_v3.l6a_sparks draws their light over the frame
from this file (r3, after a first viewer could not see the cut). It also writes the wire's plane (wire_y) and the
bars' height (bars_z), for the kerf's glowing line. About 20 s.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "video-dec18-v2"))
sys.path.insert(0, str(HERE))

import check_cams_v2 as C2  # noqa: E402
import timemap_v3 as TM  # noqa: E402

FPS = 30


def run(A, out_path):
    P = A.program
    t0, t1 = TM.SPAN3["L6a"]
    c = np.asarray(P.edm_c, float)
    P.at(t0)
    zs = []
    for n in P.names3["edm"]:
        if n.startswith("v3edm/e8_bars"):
            b = C2._world_mesh(P.sc, n, {}).GetBounds()
            zs.append((b[4], b[5]))
    bars_z = [round(min(z[0] for z in zs), 2), round(max(z[1] for z in zs), 2)]
    rows = []
    for n in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        t = n / FPS
        wx, _bars, _pins = P.edm_state(t - t0)
        sp = P.spark_points(t)
        rows.append([round(float(c[0] + wx), 2), [[round(float(v), 2) for v in q] for q in sp]])
    out = dict(about=("L6a's cut, per frame, from program_v3.py (ProgramV3.edm_state and spark_points, the same "
                      "seeded sparks as the render): the wire's x (world mm), and this frame's sparks (world mm, "
                      "x y z). The sparks sit in the cut, behind the bars, so graphics_v3.py draws their light over "
                      "the frame (written by dump_l6a_cut_v3.py in the scene server, issue 577)."),
               first_v3_frame=int(round(t0 * FPS)), wire_y=round(float(c[1] + P.wire_y), 3),
               bars_z=bars_z, frames=rows)
    Path(out_path).write_text(json.dumps(out, separators=(",", ":")) + "\n")
    n_sp = [len(r[1]) for r in rows]
    lit = [i for i, k in enumerate(n_sp) if k]
    return dict(frames=len(rows), bars_z=bars_z, wire_y=out["wire_y"], frames_with_sparks=len(lit),
                first=lit[0] if lit else None, last=lit[-1] if lit else None, most=max(n_sp))
