"""Four walk frames beside the populated model seen from about the same spot: populate/compare.jpg.

    python populate/compare.py OUT        # OUT holds take 2's frames (images/); renders with populate/views.mjs

The model cameras are placed by hand to match each frame (plan metres, x right of the page-left wall, y down from
the page-top wall, height up) at the left phone's vertical field of view, 37.7°, so this checks the layout by eye.
It is not a solved pose: the walk's model is too distorted to give one (see README).
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = [  # frame, what, camera (x, height, y), target (x, height, y)
    ('t0317_B', 'inside the enclosure', (1.6, 1.5, 1.8), (1.95, 0.8, 0.3)),
    ('t0415_B', 'the PiPER corner', (3.9, 1.4, 4.7), (0.9, 0.8, 4.3)),
    ('t0021_B', 'the L-desk corner', (4.8, 1.5, 7.6), (6.6, 1.0, 9.4)),
    ('t0201_B', 'the whiteboard benches', (4.6, 1.5, 5.4), (7.6, 0.9, 4.6)),
]


def main(out):
    args = ['node', os.path.join(HERE, 'views.mjs'), '/tmp/cmp_']
    args += ['{}|{}|37.7'.format(','.join(map(str, c)), ','.join(map(str, t))) for _, _, c, t in VIEWS]
    subprocess.run(args, check=True)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
    sheet = Image.new('RGB', (1920, 540 * len(VIEWS)))
    for k, (fr, what, _, _) in enumerate(VIEWS):
        row = Image.new('RGB', (1920, 540))
        row.paste(Image.open(os.path.join(out, 'images', fr + '.jpg')).convert('RGB').resize((960, 540)), (0, 0))
        row.paste(Image.open(f'/tmp/cmp_{k}.png').convert('RGB').resize((960, 540)), (960, 0))
        d = ImageDraw.Draw(row)
        for x0, txt in ((0, f'walk frame {fr}: {what}'), (960, 'the model, from about the same spot')):
            d.rectangle([x0, 0, x0 + 12 + d.textlength(txt, font=font), 36], fill=(15, 23, 42))
            d.text((x0 + 6, 4), txt, fill=(253, 230, 138), font=font)
        sheet.paste(row, (0, 540 * k))
    sheet.save(os.path.join(HERE, 'compare.jpg'), quality=82)
    print(os.path.join(HERE, 'compare.jpg'))


if __name__ == '__main__':
    main(sys.argv[1])
