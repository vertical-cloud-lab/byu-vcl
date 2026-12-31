"""Solve camera poses of short frames in plan coordinates from room features of known position.

    python electrical/register.py              # reads electrical/landmarks.json, writes electrical/poses.json

The automatic structure-from-motion solves failed for the shorts (README, "Camera poses"), so a few key frames are
posed the way populate/register.py posed walk frames: by hand-picked pixels on features whose plan position is known
(door 154-2's frame, the enclosure's corner and strip door, the sink counter...). landmarks.json maps a frame
(UZ6DOAEWNPg_t024767: short, then milliseconds) to a list of observations, each a pixel (u, v) in the 1080 x 1920
portrait frame and either
  - a point:  [u, v, x, h, y, "what"]                                (plan x, height h, plan y in meters), or
  - a line:   {"uv": [u, v], "line": [[x, h, y], [x, h, y]], "what": ...}   the pixel lies somewhere on that 3-D line.
Unlike the walk's two phones, the shorts' lens is not calibrated, so the focal length is solved too, with a weak
prior of 820 +- 120 px: vanishing points of the door frame and the block courses in tiKVW2-SjcM_t089167 and _t092633
put it at 800-920 px, about half the walk phones' 1038-1056 px at 1280 wide (1560-1584 px at 1920). A prior of
1600 px, the walk's lens, gave solves with the camera inside a wall or outside the room. Other priors: camera height
1.5 +- 0.5 m (hand-held) and nothing on roll (the phone is often tilted). Principal point at the center, no distortion.
World axes as in populate.js: X = x, Y = h (up), Z = y. R is OpenCV world-to-camera, as in populate/poses.json.
"""
import json
import os
import sys

import cv2
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
W_IMG, H_IMG = 1080, 1920
F_PRIOR, F_SD = 820.0, 120.0
H_PRIOR, H_SD = 1.5, 0.5


def parse(obs):
    pts, lines = [], []
    for o in obs:
        if isinstance(o, dict):
            lines.append((np.array(o['uv'], float), np.array(o['line'][0], float), np.array(o['line'][1], float), o.get('what', '')))
        else:
            pts.append((np.array(o[:2], float), np.array(o[2:5], float), o[5] if len(o) > 5 else ''))
    return pts, lines


def R_of(p):   # p = (yaw, pitch, roll): camera forward from yaw/pitch, then roll about it (as populate/register.py)
    yaw, pitch, roll = p
    f = np.array([np.cos(pitch) * np.cos(yaw), np.sin(pitch), np.cos(pitch) * np.sin(yaw)])
    r0 = np.cross(f, [0, 1, 0]); r0 /= np.linalg.norm(r0)
    d0 = np.cross(f, r0)
    r = np.cos(roll) * r0 + np.sin(roll) * d0
    d = np.cross(f, r)
    return np.stack([r, d, f])


def K_of(f):
    return np.array([[f, 0, W_IMG / 2], [0, f, H_IMG / 2], [0, 0, 1.0]])


def project(R, C, X, f):
    rv, _ = cv2.Rodrigues(R)
    uv, _ = cv2.projectPoints(np.asarray(X, float).reshape(-1, 3), rv, -R @ C, K_of(f), None)
    return uv.reshape(-1, 2)


def residuals(q, pts, lines, prior=True):
    R, C, f = R_of(q[:3]), q[3:6], q[6]
    res = []
    for uv, X, _ in pts:
        res.extend(project(R, C, X, f)[0] - uv)
    for uv, A, B, _ in lines:
        a, b = project(R, C, [A, B], f)
        d = b - a
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
        res.append(float((uv - a) @ n))
    if prior:
        res.append((f - F_PRIOR) / F_SD * 3.0)
        res.append((C[1] - H_PRIOR) / H_SD * 3.0)
    return np.array(res)


def solve(obs):
    pts, lines = parse(obs)
    allX = [X for _, X, _ in pts] + [(A + B) / 2 for _, A, B, _ in lines]
    ctr = np.mean(allX, axis=0)
    best = None
    for yaw in np.radians(np.arange(-180, 180, 20)):
        for back in (1.2, 2.5, 4.0):
            for roll in np.radians((-20, 0, 20)):
                fw = np.array([np.cos(yaw), 0, np.sin(yaw)])
                C0 = ctr - back * fw
                C0[1] = H_PRIOR
                q0 = np.array([yaw, np.radians(5), roll, *C0, F_PRIOR])
                try:
                    r = least_squares(residuals, q0, args=(pts, lines), loss='soft_l1', f_scale=8.0, max_nfev=600)
                except Exception:
                    continue
                R, C = R_of(r.x[:3]), r.x[3:6]
                if r.x[6] < 600 or any((R @ (X - C))[2] <= 0.2 for X in allX):
                    continue
                cost = np.sum(r.fun ** 2)
                if best is None or cost < best[0]:
                    best = (cost, r.x)
    if best is None:
        return None
    q = best[1]
    return R_of(q[:3]), q[3:6], q[6], residuals(q, pts, lines, prior=False), pts, lines


def main(only=None):
    lm = json.load(open(os.path.join(HERE, 'landmarks.json')))
    path = os.path.join(HERE, 'poses.json')
    out = json.load(open(path)) if os.path.exists(path) else {}
    out.setdefault('poses', {})
    out['_note'] = ('Short frames posed from hand-picked room features (electrical/register.py, landmarks.json). '
                    'pos = camera center [x, h, y] in plan meters, R = OpenCV world-to-camera, f in pixels at 1080 x 1920.')
    for frame, obs in lm.items():
        if frame.startswith('_') or (only and frame not in only):
            continue
        sol = solve(obs)
        if sol is None:
            print(frame, 'no solution')
            continue
        R, C, f, res, pts, lines = sol
        errs = list(np.hypot(res[0:2 * len(pts):2], res[1:2 * len(pts):2])) + list(np.abs(res[2 * len(pts):]))
        whats = [w for _, _, w in pts] + [w for *_, w in lines]
        fwd = R[2]
        yaw, pitch = np.degrees(np.arctan2(fwd[2], fwd[0])), np.degrees(np.arcsin(fwd[1]))
        roll = np.degrees(np.arctan2(R[0][1], -R[1][1]))
        out['poses'][frame] = dict(
            f=round(float(f), 1), fovY=round(float(np.degrees(2 * np.arctan(H_IMG / 2 / f))), 2),
            pos=[round(float(v), 4) for v in C], R=[[round(float(v), 6) for v in r] for r in R],
            plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3),
                      heading_deg=round(float(yaw), 1), pitch_deg=round(float(pitch), 1), roll_deg=round(float(roll), 1)),
            residual_px=dict(mean=round(float(np.mean(errs)), 1), max=round(float(np.max(errs)), 1)),
            observations=[dict(what=w, err_px=round(float(e), 1)) for w, e in zip(whats, errs)])
        print(f'{frame}: camera at x {C[0]:.2f}  y {C[2]:.2f}  h {C[1]:.2f} m, heading {yaw:.0f}, pitch {pitch:.0f}, '
              f'roll {roll:.1f} deg, f {f:.0f} px; residual {np.mean(errs):.1f} px mean / {np.max(errs):.1f} max '
              f'({len(errs)} observations)')
        for w, e in zip(whats, errs):
            if e > 10:
                print(f'    {e:5.1f} px  {w}')
    json.dump(out, open(path, 'w'), indent=1)


def ray_hit(pose, u, v, axis, value):
    """Where pixel (u, v)'s ray meets the plane world[axis] = value (axis 0: x, 1: height, 2: y)."""
    R, C, f = np.array(pose['R']), np.array(pose['pos']), pose['f']
    d = R.T @ np.array([(u - W_IMG / 2) / f, (v - H_IMG / 2) / f, 1.0])
    return C + (value - C[axis]) / d[axis] * d


if __name__ == '__main__':
    main(sys.argv[1:] or None)
