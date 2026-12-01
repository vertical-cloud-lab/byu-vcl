"""Turn pixels of the walk's frames into floor-plan coordinates (metres, x right of the page-left wall, y down
from the page-top wall, z up from the floor), through the frame's fitted depth map and its registered pose.

    python populate/lift.py OUT t0057_B:640,360 t0141_A:500,420 ...     # prints x y z per pixel

Each pixel's depth is the median of the fitted depth map over a 5 x 5 px patch around it (in 640 x 360 depth
pixels), so a click a few pixels off an edge still lands on the object.
"""
import glob
import json
import os
import sys

import numpy as np


class Lifter:
    def __init__(self, out):
        import pycolmap  # noqa: F401  (camera model maths)
        self.out = out
        self.st = {}
        for d in sorted(glob.glob(os.path.join(out, 'stretch', '*'))):
            if not os.path.exists(os.path.join(d, 'plan.json')):
                continue
            fr = json.load(open(os.path.join(d, 'frame.json')))
            pl = json.load(open(os.path.join(d, 'plan.json')))
            self.st[os.path.basename(d)] = (fr, pl)

    def where(self, name):
        return [k for k, (fr, _) in self.st.items() if name in fr['cams']]

    def lift(self, name, u, v, stretch=None, patch=2):
        import pycolmap
        ks = [stretch] if stretch else self.where(name)
        if not ks:
            return None
        fr, pl = self.st[ks[0]]
        c = fr['cams'][name]
        cd = fr['cameras'][str(c['cam'])]
        cam = pycolmap.Camera(model=cd['model'], width=cd['width'], height=cd['height'], params=cd['params'])
        DW, DH = fr['depth_grid']
        d = np.load(os.path.join(self.out, 'depth', name.replace('.jpg', '.npy'))).astype(np.float32)
        sx = cd['width'] / DW
        i, j = int(u / sx), int(v / sx)
        win = d[max(0, j - patch):j + patch + 1, max(0, i - patch):i + patch + 1]
        dn = float(np.median(win))
        gu, gv = (i + 0.5) / DW * 2 - 1, (j + 0.5) / DH * 2 - 1
        k0, k1, k2 = c['coef']
        z = dn * np.exp(k0 + k1 * gu + k2 * gv) * fr['m_per_unit']
        xy = cam.cam_from_img(np.array([[u, v]], float))[0]
        pc = np.array([xy[0], xy[1], 1.0]) * z
        R, t = np.array(c['R']), np.array(c['t'])
        p = R.T @ (pc - t)
        A, b, s = np.array(pl['A']), np.array(pl['b']), pl['scale']
        return np.array([*(A @ p[:2] + b), p[2] * s]), ks[0]

    def camera(self, name):
        ks = self.where(name)
        fr, pl = self.st[ks[0]]
        c = fr['cams'][name]
        A, b, s = np.array(pl['A']), np.array(pl['b']), pl['scale']
        C = np.array(c['C'])
        R = np.array(c['R'])
        fwd = R.T @ [0, 0, 1.0]
        return np.array([*(A @ C[:2] + b), C[2] * s]), np.array([*(A @ fwd[:2]), fwd[2] * s]), ks[0]


if __name__ == '__main__':
    L = Lifter(sys.argv[1])
    for arg in sys.argv[2:]:
        n, uv = arg.split(':')
        u, v = (float(x) for x in uv.split(','))
        r = L.lift(n + '.jpg' if not n.endswith('.jpg') else n, u, v)
        print(arg, 'not in a registered stretch' if r is None else f'{r[0][0]:.3f} {r[0][1]:.3f} {r[0][2]:.3f}  ({r[1]})')
