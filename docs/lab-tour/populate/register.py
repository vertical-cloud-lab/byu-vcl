"""Solve walk frames' camera poses in plan coordinates from landmarks of known position (PnP).

    python populate/register.py                 # reads populate/landmarks.json, writes populate/poses.json

landmarks.json: {"t0489_B": [[u, v, x, h, y, "what"], ...], ...}: pixel (u, v) in the 1280 x 720 frame,
plan position x (m, right of the page-left wall), y (m, down the page) and height h (m above the floor).
Each phone's lens is the one the camera path solved (vp_focal.json agrees): f = 1037.95 px (A, right hand) and
1055.92 px (B, left hand) at 1280 x 720, principal point at the centre, radial k1 0.021 / 0.015.
World axes are three.js's as in populate.js: X = x, Y = h (up), Z = y.
"""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LENS = {'A': (1037.95, 0.021), 'B': (1055.92, 0.015)}
W_IMG, H_IMG = 1280, 720


def K_of(phone):
    f, k1 = LENS[phone]
    return np.array([[f, 0, W_IMG / 2], [0, f, H_IMG / 2], [0, 0, 1.0]]), np.array([k1, 0, 0, 0, 0.0])


def solve(pts, phone):
    K, dist = K_of(phone)
    obj = np.array([[p[2], p[3], p[4]] for p in pts], float)
    img = np.array([[p[0], p[1]] for p in pts], float)
    best = None
    for flag in (cv2.SOLVEPNP_SQPNP, cv2.SOLVEPNP_EPNP, cv2.SOLVEPNP_ITERATIVE):
        try:
            ok, rv, tv = cv2.solvePnP(obj, img, K, dist, flags=flag)
        except cv2.error:
            continue
        if not ok:
            continue
        rv, tv = cv2.solvePnPRefineLM(obj, img, K, dist, rv, tv)
        proj, _ = cv2.projectPoints(obj, rv, tv, K, dist)
        res = np.linalg.norm(proj[:, 0] - img, axis=1)
        R, _ = cv2.Rodrigues(rv)
        C = (-R.T @ tv).ravel()
        if (R @ (obj - C).T)[2].min() <= 0:      # every landmark must be in front of the camera
            continue
        if best is None or res.mean() < best[2].mean():
            best = (R, C, res, proj[:, 0])
    return best


def main():
    lm = json.load(open(os.path.join(HERE, 'landmarks.json')))
    out = {}
    for frame, pts in lm.items():
        if frame.startswith('_'):
            continue
        phone = frame[-1]
        f, _ = LENS[phone]
        best = solve(pts, phone)
        if best is None:
            print(frame, 'no solution')
            continue
        R, C, res, proj = best
        fwd = R[2]                     # camera z (forward) in world
        up = -R[1]                     # camera -y (up) in world
        yaw = np.degrees(np.arctan2(fwd[2], fwd[0]))
        pitch = np.degrees(np.arcsin(fwd[1]))
        roll = np.degrees(np.arctan2(-R[0][1], R[1][1]))
        out[frame] = dict(phone=phone, f=f, fovY=float(np.degrees(2 * np.arctan(H_IMG / 2 / f))),
                          pos=[round(float(v), 4) for v in C], R=[[round(float(v), 6) for v in r] for r in R],
                          plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3),
                                    heading_deg=round(float(yaw), 1), pitch_deg=round(float(pitch), 1)),
                          residual_px=dict(mean=round(float(res.mean()), 1), max=round(float(res.max()), 1)),
                          points=[dict(what=p[5] if len(p) > 5 else '', uv=[p[0], p[1]], reproj=[round(float(a), 1) for a in q],
                                       err=round(float(e), 1)) for p, q, e in zip(pts, proj, res)])
        print(f'{frame}: camera at x {C[0]:.2f}  y {C[2]:.2f}  h {C[1]:.2f} m, heading {yaw:.0f} deg, pitch {pitch:.0f}, '
              f'residual {res.mean():.1f} px mean / {res.max():.1f} max ({len(pts)} points)')
        for p, e in zip(pts, res):
            if e > 8:
                print(f'    {e:5.1f} px  {p[5] if len(p) > 5 else p[:5]}')
    json.dump(out, open(os.path.join(HERE, 'poses.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
