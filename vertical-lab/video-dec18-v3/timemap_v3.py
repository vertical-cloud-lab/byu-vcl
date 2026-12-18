"""v3's timeline (issue 577) and its map onto v2's.

v3 keeps every v2 shot that does not change at v2's content and speed, so v2's frames (PyVista and Unreal) are reused
as they are, only shifted in time. Each v3 piece is one of:

* ``lin``: v2's [t2_0, t2_1] played 1:1 from t3_0 (the same frames, shifted by a whole number of frames);
* ``warp``: v2's [t2_0, t2_1] played into a shorter v3 span with a C1 time warp (speed 1 at both ends, faster in
  the middle). Used only where nothing is said: W1's tail, W2's push into scandium, H2's pauses between lines and
  the SEM hold (L6c), all 2D, so nothing 3D is ever re-timed;
* ``new``: a v3 shot of its own (H1a, H1b, L3, L6a), timed in v3 seconds.

Every knot is a whole frame at 30 fps, so a ``lin`` piece maps v3 frame n to v2 frame n - k exactly.

    python3 timemap_v3.py          # prints the pieces and checks them
"""
from __future__ import annotations

import math

FPS = 30

# (shot, kind, t3_0, t3_1, t2_0, t2_1): the whole v3 timeline, in order, no gaps
PIECES = [
    ("W1", "lin", 0.0, 9.0, 0.0, 9.0),
    ("W1", "warp", 9.0, 10.4, 9.0, 11.0),        # "127 welds -> 4" and the fade to dark, 1.43x
    ("W2", "lin", 10.4, 16.8, 11.0, 17.4),
    ("W2", "warp", 16.8, 19.3, 17.4, 22.0),      # the push into scandium (from the word) and the dip, 1.84x
    ("W3", "lin", 19.3, 28.8, 22.0, 31.5),
    ("H1a", "new", 28.8, 37.8, None, None),       # the real footage, full frame, with its own sound
    ("H1b", "new", 37.8, 50.6, None, None),       # ultrasonic (the real machine, cut away) against gas
    ("H2", "lin", 50.6, 55.6, 46.5, 51.5),
    ("H2", "warp", 55.6, 56.7, 51.5, 53.4),       # the pause after "... each with its own price."
    ("H2", "lin", 56.7, 62.2, 53.4, 58.9),
    ("H2", "warp", 62.2, 63.5, 58.9, 61.0),       # the pause after "... a hundred times more."
    ("H2", "lin", 63.5, 68.5, 61.0, 66.0),
    ("H2", "warp", 68.5, 69.4, 66.0, 67.5),       # the pause after "... the steps after it."
    ("H2", "lin", 69.4, 77.4, 67.5, 75.5),
    ("L1", "lin", 77.4, 83.8, 75.5, 81.9),
    ("L2", "lin", 83.8, 88.4, 81.9, 86.5),
    ("L3", "new", 88.4, 95.6, None, None),        # the real atomizer in cutaway
    ("L4", "lin", 95.6, 100.6, 93.5, 98.5),
    ("L5", "lin", 100.6, 109.2, 98.5, 107.1),     # the part labels 1.0 s each (v2: 1.28 s), so 1.4 s shorter
    ("L6a", "new", 109.2, 116.4, None, None),     # the EDM cut, the bar into its catch, the robot's pick
    ("L6b", "lin", 116.4, 119.9, 111.8, 115.3),   # the tensile test, as v2
    ("L6c", "warp", 119.9, 124.6, 115.3, 120.5),  # the real SEM image (2D), 1.11x, and its dip to dark
    ("Y1", "lin", 124.6, 132.6, 120.5, 128.5),
    ("Y2", "lin", 132.6, 151.6, 128.5, 147.5),
    ("Y3", "lin", 151.6, 159.6, 147.5, 155.5),
    ("C1", "lin", 159.6, 170.6, 155.5, 166.5),
    ("C2", "lin", 170.6, 174.6, 166.5, 170.5),
]
TOTAL = PIECES[-1][3]
NEW_SHOTS = ("H1a", "H1b", "L3", "L6a")
# v2's lab shots that v3 plays as they are: the 3D frames of these come from v2's renders
V2_LAB = ("L1", "L2", "L4", "L5", "L6b", "Y1", "Y2", "Y3", "C1", "C2")


def shots():
    """[(shot, t3_0, t3_1)] in order (a shot made of several pieces is one entry)."""
    out = []
    for s, kind, a3, b3, a2, b2 in PIECES:
        if out and out[-1][0] == s:
            out[-1] = (s, out[-1][1], b3)
        else:
            out.append((s, a3, b3))
    return out


SPAN3 = {s: (a, b) for s, a, b in shots()}


def _warp(u, k):
    """C1 Hermite: h(0)=0, h(1)=1, h'(0)=h'(1)=k (k = v3 span / v2 span, so the speed is 1 at both ends)."""
    return k * (2 * u ** 3 - 3 * u ** 2 + u) + (3 * u ** 2 - 2 * u ** 3)


def piece(t3: float):
    for p in PIECES:
        if p[2] <= t3 < p[3]:
            return p
    return PIECES[-1]


def shot3(t3: float) -> str:
    return piece(t3)[0]


def to_v2(t3: float):
    """v2's time for v3's t3, or None in a new shot."""
    s, kind, a3, b3, a2, b2 = piece(t3)
    if kind == "new":
        return None
    if kind == "lin":
        return a2 + (t3 - a3)
    u = min(1.0, max(0.0, (t3 - a3) / (b3 - a3)))
    return a2 + (b2 - a2) * _warp(u, (b3 - a3) / (b2 - a2))


def local(t3: float) -> float:
    """Seconds since the start of t3's shot."""
    return t3 - SPAN3[shot3(t3)][0]


def from_v2(t2: float, shot: str | None = None) -> float | None:
    """v3's time for v2's t2, in a ``lin`` piece (of `shot`, if given); None if v3 does not play that instant 1:1."""
    for s, kind, a3, b3, a2, b2 in PIECES:
        if kind == "lin" and a2 <= t2 <= b2 and (shot is None or s == shot):
            return a3 + (t2 - a2)
    return None


def v2_frame(n3: int) -> int | None:
    """v2's frame for v3's frame n3, in a ``lin`` piece (exact), else None."""
    s, kind, a3, b3, a2, b2 = piece(n3 / FPS)
    if kind != "lin":
        return None
    return n3 - int(round(a3 * FPS)) + int(round(a2 * FPS))


def check():
    prev = 0.0
    for s, kind, a3, b3, a2, b2 in PIECES:
        assert abs(a3 - prev) < 1e-9, (s, a3, prev)
        for v in (a3, b3) + ((a2, b2) if a2 is not None else ()):
            assert abs(v * FPS - round(v * FPS)) < 1e-6, (s, v)
        if kind == "lin":
            assert abs((b3 - a3) - (b2 - a2)) < 1e-9, s
        if kind == "warp":
            assert (b3 - a3) < (b2 - a2), s
            k = (b3 - a3) / (b2 - a2)
            us = [i / 200 for i in range(201)]
            hs = [_warp(u, k) for u in us]
            assert all(h1 > h0 for h0, h1 in zip(hs, hs[1:])), s          # monotone
        prev = b3
    assert TOTAL <= 180.0
    return True


if __name__ == "__main__":
    check()
    for s, kind, a3, b3, a2, b2 in PIECES:
        src = f"v2 {a2:6.1f}-{b2:6.1f}" if a2 is not None else "new"
        sp = f"  {(b2 - a2) / (b3 - a3):.2f}x" if kind == "warp" else ""
        print(f"{s:4s} {kind:4s} {a3:6.1f}-{b3:6.1f}  {src}{sp}")
    print(f"total {TOTAL:.1f} s ({int(TOTAL // 60)}:{TOTAL % 60:04.1f}), {int(round(TOTAL * FPS))} frames")
    print({s: (a, b, round(b - a, 1)) for s, a, b in shots()})
    _ = math
