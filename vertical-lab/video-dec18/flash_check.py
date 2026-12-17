"""A photosensitive-flash check for a finished video (issue 577), after WCAG 2.x success criterion 2.3.1
("Three Flashes or Below Threshold"): no more than three general flashes in any one second over more than a quarter
of a 10-degree field.

A general flash is a pair of opposing changes in relative luminance of 0.1 or more (of the maximum, 1.0) where the
darker image is below 0.8. The check decodes the video at 480 px wide and averages it into a grid of cells (48
across, each 40 x 40 px at 1080p, the mean taken in linear light), turns each cell's luminance into transitions with
0.1 of hysteresis, and
slides a one-second window along them. A window fails when the cells with more than six transitions in it (more than
three flashes) add up to more than 25 % of a 10-degree field, taken as WCAG's 341 x 256 px of a 1024 x 768 screen,
which is 2.8 % of the frame. The cells are counted anywhere on the frame, not only side by side, which errs on the
strict side. Saturated-red flashes are not checked separately.

    python3 flash_check.py fallback_dec18.mp4        # a line per failing stretch, then PASS or FAIL (exit code 1)
"""
import argparse
import sys

import numpy as np

COLS = 48
STEP = 0.1          # a transition: luminance moves 0.1 or more from its last extreme ...
DARK = 0.8          # ... and the darker side of it is below 0.8
AREA = 0.25 * (341 * 256) / (1024 * 768)     # 25 % of a 10-degree field, as a fraction of the screen


def luminance_cells(path):
    import imageio_ffmpeg
    v = np.arange(256, dtype=np.float32) / 255.0
    lut = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4).astype(np.float32)   # sRGB -> linear
    reader = imageio_ffmpeg.read_frames(path, pix_fmt="rgb24", output_params=["-vf", "scale=480:-2:flags=area"])
    meta = next(reader)
    fps = float(meta["fps"])
    w, h = 480, None
    out = []
    for raw in reader:
        if h is None:
            h = len(raw) // (3 * w)
            cw = w // COLS
            rows = h // cw
        im = lut[np.frombuffer(raw, np.uint8).reshape(h, w, 3)[: rows * cw, : COLS * cw]]
        y = im @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        out.append(y.reshape(rows, cw, COLS, cw).mean(axis=(1, 3)).ravel())
    return np.array(out), fps, (rows, COLS)


def transitions(L):
    """L: frames x cells relative luminance -> frames x cells bool, a transition registered at that frame."""
    n, m = L.shape
    lo, hi = L[0].copy(), L[0].copy()
    last = np.zeros(m, np.int8)                  # +1 after a rise, -1 after a fall, 0 at the start
    tr = np.zeros((n, m), bool)
    for t in range(1, n):
        x = L[t]
        lo, hi = np.minimum(lo, x), np.maximum(hi, x)
        rise = (x - lo >= STEP) & (last != 1) & (lo < DARK)
        fall = (hi - x >= STEP) & (last != -1) & (x < DARK)
        hit = rise | fall
        tr[t] = hit
        last = np.where(rise, 1, np.where(fall, -1, last)).astype(np.int8)
        lo, hi = np.where(hit, x, lo), np.where(hit, x, hi)
    return tr


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("video")
    a = ap.parse_args()
    L, fps, (rows, cols) = luminance_cells(a.video)
    n = len(L)
    win = int(round(fps))
    tr = transitions(L)
    c = np.vstack([np.zeros((1, L.shape[1]), np.int32), np.cumsum(tr, axis=0, dtype=np.int32)])
    per_win = c[win:] - c[:-win]                 # transitions in [s, s + 1 s) per cell
    frac = (per_win > 6).mean(axis=1)            # share of the frame flashing more than three times
    bad = frac > AREA
    print(f"{a.video}: {n} frames at {fps:g} fps, {rows} x {cols} cells; most transitions in a cell in any second: "
          f"{int(per_win.max())}; largest share of the frame flashing more than 3 times a second: {frac.max():.1%} "
          f"(the limit is {AREA:.1%})")
    runs, s = [], None
    for i, b in enumerate(np.append(bad, False)):
        if b and s is None:
            s = i
        elif not b and s is not None:
            runs.append((s, i))
            s = None
    for s, e in runs:
        print(f"  FAIL {s / fps:7.2f}-{(e - 1 + win) / fps:7.2f} s: up to {frac[s:e].max():.1%} of the frame")
    print("FAIL" if runs else "PASS")
    sys.exit(1 if runs else 0)


if __name__ == "__main__":
    main()
