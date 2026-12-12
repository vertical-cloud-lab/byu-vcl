"""Side-by-side video of the walk and the model rendered from the same solved camera poses.

    python populate/walk_compare.py [POSES.json] [OUT.mp4]      # defaults: populate/sfm_poses.json, populate/walk_compare.mp4

For every frame with a pose (sfm_align.py writes them for whole stretches of the walk): renders the finished room
from that pose (posecheck.mjs, three Chrome workers), then lays out a 1920 x 1080 frame:
    the walk frame (undistorted) | the model from the same pose
    the model's edges over the walk frame | the floor plan with the camera's position and view
and encodes them at FPS (env, default 2) frames per second. Env FRAMES: the walk frames (default /tmp/work/out/images);
RENDER: where the renders go (default /tmp/work/wc).
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from register import K_of  # noqa: E402

FRAMES = os.environ.get('FRAMES', '/tmp/work/out/images')
RDIR = os.environ.get('RENDER', '/tmp/work/wc')
FPS = float(os.environ.get('FPS', 2))
W_ROOM, L_ROOM = 7.858, 9.565


def render(poses_path, names):
    todo = [n for n in names if not os.path.exists(os.path.join(RDIR, n + '.png'))]
    if not todo:
        return
    k = 3
    chunks = [todo[i::k] for i in range(k)]
    env = dict(os.environ, POSES=os.path.relpath(poses_path, HERE))
    procs = [subprocess.Popen(['node', os.path.join(HERE, 'posecheck.mjs'), RDIR, *c], env=env, stdout=subprocess.DEVNULL) for c in chunks if c]
    for p in procs:
        p.wait()


def plan_panel(boxes, poses, upto, cur, size=(960, 540)):
    Wp, Hp = size
    s = min((Wp - 40) / L_ROOM, (Hp - 100) / W_ROOM)          # plan drawn with y (down the page) running left-right
    ox, oy = (Wp - L_ROOM * s) / 2, 60 + (Hp - 80 - W_ROOM * s) / 2
    P = lambda x, y: (int(ox + y * s), int(oy + (W_ROOM - x) * s))   # rotate so the page's long side is horizontal
    img = np.full((Hp, Wp, 3), 248, np.uint8)
    for b in boxes:
        (x0, h0, y0), (x1, h1, y1) = b['box']
        if h1 - h0 < 0.02 or (x1 - x0) * (y1 - y0) > 20:
            continue
        col = (200, 190, 170) if b.get('group') == 'fixture' else (185, 170, 150)
        cv2.rectangle(img, P(x0, y0), P(x1, y1), col, 1)
    cv2.rectangle(img, P(0, 0), P(W_ROOM, L_ROOM), (40, 40, 40), 2)
    pts = [P(poses[n]['plan']['x'], poses[n]['plan']['y']) for n in upto]
    for a, b in zip(pts, pts[1:]):
        cv2.line(img, a, b, (120, 160, 230), 2, cv2.LINE_AA)
    c = poses[cur]
    x, y, hd = c['plan']['x'], c['plan']['y'], np.radians(c['plan']['heading_deg'])
    half = np.radians(c.get('fovX', 2 * np.degrees(np.arctan(640 / c['f']))) / 2)
    tri = [P(x, y)] + [P(x + 3.0 * np.cos(hd + a), y + 3.0 * np.sin(hd + a)) for a in (-half, half)]
    ov = img.copy()
    cv2.fillPoly(ov, [np.array(tri)], (60, 140, 250))
    img = cv2.addWeighted(ov, 0.25, img, 0.75, 0)
    cv2.circle(img, P(x, y), 7, (20, 60, 200), -1, cv2.LINE_AA)
    return img


def label(img, text, sub=None):
    cv2.rectangle(img, (0, 0), (img.shape[1], 40 if sub is None else 64), (30, 30, 30), -1)
    cv2.putText(img, text, (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    if sub:
        cv2.putText(img, sub, (14, 54), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 220, 255), 1, cv2.LINE_AA)
    return img


def main():
    poses_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'sfm_poses.json')
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'walk_compare.mp4')
    poses = json.load(open(poses_path))
    maxp = float(os.environ.get('MAXPITCH', 28))   # close-ups looking down into shelves say little about the layout
    names = sorted((n for n in poses if abs(poses[n]['plan']['pitch_deg']) <= maxp), key=lambda n: (n[-1] != 'B', n))   # phone B's walk, then phone A's
    os.makedirs(RDIR, exist_ok=True)
    render(poses_path, names)
    boxes = json.load(open(os.environ.get('BOXES', '/tmp/work/boxes.json')))
    cdir = os.path.join(RDIR, 'composite')
    os.makedirs(cdir, exist_ok=True)
    k = 0
    for i, n in enumerate(names):
        rp = os.path.join(RDIR, n + '.png')
        if not os.path.exists(rp):
            continue
        K, dist = K_of(n[-1])
        im = cv2.undistort(cv2.imread(os.path.join(FRAMES, n + '.jpg')), K, dist)
        r = cv2.resize(cv2.imread(rp), (1280, 720), interpolation=cv2.INTER_AREA)
        e = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY), (3, 3), 0), 30, 90)
        e = cv2.dilate(e, np.ones((2, 2), np.uint8))
        ov = (im * 0.8).astype(np.uint8)
        ov[e > 0] = (255, 255, 0)
        q = lambda a: cv2.resize(a, (960, 540), interpolation=cv2.INTER_AREA)
        p = poses[n]['plan']
        t = int(n[1:5])
        tl = label(q(im), f'Walk, phone {n[-1]}, {t // 60}:{t % 60:02d}', f'frame {n}')
        tr = label(q(r), 'Model, rendered from the same camera pose', f'x {p["x"]:.2f}  y {p["y"]:.2f}  h {p["h"]:.2f} m, heading {p["heading_deg"]:.0f} deg')
        bl = label(q(ov), "Model's edges over the walk frame")
        br = label(plan_panel(boxes, poses, names[:i + 1], n), 'Camera on the floor plan')
        frame = np.vstack([np.hstack([tl, tr]), np.hstack([bl, br])])
        cv2.imwrite(os.path.join(cdir, f'c{k:05d}.jpg'), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        k += 1
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(cdir, 'c%05d.jpg'),
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-r', '24', '-movflags', '+faststart', out], check=True)
    print(f'{k} frames -> {out}')


if __name__ == '__main__':
    main()
