"""Photo textures for one-of-a-kind flat surfaces (whiteboards, doors, signs, carton faces), cut from the walk frames.

    python populate/phototex.py [name ...]       # reads populate/phototex.json, writes populate/tex/<name>.jpg

Each entry of phototex.json:
  "name": {"frame": "t0065_B", "corners": [[u, v] TL, TR, BR, BL], "size": [w_mm, h_mm], "px_per_mm": 0.5,
           "extra": ["t0081_B", "t0485_B"],   # optional: frames that show the same plane, matched with SIFT and
                                              # warped into the main frame to fill what it doesn't show
           "corners_from": "t0485_B",         # optional: take the corners from that frame instead (mapped through
           "corners_src": [[u, v] x 4],       #   the SIFT homography), for a surface the main frame shows only in part
           "undistort": true}
The surface is rectified to size (w x h mm at px_per_mm). Frames are undistorted with the phone's lens first.
"""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from register import K_of  # noqa: E402

FRAMES = os.environ.get('FRAMES', '/tmp/work/out/images')


def load(fr):
    K, dist = K_of(fr[-1])
    return cv2.undistort(cv2.imread(os.path.join(FRAMES, fr + '.jpg')), K, dist)


def und_pts(fr, pts):
    K, dist = K_of(fr[-1])
    p = cv2.undistortPoints(np.array(pts, float).reshape(-1, 1, 2), K, dist, P=K)
    return p.reshape(-1, 2)


def homography(src_img, dst_img, mask_dst=None):
    sift = cv2.SIFT_create(6000)
    g1, g2 = cv2.cvtColor(src_img, cv2.COLOR_BGR2GRAY), cv2.cvtColor(dst_img, cv2.COLOR_BGR2GRAY)
    k1, d1 = sift.detectAndCompute(g1, None)
    k2, d2 = sift.detectAndCompute(g2, mask_dst)
    m = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    if len(good) < 12:
        return None, 0
    s = np.float32([k1[a.queryIdx].pt for a in good])
    d = np.float32([k2[a.trainIdx].pt for a in good])
    H, inl = cv2.findHomography(s, d, cv2.RANSAC, 4.0)
    return H, int(inl.sum()) if inl is not None else 0


def build(name, e):
    base = load(e['frame'])
    h, w = base.shape[:2]
    corners = und_pts(e['frame'], e['corners']) if 'corners' in e else None
    # a big canvas in the main frame's (undistorted) image space, so content beyond its edges can be filled
    pad = int(e.get('pad', 600))
    T = np.array([[1, 0, pad], [0, 1, pad], [0, 0, 1.0]])
    canvas = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.uint8)
    filled = np.zeros(canvas.shape[:2], np.uint8)
    canvas[pad:pad + h, pad:pad + w] = base
    filled[pad:pad + h, pad:pad + w] = 255
    poly_mask = None
    if corners is not None:
        poly_mask = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(poly_mask, np.clip(corners, -5000, 5000).astype(np.int32), 255)
    for fr in e.get('extra', []):
        img = load(fr)
        H, n = homography(img, base, poly_mask if poly_mask is not None and poly_mask.sum() > 0 else None)
        print(f'  {name}: {fr} -> {e["frame"]}: {n} inliers')
        if H is None or n < 15:
            continue
        if e.get('corners_from') == fr:
            src = und_pts(fr, e['corners_src'])
            corners = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
        warped = cv2.warpPerspective(img, T @ H, (canvas.shape[1], canvas.shape[0]))
        wm = cv2.warpPerspective(np.full(img.shape[:2], 255, np.uint8), T @ H, (canvas.shape[1], canvas.shape[0]))
        wm = cv2.erode(wm, np.ones((9, 9), np.uint8))
        put = (wm > 0) & (filled == 0)
        canvas[put] = warped[put]
        filled[put] = 255
    W_mm, H_mm = e['size']
    ppm = e.get('px_per_mm', 0.5)
    ow, oh = int(round(W_mm * ppm)), int(round(H_mm * ppm))
    dst = np.float32([[0, 0], [ow, 0], [ow, oh], [0, oh]])
    M = cv2.getPerspectiveTransform(np.float32(corners + pad), dst)
    out = cv2.warpPerspective(canvas, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    holes = cv2.warpPerspective(filled, M, (ow, oh)) == 0
    if holes.any():   # anything no frame saw: inpaint from the surroundings
        out = cv2.inpaint(out, holes.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
    if e.get('clean_bottom'):   # things standing in front of a whiteboard (cartons): paint them out with the board's colour
        y0 = int(oh * (1 - e['clean_bottom']))
        hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
        bad = ((hsv[..., 1] > 70) & (hsv[..., 0] < 30)) | (hsv[..., 2] < 110)
        bad[:y0] = False
        bad = cv2.dilate(bad.astype(np.uint8) * 255, np.ones((15, 15), np.uint8))
        board = cv2.medianBlur(out, 5)
        fill = np.median(board[max(0, y0 - 80):y0].reshape(-1, 3), axis=0)
        out[bad > 0] = fill
    for k, v in e.get('adjust', {}).items():
        if k == 'gain':
            out = np.clip(out.astype(np.float32) * v, 0, 255).astype(np.uint8)
    os.makedirs(os.path.join(HERE, 'tex'), exist_ok=True)
    cv2.imwrite(os.path.join(HERE, 'tex', name + '.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(f'{name}: {ow} x {oh} px, {holes.mean() * 100:.1f}% filled in')


def main():
    spec = json.load(open(os.path.join(HERE, 'phototex.json')))
    only = sys.argv[1:]
    for name, e in spec.items():
        if name.startswith('_') or (only and name not in only):
            continue
        build(name, e)


if __name__ == '__main__':
    main()
