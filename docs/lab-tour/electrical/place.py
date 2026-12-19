"""Where in the room is the thing at pixel (u, v) of a posed short frame? The median plan position of the
structure-from-motion points that frame sees near that pixel.

    python electrical/place.py OBS.npz FRAME[@u,v] [FRAME[@u,v] ...]
FRAME is e.g. lg9oMclvZug_t121000; u, v are fractions (0-1) of the 720 x 1280 portrait frame (default: the centre).
OBS.npz comes from align.py (OBS=... python electrical/align.py ...). Prints x, y, h (m), the spread and the count.
"""
import sys

import numpy as np


def place(obs, frame, u=0.5, v=0.5, r0=70):
    uv, xyz = obs.get(frame + '__uv'), obs.get(frame + '__xyz')
    if uv is None or len(uv) == 0:
        return None
    c = np.array([u * 720, v * 1280])
    d = np.linalg.norm(uv - c, axis=1)
    for r in (r0, 120, 180, 260):
        k = d < r
        if k.sum() >= 6:
            p = xyz[k]
            med = np.median(p, 0)
            spread = np.median(np.linalg.norm(p - med, axis=1))
            return dict(x=float(med[0]), y=float(med[2]), h=float(med[1]), spread=float(spread), n=int(k.sum()), r=r)
    return None


if __name__ == '__main__':
    obs = dict(np.load(sys.argv[1]))
    for a in sys.argv[2:]:
        f, _, uv = a.partition('@')
        u, v = (map(float, uv.split(',')) if uv else (0.5, 0.5))
        p = place(obs, f, u, v)
        print(a, '->', 'not posed / no points' if p is None else
              'x %.2f  y %.2f  h %.2f  (spread %.2f m, %d points within %d px)' % (p['x'], p['y'], p['h'], p['spread'], p['n'], p['r']))
