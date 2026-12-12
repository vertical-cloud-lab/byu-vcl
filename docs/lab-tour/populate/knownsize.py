"""Range to objects of known width: the solved focal length against the depth that the walk's model gives.

    python populate/knownsize.py OUT

For each object below, the camera-to-object distance follows from its known width and its width in pixels in a
near-frontal view (Z = f W / w, f from sfm2.py for that phone). The same pixel's depth from the fitted Depth
Anything map (metres, as fuse_stretch.py scales it) is printed beside it. Their ratio is that stretch's scale
error. Writes OUT/knownsize.json.
"""
import json
import sys

import numpy as np

CHECKS = [
    # what, stretch, frame, centre (u, v), width in px (edge to edge, read off a 10 px grid), known width (m), source
    ('Main entrance door leaf (wood, below the lite)', 'desk', 't0013_B', (600, 680), 614, 0.914, '36 in commercial door leaf'),
    ('Door 154-2 leaf', 'benches2', 't0217_B', (845, 300), 310, 0.914, '36 in commercial door leaf'),
    ('Bambu Lab H2D, front', 'corner', 't0419_B', (470, 420), 302, 0.492, 'Bambu spec, 492 mm wide'),
]


def main(out):
    rows = []
    for what, st, name, (u, v), px, W, src in CHECKS:
        fr = json.load(open(f'{out}/stretch/{st}/frame.json'))
        c = fr['cams'][name + '.jpg']
        f = fr['cameras'][str(c['cam'])]['params'][0]
        d = np.load(f'{out}/depth/{name}.npy').astype(np.float32)
        DW, DH = fr['depth_grid']
        sx = 1280 / DW
        i, j = int(u / sx), int(v / sx)
        raw = float(np.median(d[j - 3:j + 4, i - 3:i + 4]))
        gu, gv = (i + 0.5) / DW * 2 - 1, (j + 0.5) / DH * 2 - 1
        fit = raw * float(np.exp(c['coef'][0] + c['coef'][1] * gu + c['coef'][2] * gv)) * fr['m_per_unit']
        Z = f * W / px
        rows.append(dict(object=what, frame=name, stretch=st, known_width_m=W, width_px=px, focal_px=round(f, 1), range_from_size_m=round(Z, 3),
                         depth_network_m=round(raw, 3), model_m=round(fit, 3), model_error_pct=round((fit / Z - 1) * 100, 1), source=src))
        print(f'{what:26s} {name}: {Z:.2f} m from its width; depth network {raw:.2f} m; the walk\'s model {fit:.2f} m ({(fit / Z - 1) * 100:+.0f}%)')
    json.dump(rows, open(f'{out}/knownsize.json', 'w'), indent=1)
    return rows


if __name__ == '__main__':
    main(sys.argv[1])
