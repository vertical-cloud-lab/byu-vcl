"""Put a real frame beside the populated model seen from the same phone pose, to check the layout by eye.

    python populate/match_views.py OUT populate/matches.json populate/compare.jpg

matches.json: [{"frame": "t0485_B", "phone": "B", "points": [[x, y, z, u, v], ...], "what": "..."}, ...] with x, y in plan metres
(x right of the page-left wall, y down from the page-top wall), z up from the floor, and (u, v) the pixel in the 1280 x 720
frame. The phone's focal length and k1 come from sfm2.py (sparse_fixed/0); its pose from cv2.solvePnP on those points.
The model is rendered from that pose by ../scene/populate.html?mode=full (LAB.viewM), at the phone's own field of view.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))


def main(out, spec, dst):
    import pycolmap
    rec = pycolmap.Reconstruction(os.path.join(out, 'sparse_fixed', '0'))
    cams = {}
    for im in rec.images.values():
        tag = im.name[-5]
        cams.setdefault(tag, rec.cameras[im.camera_id])
    M = json.load(open(spec))
    poses, report = [], []
    for m in M:
        cam = cams[m['phone']]
        f, cx, cy, k1 = cam.params
        P = np.array(m['points'], float)
        X = np.ascontiguousarray(np.stack([P[:, 0], P[:, 2], P[:, 1]], 1))   # three.js world: X = x, Y = up, Z = y
        uv = np.ascontiguousarray(P[:, 3:5])
        K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]])
        dist = np.array([k1, 0, 0, 0, 0.0])
        ok, rvec, tvec = cv2.solvePnP(X, uv, K, dist, flags=cv2.SOLVEPNP_SQPNP)
        ok, rvec, tvec = cv2.solvePnP(X, uv, K, dist, rvec, tvec, True, flags=cv2.SOLVEPNP_ITERATIVE)
        R = cv2.Rodrigues(rvec)[0]
        proj = cv2.projectPoints(X, rvec, tvec, K, dist)[0][:, 0]
        err = np.linalg.norm(proj - uv, axis=1)
        C = (-R.T @ tvec).ravel()
        cols = [R[0].tolist(), (-R[1]).tolist(), (-R[2]).tolist()]
        fov = float(np.degrees(2 * np.arctan(cy / f)))
        poses.append(dict(frame=m['frame'], pos=C.tolist(), cols=cols, fov=fov))
        report.append(f"{m['frame']}: phone at plan ({C[0]:.2f}, {C[2]:.2f}), {C[1]:.2f} m up; {len(P)} points, reprojection rms {np.sqrt((err ** 2).mean()):.1f} px (max {err.max():.1f})")
        print(report[-1])
    json.dump(poses, open('/tmp/match_poses.json', 'w'))
    subprocess.run(['node', os.path.join(HERE, 'match_render.mjs'), '/tmp/match_poses.json', '/tmp/match_'], check=True)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    rows = []
    for k, m in enumerate(M):
        a = Image.open(os.path.join(out, 'images', m['frame'] + '.jpg')).convert('RGB').resize((960, 540))
        b = Image.open(f'/tmp/match_{k}.png').convert('RGB').resize((960, 540))
        row = Image.new('RGB', (1920, 540))
        row.paste(a, (0, 0)); row.paste(b, (960, 0))
        d = ImageDraw.Draw(row)
        for x0, txt in ((0, f"real frame {m['frame']}  ({m['what']})"), (960, 'model, from the pose solved on that frame')):
            d.rectangle([x0, 0, x0 + 12 + d.textlength(txt, font=font), 38], fill=(15, 23, 42))
            d.text((x0 + 6, 4), txt, fill=(253, 230, 138), font=font)
        rows.append(row)
    sheet = Image.new('RGB', (1920, 540 * len(rows)))
    for k, r in enumerate(rows):
        sheet.paste(r, (0, 540 * k))
    sheet.save(dst, quality=85)
    json.dump(dict(poses=poses, report=report), open(os.path.splitext(dst)[0] + '.json', 'w'), indent=1)
    print(dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
