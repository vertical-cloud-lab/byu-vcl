"""Angle: processed materials. The forms the world's materials are made into.

Small multiples: one 100% bar per material, segments = product forms, each labelled
in place. Categories differ from bar to bar, so colour only separates neighbours
within a bar (slots in fixed order, by size); the names carry identity.

Input : data/forms.csv (product-form and first-use splits, each row sourced)
Output: figures/forms.png, data/forms_figure.csv (the exact numbers plotted)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"

# (bar label, material in forms.csv, year, {category in forms.csv: short label}); rows not
# listed are left out; whatever the listed rows leave of 100% becomes "Other" (or the bar's
# entry in REMAINDER). A category written "-name" is subtracted, e.g. seamless tube = all
# tubes less welded tubes.
BARS = [
    ("Steel, hot-rolled products (2017)", "Steel", "2017",
     {"Hot rolled long products": "Long (bar, rod, rebar, sections)", "Hot rolled flat products": "Flat (coil, sheet, plate)",
      "Seamless tubes (hot rolled)": "Seamless tube"}),
    # hot-rolled products only: coated sheet and welded tube are made from them, so adding
    # those rows would count the same steel twice (see the notes column of forms.csv)
    ("Steel, hot-rolled detail (2014)", "Steel", "2014",
     {"Hot rolled coil, sheet and strip (<3 mm)": "Sheet & coil", "Concrete reinforcing bars (rebar)": "Rebar",
      "Hot rolled plate (>=3 mm)": "Plate", "Wire rod": "Wire rod", "Hot rolled bars other than rebar": "Bar",
      "Light sections (<80 mm)": "Sections", "Heavy sections (>=80 mm)": "Sections",
      "Tubes, total (seamless + welded)": "Seamless tube", "-Welded tubes": "Seamless tube",
      "Railway track material": "Rail"}),
    ("Aluminium semis and castings (2024)", "Aluminium", "2024",
     {"Extrusions": "Extrusions", "Flat-rolled products incl. foil": "Sheet, plate & foil", "Castings": "Castings",
      "Wire and cable": "Wire & cable"}),
    ("Copper semis (2025)", "Copper", "2025",
     {"Wire": "Wire", "Tube": "Tube", "Plate, sheet and strip": "Sheet & strip", "Rods, bars and sections": "Rod & bar",
      "Foil": "Foil"}),
    ("Glass (2014)", "Glass", "2014",
     {"Container (hollow) glass": "Containers", "Flat glass (windows for construction and vehicles)": "Flat glass",
      "Tableware": "Tableware", "Other products (incl. glass fibres)": "Fibre & other"}),
    ("Wood and paper (2024)", "Primary wood and paper products", "2024",
     {"Paper and paperboard": "Paper & board", "Sawnwood": "Sawnwood", "Wood-based panels": "Panels"}),
    ("Paper and board (2024)", "Paper and paperboard", "2024",
     {"Packaging: Case materials (containerboard)": "Containerboard", "Printing and writing papers": "Printing & writing",
      "Packaging: Cartonboard": "Cartonboard", "Household and sanitary papers (tissue)": "Tissue",
      "Packaging: Wrapping papers": "Wrapping"}),
    ("Wood-based panels (2024)", "Wood-based panels", "2024",
     {"Particle board": "Particle board", "Plywood and LVL": "Plywood", "MDF/HDF": "MDF/HDF",
      "Oriented strand board (OSB)": "OSB"}),
]
REMAINDER = {"Steel, hot-rolled detail (2014)": "Not itemised"}
GREY = ("Other", "Not itemised")
PLASTICS = ("Plastics by polymer (2024)", {"PP": 19.0, "PE-LD/LLD": 13.9, "PVC": 12.8, "PE-HD/MD": 12.1, "PET": 6.2,
                                           "PUR": 5.3, "PS": 5.1})  # Plastics Europe 2025, % of 430.9 Mt


def table() -> pd.DataFrame:
    f = pd.read_csv(DATA / "forms.csv", dtype={"year": str})
    f = f[f.split_type.eq("product_form") & f.region.eq("World")]
    rows = []
    for label, mat, yr, cats in BARS:
        g = f[(f.material == mat) & (f.year == yr)]
        seg: dict[str, float] = {}
        for cat, short in cats.items():
            sign = -1.0 if cat.startswith("-") else 1.0
            r = g[g.category == cat.lstrip("-")]
            if len(r) == 0:
                continue
            seg[short] = seg.get(short, 0.0) + sign * float(r.share_pct.iloc[0])
        total = sum(seg.values())
        if total > 100.5:  # overlapping categories in the source: rescale so the bar is a split
            seg = {k: v * 100 / total for k, v in seg.items()}
        seg = dict(sorted(seg.items(), key=lambda kv: -kv[1]))
        seg[REMAINDER.get(label, "Other")] = max(0.0, 100 - sum(seg.values()))
        src = g.source_url.iloc[0] if len(g) else ""
        rows += [dict(bar=label, form=k, share_pct=round(v, 2), source_url=src) for k, v in seg.items()]
    seg = dict(PLASTICS[1])
    seg["Other polymers, recycled & bio"] = 100 - sum(seg.values())
    rows += [dict(bar=PLASTICS[0], form=k, share_pct=v,
                  source_url="https://plasticseurope.org/wp-content/uploads/2025/09/PE_TheFacts_25_digital-1pager-scrollable.pdf")
             for k, v in seg.items()]
    t = pd.DataFrame(rows)
    t.to_csv(DATA / "forms_figure.csv", index=False)
    return t


def plot(t: pd.DataFrame) -> None:
    S.setup()
    bars = list(dict.fromkeys(t.bar))
    fig, ax = plt.subplots(figsize=(14, 0.62 * len(bars) + 2.0))
    h = 0.62 * len(bars) + 2.0
    fig.subplots_adjust(left=0.20, right=0.975, top=1 - 1.0 / h, bottom=0.75 / h)
    fig.text(0.01, 0.985, "What forms materials are made into", fontsize=17, fontweight="bold", va="top")
    fig.text(0.01, 0.985 - 0.45 / (0.62 * len(bars) + 2.0), "World output split by product form, mass shares. "
             "Each bar is its own breakdown; colour only separates neighbours.", fontsize=10.5, color=S.INK2, va="top")
    for i, b in enumerate(bars):
        g = t[t.bar == b]
        left, k = 0.0, 0
        for r in g.itertuples():
            w = r.share_pct
            if w <= 0:
                continue
            grey = r.form.startswith(GREY)
            color = S.OTHER if grey else S.SLOTS[k % 8]
            if not grey:
                k += 1
            ax.barh(i, w, left=left, height=0.64, color=color, edgecolor=S.SURFACE, linewidth=2)
            ink = S.INK if color in (S.SLOTS[2], S.SLOTS[3], S.SLOTS[4], S.OTHER) else "#ffffff"
            lab = f"{r.form} {w:.0f}%"
            room = w * 0.79 * 14 / 100  # inches of bar
            words = r.form.split(" ")
            two = (" ".join(words[: (len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:]) + f" {w:.0f}%")
            if room > len(lab) * 0.058 + 0.12:
                ax.text(left + w / 2, i, lab, ha="center", va="center", fontsize=7.6, color=ink)
            elif len(words) > 1 and room > max(map(len, two)) * 0.058 + 0.10:
                ax.text(left + w / 2, i, "\n".join(two), ha="center", va="center", fontsize=7.2, color=ink,
                        linespacing=1.0)
            elif w >= 3.5:
                ax.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=7.2, color=ink)
            left += w
    ax.set_yticks(range(len(bars)), bars, fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.text(0.01, 0.01, "Sources: worldsteel Steel Statistical Yearbook 2018 (steel); AL Circle 2026, demand by product "
             "(aluminium, a trade-press estimate); ICSG World Copper Factbook 2026, first use (copper); Westbroek et al. 2021 "
             "(glass: shares from Harder 2018\nof about 150 Mt in 2014); FAOSTAT Forestry (wood, paper); Plastics Europe 2025 (plastics). "
             "Steel 2014 counts hot-rolled products only; coated sheet and welded tube are made from them. "
             "Unlabelled segments: data/forms_figure.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "forms.png")
    plt.close(fig)


if __name__ == "__main__":
    t = table()
    plot(t)
    print(t.groupby("bar").share_pct.sum().round(1).to_string())
