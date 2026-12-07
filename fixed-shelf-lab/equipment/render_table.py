"""Write the equipment table in README.md from equipment.tsv.

The TSV is the source. Each group becomes its own table between the README's markers
<!-- table:<group> --> and <!-- /table:<group> -->. In the sources column, entries are separated by " ; " and written
"label <url>"; they become markdown links. Usage: python3 render_table.py (from this folder). Standard library only.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = [
    ("instrument", "Instrument"),
    ("size_weight_power", "Size, weight, power"),
    ("utilities_heat", "Utilities and heat"),
    ("vibration", "Vibration sensitivity"),
    ("access", "Touched by a person"),
    ("fits_vlm", "Fits the VLM?"),
    ("fits_fixed", "Fits a fixed shelf?"),
    ("best_level", "Best level"),
    ("why", "Why"),
    ("sources", "Sources"),
]


def links(cell):
    out = []
    for part in (p.strip() for p in cell.split(" ; ") if p.strip()):
        m = re.fullmatch(r"(.*?)\s*<(\S+)>", part)
        out.append(f"[{m.group(1)}]({m.group(2)})" if m else part)
    return "; ".join(out)


def render(rows):
    head = "| " + " | ".join(t for _, t in COLUMNS) + " |\n| " + " | ".join("---" for _ in COLUMNS) + " |\n"
    body = ""
    for r in rows:
        cells = [links(r[k]) if k == "sources" else r[k] for k, _ in COLUMNS]
        cells = [c.replace("|", "/").replace("\n", " ") for c in cells]
        cells[0] = f"**{cells[0]}**"
        body += "| " + " | ".join(cells) + " |\n"
    return head + body


def main():
    rows = list(csv.DictReader(open(HERE / "equipment.tsv", newline=""), delimiter="\t"))
    readme = (HERE / "README.md").read_text()
    for group in dict.fromkeys(r["group"] for r in rows):
        start, end = f"<!-- table:{group} -->", f"<!-- /table:{group} -->"
        if start not in readme:
            raise SystemExit(f"README.md has no {start} marker")
        table = render([r for r in rows if r["group"] == group])
        readme = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: f"{start}\n{table}{end}", readme,
                        flags=re.S)
    (HERE / "README.md").write_text(readme)
    print(f"{len(rows)} rows rendered")


if __name__ == "__main__":
    main()
