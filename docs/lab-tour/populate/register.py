"""Solve walk frames' camera poses in plan coordinates from features of known position.

    python populate/register.py                 # reads populate/landmarks.json, writes populate/poses.json

landmarks.json maps a frame (t0489_B: moment 489, phone B) to a list of observations, each a pixel (u, v) in the
1280 x 720 frame and either
  - a point:  [u, v, x, h, y, "what"]                      (plan x, height h, plan y in metres), or
  - a line:   {"uv": [u, v], "line": [[x, h, y], [x, h, y]], "what": ...}   the pixel lies somewhere on that 3-D line
                (a floor-wall junction, a door jamb, a wall corner, a bench's front edge...).
The solver minimises the reprojection error of all of them, plus two weak priors that hold for the walk (both
phones were held roughly level, at chest height): camera height 1.45 +- 0.3 m and roll 0 +- 6 degrees. It tries
many starting headings and keeps the best solution with every point in front of the camera.
Lenses (from the camera path; vp_focal.json agrees): f = 1037.95 px (A, right hand), 1055.92 px (B, left hand)
at 1280 x 720, principal point at the centre, radial k1 0.021 / 0.015. World axes as in populate.js:
X = x, Y = h (up), Z = y.
"""
import json
import os

import cv2
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
LENS = {'A': (1037.95, 0.021), 'B': (1055.92, 0.015)}
W_IMG, H_IMG = 1280, 720
H_PRIOR, H_SD, ROLL_SD = 1.45, 0.3, np.radians(6)


def K_of(phone):
    f, k1 = LENS[phone]
    return np.array([[f, 0, W_IMG / 2], [0, f, H_IMG / 2], [0, 0, 1.0]]), np.array([k1, 0, 0, 0, 0.0])


def parse(obs):
    pts, lines = [], []
    for o in obs:
        if isinstance(o, dict):
            lines.append((np.array(o['uv'], float), np.array(o['line'][0], float), np.array(o['line'][1], float), o.get('what', '')))
        else:
            pts.append((np.array(o[:2], float), np.array(o[2:5], float), o[5] if len(o) > 5 else ''))
    return pts, lines


def R_of(p):   # p = (yaw, pitch, roll): camera forward from yaw/pitch, then roll about it
    yaw, pitch, roll = p
    f = np.array([np.cos(pitch) * np.cos(yaw), np.sin(pitch), np.cos(pitch) * np.sin(yaw)])
    r0 = np.cross(f, [0, 1, 0]); r0 /= np.linalg.norm(r0)        # level right vector
    d0 = np.cross(f, r0)                                         # camera "down" (y) when level
    r = np.cos(roll) * r0 + np.sin(roll) * d0
    d = np.cross(f, r)
    return np.stack([r, d, f])


def project(R, C, X, K, dist):
    rv, _ = cv2.Rodrigues(R)
    uv, _ = cv2.projectPoints(np.asarray(X, float).reshape(-1, 3), rv, -R @ C, K, dist)
    return uv.reshape(-1, 2)


def residuals(q, pts, lines, K, dist, prior=True):
    R, C = R_of(q[:3]), q[3:]
    res = []
    for uv, X, _ in pts:
        res.extend(project(R, C, X, K, dist)[0] - uv)
    for uv, A, B, _ in lines:
        a, b = project(R, C, [A, B], K, dist)
        d = b - a
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
        res.append(float((uv - a) @ n))
    if prior:
        res.append((C[1] - H_PRIOR) / H_SD * 3.0)       # ~3 px per standard deviation
        res.append(q[2] / ROLL_SD * 3.0)
    return np.array(res)


def solve(obs, phone):
    K, dist = K_of(phone)
    pts, lines = parse(obs)
    allX = [X for _, X, _ in pts] + [(A + B) / 2 for _, A, B, _ in lines]
    ctr = np.mean(allX, axis=0)
    best = None
    for yaw in np.radians(np.arange(-180, 180, 20)):
        for back in (2.5, 4.5):
            f = np.array([np.cos(yaw), 0, np.sin(yaw)])
            C0 = ctr - back * f
            C0[1] = H_PRIOR
            q0 = np.array([yaw, np.radians(-8), 0.0, *C0])
            try:
                r = least_squares(residuals, q0, args=(pts, lines, K, dist), loss='soft_l1', f_scale=6.0, max_nfev=400)
            except Exception:
                continue
            R, C = R_of(r.x[:3]), r.x[3:]
            if any((R @ (X - C))[2] <= 0.2 for X in allX):
                continue
            cost = np.sum(r.fun ** 2)
            if best is None or cost < best[0]:
                best = (cost, r.x)
    if best is None:
        return None
    q = best[1]
    return R_of(q[:3]), q[3:], residuals(q, pts, lines, K, dist, prior=False), pts, lines


def main():
    lm = json.load(open(os.path.join(HERE, 'landmarks.json')))
    out = {}
    for frame, obs in lm.items():
        if frame.startswith('_'):
            continue
        phone = frame[-1]
        f, _ = LENS[phone]
        sol = solve(obs, phone)
        if sol is None:
            print(frame, 'no solution')
            continue
        R, C, res, pts, lines = sol
        errs = list(np.hypot(res[0:2 * len(pts):2], res[1:2 * len(pts):2])) + list(np.abs(res[2 * len(pts):]))
        whats = [w for _, _, w in pts] + [w for *_, w in lines]
        fwd = R[2]
        yaw, pitch = np.degrees(np.arctan2(fwd[2], fwd[0])), np.degrees(np.arcsin(fwd[1]))
        roll = np.degrees(np.arctan2(R[0][1], -R[1][1]))
        out[frame] = dict(phone=phone, f=f, fovY=float(np.degrees(2 * np.arctan(H_IMG / 2 / f))),
                          pos=[round(float(v), 4) for v in C], R=[[round(float(v), 6) for v in r] for r in R],
                          plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3),
                                    heading_deg=round(float(yaw), 1), pitch_deg=round(float(pitch), 1), roll_deg=round(float(roll), 1)),
                          residual_px=dict(mean=round(float(np.mean(errs)), 1), max=round(float(np.max(errs)), 1)),
                          observations=[dict(what=w, err_px=round(float(e), 1)) for w, e in zip(whats, errs)])
        print(f'{frame}: camera at x {C[0]:.2f}  y {C[2]:.2f}  h {C[1]:.2f} m, heading {yaw:.0f}, pitch {pitch:.0f}, roll {roll:.1f} deg; '
              f'residual {np.mean(errs):.1f} px mean / {np.max(errs):.1f} max ({len(errs)} observations)')
        for w, e in zip(whats, errs):
            if e > 8:
                print(f'    {e:5.1f} px  {w}')
    json.dump(out, open(os.path.join(HERE, 'poses.json'), 'w'), indent=1)


def ray_hit(frame_pose, u, v, axis, value):
    """Where the pixel (u, v)'s ray meets the plane world[axis] = value (axis 0: x, 1: height, 2: y)."""
    K, dist = K_of(frame_pose['phone'])
    R, C = np.array(frame_pose['R']), np.array(frame_pose['pos'])
    p = cv2.undistortPoints(np.array([[[u, v]]], float), K, dist)[0, 0]
    d = R.T @ np.array([p[0], p[1], 1.0])
    return C + (value - C[axis]) / d[axis] * d


if __name__ == '__main__':
    main()
