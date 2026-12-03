#!/usr/bin/env python3
"""Narrated readout video and highlights GIF of the issue #380 investor view (parts 1-4).

Run from this folder (investor/video/) with the Python 3.12 venv described in README.md:

    python make_video.py facts        # every number the video shows or says, recomputed from the data files
    python make_video.py stills       # a few stills of every scene -> $INV_VIDEO_DIR/stills/ (layout check)
    python make_video.py tts          # speak the narration -> $INV_VIDEO_DIR/narration/
    python make_video.py video        # render 1080p, mix the narration, encode -> $INV_VIDEO_DIR/investor_readout.mp4
                                      # (INV_ONLY=value,models re-renders just those scenes and reuses the rest)
    python make_video.py gif          # the silent highlights GIF -> investor_view.gif
    python make_video.py check-lines  # each narration line heard back on its own (faster-whisper small.en)
    python make_video.py check        # the encoded file's audio heard back whole (recorded in investor_readout.json)
    python make_video.py sheet        # poster.png and contact_sheet.png, from the encoded file
    python make_video.py lines-record # narration_lines.json, the committed copy of the narration record
    python make_video.py meta         # youtube_description.txt, with chapters from the rendered timeline
    python make_video.py upload       # upload to the lab's channel (YOUTUBE_UPLOAD_TOKEN_PICKLE_B64) -> youtube.json

Each scene is drawn with matplotlib from the committed data files of parts 1-4. A scene lasts as long as its
narration lines, and what moves on screen is timed to the line that mentions it. `facts` recomputes every number
the narration and the charts quote and compares it with the value written here (EXPECT); a mismatch stops the
build, and every number in the narration must be either in EXPECT or in PROSE (statements taken from the memo's
text, listed with where each was read).

The voice is Kokoro v1.0 (82M parameters, Apache-2.0 open weights), stock voice af_heart at 0.96 speed, as in the
lab's other narrated videos: no reference audio, nobody's voice cloned. `text` is what the captions show; `say`
is the same sentence written the way the voice should read it (numbers and years in words, and two respellings
the phonemiser needs: "Nvidia's", because it drops the possessive of "NVIDIA's", and "Pre-print", because it stresses
"Preprint" on the second syllable).
"""
import json
import math
import multiprocessing
import os
import re
import subprocess
import sys
import textwrap

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
INV = os.path.dirname(HERE)
WORK = os.environ.get("INV_VIDEO_DIR", "/tmp/inv_video")
NDIR = os.path.join(WORK, "narration")
OUT_MP4 = os.path.join(WORK, "investor_readout.mp4")
GIF_OUT = os.path.join(HERE, "investor_view.gif")

VOICE, SPEED, SR, OUT_SR = "af_heart", 0.96, 24000, 48000
KOKORO = (os.environ.get("KOKORO_MODEL", "/tmp/kokoro/kokoro-v1.0.onnx"),
          os.environ.get("KOKORO_VOICES", "/tmp/kokoro/voices-v1.0.bin"))
MODEL_SHA256 = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
                "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
LEAD, GAP, TAIL = 0.8, 0.55, 1.4     # silence before a scene's first line, between lines, after the last
LINE_RMS_DB = -19.0
TARGET_LUFS = -16.0
FPS = 25
W_IN, H_IN = 19.2, 10.8              # 1920x1080 at dpi 100; the GIF draws the same figure at dpi 50
FADE = 0.3

# Palette: the dataviz skill's reference categorical slots (light mode), as in the repo's other figures
# (owners_figures.py, funders_figures.py). Slots 1-3 validate under all pairs; slots 4-6 only appear as stacked
# neighbours already validated for the who-owns-the-stars bar, always with labels.
SURFACE, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8985", "#e6e5e1", "#c2c2c2"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"
GRAYFILL = "#a9a8a4"
CARD = "#f3f2ef"

# ----------------------------------------------------------------------------------------------------------------
# Narration. (scene, id, text, say or None)
# ----------------------------------------------------------------------------------------------------------------
NARRATION = [
    ("title", "t1",
     "This video looks at open science and open source from the chair of someone who pays for them: an investor, a "
     "funder or a company. What do they get back, and what could go wrong?", None),
    ("title", "t2",
     "Seventeen tests were written down before any data was collected, in four parts. Edison Scientific's AI agents "
     "checked samples of the work independently and reviewed the drafts.", None),
    ("title", "t3",
     "The short answer: being open is neither a reason to invest nor a reason to stay away. What matters is what the "
     "company sells, and whether it can keep some of the value it creates.", None),

    ("listings", "a1",
     "Part one starts with the stock market. Fourteen software companies that began as open source listed between "
     "2014 and 2022. A dollar invested when each one listed ended up, at the median, worth 0.52 of what the same "
     "dollar in a tech-stock index fund became. For 25 closed software companies, it was 0.84.",
     "Part one starts with the stock market. Fourteen software companies that began as open source listed between "
     "twenty fourteen and twenty twenty-two. A dollar invested when each one listed ended up, at the median, worth "
     "zero point five two of what the same dollar in a tech-stock index fund became. For twenty-five closed software "
     "companies, it was zero point eight four."),
    ("listings", "a2",
     "So the open-source companies did worse on every measure. But half of them listed at the 2021 to 2022 market "
     "peak, and the gap could be chance. What it means: there is no sign of a reward for being open, and no proof of "
     "a penalty. Judge the company, not the label.",
     "So the open-source companies did worse on every measure. But half of them listed at the twenty twenty-one to "
     "twenty twenty-two market peak, and the gap could be chance. What it means: there is no sign of a reward for "
     "being open, and no proof of a penalty. Judge the company, not the label."),

    ("shocks", "b1",
     "Two things have changed since 2022. AI now answers the questions people used to ask in public, which is how "
     "many open projects found their users. New questions on Stack Overflow fell 99 percent from November 2022 to "
     "October 2026. Tailwind, a popular open-source toolkit, saw its revenue fall about 80 percent while its use hit "
     "a record.",
     "Two things have changed since twenty twenty-two. AI now answers the questions people used to ask in public, "
     "which is how many open projects found their users. New questions on Stack Overflow fell ninety-nine percent "
     "from November twenty twenty-two to October twenty twenty-six. Tailwind, a popular open-source toolkit, saw its "
     "revenue fall about eighty percent while its use hit a record."),
    ("shocks", "b2",
     "And US science money held roughly flat in dollars, while awards fell: NSF made 10,937 awards in fiscal 2024, "
     "and 6,218 in 2026. Selling to university labs has become less predictable.",
     "And U S science money held roughly flat in dollars, while awards fell: N S F made ten thousand nine hundred "
     "thirty-seven awards in fiscal twenty twenty-four, and six thousand two hundred eighteen in twenty twenty-six. "
     "Selling to university labs has become less predictable."),
    ("shocks", "b3",
     "What it means: a business that earns money when people visit its website, or that sells mainly to university "
     "labs, is more exposed than it was. One that charges for running or supporting the work is less so.", None),

    ("stars", "c1",
     "Part two follows the money back from GitHub's 2,000 most-starred projects. A star is a bookmark, a rough "
     "measure of popularity. Companies own 40 percent of the stars, personal accounts 30, and community projects 21.",
     "Part two follows the money back from GitHub's two thousand most-starred projects. A star is a bookmark, a "
     "rough measure of popularity. Companies own forty percent of the stars, personal accounts thirty, and community "
     "projects twenty-one."),
    ("stars", "c2",
     "Of the stars that companies hold, 59.5 percent sit with companies that sell the project in another form, such "
     "as a hosted version or support. The rest sit with companies that give it away to sell something else: "
     "Microsoft and Alphabet above all, which sell cloud services.",
     "Of the stars that companies hold, fifty-nine point five percent sit with companies that sell the project in "
     "another form, such as a hosted version or support. The rest sit with companies that give it away to sell "
     "something else: Microsoft and Alphabet above all, which sell cloud services."),
    ("stars", "c3",
     "Judgment calls move that share anywhere from 38 to 68 percent, so the worry that popular open source is paid "
     "for by companies that don't sell it is weakened, but not firmly. What it means: a popular tool shows that it is "
     "useful, not that it can pay for itself.",
     "Judgment calls move that share anywhere from thirty-eight to sixty-eight percent, so the worry that popular open "
     "source is paid for by companies that don't sell it is weakened, but not firmly. What it means: a popular tool "
     "shows that it is useful, not that it can pay for itself."),

    ("value", "d1",
     "Does popularity turn into money? Barely. Among companies that sell the project, stars and company value line "
     "up only weakly: a rank correlation of 0.18, where one would be a perfect match. Against the money raised, it "
     "is 0.08, next to nothing.",
     "Does popularity turn into money? Barely. Among companies that sell the project, stars and company value line "
     "up only weakly: a rank correlation of zero point one eight, where one would be a perfect match. Against the "
     "money raised, it is zero point zero eight, next to nothing."),
    ("value", "d2",
     "Of the 339 companies selling one of these projects, 37, about one in nine, were ever valued at a billion "
     "dollars or more. That is more often than for startups in general, and far less often than the famous examples "
     "suggest. 38 were bought, only 8 at a price made public, and 9 shut down, probably an undercount.",
     "Of the three hundred thirty-nine companies selling one of these projects, thirty-seven, about one in nine, were "
     "ever valued at a billion dollars or more. That is more often than for startups in general, and far less often "
     "than the famous examples suggest. Thirty-eight were bought, only eight at a price made public, and nine shut "
     "down, probably an undercount."),
    ("value", "d3",
     "What it means: an investor can't judge an open-source company by its popularity. What counts is what it "
     "sells.", None),

    ("science", "e1",
     "In the 22 science topics on GitHub, private money is thin: only 8 of the 55 companies that sell a science "
     "project have raised 10 million dollars or more. Opentrons, the lab-robot maker, is the lab-automation one.",
     "In the twenty-two science topics on GitHub, private money is thin: only eight of the fifty-five companies that "
     "sell a science project have raised ten million dollars or more. Opentrons, the lab-robot maker, is the "
     "lab-automation one."),
    ("science", "e2",
     "And the shared projects everyone relies on run on small budgets. The typical US nonprofit that owns a popular "
     "project took in 2.45 million dollars in its latest year. The Linux Foundation, at 221 million, has 59 percent "
     "of the group's money. Community projects on Open Collective, a donations site, have a median budget of 2,125 "
     "dollars a year.",
     "And the shared projects everyone relies on run on small budgets. The typical U S nonprofit that owns a popular "
     "project took in two point four five million dollars in its latest year. The Linux Foundation, at two hundred "
     "twenty-one million, has fifty-nine percent of the group's money. Community projects on Open Collective, a "
     "donations site, have a median budget of two thousand one hundred twenty-five dollars a year."),
    ("science", "e3",
     "What it means: an open science project should plan on grants first, and the open tools a lab depends on can "
     "shrink or disappear.", None),

    ("funders", "f1",
     "Part three listed who funds open-source-minded ventures. Of 641 ventures researched by hand, 455 disclosed "
     "outside money, from 1,654 named funders. 1,241 of those funders backed just one.",
     "Part three listed who funds open-source-minded ventures. Of six hundred forty-one ventures researched by hand, "
     "four hundred fifty-five disclosed outside money, from one thousand six hundred fifty-four named funders. One "
     "thousand two hundred forty-one of those funders backed just one."),
    ("funders", "f2",
     "The most frequent backers are general venture firms: Y Combinator, Accel, Andreessen Horowitz and Sequoia, with "
     "chip and cloud companies close behind. Funds devoted to open source are rare and small: OSS Capital backed 15 "
     "of these ventures.",
     "The most frequent backers are general venture firms: Y Combinator, Accel, Andreessen Horowitz and Sequoia, with "
     "chip and cloud companies close behind. Funds devoted to open source are rare and small: O S S Capital backed "
     "fifteen of these ventures."),
    ("funders", "f3",
     "For an open, automated lab like DAL, the nearest money is public and philanthropic: NSF's 380 million dollar "
     "program for programmable cloud labs, Sloan's 2026 grants for open lab tools, and Tool Foundry's 50,000 dollar "
     "awards.",
     "For an open, automated lab like DAL, the nearest money is public and philanthropic: N S F's three hundred "
     "eighty million dollar program for programmable cloud labs, Sloan's twenty twenty-six grants for open lab tools, "
     "and Tool Foundry's fifty thousand dollar awards."),
    ("funders", "f4",
     "What it means: an open venture should look first to grants, and to the general investors who already back "
     "open-source companies. Few private funders have backed more than two open hardware or science ventures.", None),

    ("opendata", "g1",
     "Part four looks at data. Data is different from code: once it is released, it can't be sold again, and it is "
     "what AI models are made from.", None),
    ("opendata", "g2",
     "On Hugging Face, the main site for sharing AI datasets, companies that sell data hold just 9.9 percent of the "
     "likes that companies hold on the thousand most-liked datasets. For software, it was 59.5. NVIDIA alone holds "
     "more likes than all 27 data sellers together.",
     "On Hugging Face, the main site for sharing AI datasets, companies that sell data hold just nine point nine "
     "percent of the likes that companies hold on the thousand most-liked datasets. For software, it was fifty-nine "
     "point five. NVIDIA alone holds more likes than all twenty-seven data sellers together."),
    ("opendata", "g3",
     "So open data is nearly always given away to sell something else: chips, cloud services or AI models. What it "
     "means: when you publish data, others with more computing power are likely to build the most valuable things "
     "from it.", None),

    ("models", "h1",
     "Open data trains the science models. 49 of 55 notable AI models for science with stated training data used "
     "open data only, such as the Protein Data Bank. 31 of them came from companies, and the companies' releases of "
     "their models for anyone to use fell from 10 of 17 before 2023 to 1 of 14 since.",
     "Open data trains the science models. Forty-nine of fifty-five notable AI models for science with stated "
     "training data used open data only, such as the Protein Data Bank. Thirty-one of them came from companies, and "
     "the companies' releases of their models for anyone to use fell from ten of seventeen before twenty twenty-three "
     "to one of fourteen since."),
    ("models", "h2",
     "And open science websites are starting to shut out the bots that collect data for AI. 21 percent of open "
     "science hosts now block one, against 8 percent in mid-2023. Preprint servers went from none of 11 to 6 of 11. "
     "Among subscription publishers, it is 70 percent.",
     "And open science websites are starting to shut out the bots that collect data for AI. Twenty-one percent of "
     "open science hosts now block one, against eight percent in mid twenty twenty-three. Pre-print servers went "
     "from none of eleven to six of eleven. Among subscription publishers, it is seventy percent."),
    ("models", "h3",
     "What it means: releasing data mostly helps whoever has the computing power to use it, and the open sites a lab "
     "depends on may start to restrict access. Keep copies of the data you rely on.", None),

    ("money", "i1",
     "Does keeping data closed pay? For nine companies that disclose it, the median income from licensing data to AI "
     "developers is 4.4 percent of revenue, or 1.9 percent against the whole parent company, and it fell for several "
     "of them in 2025 and 2026.",
     "Does keeping data closed pay? For nine companies that disclose it, the median income from licensing data to AI "
     "developers is four point four percent of revenue, or one point nine percent against the whole parent company, "
     "and it fell for several of them in twenty twenty-five and twenty twenty-six."),
    ("money", "i2",
     "Where does investment in AI for science go? Of 22.1 billion dollars raised by 86 companies, closed-data "
     "companies hold a third, and companies that say nothing about their data 55 percent, Isomorphic Labs alone 36. "
     "None of them opens the data its business runs on.",
     "Where does investment in AI for science go? Of twenty-two point one billion dollars raised by eighty-six "
     "companies, closed-data companies hold a third, and companies that say nothing about their data fifty-five "
     "percent, Isomorphic Labs alone thirty-six. None of them opens the data its business runs on."),
    ("money", "i3",
     "And open data infrastructure runs on a median budget of 6.2 million dollars a year. Together, the 16 that "
     "publish a budget spend 427 million, 3.7 percent of the revenue of seven closed scholarly-data businesses.",
     "And open data infrastructure runs on a median budget of six point two million dollars a year. Together, the "
     "sixteen that publish a budget spend four hundred twenty-seven million, three point seven percent of the revenue "
     "of seven closed scholarly-data businesses."),
    ("money", "i4",
     "What it means: keeping scientific data closed in the hope of selling it to AI companies is a weak plan. What "
     "investors pay for is a lab that keeps producing new, reliable data.", None),

    ("dal", "j1",
     "What does this mean for DAL, the Digital Alloy Lab? Edison's advice to an investor: judge the business, not the "
     "openness label. Ask what customers will keep paying for once the code, designs and data are public.", None),
    ("dal", "j2",
     "One middle course. Open what brings users in and makes results credible: drivers, methods, benchmarks, and the "
     "data behind each paper, with a DOI, a permanent link for citing it. Then file before publishing anything worth "
     "patenting, and hold the bulk process data back for a stated period, with the rule written down. Enveda, for "
     "example, put 1.2 million mass spectra online for anyone to use, while keeping its own.",
     "One middle course. Open what brings users in and makes results credible: drivers, methods, benchmarks, and the "
     "data behind each paper, with a D O I, a permanent link for citing it. Then file before publishing anything "
     "worth patenting, and hold the bulk process data back for a stated period, with the rule written down. Enveda, "
     "for example, put one point two million mass spectra online for anyone to use, while keeping its own."),
    ("dal", "j3",
     "And keep copies of the open databases the lab builds on, such as the Materials Project, whose budgets are "
     "small. For whether DAL could ever become a business, paying customers, results that others can reproduce, and "
     "patents filed on time matter more than openness.", None),

    ("verdicts", "k1",
     "Across all seventeen tests, seven worries hold up, some only narrowly. Four sit on the line, too close to call. "
     "Two turned out less serious than feared, and for four the answer is unclear or depends on the business.", None),
    ("verdicts", "k2",
     "The limits: the samples are small and some were chosen, nothing here shows cause and effect, and some "
     "classifications are judgment calls that Edison read differently. Every figure in this video comes from the "
     "data in the pull request.", None),
]
SCENES = ["title", "listings", "shocks", "stars", "value", "science", "funders", "opendata", "models", "money",
          "dal", "verdicts"]
CHAPTERS = {"title": "What was asked, and the short answer", "listings": "Do open-source companies pay off?",
            "shocks": "What AI and science budgets changed", "stars": "Who owns popular open source",
            "value": "Does popularity turn into money?", "science": "Science, and the shared projects",
            "funders": "Who funds open-source ventures", "opendata": "Closed vs. open data",
            "models": "Science models and AI bots", "money": "Does closed data pay?", "dal": "What it means for DAL",
            "verdicts": "All 17 answers, and the limits"}
GIF_SCENES = ["listings", "stars", "opendata", "value", "money", "verdicts"]

# Numbers the narration and charts quote, as they are written there. `facts` recomputes each one.
EXPECT = {
    "h1_n_open": "14", "h1_n_closed": "25", "h1_med_open": "0.52", "h1_med_closed": "0.84",
    "h1_p_lo": "0.03", "h1_p_hi": "0.20", "h1_peak_open": "7", "h1_gap_pts": "-14.2", "h1_ratio": "1.17",
    "h1_ratio_lo": "0.54", "h1_ratio_hi": "2.4", "h1_first_year": "2014", "h1_last_year": "2022",
    "so_drop_pct": "99", "so_nov22": "109,119", "so_oct26": "843",
    "nsf_awards_24": "10,937", "nsf_awards_26": "6,218", "nsf_awards_drop": "43", "nsf_money_chg": "-3.4",
    "nsf_money_26": "8.75", "nih_money_chg": "+1.0", "nih_grants_chg": "-20.5",
    "h7_company": "40", "h7_individual": "30", "h7_community": "21", "h7_core_share": "59.5",
    "h7_ci_lo": "50", "h7_ci_hi": "68", "h7_jc_lo": "38", "h7_jc_hi": "68", "msft_stars": "2.25",
    "goog_stars": "2.20", "h7_repos": "2,000",
    "h8_rho": "0.18", "h8_n": "49", "h8_rho_raised": "0.08", "h8_n_raised": "197",
    "h9_n": "339", "h9_1b": "37", "h9_1b_pct": "11", "h9_acq": "38", "h9_priced": "8", "h9_shut": "9",
    "h9_private": "279", "h9_listed": "4", "h9_unknown": "9", "hf_exit": "12.9",
    "h10_topics": "22", "h10_n": "55", "h10_10m": "8", "opentrons_mark": "1.8",
    "h11_median": "2.45", "h11_n": "23", "lf_rev": "221", "lf_share": "59", "h11_sum": "376",
    "oc_median": "2,125", "oc_n": "79",
    "fund_ventures": "641", "fund_with": "455", "fund_funders": "1,654", "fund_once": "1,241",
    "yc": "61", "accel": "32", "a16z": "32", "sequoia": "29", "oss_capital": "15", "ocv": "4",
    "h12_core_share": "9.9", "h12_n_sellers": "27", "nvidia_likes": "12,992", "sellers_likes": "9,630",
    "nvidia_share_all": "5.4",
    "h13_open_only": "49", "h13_stated": "55", "h13_industry": "31", "h13_noweights": "13",
    "h13_pre_n": "17", "h13_pre_unres": "10", "h13_post_n": "14", "h13_post_unres": "1",
    "h14_open_now": "21", "h14_open_2023": "8", "h14_open_n": "61", "h14_paired_chg": "16.1",
    "h14_pre_2023": "0", "h14_pre_now": "6", "h14_pre_n": "11", "h14_closed_now": "70",
    "h15_median": "4.4", "h15_group": "1.9", "h15_n": "9",
    "h16_total": "22.1", "h16_n": "86", "h16_closed_pct": "33", "h16_unclear_pct": "55", "h16_iso_pct": "36",
    "h16_closed_b": "7.3", "h16_partial_b": "2.7", "h16_unclear_b": "12.1", "h16_iso_b": "7.9",
    "h17_median": "6.2", "h17_total": "427", "h17_share": "3.7", "h17_n": "16", "h17_closed_n": "7",
    "h17_closed_total": "11.5",
}
# Numbers spoken or shown that come from the memo's or findings' prose rather than a data table (read 2026-12-03).
PROSE = {
    "380": "issue number",
    "80": "Tailwind revenue -80% (INVESTOR_MEMO.md H4 row; evidence/ai_and_funding_evidence.md)",
    "380 million": "NSF Programmable Cloud Laboratories test bed, $380M across 20 awardees (funders/FUNDERS.md)",
    "2026": "year", "2025": "year", "2024": "year", "2023": "year", "2022": "year", "2021": "year",
    "50,000": "Tool Foundry awards of $50,000 per team (funders/FUNDERS.md programs table)",
    "1.2": "Enveda, 1.2 million mass spectra on Zenodo under CC BY (INVESTOR_MEMO.md, 'What it means for DAL')",
    "2.2": "Microsoft 2.25M and Alphabet 2.20M stars in Frame A: 'about 2.2M stars each', as in INVESTOR_MEMO.md's H7 row",
    "36": "Isomorphic Labs 36% of H16 capital (closed_vs_open_data/FINDINGS.md; also checked as h16_iso_pct)",
}
VERDICTS = [  # (test, worry, verdict class, short answer) — as in INVESTOR_MEMO.md's results table ("The 17 tests")
    ("1", "Open-source companies don't pay stock investors more", "mixed", "No reward found"),
    ("2", "Being open doesn't turn money raised into value", "mixed", "Can't tell"),
    ("3", "Open-hardware companies never get very big", "mixed", "Can't tell"),
    ("4", "AI cuts the link between being used and being paid", "mixed", "Depends on business"),
    ("5", "Selling to US university labs is riskier", "stands", "Yes: less predictable"),
    ("6", "Publishing first makes a spin-out harder to fund", "stands", "Yes: file first"),
    ("7", "Popular open source is paid for by companies that don't sell it", "weakened", "Less than feared"),
    ("8", "Popularity turns into little money", "stands", "Yes: weak link"),
    ("9", "Outcomes are worse than the famous examples", "stands", "Yes: 1 in 9 hit $1B"),
    ("10", "Open science attracts little private money", "line", "Too close to call"),
    ("11", "Shared projects run on small, flat budgets", "stands", "Yes: median $2.45M"),
    ("12", "Popular open data comes from companies that don't sell data", "stands", "Yes: 9.9%"),
    ("13", "Science models: open data, made by companies, kept closed", "line", "Too close to call"),
    ("14", "Open science sites are shutting out AI bots", "stands", "Yes, narrowly"),
    ("15", "Opening data gives up real AI licensing income", "line", "Too close to call"),
    ("16", "Investment in AI for science goes to closed data", "weakened", "Less than feared"),
    ("17", "Open data infrastructure runs on small, public budgets", "line", "Too close to call"),
]
VCLASS = {"stands": ("Yes, it holds up", ORANGE), "line": ("Too close to call", AQUA),
          "weakened": ("Less than feared", BLUE), "mixed": ("Unclear, or it depends", GRAYFILL)}


# ----------------------------------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------------------------------
def load_data():
    import pandas as pd
    D = {}
    p = lambda *a: os.path.join(INV, *a)
    # Part 1
    pme = pd.read_csv(p("data", "h1_pme_by_company.csv"))
    D["pme"] = pme
    m = dict(pd.read_csv(p("data", "h1_pme.csv")).values)
    perm = pd.read_csv(p("data", "h1_permutation.csv"))
    perm = perm[perm.set.str.startswith("pre-registered")]
    summ = pd.read_csv(p("data", "h1_summary.csv"))
    gap = summ[summ.cohort.str.startswith("difference (excess_vs_qqq_offer)") &
               summ.set.str.startswith("pre-registered")].median_excess_qqq_offer.iloc[0]
    D.update(h1_n_open=(pme.cohort == "open_source").sum(), h1_n_closed=(pme.cohort == "closed").sum(),
             h1_med_open=m["median_pme_open"], h1_med_closed=m["median_pme_closed"],
             h1_p_lo=perm.perm_p_two_sided.min(), h1_p_hi=perm.perm_p_two_sided.max(),
             h1_peak_open=((pme.cohort == "open_source") & pme.year.isin([2021, 2022])).sum(),
             h1_gap_pts=gap * 100, h1_ratio=m["ratio"], h1_ratio_lo=m["ratio_ci_lo"], h1_ratio_hi=m["ratio_ci_hi"],
             h1_first_year=pme[pme.cohort == "open_source"].year.min(),
             h1_last_year=pme[pme.cohort == "open_source"].year.max())
    so = pd.read_csv(p("data", "stackoverflow_monthly_questions.csv"))
    D["so"] = so
    nov22 = so.loc[so.month == "2022-11", "questions"].iloc[0]
    oct26 = so.loc[so.month == "2026-10", "questions"].iloc[0]
    D.update(so_nov22=nov22, so_oct26=oct26, so_drop_pct=(1 - oct26 / nov22) * 100)
    fund = pd.read_csv(p("data", "us_science_funding.csv"))
    g = lambda a, ms, fy: fund[(fund.agency == a) & (fund.measure == ms) & (fund.fy == fy)].value.iloc[0]
    D["nsf"] = {fy: (g("NSF", "appropriation", fy), g("NSF", "awards", fy)) for fy in (2024, 2025, 2026)}
    D.update(nsf_awards_24=g("NSF", "awards", 2024), nsf_awards_26=g("NSF", "awards", 2026),
             nsf_awards_drop=(1 - g("NSF", "awards", 2026) / g("NSF", "awards", 2024)) * 100,
             nsf_money_chg=(g("NSF", "appropriation", 2026) / g("NSF", "appropriation", 2024) - 1) * 100,
             nsf_money_26=g("NSF", "appropriation", 2026),
             nih_money_chg=(g("NIH", "appropriation", 2026) / g("NIH", "appropriation", 2025) - 1) * 100,
             nih_grants_chg=(g("NIH", "awards", 2025) / g("NIH", "awards", 2024) - 1) * 100)
    # Part 2
    R2 = json.load(open(p("owners", "data", "results_summary.json")))
    A = R2["H7_H10"]["A"]
    D["h7_by_class"] = A["by_class"]
    sens = pd.read_csv(p("owners", "data", "h7_sensitivity.csv"))
    sa = sens[sens.frame == "A"].set_index("variant").core_share
    cp = pd.read_csv(p("owners", "data", "complement_parents.csv")).set_index("ultimate")
    D.update(h7_company=A["company_share_of_stars"] * 100, h7_individual=A["by_class"]["individual"] * 100,
             h7_community=A["by_class"]["community"] * 100, h7_core_share=A["core_share_of_company_stars"] * 100,
             h7_ci_lo=A["org_bootstrap_95ci"][0] * 100, h7_ci_hi=A["org_bootstrap_95ci"][1] * 100,
             h7_jc_lo=sa["judgment calls against core"] * 100, h7_jc_hi=sa["judgment calls toward core"] * 100,
             msft_stars=cp.loc["Microsoft", "stars_frame_a"] / 1e6, goog_stars=cp.loc["Alphabet", "stars_frame_a"] / 1e6,
             h7_repos=2000)
    h8 = {r["measure"]: r for r in R2["H8"]}
    lv, cr = h8["latest value (disclosed)"], h8["capital raised, larger of disclosed and Form D"]
    H9 = R2["H9"]
    D.update(h8_rho=lv["spearman_rho"], h8_n=lv["n"], h8_rho_raised=cr["spearman_rho"], h8_n_raised=cr["n"],
             h9_n=H9["n_core_companies_frame_a"], h9_1b=H9["ever_1b"]["yes"], h9_1b_pct=H9["share_ever_1b_of_all"] * 100,
             h9_acq=H9["status"]["acquired"], h9_priced=H9["acquisitions_with_disclosed_price"],
             h9_shut=H9["status"]["shut_down"], h9_private=H9["status"]["private"], h9_listed=H9["status"]["listed"],
             h9_unknown=H9["status"]["unknown"])
    cf = pd.read_csv(p("owners", "data", "core_financials.csv"))
    D["hf_exit"] = cf.loc[cf.owner == "huggingface", "exit_value_usd"].iloc[0] / 1e9
    ot = cf[cf.entity.fillna("").str.contains("Opentrons")]
    D["opentrons_mark"] = ot.peak_value_usd.max() / 1e9      # the reported $1.8B mark is recorded as its peak
    # H8 scatter: the same company table and filter as owners_analysis.h8_h9
    cwd = os.getcwd()
    try:
        os.chdir(p("owners"))
        ns = {}
        exec(open("scripts/owners_analysis.py").read().split("if __name__")[0], ns)
        Co = ns["company_table"]()
    finally:
        os.chdir(cwd)
    Co = Co[Co.org_stars > 0]
    sc = Co.dropna(subset=["latest_value_usd"])[["entity", "owner", "org_stars", "latest_value_usd", "status"]]
    D["h8_points"] = sc.reset_index(drop=True)
    D["h8_check_n"] = len(sc)
    H10 = R2["H10_companies"]
    D.update(h10_topics=22, h10_n=H10["core_companies_in_frame_b"], h10_10m=H10["raised_10m_or_more"],
             h10_names=H10["names_raised_10m_or_more"])
    H11 = R2["H11"]
    np_ = pd.read_csv(p("owners", "data", "h11_nonprofits.csv"))
    np_ = np_[~np_.stale.astype(str).str.lower().eq("true") & ~np_.fiscal_host.astype(str).str.lower().eq("true")]
    D["h11_nonprofits"] = np_
    lf = np_.loc[np_.name == "The Linux Foundation", "latest_revenue"].iloc[0]
    D.update(h11_median=H11["form990_owners"]["median_latest_revenue"] / 1e6, h11_n=H11["form990_owners"]["n"],
             lf_rev=lf / 1e6, lf_share=lf / H11["form990_owners"]["sum_latest_revenue"] * 100,
             h11_sum=H11["form990_owners"]["sum_latest_revenue"] / 1e6,
             oc_median=H11["open_collective"]["community_median_yearly_budget"],
             oc_n=H11["open_collective"]["community_n"], h11_check_n=len(np_))
    # Part 3
    import csv
    import collections
    links = list(csv.DictReader(open(p("funders", "data", "investor_links.csv"))))
    inv = {r["investor"]: r for r in csv.DictReader(open(p("funders", "data", "investors.csv")))}
    cnt = collections.Counter(l["investor"] for l in links if l["universe"] in ("U1", "U2", "U3"))
    FN = json.load(open(p("funders", "data", "funders_numbers.json")))
    D["fund_top"] = [(n, c, inv.get(n, {}).get("type", "unclassified")) for n, c in cnt.most_common(12)]
    D.update(fund_ventures=FN["U1-U3"]["ventures"], fund_with=FN["U1-U3"]["with_funding"], fund_funders=len(cnt),
             fund_once=sum(1 for v in cnt.values() if v == 1), yc=cnt["Y Combinator"], accel=cnt["Accel"],
             a16z=cnt["Andreessen Horowitz"], sequoia=cnt["Sequoia Capital"], oss_capital=cnt["OSS Capital"],
             ocv=cnt["Open Core Ventures"])
    # Part 4
    R4 = json.load(open(p("closed_vs_open_data", "data", "results_summary.json")))
    lk = pd.read_csv(p("closed_vs_open_data", "data", "h12_likes_by_class.csv")).set_index("cls")
    nv = [r for r in R4["H12"]["top_complement"] if r["owner"] == "nvidia"][0]
    D.update(h12_core_share=R4["H12"]["core_share_of_company_likes"] * 100, h12_n_sellers=lk.loc["core", "owners"],
             nvidia_likes=nv["likes"], sellers_likes=lk.loc["core", "likes"],
             nvidia_share_all=nv["likes"] / lk.likes.sum() * 100)
    D["h12_company_likes"] = (lk.loc["core", "likes"], lk.loc["complement", "likes"])
    H13 = R4["H13"]
    per = H13["exploratory_industry_open_only_by_period"]
    D.update(h13_open_only=H13["a_open_only_n"], h13_stated=H13["n_stated"], h13_industry=H13["b_industry_n"],
             h13_noweights=round(H13["c_no_open_weights_share_of_industry_open_only"] * H13["c_n_with_known_accessibility"]),
             h13_pre_n=per["2016-22"]["n"], h13_pre_unres=per["2016-22"]["unrestricted"],
             h13_post_n=per["2023-26"]["n"], h13_post_unres=per["2023-26"]["unrestricted"])
    gp = pd.read_csv(p("closed_vs_open_data", "data", "h14_by_group_period.csv"))
    sg = pd.read_csv(p("closed_vs_open_data", "data", "h14_by_subgroup_period.csv"))
    D["h14_groups"] = gp
    D["h14_sub"] = sg
    H14 = R4["H14"]
    pre = sg[sg.group_label == "Preprint servers"].set_index("period")
    D.update(h14_open_now=H14["open_share_now"] * 100, h14_open_n=H14["open_n_now"],
             h14_open_2023=gp[(gp.group == "open") & (gp.period == "2023-06")].share.iloc[0] * 100,
             h14_paired_chg=H14["open_change_since_2023_06"] * 100,
             h14_pre_2023=pre.loc["2023-06", "blocking"], h14_pre_now=pre.loc["live", "blocking"],
             h14_pre_n=pre.loc["live", "hosts"], h14_closed_now=H14["closed_share_now"] * 100)
    H15 = R4["H15"]
    D["h15_picked"] = [(r["licensor"], r["share"]) for r in H15["picked"]]
    D.update(h15_median=H15["median_share"] * 100, h15_group=H15["sensitivity_group_revenue_for_divisions_median"] * 100,
             h15_n=H15["n_licensors_with_share"])
    H16 = R4["H16"]
    cap = H16["capital_by_class_usd"]
    tot = sum(cap.values())
    iso = [r for r in H16["top3"] if r["company"] == "Isomorphic Labs"][0]["capital"]
    D.update(h16_total=tot / 1e9, h16_n=H16["n_companies"], h16_closed_pct=H16["closed_share_of_capital"] * 100,
             h16_unclear_pct=H16["unclear_share_of_capital"] * 100, h16_iso_pct=iso / tot * 100,
             h16_closed_b=cap["closed"] / 1e9, h16_partial_b=cap["partial"] / 1e9, h16_unclear_b=cap["unclear"] / 1e9,
             h16_iso_b=iso / 1e9)
    D["h16_counts"] = H16["counts"]
    H17 = R4["H17"]
    D.update(h17_median=H17["open_median_budget_usd"] / 1e6, h17_total=H17["open_total_usd"] / 1e6,
             h17_share=H17["open_total_over_closed_total"] * 100, h17_n=H17["open_n_with_budget"],
             h17_closed_n=H17["closed_n_with_revenue"], h17_closed_total=H17["closed_total_revenue_usd"] / 1e9)
    bud = pd.read_csv(p("closed_vs_open_data", "data", "h_budgets.csv"))
    D["h17_budgets"] = bud.dropna(subset=["budget_usd"])
    return D


FMT = {  # how each EXPECT key is written
    "h1_med_open": "{:.2f}", "h1_med_closed": "{:.2f}", "h1_p_lo": "{:.2f}", "h1_p_hi": "{:.2f}",
    "h1_gap_pts": "{:.1f}", "h1_ratio": "{:.2f}", "h1_ratio_lo": "{:.2f}", "h1_ratio_hi": "{:.1f}",
    "so_drop_pct": "{:.0f}", "so_nov22": "{:,.0f}", "so_oct26": "{:,.0f}", "nsf_awards_24": "{:,.0f}",
    "nsf_awards_26": "{:,.0f}", "nsf_awards_drop": "{:.0f}", "nsf_money_chg": "{:.1f}", "nsf_money_26": "{:.2f}",
    "nih_money_chg": "{:+.1f}", "nih_grants_chg": "{:.1f}",
    "h7_company": "{:.0f}", "h7_individual": "{:.0f}", "h7_community": "{:.0f}", "h7_core_share": "{:.1f}",
    "h7_ci_lo": "{:.0f}", "h7_ci_hi": "{:.0f}", "h7_jc_lo": "{:.0f}", "h7_jc_hi": "{:.0f}", "msft_stars": "{:.2f}",
    "goog_stars": "{:.2f}", "h7_repos": "{:,.0f}", "h8_rho": "{:.2f}", "h8_rho_raised": "{:.2f}",
    "h9_1b_pct": "{:.0f}", "hf_exit": "{:.1f}", "opentrons_mark": "{:.1f}", "h11_median": "{:.2f}",
    "lf_rev": "{:.0f}", "lf_share": "{:.0f}", "h11_sum": "{:.0f}", "oc_median": "{:,.0f}",
    "fund_funders": "{:,.0f}", "fund_once": "{:,.0f}", "h12_core_share": "{:.1f}", "nvidia_likes": "{:,.0f}",
    "sellers_likes": "{:,.0f}", "nvidia_share_all": "{:.1f}", "h14_open_now": "{:.0f}", "h14_open_2023": "{:.0f}",
    "h14_paired_chg": "{:.1f}", "h14_closed_now": "{:.0f}", "h15_median": "{:.1f}", "h15_group": "{:.1f}",
    "h16_total": "{:.1f}", "h16_closed_pct": "{:.0f}", "h16_unclear_pct": "{:.0f}", "h16_iso_pct": "{:.0f}",
    "h16_closed_b": "{:.1f}", "h16_partial_b": "{:.1f}", "h16_unclear_b": "{:.1f}", "h16_iso_b": "{:.1f}",
    "h17_median": "{:.1f}", "h17_total": "{:.0f}", "h17_share": "{:.1f}", "h17_closed_total": "{:.1f}",
}


def facts(D=None, quiet=False):
    D = D or load_data()
    bad = []
    for k, want in EXPECT.items():
        v = D[k]
        got = FMT.get(k, "{}").format(v.item() if hasattr(v, "item") else v)
        if got != want:
            bad.append((k, want, got))
        elif not quiet:
            print(f"ok   {k:18s} {want}")
    for k, want in (("h8_check_n", D["h8_n"]), ("h11_check_n", D["h11_n"])):
        if D[k] != want:
            bad.append((k, want, D[k]))
    # every number in the narration has to be in EXPECT or PROSE
    known = set(EXPECT.values()) | set(PROSE) | {v.lstrip("+-") for v in EXPECT.values()}
    for scene, lid, text, _ in NARRATION:
        for tok in re.findall(r"(?<![A-Za-z\d])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?: million)?|(?<![A-Za-z\d,])\d+(?:\.\d+)?(?: million)?", text):
            t = tok.replace(" million", "")
            if tok in known or t in known:
                continue
            bad.append((lid, "number not in EXPECT or PROSE", tok))
    if bad:
        for b in bad:
            print("MISMATCH", *b)
        raise SystemExit(f"{len(bad)} mismatches")
    if not quiet:
        print(f"all {len(EXPECT)} numbers match the data; narration numbers covered")
    return D


# ----------------------------------------------------------------------------------------------------------------
# Drawing
# ----------------------------------------------------------------------------------------------------------------
def setup_mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib as mpl
    from matplotlib import font_manager
    fam = "DejaVu Sans"
    for f in font_manager.findSystemFonts():
        if os.path.basename(f).startswith("Inter-") and f.endswith((".otf", ".ttf")):
            font_manager.fontManager.addfont(f)
            fam = "Inter"
    mpl.rcParams.update({
        "font.family": fam, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1.0,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "font.size": 16,
        "xtick.labelsize": 15, "ytick.labelsize": 15, "axes.labelsize": 16, "legend.frameon": False,
        "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 6,
        "text.parse_math": False, "axes.unicode_minus": True})


def mn(x, fmt="{:.1f}", sign=False):
    """A number with a true minus sign (and a plus sign if asked)."""
    s = (("{:+" + fmt[2:]) if sign else fmt).format(x)
    return s.replace("-", "−")


def text_w(fig, s, size, weight="normal"):
    """Width of a string in figure fraction, measured with the renderer."""
    t = fig.text(0, 0, s, fontsize=size, weight=weight, alpha=0)
    w = t.get_window_extent(renderer=fig.canvas.get_renderer()).width / fig.bbox.width
    t.remove()
    return w


def swatch_row(fig, items, x, y, size, alpha, kind="square", gap=0.028, weight="normal", color=INK2):
    """A legend row: (label, colour) pairs placed by measured width."""
    import matplotlib.patches as mp
    if alpha <= 0.001:
        return
    for lab, col in items:
        if kind == "square":
            fig.patches.append(mp.Rectangle((x, y - 0.009), 0.0105, 0.0186, transform=fig.transFigure, fc=col,
                                            ec="none", alpha=alpha))
        else:
            fig.add_artist(mp.Circle((x + 0.0055, y), 0.0062, transform=fig.transFigure, fc=col, ec="none",
                                     alpha=alpha))
        fig_text(fig, x + 0.016, y, lab, size, color, weight, alpha, va="center")
        x += 0.016 + text_w(fig, lab, size, weight) + gap


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Cue:
    """Times within a scene: line starts/durations, and positions of words in a line."""

    def __init__(self, t, dur, lines):
        self.t, self.dur, self.lines = t, dur, lines   # lines: id -> (start, seconds, text)

    def start(self, lid):
        return self.lines[lid][0]

    def word(self, lid, needle, occ=0):
        s, d, text = self.lines[lid]
        i = -1
        for _ in range(occ + 1):
            i = text.find(needle, i + 1)
        if i < 0:
            raise KeyError(f"{needle!r} not in {lid}")
        return s + d * i / max(len(text), 1)

    def p(self, t0, d=0.7):
        return ease((self.t - t0) / d) if d > 0 else float(self.t >= t0)

    def pw(self, lid, needle, d=0.7, off=0.0, occ=0):
        return self.p(self.word(lid, needle, occ) + off, d)

    def pl(self, lid, d=0.7, off=0.0):
        return self.p(self.start(lid) + off, d)


def fig_text(fig, x, y, s, size=16, color=INK, weight="normal", alpha=1.0, ha="left", va="baseline", **kw):
    if alpha <= 0.001:
        return None
    return fig.text(x, y, s, fontsize=size, color=color, weight=weight, alpha=min(alpha, 1.0), ha=ha, va=va, **kw)


def chrome(fig, kicker, title, source, C, sub=None):
    a = C.p(0.0, 0.5)
    fig_text(fig, 0.045, 0.918, kicker.upper(), 15, INK2, "semibold", a)
    fig_text(fig, 0.045, 0.862, title, 30, INK, "bold", a)
    if sub:
        fig_text(fig, 0.045, 0.822, sub, 17, INK2, alpha=a)
    if source:
        fig_text(fig, 0.045, 0.032, source, 12.5, MUTED, alpha=a)
    fig_text(fig, 0.955, 0.918, "BYU Vertical Cloud Lab · issue #380, round 2", 13.5, MUTED, alpha=a, ha="right")


def rbox(fig, x, y, w, h, fc=CARD, ec="none", alpha=1.0, r=0.006, lw=0, zorder=0):
    from matplotlib.patches import FancyBboxPatch
    if alpha <= 0.001:
        return
    b = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", transform=fig.transFigure,
                       fc=fc, ec=ec, lw=lw, alpha=alpha, mutation_aspect=W_IN / H_IN, zorder=zorder)
    fig.patches.append(b)


def wrap(s, n):
    return "\n".join(textwrap.wrap(s, n))


def money(v):
    for k, s in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k")):
        if v >= k:
            x = v / k
            return f"${x:.0f}{s}" if x >= 10 else f"${x:.1f}{s}".replace(".0" + s, s)
    return f"${v:.0f}"


def swarm(xs, dx, dy):
    """1-D beeswarm: y offsets (in units of dy) so markers of width dx (x units) and height dy don't overlap."""
    order = np.argsort(xs)
    placed, ys = [], np.zeros(len(xs))
    for i in order:
        k = 0
        while True:
            cands = [0.0] if k == 0 else [k * dy, -k * dy]
            hit = None
            for c in cands:
                if all(((xs[i] - xj) / dx) ** 2 + ((c - yj) / dy) ** 2 >= 1.0 for xj, yj in placed):
                    hit = c
                    break
            if hit is not None:
                break
            k += 1
        ys[i] = hit
        placed.append((xs[i], hit))
    return ys


# ----------------------------------------------------------------------------------------------------------------
# Scenes. Each draws one frame at scene time C.t.
# ----------------------------------------------------------------------------------------------------------------
def s_title(fig, D, C):
    a = C.p(0.1, 0.8)
    fig_text(fig, 0.07, 0.80, "ISSUE #380, ROUND 2 · THE INVESTOR'S VIEW", 16, INK2, "semibold", a)
    fig_text(fig, 0.07, 0.715, "Open science, from an investor's chair", 54, INK, "bold", a)
    fig_text(fig, 0.07, 0.655, "What someone who pays for open science and open source gets back, and what could "
             "go wrong", 22, INK2, alpha=a)
    parts = [("Part 1", "Stock market, AI, budgets", "6 tests", "39 stock-market listings, US science\nmoney, and what AI changed"),
             ("Part 2", "Who owns popular open source", "5 tests", "2,930 owners of GitHub's most popular\nprojects, and their money"),
             ("Part 3", "Who funds open-source ventures", "A list", "1,955 funders, each linked\nto a page that names it"),
             ("Part 4", "Closed data vs. open data", "6 tests", "Datasets, science models, AI bots,\nlicensing, investment, budgets")]
    t2 = C.start("t2")
    cols = [BLUE, ORANGE, AQUA, GREEN]
    for i, (k, name, tests, desc) in enumerate(parts):
        b = C.p(t2 + 0.35 * i, 0.6)
        x = 0.07 + i * 0.218
        rbox(fig, x, 0.33, 0.2, 0.23, alpha=b)
        if b > 0.001:
            fig.add_artist(__import__("matplotlib").patches.Rectangle((x, 0.548), 0.2, 0.012, transform=fig.transFigure,
                                                                     fc=cols[i], ec="none", alpha=b))
        fig_text(fig, x + 0.014, 0.505, k.upper() + "  ·  " + tests, 14, INK2, "semibold", b)
        fig_text(fig, x + 0.014, 0.455, name, 17, INK, "bold", b)
        fig_text(fig, x + 0.014, 0.395, desc, 15, INK2, alpha=b, va="center", linespacing=1.35)
    b = C.pw("t2", "Edison", 0.6)
    fig_text(fig, 0.07, 0.275, "17 tests written down before any data was collected · Edison Scientific's AI agents "
             "re-checked samples independently and reviewed the drafts", 16, INK2, alpha=b)
    c = C.pl("t3", 0.7)
    if c > 0.001:
        rbox(fig, 0.07, 0.075, 0.866, 0.155, fc="#eaf2fc", alpha=c)
        fig_text(fig, 0.088, 0.198, "THE SHORT ANSWER", 14, INK2, "semibold", c)
        fig_text(fig, 0.088, 0.176, "Being open is neither a reason to invest nor a reason to stay away. What matters is "
                 "what the company sells,\nwhether it can keep some of the value it creates, the price paid to get in, "
                 "and how much money it needs.", 18.5, INK, alpha=c, va="top", linespacing=1.45)


def s_listings(fig, D, C):
    chrome(fig, "Part 1 · The stock market", "Open-source companies did worse after listing, but the evidence is weak",
           "Offer prices checked against filings and press releases; Yahoo prices to 2026-11-24. "
           "data/h1_pme_by_company.csv, h1_pme.csv, h1_permutation.csv, h1_vintage.csv", C)
    pme = D["pme"].copy()
    ax = fig.add_axes([0.20, 0.22, 0.47, 0.52])
    ax.set_xscale("log")
    ax.set_xlim(0.02, 15)
    ax.set_ylim(-0.78, 1.75)
    ax.set_yticks([1, 0], [f"Open-source origin\n({D['h1_n_open']} listings)", f"Closed peers\n({D['h1_n_closed']} listings)"],
                  fontsize=16, color=INK)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ticks = [0.03, 0.1, 0.3, 1, 3, 10]
    ax.set_xticks(ticks, ["0.03", "0.1", "0.3", "1", "3", "10"])
    ax.set_xlabel("What $1 invested at listing became, relative to $1 in a Nasdaq-100 index fund (log scale)",
                  fontsize=15, labelpad=10)
    ax.axvline(1, color=MUTED, lw=1.2, zorder=1)
    ax.text(1.05, 1.68, "same as the index fund", fontsize=13.5, color=INK2, va="top")
    lx = np.log10(pme.pme_qqq.values)
    rows = np.where(pme.cohort == "open_source", 1.0, 0.0)
    offs = np.zeros(len(pme))
    for r in (0.0, 1.0):
        m = rows == r
        offs[m] = swarm(lx[m], 0.068, 0.15)
    pme["y"] = rows + offs
    order = np.argsort(pme.year.values + 0.001 * np.arange(len(pme)), kind="stable")
    s1, e1 = C.start("a1") + 0.3, C.word("a1", "A dollar")
    n = len(pme)
    peak = C.pw("a2", "half of them", 0.5)
    for j, i in enumerate(order):
        tj = s1 + (e1 - s1) * j / n
        pop = C.p(tj, 0.35)
        if pop <= 0:
            continue
        r = pme.iloc[i]
        col = BLUE if r.cohort == "open_source" else ORANGE
        ax.scatter([r.pme_qqq], [r.y], s=170 * pop, color=col, edgecolor=SURFACE, linewidth=2, zorder=3)
        if peak > 0 and r.cohort == "open_source" and r.year in (2021, 2022):
            ax.scatter([r.pme_qqq], [r.y], s=470, facecolor="none", edgecolor=INK, linewidth=1.6 * peak, zorder=4,
                       alpha=peak)
    pm_o, pm_c = C.pw("a1", "0.52", 0.6), C.pw("a1", "0.84", 0.6)
    for val, yy, pr in ((D["h1_med_open"], 1, pm_o), (D["h1_med_closed"], 0, pm_c)):
        if pr > 0:
            ax.plot([val, val], [yy - 0.42, yy + 0.42], color=INK, lw=3, alpha=pr, zorder=5, solid_capstyle="round")
            ax.text(val, yy + 0.47, f"median {val:.2f}", ha="center", va="bottom", fontsize=16, weight="semibold",
                    alpha=pr, zorder=6)
    lab = C.pw("a1", "For 25", 0.6)
    if lab > 0:
        for name, dy in (("MongoDB", 0.24), ("MariaDB", 0.24), ("Palantir", 0.24), ("Domo", -0.26)):
            r = pme[pme.company == name].iloc[0]
            ax.annotate(name, (r.pme_qqq, r.y), xytext=(0, 26 if dy > 0 else -30), textcoords="offset points",
                        ha="center", fontsize=13, color=INK2, alpha=lab,
                        arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, alpha=lab))
    # right column: what the tests say
    items = [("a2", "every measure", f"Yearly return, open minus closed:\n{mn(D['h1_gap_pts'])} points (median)"),
             ("a2", "half of them", f"{D['h1_peak_open']} of {D['h1_n_open']} open-source listings came\nat the 2021–22 "
                                    "market peak"),
             ("a2", "could be chance", "The gap could be chance, and it\ndoesn't show that openness caused it"),
             ("a2", "no sign", "No sign of a reward for being open;\nno proof of a penalty")]
    y = 0.70
    for k, (lid, needle, s) in enumerate(items):
        pr = C.pw(lid, needle, 0.5)
        bold = k == len(items) - 1
        fig_text(fig, 0.715, y, s, 16.5 if not bold else 18, INK if bold else INK2, "bold" if bold else "normal", pr,
                 va="top", linespacing=1.35)
        y -= 0.095 if "\n" not in s else 0.12
    lg = C.pl("a1", 0.6)
    if lg > 0:
        for i, (lab_, col) in enumerate((("Open-source origin", BLUE), ("Closed", ORANGE))):
            fig.add_artist(__import__("matplotlib").lines.Line2D([0.715 + i * 0.13], [0.775], marker="o", ms=12,
                                                                  color=col, transform=fig.transFigure, alpha=lg,
                                                                  mec=SURFACE))
            fig_text(fig, 0.725 + i * 0.13, 0.775, lab_, 15, INK2, alpha=lg, va="center")


def s_shocks(fig, D, C):
    import pandas as pd
    chrome(fig, "Part 1 · Two changes since 2022", "AI answers the questions; science money held, but awards fell",
           "Stack Exchange API, new questions per month; NSF budget documents, Grant Witness award counts; "
           "data/stackoverflow_monthly_questions.csv, us_science_funding.csv", C)
    so = D["so"]
    x = pd.to_datetime(so.month + "-01")
    ax = fig.add_axes([0.07, 0.22, 0.42, 0.50])
    ax.set_xlim(pd.Timestamp("2017-10-01"), pd.Timestamp("2027-03-01"))
    ax.set_ylim(0, 190)
    ax.set_yticks([0, 50, 100, 150], ["0", "50k", "100k", "150k"])
    ax.grid(axis="x", visible=False)
    ax.set_title("New questions on Stack Overflow, per month", loc="left", fontsize=18, weight="semibold", pad=14)
    s0, e0 = C.start("b1") + 0.2, C.word("b1", "Tailwind")
    pr = (C.t - s0) / max(e0 - s0, 0.1)
    k = int(np.clip(pr, 0, 1) * (len(so) - 1)) + 1 if pr > 0 else 0
    if k > 1:
        ax.plot(x[:k], so.questions.values[:k] / 1000, color=BLUE, lw=2.6, solid_capstyle="round")
        ax.scatter([x[k - 1]], [so.questions.values[k - 1] / 1000], s=70, color=BLUE, edgecolor=SURFACE, lw=2, zorder=4)
    mk = C.pw("b1", "November", 0.5, off=-0.6)
    if mk > 0:
        xn = pd.Timestamp("2022-11-01")
        ax.axvline(xn, color=MUTED, lw=1.2, alpha=mk)
        ax.text(xn + pd.Timedelta(days=40), 182, "ChatGPT released,\nNov 2022", fontsize=13.5, color=INK2, va="top",
                alpha=mk)
    en = C.pw("b1", "October", 0.5)
    if en > 0:
        ax.annotate(f"{D['so_oct26']:,} in Oct 2026\n−{D['so_drop_pct']:.0f}% from Nov 2022", (x.iloc[-1], 0.9),
                    xytext=(-40, 150), textcoords="offset points", ha="right", fontsize=15, weight="semibold",
                    alpha=en, arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, alpha=en))
    tw = C.pw("b1", "Tailwind", 0.5)
    fig_text(fig, 0.07, 0.115, "Tailwind CSS, January 2026: usage at a record, docs traffic −40%, revenue −80%",
             15, INK2, alpha=tw)
    # NSF index panel
    bx = fig.add_axes([0.59, 0.22, 0.33, 0.50])
    yrs = [2024, 2025, 2026]
    money = [D["nsf"][y][0] / D["nsf"][2024][0] * 100 for y in yrs]
    awards = [D["nsf"][y][1] / D["nsf"][2024][1] * 100 for y in yrs]
    bx.set_xlim(2023.8, 2026.25)
    bx.set_ylim(40, 110)
    bx.set_xticks(yrs, ["2024", "2025", "2026"])
    bx.grid(axis="x", visible=False)
    bx.set_title("NSF by fiscal year, 2024 = 100", loc="left", fontsize=18, weight="semibold", pad=14)
    s1 = C.start("b2") + 0.3
    for vals, col, lab, needle in ((money, BLUE, f"Budget ${D['nsf_money_26']:.2f}B ({mn(D['nsf_money_chg'])}%)", "flat"),
                                   (awards, ORANGE, f"Awards {int(D['nsf_awards_26']):,} (−{D['nsf_awards_drop']:.0f}%)",
                                    "6,218")):
        t0 = C.word("b2", needle) - 1.2 if needle != "flat" else s1
        q = C.p(t0, 1.4)
        if q <= 0:
            continue
        xs = np.array(yrs, float)
        n = 1 + q * (len(xs) - 1)
        i = int(np.floor(n))
        px = list(xs[:i]) + ([xs[i - 1] + (n - i) * (xs[min(i, 2)] - xs[i - 1])] if i < len(xs) else [])
        py = list(vals[:i]) + ([vals[i - 1] + (n - i) * (vals[min(i, 2)] - vals[i - 1])] if i < len(xs) else [])
        bx.plot(px, py, color=col, lw=2.6, solid_capstyle="round", zorder=3)
        bx.scatter(px[-1:], py[-1:], s=80, color=col, edgecolor=SURFACE, lw=2, zorder=4)
        if q >= 0.999:
            bx.text(2026.0, vals[-1] + (5 if col == BLUE else -8), lab, ha="right", fontsize=15, weight="semibold",
                    va="bottom" if col == BLUE else "top")
    nih = C.pw("b2", "Selling", 0.5)
    fig_text(fig, 0.59, 0.115, f"NIH: budget {mn(D['nih_money_chg'], sign=True)}% in 2026; new and renewed grants "
             f"{mn(D['nih_grants_chg'])}% in 2025", 15, INK2, alpha=nih)


def s_stars(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "Part 2 · Who owns popular open source",
           "Most company-held stars sit with companies that sell the project",
           "GitHub search 2026-11-25, the 2,000 most-starred repositories (software only, by the pre-registered rule); "
           "owners/data/results_summary.json, h7_sensitivity.csv, complement_parents.csv", C)
    bc = D["h7_by_class"]
    segs = [("Company that sells it", bc["core"], BLUE), ("Company that gives it away", bc["complement"], ORANGE),
            ("Nonprofit", bc["nonprofit"], AQUA), ("University or government", bc["academic"] + bc["government"], YELLOW),
            ("Community project", bc["community"], MAGENTA), ("Personal account", bc["individual"], GREEN)]
    X0, WID = 0.07, 0.86
    yb, hb = 0.585, 0.085
    fig_text(fig, X0, 0.745, "Share of all stars, by owner", 18, INK, "semibold", C.pl("c1", 0.5))
    swatch_row(fig, [(name, col) for name, v, col in segs], X0, 0.70, 14.5, C.pl("c1", 0.5))
    left = 0.0
    t0 = C.start("c1") + 0.4
    for k, (name, v, col) in enumerate(segs):
        q = C.p(t0 + 0.45 * k, 0.6)
        if q > 0:
            w = v * q
            fig.patches.append(mp.Rectangle((X0 + left * WID, yb), max(w * WID - 0.002, 0), hb, transform=fig.transFigure,
                                            fc=col, ec="none"))
            if v >= 0.05 and q > 0.9:
                fig_text(fig, X0 + (left + v / 2) * WID, yb + hb / 2, f"{v * 100:.0f}%", 17,
                         INK if col in (YELLOW, AQUA, MAGENTA) else "white", "semibold", va="center", ha="center")
        left += v
    # zoom into companies
    z = C.pl("c2", 0.8)
    comp = bc["core"] + bc["complement"]
    yb2 = 0.33
    if z > 0:
        poly = mp.Polygon([(X0, yb), (X0 + comp * WID, yb), (X0 + WID, yb2 + hb), (X0, yb2 + hb)],
                          closed=True, transform=fig.transFigure, fc="#e9eef6", ec="none", alpha=0.9 * z)
        fig.patches.append(poly)
        fig_text(fig, X0 + 0.005, yb - 0.04, f"Stars held by companies ({D['h7_company']:.0f}% of all)", 16,
                 INK, "semibold", z)
    q1, q2 = C.pw("c2", "59.5", 0.7, off=-0.4), C.pw("c2", "The rest", 0.7)
    share = D["h7_core_share"] / 100
    if q1 > 0:
        fig.patches.append(mp.Rectangle((X0, yb2), share * WID * q1 - 0.002, hb, transform=fig.transFigure, fc=BLUE,
                                        ec="none"))
        if q1 > 0.9:
            fig_text(fig, X0 + 0.015, yb2 + hb / 2, f"{D['h7_core_share']:.1f}%  sell the project in another form",
                     19, "white", "bold", va="center")
    if q2 > 0:
        w2 = (1 - share) * WID * q2
        fig.patches.append(mp.Rectangle((X0 + share * WID, yb2), w2, hb, transform=fig.transFigure, fc=ORANGE,
                                        ec="none"))
        if q2 > 0.9:
            fig_text(fig, X0 + share * WID + 0.015, yb2 + hb / 2, f"{(1 - share) * 100:.1f}%  give it away", 19,
                     "white", "bold", va="center")
    ms = C.pw("c2", "Microsoft", 0.6)
    fig_text(fig, X0 + share * WID + 0.015, yb2 - 0.04,
             f"Largest: Microsoft {D['msft_stars']:.2f}M stars, Alphabet {D['goog_stars']:.2f}M", 15, INK2, alpha=ms)
    jc = C.pl("c3", 0.7)
    if jc > 0:
        yy = yb2 + hb + 0.035
        xa, xb = X0 + D["h7_jc_lo"] / 100 * WID, X0 + D["h7_jc_hi"] / 100 * WID
        ca, cb = X0 + D["h7_ci_lo"] / 100 * WID, X0 + D["h7_ci_hi"] / 100 * WID
        L = __import__("matplotlib").lines.Line2D
        fig.add_artist(L([xa, xb], [yy, yy], transform=fig.transFigure, color=INK, lw=2, alpha=jc))
        for xx in (xa, xb):
            fig.add_artist(L([xx, xx], [yy - 0.012, yy + 0.012], transform=fig.transFigure, color=INK, lw=2, alpha=jc))
        fig.add_artist(L([ca, cb], [yy, yy], transform=fig.transFigure, color=INK, lw=6, alpha=jc,
                         solid_capstyle="butt"))
        fig_text(fig, xb + 0.008, yy, f"judgment calls: {D['h7_jc_lo']:.0f}–{D['h7_jc_hi']:.0f}%   ·   likely range "
                 f"{D['h7_ci_lo']:.0f}–{D['h7_ci_hi']:.0f}% (thick)", 14.5, INK2, alpha=jc, va="center")
    v = C.pw("c3", "weakened", 0.6)
    fig_text(fig, X0, 0.15, "Short answer: less than feared, but not firmly (the bar, set in advance, was 50%)", 19,
             INK, "bold", v)


def s_value(fig, D, C):
    chrome(fig, "Part 2 · What popularity is worth", "Stars don't price a company",
           "Companies that sell a top-2,000 project, every figure with a source URL; Edison re-researched 40 blind; "
           "owners/data/results_summary.json, core_financials.csv", C)
    P = D["h8_points"]
    ax = fig.add_axes([0.08, 0.20, 0.40, 0.52])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(2e3, 1.2e6)
    ax.set_ylim(5e6, 3e11)
    ax.set_xticks([1e4, 1e5, 1e6], ["10k", "100k", "1M"])
    ax.set_yticks([1e7, 1e8, 1e9, 1e10, 1e11], ["$10M", "$100M", "$1B", "$10B", "$100B"])
    ax.minorticks_off()
    ax.set_xlabel("GitHub stars on the company's repositories (log)", fontsize=15)
    ax.set_title("Stars against latest disclosed value", loc="left", fontsize=18, weight="semibold", pad=14)
    s0, e0 = C.start("d1") + 0.3, C.word("d1", "0.18") - 0.2
    order = np.argsort(P.org_stars.values)
    for j, i in enumerate(order):
        q = C.p(s0 + (e0 - s0) * j / len(P), 0.35)
        if q > 0:
            r = P.iloc[i]
            ax.scatter([r.org_stars], [r.latest_value_usd], s=120 * q, color=BLUE, edgecolor=SURFACE, lw=2, zorder=3,
                       alpha=0.95)
    rq = C.pw("d1", "0.18", 0.6)
    if rq > 0:
        ax.text(0.03, 0.97, f"Rank correlation {D['h8_rho']:.2f}  (1 would be a perfect match)\nStars vs. money "
                f"raised: {D['h8_rho_raised']:.2f}", transform=ax.transAxes, va="top", fontsize=16, weight="semibold",
                alpha=rq, linespacing=1.4)
        top = P.sort_values("latest_value_usd").tail(3)
        for _, r in top.iterrows():
            ax.annotate(str(r.entity).replace(" Inc.", ""), (r.org_stars, r.latest_value_usd), xytext=(9, 7),
                        textcoords="offset points", fontsize=13, color=INK2, alpha=rq, va="bottom")
    # outcomes
    bx = fig.add_axes([0.62, 0.17, 0.31, 0.33])
    cats = [("Private, operating", D["h9_private"]), ("Acquired", D["h9_acq"]), ("Shut down", D["h9_shut"]),
            ("Listed", D["h9_listed"]), ("Unclear", D["h9_unknown"])]
    bx.set_xlim(0, 330)
    bx.set_ylim(-0.6, len(cats) - 0.4)
    bx.set_yticks(range(len(cats)), [c for c, _ in cats][::-1] if False else [c for c, _ in cats], fontsize=15.5,
                  color=INK)
    bx.invert_yaxis()
    bx.grid(axis="y", visible=False)
    bx.spines["left"].set_visible(False)
    bx.set_xticks([0, 100, 200, 300])
    bx.set_title(f"What became of the {D['h9_n']} companies", loc="left", fontsize=18, weight="semibold", pad=14)
    t0 = C.start("d2") + 0.4
    for k, (c, v) in enumerate(cats):
        q = C.p(t0 + 0.25 * k, 0.6)
        if q > 0:
            bx.barh(k, v * q, height=0.6, color=BLUE, edgecolor="none")
            if q > 0.95:
                bx.text(v + 4, k, f"{v}", va="center", fontsize=15.5, weight="semibold")
    b1 = C.pw("d2", "37", 0.6)
    fig_text(fig, 0.62, 0.715, f"{D['h9_1b']} of {D['h9_n']} ({D['h9_1b_pct']:.0f}%) were ever valued at "
             f"$1B or more", 17, INK, "bold", b1)
    b2 = C.pw("d2", "only 8", 0.6)
    fig_text(fig, 0.62, 0.685, f"{D['h9_priced']} of {D['h9_acq']} acquisitions had a disclosed or reported price;\n"
             f"largest: NVIDIA–Hugging Face, ${D['hf_exit']:.1f}B (under antitrust review)", 15, INK2, alpha=b2, va="top",
             linespacing=1.35)
    b3 = C.pw("d2", "probably", 0.6)
    fig_text(fig, 0.62, 0.085, "Shutdowns are probably undercounted; the $1B count is a floor", 15, INK2, alpha=b3)


def s_science(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "Part 2 · Science, and the shared projects",
           "Little private money for science; small budgets for shared projects",
           "Top 100 repos in each of 22 science topics; Form 990s via ProPublica; Open Collective. "
           "owners/data/results_summary.json, h11_nonprofits.csv", C)
    fig_text(fig, 0.07, 0.725, f"Companies selling a science-topic project: {D['h10_10m']} of {D['h10_n']} raised "
             "$10M or more", 18, INK, "semibold", C.pl("e1", 0.5))
    names = D["h10_names"]
    s0 = C.start("e1") + 0.5
    cols, sz, gx, gy = 11, 0.024, 0.031, 0.055
    for i in range(D["h10_n"]):
        r, c = divmod(i, cols)
        q = C.p(s0 + 0.02 * i, 0.3)
        if q <= 0:
            continue
        filled = i < D["h10_10m"]
        fill_q = C.pw("e1", "8 of", 0.5)
        fc = BLUE if (filled and fill_q > 0.5) else "#dcdbd7"
        fig.patches.append(mp.FancyBboxPatch((0.07 + c * gx, 0.60 - r * gy), sz, sz * W_IN / H_IN,
                                             boxstyle="round,pad=0,rounding_size=0.003", transform=fig.transFigure,
                                             fc=fc, ec="none", alpha=q, mutation_aspect=W_IN / H_IN))
    nq = C.pw("e1", "10 million", 0.6)
    nm = [n.replace(" (Charmbracelet)", "").replace(", Inc.", "").replace(" Labworks", "") for n in names]
    fig_text(fig, 0.07, 0.315, "Raised $10M or more: " + ", ".join(nm[:4]) + ",\n" + ", ".join(nm[4:]), 15, INK2,
             alpha=nq, va="top", linespacing=1.35)
    oq = C.pw("e1", "Opentrons", 0.6)
    fig_text(fig, 0.07, 0.205, f"Opentrons: valued at a reported ${D['opentrons_mark']:.1f}B, before a lower round",
             16, INK, "semibold", oq)
    # nonprofits
    npf = D["h11_nonprofits"]
    ax = fig.add_axes([0.52, 0.30, 0.42, 0.34])
    ax.set_xscale("log")
    ax.set_xlim(1e3, 6e8)
    ax.set_ylim(-1, 1)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.minorticks_off()
    ax.set_xticks([1e4, 1e5, 1e6, 1e7, 1e8], ["$10k", "$100k", "$1M", "$10M", "$100M"])
    ax.set_xlabel("Latest yearly revenue (log scale)", fontsize=15)
    ax.set_title(f"The {D['h11_n']} US nonprofits that own popular repositories", loc="left", fontsize=18,
                 weight="semibold", pad=34)
    zero = npf[npf.latest_revenue <= 0]
    npf = npf[npf.latest_revenue > 0]
    lx = np.log10(npf.latest_revenue.values)
    ys = swarm(lx, 0.11, 0.2)
    s1 = C.start("e2") + 0.3
    for j, i in enumerate(np.argsort(lx)):
        q = C.p(s1 + 0.08 * j, 0.35)
        if q > 0:
            ax.scatter([npf.latest_revenue.values[i]], [ys[i]], s=150 * q, color=AQUA, edgecolor=SURFACE, lw=2, zorder=3)
    mq = C.pw("e2", "2.45", 0.6)
    if mq > 0:
        ax.axvline(D["h11_median"] * 1e6, color=INK, lw=2.5, alpha=mq, ymin=0.1, ymax=0.9)
        ax.text(D["h11_median"] * 1e6, 0.93, f"median ${D['h11_median']:.2f}M", ha="center", fontsize=15.5,
                weight="semibold", alpha=mq)
    lq = C.pw("e2", "Linux Foundation", 0.6)
    if lq > 0:
        r = npf[npf.name == "The Linux Foundation"].iloc[0]
        ax.annotate(f"Linux Foundation ${D['lf_rev']:.0f}M,\n{D['lf_share']:.0f}% of the group's ${D['h11_sum']:.0f}M",
                    (r.latest_revenue, ys[npf.index.get_loc(r.name)]), xytext=(-10, -62), textcoords="offset points",
                    ha="right", fontsize=14, color=INK2, alpha=lq,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, alpha=lq))
        r = npf[npf.name == "Python Software Foundation"].iloc[0]
        ax.annotate("Python Software\nFoundation $4.1M", (r.latest_revenue, ys[npf.index.get_loc(r.name)]),
                    xytext=(50, 52), textcoords="offset points", ha="left", fontsize=13, color=INK2, alpha=lq,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, alpha=lq))
        if len(zero):
            ax.text(0.01, 0.97, f"Not shown on the log scale:\n{', '.join(zero.name.str.replace(' Corp', ''))}, $0 "
                    "in its latest year", transform=ax.transAxes, fontsize=12.5, color=MUTED, alpha=lq, va="top")
    oc = C.pw("e2", "Open Collective", 0.6)
    fig_text(fig, 0.52, 0.17, f"{D['oc_n']} community projects with money on Open Collective:\nmedian budget "
             f"${D['oc_median']:,.0f} a year", 17, INK, "semibold", oc, va="baseline", linespacing=1.35)


def s_funders(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "Part 3 · Who funds open-source-minded ventures", "A long, flat list, led by generalists",
           "Funders named in announcements, filings and company pages, one count per venture (641 ventures); "
           "funders/data/investor_links.csv, investors.csv, FUNDERS.md", C)
    TYPES = {"venture_firm": ("Venture firm", BLUE), "corporate_venture": ("Corporate", ORANGE),
             "company": ("Corporate", ORANGE), "accelerator": ("Accelerator", AQUA),
             "growth_pe_hedge": ("Growth or crossover", YELLOW)}
    top = D["fund_top"]
    rows = top + [None, ("OSS Capital", D["oss_capital"], "venture_firm"),
                  ("Open Core Ventures", D["ocv"], "accelerator")]
    ax = fig.add_axes([0.20, 0.13, 0.30, 0.62])
    ax.set_xlim(0, 75)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 20, 40, 60])
    labels = []
    t0 = C.start("f2") - 0.4
    hl = C.pw("f2", "OSS Capital", 0.6)
    for k, r in enumerate(rows):
        if r is None:
            labels.append("")
            continue
        name, c, typ = r
        lab, col = TYPES.get(typ, ("Other", MUTED))
        dedicated = k > len(top)
        q = C.p(t0 + 0.12 * k, 0.6) if not dedicated else hl
        labels.append(name.replace(" (incl. NVentures)", "").replace("Lightspeed Venture Partners", "Lightspeed")
                      .replace("New Enterprise Associates", "NEA"))
        if q > 0:
            ax.barh(k, c * q, height=0.62, color=col, edgecolor="none")
            if q > 0.95:
                ax.text(c + 0.8, k, str(c), va="center", fontsize=14.5, weight="semibold")
    ax.set_yticks(range(len(rows)), labels, fontsize=14.5, color=INK)
    if hl > 0:
        ax.text(0, len(top) + 0.25, "Funds dedicated to open source", fontsize=14, color=INK2, alpha=hl,
                transform=ax.transData, va="center", weight="semibold")
    lq = C.p(t0, 0.5)
    if lq > 0:
        seen = []
        for typ in ("venture_firm", "corporate_venture", "accelerator", "growth_pe_hedge"):
            seen.append(TYPES[typ])
        for i, (lab, col) in enumerate(seen):
            fig.patches.append(mp.Rectangle((0.20 + i * 0.085, 0.775), 0.01, 0.018, transform=fig.transFigure, fc=col,
                                            ec="none", alpha=lq))
            fig_text(fig, 0.214 + i * 0.085, 0.784, lab, 13.5, INK2, alpha=lq, va="center")
    fig_text(fig, 0.20, 0.083, "Ventures backed, of the 641", 14, INK2, alpha=C.p(t0, 0.5))
    # tiles
    tiles = [("f1", "641", f"{D['fund_ventures']:,}", "ventures researched by hand"),
             ("f1", "455", f"{D['fund_with']:,}", "disclosed outside funding"),
             ("f1", "1,654", f"{D['fund_funders']:,}", "named funders"),
             ("f1", "1,241", f"{D['fund_once']:,}", "of them backed only one")]
    for i, (lid, needle, val, lab) in enumerate(tiles):
        q = C.pw(lid, needle, 0.5)
        x = 0.585 + (i % 2) * 0.185
        y = 0.60 - (i // 2) * 0.155
        rbox(fig, x, y, 0.17, 0.13, alpha=q)
        fig_text(fig, x + 0.014, y + 0.065, val, 34, INK, "bold", q)
        fig_text(fig, x + 0.014, y + 0.025, lab, 14.5, INK2, alpha=q)
    dq = C.pl("f3", 0.6)
    if dq > 0:
        rbox(fig, 0.585, 0.085, 0.355, 0.27, fc="#eaf2fc", alpha=dq)
        fig_text(fig, 0.6, 0.322, "NEAREST MONEY FOR AN OPEN, AUTOMATED LAB", 13.5, INK2, "semibold", dq)
        items = [("NSF", "NSF Programmable Cloud Laboratories test bed:\n$380M across 20 awardees (+ up to $20M, Astera)"),
                 ("Sloan", "Sloan 2026 grants: an open liquid handler (Duke),\nopen-source autonomous chemistry"),
                 ("Tool Foundry", "Tool Foundry: $50,000 awards for low-cost science tools")]
        y = 0.29
        for k, (needle, s) in enumerate(items):
            q = C.pw("f3", needle, 0.5, off=-0.2)
            fig_text(fig, 0.6, y, s, 14.5, INK, alpha=q, va="top", linespacing=1.3)
            y -= 0.08 if "\n" in s else 0.045


def s_opendata(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "Part 4 · Closed data vs. open data", "Open data is given away to sell something else",
           "Hugging Face Hub, the 1,000 most-liked datasets on 2026-12-02; GitHub, the 2,000 most-starred repositories; "
           "closed_vs_open_data/data/h12_likes_by_class.csv, results_summary.json", C)
    g1 = C.pl("g1", 0.6)
    fig_text(fig, 0.07, 0.765, "Once released, data can't be sold again, and it is what AI models are made from",
             19, INK2, alpha=g1)
    X0, WID, hb = 0.07, 0.86, 0.085
    bars = [("Software · stars that companies hold on GitHub's 2,000 most-starred repositories", D["h7_core_share"] / 100,
             0.56, "sell the project", C.pw("g2", "For software", 0.8, off=-0.2)),
            ("Data · likes that companies hold on Hugging Face's 1,000 most-liked datasets", D["h12_core_share"] / 100,
             0.36, "sell data", C.pw("g2", "9.9", 0.8, off=-0.6))]
    for title, share, y, l1, q in bars:
        fig_text(fig, X0, y + hb + 0.025, title, 16.5, INK, "semibold", min(1, q * 3))
        if q <= 0:
            continue
        w1 = share * WID * q
        fig.patches.append(mp.Rectangle((X0, y), max(w1 - 0.002, 0), hb, transform=fig.transFigure, fc=BLUE, ec="none"))
        fig.patches.append(mp.Rectangle((X0 + share * WID, y), (1 - share) * WID * q, hb, transform=fig.transFigure,
                                        fc=ORANGE, ec="none"))
        if q > 0.9:
            if share > 0.2:
                fig_text(fig, X0 + 0.012, y + hb / 2, f"{share * 100:.1f}%  {l1}", 19, "white", "bold", va="center")
            else:
                fig_text(fig, X0 + 0.008, y + hb / 2, f"{share * 100:.1f}%", 19, "white", "bold", va="center")
                fig_text(fig, X0, y - 0.03, l1, 16, INK2, alpha=1, va="center")
            fig_text(fig, X0 + WID - 0.012, y + hb / 2, f"{(1 - share) * 100:.1f}%  give it away", 19, "white", "bold",
                     va="center", ha="right")
    nq = C.pw("g2", "NVIDIA", 0.6)
    if nq > 0:
        tot = max(D["nvidia_likes"], D["sellers_likes"])
        for k, (lab, v, col) in enumerate(((f"NVIDIA alone ({D['nvidia_share_all']:.1f}% of all likes)", D["nvidia_likes"], ORANGE),
                                           (f"All {D['h12_n_sellers']} data sellers together", D["sellers_likes"], BLUE))):
            y = 0.205 - k * 0.055
            fig_text(fig, X0, y + 0.018, lab, 15.5, INK, alpha=nq, va="center")
            w = 0.19 * v / tot * nq
            fig.patches.append(mp.Rectangle((X0 + 0.25, y + 0.004), w, 0.03, transform=fig.transFigure, fc=col,
                                            ec="none", alpha=nq))
            fig_text(fig, X0 + 0.25 + w + 0.008, y + 0.018, f"{v:,} likes", 15.5, INK, "semibold", nq, va="center")
    cq = C.pl("g3", 0.6)
    fig_text(fig, 0.64, 0.19, "Given away by companies whose chips,\nclouds or models it helps sell: NVIDIA,\nHugging "
             "Face, OpenAI, Google, Meta", 16, INK, alpha=cq, va="center", linespacing=1.35)


def s_models(fig, D, C):
    import pandas as pd
    import matplotlib.patches as mp
    chrome(fig, "Part 4 · Science models and AI bots",
           "Open data trains science models; some open sites now turn AI bots away",
           "Epoch AI's notable models (science domains); robots.txt of 107 science hosts, live and archived; "
           "closed_vs_open_data/data/d_epoch/h13_summary.json, h14_*.csv", C)
    q0 = C.pl("h1", 0.6)
    fig_text(fig, 0.07, 0.735, f"{D['h13_open_only']} of {D['h13_stated']} notable science models with stated "
             "training data\nused open data only", 18, INK, "semibold", q0, linespacing=1.3)
    fig_text(fig, 0.07, 0.672, "e.g. the Protein Data Bank, UniProt, ERA5", 15.5, INK2, alpha=q0)
    q1 = C.pw("h1", "31 of them", 0.6)
    fig_text(fig, 0.07, 0.605, f"{D['h13_industry']} of those came from companies. Did they release the model "
             "for anyone to use?", 16.5, INK, alpha=q1)
    rows = [("2016–22", D["h13_pre_n"], D["h13_pre_unres"], "10 of 17"), ("2023–26", D["h13_post_n"],
                                                                          D["h13_post_unres"], "1 of 14")]
    for k, (lab, n, u, needle) in enumerate(rows):
        y = 0.505 - k * 0.11
        q = C.pw("h1", needle, 0.6, off=-0.3)
        fig_text(fig, 0.07, y + 0.012, lab, 17, INK, "semibold", q, va="center")
        for i in range(n):
            qi = C.p(C.word("h1", needle) - 0.3 + 0.04 * i, 0.3)
            if qi <= 0:
                continue
            fc = BLUE if i < u else "#dcdbd7"
            fig.add_artist(mp.Circle((0.16 + i * 0.019, y + 0.012), 0.0075, transform=fig.transFigure, fc=fc,
                                     ec="none", alpha=qi))
        fig_text(fig, 0.16 + n * 0.019 + 0.005, y + 0.012, f"{u} of {n}", 17, INK, "bold", q, va="center")
    lq = C.pw("h1", "10 of 17", 0.5)
    if lq > 0:
        fig.add_artist(mp.Circle((0.077, 0.255), 0.0075, transform=fig.transFigure, fc=BLUE, ec="none", alpha=lq))
        fig_text(fig, 0.088, 0.255, "released for anyone to use", 14.5, INK2, alpha=lq, va="center")
        fig.add_artist(mp.Circle((0.077, 0.22), 0.0075, transform=fig.transFigure, fc="#dcdbd7", ec="none", alpha=lq))
        fig_text(fig, 0.088, 0.22, "restricted, online only, or not released", 14.5, INK2, alpha=lq, va="center")
    # crawler blocking lines
    gp, sg = D["h14_groups"], D["h14_sub"]
    per = ["2023-06", "2024-06", "2025-06", "live"]
    xs = np.arange(4)
    ax = fig.add_axes([0.56, 0.20, 0.30, 0.48])
    ax.set_xlim(-0.2, 3.9)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(xs, ["mid-2023", "mid-2024", "mid-2025", "Dec 2026"])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="x", visible=False)
    ax.set_title("Sites that tell an AI training bot to stay out", loc="left", fontsize=17.5,
                 weight="semibold", pad=14)
    series = [("Subscription publishers", gp[gp.group == "closed"].set_index("period").share, ORANGE, "70 percent"),
              ("Open science hosts", gp[gp.group == "open"].set_index("period").share, BLUE, "21 percent"),
              ("Preprint servers", sg[sg.group_label == "Preprint servers"].set_index("period").share, AQUA,
               "Preprint")]
    for lab, s, col, needle in series:
        q = C.pw("h2", needle, 1.2, off=-1.0)
        if q <= 0:
            continue
        vals = s.reindex(per).values
        n = 1 + q * 3
        i = int(np.floor(n))
        px = list(xs[:i]) + ([xs[i - 1] + (n - i)] if i < 4 else [])
        py = list(vals[:i]) + ([vals[i - 1] + (n - i) * (vals[min(i, 3)] - vals[i - 1])] if i < 4 else [])
        ax.plot(px, py, color=col, lw=2.6, solid_capstyle="round", zorder=3)
        ax.scatter(px[-1:], py[-1:], s=80, color=col, edgecolor=SURFACE, lw=2, zorder=4)
        if q > 0.99:
            end = {"Subscription publishers": f"{lab} {vals[-1] * 100:.0f}%",
                   "Open science hosts": f"Open science hosts {vals[-1] * 100:.0f}%\n(8% in mid-2023)",
                   "Preprint servers": f"Preprint servers\n{D['h14_pre_now']} of {D['h14_pre_n']} (none in 2023)"}[lab]
            dy = {"Subscription publishers": 0.06, "Open science hosts": -0.075, "Preprint servers": 0.02}[lab]
            ax.text(3.08, vals[-1] + dy, end, fontsize=13.5, va="center", ha="left", linespacing=1.25)
    nq = C.pw("h2", "Among", 0.5)
    fig_text(fig, 0.56, 0.115, f"The same 56 open sites, mid-2023 to now: +{D['h14_paired_chg']:.1f} points", 14.5, INK2,
             alpha=nq)


def s_money(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "Part 4 · Does closed data pay?",
           "Closed data earns little from AI; investors back companies that make their own",
           "Company filings and reports; 86 AI-for-science companies; budgets of 24 open infrastructures; "
           "closed_vs_open_data/data/results_summary.json, h_budgets.csv", C)
    # H15 dots
    ax = fig.add_axes([0.135, 0.24, 0.20, 0.42])
    picked = sorted(D["h15_picked"], key=lambda r: r[1])
    ax.set_xlim(0, 0.14)
    ax.set_ylim(-0.7, len(picked) - 0.3)
    ax.set_xticks([0, 0.05, 0.10], ["0%", "5%", "10%"])
    short = {"Dotdash Meredith (IAC; now People Inc)": "Dotdash Meredith", "Thomson Reuters (Reuters News segment)":
             "Reuters News", "Taylor & Francis (Informa)": "Taylor & Francis", "John Wiley & Sons": "Wiley"}
    ax.set_yticks(range(len(picked)), [short.get(n, n) for n, _ in picked], fontsize=14, color=INK)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_title("Income from licensing data to AI,\nshare of each company's revenue", loc="left", fontsize=16.5,
                 weight="semibold", pad=12)
    s0 = C.start("i1") + 0.4
    for k, (n, v) in enumerate(picked):
        q = C.p(s0 + 0.18 * k, 0.4)
        if q > 0:
            ax.scatter([v], [k], s=120 * q, color=BLUE, edgecolor=SURFACE, lw=2, zorder=3)
    mq = C.pw("i1", "4.4", 0.5)
    if mq > 0:
        ax.axvline(D["h15_median"] / 100, color=INK, lw=2.2, alpha=mq, zorder=2)
        ax.text(D["h15_median"] / 100 + 0.003, -0.55, f"median {D['h15_median']:.1f}%", fontsize=14.5,
                weight="semibold", alpha=mq)
    gq = C.pw("i1", "1.9", 0.5)
    fig_text(fig, 0.135, 0.13, f"{D['h15_group']:.1f}% against the parent's revenue;\nfell for several in 2025–26", 14.5, INK2,
             alpha=gq, linespacing=1.3)
    # H16 segmented bar
    x0, wid = 0.40, 0.25
    fig_text(fig, x0, 0.655, f"Money raised by {D['h16_n']} AI-for-science\ncompanies, by what they do with data "
             f"(${D['h16_total']:.1f}B)", 16.5, INK, "semibold", C.pl("i2", 0.5), va="bottom", linespacing=1.25)
    segs = [("Closed data", D["h16_closed_b"], D["h16_closed_pct"], ORANGE),
            ("Partly open", D["h16_partial_b"], 100 - D["h16_closed_pct"] - D["h16_unclear_pct"], AQUA),
            ("Says nothing", D["h16_unclear_b"], D["h16_unclear_pct"], GRAYFILL)]
    y = 0.62
    tot = D["h16_total"]
    for k, (lab, b, pct, col) in enumerate(segs):
        needle = {"Closed data": "closed-data", "Partly open": "a third", "Says nothing": "say nothing"}[lab]
        q = C.pw("i2", needle, 0.6, off=-0.3)
        h = 0.40 * b / tot
        y -= h
        if q > 0:
            fig.patches.append(mp.Rectangle((x0, y + 0.002), 0.075 * q + 0.001, h - 0.004, transform=fig.transFigure,
                                            fc=col, ec="none"))
            if q > 0.9:
                fig_text(fig, x0 + 0.085, y + h / 2, f"{lab}: ${b:.1f}B ({pct:.0f}%)", 15.5, INK, "semibold",
                         va="center")
    iq = C.pw("i2", "Isomorphic", 0.6)
    if iq > 0:
        yt = 0.22 + 0.40 * D["h16_iso_b"] / tot
        L = __import__("matplotlib").lines.Line2D
        fig.add_artist(L([x0, x0 + 0.076], [yt, yt], transform=fig.transFigure, color=SURFACE, lw=2.5, alpha=iq))
        fig_text(fig, x0 + 0.012, (0.22 + yt) / 2, "Isomorphic", 13.5, INK, "semibold", iq, va="center")
        fig_text(fig, x0 + 0.085, 0.27, f"of which Isomorphic Labs\n${D['h16_iso_b']:.1f}B ({D['h16_iso_pct']:.0f}%)",
                 14, INK2, alpha=iq, va="center", linespacing=1.25)
    nq = C.pw("i2", "None", 0.5)
    fig_text(fig, x0, 0.13, "No company opens the data its\nbusiness runs on", 14.5, INK2, alpha=nq, linespacing=1.3)
    # H17 bars (linear)
    x1 = 0.71
    q3 = C.pl("i3", 0.6)
    fig_text(fig, x1, 0.655, "What each side runs on, per year", 16.5, INK, "semibold", q3, va="bottom")
    rows = [(f"{D['h17_n']} open data infrastructures", D["h17_total"] / 1000, BLUE, "Together"),
            (f"{D['h17_closed_n']} closed scholarly-data businesses", D["h17_closed_total"], ORANGE, "3.7")]
    for k, (lab, v, col, needle) in enumerate(rows):
        q = C.pw("i3", needle, 0.6, off=-0.4)
        y = 0.54 - k * 0.16
        fig_text(fig, x1, y + 0.06, lab, 15, INK, alpha=q)
        if q > 0:
            w = 0.21 * v / D["h17_closed_total"] * q
            fig.patches.append(mp.Rectangle((x1, y), max(w, 0.002), 0.04, transform=fig.transFigure, fc=col, ec="none"))
            fig_text(fig, x1 + max(w, 0.002) + 0.008, y + 0.02, f"${v:.2f}B" if v < 1 else f"${v:.1f}B", 15.5, INK,
                     "semibold", q, va="center")
    sq = C.pw("i3", "3.7", 0.5)
    fig_text(fig, x1, 0.235, f"Open total = {D['h17_share']:.1f}% of the closed revenue", 15.5, INK, "semibold", sq)
    mq2 = C.pw("i3", "6.2", 0.5)
    fig_text(fig, x1, 0.13, f"Median open budget ${D['h17_median']:.1f}M a year\n(16 of 24 publish one)", 14.5,
             INK2, alpha=mq2, linespacing=1.3)


def s_dal(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "What it means for DAL", "Judge the business, not the openness label",
           "INVESTOR_MEMO.md: what would make an open physical-science company investable; what it means for DAL", C,
           sub="Edison's advice to an investor, in plain words")
    q = C.pw("j1", "Ask what", 0.6)
    fig_text(fig, 0.045, 0.745, "The question to ask: what will customers keep paying for once the code, designs "
             "and data are public?", 19, INK, "semibold", q)
    cols = [("Open", "to bring users in and make results credible", BLUE,
             [("drivers", "Instrument drivers and interfaces"), ("methods", "Methods and records, failed runs included"),
              ("benchmarks", "Benchmarks and validation sets"), ("DOI", "The data behind each paper, with a DOI")]),
            ("File first", "patent applications before publishing details", AQUA,
             [("file before", "Alloys someone might license"), ("file before", "Process settings")]),
            ("Hold back, in writing", "for a stated period", ORANGE,
             [("hold", "Bulk process data"), ("hold", "Operating know-how")])]
    for i, (head, sub, col, items) in enumerate(cols):
        x = 0.045 + i * 0.31
        first = items[0][0]
        hq = C.pw("j2", "file before" if head == "File first" else ("hold" if head.startswith("Hold") else "Open"),
                  0.5, off=-0.2)
        rbox(fig, x, 0.30, 0.29, 0.39, alpha=hq)
        if hq > 0:
            fig.patches.append(mp.Rectangle((x, 0.678), 0.29, 0.012, transform=fig.transFigure, fc=col, ec="none",
                                            alpha=hq))
        fig_text(fig, x + 0.016, 0.635, head, 21, INK, "bold", hq)
        fig_text(fig, x + 0.016, 0.598, sub, 14.5, INK2, alpha=hq)
        y = 0.545
        for needle, s in items:
            iq = C.pw("j2", needle, 0.5, off=-0.1)
            fig_text(fig, x + 0.016, y, "•  " + s, 16, INK, alpha=iq)
            y -= 0.055
    eq = C.pw("j2", "Enveda", 0.6)
    if eq > 0:
        rbox(fig, 0.045, 0.165, 0.585, 0.1, fc="#eaf2fc", alpha=eq)
        fig_text(fig, 0.06, 0.225, "Example: Enveda put 1.2 million curated mass spectra on Zenodo under an open",
                 15.5, INK, alpha=eq)
        fig_text(fig, 0.06, 0.19, "licence and kept its own. Radical AI released an open benchmark and kept its core "
                 "data.", 15.5, INK, alpha=eq)
    kq = C.pl("j3", 0.6)
    if kq > 0:
        rbox(fig, 0.65, 0.165, 0.305, 0.1, fc=CARD, alpha=kq)
        fig_text(fig, 0.664, 0.225, "Keep copies of open databases", 15.5, INK, "semibold", kq)
        fig_text(fig, 0.664, 0.19, "such as the Materials Project and OQMD", 15.5, INK2, alpha=kq)


def s_verdicts(fig, D, C):
    import matplotlib.patches as mp
    chrome(fig, "All 17 tests, in plain words", "Seven worries hold up, four are too close to call, two less than "
           "feared, four unclear", "Short answers as in INVESTOR_MEMO.md's results table; tests written down before the "
           "data in 80a45f4 (1–6), 608d7c2 (7–11) and 451c55e (12–17)", C)
    rows = [VERDICTS[0:6], VERDICTS[6:11], VERDICTS[11:17]]
    rowlab = ["Part 1", "Part 2", "Part 4"]
    s0 = C.start("k1") - 0.2
    k = 0
    gx = 0.008
    cw, ch = (0.955 - 0.105 - 5 * gx) / 6, 0.165
    for r, row in enumerate(rows):
        y = 0.615 - r * (ch + 0.02)
        fig_text(fig, 0.045, y + ch - 0.03, rowlab[r], 14, INK2, "semibold", C.p(s0, 0.4))
        for c, (hid, concern, cls, note) in enumerate(row):
            q = C.p(s0 + 0.13 * k, 0.4)
            k += 1
            x = 0.105 + c * (cw + gx)
            lab, col = VCLASS[cls]
            rbox(fig, x, y, cw, ch, alpha=q)
            if q <= 0:
                continue
            fig.patches.append(mp.Rectangle((x, y), 0.005, ch, transform=fig.transFigure, fc=col, ec="none", alpha=q))
            fig_text(fig, x + 0.013, y + ch - 0.032, hid, 16, INK, "bold", q)
            fig_text(fig, x + 0.013, y + ch - 0.045, wrap(concern, 24), 12.5, INK2, alpha=q, va="top",
                     linespacing=1.2)
            fig.add_artist(mp.Circle((x + 0.018, y + 0.026), 0.0055, transform=fig.transFigure, fc=col, ec="none",
                                     alpha=q))
            fig_text(fig, x + 0.028, y + 0.026, note, 12.5, INK, "semibold", q, va="center")
    tq = C.pw("k1", "Four sit", 0.6, off=-1.2)
    counts = {c: sum(1 for v in VERDICTS if v[2] == c) for c in VCLASS}
    swatch_row(fig, [(f"{VCLASS[c][0]}: {counts[c]}", VCLASS[c][1]) for c in ("stands", "line", "weakened", "mixed")],
               0.105, 0.168, 16.5, tq, kind="dot", gap=0.04, weight="semibold", color=INK)
    lq = C.pl("k2", 0.6)
    fig_text(fig, 0.105, 0.105, "Limits: small samples, some of them chosen · what happened, not why · some judgment "
             "calls that Edison read differently · shutdowns undercounted", 15, INK2, alpha=lq)


SCENE_FN = {"title": s_title, "listings": s_listings, "shocks": s_shocks, "stars": s_stars, "value": s_value,
            "science": s_science, "funders": s_funders, "opendata": s_opendata, "models": s_models,
            "money": s_money, "dal": s_dal, "verdicts": s_verdicts}


# ----------------------------------------------------------------------------------------------------------------
# Timeline
# ----------------------------------------------------------------------------------------------------------------
def est_seconds(text):
    return len(text) / 15.5


def timeline(secs):
    """secs: line id -> seconds. Returns [(scene, start, dur, {lid: (start_in_scene, seconds, text)})]."""
    out, t = [], 0.0
    for sc in SCENES:
        lines = [(lid, text) for s, lid, text, _ in NARRATION if s == sc]
        cur, d = LEAD, {}
        for i, (lid, text) in enumerate(lines):
            d[lid] = (cur, secs[lid], text)
            cur += secs[lid] + (GAP if i < len(lines) - 1 else 0)
        dur = cur + TAIL
        out.append((sc, t, dur, d))
        t += dur
    return out


def draw_frame(fig, D, scene, t, dur, lines):
    fig.clear()
    fig.patches.clear() if hasattr(fig.patches, "clear") else None
    SCENE_FN[scene](fig, D, Cue(t, dur, lines))


def frame_rgb(fig):
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()


def fade(img, a):
    if a >= 0.999:
        return img
    bg = np.array([int(SURFACE[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    return (img.astype(np.float32) * a + bg * (1 - a)).astype(np.uint8)


def _render_scene(args):
    """Worker: render one scene to its own H.264 segment."""
    scene, start, dur, lines, path, dpi, fps, crf = args
    import matplotlib.pyplot as plt
    setup_mpl()
    D = load_data()
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=dpi)
    wpx, hpx = int(round(W_IN * dpi)), int(round(H_IN * dpi))
    n = int(round(dur * fps))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{wpx}x{hpx}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf",
                           str(crf), "-pix_fmt", "yuv420p", "-r", str(fps), path], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / fps
        draw_frame(fig, D, scene, t, dur, lines)
        img = frame_rgb(fig)
        a = min(1.0, (t + 0.5 / fps) / FADE, (dur - t) / FADE)
        ff.stdin.write(fade(img, max(a, 0.0)).tobytes())
    ff.stdin.close()
    ff.wait()
    plt.close(fig)
    return scene, n


def line_secs():
    rec = json.load(open(os.path.join(NDIR, "lines.json")))
    return {lid: rec["lines"][lid]["seconds"] for _, lid, _, _ in NARRATION}


# ----------------------------------------------------------------------------------------------------------------
# Commands
# ----------------------------------------------------------------------------------------------------------------
def cmd_stills():
    import matplotlib.pyplot as plt
    setup_mpl()
    D = facts(quiet=True)
    os.makedirs(os.path.join(WORK, "stills"), exist_ok=True)
    secs = line_secs() if os.path.exists(os.path.join(NDIR, "lines.json")) else \
        {lid: est_seconds(text) for _, lid, text, _ in NARRATION}
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=100)
    only = sys.argv[2:] or SCENES
    for sc, start, dur, lines in timeline(secs):
        if sc not in only:
            continue
        for frac in (0.35, 0.7, 0.999):
            t = dur * frac
            draw_frame(fig, D, sc, t, dur, lines)
            path = os.path.join(WORK, "stills", f"{SCENES.index(sc):02d}_{sc}_{int(frac * 100):02d}.png")
            fig.savefig(path, dpi=100, facecolor=SURFACE)
        print(sc, f"{dur:.1f}s")


def phonemes(text):
    from kokoro_onnx.tokenizer import Tokenizer
    return Tokenizer().phonemize(text, lang="en-us")


def check_model():
    """Refuse to speak with model files other than the ones whose checksums are recorded above."""
    import hashlib
    for p in KOKORO:
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        assert h == MODEL_SHA256[os.path.basename(p)], f"{p}: sha256 {h} is not the recorded Kokoro v1.0 file"


def cmd_tts(force=False):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    os.makedirs(NDIR, exist_ok=True)
    recp = os.path.join(NDIR, "lines.json")
    rec = json.load(open(recp)) if os.path.exists(recp) else {"lines": {}}
    k, keep = None, {}
    for scene, lid, text, say in NARRATION:
        say = say or text
        path = os.path.join(NDIR, lid + ".flac")
        have = rec["lines"].get(lid)
        if not force and have and have.get("say") == say and os.path.exists(path):
            keep[lid] = dict(have, text=text, scene=scene)
            continue
        ph = phonemes(say)
        if k is None:
            check_model()
            k = Kokoro(*KOKORO)
        y, sr = k.create(ph, voice=VOICE, speed=SPEED, lang="en-us", is_phonemes=True)
        assert sr == SR, sr
        sf.write(path, np.asarray(y, np.float32), SR, format="FLAC", subtype="PCM_16")
        y, _ = sf.read(path, dtype="float32")
        keep[lid] = {"scene": scene, "text": text, "say": say, "phonemes": ph, "seconds": round(len(y) / SR, 2)}
        print(f"{lid}: {keep[lid]['seconds']:.2f} s", flush=True)
    out = {"voice": f"Kokoro v1.0 {VOICE} (kokoro-onnx, open weights), speed {SPEED}", "rate": SR,
           "model_sha256": MODEL_SHA256, "lines": keep}
    json.dump(out, open(recp, "w"), indent=1, ensure_ascii=False)
    tot = sum(v["seconds"] for v in keep.values())
    print(f"{len(keep)} lines, {tot:.1f} s of speech")


def mix_audio(tl, total):
    import soundfile as sf
    from scipy.signal import resample_poly
    import pyloudnorm as pyln
    n = int(math.ceil(total * OUT_SR)) + OUT_SR
    mix = np.zeros(n, np.float32)
    for sc, start, dur, lines in tl:
        for lid, (s, secs, text) in lines.items():
            y, sr = sf.read(os.path.join(NDIR, lid + ".flac"), dtype="float32")
            y = resample_poly(y, OUT_SR // sr, 1).astype(np.float32)
            rms = np.sqrt(np.mean(y ** 2)) + 1e-9
            y *= 10 ** (LINE_RMS_DB / 20) / rms
            i = int(round((start + s) * OUT_SR))
            mix[i:i + len(y)] += y
    mix = mix[:int(round(total * OUT_SR))]
    meter = pyln.Meter(OUT_SR)
    before = meter.integrated_loudness(mix)
    mix = pyln.normalize.loudness(mix, before, TARGET_LUFS)
    # At -16 LUFS a few consonant transients reach above 0 dBFS (in the first version, 0.04% of samples, up to about
    # +6 dBFS). Scaling the whole mix to keep them under -1.5 dBFS left it at -23.9 LUFS, so a look-ahead limiter
    # takes just those peaks down instead. How many samples it acts on is measured and recorded below.
    raw = os.path.join(WORK, "narration_mix_float.wav")
    sf.write(raw, mix.astype(np.float32), OUT_SR, subtype="FLOAT")
    path = os.path.join(WORK, "narration_mix.wav")
    lim = 10 ** (-1.5 / 20)
    over = float(np.mean(np.abs(mix) > lim)) * 100
    peak_in = 20 * np.log10(np.max(np.abs(mix)) + 1e-12)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    f"alimiter=limit={lim:.4f}:attack=5:release=50:level=0", "-c:a", "pcm_s16le", path], check=True)
    out, _ = sf.read(path, dtype="float32")
    after = meter.integrated_loudness(out)
    return path, before, after, 20 * np.log10(np.max(np.abs(out)) + 1e-12), over, peak_in


def fmt_ts(t, srt=False):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"
    return f"{int(m)}:{int(s):02d}"


def cmd_video():
    facts(quiet=True)
    os.makedirs(WORK, exist_ok=True)
    secs = line_secs()
    tl = timeline(secs)
    total = sum(round(d * FPS) for _, _, d, _ in tl) / FPS
    segdir = os.path.join(WORK, "segments")
    os.makedirs(segdir, exist_ok=True)
    jobs = [(sc, start, dur, lines, os.path.join(segdir, f"{i:02d}_{sc}.mp4"), 100, FPS, 18)
            for i, (sc, start, dur, lines) in enumerate(tl)]
    jobs.sort(key=lambda j: -j[2])
    only = [x for x in os.environ.get("INV_ONLY", "").split(",") if x]
    if only:  # re-render only these scenes; every other segment is reused and must match the timeline's frame count
        for sc, _s, dur, _l, path, *_r in jobs:
            if sc not in only:
                n = probe_frames(path)
                assert n == int(round(dur * FPS)), f"{path}: {n} frames, the timeline wants {int(round(dur * FPS))}"
        jobs = [j for j in jobs if j[0] in only]
    with multiprocessing.Pool(int(os.environ.get("INV_WORKERS", os.cpu_count() or 2))) as pool:
        for sc, n in pool.imap_unordered(_render_scene, jobs):
            print(f"rendered {sc}: {n} frames", flush=True)
    lst = os.path.join(segdir, "list.txt")
    with open(lst, "w") as f:
        for i, (sc, *_r) in enumerate(tl):
            f.write(f"file '{os.path.join(segdir, f'{i:02d}_{sc}.mp4')}'\n")
    silent = os.path.join(WORK, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    silent], check=True)
    wav, before, after, peak, over, peak_in = mix_audio(tl, total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(OUT_SR), "-movflags", "+faststart",
                    "-shortest", OUT_MP4], check=True)
    # records
    chapters, srt, k = [], [], 1
    for sc, start, dur, lines in tl:
        chapters.append({"start": round(start, 2), "ts": fmt_ts(start), "title": CHAPTERS[sc]})
        for lid, (s, d, text) in lines.items():
            a, b = start + s, start + s + d
            parts = split_caption(text, d)
            for (pa, pb, ptxt) in parts:
                srt.append(f"{k}\n{fmt_ts(a + pa, True)} --> {fmt_ts(a + pb, True)}\n{ptxt}\n")
                k += 1
    open(os.path.join(HERE, "investor_readout.srt"), "w").write("\n".join(srt))
    rec = {"file": os.path.basename(OUT_MP4), "seconds": round(total, 2), "fps": FPS, "size": "1920x1080",
           "voice": f"Kokoro v1.0 {VOICE}, speed {SPEED}", "loudness_lufs_before_normalising": round(before, 1),
           "loudness_lufs": round(after, 1), "peak_dbfs": round(float(peak), 1),
           "limiter": {"limit_dbfs": -1.5, "peak_dbfs_before": round(float(peak_in), 1),
                       "samples_over_limit_pct": round(over, 3)}, "chapters": chapters,
           "scenes": [{"scene": sc, "start": round(st, 2), "seconds": round(d, 2),
                       "lines": {lid: {"start": round(st + s, 2), "seconds": round(dd, 2)} for lid, (s, dd, _) in
                                 ln.items()}} for sc, st, d, ln in tl]}
    json.dump(rec, open(os.path.join(HERE, "investor_readout.json"), "w"), indent=1)
    print(f"{OUT_MP4}: {total:.1f} s, {os.path.getsize(OUT_MP4) / 1e6:.1f} MB, {after:.1f} LUFS, peak {peak:.1f} dBFS")


def probe_frames(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return int(out.stdout.strip())


def split_caption(text, d, maxc=90):
    """Split a line into caption chunks at sentence or clause ends, timed by character share."""
    pieces = re.split(r"(?<=[.:;?])\s+", text)
    chunks, cur = [], ""
    for p in pieces:
        if cur and len(cur) + len(p) + 1 > maxc:
            chunks.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        chunks.append(cur)
    out, pos, n = [], 0, len(text)
    for c in chunks:
        a = d * pos / n
        pos += len(c) + 1
        b = min(d, d * pos / n)
        out.append((a, b, "\n".join(textwrap.wrap(c, 48))))
    return out


def cmd_gif():
    """Silent highlights: six scenes, sped up, at 960x540 and 10 fps."""
    import matplotlib.pyplot as plt
    import soundfile  # noqa: F401  (fail early if the venv is wrong)
    setup_mpl()
    D = facts(quiet=True)
    secs = {lid: est_seconds(text) * 0.62 for _, lid, text, _ in NARRATION}
    tl = {sc: (st, d, ln) for sc, st, d, ln in timeline(secs)}
    fps, dpi = 10, 50
    tmp = os.path.join(WORK, "gif")
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=dpi)
    k = 0
    for sc in GIF_SCENES:
        st, dur, lines = tl[sc]
        hold = 2.5 if sc != "verdicts" else 4.0
        total = dur + hold
        n = int(round(total * fps))
        for i in range(n):
            t = min(i / fps, dur - 0.01)
            draw_frame(fig, D, sc, t, dur + 10, lines)   # no fade-out inside the scene
            img = frame_rgb(fig)
            a = min(1.0, (i / fps + 0.05) / 0.3, (total - i / fps) / 0.3)
            from PIL import Image
            Image.fromarray(fade(img, max(a, 0))).save(os.path.join(tmp, f"{k:05d}.png"))
            k += 1
        print(sc, n, "frames", flush=True)
    pal = os.path.join(tmp, "palette.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "%05d.png"),
                    "-vf", "palettegen=max_colors=96:stats_mode=diff", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "%05d.png"),
                    "-i", pal, "-lavfi", "paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", GIF_OUT],
                   check=True)
    print(GIF_OUT, f"{os.path.getsize(GIF_OUT) / 1e6:.1f} MB, {k} frames, {k / fps:.1f} s")


def words(s):
    s = s.lower().replace("%", " percent").replace("&", " and ")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)                 # 10,937 -> 10937
    s = re.sub(r"\b([a-z])\.([a-z])\.", r"\1\2", s)          # u.s. -> us
    s = re.sub(r"[^a-z0-9.' ]+", " ", s)
    out = []
    for w in s.split():
        w = w.strip(".'")
        if re.fullmatch(r"\d+\.\d+", w):
            w = w.rstrip("0").rstrip(".")                     # 0.20 -> 0.2
        if w:
            out.append(w)
    return out


def wer(ref, hyp):
    r, h = words(ref), words(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int)
    d[:, 0] = range(len(r) + 1)
    d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1, -1], len(r)


def audio16k(path):
    """Mono float32 samples at 16 kHz, decoded by ffmpeg. faster-whisper's own decoder needs a newer PyAV than the
    venv has (TypeError on metadata_errors), and it accepts samples directly."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def score(text, say, heard):
    """Word errors of what was heard against a line's written form and its spoken form; the closer one counts,
    because the recogniser writes some numbers as digits ("0.52") and others as words ("Fourteen")."""
    (ew, nw), (es, ns) = wer(text, heard), wer(say, heard)
    return (ew, nw, "written") if ew / nw <= es / ns else (es, ns, "spoken")


def cmd_check_lines():
    """Each spoken line heard back on its own. `check-lines rescore` re-scores the saved transcripts."""
    p = os.path.join(HERE, "narration_check.json")
    old = json.load(open(p))["lines"] if len(sys.argv) > 2 and sys.argv[2] == "rescore" else {}
    m, out, E, N = None, {}, 0, 0
    for scene, lid, text, say in NARRATION:
        say = say or text
        prev = old.get(lid, {})
        if prev.get("script_spoken", prev.get("script")) == say:
            heard = prev["heard"]
        else:
            if m is None:
                from faster_whisper import WhisperModel
                m = WhisperModel("small.en", device="cpu", compute_type="int8")
            segs, _ = m.transcribe(audio16k(os.path.join(NDIR, lid + ".flac")), beam_size=5, language="en")
            heard = " ".join(s.text.strip() for s in segs)
        e, n, form = score(text, say, heard)
        E, N = E + e, N + n
        out[lid] = {"script_written": text, "script_spoken": say, "heard": heard, "compared_with": form,
                    "word_errors": int(e), "words": n}
        print(f"{lid}: {e}/{n} ({form})  {heard[:100]}", flush=True)
    res = {"model": "faster-whisper small.en (int8, beam 5)",
           "scoring": "words after lower-casing and dropping punctuation; each line against its written or its "
                      "spoken form, whichever is closer, since the recogniser writes numbers either way",
           "word_error_rate": round(E / N, 4), "word_errors": int(E), "words": N, "lines": out}
    json.dump(res, open(p, "w"), indent=1, ensure_ascii=False)
    print(f"word error rate {E / N:.2%} over {N} words")


def cmd_check():
    """The encoded file heard back whole, against each line in the form check-lines found closer."""
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(audio16k(OUT_MP4), beam_size=5, language="en")
    heard = " ".join(s.text.strip() for s in segs)
    form = {k: v["compared_with"] for k, v in json.load(open(os.path.join(HERE, "narration_check.json")))["lines"].items()}
    ref = " ".join(text if form.get(lid) == "written" else (say or text) for _, lid, text, say in NARRATION)
    e, n = wer(ref, heard)
    print(f"encoded file heard back: {e} word differences over {n} words ({e / n:.2%})")
    p = os.path.join(HERE, "investor_readout.json")
    rec = json.load(open(p))
    rec["encoded_file_heard_back"] = {"model": "faster-whisper small.en (int8, beam 5)", "word_differences": int(e),
                                      "words": n, "word_error_rate": round(e / n, 4), "md5": md5(OUT_MP4)}
    json.dump(rec, open(p, "w"), indent=1)
    return e, n, heard


def cmd_lines_record():
    """narration_lines.json: each line as shown, as spoken, its phonemes and length (committed copy)."""
    rec = json.load(open(os.path.join(NDIR, "lines.json")))
    json.dump(rec, open(os.path.join(HERE, "narration_lines.json"), "w"), indent=1, ensure_ascii=False)


def cmd_sheet():
    """poster.png (the title frame) and contact_sheet.png (the last frame of every scene), from the encoded video."""
    rec = json.load(open(os.path.join(HERE, "investor_readout.json")))
    tmp = os.path.join(WORK, "sheet")
    os.makedirs(tmp, exist_ok=True)
    paths = []
    for i, s in enumerate(rec["scenes"]):
        t = s["start"] + s["seconds"] - 0.6
        p = os.path.join(tmp, f"{i:02d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", OUT_MP4, "-frames:v", "1", p],
                       check=True)
        paths.append(p)
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims[0].save(os.path.join(HERE, "poster.png"), optimize=True)
    tw, th = 640, 360
    cols = 3
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), (220, 219, 215))
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (8 + c * (tw + 8), 8 + r * (th + 8)))
    sheet.save(os.path.join(HERE, "contact_sheet.png"), optimize=True)
    print("poster.png, contact_sheet.png")


YT_TITLE = "Open science from an investor's chair, in plain terms: what 17 tests found"
YT_TAGS = ["open science", "open source", "open data", "venture capital", "investing", "AI for science",
           "self-driving labs", "BYU Vertical Cloud Lab"]


def cmd_meta():
    """youtube_description.txt from the rendered timeline (chapters) and the memo link at a given commit."""
    sha = (sys.argv[2] if len(sys.argv) > 2 else
           subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True).stdout.strip())
    rec = json.load(open(os.path.join(HERE, "investor_readout.json")))
    chap = "\n".join(f"{c['ts']} {c['title']}" for c in rec["chapters"])
    base = f"https://github.com/vertical-cloud-lab/byu-vcl/blob/{sha}/outputs/issue-380-open-science-ai/investor"
    desc = f"""A plain-language readout of the BYU Vertical Cloud Lab's review of open science and open source from the chair of someone who pays for them: an investor, a funder or a company (issue 380, round 2). What do they get back, and what could go wrong? Seventeen tests were written down before any data was collected, and Edison Scientific's AI agents re-checked samples of the work independently and reviewed the drafts.

The short answer: being open is neither a reason to invest nor a reason to stay away. What matters is what the company sells, whether it can keep some of the value it creates, the price paid to get in, and how much money it needs.

Chapters
{chap}

What it covers
- Part 1: how 39 software companies that listed on the stock market in 2014-22 did, US science funding, and what AI changed.
- Part 2: who owns GitHub's 2,000 most-starred projects, and what the companies that sell an open project raised, were worth and became.
- Part 3: who funds open-source-minded ventures. The full list has 1,955 funders of 739 ventures, each linked to a page that names it.
- Part 4: closed vs. open data: datasets, AI models for science, AI bots, income from licensing data, investment and budgets.

Before the video is built, every number on screen and in the narration is recomputed from the data files in the pull request, or else matched to a sentence of the memo that it quotes. The samples are small and some were chosen, nothing here shows cause and effect, and some classifications are judgment calls that the independent reviewer read differently. The memo lists every limit.

This is a plainer version of an earlier, more technical readout of the same review.

Memo: {base}/INVESTOR_MEMO.md
Pull request (data, code, Edison's reviews): https://github.com/vertical-cloud-lab/byu-vcl/pull/386
How it was made and checked: outputs/issue-380-open-science-ai/investor/video/README.md in the pull request

The voice is synthetic: Kokoro v1.0 (open weights), stock voice af_heart. Nobody's voice was cloned."""
    assert "<" not in desc and ">" not in desc, "YouTube rejects angle brackets in descriptions"
    assert len(desc.encode()) < 4600, len(desc.encode())   # room for the "Requested in" link
    open(os.path.join(HERE, "youtube_description.txt"), "w").write(desc + "\n")
    print(f"{len(desc.encode())} bytes; {len(rec['chapters'])} chapters")


def cmd_upload():
    """Upload with the lab's upload-only token, public (the lab's default, youtube/README.md); record the result.
    The first version's record is kept in youtube_v1.json."""
    sys.path.insert(0, os.path.join(INV, "..", "..", "..", "youtube"))
    from yt_service import upload_video, with_triggering_link
    desc = open(os.path.join(HERE, "youtube_description.txt")).read().strip()
    vid = upload_video(OUT_MP4, YT_TITLE, desc, privacy="public", tags=YT_TAGS)
    rec = {"video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "channel": "BYU Vertical Cloud Lab "
           "(UCKC7WzMu6QEh7O55zZlT2lw)", "privacy": "public", "title": YT_TITLE, "tags": YT_TAGS,
           "description": with_triggering_link(desc), "file_md5": md5(OUT_MP4),
           "seconds": json.load(open(os.path.join(HERE, "investor_readout.json")))["seconds"]}
    json.dump(rec, open(os.path.join(HERE, "youtube.json"), "w"), indent=1, ensure_ascii=False)
    print(rec["url"])


def md5(path):
    import hashlib
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "facts"
    {"facts": lambda: facts(), "stills": cmd_stills, "tts": cmd_tts, "video": cmd_video, "gif": cmd_gif,
     "check-lines": cmd_check_lines, "check": cmd_check, "lines-record": cmd_lines_record,
     "sheet": cmd_sheet, "meta": cmd_meta, "upload": cmd_upload}[cmd]()
