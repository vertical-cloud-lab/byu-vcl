"""Summarise the VLM tray vibration logs attached to AccelerationConsortium/ac-dev-lab issue 216.

The logs come from a REED R7000SD vibration meter on a magnetic base on the tray, logging once a second. Its
published ranges start at 0.5 m/s^2 and 0.5 mm/s, its band is 10 Hz to 1 kHz and its accuracy is +-(5 % + 5 digits)
(reedinstruments.com). It does not record whether a reading is RMS or peak. So these are vibration readings during
tray moves, not the tray's rigid-body acceleration (below 10 Hz), and a "0.0" means "under 0.5", not "still".

Files (download each into an empty directory, then pass the paths):
  organized_data.csv   https://github.com/user-attachments/files/22660571/organized_data.csv
                       (Pranshu's runs, 2025-09-29 and -30; the meter's clock says 2024)
  ...-analysis.xlsx    https://github.com/user-attachments/files/22350451/vertical-lab-vibration-data-VBA01001-analysis.xlsx
                       (Johnstone Equipment's run, shared 2025-09-04)

Usage: python3 vlm_vibration.py organized_data.csv vertical-lab-vibration-data-VBA01001-analysis.xlsx
Standard library only.
"""
from __future__ import annotations

import re
import sys
import zipfile
import xml.etree.ElementTree as ET

# Which block of organized_data.csv is which, from the issue thread (the CMTS plots' sample ranges match blocks 3-4).
CSV_BLOCKS = [
    "Kardex at Johnstone, OpenFlexure + UPS on the tray, cycle 1",
    "Kardex at Johnstone, cycle 2",
    "Kardex at Johnstone, cycle 3",
    "Modula at CMTS",
    "MSK at CMTS (the 15.3 m/s^2 reading is the meter being lifted by hand, per the thread)",
]


def csv_blocks(path):
    blocks, cur = [], None
    for line in open(path, encoding="ascii", errors="replace").read().splitlines():
        if line.startswith("Place,"):
            cur = []
            blocks.append(cur)
            continue
        p = line.split(",")
        if len(p) >= 5 and cur is not None:
            cur.append((p[2], float(p[3]), p[4].strip()))
    return blocks


def xlsx_rows(path):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(path)
    strings = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", ns):
            strings.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.find("m:sheetData", ns):
        cells = {}
        for c in row:
            v = c.find("m:v", ns)
            val = v.text if v is not None else ""
            if c.get("t") == "s" and val:
                val = strings[int(val)]
            cells[re.match(r"[A-Z]+", c.get("r")).group(0)] = val
        if cells.get("A", "").isdigit():
            rows.append((int(row.get("r")), float(cells.get("D") or 0), cells.get("E", "").strip()))
    # consecutive rows with the same unit form one logging run
    groups = []
    for r in rows:
        if groups and groups[-1][-1][2] == r[2] and r[0] == groups[-1][-1][0] + 1:
            groups[-1].append(r)
        else:
            groups.append([r])
    return groups


def describe(label, vals, unit):
    moving = [v for v in vals if v >= 0.5]  # the meter's published range starts at 0.5
    print(f"{label}\n    {len(vals)} s logged, {unit}: max {max(vals):.1f}, "
          f"{len(moving)} readings >= 0.5 (mean {sum(moving) / max(1, len(moving)):.1f})")


def main(csv_path, xlsx_path):
    for label, block in zip(CSV_BLOCKS, csv_blocks(csv_path)):
        describe(label, [b[1] for b in block], block[0][2])
    for i, g in enumerate(xlsx_rows(xlsx_path)):
        describe(f"Kardex at Johnstone (Johnstone's run), log {i + 1}", [r[1] for r in g], g[0][2])


if __name__ == "__main__":
    main(*sys.argv[1:3])
