"""Copy the frames that back the inventory's key rows into electrical/evidence/, after a privacy check.

    python electrical/evidence.py [WORK]       # WORK/frames/<short>/<frame>.jpg from extract.py (default /tmp/elec)

Each frame is written at 720 x 1280, plus full-resolution crops of the labels the answers rest on. A frame is refused
if its short's review (review/<short>.json) flags it for a face, a reflection, a badge, a name or a phone number.
Every frame here was also looked at by eye and run through OpenCV's YuNet face detector, whose few detections
were all receptacle faces, screws or strut, checked by eye.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/elec'
OUT = os.path.join(HERE, 'evidence')

FRAMES = {   # frame -> what it shows
    'lg9oMclvZug_t114300': 'Transformer nameplate: Federal Pacific T48LH40-45, 45 KVA, 480 V to 400Y/231 V',
    'lg9oMclvZug_t102400': 'The transformer\'s two EMTs coming down the page-left wall from over the enclosure',
    'lg9oMclvZug_t106933': 'Flexible metal conduit into the transformer\'s side',
    'UZ6DOAEWNPg_t024767': 'The transformer on the floor in the corner by the enclosure (nameplate on the front)',
    'tiKVW2-SjcM_t092633': 'The two disconnects on the enclosure\'s page-right face, by the strip door',
    'tiKVW2-SjcM_t089167': 'The disconnects, the enclosure\'s corner with the page-top wall, and door 154-2 (posed; used in compare.jpg and corner.jpg)',
    'UZ6DOAEWNPg_t082967': 'Disconnect VHU362: "1LH-2,4,6 Feeds X-former"',
    'UZ6DOAEWNPg_t035367': 'Disconnect VH362 rating label: 60 A, 600 V',
    'UZ6DOAEWNPg_t077767': 'Disconnect VH362: "from x former to equipment"',
    'BdAqLFg46QE_t121620': 'Inside VH362: three Bussmann FUSETRON FRS-R-40 fuses (40 A, Class RK5)',
    'BdAqLFg46QE_t151083': 'Inside VHU362: three poles, brown/orange/yellow (480 V) conductors, no fuses',
    'UXc_xKFjJfM_t038259': 'The atomizer\'s red IEC 60309 receptacle on the page-top wall, fed from above',
    'UXc_xKFjJfM_t043046': 'Atomizer base outlet: Bals 16 A 3P+PE 380-415 V (vacuum pump)',
    'UXc_xKFjJfM_t047091': 'Schneider PratiKa PKF32F735 plug, 32 A 3P+N+E, in the atomizer\'s lower outlet',
    'BdAqLFg46QE_t040708': 'The two red IEC 60309 connections on the atomizer base',
    'BdAqLFg46QE_t001650': 'Blank junction box beside the heat exchanger ("that\'s not being used")',
    'BdAqLFg46QE_t018923': 'The 120 V 5-15R next to the heat exchanger: only the AirGradient\'s USB charger',
    'UXc_xKFjJfM_t075440': 'Receptacle A2, NEMA 5-20R, in-use cover, fed by EMT',
    'UXc_xKFjJfM_t136217': 'Receptacle B4, NEMA 5-20R, end of the A1-A2-A3-B4 chain',
    'UXc_xKFjJfM_t122463': 'Receptacle B3, old ivory NEMA 5-15R, flush in the block wall',
    'UXc_xKFjJfM_t152666': 'Receptacle C2, NEMA 5-20R, Intermatic in-use cover',
    'UXc_xKFjJfM_t021506': 'Light switch on the enclosure\'s inner page-right face',
    'HlfalkyseHk_t001233': 'The 5-20R at the top of the enclosure\'s page-bottom face, dehumidifier cord in it',
    'MBqK8GPwsic_t020400': 'The same roof-edge 5-20R from above, among the roof cables',
    'HlfalkyseHk_t013700': 'Switch box, its EMT up to the roof-edge receptacle, and the surge strip by the H2D',
    'MBqK8GPwsic_t074567': 'NEMA 5-20R high on the page-top wall above the enclosure roof',
    'lg9oMclvZug_t029033': 'MC cable end with a wire nut and no box, on the enclosure roof',
    'tiKVW2-SjcM_t054900': 'Twist-lock at the sink: plate "120/208V 3Ø 5W"',
    'tiKVW2-SjcM_t068967': 'Twist-lock ring: "HUBBELL VARI-LOAD TWIST-LOCK", 30 A',
    'tiKVW2-SjcM_t080433': 'Counter GFCI, Leviton 20 A (5-20R)',
    'tiKVW2-SjcM_t043167': 'Counter: EMT along the backsplash, blank two-gang plate, GFCI',
    'tiKVW2-SjcM_t045933': 'Second counter receptacle with a USB adapter; loose fuses on the counter',
}
CROPS = {    # name -> (frame, (x0, y0, x1, y1) fractions, what it shows)
    'crop_nameplate': ('lg9oMclvZug_t114300', (0.0, 0.16, 1.0, 0.47), 'Transformer nameplate at full resolution'),
    'crop_1lh': ('UZ6DOAEWNPg_t082967', (0.0, 0.48, 0.62, 0.57), '"1LH-2,4,6 Feeds X-former" at full resolution'),
    'crop_fuses': ('BdAqLFg46QE_t121620', (0.25, 0.6, 1.0, 0.8), 'FRS-R-40 fuse labels at full resolution'),
    'crop_twistlock': ('tiKVW2-SjcM_t068967', (0.0, 0.0, 1.0, 0.75), 'Twist-lock plate and ring at full resolution'),
    'crop_pkf32': ('UXc_xKFjJfM_t047091', (0.25, 0.1, 1.0, 0.55), 'PKF32F735 label at full resolution'),
    'crop_bals': ('UXc_xKFjJfM_t043046', (0.0, 0.25, 0.75, 0.75), 'Bals socket label at full resolution'),
}


def flagged():
    out = set()
    for f in os.listdir(os.path.join(HERE, 'review')):
        if f.endswith('.json'):
            for p in json.load(open(os.path.join(HERE, 'review', f))).get('privacy', []):
                out.add(p['file'].replace('.jpg', ''))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    bad = flagged()
    src = lambda f: os.path.join(WORK, 'frames', f.split('_t')[0], f + '.jpg')
    for f in FRAMES:
        assert f not in bad, f'{f} is flagged in its review'
        Image.open(src(f)).convert('RGB').resize((720, 1280), Image.LANCZOS).save(os.path.join(OUT, f + '.jpg'), quality=82)
    for name, (f, (x0, y0, x1, y1), _) in CROPS.items():
        assert f not in bad, f'{f} is flagged in its review'
        im = Image.open(src(f)).convert('RGB')
        W, H = im.size
        im.crop((round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H))).save(os.path.join(OUT, name + '.jpg'), quality=85)
    with open(os.path.join(OUT, 'README.md'), 'w') as fh:
        fh.write('# Evidence frames\n\nFrames from the seven shorts that back the inventory\'s key rows, at 720 x 1280 '
                 '(the shorts are 1080 x 1920), and full-resolution crops of the labels. Named `<short>_t<ms>`: the '
                 'YouTube id and the time in milliseconds. Written by `../evidence.py`.\n\n| File | Shows |\n|---|---|\n')
        for f, what in FRAMES.items():
            fh.write(f'| [`{f}.jpg`]({f}.jpg) | {what} |\n')
        for name, (f, _, what) in CROPS.items():
            fh.write(f'| [`{name}.jpg`]({name}.jpg) | {what} (from `{f}`) |\n')
    print(len(FRAMES), 'frames and', len(CROPS), 'crops ->', OUT)


if __name__ == '__main__':
    main()
