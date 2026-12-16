"""CB154's electrical inventory, from the seven shorts Sterling filmed on 2026-12-16, as one list.

    python electrical/inventory.py      # writes electrical/inventory.json (for scene/electrical.js) and inventory.csv

Every row is one physical thing: a panel, disconnect, transformer, receptacle, switch, box, label, cord or conduit run.
Columns of inventory.csv, in the style of ../populate/inventory.csv:
  id, name, kind, circuit (voltage class, for colour), x_m, y_m, elev_m (plan metres; for a run, its midpoint),
  labels (every legible marking, verbatim), status ("readable": its marking or rating is legible in a frame;
  "estimate": inferred), position ("posed": measured from frames with solved poses; "estimate": placed by eye from the
  frames and the plan), frames (the frame files in frames/, short id and milliseconds), transcript (short id, m:ss and
  what Sterling says), links (what it feeds or is fed from), notes.
Plan coordinates as everywhere in ../: x right of the Facilities plan's page-left wall, y down the page, h above the
floor. The plan's north is page-left, so page-top is east, page-right south, page-bottom west.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = {   # YouTube id -> title, length (all unlisted, BYU VCL channel, uploaded 2026-12-16 19:28-19:58 UTC)
}

CIRCUITS = {}
ITEMS = []
RUNS = []
STOPS = []
VIEWS = {}
TEXT = {}
REPLACES = []   # the populate inventory's own stand-ins for these items, hidden in the electrical views


def main():
    rows = []
    for it in ITEMS:
        rows.append(dict(id=it['id'], name=it['name'], kind=it['kind'], circuit=it['circuit'],
                         x_m=round(it['pos'][0], 3), y_m=round(it['pos'][1], 3), elev_m=round(it['pos'][2], 3),
                         labels=it.get('labels', ''), status=it['status'], position=it['position'],
                         frames=' '.join(it.get('frames', [])), transcript=' | '.join(it.get('transcript', [])),
                         links=it.get('links', ''), notes=it.get('notes', '')))
    for r in RUNS:
        mid = r['pts'][len(r['pts']) // 2]
        rows.append(dict(id=r['id'], name=r['name'], kind=r['kind'], circuit=r['circuit'],
                         x_m=round(mid[0], 3), y_m=round(mid[1], 3), elev_m=round(mid[2], 3),
                         labels=r.get('labels', ''), status=r['status'], position=r['position'],
                         frames=' '.join(r.get('frames', [])), transcript=' | '.join(r.get('transcript', [])),
                         links=r.get('links', ''), notes=r.get('notes', '')))
    with open(os.path.join(HERE, 'inventory.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    scene_items = [dict(id=it['id'], name=it['name'], kind=it['kind'], circuit=it['circuit'], pos=list(it['pos']),
                        n=it.get('n', '+y'), size=list(it.get('size', (0.12, 0.12, 0.05))), label=it.get('label', it['name']),
                        est=it['position'] == 'estimate', callout=bool(it.get('callout')), side=it.get('side'),
                        planSide=it.get('planSide')) for it in ITEMS]
    scene_runs = [dict(id=r['id'], name=r['name'], kind=r['kind'], circuit=r['circuit'], pts=[list(p) for p in r['pts']],
                       dia=r.get('dia', 0.025), est=r['position'] == 'estimate') for r in RUNS]
    json.dump(dict(circuits=CIRCUITS, items=scene_items, runs=scene_runs, stops=STOPS, views=VIEWS, text=TEXT,
                   replaces=REPLACES), open(os.path.join(HERE, 'inventory.json'), 'w'), indent=1)
    kinds = {}
    for it in ITEMS + RUNS:
        kinds[it['kind']] = kinds.get(it['kind'], 0) + 1
    print(len(rows), 'rows:', ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())))


if __name__ == '__main__':
    main()
