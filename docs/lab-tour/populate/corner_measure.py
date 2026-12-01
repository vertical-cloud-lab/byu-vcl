"""The PiPER-corner measurement behind inventory.py's H2D bench, blue cabinet, step stool and bin.

    python populate/corner_measure.py OUT        # OUT/stretch/corner from fuse_stretch.py

Four features with known plan positions (the pillar's two front edges from the Facilities plan, and the cell's
E-stop leg and front post from lab.js) were clicked in the corner's frames. Each click is lifted through its frame's
fitted depth into the stretch's own frame, a 2-D similarity maps those four onto the plan, and the same map places
the clicks on things whose position wasn't known. The fit's residuals (0.16-0.29 m) are the measurement's accuracy;
inventory.py rounds the results toward the constraints the frames make obvious (the bench clears the pillar).
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import fit, lift_local  # noqa: E402

KNOWN = [  # frame, pixel (1280 x 720), plan (x, y) in m, what
    ('t0427_B', (628, 300), (1.424, 3.617), 'pillar, front-left edge'),
    ('t0427_B', (846, 260), (1.904, 3.617), 'pillar, front-right edge'),
    ('t0415_B', (515, 330), (1.24, 4.26), "cell's E-stop leg"),
    ('t0427_B', (338, 450), (1.265, 4.235), "cell's front post"),
]
UNKNOWN = [
    ('t0415_B', (800, 385), 'H2D, front-left foot'), ('t0419_B', (622, 585), 'H2D, front-right foot'),
    ('t0415_B', (708, 318), 'H2D bench, front-left corner of the top'), ('t0415_B', (548, 470), 'blue cabinet, front-left foot'),
    ('t0415_B', (575, 500), 'step stool'), ('t0415_B', (610, 440), 'translucent bin'), ('t0415_B', (1180, 420), 'white printed stand'),
    ('t0419_B', (1180, 600), 'tall carton'),
]


def main(out):
    fr = json.load(open(os.path.join(out, 'stretch', 'corner', 'frame.json')))
    P = np.array([lift_local(out, fr, n + '.jpg', *uv)[:2] for n, uv, _, _ in KNOWN])
    Q = np.array([k[2] for k in KNOWN])
    A, b = fit(P, Q, 'similarity')
    res = np.hypot(*((P @ A.T + b) - Q).T)
    print('similarity from 4 known points, residuals ' + ', '.join(f'{k[3]} {r:.2f} m' for k, r in zip(KNOWN, res)))
    rows = []
    for n, uv, what in UNKNOWN:
        q = A @ lift_local(out, fr, n + '.jpg', *uv)[:2] + b
        rows.append(dict(what=what, frame=n, plan_m=[round(float(q[0]), 2), round(float(q[1]), 2)]))
        print(f'{what:40s} plan x = {q[0]:.2f}, y = {q[1]:.2f}')
    json.dump(dict(residuals_m=[round(float(r), 2) for r in res], points=rows), open(os.path.join(out, 'corner_measure.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
