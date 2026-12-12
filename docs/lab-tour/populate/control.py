"""Lift clicked pixels into a stretch's metric frame (lift_local) and fit a 2-D map onto the plan (fit). corner_measure.py
uses both for the PiPER corner. As a script it pins whole stretches to the plan from control points: features whose
plan position is known (room corners, door jambs, pilaster and enclosure edges, the pillar), clicked in the frames.

    python populate/control.py OUT populate/control.json [--model affine|similarity]

control.json: {"<stretch>": [{"frame": "t0161_B", "uv": [u, v], "xy": [x, y], "what": "..."}, ...], ...}
Each click is lifted into the stretch's own metric frame through that frame's fitted depth map (one click per
point; the stereo partner isn't needed), then a 2-D map from the stretch to the plan is fitted: a similarity
(turn, shift, scale) with 2 points, or an affine map with 3 or more, which also absorbs the stretch's mild
shear. Heights are scaled by the map's mean scale. Writes OUT/stretch/<name>/plan.json and prints residuals.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))


def lift_local(out, fr, name, u, v, patch=2):
    import pycolmap
    c = fr['cams'][name]
    cd = fr['cameras'][str(c['cam'])]
    cam = pycolmap.Camera(model=cd['model'], width=cd['width'], height=cd['height'], params=cd['params'])
    DW, DH = fr['depth_grid']
    d = np.load(os.path.join(out, 'depth', name.replace('.jpg', '.npy'))).astype(np.float32)
    sx = cd['width'] / DW
    i, j = int(u / sx), int(v / sx)
    dn = float(np.median(d[max(0, j - patch):j + patch + 1, max(0, i - patch):i + patch + 1]))
    gu, gv = (i + 0.5) / DW * 2 - 1, (j + 0.5) / DH * 2 - 1
    k0, k1, k2 = c['coef']
    z = dn * np.exp(k0 + k1 * gu + k2 * gv) * fr['m_per_unit']
    xy = cam.cam_from_img(np.array([[u, v]], float))[0]
    R, t = np.array(c['R']), np.array(c['t'])
    return R.T @ (np.array([xy[0], xy[1], 1.0]) * z - t)


def fit(P, Q, model):
    """2-D map Q ~ A P + b. similarity: A = s R diag(1, -1) (the stretch frame is right-handed, the plan's y runs down)."""
    if model == 'similarity' or len(P) < 3:
        Pm = P * [1, -1]
        pc, qc = Pm.mean(0), Q.mean(0)
        H = (Pm - pc).T @ (Q - qc)
        U, S_, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1] *= -1
            R = Vt.T @ U.T
        s = S_.sum() / ((Pm - pc) ** 2).sum()
        A = s * R @ np.diag([1, -1])
        b = qc - A @ (P.mean(0))
        return A, b
    X = np.concatenate([P, np.ones((len(P), 1))], 1)
    M = np.linalg.lstsq(X, Q, rcond=None)[0]
    return M[:2].T, M[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('control')
    ap.add_argument('--model', default='affine', choices=['affine', 'similarity'])
    a = ap.parse_args()
    C = json.load(open(a.control))
    for name, pts in C.items():
        if name.startswith('_'):
            continue
        d = os.path.join(a.out, 'stretch', name)
        fr = json.load(open(os.path.join(d, 'frame.json')))
        P, Q, Z, rows = [], [], [], []
        for p in pts:
            n = p['frame'] + '.jpg'
            if n not in fr['cams']:
                print(f'  {name}: {n} not in this stretch'); continue
            X = lift_local(a.out, fr, n, *p['uv'])
            P.append(X[:2]); Q.append(p['xy']); Z.append((X[2], p.get('z')))
            rows.append(p)
        P, Q = np.array(P), np.array(Q, float)
        model = a.model if len(P) >= 3 else 'similarity'
        A, b = fit(P, Q, model)
        res = (P @ A.T + b) - Q
        s = float(np.sqrt(abs(np.linalg.det(A))))
        zs = [zq / zp for zp, zq in Z if zq is not None and zp > 0.2]
        zscale = float(np.median(zs)) if zs else s
        json.dump(dict(A=A.tolist(), b=b.tolist(), scale=zscale, xy_scale=s, model=model, n=len(P),
                       residual_m=[round(float(np.hypot(*r)), 3) for r in res]), open(os.path.join(d, 'plan.json'), 'w'), indent=1)
        print(f'{name}: {model} from {len(P)} points, scale {s:.3f} (z {zscale:.3f}); residuals ' +
              ', '.join(f"{r['what']} {np.hypot(*e):.2f} m" for r, e in zip(rows, res)))


if __name__ == '__main__':
    main()
