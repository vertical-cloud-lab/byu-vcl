"""Each phone's focal length from the room's right angles, independently of the camera-path solve.

    python populate/vp_focal.py OUT [--per-phone 150]

In a room of block walls, door frames, benches and shelves, most long straight edges run along three perpendicular
directions. In one frame, the vanishing points v1, v2 of two perpendicular directions satisfy
(v1 - c) · (v2 - c) = -f² for a camera with principal point c and square pixels, so every frame that shows two
finite vanishing points gives its own estimate of f. Line segments come from OpenCV's LSD on the sharpest frames
of each phone (frames.csv), corrected for the k1 that sfm2.py solved, and the vanishing points from RANSAC over
segment pairs. The median over frames is each phone's estimate. Writes OUT/vp_focal.json.
"""
import argparse
import csv
import json
import os

import cv2
import numpy as np


def segments(path, k1, f0):
    g = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    lsd = cv2.createLineSegmentDetector()
    L = lsd.detect(g)[0]
    if L is None:
        return np.zeros((0, 4))
    L = L.reshape(-1, 4)
    L = L[np.hypot(L[:, 2] - L[:, 0], L[:, 3] - L[:, 1]) > 45]
    # undo the small radial distortion (SIMPLE_RADIAL, normalised by f0), principal point at the image centre
    P = L.reshape(-1, 2) - [640, 360]
    r2 = (P ** 2).sum(1) / f0 ** 2
    P = P / (1 + k1 * r2)[:, None]
    return P.reshape(-1, 4)


def vps(S, rng, iters=1500, tol_deg=1.2):
    """Sequential RANSAC: up to three vanishing points, each with its inlier segments."""
    out = []
    a = np.concatenate([S[:, :2], np.ones((len(S), 1))], 1)
    b = np.concatenate([S[:, 2:], np.ones((len(S), 1))], 1)
    lines = np.cross(a, b)
    mid = (S[:, :2] + S[:, 2:]) / 2
    dirs = S[:, 2:] - S[:, :2]
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    alive = np.ones(len(S), bool)
    for _ in range(3):
        idx = np.nonzero(alive)[0]
        if len(idx) < 8:
            break
        best = None
        for _ in range(iters):
            i, j = rng.choice(idx, 2, replace=False)
            v = np.cross(lines[i], lines[j])
            if abs(v[2]) < 1e-9:
                vd = np.array([v[0], v[1]])            # vanishing direction at infinity
                to = np.tile(vd / (np.linalg.norm(vd) + 1e-12), (len(idx), 1))
            else:
                vp = v[:2] / v[2]
                to = vp - mid[idx]
                to /= np.linalg.norm(to, axis=1, keepdims=True) + 1e-12
            cosang = np.abs((to * dirs[idx]).sum(1))
            inl = idx[cosang > np.cos(np.radians(tol_deg))]
            if best is None or len(inl) > len(best[1]):
                best = (v, inl)
        v, inl = best
        if len(inl) < 8:
            break
        # least squares refinement: the point nearest to all inlier lines
        A = lines[inl] / np.linalg.norm(lines[inl][:, :2], axis=1, keepdims=True)
        _, _, Vt = np.linalg.svd(A)
        v = Vt[-1]
        out.append((v, len(inl)))
        alive[inl] = False
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--per-phone', type=int, default=150)
    a = ap.parse_args()
    import pycolmap
    rec = pycolmap.Reconstruction(os.path.join(a.out, 'sparse', '0'))
    cam = {}
    for im in rec.images.values():
        cam.setdefault(im.name[-5], rec.cameras[im.camera_id].params)
    rows = list(csv.DictReader(open(os.path.join(a.out, 'frames.csv'))))
    rng = np.random.default_rng(0)
    res = {}
    for tag, key in (('A', 'sharp_a'), ('B', 'sharp_b')):
        f_sfm, _, _, k1 = cam[tag]
        best = sorted(rows, key=lambda r: -float(r[key]))[:a.per_phone]
        fs = []
        for r in best:
            S = segments(os.path.join(a.out, 'images', f"{r['stem']}_{tag}.jpg"), k1, f_sfm)
            V = vps(S, rng)
            cands = []
            for i in range(len(V)):
                for j in range(i + 1, len(V)):
                    (v1, n1), (v2, n2) = V[i], V[j]
                    if abs(v1[2]) < 1e-9 or abs(v2[2]) < 1e-9:
                        continue
                    p1, p2 = v1[:2] / v1[2], v2[:2] / v2[2]
                    if np.linalg.norm(p1) > 8000 or np.linalg.norm(p2) > 8000:
                        continue                      # nearly parallel to the image: no leverage on f
                    f2 = -(p1 @ p2)
                    if f2 > 0:
                        cands.append((min(n1, n2), float(np.sqrt(f2))))
            if cands:
                fs.append(max(cands)[1])
        fs = np.array([f for f in fs if 500 < f < 2000])
        q1, q3 = np.percentile(fs, [25, 75])
        res[tag] = dict(frames=len(best), estimates=int(len(fs)), median_px=round(float(np.median(fs)), 1),
                        iqr_px=[round(float(q1), 1), round(float(q3), 1)], sfm_px=round(float(f_sfm), 1))
        print(f"phone {tag}: {len(fs)} frames with two finite perpendicular vanishing points -> f = {np.median(fs):.0f} px "
              f"(interquartile {q1:.0f}-{q3:.0f}); camera-path solve {f_sfm:.0f} px")
    json.dump(res, open(os.path.join(a.out, 'vp_focal.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
