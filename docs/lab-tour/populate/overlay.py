"""Pose-matched comparison of walk frames with the model (after register.py and posecheck.mjs).

    python populate/overlay.py RENDERDIR OUTDIR [frame ...]

For each frame: OUTDIR/<frame>_pair.jpg (the undistorted frame | the model from the same pose) and
OUTDIR/<frame>_edges.jpg (the frame with the model's edges drawn over it in cyan).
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


def main():
    rdir, odir, *only = sys.argv[1:]
    os.makedirs(odir, exist_ok=True)
    poses = json.load(open(os.path.join(HERE, os.environ.get('POSES', 'poses.json'))))
    for fr in poses:
        if only and fr not in only:
            continue
        K, dist = K_of(fr[-1])
        im = cv2.undistort(cv2.imread(os.path.join(FRAMES, fr + '.jpg')), K, dist)
        rp = os.path.join(rdir, fr + '.png')
        if not os.path.exists(rp):
            continue
        r = cv2.resize(cv2.imread(rp), (1280, 720), interpolation=cv2.INTER_AREA)
        e = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY), (3, 3), 0), 30, 90)
        e = cv2.dilate(e, np.ones((2, 2), np.uint8))
        ov = (im * 0.85).astype(np.uint8)
        ov[e > 0] = (255, 255, 0)
        cv2.imwrite(os.path.join(odir, fr + '_edges.jpg'), ov, [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(os.path.join(odir, fr + '_pair.jpg'), np.hstack([im, r]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(fr)


if __name__ == '__main__':
    main()
