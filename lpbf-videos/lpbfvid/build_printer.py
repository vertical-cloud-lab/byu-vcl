"""Builds digital-alloy-lab PR 266's current printer (cad/lpbf_low.py, the low-profile three-module machine)
and caches its tessellated parts, so the scene scripts don't need CadQuery or a two-minute rebuild.

    python -m lpbfvid.build_printer [--fasteners] [--tol 0.6] [--ang 0.5] [--module M50]

Writes .cache/printer[-fasteners].pkl: {"parts": [...], "meta": {...}}. Each part keeps the model's own name,
colour, opacity, assembly step, motion group, module (rack / process / gas / tray) and tags, in the model's
frame: millimetres, origin at the centre of the build plate's top face, +X the recoat direction, +Y the back,
+Z up (the front is -Y).

The two 0.5 mm logo debosses (the VCL lockup on the chamber door, BYU's Y on the rack drawer) are switched off:
the videos carry no text or logos.
"""
from __future__ import annotations

import argparse
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
SRC = Path(__import__("os").environ.get("LPBF_SRC", HERE / ".sources"))
CAD = SRC / "dal" / "desktop-lpbf" / "cad"
if not CAD.exists():
    CAD = SRC / "desktop-lpbf" / "cad"
sys.path.insert(0, str(CAD))


def tess(shape, tol, ang):
    v, f = shape.tessellate(tol, ang)
    pts = np.array([(p.x, p.y, p.z) for p in v], dtype=np.float32)
    tri = np.array(f, dtype=np.int32).reshape(-1, 3)
    return pts, tri


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fasteners", action="store_true", help="real screws and their holes (many more triangles)")
    ap.add_argument("--tol", type=float, default=0.6)
    ap.add_argument("--ang", type=float, default=0.5)
    ap.add_argument("--module", default="M50")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    import logos
    logos.apply = lambda parts, M=None: parts          # no logo debosses
    import lpbf_low as M

    t0 = time.time()
    parts = M.build(include_tray=True, module=a.module, fasteners=a.fasteners)
    print(f"build: {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    out, ntri = [], 0
    for p in parts:
        try:
            pts, tri = tess(p.shape, a.tol, a.ang)
        except Exception as e:                           # a part that will not tessellate is reported, not hidden
            print(f"  tessellation failed: {p.name}: {e}", flush=True)
            continue
        if len(tri) == 0:
            continue
        ntri += len(tri)
        out.append(dict(name=p.name, color=p.color, opacity=float(p.opacity), step=int(p.step), group=p.group,
                        module=p.module, tags=tuple(p.tags), mat=p.mat, explode=tuple(p.explode), mass_kg=p.mass_kg,
                        v=pts, f=tri))
    meta = dict(source="digital-alloy-lab PR 266, desktop-lpbf/cad/lpbf_low.py build()", module=a.module,
                fasteners=a.fasteners, tol=a.tol, ang=a.ang, door_hinge=tuple(M.DOOR_HINGE),
                module_path=[tuple(p) for p in M.MODULE_PATH],
                motion={k: {kk: vv for kk, vv in v.items() if kk in ("kind", "lo", "hi", "base_state")} for k, v in M.MOTION.items()},
                z_tray=float(M.Z_TRAY), P={k: v for k, v in M.P.items() if isinstance(v, (int, float))},
                steps=dict(M.STEPS))
    dst = Path(a.out) if a.out else HERE / ".cache" / ("printer-fasteners.pkl" if a.fasteners else "printer.pkl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as fh:
        pickle.dump(dict(parts=out, meta=meta), fh, protocol=4)
    print(f"{dst}: {len(out)} parts, {ntri} triangles, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
