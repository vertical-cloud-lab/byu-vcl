#!/usr/bin/env python3
"""Figures for part 4 (closed vs. open data). Run from closed_vs_open_data/ after part4_analysis.py and h13_epoch.py.

figures/who_releases_open_data.png   H12 next to H7: who owns popular open software and popular open data
figures/science_models_open_data.png H13: what notable science models were trained on, and who keeps the weights
figures/commons_closing.png          H14: hosts whose robots.txt blocks AI training crawlers, 2023-26, by group
figures/money_in_data.png            H15-H17: AI licensing income, capital by data policy, open-data budgets

Style and palette as in part 2 (../owners/scripts/owners_figures.py): the dataviz skill's reference categorical
slots in fixed order, validated with its validate_palette.js; segments carry direct labels; one axis per panel.
"""
import json, os
import matplotlib as mpl, matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8985", "#e6e5e1"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
mpl.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10.5, "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "axes.axisbelow": True})
os.makedirs("figures", exist_ok=True)
GROUPS = [("Company that sells it", ["core"]), ("Company that gives it away", ["complement"]),
          ("Nonprofit", ["nonprofit"]), ("University or government", ["academic", "government"]),
          ("Community project", ["community", "unknown"]), ("Personal account", ["individual"])]


def stacked(ax, rows, labels, colors, min_label=0.06):
    """Horizontal 100% bars with a 2px surface gap between segments and direct labels on wide segments."""
    ax.set_axisbelow(True)
    for i, vals in enumerate(rows):
        left = 0.0
        for j, v in enumerate(vals):
            ax.barh(i, v, left=left, color=colors[j], edgecolor=SURFACE, linewidth=2, height=0.62)
            if v >= min_label:
                ax.text(left + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=9.5,
                        color="white" if colors[j] in (SLOTS[0], SLOTS[5]) else INK)
            left += v
    ax.set_yticks(range(len(rows)), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.grid(axis="y", visible=False)


def fig_who_releases():
    if not os.path.exists("data/h12_owner_classes.csv"):
        return
    soft = pd.read_csv("../owners/data/h7_stars_by_class.csv").set_index("cls").stars
    own = pd.read_csv("data/h12_owner_classes.csv")
    data = own.groupby("cls").likes.sum()
    rows = [[sum(s.get(c, 0) for c in cs) / s.sum() for _, cs in GROUPS] for s in (soft, data)]
    fig, ax = plt.subplots(figsize=(9.6, 3.1))
    stacked(ax, rows, ["Open software\n(stars, 2,000 most-starred\nGitHub repos)",
                       "Open data\n(likes, 1,000 most-liked\nHugging Face datasets)"], SLOTS, min_label=0.035)
    cs = [r[0] / (r[0] + r[1]) for r in rows]
    ax.set_title("Who releases popular open software and open data", pad=26)
    ax.text(0, 1.03, f"Of what companies hold, sellers have {cs[0]:.0%} for software but {cs[1]:.0%} for data",
            transform=ax.transAxes, fontsize=10, color=INK2)
    ax.legend(handles=[mpl.patches.Patch(color=c, label=g[0]) for g, c in zip(GROUPS, SLOTS)], ncol=3,
              loc="upper center", bbox_to_anchor=(0.45, -0.18), fontsize=9.5)
    fig.savefig("figures/who_releases_open_data.png")
    plt.close(fig)


def fig_science_models():
    p = "data/d_epoch/h13_models.csv"
    if not os.path.exists(p):
        return
    m = pd.read_csv(p)
    m["year"] = pd.to_datetime(m["Publication date"], errors="coerce").dt.year
    st = m[m.data_class != "unstated"]
    acc = st["Model accessibility"].fillna("")

    def wclass(a):
        if a == "Open weights (unrestricted)":
            return 0
        if a.startswith("Open weights"):
            return 1
        return 2
    st = st.assign(w=acc.apply(wclass))
    groups = [("Industry, 2016–22", st[(st.data_class == "open only") & st.industry & (st.year < 2023)]),
              ("Industry, 2023–26", st[(st.data_class == "open only") & st.industry & (st.year >= 2023)]),
              ("Academia only, all years", st[(st.data_class == "open only") & ~st.industry])]
    rows = [[(g.w == k).mean() for k in range(3)] for _, g in groups]
    labels = [f"{name}\n(n = {len(g)})" for name, g in groups]
    fig, ax = plt.subplots(figsize=(9.6, 3.3))
    cols = [SLOTS[0], SLOTS[3], SLOTS[1]]
    stacked(ax, rows, labels, cols)
    n_open, n_stated = int((st.data_class == "open only").sum()), len(st)
    ax.set_title(f"Science models trained on open data only ({n_open} of {n_stated} with stated data): "
                 "who can use the weights", fontsize=11.5)
    ax.legend(handles=[mpl.patches.Patch(color=c, label=l) for c, l in
                       zip(cols, ["Open weights, any use", "Open weights, non-commercial or restricted",
                                  "No weights (hosted, API or unreleased)"])],
              ncol=3, loc="upper center", bbox_to_anchor=(0.45, -0.18), fontsize=9.5)
    fig.savefig("figures/science_models_open_data.png")
    plt.close(fig)


def fig_commons():
    p = "data/h14_by_group_period.csv"
    if not os.path.exists(p):
        return
    t = pd.read_csv(p)
    order = ["2023-06", "2024-06", "2025-06", "live"]
    xl = ["Jun 2023", "Jun 2024", "Jun 2025", "Dec 2026"]
    names = {"closed": "Subscription publishers and paid databases", "open": "Open publishers, preprints, data and commons",
             "hubs": "Commercial hubs of open content"}
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    for k, (g, c) in enumerate(zip(["closed", "open", "hubs"], [SLOTS[1], SLOTS[0], SLOTS[2]])):
        s = t[t.group == g].set_index("period").reindex(order)
        ax.plot(range(4), s.share, color=c, lw=2, marker="o", ms=7, mec=SURFACE, mew=2)
        last = s.share.iloc[-1]
        ax.text(3.08, last, f"{names[g]}  {last:.0%} (n = {int(s.hosts.iloc[-1])})", va="center", fontsize=9.5,
                color=INK)
    ax.set_xticks(range(4), xl)
    ax.set_xlim(-0.2, 3.0)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.set_ylabel("Share of hosts whose robots.txt blocks\nat least one AI training crawler")
    ax.set_title("Is the commons closing to AI crawlers?")
    fig.savefig("figures/commons_closing.png")
    plt.close(fig)


def fig_money():
    have = [os.path.exists(p) for p in ("data/h15_licensing_shares.csv", "data/h16_companies.csv",
                                        "data/h_budgets.csv")]
    if not any(have):
        return
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 5.2), gridspec_kw={"width_ratios": [1.1, 1, 1.15]})
    # H16: capital by data policy
    ax = axes[0]
    if have[1]:
        g = pd.read_csv("data/h16_companies.csv")
        order = ["closed", "partial", "open", "unclear"]
        cap = g.groupby("data_class").capital.sum().reindex(order).fillna(0) / 1e9
        n = g.data_class.value_counts().reindex(order).fillna(0).astype(int)
        cols = [SLOTS[1], SLOTS[3], SLOTS[0], MUTED]
        ax.barh(range(4), cap, color=cols, height=0.6, edgecolor=SURFACE, linewidth=2)
        for i, (v, k) in enumerate(zip(cap, n)):
            ax.text(v + cap.max() * 0.02, i, f"${v:.1f}B · {k} companies", va="center", fontsize=9.5)
        ax.set_yticks(range(4), ["Closed data", "Partly open", "Open data", "Unclear"])
        ax.invert_yaxis()
        ax.set_xlim(0, cap.max() * 1.55)
        ax.set_xlabel("Disclosed capital raised, $B")
        ax.grid(axis="y", visible=False)
    ax.set_title("H16 · AI-for-science capital,\nby the company's data policy", fontsize=11.5)
    # H15: AI licensing income as a share of revenue
    ax = axes[1]
    if have[0]:
        f = pd.read_csv("data/h15_licensing_shares.csv").dropna(subset=["share"])
        f = f.sort_values("revenue_period").groupby("licensor").tail(1).sort_values("share")
        types = list(dict.fromkeys(f.licensor_type))
        tc = {t: SLOTS[i % len(SLOTS)] for i, t in enumerate(types)}
        ax.scatter(f.share, range(len(f)), color=[tc[t] for t in f.licensor_type], s=42, zorder=3,
                   edgecolor=SURFACE, linewidth=1.5)
        ax.set_yticks(range(len(f)), [x[:28] for x in f.licensor], fontsize=8.5)
        ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        med = f.share.median()
        ax.axvline(med, color=INK2, lw=1, ls="--")
        ax.text(med, len(f) - 0.3, f" median {med:.1%}", fontsize=9, color=INK2, va="bottom")
        ax.legend(handles=[mpl.lines.Line2D([], [], marker="o", ls="", color=tc[t], label=t.replace("_", " "))
                           for t in types], fontsize=8.5, loc="lower right")
        ax.set_xlabel("AI licensing income, share of the licensor's revenue")
        ax.grid(axis="y", visible=False)
    ax.set_title("H15 · What closed data earns from AI", fontsize=11.5)
    # H17: budgets of open data infrastructure vs. revenue of closed scholarly-data businesses
    ax = axes[2]
    if have[2]:
        b = pd.read_csv("data/h_budgets.csv")
        b["budget_usd"] = pd.to_numeric(b.budget_usd, errors="coerce")
        b = b.dropna(subset=["budget_usd"]).sort_values(["group", "budget_usd"], ascending=[False, True])
        cols = [SLOTS[0] if g == "open" else SLOTS[1] for g in b.group]
        ax.scatter(b.budget_usd, range(len(b)), color=cols, s=42, zorder=3, edgecolor=SURFACE, linewidth=1.5)
        ax.set_xscale("log")
        ax.set_yticks(range(len(b)), [x[:30] for x in b.org], fontsize=8.5)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e9:g}B" if v >= 1e9 else f"${v/1e6:g}M"))
        ax.legend(handles=[mpl.lines.Line2D([], [], marker="o", ls="", color=SLOTS[0], label="Open data infrastructure"),
                           mpl.lines.Line2D([], [], marker="o", ls="", color=SLOTS[1],
                                            label="Closed scholarly-data business")], fontsize=8.5, loc="lower right")
        ax.set_xlabel("Latest annual budget or revenue (log scale)")
        ax.grid(axis="y", visible=False)
    ax.set_title("H17 · What each side runs on", fontsize=11.5)
    fig.tight_layout(w_pad=2.5)
    fig.savefig("figures/money_in_data.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_who_releases()
    fig_science_models()
    fig_commons()
    fig_money()
    print(sorted(os.listdir("figures")))
