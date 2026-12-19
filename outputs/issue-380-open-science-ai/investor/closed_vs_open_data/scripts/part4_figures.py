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
    xs = [2023 + 5 / 12, 2024 + 5 / 12, 2025 + 5 / 12, 2026 + 11 / 12]  # snapshots near 1 June; live on 2 December 2026
    xl = ["Jun 2023", "Jun 2024", "Jun 2025", "Dec 2026"]
    names = {"closed": "Subscription publishers and paid databases", "open": "Open publishers, preprints, data and commons",
             "hubs": "Commercial hubs of open content"}
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    ends = []
    for g, c in zip(["closed", "open", "hubs"], [SLOTS[1], SLOTS[0], SLOTS[2]]):
        s_ = t[t.group == g].set_index("period").reindex(order)
        ax.plot(xs, s_.share, color=c, lw=2, marker="o", ms=7, mec=SURFACE, mew=2)
        ends.append([s_.share.iloc[-1], f"{names[g]}  {s_.share.iloc[-1]:.0%} (n = {int(s_.hosts.iloc[-1])})"])
    # keep end labels at least 6 points apart
    ends.sort(key=lambda e: e[0])
    ys = [e[0] for e in ends]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + 0.06)
    for (v, txt), y in zip(ends, ys):
        ax.text(xs[-1] + 0.12, y, txt, va="center", fontsize=9.5, color=INK)
    ax.set_xticks(xs, xl)
    ax.set_xlim(xs[0] - 0.25, xs[-1] + 0.05)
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
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.6), gridspec_kw={"width_ratios": [1.05, 1.1, 1.05]})
    # H16: capital by data policy
    ax = axes[0]
    if have[1]:
        g = pd.read_csv("data/h16_companies.csv")
        order = ["closed", "partial", "open", "unclear"]
        cap = g.groupby("data_class").capital.sum().reindex(order).fillna(0) / 1e9
        n = g.data_class.value_counts().reindex(order).fillna(0).astype(int)
        cols = [SLOTS[1], SLOTS[3], SLOTS[0], MUTED]
        ax.barh(range(4), cap, color=cols, height=0.6, edgecolor=SURFACE, linewidth=2)
        big = g.sort_values("capital", ascending=False).iloc[0]
        for i, (cls, v, k) in enumerate(zip(order, cap, n)):
            txt = f"${v:.1f}B · {k} {'company' if k == 1 else 'companies'}"
            if cls == big.data_class:
                txt += f"\n({big.company} alone ${big.capital / 1e9:.1f}B)"
            ax.text(v + cap.max() * 0.02, i, txt, va="center", fontsize=9.5)
        known = cap.drop("unclear").sum()
        ax.set_yticks(range(4), ["Closed data", "Partly open", "Open data", "Unclear"])
        ax.invert_yaxis()
        ax.set_xlim(0, cap.max() * 1.9)
        ax.set_xlabel("Disclosed capital raised, $B")
        ax.grid(axis="y", visible=False)
        sub = f"Closed holds {cap['closed'] / cap.sum():.0%} of all capital (pre-registered bar: 75%)"
        if os.path.exists("data/h16_audit_summary.json"):
            au = json.load(open("data/h16_audit_summary.json"))
            sub += (f";\n{au['h16_with_edison_classes_for_audited']['closed_share']:.0%} with Edison's blind classes "
                    f"for the {au['all']['n']} it audited")
        ax.text(0, 1.03, sub, transform=ax.transAxes, fontsize=9, color=INK2, va="bottom")
    ax.set_title("H16 · Capital by the company's data policy", fontsize=11.5, pad=36)
    # H15: AI licensing income as a share of revenue
    ax = axes[1]
    if have[0]:
        # the one figure per licensor that part4_analysis.py picked (column `picked`)
        f = pd.read_csv("data/h15_licensing_shares.csv")
        f = f[f.picked.astype(str).eq("True")].sort_values("share").reset_index(drop=True)
        short = {"Thomson Reuters (Reuters News segment)": "Reuters News", "John Wiley & Sons": "Wiley",
                 "Dotdash Meredith (IAC; now People Inc)": "Dotdash Meredith", "Taylor & Francis (Informa)":
                 "Taylor & Francis", "Tempus AI": "Tempus AI"}
        when = {"Dotdash Meredith (IAC; now People Inc)": "OpenAI, per year from 2024",
                "Tempus AI": "Recursion deal, 2023–29", "Reddit": "deals signed 2024, 2–3 years"}
        def label(r):
            per = when.get(r.licensor) or str(r.amount_period).split(" (")[0]
            return f"{short.get(r.licensor, r.licensor)} · {per}"
        types = ["scholarly_publisher", "images_media", "news", "platform", "data_company"]
        types = [t for t in types if t in set(f.licensor_type)] + sorted(set(f.licensor_type) - set(types))
        tc = {t: SLOTS[i % len(SLOTS)] for i, t in enumerate(types)}
        for i, r in f.iterrows():
            if pd.notna(r.get("group_revenue_usd")):
                ax.plot([r.share_group, r.share], [i, i], color=MUTED, lw=1, zorder=2)
                ax.scatter(r.share_group, i, facecolor=SURFACE, edgecolor=tc[r.licensor_type], s=40, lw=1.6, zorder=3)
        ax.scatter(f.share, range(len(f)), color=[tc[t] for t in f.licensor_type], s=46, zorder=4,
                   edgecolor=SURFACE, linewidth=1.5)
        ax.set_yticks(range(len(f)), [label(r) for r in f.itertuples()], fontsize=8.5)
        ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        for x in (0.02, 0.05):
            ax.axvline(x, color=MUTED, lw=1, ls=":", zorder=1)
        med = f.share.median()
        ax.axvline(med, color=INK2, lw=1.2, ls="--", zorder=1)
        ax.text(med - 0.002, -0.9, f"median {med:.1%}", fontsize=9, color=INK, va="center", ha="right")
        ax.set_ylim(-1.4, len(f) - 0.4)
        ax.set_xlim(0, max(0.17, f.share.max() * 1.4))
        ax.text(0, 1.03, "Dotted: the pre-registered bars (2% weakened, 5% stands).\nOne figure per licensor; "
                "divisions also against their group", transform=ax.transAxes, fontsize=9, color=INK2, va="bottom")
        hand = [mpl.lines.Line2D([], [], marker="o", ls="", color=tc[t], label=t.replace("_", " ")) for t in types]
        hand.append(mpl.lines.Line2D([], [], marker="o", ls="", mfc=SURFACE, mec=INK2, label="against group revenue"))
        ax.legend(handles=hand, fontsize=8, loc="lower right", borderaxespad=0.2)
        ax.set_xlabel("AI licensing income, share of the licensor's revenue")
        ax.grid(axis="y", visible=False)
    ax.set_title("H15 · What closed data earns from AI", fontsize=11.5, pad=36)
    # H17: budgets of open data infrastructure vs. revenue of closed scholarly-data businesses
    ax = axes[2]
    if have[2]:
        b = pd.read_csv("data/h_budgets.csv")
        b["budget_usd"] = pd.to_numeric(b.budget_usd, errors="coerce")
        b = b.dropna(subset=["budget_usd"]).sort_values(["group", "budget_usd"], ascending=[False, True])
        cols = [SLOTS[0] if g == "open" else SLOTS[1] for g in b.group]
        ax.scatter(b.budget_usd, range(len(b)), color=cols, s=42, zorder=3, edgecolor=SURFACE, linewidth=1.5)
        ax.set_xscale("log")
        nm = {"CAS (American Chemical Society)": "CAS and ACS Publications", "CCDC (Cambridge Structural Database)":
              "CCDC (Cambridge Structural DB)", "openRxiv (bioRxiv and medRxiv)": "openRxiv (bioRxiv, medRxiv)"}
        ax.set_yticks(range(len(b)), [nm.get(x, x) for x in b.org], fontsize=8.5)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e9:g}B" if v >= 1e9 else f"${v/1e6:g}M"))
        ax.legend(handles=[mpl.lines.Line2D([], [], marker="o", ls="", color=SLOTS[0], label="Open data infrastructure"),
                           mpl.lines.Line2D([], [], marker="o", ls="", color=SLOTS[1],
                                            label="Closed scholarly-data business")], fontsize=8.5, loc="upper center",
                  bbox_to_anchor=(0.5, -0.13), ncol=2)
        op = b[b.group.eq("open")].budget_usd
        ax.text(0, 1.03, f"Median of the {len(op)} open budgets ${op.median() / 1e6:.1f}M; together "
                f"{op.sum() / b[b.group.eq('closed')].budget_usd.sum():.1%} of the seven\nclosed businesses' revenue",
                transform=ax.transAxes, fontsize=9, color=INK2, va="bottom")
        ax.set_xlabel("Latest annual budget or revenue (log scale)")
        ax.grid(axis="y", visible=False)
    ax.set_title("H17 · What each side runs on", fontsize=11.5, pad=36)
    fig.tight_layout(w_pad=6)
    fig.savefig("figures/money_in_data.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_who_releases()
    fig_science_models()
    fig_commons()
    fig_money()
    print(sorted(os.listdir("figures")))
