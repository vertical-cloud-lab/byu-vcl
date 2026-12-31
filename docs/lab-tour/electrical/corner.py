"""corner.jpg: where the enclosure's page-right face meets the page-top block wall, in three posed frames.

    python electrical/corner.py WALK_B.mp4        # WALK_B.mp4: take 2's phone B video (TAVhYo-cam0), as for walkframes.py

Each panel is a crop of a frame with three vertical lines on the page-top wall (y = 0), projected from that frame's
solved camera: red at x = 5.20 m (the model's enclosure face, after ../populate/), magenta at x = 5.48 m (where the
shorts' poses put the corner) and green at x = 6.016 m (door 154-2's frame, the landmark every pose rests on).

  A  walk, phone B video frame 2075, with ../populate/poses.json's t0209_B pose (solved from door 154-2's leaf). The
     pose fits frame 2075, nine frames before the 2083 that ../take2/frames.csv now lists for t0209, so that frame is
     used here.
  B  walk, phone B frame 2279 (t0229_B), with ../populate/sfm_poses.json's pose (the walk's structure from motion).
  C  the short tiKVW2-SjcM at 89.2 s, with poses.json's pose (register.py, solved from door 154-2 alone).
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
VIDEO = sys.argv[1]
FONT = '/usr/share/fonts/truetype/lato/Lato-{}.ttf'
F = {k: ImageFont.truetype(FONT.format(w), s) for k, w, s in (('t', 'Black', 38), ('s', 'Regular', 24), ('c', 'Bold', 23),
                                                                ('n', 'Regular', 21), ('l', 'Bold', 20))}
LINES = [(5.20, '#dc2626', 'model 5.20'), (5.48, '#c026d3', '5.48'), (6.016, '#16a34a', 'door frame 6.02')]
PH = 900


def projector(p, w, h):
    R, C, f = np.array(p['R']), np.array(p['pos']), p['f']

    def proj(x, hh, y):
        c = R @ (np.array([x, hh, y]) - C)
        return w / 2 + f * c[0] / c[2], h / 2 + f * c[1] / c[2]
    return proj


def video_frame(path, n):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, n)
    ok, fr = cap.read()
    assert ok, n
    fr = cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)
    return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))


def panel(im, proj, box, sc_px=1.0):
    """Crop box (u0, v0, u1, v1) of im, scale to PH tall, draw the three lines (proj in im's own pixels)."""
    u0, v0, u1, v1 = box
    k = PH / (v1 - v0)
    out = im.crop(box).resize((round((u1 - u0) * k), PH), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    for x, col, name in LINES:
        a, b = proj(x, 0.15, 0.0), proj(x, 2.05, 0.0)
        A = ((a[0] * sc_px - u0) * k, (a[1] * sc_px - v0) * k)
        B = ((b[0] * sc_px - u0) * k, (b[1] * sc_px - v0) * k)
        d.line([A, B], fill=col, width=3)
        tw = d.textlength(name, font=F['l'])
        tx = min(max(B[0] - tw / 2, 4), out.width - tw - 4)
        ty = max(B[1] - 30, 6)
        d.rectangle([tx - 4, ty - 2, tx + tw + 4, ty + 24], fill='white')
        d.text((tx, ty), name, font=F['l'], fill=col)
    return out


walk = json.load(open(os.path.join(ROOT, 'populate', 'poses.json')))
walk = walk.get('poses', walk)
sfm = json.load(open(os.path.join(ROOT, 'populate', 'sfm_poses.json')))
sfm = sfm.get('poses', sfm)
mine = json.load(open(os.path.join(HERE, 'poses.json')))['poses']

A = panel(video_frame(VIDEO, 2075), projector(walk['t0209_B'], 1280, 720), (340, 130, 600, 560))
B = panel(video_frame(VIDEO, 2279), projector(sfm['t0229_B'], 1280, 720), (740, 60, 1240, 720))
short = Image.open(os.path.join(HERE, 'evidence', 'tiKVW2-SjcM_t089167.jpg')).convert('RGB')   # 720 x 1280
C = panel(short, projector(mine['tiKVW2-SjcM_t089167'], 1080, 1920), (167, 400, 507, 1067), sc_px=short.width / 1080)

caps = [('A  Walk, t0209_B (frame 2075)', 'populate\'s pose, from door 154-2\'s leaf. The galvanized',
         'face mirrors the trash can; the mirror line is the corner.'),
        ('B  Walk, t0229_B (frame 2279)', 'The walk\'s SfM pose. The disconnects, on the',
         'face, reach the magenta line.'),
        ('C  Short tiKVW2-SjcM, 89.2 s', 'Posed on door 154-2 alone (0.7 px). The',
         'face meets the blocks on the magenta line.')]
GAP, M = 24, 24
W = M * 2 + A.width + B.width + C.width + 2 * GAP
H = 120 + PH + 108 + 96
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
d.text((M, 16), 'Where the enclosure meets the page-top wall', font=F['t'], fill='#0f172a')
d.text((M, 68), 'Lines projected from each frame\'s solved camera onto the wall: red, the model\'s face; magenta, '
       'x = 5.48 m; green, door 154-2\'s frame.', font=F['s'], fill='#334155')
x = M
for p, (c1, c2, c3) in zip((A, B, C), caps):
    img.paste(p, (x, 120))
    d.rectangle([x - 1, 119, x + p.width, 120 + PH], outline='#94a3b8', width=1)
    d.text((x, 120 + PH + 8), c1, font=F['c'], fill='#0f172a')
    d.text((x, 120 + PH + 38), c2, font=F['n'], fill='#475569')
    d.text((x, 120 + PH + 64), c3, font=F['n'], fill='#475569')
    x += p.width + GAP
for j, line in enumerate((
        'A and B use the walk\'s own poses, which owe nothing to this work, and agree with C: the corner is at about '
        'x = 5.48 m, some 0.5 m of block wall',
        'before door 154-2\'s frame, not the model\'s 0.85 m. The model\'s 5.20 m line falls on the face itself. A tape '
        'measure from the corner to the door frame would confirm it.')):
    d.text((M, 120 + PH + 108 + 10 + 30 * j), line, font=F['n'], fill='#334155')
img.save(os.path.join(HERE, 'corner.jpg'), quality=88)
print('corner.jpg', img.size)
