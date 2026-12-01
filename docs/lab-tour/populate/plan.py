"""CB154's fixed structure in plan metres, mirrored from ../scene/lab.js (x: right of the page-left wall,
y: down from the page-top wall, both inside faces). Used to register the reconstruction to the floor plan."""
F = 0.3048
W, L = 25.78 * F, 31.38 * F
X158, Y158 = 8.53 * F, 18.08 * F
BX, BY = 14 * F, 10.3 * F          # atomizer enclosure, page-top-left corner


def seg_minus(a, b, openings):
    """Split segment a-b (axis-aligned) at openings given as (from, to) along it."""
    import numpy as np
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.linalg.norm(d)
    u = d / n
    cuts = sorted(openings)
    out, s = [], 0.0
    for o0, o1 in cuts:
        if o0 > s:
            out.append((a + u * s, a + u * o0))
        s = max(s, o1)
    if s < n:
        out.append((a + u * s, b))
    return out


def walls(enclosure=True, doors_as_walls=False):
    """List of (p, q) 2-D segments: room walls (doors left open), closet CB158, the enclosure's two faces."""
    op = (lambda o: []) if doors_as_walls else (lambda o: o)
    segs = []
    segs += seg_minus((0, 0), (W, 0), op([(19.9 * F, 22.9 * F)]))
    segs += seg_minus((W, 0), (W, L), op([(11.75 * F, 14.75 * F)]))
    segs += seg_minus((X158, L), (W, L), op([(10.2 * F - X158, 14.0 * F - X158)]))
    segs += seg_minus((0, 0), (0, Y158), op([(13.6 * F, 17.5 * F)]))
    segs += seg_minus((0, Y158), (X158, Y158), [])
    segs += seg_minus((X158, Y158), (X158, L), [])
    if enclosure:
        segs += seg_minus((0, BY), (BX, BY), [])
        segs += seg_minus((BX, 0), (BX, BY), [])
    return segs
