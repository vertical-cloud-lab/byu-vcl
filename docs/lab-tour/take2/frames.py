"""Pick time-matched, sharp frame pairs from the two phones' videos.

    python take2/frames.py right.mp4 left.mp4 sync.json OUT --every 15

`sync.json` is sync/sync_clicks.py's output for the same two files (phone A
first). The take is cut into windows of `--every` frames of phone A. In each
window it keeps the moment where *both* phones are sharpest, scoring each frame's
Laplacian variance against the median of its neighbourhood so that a dim corner
isn't always rejected. Both frames of that moment are written to OUT/images as
t0001_A.jpg / t0001_B.jpg, so that sorting by name interleaves the phones in time
(COLMAP's sequential matcher relies on that), and OUT/frames.csv records which
video frame and time each came from.
"""
import argparse
import csv
import json
import os

import cv2
import numpy as np
from scipy.ndimage import median_filter


def sharpness(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        out.append(cv2.Laplacian(g, cv2.CV_32F).var())
    cap.release()
    return np.asarray(out), fps


def grab(path, wanted, long_side, dst, tag):
    """Decode once, write the frames whose index is in `wanted` (dict index -> stem)."""
    cap = cv2.VideoCapture(path)
    i = 0
    left = set(wanted)
    while left:
        ok, f = cap.read()
        if not ok:
            break
        if i in left:
            h, w = f.shape[:2]
            s = long_side / max(h, w)
            if s < 1:
                f = cv2.resize(f, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
            cv2.imwrite(os.path.join(dst, f'{wanted[i]}_{tag}.jpg'), f, [cv2.IMWRITE_JPEG_QUALITY, 94])
            left.discard(i)
        i += 1
    cap.release()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('a')
    ap.add_argument('b')
    ap.add_argument('sync')
    ap.add_argument('out')
    ap.add_argument('--every', type=int, default=15, help='one pair per this many frames of A')
    ap.add_argument('--long-side', type=int, default=1280, help='resize frames to this long side, px')
    ap.add_argument('--start', type=float, default=0.0, help='skip this much of A at the start, s')
    ap.add_argument('--end', type=float, default=1e9, help='stop at this time in A, s')
    args = ap.parse_args()

    sync = json.load(open(args.sync))
    off, ppm = sync['offset_s'], sync['drift_ppm']
    sa, fps_a = sharpness(args.a)
    sb, fps_b = sharpness(args.b)
    # Relative sharpness: each frame against the median of the ~10 s around it.
    ra = sa / np.maximum(median_filter(sa, size=301, mode='nearest'), 1e-6)
    rb = sb / np.maximum(median_filter(sb, size=301, mode='nearest'), 1e-6)

    rows, want_a, want_b = [], {}, {}
    first = int(args.start * fps_a)
    last = min(len(sa), int(args.end * fps_a))
    for k, w0 in enumerate(range(first, last - args.every + 1, args.every)):
        best = None
        for i in range(w0, w0 + args.every):
            ta = i / fps_a
            tb = ta + off + ppm * 1e-6 * ta
            j = int(round(tb * fps_b))
            if not 0 <= j < len(sb):
                continue
            score = min(ra[i], rb[j])
            if best is None or score > best[0]:
                best = (score, i, j, ta, tb)
        if best is None:
            continue
        score, i, j, ta, tb = best
        stem = f't{k + 1:04d}'
        want_a[i] = stem
        want_b[j] = stem
        rows.append(dict(stem=stem, frame_a=i, t_a_s=round(ta, 4), frame_b=j, t_b_s=round(tb, 4),
                         sharp_a=round(float(sa[i]), 1), sharp_b=round(float(sb[j]), 1), score=round(float(score), 3)))

    img = os.path.join(args.out, 'images')
    os.makedirs(img, exist_ok=True)
    grab(args.a, want_a, args.long_side, img, 'A')
    grab(args.b, want_b, args.long_side, img, 'B')
    with open(os.path.join(args.out, 'frames.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    np.savez_compressed(os.path.join(args.out, 'sharpness.npz'), a=sa, b=sb)
    print(f'{len(rows)} pairs, {2 * len(rows)} images -> {img}')


if __name__ == '__main__':
    main()
