"""Lens check: free each phone's focal length and k1 in a model that was reconstructed with them held at the long
model's values (sfm_models.py), re-run bundle adjustment from those values and from 10 % below and above them, and
print where each phone lands. If the data pin the lens, all three starts end at the same focal length.

usage: python populate/selfcal.py SPARSE [SPARSE ...]      e.g. SFM/N/sparse/0 SFM/E/sparse/1
"""
import sys

import numpy as np
import pycolmap


def solve(path, start):
    rec = pycolmap.Reconstruction(path)
    held = {cid: float(c.params[0]) for cid, c in rec.cameras.items()}
    for c in rec.cameras.values():
        p = np.array(c.params)
        p[0] *= start
        c.params = p
    o = pycolmap.BundleAdjustmentOptions()
    o.refine_focal_length = True
    o.refine_extra_params = True        # k1 of SIMPLE_RADIAL
    o.refine_principal_point = False    # short stretches can't pin it; held at the image centre
    if hasattr(o, 'print_summary'):
        o.print_summary = False
    for _ in range(3):
        pycolmap.bundle_adjustment(rec, o)
    rows = []
    for cid, c in rec.cameras.items():
        ims = [im for im in rec.images.values() if im.has_pose and im.camera_id == cid]
        phone = ''.join(sorted({im.name.rsplit('.', 1)[0][-1] for im in ims}))   # t0123_A.jpg -> A
        rows.append((phone, len(ims), held[cid], float(c.params[0]), float(c.params[3])))
    return sorted(rows), rec.compute_mean_reprojection_error()


for path in sys.argv[1:]:
    print(path)
    for start in (1.0, 0.9, 1.1):
        rows, err = solve(path, start)
        cells = [f'{ph} ({n} images): f {f:.1f} px ({100 * (f / f0 - 1):+.1f}% vs {f0:.2f}), k1 {k1:.4f}' for ph, n, f0, f, k1 in rows]
        print(f'  start x{start:.1f}: ' + '; '.join(cells) + f' | reprojection {err:.3f} px')
