"""What moved on 3 December, beside the walk frames that moved it: populate/moved.jpg.

    python populate/moved.py BEFORE_PLAN AFTER_PLAN FRAMES_DIR [OUT]
    # e.g. git show 7d22170:docs/lab-tour/populate/plan.png > /tmp/before.png
    #      python populate/moved.py /tmp/before.png populate/plan.png /tmp/work/out/images

Top: the back wall of the enclosure (t0309_B, t0310_B, t0349_B) and the plan there, before and after the atomizer
moved. Bottom: the entrance (t0503_B, t0499_B) and the plan there, with the arc the entrance door's leaf sweeps.
plan.png is 1920 x 1080 with the room's inside at 104.3 px/m from (549.5, 41.5) px.
"""
import os
import sys

import cv2
import numpy as np

S, X0, Y0 = 104.3, 549.5, 41.5        # plan.png: px per m, and the room's inside corner (x = 0, y = 0)
HINGE, LEAF = (3.109, 9.565), 1.158   # the entrance door (scene/lab.js doors[2]): hinge and leaf length, m


def px(x, y):
    return int(round(X0 + S * x)), int(round(Y0 + S * y))


def label(img, text, x0=0, y0=0, scale=0.8):
    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
    cv2.rectangle(img, (x0, y0), (x0 + w + 16, y0 + h + 20), (42, 23, 15), -1)
    cv2.putText(img, text, (x0 + 8, y0 + h + 9), cv2.FONT_HERSHEY_SIMPLEX, scale, (138, 230, 253), 2, cv2.LINE_AA)


def crop(plan, x0, y0, x1, y1, arc=False):
    img = plan.copy()
    if arc:   # the door's sweep: closed along the wall, open at 90 degrees into the room
        c = px(*HINGE)
        r = int(round(S * LEAF))
        cv2.ellipse(img, c, (r, r), 0, 270, 360, (0, 140, 255), 3, cv2.LINE_AA)
        cv2.line(img, c, px(HINGE[0], HINGE[1] - LEAF), (0, 140, 255), 3, cv2.LINE_AA)
        cv2.line(img, c, px(HINGE[0] + LEAF, HINGE[1]), (0, 140, 255), 3, cv2.LINE_AA)
    (a, b), (c, d) = px(x0, y0), px(x1, y1)
    return img[b:d, a:c]


def fit(img, w=None, h=None):
    if w is not None:
        return cv2.resize(img, (w, int(round(img.shape[0] * w / img.shape[1]))), interpolation=cv2.INTER_AREA)
    return cv2.resize(img, (int(round(img.shape[1] * h / img.shape[0])), h), interpolation=cv2.INTER_AREA)


def frame(frames, name, what, w=640):
    img = fit(cv2.imread(os.path.join(frames, name + '.jpg')), w=w)
    label(img, f'{name}: {what}', scale=0.55)
    return img


def main(before_path, after_path, frames, out):
    before, after = cv2.imread(before_path), cv2.imread(after_path)
    W = 1920
    # the enclosure's back wall
    top = np.hstack([frame(frames, 't0309_B', 'pump, cylinders, the corner'), frame(frames, 't0310_B', 'atomizer, then the cylinders'),
                     frame(frames, 't0349_B', 'the drops, then the atomizer')])
    pair = []
    for plan, what in ((before, 'before (2 Dec): the atomizer in front of the drops'), (after, 'now: beside the cylinders, as the frames show')):
        img = fit(crop(plan, -0.05, -0.05, 5.3, 2.15), w=W // 2)
        label(img, what, scale=0.7)
        pair.append(img)
    enc = np.vstack([top, np.hstack(pair)])
    # the entrance
    left = np.vstack([frame(frames, 't0503_B', 'along CB158 from the room'), frame(frames, 't0499_B', 'the floor at the door')])
    pair = []
    for plan, what in ((before, 'before: in the door sweep'), (after, 'now: along CB158, clear of it')):
        img = fit(crop(plan, 2.45, 6.95, 4.75, 9.62, arc=True), h=left.shape[0])
        label(img, what, scale=0.7)
        pair.append(img)
    ent = np.hstack([left] + pair)
    ent = np.hstack([ent, np.full((ent.shape[0], W - ent.shape[1], 3), 255, np.uint8)]) if ent.shape[1] < W else fit(ent, w=W)
    gap = np.full((12, W, 3), 255, np.uint8)
    cv2.imwrite(out, np.vstack([enc, gap, ent]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out)


if __name__ == '__main__':
    main(*sys.argv[1:4], sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moved.jpg'))
