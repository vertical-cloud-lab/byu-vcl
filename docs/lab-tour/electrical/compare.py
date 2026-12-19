"""compare.jpg: frames beside the model (with the electrical layer) rendered from the same solved pose.

    node electrical/posecheck.mjs RENDERS tiKVW2-SjcM_t089167 tiKVW2-SjcM_t092633
    POSES=../populate/sfm_poses.json SIZE=640x360 node electrical/posecheck.mjs RENDERS t0208_B t0229_B
    python electrical/compare.py RENDERS WALKFRAMES      # WALKFRAMES from walkframes.py; writes electrical/compare.jpg

Top row: two frames of the shorts, posed by register.py from door 154-2 (poses.json). Bottom row: two frames of the
30 November walk, posed by that walk's structure from motion (../populate/sfm_poses.json), as a check on the layer's
placement from poses that don't depend on this work.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS, WALK = sys.argv[1], sys.argv[2]
FONT = '/usr/share/fonts/truetype/lato/Lato-{}.ttf'
F = {k: ImageFont.truetype(FONT.format(w), s) for k, w, s in (('t', 'Black', 40), ('s', 'Regular', 25), ('c', 'Bold', 22),
                                                                ('n', 'Regular', 21))}
POSES = json.load(open(os.path.join(HERE, 'poses.json')))['poses']
WALKP = json.load(open(os.path.join(HERE, '..', 'populate', 'sfm_poses.json')))
SHORTS = ['tiKVW2-SjcM_t089167', 'tiKVW2-SjcM_t092633']
WALKS = ['t0208_B', 't0229_B']
W, PW, PH, LW, LH = 1920, 470, 836, 470, 264
GAP = 10
H = 126 + PH + 64 + LH + 64 + 92
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
d.text((24, 18), 'Frames beside the model, from the same solved pose', font=F['t'], fill='#0f172a')
d.text((24, 70), 'Left of each pair: the frame. Right: the lab-tour model with the electrical layer (colored by circuit), '
       'rendered from that frame\'s solved camera.', font=F['s'], fill='#334155')


def pair(a, b, x, y, w, h, cap1, cap2):
    img.paste(a.resize((w, h)), (x, y))
    img.paste(b.resize((w, h)), (x + w + GAP // 2, y))
    d.rectangle([x - 1, y - 1, x + 2 * w + GAP // 2, y + h], outline='#94a3b8', width=1)
    d.text((x, y + h + 6), cap1, font=F['c'], fill='#0f172a')
    d.text((x, y + h + 33), cap2, font=F['n'], fill='#475569')


y = 126
for i, k in enumerate(SHORTS):
    p = POSES[k]
    a = Image.open(os.path.join(HERE, 'evidence', k + '.jpg')).convert('RGB')
    b = Image.open(os.path.join(RENDERS, k + '.png')).convert('RGB')
    t = int(k.split('_t')[1]) / 1000
    pair(a, b, 24 + i * (2 * PW + 3 * GAP + 6), y, PW, PH, f'{k.split("_t")[0]} at {t:.1f} s  |  model, same pose',
         f'Camera x {p["plan"]["x"]:.2f}, y {p["plan"]["y"]:.2f}, h {p["plan"]["h"]:.2f} m; f {p["f"]:.0f} px; '
         f'residual {p["residual_px"]["mean"]:.1f} px mean')
y += PH + 64
for i, k in enumerate(WALKS):
    p = WALKP[k]
    a = Image.open(os.path.join(WALK, k + '.jpg')).convert('RGB')
    b = Image.open(os.path.join(RENDERS, k + '.png')).convert('RGB')
    pair(a, b, 24 + i * (2 * LW + 3 * GAP + 6), y, LW, LH, f'Walk frame {k} (30 Nov)  |  model, same pose',
         f'Posed by the walk\'s structure from motion: x {p["plan"]["x"]:.2f}, y {p["plan"]["y"]:.2f} m')
y += LH + 64
for j, line in enumerate((
        'Door 154-2 and the block wall line up. The enclosure does not: posed on the door, the shorts put the enclosure\'s '
        'corner with the page-top wall at x = 5.48 m, about 0.5 m of',
        'block wall from the door frame, where the model has 5.20 m (0.85 m). So the modeled face, and the disconnects '
        'drawn on it, sit about 0.28 m too far from the door; see README.')):
    d.text((24, y + 4 + 28 * j), line, font=F['n'], fill='#334155')
img.save(os.path.join(HERE, 'compare.jpg'), quality=88)
print('compare.jpg', img.size)
