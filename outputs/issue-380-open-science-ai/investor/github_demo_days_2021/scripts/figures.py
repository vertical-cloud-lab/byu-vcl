"""Figure for the GitHub Demo Days video: what the conversation touched on, and when.

Run from github_demo_days_2021/ after analyze.py. Writes figures/themes.png.
Style and palette as in ../closed_vs_open_data/scripts/part4_figures.py (the dataviz skill's reference slots).
"""
import os
import matplotlib as mpl, matplotlib.pyplot as plt, pandas as pd

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8985", "#e6e5e1"
BLUE = "#257de0"
mpl.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10.5, "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "axes.axisbelow": True})

summ = pd.read_csv("data/themes_summary.csv")
mins = pd.read_csv("data/themes_by_minute.csv")
chap = pd.read_csv("data/chapters.csv")
ban = pd.read_csv("data/banners.csv")
summ = summ.sort_values("minutes_with_mention", ascending=True).reset_index(drop=True)
n_min = int(summ.of_minutes.iloc[0])

fig, (ax, at) = plt.subplots(2, 1, figsize=(9.6, 7.4), gridspec_kw={"height_ratios": [1.15, 1], "hspace": 0.55})

# Panel 1: minutes in which each theme comes up.
ax.barh(summ.index, summ.minutes_with_mention, color=BLUE, height=0.55)
for i, v in enumerate(summ.minutes_with_mention):
    ax.text(v + 0.6, i, f"{v}", va="center", fontsize=9.5, color=INK)
ax.set_yticks(summ.index, summ.theme)
ax.set_xlim(0, n_min)
ax.set_xlabel(f"Minutes of the {n_min}-minute conversation in which a word from the theme's list is spoken")
ax.grid(axis="y", visible=False)
ax.set_title("What GitHub's 2021 \"Why open source?\" conversation touched on", pad=22)
ax.text(0, 1.025, "Whisper transcript, one-minute windows; word lists in scripts/analyze.py",
        transform=ax.transAxes, fontsize=9.5, color=INK2)

# Panel 2: when the money, hiring and security talk happens, against the uploader's chapters.
rows = [("money", "Money"), ("hiring", "Hiring and careers"), ("security", "Security")]
for j, (key, label) in enumerate(rows):
    hit = mins[mins[key] > 0]
    at.bar((hit.minute_start_s + 30) / 60, 0.62, bottom=j - 0.31, width=0.9, color=BLUE)
at.set_yticks(range(len(rows)), [r[1] for r in rows])
at.set_ylim(len(rows) - 0.4, -1.6)
for _, c in chap.iterrows():
    at.axvline(c.start_s / 60, color=MUTED, linewidth=0.8, linestyle=(0, (2, 2)))
short = {"Welcome and introductions": "Intro", "Open source origins": "Origins", "The role of a professional": "Professional",
         "Community and collaboration": "Community", "Open source for business": "For business",
         "Sustainable project growth": "Sustainability", "Selling open source to bosses": "Selling to bosses",
         "Audience Q&A": "Audience Q&A", "Closing thoughts": "Close"}
for _, c in chap.iterrows():
    at.text((c.start_s + c.end_s) / 120, -1.05, short.get(c.title, c.title), ha="center", va="center", fontsize=8.6,
            color=INK2, rotation=0 if (c.end_s - c.start_s) > 300 else 90)
for _, b in ban[ban.kind == "question"].iterrows():
    at.annotate("", xy=(b.t_start_s / 60, len(rows) - 0.45), xytext=(b.t_start_s / 60, len(rows) - 0.05),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2), annotation_clip=False)
at.text(ban[ban.kind == "question"].t_start_s.min() / 60 - 0.8, len(rows) - 0.22, "viewer questions →",
        ha="right", va="center", fontsize=9, color=INK)
at.set_xlim(0, 74)
at.set_xlabel("Minute of the video (dashed lines: the uploader's chapters)")
at.grid(axis="y", visible=False)
at.set_title("When money, hiring and security come up", pad=10)

os.makedirs("figures", exist_ok=True)
fig.savefig("figures/themes.png")
print("wrote figures/themes.png")
