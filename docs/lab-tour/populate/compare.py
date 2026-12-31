"""Six walk frames beside the populated model rendered from the same solved camera pose: populate/compare.jpg.

    python populate/compare.py [FRAMES_DIR]      # FRAMES_DIR: take 2's frames (default /tmp/work/out/images)

Each model view is rendered by posecheck.mjs from the frame's pose in sfm_poses.json (structure-from-motion aligned
to the plan by sfm_align.py), at that phone's focal length and with its roll, so this checks the layout rather than
an eye-matched view. The walk frame is undistorted with the same lens model. Every frame of the walk with a pose is
in walk_compare.mp4 (walk_compare.py).
"""
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from register import K_of  # noqa: E402

VIEWS = [  # frame, what
    ('t0169_B', 'the island, from the page-right side'),
    ('t0206_B', 'the sink counter and door 154-2'),
    ('t0219_B', "the enclosure's strip door on the sink side"),
    ('t0484_B', 'the whiteboard and run A, from the island'),
    ('t0428_B', 'the arm cell, the blue cabinet and the H2D'),
    ('t0213_A', 'phone A: door 154-2 past the strip door'),
]


def label(img, text, x0):
    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.85, 2)
    cv2.rectangle(img, (x0, 0), (x0 + w + 16, h + 20), (42, 23, 15), -1)
    cv2.putText(img, text, (x0 + 8, h + 9), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (138, 230, 253), 2, cv2.LINE_AA)


def main(frames):
    poses = json.load(open(os.path.join(HERE, 'sfm_poses.json')))
    tmp = tempfile.mkdtemp(prefix='cmp_')
    subprocess.run(['node', os.path.join(HERE, 'posecheck.mjs'), tmp, *[f for f, _ in VIEWS]],
                   env=dict(os.environ, POSES='sfm_poses.json'), check=True, stdout=subprocess.DEVNULL)
    rows = []
    for fr, what in VIEWS:
        K, dist = K_of(fr[-1])
        walk = cv2.resize(cv2.undistort(cv2.imread(os.path.join(frames, fr + '.jpg')), K, dist), (960, 540), interpolation=cv2.INTER_AREA)
        model = cv2.resize(cv2.imread(os.path.join(tmp, fr + '.png')), (960, 540), interpolation=cv2.INTER_AREA)
        p = poses[fr]['plan']
        label(walk, f'walk frame {fr}: {what}', 0)
        label(model, f"the model from the frame's solved pose (x {p['x']:.2f}, y {p['y']:.2f}, h {p['h']:.2f} m)", 0)
        rows.append(np.hstack([walk, model]))
    out = os.path.join(HERE, 'compare.jpg')
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 84])
    print(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/work/out/images')
