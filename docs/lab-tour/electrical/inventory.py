"""CB154's electrical inventory, from the seven shorts Sterling filmed on 2026-12-16, as one list.

    python electrical/inventory.py      # writes electrical/inventory.csv and inventory.json (for scene/electrical.js)

Every row is one physical thing: a disconnect, transformer, receptacle, switch, box, label, cord or conduit run. Each
row names the per-short review items it merges (review/<short>.json, one list per short, written from the frames
and the transcript); the frames, transcript times and verbatim markings come from those, the position and the links
from here. Columns of inventory.csv, in the style of ../populate/inventory.csv:
  id, name, kind, circuit (which supply it belongs to, for color), x_m, y_m, elev_m (plan meters; for a run, its
  midpoint), labels (every legible marking, verbatim), status ("readable": its key marking or rating is legible in a
  frame; "estimate": inferred), position ("posed": measured from frames whose poses were solved against the walk;
  "estimate": placed by eye from the frames and the plan), frames (frame files: short id and milliseconds),
  transcript (short id, m:ss and what Sterling says), links (what it feeds or is fed from), notes, sources (the
  review items merged).
Plan coordinates as everywhere in ../: x right of the Facilities plan's page-left wall, y down the page, h above the
floor. The plan's north is page-left, so page-top is east, page-right south, page-bottom west. The enclosure fills
x 0-5.20, y 0-3.14; its outside faces are x = 5.20 (page-right) and y = 3.14 (page-bottom); its roof is at about 3.2 m.
Positions measured from posed frames are applied from posed.json (place.py), when it exists.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = {   # YouTube id -> title, length (all unlisted, BYU VCL channel, uploaded 2026-12-16 19:28-19:58 UTC)
    'UXc_xKFjJfM': ('electrical setup in the powder Room enclosure', '2:54'),
    'BdAqLFg46QE': ('electrical setup 2', '2:57'),
    'tiKVW2-SjcM': ('electrical setup part 3', '3:01'),
    'lg9oMclvZug': ('electrical setup part 4', '3:01'),
    'HlfalkyseHk': ('electrical setup part 4 (second clip)', '1:48'),
    'UZ6DOAEWNPg': ('electrical setup part 5', '3:01'),
    'MBqK8GPwsic': ('electrical setup part 6', '2:14'),
}
SHORT = {v[:4].rstrip('_'): v for v in SHORTS}   # 'UZ6D' -> 'UZ6DOAEWNPg', 'UXc' -> 'UXc_xKFjJfM'

CIRCUITS = {
    'feeder480': {'name': '480 V feeder (1LH-2,4,6)', 'color': '#dc2626'},
    'atomizer400': {'name': '400Y/231 V atomizer supply', 'color': '#ea580c'},
    'r120': {'name': '120 V receptacles', 'color': '#2563eb'},
    'counter': {'name': '120 V counter (GFCI)', 'color': '#0891b2'},
    'tl208': {'name': '208 V 3Ø twist-lock', 'color': '#7c3aed'},
    'lighting': {'name': 'Lighting', 'color': '#ca8a04'},
    'other': {'name': 'Not traced', 'color': '#6b7280'},
}

ITEMS, RUNS = [], []


def I(id, name, kind, circuit, pos, src, **kw):
    ITEMS.append(dict(id=id, name=name, kind=kind, circuit=circuit, pos=pos, src=src, **kw))


def R(id, name, kind, circuit, pts, src, **kw):
    RUNS.append(dict(id=id, name=name, kind=kind, circuit=circuit, pts=pts, src=src, **kw))


# ------------------------------------------------------------------ the atomizer's supply: 480 V -> 400Y/231 V
I('disc-1lh', 'Disconnect, feeder from panel 1LH (Square D VHU362, non-fusible)', 'disconnect', 'feeder480',
  (5.20, 0.20, 1.60), ['UZ6D-02', 'tiKV-01', 'BdAq-25'], n='+x', size=(0.24, 0.46, 0.15), callout=True, side='R',
  label='VHU362: "1LH-2,4,6"', status='readable',
  labels='Schneider Electric VisiPacT heavy-duty safety switch, SQUARE D; rating label "VHU362 / Type 1 / 60A / '
         '600V~ / 600V⎓ / 15262233"; handwritten on its top edge "1LH-2,4,6 Feeds X-former"; sticker "EMERGENCY '
         'DISCONNECT / DESCONEXIÓN DE EMERGENCIA"; handle up at ON. Its window shows three poles with brown, orange '
         'and yellow conductors (the 480 V color code) and no fuses',
  links='Fed from panel 1LH, circuits 2, 4 and 6 (its label), by the EMT from its top-left hub, which rises to the '
        'ceiling and enters the page-top wall (run-1lh). Feeds the transformer primary through the EMT from its '
        'top-right hub, up and over the enclosure (run-xfmr-primary).',
  notes='On the outside of the enclosure\'s page-right face, the box nearer the page-top wall, not on the page-top '
        'wall where the room model had it. The U in VHU362 is Square D\'s non-fusible version. E1.0 names the source '
        'panel 1LA (40 A 3-pole breaker, 60 A disconnect); the label here says 1LH. The breaker itself is not seen.')
I('disc-load', 'Disconnect, transformer to atomizer (Square D VH362, fused 40 A)', 'disconnect', 'atomizer400',
  (5.20, 0.47, 1.60), ['UZ6D-01', 'tiKV-02', 'BdAq-20'], n='+x', size=(0.24, 0.46, 0.15), callout=True, side='R',
  label='VH362, fused 3 × 40 A', status='readable',
  labels='Schneider Electric VisiPacT heavy-duty safety switch, SQUARE D; rating label "VH362 / Type 1 / 60A / '
         '600V~ / 600V⎓ / 15262142"; handwritten on its cover "from x former to equipment"; sticker "EMERGENCY '
         'DISCONNECT / DESCONEXIÓN DE EMERGENCIA"; handle up at ON; fuses see fuses-vh362',
  links='Fed from the transformer secondary by an EMT into its top (run-xfmr-secondary); feeds the atomizer\'s IEC '
        '60309 receptacle through the other EMT from its top (run-atomizer).',
  notes='E1.0\'s "60 A disconnect fused at 40 A": confirmed, three 40 A fuses inside.')
I('fuses-vh362', 'Fuses in disc-load: three Bussmann FUSETRON FRS-R-40 (40 A, Class RK5, 600 V)', 'other',
  'atomizer400', (5.20, 0.47, 1.30), ['BdAq-27'], hide=True, status='readable',
  frames_first=['BdAqLFg46QE_t121620', 'BdAqLFg46QE_t129701'],
  labels='Bussmann; FUSETRON; ENERGY EFFICIENT; DUAL-ELEMENT TIME-DELAY; CLASS RK5 FUSE; FRS-R-40 AMP; 600Vac; '
         'AC IR 200kA; 250Vdc; DC IR 20kA (all three; checked at full resolution)',
  links='Inside disc-load.')
I('lbl-1lh', 'Handwritten circuit label "1LH-2,4,6 Feeds X-former"', 'label', 'feeder480', (5.20, 0.20, 1.86),
  ['UZ6D-02', 'tiKV-01', 'BdAq-25'], n='+x', size=(0.22, 0.03, 0.01), status='readable',
  frames_first=['UZ6DOAEWNPg_t082967', 'UZ6DOAEWNPg_t050467', 'tiKVW2-SjcM_t015333'],
  labels='1LH-2,4,6 Feeds X-former', links='On the top edge of disc-1lh.',
  notes='Checked at full resolution in UZ6DOAEWNPg (2 frames); BdAqLFg46QE and tiKVW2-SjcM show the same marking.')
I('lbl-xfmr-eq', 'Handwritten label "from x former to equipment"', 'label', 'atomizer400', (5.20, 0.47, 1.86),
  ['UZ6D-01', 'tiKV-02', 'BdAq-20'], n='+x', size=(0.22, 0.03, 0.01), status='readable',
  frames_first=['UZ6DOAEWNPg_t077767', 'UZ6DOAEWNPg_t057500', 'tiKVW2-SjcM_t129667'],
  labels='from x former to equipment', links='On the cover of disc-load.')
I('xfmr', 'Transformer, Federal Pacific T48LH40-45: 45 kVA, 480 V delta to 400Y/231 V', 'transformer', 'feeder480',
  (0.0, 3.64, 0.43), ['lg9o-15', 'UZ6D-12', 'MBqK-03'], n='+x', size=(0.60, 0.86, 0.50), callout=True, side='L',
  label='Transformer, 45 kVA', status='readable',
  labels='Nameplate: FEDERAL PACIFIC; CATALOG NO. T48LH40-45; 45 KVA; 150 C RISE; IMP 4.30 %; PRIMARY 480 (H) '
         'delta; SECONDARY 400Y/231 (X) wye; 3 PHASE; 60 HZ; WEIGHT 455 LBS.; 220 C INSULATION SYSTEM; FH4G; '
         'AMBIENT TEMP 40 C MAX; FILE E37783; MODEL 36 B; SERIES M; MADE IN MEXICO; DRY TYPE TRANSFORMER CLASS AA; '
         'tap table 506/494/480/468/456/443/433 V at 51.3-60.0 A (54.1 A at 480 V)',
  links='Primary from disc-1lh (run-xfmr-primary); secondary to disc-load (run-xfmr-secondary). Both arrive as EMT '
        'down the page-left wall and change to flexible metal conduit into its side. Sterling (lg9oMclvZug 2:14-2:55): '
        'those are its only connections.',
  notes='45 kVA, not the 30 kVA E1.0 shows; 54.1 A at 480 V on the tap table equals 45 kVA / (sqrt(3) x 480), which '
        'checks the rating independently. It stands on the floor in the corner of the page-left (north) block wall '
        'and the enclosure\'s page-bottom face, next to the sealed door 154-1, not above a door. Size estimated.')
I('lbl-nameplate', 'Transformer nameplate, reverse-feed and DANGER labels', 'label', 'feeder480', (0.50, 3.64, 0.78),
  ['lg9o-15', 'lg9o-16', 'lg9o-17'], n='+x', size=(0.22, 0.30, 0.005), status='readable',
  frames_first=['lg9oMclvZug_t114300', 'lg9oMclvZug_t121000', 'lg9oMclvZug_t122533'],
  labels='Nameplate as on xfmr; "Reverse Feed (Back-feed), or Step-Up Operation" instruction label; DANGER / DANGER / '
         'PELIGRO "HAZARDOUS VOLTAGE" labels in English, French and Spanish. No phone number on any.',
  links='On the front of xfmr.')
I('iec-wall', 'IEC 60309 receptacle (red, 380-415 V class): the atomizer\'s supply', 'receptacle', 'atomizer400',
  (4.0, 0.0, 0.42), ['UXc-21', 'BdAq-09'], n='+y', size=(0.16, 0.22, 0.16), callout=True, side='L',
  label='Atomizer IEC 60309 (red)',
  links='Fed from disc-load by run-atomizer, which drops down the page-top wall into its top. The atomizer\'s supply '
        'cord plugs into it (cord-atomizer).',
  notes='Inside the enclosure on the page-top wall behind the vacuum pump, facing down under an angled hood. Red marks '
        'the 380-415 V class; the 32 A, 3P+N+E rating E1.0 gives is not legible. The only IEC 60309 wall receptacle, '
        'and no Type F (Schuko) receptacle appears anywhere.')
I('atom-out-upper', 'Atomizer base outlet, upper: Bals 16 A 3P+PE 380-415 V (vacuum pump)', 'receptacle',
  'atomizer400', (3.75, 0.45, 0.50), ['UXc-24', 'BdAq-08'], n='-x', size=(0.10, 0.12, 0.08), status='readable',
  links='On a bracket on the atomizer\'s blue frame; the vacuum pump\'s red 16 A plug is in it (cord-vacpump).')
I('atom-out-lower', 'Atomizer base outlet, lower: 32 A, with the heat exchanger\'s Schneider PKF32F735 plug',
  'receptacle', 'atomizer400', (3.75, 0.45, 0.30), ['UXc-27', 'UXc-26', 'BdAq-08'], n='-x', size=(0.10, 0.12, 0.10),
  callout=True, side='L', label='Heat exch. → atomizer', status='readable',
  links='The heat exchanger\'s black cord ends in the red Schneider PratiKa PKF32F735 plug (32 A, 3P+N+E, 346-415 V, '
        'IP67) mated here (cord-hx). So the heat exchanger runs from the atomizer\'s own outlet, on the 400Y/231 V '
        'side.',
  notes='Sterling traces the heat exchanger\'s cord by hand to "that bottom" connection (BdAqLFg46QE 0:22-0:40) '
        'through a tangle of black cords, so the trace rests on his reading. PKF is Schneider\'s PratiKa plug '
        'series, which makes the housing it is in a socket outlet.')
I('harting', 'Multi-pin industrial connector hood on the atomizer frame', 'other', 'atomizer400', (3.70, 0.40, 0.62),
  ['UXc-28'], n='-x', size=(0.08, 0.10, 0.06), status='estimate')
I('lbl-imax', 'Label "... I max 13A" on the atomizer frame', 'label', 'atomizer400', (3.75, 0.45, 0.58), ['UXc-29'],
  n='-x', size=(0.08, 0.04, 0.005), status='readable')
I('atom-switch', 'Atomizer main switch (red rotary on a yellow plate, blue cabinet)', 'switch', 'atomizer400',
  (3.65, 0.62, 1.15), ['UZ6D-17', 'BdAq-18'], n='+y', size=(0.08, 0.08, 0.05), status='estimate')

# ------------------------------------------------------------------ heat exchanger (black AMAZEMET cabinet, page-top wall)
I('hx-switch', 'Heat exchanger main switch (red rotary on a yellow plate)', 'switch', 'atomizer400',
  (1.74, 0.45, 0.65), ['Hlfa-35', 'BdAq-05'], n='+x', size=(0.08, 0.08, 0.05), status='estimate',
  labels='AMAZEMET (cabinet brand); switch legend not readable')
I('lbl-hx', 'Heat exchanger nameplate (black metal, on its side)', 'label', 'atomizer400', (1.20, 0.35, 0.50),
  ['UXc-38'], n='+x', size=(0.10, 0.07, 0.005), status='estimate', labels='not readable')
I('jbC3', 'Junction box C3, blank cover, beside the heat exchanger: not in use', 'junction_box', 'other',
  (1.05, 0.0, 0.32), ['BdAq-01', 'UXc-36'], n='+y', size=(0.11, 0.11, 0.05), callout=True, side='L',
  label='Blank box: no Type F', status='readable', labels='none (blank cover)',
  links='EMT up the page-top wall to the enclosure ceiling (run-c3-up) and along the floor to C2 (run-c2-c3).',
  notes='Sterling (BdAqLFg46QE 0:03): "I\'m not seeing any markings on this one"; (0:46), after tracing the heat '
        'exchanger\'s cord to the atomizer: "which means that\'s not being used". Where E1.0 would put the heat '
        'exchanger\'s Type F receptacle on 1PA-3,5 is the obvious guess for it; nothing on it says so.')

# ------------------------------------------------------------------ 120 V inside the enclosure
I('rA1', 'Receptacle A1 (in-use cover), inner page-bottom face by the strip door', 'receptacle', 'r120',
  (3.40, 3.12, 0.38), ['UXc-05', 'Hlfa-17'], n='-y', size=(0.12, 0.16, 0.07), callout=True, side='L',
  label='5-20R chain A1-B4', links='Fed from above by the EMT drop V1 (run-v1); floor EMT on to A2 (run-a1-a2).')
I('rA2', 'Receptacle A2, NEMA 5-20R, inner page-bottom face under the desk', 'receptacle', 'r120',
  (2.75, 3.12, 0.45), ['UXc-02', 'Hlfa-21'], n='-y', size=(0.12, 0.16, 0.07), status='readable',
  labels='No printed marking legible on the device or its cover; NEMA 5-20R configuration (T-shaped neutral slot), so 20 A 125 V',
  links='From A1 (run-a1-a2); EMT on to A3 (run-a2-a3). A black plug in its upper outlet.')
I('rA3', 'Receptacle A3, NEMA 5-20R, inner page-bottom face under the prep table', 'receptacle', 'r120',
  (1.95, 3.12, 0.45), ['UXc-30', 'Hlfa-24'], n='-y', size=(0.12, 0.16, 0.07), status='readable',
  labels='No printed marking legible on the device or its cover; NEMA 5-20R configuration (T-shaped neutral slot), so 20 A 125 V',
  links='From A2; floor EMT on around the corner to B4 (run-a3-b4).')
I('rB4', 'Receptacle B4, NEMA 5-20R, page-left wall inside', 'receptacle', 'r120', (0.02, 1.88, 0.32),
  ['UXc-33', 'Hlfa-26', 'BdAq-16'], n='+x', size=(0.12, 0.16, 0.07), status='readable',
  labels='No printed marking legible (an embossed mark on the cover corner is not); NEMA 5-20R configuration (T-shaped neutral slot), so 20 A 125 V',
  links='End of the A1-A2-A3-B4 chain. Sterling (HlfalkyseHk 1:07): "this one just goes all the way around and '
        'terminates here"; (UXc_xKFjJfM 1:49) "it\'s all on the same breaker then".')
I('rB3', 'Receptacle B3, old ivory NEMA 5-15R, flush in the page-left wall', 'receptacle', 'other',
  (0.0, 2.20, 0.42), ['UXc-34', 'Hlfa-28', 'BdAq-15'], n='+x', size=(0.08, 0.13, 0.02), status='readable',
  labels='No printed marking legible; NEMA 5-15R configuration (two parallel slots and a ground hole), so 15 A 125 V',
  links='In the block wall, so fed from inside the wall; not traced.',
  notes='Sterling (UXc_xKFjJfM 2:00): "it seems to be just wall power, like maybe what was originally there".')
I('rC1', 'Receptacle C1, flush in the page-top wall (in-use cover)', 'receptacle', 'other', (0.50, 0.0, 0.45),
  ['UXc-10', 'BdAq-13'], n='+y', size=(0.08, 0.13, 0.03), status='estimate', links='In the wall; not traced.')
I('rC2', 'Receptacle C2, NEMA 5-20R (Intermatic in-use cover), page-top wall', 'receptacle', 'r120',
  (0.75, 0.02, 0.32), ['UXc-11', 'Hlfa-14', 'BdAq-14'], n='+y', size=(0.12, 0.16, 0.07), status='readable',
  labels='INTERMATIC (the in-use cover, on its side and molded on the inner plate); NEMA 5-20R configuration (T-shaped neutral slot), so 20 A 125 V',
  links='Floor EMT to C3 (run-c2-c3), then up to the enclosure ceiling (run-c3-up). Both outlets empty.')
I('rC4', 'Receptacle C4, NEMA 5-15R, flush in the page-top wall by the heat exchanger', 'receptacle', 'other',
  (1.81, 0.0, 0.48), ['BdAq-04', 'UXc-39', 'Hlfa-34'], n='+y', size=(0.08, 0.13, 0.03), status='readable',
  labels='No printed marking legible; NEMA 5-15R configuration (two parallel slots and a ground hole), so 15 A 125 V',
  links='Only the AirGradient monitor\'s USB charger is plugged into it (cord-airgradient).',
  notes='The only US 120 V receptacle next to the heat exchanger. Sterling (BdAqLFg46QE 0:08): "that\'s just going to '
        'be air gradient".')
I('rG', 'Receptacle G (in-use cover), inner page-right face by the page-top wall', 'receptacle', 'r120',
  (5.18, 0.30, 1.10), ['Hlfa-30', 'Hlfa-31'], n='-x', size=(0.12, 0.16, 0.07), status='estimate',
  links='Fed from above by the EMT drop V4 (run-v4); a black plug is in it.',
  notes='A clamp-on camera arm is fixed to V4 above it.')
I('lsw1', 'Light switch 1 (in-use cover), inner page-right face', 'light_switch', 'lighting', (5.18, 0.45, 1.20),
  ['UXc-12'], n='-x', size=(0.11, 0.15, 0.06), status='estimate',
  links='EMT riser to the enclosure ceiling (run-lsw).', notes='Sterling (UXc_xKFjJfM 0:20): "this is just the light switch".')
I('lsw2', 'Light switch 2 (in-use cover), inner page-right face', 'light_switch', 'lighting', (5.18, 0.52, 1.20),
  ['UXc-13'], n='-x', size=(0.11, 0.15, 0.06), status='estimate', links='EMT riser to the enclosure ceiling (run-lsw).')
I('strip-in', 'Surge strip, about 12 outlets + USB, inner page-bottom face', 'power_strip', 'r120',
  (3.50, 3.12, 1.32), ['UXc-08', 'Hlfa-20'], n='-y', size=(0.07, 0.45, 0.05), status='estimate',
  links='A black cable from its top outlet runs up the wall (cord-strip-in).')
I('strip-white', 'White power strip with lit rocker, on the prep table', 'power_strip', 'other', (2.30, 2.95, 0.90),
  ['Hlfa-25'], n='up', size=(0.06, 0.30, 0.04), status='estimate')
I('lbl-green', 'Small green tape label above the inner surge strip', 'label', 'other', (3.50, 3.12, 1.75), ['UXc-09'],
  n='-y', size=(0.05, 0.02, 0.005), status='estimate', labels='not readable')
I('nilfisk', 'Nilfisk 118 EXP vacuum (120 V), unplugged', 'other', 'other', (0.35, 0.35, 0.30), ['BdAq-12'], hide=True,
  status='readable', notes='An appliance; listed because its cord is the one loose plug in that corner.')

# ------------------------------------------------------------------ 120 V on the outside of the enclosure and above it
I('r-top', 'Receptacle, NEMA 5-20R, top of the enclosure\'s page-bottom face (dehumidifier)', 'receptacle', 'r120',
  (2.93, 3.14, 3.08), ['Hlfa-03', 'MBqK-17', 'lg9o-21', 'UZ6D-23'], n='+y', size=(0.12, 0.12, 0.06), callout=True,
  side='L', label='5-20R: dehumidifier', status='readable',
  links='The dehumidifier\'s cord is in its upper outlet (cord-dehum). EMT down to the switch box sw-out (run-top-sw); '
        'flex and MC cable onto the roof (run-top-roof).',
  notes='Sterling (HlfalkyseHk 0:02): "that\'s just sort of the termination point".')
I('sw-out', 'Switch box (single toggle), outer page-bottom face by the H2D printer', 'switch', 'r120',
  (2.93, 3.14, 1.30), ['Hlfa-10', 'UZ6D-09'], n='+y', size=(0.11, 0.11, 0.05), status='estimate',
  links='Only connection: the EMT up to r-top (run-top-sw). What it switches is not shown.',
  notes='Sterling (HlfalkyseHk 0:12-0:43) is unsure what it controls.')
I('strip-out', 'Surge strip, 12 outlets + USB-A/C, outer page-bottom face by the H2D', 'power_strip', 'r120',
  (3.08, 3.14, 1.35), ['Hlfa-02', 'MBqK-02', 'UZ6D-10'], n='+y', size=(0.07, 0.45, 0.05), status='estimate',
  links='Next to sw-out; its own cord runs down (the landmark list\'s "black power supply on the conduit").')
I('r-high', 'Receptacle, NEMA 5-20R, high on the page-top wall above the enclosure roof', 'receptacle', 'other',
  (3.50, 0.0, 3.85), ['MBqK-26', 'UZ6D-33'], n='+y', size=(0.12, 0.12, 0.06), status='readable',
  labels='No printed marking legible; NEMA 5-20R configuration (T-shaped neutral slot), so 20 A 125 V, on the raised cover of a 4 in square box',
  links='On an EMT run along the page-top wall (run-high); an MC cable leaves it and loops down (run-high-mc).',
  notes='Sterling (MBqK8GPwsic): "was already there". Position along the wall uncertain (+-1 m).')
I('jb-roof-1', 'Junction box on the roof behind r-top', 'junction_box', 'r120', (3.20, 2.85, 3.22),
  ['lg9o-23', 'Hlfa-06', 'MBqK-24'], n='up', size=(0.11, 0.11, 0.05), status='estimate',
  links='Flex from r-top; armored cables on along the roof (run-mc-blkwht).')
I('jb-roof-2', 'Junction box on the roof edge under the insulated pipe', 'junction_box', 'other', (2.30, 3.05, 3.22),
  ['MBqK-30'], n='up', size=(0.11, 0.11, 0.05), status='estimate')
I('jb-roof-3', 'Junction box on the roof near the page-right edge', 'junction_box', 'other', (4.90, 2.60, 3.24),
  ['UZ6D-25'], n='up', size=(0.11, 0.08, 0.05), status='estimate')
I('jb-roof-4', 'Box at the roof edge where flex whips meet', 'junction_box', 'other', (5.10, 0.80, 3.24),
  ['lg9o-13'], n='up', size=(0.11, 0.11, 0.05), status='estimate')
I('jb-ceiling', 'Octagon box on the building ceiling, MC cable down to the roof', 'junction_box', 'other',
  (4.50, 1.20, 4.15), ['lg9o-14'], n='down', size=(0.10, 0.10, 0.05), status='estimate')
I('jb-old', 'Old painted junction box at the ceiling (light drops)', 'junction_box', 'lighting', (0.90, 4.00, 4.10),
  ['MBqK-09'], n='down', size=(0.10, 0.10, 0.05), status='estimate',
  links='Flex drops to two LED fixtures (run-light-drops); painted conduits up to the ceiling.')
I('mc-end', 'Loose MC cable end with a wire nut, no box, on the roof', 'other', 'other', (4.30, 0.70, 3.22),
  ['lg9o-07'], n='up', size=(0.05, 0.05, 0.03), status='estimate', callout=True, side='R',
  label='MC cable end, no box',
  notes='An orange twist-on connector on an MC cable end, outside any box. Whether it is live cannot be told from the '
        'video. Worth checking.')
I('lbl-blkwht', 'Yellow tag "BLK/WHT" on an MC cable on the roof', 'label', 'other', (3.90, 2.90, 3.22), ['MBqK-25'],
  n='up', size=(0.05, 0.02, 0.005), status='readable', labels='BLK/WHT')
I('estop-yellow', 'Yellow push-button station (green and red), on a table leg', 'switch', 'other', (1.20, 4.40, 0.70),
  ['UZ6D-11'], n='+y', size=(0.08, 0.14, 0.06), status='estimate', links='Not traced.')
I('box-gray', 'Gray latched plastic enclosure inside the page-right strip door', 'other', 'other', (5.10, 0.85, 1.30),
  ['UZ6D-15'], n='-x', size=(0.25, 0.30, 0.15), status='estimate', links='Not traced.')
I('box-dark', 'Small dark box on the page-top wall with a cord dropping to it', 'other', 'other', (1.00, 0.0, 0.90),
  ['UZ6D-31'], n='+y', size=(0.08, 0.10, 0.04), status='estimate')

# ------------------------------------------------------------------ sink counter (page-right wall, x = 7.86)
I('gfci', 'GFCI receptacle, Leviton 20 A (5-20R), sink counter', 'gfci', 'counter', (7.86, 0.45, 1.05),
  ['tiKV-11', 'UXc-17', 'BdAq-22'], n='-x', size=(0.12, 0.16, 0.06), callout=True, side='R', label='Counter GFCI 5-20R',
  status='readable', labels='LEVITON; RESET / TEST; TEST MONTHLY / TEST MENSUEL; FOLLOW INSTRUCTIONS / SUIVEZ '
  'INSTRUCTIONS; NEMA 5-20R configuration (T-shaped neutral slots), so 20 A 125 V; indicator lit green. Raised '
  '4 in square cover, its stamped rating partly legible (like "5.5 CU IN")',
  links='Fed by the EMT down the page-top/page-right corner (run-counter); protects the '
  'receptacle r-counter2 downstream (Sterling, tiKVW2-SjcM 0:39: "at least one of them has the ground fault").')
I('r-counter2', 'Receptacle, NEMA 5-20R (not GFCI), sink counter', 'receptacle', 'counter', (7.86, 1.42, 1.05),
  ['tiKV-14', 'UXc-18'], n='-x', size=(0.12, 0.16, 0.06), status='estimate',
  links='From gfci along the backsplash EMT; a white USB adapter is plugged into its upper outlet.')
I('plate-blank', 'Two-gang stainless blank plate on the backsplash', 'junction_box', 'counter', (7.86, 0.95, 1.03),
  ['tiKV-13', 'BdAq-24'], n='-x', size=(0.12, 0.12, 0.01), status='readable', labels='none (blank)')
I('twistlock', 'Twist-lock receptacle, Hubbell 30 A, plate "120/208V 3Ø 5W"', 'receptacle', 'tl208',
  (7.86, 1.95, 1.10), ['tiKV-17', 'Hlfa-38', 'UXc-19', 'UZ6D-26'], n='-x', size=(0.075, 0.12, 0.012), callout=True,
  side='R', label='208 V 3Ø 30 A twist-lock', status='readable',
  labels='Stainless single-gang plate engraved in red "120/208V 3Ø 5W"; ring "HUBBELL VARI-LOAD TWIST-LOCK®", "30A", '
         '"... 30 A. [not readable] V. MAX."',
  links='Flush in the block wall behind the sink; its conduit is in the wall, so its panel and circuit are not shown.',
  notes='A 120/208 V wye, 3-phase, 5-wire (4-pole + ground) locking receptacle: 208 V between any two of its phases. '
        'Its face has four slots and a center contact, which is not the standard NEMA L21-30R face, so the catalog '
        'number needs a look on site. Sterling (tiKVW2-SjcM 0:57, 1:22): "I wonder why there\'s a 208 volt showing '
        'right there".')
I('fuses-counter', 'Three loose cartridge fuses (green labels) on the sink counter', 'other', 'other',
  (7.55, 1.75, 0.93), ['tiKV-16', 'Hlfa-39'], n='up', size=(0.10, 0.03, 0.06), status='estimate',
  labels='not readable (motion blur)', notes='Green labels like the Bussmann FUSETRON fuses in disc-load, so possibly '
  'spares; their ratings are not legible in any frame.')

# ------------------------------------------------------------------ lighting and loads (listed; not drawn)
I('led-enclosure', 'LED strip fixtures on the enclosure ceiling', 'other', 'lighting', (2.13, 1.57, 3.12),
  ['Hlfa-12', 'UZ6D-07'], hide=True, status='estimate', links='Switched by lsw1/lsw2 (assumed).')
I('led-room', 'The room\'s LED strip fixtures hung over and beside the enclosure', 'other', 'lighting',
  (1.5, 3.8, 3.0), ['MBqK-06', 'MBqK-10', 'MBqK-16', 'lg9o-02', 'tiKV-09', 'UZ6D-22', 'BdAq-29'], hide=True,
  status='estimate')
I('dehum', 'Ceiling-hung dehumidifier (the load on r-top)', 'other', 'r120', (3.30, 2.60, 3.65), ['MBqK-21'],
  hide=True, status='estimate', notes='Equipment, listed for the cord\'s other end.')
I('cpump', 'Condensate pump under the dehumidifier (unplugged)', 'other', 'other', (2.95, 2.80, 3.50), ['MBqK-20'],
  hide=True, status='estimate')

# ------------------------------------------------------------------ conduit runs (EMT unless noted) and cords
E = 3.45      # height of the runs along the walls above the enclosure roof
R('run-1lh', 'EMT, panel 1LH feeder: page-top wall at the ceiling down to disc-1lh', 'emt', 'feeder480',
  [(5.27, 0.02, 4.05), (5.27, 0.26, 4.0), (5.27, 0.26, 1.84)], ['UZ6D-05', 'tiKV-03', 'lg9o-10', 'BdAq-26', 'lg9o-03'],
  dia=0.032, status='readable', labels='1" EMT (strap stamp and tube print on the disconnect conduits)',
  links='From panel 1LH (not shown) through the page-top wall into disc-1lh\'s top-left hub.',
  notes='Sterling (tiKVW2-SjcM 0:05): "that just goes into the wall"; (UZ6DOAEWNPg 1:23) "probably building ground". '
        'More likely it is the feeder from 1LH: the only conduit into this box from outside.')
R('run-xfmr-primary', 'EMT, disc-1lh to the transformer primary: up, over the enclosure, down the page-left wall',
  'emt', 'feeder480', [(5.27, 0.14, 1.84), (5.27, 0.14, E), (5.10, 0.06, E + 0.1), (0.10, 0.06, E + 0.1),
  (0.06, 0.10, E + 0.1), (0.06, 3.20, E + 0.1), (0.05, 3.30, 3.0), (0.05, 3.30, 0.95), (0.03, 3.40, 0.55)],
  ['UZ6D-06', 'tiKV-04', 'lg9o-18', 'MBqK-04', 'tiKV-20', 'lg9o-06', 'MBqK-29'], dia=0.032, status='estimate',
  links='disc-1lh top-right hub to xfmr; flexible metal conduit for the last 0.5 m into its side.',
  notes='Sterling (UZ6DOAEWNPg 0:12): "it\'s also this one that goes up and all the way around". The route across the '
        'roof is not filmed end to end: the two EMTs along the page-top wall above the roof, and the pair coming over '
        'the enclosure\'s page-bottom edge into the transformer corner, are.')
R('run-xfmr-secondary', 'EMT, transformer secondary to disc-load: the same route back', 'emt', 'atomizer400',
  [(5.27, 0.53, 1.84), (5.27, 0.53, E), (5.10, 0.16, E), (0.16, 0.16, E), (0.16, 3.20, E), (0.05, 3.22, 3.0),
   (0.05, 3.22, 0.95), (0.03, 3.36, 0.50)], ['UZ6D-04', 'tiKV-06', 'lg9o-19', 'MBqK-05', 'BdAq-21'], dia=0.032,
  status='estimate', links='xfmr to disc-load.',
  notes='Sterling (UZ6DOAEWNPg 1:15): "this is one of the hookups into the transformer".')
R('run-atomizer', 'EMT, disc-load to the atomizer\'s IEC 60309 receptacle: over the roof, down the page-top wall inside',
  'emt', 'atomizer400', [(5.27, 0.41, 1.84), (5.27, 0.41, E - 0.1), (5.05, 0.10, E - 0.1), (4.0, 0.10, E - 0.1),
  (4.0, 0.04, 3.2), (4.0, 0.04, 0.55)], ['UZ6D-03', 'tiKV-05', 'tiKV-18', 'UXc-20', 'UZ6D-18', 'Hlfa-32', 'BdAq-11'],
  dia=0.032, status='estimate', links='disc-load to iec-wall.',
  notes='Sterling (UZ6DOAEWNPg 1:12): "I guess this is going to the atomizer"; (tiKVW2-SjcM 2:15) "this big one on top '
        'that just goes directly down there, and so that\'s our big atomizer one"; (UXc_xKFjJfM 0:32) "the massive, '
        'massive one ... the atomizer". Where it passes the roof is placed by eye.')
R('cord-atomizer', 'Atomizer supply cord, from the red IEC plug to the atomizer', 'cord', 'atomizer400',
  [(4.0, 0.08, 0.30), (3.90, 0.25, 0.05), (3.60, 0.45, 0.05), (3.50, 0.50, 0.30)], ['UXc-22', 'UXc-23', 'BdAq-10'],
  dia=0.022, status='estimate')
R('cord-hx', 'Heat exchanger power cord, to the atomizer\'s lower outlet', 'cord', 'atomizer400',
  [(1.75, 0.55, 0.06), (2.40, 0.60, 0.03), (3.30, 0.50, 0.03), (3.72, 0.45, 0.25)], ['BdAq-07'], dia=0.016,
  status='estimate', notes='Sterling (BdAqLFg46QE 0:22): "looks like it\'s getting powered from there"; (0:35) '
  '"that\'s what plugs in right over there, to that bottom".')
R('cord-vacpump', 'Vacuum pump cord, from the Bals 16 A outlet to the pump', 'cord', 'atomizer400',
  [(3.72, 0.42, 0.50), (3.90, 0.35, 0.20), (4.05, 0.30, 0.05)], ['UXc-25', 'UZ6D-19', 'BdAq-19'], dia=0.015,
  status='estimate')
R('run-v1', 'EMT drop V1: enclosure ceiling to A1', 'emt', 'r120', [(3.42, 3.10, 3.15), (3.42, 3.10, 0.46)],
  ['Hlfa-16', 'UXc-06'], dia=0.021, status='estimate',
  notes='Sterling (UXc_xKFjJfM 1:08): "that one goes straight up". Where it goes above the enclosure ceiling is not shown.')
R('run-a1-a2', 'Floor EMT, A1 to A2', 'emt', 'r120', [(3.40, 3.10, 0.30), (3.40, 3.10, 0.08), (2.75, 3.10, 0.08),
  (2.75, 3.10, 0.38)], ['UXc-04', 'Hlfa-19'], dia=0.021, status='estimate')
R('run-a2-a3', 'EMT, A2 to A3 under the desk and prep table', 'emt', 'r120', [(2.75, 3.10, 0.52), (2.70, 3.10, 0.80),
  (2.00, 3.10, 0.80), (1.95, 3.10, 0.52)], ['UXc-03', 'Hlfa-23'], dia=0.021, status='estimate')
R('run-a3-b4', 'Floor EMT, A3 around the inside corner to B4', 'emt', 'r120', [(1.95, 3.10, 0.38), (1.95, 3.10, 0.08),
  (0.04, 3.10, 0.08), (0.04, 1.88, 0.08), (0.04, 1.88, 0.26)], ['UXc-31', 'Hlfa-27', 'BdAq-17'], dia=0.021,
  status='estimate', notes='Sterling (UXc_xKFjJfM 1:23): "and then over here just wrapping right around".')
R('run-c2-c3', 'Floor EMT, C2 to C3 along the page-top wall', 'emt', 'r120', [(0.75, 0.04, 0.25), (0.75, 0.04, 0.08),
  (1.05, 0.04, 0.08), (1.05, 0.04, 0.26)], ['UXc-35', 'BdAq-03'], dia=0.021, status='estimate')
R('run-c3-up', 'EMT riser V6, C3 up the page-top wall to the enclosure ceiling', 'emt', 'r120',
  [(1.05, 0.04, 0.38), (1.08, 0.04, 3.15)], ['UXc-37', 'Hlfa-15', 'BdAq-02'], dia=0.021, status='estimate',
  notes='Sterling (UXc_xKFjJfM 2:37): "connects over to this up there".')
R('run-v4', 'EMT drop V4, enclosure ceiling to receptacle G', 'emt', 'r120', [(5.16, 0.30, 3.15), (5.16, 0.30, 1.18)],
  ['Hlfa-29'], dia=0.021, status='estimate')
R('run-lsw', 'EMT risers from the two light switches to the enclosure ceiling', 'emt', 'lighting',
  [(5.16, 0.48, 1.28), (5.16, 0.48, 3.15)], ['UXc-14', 'UXc-15'], dia=0.021, status='readable',
  labels='tube print "INCH MARK", "...LVERSLICK" (SILVERSLICK EMT)')
R('run-top-sw', 'EMT on the outer page-bottom face, sw-out up to r-top', 'emt', 'r120',
  [(2.93, 3.17, 1.36), (2.93, 3.17, 3.02)], ['Hlfa-01', 'MBqK-01', 'UZ6D-08', 'lg9o-22'], dia=0.021, status='readable',
  labels='tube print "GUIDE LINE"')
R('run-top-roof', 'Flex and MC cable from r-top onto the roof to jb-roof-1', 'flex', 'r120',
  [(2.93, 3.12, 3.12), (3.05, 2.95, 3.22), (3.20, 2.85, 3.22)], ['Hlfa-07', 'MBqK-23'], dia=0.016, status='estimate')
R('run-mc-blkwht', 'MC cable along the roof from jb-roof-1 toward the page-right edge (tag "BLK/WHT")', 'flex', 'other',
  [(3.20, 2.85, 3.21), (3.90, 2.90, 3.21), (4.90, 2.70, 3.21)], ['MBqK-25', 'Hlfa-08', 'UZ6D-21'], dia=0.014,
  status='readable', labels='BLK/WHT')
R('run-high', 'EMT along the page-top wall above the roof, through r-high', 'emt', 'other',
  [(2.50, 0.03, 3.85), (4.60, 0.03, 3.85)], ['MBqK-27', 'UZ6D-34'], dia=0.021, status='estimate')
R('run-high-mc', 'MC cable from r-high looping down behind the wall pipes', 'flex', 'other',
  [(3.40, 0.05, 3.85), (3.20, 0.25, 3.55), (3.10, 0.30, 3.25)], ['MBqK-28', 'UZ6D-35'], dia=0.014, status='estimate')
R('run-ceiling-wall', 'EMT along the top of the page-top wall at the ceiling line', 'emt', 'other',
  [(4.60, 0.03, 4.02), (7.70, 0.03, 4.02)], ['lg9o-09', 'tiKV-07', 'BdAq-28'], dia=0.021, status='estimate',
  notes='Sterling follows it toward the sink corner in tiKVW2-SjcM (0:34).')
R('run-counter', 'EMT down the page-top/page-right corner to the GFCI, then along the backsplash', 'emt', 'counter',
  [(7.80, 0.06, 4.0), (7.82, 0.08, 1.20), (7.82, 0.45, 1.20), (7.82, 1.42, 1.20)],
  ['tiKV-10', 'tiKV-12', 'UXc-16', 'BdAq-23', 'Hlfa-40'], dia=0.021, status='estimate')
R('run-ceiling-group', 'EMT group on Unistrut along the ceiling above the disconnect corner', 'emt', 'other',
  [(5.30, 0.60, 4.0), (4.0, 1.30, 4.0)], ['tiKV-08', 'UZ6D-16'], dia=0.021, status='estimate')
R('run-roof-stub', 'EMT stub through the roof with a flex whip', 'flex', 'other',
  [(4.50, 1.00, 3.45), (4.50, 1.00, 3.15), (4.80, 0.90, 3.24), (5.10, 0.80, 3.24)], ['lg9o-12'], dia=0.016,
  status='estimate', notes='Goes down into the enclosure; what it feeds there is not shown.')
R('run-roof-mc', 'Loose MC cables lying on the roof (some with yellow tape bands)', 'flex', 'other',
  [(3.70, 0.60, 3.21), (4.30, 0.70, 3.21), (4.70, 1.00, 3.21)], ['lg9o-01'], dia=0.014, status='estimate')
R('run-mc-hang', 'MC cable hanging from the ceiling down to the roof', 'flex', 'other',
  [(4.50, 1.20, 4.10), (4.60, 0.40, 3.70), (4.30, 0.60, 3.25)], ['lg9o-11', 'tiKV-19', 'UZ6D-27'], dia=0.014,
  status='estimate')
R('run-mc-corner', 'Armored cable arching over the enclosure\'s free corner', 'flex', 'other',
  [(4.90, 2.70, 3.22), (5.10, 3.00, 3.40), (5.25, 3.20, 3.60)], ['UZ6D-28'], dia=0.014, status='estimate')
R('run-mc-hole', 'Short armored cable into a hole in the roof (yellow tag)', 'flex', 'other',
  [(2.30, 2.75, 3.21), (2.10, 2.70, 3.30), (1.95, 2.65, 3.21)], ['MBqK-15'], dia=0.014, status='estimate')
R('run-drop-hx', 'EMT along the page-top wall above the roof, looping down through the roof by the chilled-water drops',
  'emt', 'other', [(3.20, 0.10, 3.60), (2.05, 0.10, 3.60), (1.95, 0.10, 3.45), (1.90, 0.10, 3.20),
  (1.90, 0.04, 1.00)], ['tiKV-21', 'UZ6D-32'], dia=0.021, status='estimate',
  notes='Sterling (tiKVW2-SjcM 2:43): "it loops straight around". Inside, a thin conduit comes down the page-top wall at '
        'the drops; what it ends in is not shown.')
R('run-ceiling-pair', 'EMT pair just under the ceiling over the enclosure', 'emt', 'other',
  [(0.9, 2.9, 3.95), (3.0, 2.7, 3.95)], ['MBqK-22'], dia=0.021, status='estimate')
R('run-ceiling-drop', 'EMT down from the ceiling with a 90° bend, then along above the roof edge', 'emt', 'other',
  [(2.30, 3.0, 4.1), (2.30, 3.0, 3.75), (1.70, 3.0, 3.75)], ['MBqK-31', 'MBqK-32'], dia=0.021, status='estimate')
R('run-roof-duct', 'EMT up out of the roof beside the round duct', 'emt', 'other',
  [(3.60, 2.70, 3.21), (3.60, 2.70, 3.75)], ['UZ6D-20'], dia=0.021, status='estimate',
  notes='Sterling (UZ6DOAEWNPg 2:02): "so this one that was popping up and out, does not go over here".')
R('run-light-drops', 'Flex drops from the old ceiling box to two LED fixtures', 'flex', 'lighting',
  [(0.90, 4.00, 4.05), (0.90, 4.05, 3.20)], ['MBqK-07', 'MBqK-11'], dia=0.016, status='estimate')
R('run-old-conduit', 'Old painted conduits from the page-left wall at the soffit to the ceiling box', 'emt', 'lighting',
  [(0.0, 4.40, 4.0), (0.80, 4.00, 4.10), (1.10, 3.90, 4.15)], ['MBqK-08', 'MBqK-12', 'MBqK-13'], dia=0.021,
  status='estimate')
R('cord-dehum', 'Dehumidifier cord, plugged into r-top\'s upper outlet', 'cord', 'r120',
  [(2.93, 3.20, 3.12), (3.05, 3.05, 3.30), (3.25, 2.70, 3.55)], ['MBqK-18', 'Hlfa-04', 'lg9o-20', 'UZ6D-24'],
  dia=0.012, status='readable', labels='NEMA 5-15P plug')
R('cord-cpump', 'Condensate pump cord, its 5-15P plug lying unplugged on the roof', 'cord', 'other',
  [(2.95, 2.80, 3.45), (2.95, 3.00, 3.25), (2.60, 2.85, 3.21)], ['MBqK-19', 'Hlfa-09'], dia=0.010,
  status='readable', labels='NEMA 5-15P plug', notes='Unplugged: the condensate pump is not running.')
R('cord-hang-roof', 'Two black cords hanging from above to the roof', 'cord', 'other',
  [(4.30, 0.60, 4.05), (4.30, 0.60, 3.25)], ['lg9o-08'], dia=0.010, status='estimate')
R('cord-drop-in', 'Thick black cord hanging from the enclosure ceiling down the inner page-bottom face', 'cord', 'other',
  [(3.60, 3.05, 3.15), (3.60, 3.05, 1.50)], ['Hlfa-18'], dia=0.014, status='estimate')
R('cord-strip-in', 'Cable from the inner surge strip\'s top outlet up the wall', 'cord', 'r120',
  [(3.50, 3.08, 1.58), (3.50, 3.08, 2.40)], ['UXc-07'], dia=0.010, status='estimate')
R('cord-airgradient', 'AirGradient monitor\'s USB cable to its charger in C4', 'cord', 'other',
  [(1.45, 0.62, 0.90), (1.70, 0.20, 0.30), (1.81, 0.05, 0.42)], ['Hlfa-36', 'UXc-40', 'UZ6D-30', 'BdAq-06'], dia=0.006,
  status='estimate')
R('cord-orange', 'Orange cord down the page-top wall inside the enclosure', 'cord', 'other',
  [(3.40, 0.03, 3.10), (3.40, 0.03, 1.00)], ['UZ6D-29'], dia=0.008, status='estimate')
R('cord-desk', 'Cords on the floor under the desk, from A1\'s plugs', 'cord', 'r120',
  [(3.40, 3.05, 0.30), (3.20, 2.90, 0.03), (2.90, 2.80, 0.03)], ['UXc-01'], dia=0.010, status='estimate')
R('cord-usb-counter', 'USB adapter and cable in r-counter2', 'cord', 'counter',
  [(7.84, 1.42, 1.10), (7.70, 1.50, 0.93)], ['tiKV-15'], dia=0.006, status='estimate')

# ------------------------------------------------------------------ the views, and the fly-through's stops
VIEWS = {
    'overview': {'cam': [12.4, 11.0, 10.6], 'at': [3.4, 1.6, 0.9], 'fov': 34, 'xL': 500, 'xR': 1450,
                 'legend': [40, 730], 'limits': {'L': [150, 700], 'R': [150, 990]}},
    'plan': {'cx': 3.93, 'cz': 3.24, 'span': 9.6, 'legend': [40, 730], 'limits': {'L': [140, 690], 'R': [140, 1000]}},
    'tourTiming': {'intro': 3.5, 'move': 2.0, 'hold': 4.2, 'outMove': 2.4, 'outHold': 3.0},
}
TEXT = {
    'title': 'CB154 electrical: what the seven shorts show',
    'subtitle': 'From Sterling\'s seven shorts of 2026-12-16. ≈ marks a position placed by eye; dashed runs are '
                'inferred.',
    'overviewFoot': 'No panel or breaker directory appears in the shorts. Conduit routes over the enclosure roof are '
                    'partly inferred.',
    'planTitle': 'CB154 electrical, floor plan',
    'planSubtitle': 'From the seven shorts of 2026-12-16. Dashed outlines and lines: placed by eye or inferred.',
    'planFoot': 'Page-top is east. The 480 V feeder is circuit 1LH-2,4,6, handwritten on its disconnect. No panel is '
                'in the room or the videos.',
    'tourTitle': 'CB154 electrical setup',
    'tourIntro': 'A stop at each disconnect, the transformer and the receptacles, each with the frame it comes from.',
    'tourOutro': 'Panel 1PA and its directory are not in the videos: 1PA-3,5 and free breaker space can\'t be checked '
                 'from them.',
}
EV = 'evidence/'
STOP_LIST = [   # title, items, frame, caption, (cam, at, fov) override or None
    ('Disconnects on the enclosure', ['disc-1lh', 'disc-load', 'lbl-1lh', 'lbl-xfmr-eq'], 'tiKVW2-SjcM_t092633',
     'VHU362 (60 A, not fused): "1LH-2,4,6 Feeds X-former". VH362: "from x former to equipment". Both ON.', None),
    ('Inside VH362: 40 A fuses', ['disc-load'], 'BdAqLFg46QE_t121620',
     'Three Bussmann FUSETRON FRS-R-40 (40 A, Class RK5): E1.0\'s "60 A disconnect fused at 40 A".', None),
    ('Transformer: 45 kVA', ['xfmr', 'lbl-nameplate'], 'lg9oMclvZug_t114300',
     'Federal Pacific T48LH40-45: 45 kVA, 480 V to 400Y/231 V (E1.0: 30 kVA). On the floor by sealed door 154-1.',
     ([1.75, 4.35, 1.85], [0.3, 3.62, 0.5], 50)),
    ('Atomizer receptacle', ['iec-wall'], 'UXc_xKFjJfM_t038259',
     'Red IEC 60309 (400 V class) fed down the wall from VH362; the atomizer\'s cord plugs in. Rating not readable.',
     None),
    ('Atomizer base outlets', ['atom-out-upper', 'atom-out-lower'], 'UXc_xKFjJfM_t047091',
     'Upper: Bals 16 A for the vacuum pump. Lower: the heat exchanger\'s Schneider PKF32F735 plug, 32 A 3P+N+E.',
     None),
    ('Beside the heat exchanger', ['jbC3', 'rC4'], 'BdAqLFg46QE_t001650',
     'Blank box, "that\'s not being used": no Type F receptacle. The 5-15R next to it charges the AirGradient.',
     ([2.15, 1.7, 1.3], [1.40, 0.0, 0.45], 55)),     # from the front right: the chairs hide the wall from straight on
    ('Receptacles C1-C2', ['rC1', 'rC2'], 'UXc_xKFjJfM_t152666',
     'C2: NEMA 5-20R under an in-use cover, floor EMT to the blank box and up. C1: flush in the block wall.',
     ([0.62, 1.05, 0.60], [0.62, 0.0, 0.38], 60)),    # low, under the desk's edge, in front of the red chair
    ('Receptacles B3-B4', ['rB3', 'rB4'], 'UXc_xKFjJfM_t136217',
     'B4: 5-20R, the end of the A1-A2-A3-B4 chain ("all on the same breaker"). B3: an old 5-15R, flush in the wall.',
     ([0.6, 1.7, 0.75], [0.01, 2.04, 0.37], 60)),     # close in, so the move from C1-C2 clears the red chair
    ('Receptacles A1-A3', ['rA1', 'rA2', 'rA3', 'strip-in'], 'UXc_xKFjJfM_t075440',
     'NEMA 5-20R chain on the enclosure\'s inner page-bottom face, fed by one EMT drop from above.', None),
    ('Light switches and receptacle G', ['lsw1', 'lsw2', 'rG'], 'UXc_xKFjJfM_t021506',
     'Two light switches and a receptacle on the inner page-right face, each on an EMT from the enclosure ceiling.',
     None),
    ('Outside the enclosure, by the H2D', ['sw-out', 'strip-out'], 'HlfalkyseHk_t013700',
     'A switch box whose only conduit goes up to the roof-edge receptacle, and a 12-outlet surge strip.', None),
    ('Roof-edge receptacle', ['r-top'], 'HlfalkyseHk_t001233',
     'NEMA 5-20R at the top of the enclosure\'s page-bottom face; the dehumidifier is plugged in.', None),
    ('On the enclosure roof', ['mc-end', 'r-high'], 'lg9oMclvZug_t029033',
     'Loose MC cable end with a wire nut and no box (worth a check); a 5-20R high on the wall behind.', None),
    ('Counter GFCI', ['gfci', 'plate-blank', 'r-counter2'], 'tiKVW2-SjcM_t080433',
     'Leviton 20 A GFCI (5-20R) protecting the second counter receptacle.',
     ([6.75, 1.9, 1.75], [7.86, 0.85, 1.05], 50)),    # past the drafting chair by door 154-2
    ('208 V twist-lock', ['twistlock'], 'tiKVW2-SjcM_t068967',
     'Hubbell 30 A twist-lock, plate "120/208V 3Ø 5W": 208 V between phases. Its panel and circuit are not shown.',
     None),
]
STOPS = []
REPLACES = ['Disconnect switch 1 (atomizer supply)', 'Disconnect switch 2', 'Atomizer transformer']

# ------------------------------------------------------------------ evidence from the per-short reviews
REVIEW = {}
for vid in SHORTS:
    p = os.path.join(HERE, 'review', vid + '.json')
    if os.path.exists(p):
        for it in json.load(open(p))['items']:
            REVIEW[it['id']] = it
POSED = json.load(open(os.path.join(HERE, 'posed.json'))) if os.path.exists(os.path.join(HERE, 'posed.json')) else {}
POSES = json.load(open(os.path.join(HERE, 'poses.json')))['poses'] if os.path.exists(os.path.join(HERE, 'poses.json')) else {}


def full(src):
    pre, _, num = src.partition('-')
    return f'{SHORT[pre]}-{num}'


def mmss(t):
    if isinstance(t, (int, float)):
        return f'{int(t // 60)}:{int(t % 60):02d}'
    s = str(t)
    return s.split('.')[0] if ':' in s else s


def evidence(row):
    frames, quotes, labels, found = list(row.get('frames_first', [])), [], [], []
    for s in row['src']:
        it = REVIEW.get(full(s))
        if not it:
            continue
        found.append(full(s))
        vid = full(s).rsplit('-', 1)[0]
        for f in it.get('frames') or []:
            name = f['file'].replace('.jpg', '')
            if name not in frames:
                frames.append(name)
        for q in it.get('transcript') or []:
            t = f'{vid} {mmss(q.get("t"))} "{str(q.get("quote", "")).strip()}"'
            if t not in quotes:
                quotes.append(t)
        lab = it.get('labels')
        lab = ' | '.join(map(str, lab)) if isinstance(lab, list) else (lab or '')
        if lab and lab not in labels:
            labels.append(lab)
    return frames[:5], quotes[:4], labels, found


NORMAL = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), 'up': (0, 0, 1), 'down': (0, 0, -1)}


def stop_camera(items, frame):
    """A stop's camera: from the frame's solved pose when there is one (pulled back for context), else 2 m out
    along the first item's face normal, a little above it."""
    its = [next(i for i in ITEMS if i['id'] == k) for k in items]
    at = [sum(i['pos'][j] for i in its) / len(its) for j in range(3)]
    p = POSES.get(frame)
    if p:
        c = (p['plan']['x'], p['plan']['y'], p['plan']['h'])
        d = [c[j] - at[j] for j in range(3)]
        L = max(1e-6, sum(v * v for v in d) ** 0.5)
        k = max(1.0, 1.9 / L)                     # at least 1.9 m from what it shows
        cam = [at[j] + d[j] * k for j in range(3)]
    else:
        n = NORMAL[its[0].get('n', '+y')]
        cam = [at[0] + 2.0 * n[0], at[1] + 2.0 * n[1], at[2] + 0.35 + (2.0 if n[2] > 0 else 0)]
    cam = [min(max(cam[0], 0.25), 7.6), min(max(cam[1], 0.25), 9.3), min(max(cam[2], 0.4), 3.9)]
    return [round(v, 3) for v in cam], [round(v, 3) for v in at]


def build_stops():
    STOPS.clear()
    for title, items, frame, caption, over in STOP_LIST:
        cam, at = stop_camera(items, frame)
        fov = 50
        if over:
            cam, at, fov = over
        est = all(next(i for i in ITEMS if i['id'] == k)['position'] == 'estimate' for k in items)
        STOPS.append(dict(title=title, items=items, cam=cam, at=at, fov=fov, frame=EV + frame + '.jpg',
                          frameCap=f'{frame.split("_t")[0]} at {int(frame.split("_t")[1]) / 1000:.1f} s', caption=caption,
                          est=est, posed=frame in POSES))


def main():
    rows, missing = [], []
    for kind, lst in (('item', ITEMS), ('run', RUNS)):
        for r in lst:
            frames, quotes, labels, found = evidence(r)
            missing += [s for s in r['src'] if full(s) not in REVIEW]
            r['frames'], r['transcript'] = frames, quotes
            r.setdefault('labels', '; '.join(labels) if labels else 'not readable')
            r.setdefault('status', 'estimate')
            p = POSED.get(r['id'])
            if p:          # measured from posed frames: replaces the estimate
                r['position'] = 'posed'
                if kind == 'item':
                    r['pos'] = tuple(p['pos'])
                r['posed_from'] = p.get('from', '')
            r.setdefault('position', 'estimate')
            mid = r['pos'] if kind == 'item' else r['pts'][len(r['pts']) // 2]
            if kind == 'item' and r.get('n') and r['n'] not in ('up', 'down'):
                d = r.get('size', (0, 0, 0.05))[2] / 2   # the box's center, out from the surface it is on
                off = {'+x': (d, 0), '-x': (-d, 0), '+y': (0, d), '-y': (0, -d)}[r['n']]
                mid = (mid[0] + off[0], mid[1] + off[1], mid[2])
            notes = r.get('notes', '')
            if r.get('posed_from'):
                notes = (notes + ' ' if notes else '') + f'Position measured from {r["posed_from"]}.'
            rows.append(dict(id=r['id'], name=r['name'], kind=r['kind'], circuit=r['circuit'],
                             x_m=round(mid[0], 3), y_m=round(mid[1], 3), elev_m=round(mid[2], 3),
                             labels=r['labels'], status=r['status'], position=r['position'],
                             frames=' '.join(frames), transcript=' | '.join(quotes),
                             links=r.get('links', ''), notes=notes, sources=' '.join(found)))
    with open(os.path.join(HERE, 'inventory.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    build_stops()
    scene_items = [dict(id=it['id'], name=it['name'], kind=it['kind'], circuit=it['circuit'], pos=list(it['pos']),
                        n=it.get('n', '+y'), size=list(it.get('size', (0.12, 0.12, 0.05))),
                        label=it.get('label', it['name']), est=it['position'] == 'estimate',
                        callout=bool(it.get('callout')), side=it.get('side'), planSide=it.get('planSide'))
                   for it in ITEMS if not it.get('hide')]
    scene_runs = [dict(id=r['id'], name=r['name'], kind=r['kind'], circuit=r['circuit'], pts=[list(p) for p in r['pts']],
                       dia=r.get('dia', 0.025), est=r['position'] == 'estimate') for r in RUNS]
    json.dump(dict(circuits=CIRCUITS, items=scene_items, runs=scene_runs, stops=STOPS, views=VIEWS, text=TEXT,
                   replaces=REPLACES), open(os.path.join(HERE, 'inventory.json'), 'w'), indent=1)
    kinds, status, position = {}, {}, {}
    for it in ITEMS + RUNS:
        kinds[it['kind']] = kinds.get(it['kind'], 0) + 1
        status[it['status']] = status.get(it['status'], 0) + 1
        position[it['position']] = position.get(it['position'], 0) + 1
    print(len(rows), 'rows:', ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())))
    print('status:', status, ' position:', position)
    used = {full(s) for r in ITEMS + RUNS for s in r['src']}
    print('review items merged:', len(used & set(REVIEW)), 'of', len(REVIEW),
          '; not merged:', sorted(set(REVIEW) - used))
    if missing:
        print('sources not found:', sorted(set(missing)))


if __name__ == '__main__':
    main()
