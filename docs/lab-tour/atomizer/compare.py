"""The atomizer station before and after the refined model: atomizer/compare.jpg.

    python atomizer/compare.py before_dir after_dir out.jpg

Each dir holds V1.png and V2.png (node atomizer/shoot.mjs, the views in README.md) and floorplan.png (node render.mjs
plan). The before views come from the scene at 32cb492 (the parametric stand-in), the after views from this commit.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/lato/Lato-Bold.ttf'
REG = '/usr/share/fonts/truetype/lato/Lato-Medium.ttf'
TW, TH = 960, 540                 # one tile: a 1920 x 1080 view at half size
PLAN = (600, 120, 1330, 440)      # the enclosure's corner of floorplan.png


def main(bdir, adir, out):
    f1, f2 = ImageFont.truetype(FONT, 30), ImageFont.truetype(REG, 22)
    plan_h = round(TW * (PLAN[3] - PLAN[1]) / (PLAN[2] - PLAN[0]))
    head = 96
    W, H = 2 * TW + 12, head + 2 * TH + plan_h + 3 * 12
    im = Image.new('RGB', (W, H), '#f8fafc')
    d = ImageDraw.Draw(im)
    cols = [('Before', 'the parametric stand-in: lab-models envelope, back against the wall', bdir),
            ('After', 'the refined model at Mark A, with the mat (dashed) and the walkway line', adir)]
    for c, (t, sub, src) in enumerate(cols):
        x = c * (TW + 12)
        d.text((x + 16, 14), t, font=f1, fill='#0f172a')
        d.text((x + 16, 56), sub, font=f2, fill='#475569')
        y = head
        for v in ('V1', 'V2'):
            im.paste(Image.open(f'{src}/{v}.png').convert('RGB').resize((TW, TH), Image.LANCZOS), (x, y))
            y += TH + 12
        p = Image.open(f'{src}/floorplan.png').convert('RGB').crop(PLAN).resize((TW, plan_h), Image.LANCZOS)
        im.paste(p, (x, y))
    im.save(out, quality=86, optimize=True)
    print(out, im.size)


if __name__ == '__main__':
    main(*sys.argv[1:4])
