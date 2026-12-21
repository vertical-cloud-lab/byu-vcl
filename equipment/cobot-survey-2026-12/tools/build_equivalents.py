"""Build equivalents.csv from the curated rows in tools/equivalents_raw.csv.

The raw file holds one row per arm, as read from the makers' data sheets (see the
README, section 4). This script keeps those columns and adds the vertical lab's
fit columns, so a reader can sort by what matters on the MiR250:

    mir_mass_kg           what the MiR250 carries: the arm plus its DC control box where the
                          maker sells one (dc_box_kg, curated), else plus its standard AC box
    mir_mass_basis        which of the two, and "needs an inverter" for AC-only arms
    vs_pr318_kg           mir_mass_kg against PR 318's UR10e (33.3 kg) + control box (12 kg),
                          which comes out of (or goes back into) its 131.3 kg ballast plate
    payload_x_container   payload / 8.0 kg, the heaviest routine load at the flange
                          (the atomizer's powder container on its fork with the gripper)
    kg_for_microscopes    payload - 6.8 kg (the microscope sub-tray's plate and the
                          gripper, before any microscope or lift tool)
    clears_lab_loads      "yes, with margin" (x1.25 or more on the container),
                          "yes" (x1.0-1.25) or "no"

Run from anywhere:  python3 tools/build_equivalents.py
"""

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "equivalents_raw.csv"
OUT = HERE.parent / "equivalents.csv"

PR318_ARM_BOX_KG = 33.3 + 12.0  # notes/safety.md on PR 318: UR10e 33.3 kg, control box 12 kg
CONTAINER_KG = 8.0  # powder container on its fork (5.3-6.8 kg) + 1.2 kg gripper, upper end
SUBTRAY_KG = 6.8  # microscope sub-tray plate (5.6 kg) + 1.2 kg gripper

EXTRA = ["mir_mass_kg", "mir_mass_basis", "vs_pr318_kg", "payload_x_container", "kg_for_microscopes", "clears_lab_loads"]


def first_number(text):
    """The first number in a cell such as '15 (17.5 with boundary conditions)' -> 15.0."""
    m = re.search(r"\d+(?:\.\d+)?", (text or "").replace(",", ""))
    return float(m.group()) if m else None


def fmt(x, nd=1):
    return "" if x is None else f"{x:.{nd}f}"


def main():
    rows = list(csv.DictReader(open(RAW, newline="", encoding="utf-8")))
    cols = list(rows[0].keys())
    for r in rows:
        payload = first_number(r["payload_kg"])
        arm = first_number(r["arm_weight_kg"])
        dc_box = first_number(r.get("dc_box_kg", ""))
        ac_box = first_number(r["controller_weight_kg"])
        if arm is None or (dc_box is None and ac_box is None):
            total, basis = None, ""
        elif dc_box is not None:
            total = arm + dc_box
            basis = "arm, controller in its base" if dc_box == 0 else "arm + DC box"
        else:
            total, basis = arm + ac_box, "arm + AC box, needs an inverter"
        r["mir_mass_kg"] = fmt(total)
        r["mir_mass_basis"] = basis
        r["vs_pr318_kg"] = "" if total is None else f"{total - PR318_ARM_BOX_KG:+.1f}"
        if payload is None:
            r["payload_x_container"] = r["kg_for_microscopes"] = r["clears_lab_loads"] = ""
            continue
        ratio = payload / CONTAINER_KG
        r["payload_x_container"] = fmt(ratio, 2)
        r["kg_for_microscopes"] = fmt(payload - SUBTRAY_KG)
        r["clears_lab_loads"] = "yes, with margin" if ratio >= 1.25 else ("yes" if ratio >= 1.0 else "no")
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols + [c for c in EXTRA if c not in cols])
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows ->", OUT.name)


if __name__ == "__main__":
    main()
