"""Four parts the function-network chapter gained in round 6 (twin/video/experiments.py PARTS):

    seeding    before a campaign on a new alloy family: the literature search that chooses its first alloys
    failures   what the robots do after a failed atomizer run: redo it once with a new cup, or stop the lot and start
               another experiment
    ded        copper's deposit: blown-powder DED, the step the chapter had no part for (PR 403)
    pip        PIP, a stress-strain curve from an indent, the other step it had no part for (PR 403)

The routines are round 6b's (twin/round6b.py ``FAIL``, ``FLOOR``, ``P_CHANCE``, ``SEED``, the Dec 4 notes). Every
number on screen is a fact of exp_data.facts() (``routines``, ``al.pip``, ``cu.pip``, ``cu.ded``), so the narration
template's placeholders and check_numbers() cover them. While the replayed run has the Dec 4 switches off (tier 1's
baseline), the two routine parts say so on screen and in the voice: they describe what tier 1b's runs do, and count
nothing from a run that didn't do it.

    Seeding().frame(t), Failures().frame(t), DED().frame(t), PIP().frame(t)
"""
from __future__ import annotations

import math

import numpy as np

from . import exp_data as X
from . import style as St
from .exp_draw import CARD_EDGE, CARD_FILL, HOT, PLOT_FILL, Axes, Canvas, Segment, fmt, lin, ramp
from .style import CAMP, INK, INK2, INK3, mix

ASSUMED = (232, 140, 92)            # the chip for a stand-in number (exp_draw.KIND has no 'assumed')
OFF = (150, 156, 168)
BAD = (226, 84, 72)


def baseline() -> bool:
    """True while the round's rows are a baseline that later rows replace (like6.json's basis, tier "1"; the facts'
    ``routines.baseline``, exp_data._baseline6)."""
    return bool(X.load_facts()["routines"].get("baseline"))


def _chip(cv: Canvas, x, y, lead: str, words: str, col, a=1.0, size=17, anchor="l") -> float:
    """A provenance chip like exp_draw.Canvas.tag, with any lead word and dot colour; returns its width."""
    w = cv.text_w(lead, size, bold=True, cond=True) + cv.text_w(": " + words if words else "", size, cond=True) + 38
    h = size * 1.75
    if anchor == "r":
        x -= w
    cv.rect((x, y, x + w, y + h), fill=(12, 14, 18, 235), outline=(70, 74, 84), width=1, radius=h / 2, a=a)
    cv.circle(x + 15, y + h / 2, 5.5, fill=col, a=a)
    cv.text(x + 27, y + h / 2, lead, size, bold=True, cond=True, fill=INK, anchor="lm", a=a)
    if words:
        cv.text(x + 27 + cv.text_w(lead, size, bold=True, cond=True), y + h / 2, ": " + words, size, cond=True,
                fill=INK2, anchor="lm", a=a)
    return w


def _box(cv: Canvas, box, head: str, body: str, col, a=1.0, size=22, body_size=18, fill=CARD_FILL):
    """A flowchart box: a heading and a wrapped line under it."""
    x0, y0, x1, y1 = box
    cv.rect(box, fill=fill, outline=col, width=3, radius=12, a=a)
    cv.text(x0 + 18, y0 + 14, head, size, bold=True, fill=INK, a=a)
    if body:
        cv.para(x0 + 18, y0 + 18 + size * 1.35, body, body_size, width=x1 - x0 - 36, fill=INK2, lh=1.3, a=a,
                cond=True)


def _not_here(cv: Canvas, box, words: str, a=1.0):
    """The panel that says a routine is not in the runs replayed (tier 1's baseline has the Dec 4 switches off)."""
    x0, y0, x1, y1 = box
    cv.rect(box, fill=(40, 30, 14), outline=St.WARN, width=2, radius=12, a=a)
    cv.text(x0 + 18, y0 + 14, "NOT IN THESE BASELINE RUNS", 19, bold=True, fill=St.WARN, a=a)
    cv.para(x0 + 18, y0 + 46, words, 18, width=x1 - x0 - 36, fill=INK, lh=1.3, a=a, cond=True)


def _tier_words() -> str:
    return ("Tier 1's runs, replayed here, have the Dec 4 switches off; tier 1b's runs have this routine"
            if baseline() else "The run replayed here has the Dec 4 switches off")


# ================================================================================================== seeding
class Seeding(Segment):
    key = "seeding"
    title = "Before a new alloy family: a literature search"
    campaign = "flaime_al"
    nodes = ("composition",)
    done = ()
    DURATION = 22.0
    AX = (110, 300, 1230, 520)          # the timeline: weeks from the campaign's start

    def __init__(self):
        super().__init__()
        self.f = X.load_facts()
        r = self.f["routines"]
        self.r = r
        self.on = bool(r["seeding_on"])
        self.wmax = max(10.0, float(r["seed_hi_weeks"]) + 2.0)
        self.captions = [
            (0.5, 10.8, "A campaign on a new alloy family starts by reading: a literature search, before its first "
                        "experiment."),
            (11.2, 21.6, "Until it ends, the optimizer proposes nothing, not even a simulation. The HPC stream, the "
                         "build-out and the stock rules carry on."),
        ]
        self.marks = {"seeding.search": 0.6, "seeding.first": 6.4, "seeding.wait": 11.0, "seeding.run": 17.0}
        self.sources = [("assumed", f"the search's length: twin/round6b.py SEED, a stand-in (median "
                                    f"{fmt(r['seed_weeks'])} weeks, half a graduate student's time, booked as labour)"),
                        ("calc", "the first experiments: the policies' first designs as before, the reference alloys "
                                 "then space-filling picks (policies2.BOFN.N_INIT)")]

    def X_(self, w):
        x0, _, x1, _ = self.AX
        return x0 + (x1 - x0) * w / self.wmax

    def draw(self, cv: Canvas, t: float):
        r = self.r
        a0 = ramp(t, 0.2, 0.9)
        cv.card((56, 150, 1290, 936), "The routine, round 6b (a campaign on a new alloy family)", a=a0)
        x0, y0, x1, y1 = self.AX
        # the axis: weeks
        cv.line([(x0, y1 + 40), (x1, y1 + 40)], INK3, 2, a=a0)
        for w in range(0, int(self.wmax) + 1, 2):
            cv.line([(self.X_(w), y1 + 34), (self.X_(w), y1 + 46)], INK3, 2, a=a0)
            cv.text(self.X_(w), y1 + 54, f"{w}", 16, fill=INK2, anchor="ma", a=a0)
        cv.text(x1, y1 + 80, "weeks from the campaign's start", 16, fill=INK2, anchor="ra", cond=True, a=a0)
        # the search: the median bar, its spread
        u = lin(t, 0.8, 4.4)
        wm, lo, hi = float(r["seed_weeks"]), float(r["seed_lo_weeks"]), float(r["seed_hi_weeks"])
        yb = y0 + 10
        cv.text(x0, yb - 40, "Literature search", 22, bold=True, fill=INK, a=a0)
        cv.rect((self.X_(0), yb, self.X_(wm * u), yb + 54), fill=mix(CARD_FILL, CAMP[self.campaign], 0.55),
                outline=CAMP[self.campaign], width=2, radius=8, a=a0)
        a_sp = ramp(t, 4.0, 4.8)
        yc = yb + 27
        cv.line([(self.X_(lo), yc), (self.X_(hi), yc)], INK2, 2, a=a_sp)
        for w in (lo, hi):
            cv.line([(self.X_(w), yc - 12), (self.X_(w), yc + 12)], INK2, 2, a=a_sp)
        cv.text(self.X_(wm) + 10, yb + 66, f"about {fmt(wm)} weeks ({fmt(lo)} to {fmt(hi)}), half a graduate "
                                           f"student's time: {fmt(r['seed_hours_week'])} h a week", 18, fill=INK2,
                cond=True, a=a_sp)
        # then the first experiments: the policies' first designs, as before
        a_ss = ramp(t, 6.4, 7.2)
        ys = yb + 120
        cv.text(x0, ys, "Then the first designs, as before:", 20, bold=True, fill=INK, a=a_ss)
        xx = x0 + cv.text_w("Then the first designs, as before: ", 20, bold=True) + 6
        for k, s in enumerate(("the reference alloys", "space-filling picks")):
            w = cv.text_w(s, 18, cond=True) + 30
            cv.rect((xx, ys - 4, xx + w, ys + 30), fill=PLOT_FILL, outline=CARD_EDGE, width=2, radius=15,
                    a=ramp(t, 6.6 + 0.4 * k, 7.3 + 0.4 * k))
            cv.text(xx + 15, ys + 13, s, 18, cond=True, fill=INK, anchor="lm", a=ramp(t, 6.6 + 0.4 * k, 7.3 + 0.4 * k))
            xx += w + 12
        # what waits and what doesn't
        a_w = ramp(t, 11.0, 11.8)
        yw = y1 + 140
        cv.text(x0, yw, "While it runs", 20, bold=True, fill=INK, a=a_w)
        cv.rect((self.X_(0), yw + 36, self.X_(wm), yw + 76), fill=(46, 30, 30), outline=(120, 70, 70), width=2,
                radius=8, a=a_w)
        cv.text(self.X_(0) + 14, yw + 56, "the optimizer proposes nothing", 18, cond=True, fill=INK, anchor="lm",
                a=a_w)
        a_c = ramp(t, 13.6, 14.4)
        cv.rect((self.X_(0), yw + 90, self.X_(self.wmax), yw + 130), fill=(22, 40, 30), outline=(60, 120, 80),
                width=2, radius=8, a=a_c)
        cv.text(self.X_(0) + 14, yw + 110, "the HPC stream, the build-out and the stock rules carry on", 18,
                cond=True, fill=INK, anchor="lm", a=a_c)
        _chip(cv, 76, 880, "assumed", "a stand-in time, not a measured one (twin/round6b.py SEED)", ASSUMED, a=a_sp)
        # this run
        a_r = ramp(t, 17.0, 17.8)
        box = (1330, 150, 1864, 420 if self.on else 330)
        a_l = ramp(t, 4.0, 4.8)
        lb = (1330, box[3] + 30, 1864, box[3] + 250)
        cv.card(lb, "Booked as labour", a=a_l)
        cv.value(1354, lb[1] + 56, "at the median, a campaign", f"{fmt(wm * float(r['seed_hours_week']))}", "h",
                 a=a_l)
        cv.para(1354, lb[1] + 140, f"{fmt(wm)} weeks at {fmt(r['seed_hours_week'])} h a week; drawn once per seed "
                                  "and campaign, the same in both labs", 17, width=486, fill=INK2, lh=1.3, a=a_l,
                cond=True)
        if self.on:
            cv.card(box, "In this run", a=a_r)
            y = 210
            for c, k in (("flaime_al", "al"), ("onr_cu", "cu")):
                s = r["run"][k]
                if s.get("seed_weeks") is None:
                    continue
                cv.value(1354, y, X.CAMP_WORD[c], f"{float(s['seed_weeks']):.1f}", "weeks, drawn for this run",
                         a=a_r)
                y += 100
        else:
            _not_here(cv, box, _tier_words() + ". The search is a Dec 4 change: with it, a campaign's first "
                      "experiments start later.", a=a_r)


# ================================================================================================== failures
class Failures(Segment):
    key = "failures"
    title = "A failed atomizer run: redo or stop"
    campaign = "flaime_al"
    nodes = ("powder",)
    done = ("composition", "calphad")
    DURATION = 27.5
    BOX = dict(fail=(70, 190, 420, 360), read=(500, 190, 900, 360), redo=(990, 166, 1430, 320),
               stop=(990, 372, 1430, 556), powder=(1510, 166, 1860, 320), next=(1510, 372, 1860, 556))

    def __init__(self):
        super().__init__()
        self.f = X.load_facts()
        r = self.f["routines"]
        self.r = r
        self.on = bool(r["failures_on"])
        self.captions = [
            (0.5, 11.2, f"A run fails: its camera and the weighed collection cup show it. The lab reads the cause, "
                        f"right {r['diag_pct']} % of the time (assumed)."),
            (11.6, 19.6, "Read as chance: redo once, same settings, new charge cup. Read as its inputs, or failed "
                         "twice: stop the lot and start another experiment."),
            (20.0, 27.0, "Every other station redoes a failed step at once, its fee charged again."),
        ]
        self.marks = {"failures.fail": 0.6, "failures.read": 5.0, "failures.redo": 11.4, "failures.stop": 16.0,
                      "failures.next": 19.0, "failures.floor": 20.4, "failures.run": 22.8}
        self.sources = [("assumed", f"the diagnosis right {r['diag_pct']} % of the time and one redo: twin/round6b.py "
                                    "FAIL (digital-alloy-lab issue 274)"),
                        ("calc", f"the mature failure rates, {r['floor_process_pct']} % and "
                                 f"{r['floor_instrument_pct']} %: round 4's own fit (round6b.FLOOR)")]

    def draw(self, cv: Canvas, t: float):
        r, B = self.r, self.BOX
        col = CAMP[self.campaign]
        a1, a2 = ramp(t, 0.3, 1.0), ramp(t, 5.0, 5.8)
        a3, a4 = ramp(t, 11.4, 12.2), ramp(t, 16.0, 16.8)
        a5, a6 = ramp(t, 13.8, 14.6), ramp(t, 19.0, 19.8)
        _box(cv, B["fail"], "A run fails", "the run's camera and the weighed collection cup show it", BAD, a=a1)
        cv.arrow((B["fail"][2] + 8, 275), (B["read"][0] - 8, 275), INK2, 3, a=a2)
        _box(cv, B["read"], "The lab reads the cause", f"right {r['diag_pct']} % of the time (assumed)", INK2, a=a2)
        # read as chance: redo once
        cv.arrow((B["read"][2] + 8, 250), (B["redo"][0] - 8, 230), col, 3, a=a3)
        cv.text(B["read"][2] + 12, 198, "chance", 17, cond=True, fill=INK2, a=a3)
        _box(cv, B["redo"], "Redo once", "same settings, a new charge cup: shop, doser, metal", col, a=a3)
        cv.arrow((B["redo"][2] + 8, 243), (B["powder"][0] - 8, 243), col, 3, a=a5)
        _box(cv, B["powder"], "Powder", "the lot goes on to be printed", col, a=a5)
        # read as its inputs, or failed again: stop
        cv.arrow((B["read"][2] + 8, 300), (B["stop"][0] - 8, 440), St.WARN, 3, a=a4)
        cv.text(B["read"][2] - 8, B["read"][3] + 12, "its inputs", 17, cond=True, fill=INK2, anchor="ra", a=a4)
        cv.dashed([(1210, B["redo"][3] + 6), (1210, B["stop"][1] - 8)], St.WARN, 3, dash=8, gap=6, a=a4)
        cv.text(1222, (B["redo"][3] + B["stop"][1]) / 2, "fails again", 17, cond=True, fill=INK2, anchor="lm", a=a4)
        _box(cv, B["stop"], "Stop the lot", "its other cups are not poured; the optimizer gets each run's record",
             St.WARN, a=a4)
        cv.arrow((B["stop"][2] + 8, 464), (B["next"][0] - 8, 464), St.WARN, 3, a=a6)
        _box(cv, B["next"], "Start another experiment", "the optimizer proposes the next design", St.WARN, a=a6)
        # every other station
        a7 = ramp(t, 20.4, 21.2)
        cv.card((70, 610, 1180, 900), "Every other station", a=a7)
        cv.para(92, 664, f"A failed step is redone at once, its fee charged again. After learning, process steps still "
                         f"fail {r['floor_process_pct']} % of the time and instruments {r['floor_instrument_pct']} % "
                         "(round 4's own fit). The atomizer's runs fail by their own physics: a "
                         f"{r['chance_pct']} % chance at good settings, the rest from their inputs.", 20,
                width=1060, fill=INK2, lh=1.35, a=a7, cond=True)
        _chip(cv, 92, 846, "assumed", f"the diagnosis and the single redo (twin/round6b.py FAIL)", ASSUMED, a=a7)
        # this run
        a8 = ramp(t, 22.8, 23.6)
        box = (1220, 610, 1860, 900 if self.on else 790)
        if self.on:
            cv.card(box, "In this run", a=a8)
            y = 664
            for c, k in (("flaime_al", "al"), ("onr_cu", "cu")):
                s = r["run"][k]
                if s.get("runs") is None:
                    continue
                cv.text(1244, y, "aluminium" if k == "al" else "copper", 20, bold=True, fill=INK, a=a8)
                cv.text(1244, y + 30, f"{s['failed']} of {s['runs']} runs failed; {s['redos']} redone, "
                                      f"{s['lots_stopped']} lots stopped", 18, cond=True, fill=INK2, a=a8)
                y += 90
        else:
            _not_here(cv, box, _tier_words() + ". The routine is a Dec 4 change.", a=a8)


# ================================================================================================== DED
class DED(Segment):
    key = "ded"
    title = "Deposition: copper by blown-powder DED"
    campaign = "onr_cu"
    nodes = ("ded_small",)
    done = ("composition", "calphad", "powder")
    DURATION = 24.5
    SUB = (110, 700, 590, 740)          # the substrate plate in the schematic
    N_LAYERS, N_TRACK = 6, 5

    def __init__(self):
        super().__init__()
        self.f = X.load_facts()
        d = self.f["cu"]["ded"]
        self.d = d
        self.captions = [
            (0.5, 7.6, "Copper is deposited, not printed: a laser melts powder blown into its focus, track by track."),
            (7.9, 16.6, "Each new alloy gets small deposits at four settings, checked for density, cracks and the "
                        "brittle beta-prime phase. The best goes on to a larger block."),
            (16.9, 24.1, f"These are example settings, not the campaign's: at them this alloy is "
                         f"{d['density_pct']:.1f} % dense, under the {d['gate_pct']:.0f} % gate."),
        ]
        self.marks = {"ded.build": 0.6, "ded.checks": 7.8, "ded.read": 16.8}
        self.sources = [("sim", "the deposit's density, cracks, beta-prime share, dilution, catchment and grain: the "
                                "twin's truth for this alloy at the example settings (truth_cu.CuTruth.deposit; "
                                "micro.CU_PROC), measured as Campaign._psample does"),
                        ("illus", "the nozzle, the powder streams and the tracks")]

    def _schematic(self, cv: Canvas, t: float, a: float):
        x0, y0, x1, y1 = self.SUB
        cv.rect((x0, y0, x1, y1), fill=(70, 74, 82), outline=(110, 114, 124), width=2, radius=4, a=a)
        cv.text((x0 + x1) / 2, y1 + 12, "substrate", 16, fill=INK2, anchor="ma", cond=True, a=a)
        u = lin(t, 0.8, 14.0)                     # the share of the block deposited
        n = self.N_LAYERS * self.N_TRACK
        k = int(u * n)
        tw, th = (x1 - x0 - 80) / self.N_TRACK, 26.0
        cu_col = mix(CARD_FILL, CAMP[self.campaign], 0.7)
        for i in range(min(k, n)):
            L, j = divmod(i, self.N_TRACK)
            j = j if L % 2 == 0 else self.N_TRACK - 1 - j
            bx = x0 + 40 + j * tw
            by = y0 - (L + 1) * th
            cv.rect((bx, by, bx + tw + 4, by + th + 2), fill=cu_col, outline=mix(cu_col, INK, 0.25), width=1,
                    radius=10, a=a)
        L, j = divmod(min(k, n - 1), self.N_TRACK)
        j = j if L % 2 == 0 else self.N_TRACK - 1 - j
        frac = (u * n) - k
        nx = x0 + 40 + (j + (frac if L % 2 == 0 else 1 - frac)) * tw
        ny = y0 - (L + 1) * th
        # the nozzle, the laser, the powder streams, the melt pool
        top = ny - 190
        cv.poly([(nx - 70, top), (nx + 70, top), (nx + 26, ny - 70), (nx - 26, ny - 70)], fill=(120, 126, 138),
                outline=(170, 176, 188), width=2, a=a)
        cv.line([(nx, top - 70), (nx, ny)], HOT, 5, a=a)
        for s in (-1, 1):
            for q in np.linspace(0.0, 1.0, 9):
                px_ = nx + s * (22 - 22 * q)
                py_ = ny - 70 + 70 * q
                cv.circle(px_, py_, 3.5, fill=(205, 205, 210), a=a * (0.5 + 0.5 * math.sin(6.28 * (q * 2 - t * 2.0))
                                                                      ** 2))
        cv.circle(nx, ny + 4, 13, fill=HOT, a=a)
        side = 1 if nx < (x0 + x1) / 2 else -1           # the labels on the side with room
        for (dx, ly, s) in ((84, top - 40, "laser"), (84, top + 34, "nozzle: powder blown into the focus"),
                            (26, ny - 44, "melt pool")):
            cv.text(nx + side * dx, ly, s, 17, fill=INK2, cond=True, anchor="la" if side > 0 else "ra", a=a)

    def draw(self, cv: Canvas, t: float):
        d = self.d
        a0 = ramp(t, 0.2, 0.9)
        cv.card((56, 150, 640, 936), "The experiment", a=a0)
        self._schematic(cv, t, a0)
        _chip(cv, 76, 880, "illustrative", "schematic, not to scale", St.WARN, a=a0)
        cv.card((680, 150, 1864, 936), "Its data", a=a0)
        # the settings
        a1 = ramp(t, 1.0, 1.8)
        cv.text(704, 206, "Example settings", 21, bold=True, fill=INK, a=a1)
        _chip(cv, 1840, 200, "example", "the instrument gallery's, not the campaign's", OFF, a=a1, anchor="r")
        for i, (lab, v, unit) in enumerate((("laser power", f"{d['P_W']:.0f}", "W"),
                                            ("travel speed", f"{d['v_mm_min']:.0f}", "mm/min"),
                                            ("powder feed", f"{d['feed_g_min']:.0f}", "g/min"))):
            cv.value(704 + i * 380, 246, lab, v, unit, a=a1, size=34)
        # the checks
        a2 = ramp(t, 7.8, 8.6)
        cv.line([(704, 356), (1840, 356)], CARD_EDGE, 2, a=a2)
        cv.text(704, 376, "What each small deposit is checked for", 21, bold=True, fill=INK, a=a2)
        rows = [("relative density", f"{d['density_pct']:.1f}", "%", d["density_pct"] < d["gate_pct"]),
                ("cracks", f"{d['crack_density']:.3f}", "mm/mm²", False),
                ("beta-prime phase", f"{d['beta_prime_pct']:.0f}", "%", False)]
        for i, (lab, v, unit, low) in enumerate(rows):
            cv.value(704 + i * 380, 416, lab, v, unit, a=ramp(t, 8.0 + 0.6 * i, 8.8 + 0.6 * i), size=34,
                     fill=St.WARN if low else INK)
        a3 = ramp(t, 11.0, 11.8)
        cv.text(704, 526, "Also read", 19, bold=True, fill=INK2, a=a3)
        for i, (lab, v, unit) in enumerate((("dilution", f"{d['dilution_pct']:.0f}", "%"),
                                            ("powder caught", f"{d['catchment_pct']:.0f}", "%"),
                                            ("grain size", f"{d['grain_um']:.0f}", "µm"))):
            cv.value(704 + i * 380, 558, lab, v, unit, a=a3, size=28)
        # what happens next
        a4 = ramp(t, 13.0, 13.8)
        cv.line([(704, 660), (1840, 660)], CARD_EDGE, 2, a=a4)
        cv.para(704, 680, f"Four settings per new alloy. A larger block, for tensile bars and corrosion coupons, "
                          f"waits for a small deposit at least {d['gate_pct']:.0f} % dense and nearly crack-free; "
                          "the best of those (dense, few cracks, little beta-prime) sets its settings.", 20,
                width=1120, fill=INK2, lh=1.35, a=a4, cond=True)
        a5 = ramp(t, 16.8, 17.6)
        cv.text(704, 816, f"At these example settings: {d['density_pct']:.1f} %, under the gate.", 22, bold=True,
                fill=St.WARN, a=a5)
        cv.tag(704, 870, "sim", "the twin's deposit model for this alloy, measured as the campaign measures", a=a0)


# ================================================================================================== PIP
class PIP(Segment):
    key = "pip"
    title = "PIP: a stress-strain curve from an indent"
    campaign = "flaime_al"
    nodes = ("pip",)
    done = ("composition", "calphad", "powder", "print", "section")
    DURATION = 27.5
    PROF = (742, 236, 1250, 470)
    SS = (1340, 236, 1820, 470)

    def __init__(self):
        super().__init__()
        self.f = X.load_facts()
        al, cu = self.f["al"], self.f["cu"]
        self.p = al["pip"]
        self.pc = cu["pip"]
        a = X.alloy("flaime_al")
        m = a.measure("pip")
        ind = m["raw"]["indents"][0]
        x, z, zf = (np.asarray(ind[k], float) for k in ("x_mm", "z_um", "z_fit_um"))
        keep = np.abs(x) <= 1.2
        self.x, self.z, self.zf = x[keep], z[keep], zf[keep]
        from twin.instruments import mech, pip
        law = dict(ind["law_fit"])
        E = pip.E_ASSUMED["flaime_al"]
        eps = np.linspace(0.0, 1.2, 1201)                   # pip.outputs_of: true plastic strain -> nominal
        se = mech.voce(eps, law) * np.exp(-eps)
        i = int(np.argmax(se))
        self.ee = np.concatenate([[0.0], 100.0 * (np.expm1(eps[:i + 1]) + se[:i + 1] / E)])
        self.ss = np.concatenate([[0.0], se[:i + 1]])
        self.ten = al["tensile"]
        self.captions = [
            (0.5, 7.8, f"A {fmt(self.p['ball_mm'])} mm ball is pressed into the polished part, and the dent it "
                       "leaves is profiled."),
            (8.1, 15.6, "A model of the test is fitted to that profile. Its law is a stress-strain curve, with no "
                        "bars machined."),
            (16.0, 27.1, "PIP can't see fracture: it gives the curve up to its maximum, not the elongation at break."),
        ]
        self.marks = {"pip.press": 0.6, "pip.fit": 8.0, "pip.curve": 11.4, "pip.read": 15.8}
        self.sources = [("sim", "the dent's profile, the fitted law and its read-outs: the twin's PIP model on this "
                                "alloy's part (twin/instruments/pip.py, full fidelity: three indents)"),
                        ("illus", "the ball, the part and the stylus")]

    def _schematic(self, cv: Canvas, t: float, a: float):
        cx, ys = 348, 560                 # the part's surface
        cv.rect((96, ys, 600, 700), fill=(92, 98, 110), outline=(130, 136, 148), width=2, radius=4, a=a)
        cv.text(348, 712, "the polished part (heat-treated first, as the bars)", 16, fill=INK2, anchor="ma", cond=True,
                a=a)
        # the ball: down, hold, up; then the stylus
        down = lin(t, 0.9, 2.6) - lin(t, 4.0, 5.4)
        r_b = 70.0
        yb = ys - r_b - 120 * (1 - down) + 18 * down
        dent = min(1.0, lin(t, 0.9, 2.6) * 1.0)
        cv.circle(cx, yb, r_b, fill=(210, 214, 222), outline=(250, 250, 255), width=2, a=a)
        cv.rect((cx - 16, yb - r_b - 150, cx + 16, yb - r_b + 6), fill=(140, 146, 158), a=a)
        cv.text(cx + r_b + 16, yb - 20, f"{fmt(self.p['ball_mm'])} mm ball, {fmt(self.p['load_N'])} N", 17,
                fill=INK2, cond=True, a=a)
        if dent > 0:
            w = 64 * dent
            pts = [(cx - w * 1.6, ys - 4 * dent)] + [(cx + w * q, ys + 22 * dent * (1 - q * q)) for q in
                                                     np.linspace(-1, 1, 21)] + [(cx + w * 1.6, ys - 4 * dent)]
            cv.line(pts, (40, 44, 52), 4, a=a)
        a_s = ramp(t, 5.6, 6.2) * (1 - ramp(t, 12.0, 12.6))
        if a_s > 0:
            sx = cx - 180 + 360 * lin(t, 5.8, 9.0)
            cv.line([(sx, ys - 120), (sx, ys - 6)], HOT, 3, a=a * a_s)
            cv.circle(sx, ys - 4, 5, fill=HOT, a=a * a_s)
            cv.text(cx, 744, "a stylus profiles the dent", 16, fill=HOT, cond=True, anchor="ma", a=a * a_s)

    def draw(self, cv: Canvas, t: float):
        a0 = ramp(t, 0.2, 0.9)
        cv.card((56, 150, 640, 936), "The experiment", a=a0)
        self._schematic(cv, t, a0)
        _chip(cv, 76, 880, "illustrative", "schematic, not to scale", St.WARN, a=a0)
        cv.card((680, 150, 1864, 936), "Its data", a=a0)
        # the profile: measured, then the fit
        a1 = ramp(t, 5.8, 6.6)
        ax = Axes(self.PROF, (-1.2, 1.2), (float(min(self.z.min(), self.zf.min())) * 1.1,
                                          max(5.0, float(max(self.z.max(), self.zf.max())) * 1.3)),
                  "distance from the centre, mm", "height, µm", xticks=[-1, -0.5, 0, 0.5, 1])
        cv.text(704, 196, "The dent's profile", 21, bold=True, fill=INK, a=a0)
        ax.draw(cv, a=a0)
        u = lin(t, 5.8, 9.0)
        step = max(1, len(self.x) // 160)
        xs, zs = self.x[::step], self.z[::step]
        n = int(u * len(xs))
        for xi, zi in zip(xs[:n], zs[:n]):
            ax.dot(cv, float(xi), float(zi), INK2, r=2.2, ring=INK2, a=a1)
        a2 = ramp(t, 8.4, 9.2)
        ax.line(cv, self.x, self.zf, CAMP[self.campaign], width=3.5, a=a2)
        cv.text(1250, 196, "dots: measured; line: the fitted model", 16, fill=INK2, anchor="ra", cond=True, a=a2)
        # the curve
        a3 = ramp(t, 11.4, 12.2)
        top = max(float(self.ss.max()), float(self.ten["ys_MPa"])) * 1.15
        ax2 = Axes(self.SS, (0.0, max(2.0, float(self.ee.max()) * 1.15)), (0.0, top), "strain, %", "stress, MPa")
        cv.text(1340, 196, "Its stress-strain curve", 21, bold=True, fill=INK, a=a3)
        ax2.draw(cv, a=a3)
        ax2.line(cv, self.ee, self.ss, CAMP[self.campaign], width=3.5, upto=lin(t, 11.6, 14.0), a=a3)
        a4 = ramp(t, 14.0, 14.8)
        ax2.hline(cv, float(self.ten["ys_MPa"]), fill=INK2, a=a4, label=f"bars' yield {self.ten['ys_MPa']:.0f}")
        # the read-outs, both alloys
        a5 = ramp(t, 15.8, 16.6)
        cv.line([(704, 560), (1840, 560)], CARD_EDGE, 2, a=a5)
        cv.text(704, 580, "Read-outs (mean of three indents)", 21, bold=True, fill=INK, a=a5)
        for k, (nm, p, ten) in enumerate((("aluminium", self.p, self.ten["ys_MPa"]),
                                          ("copper", self.pc, self.f["cu"]["part"]["ys_MPa"]))):
            y = 630 + 120 * k
            cv.text(704, y + 22, nm, 21, bold=True, fill=CAMP["flaime_al" if k == 0 else "onr_cu"], a=a5)
            cv.value(900, y, "yield", f"{p['ys_MPa']:.0f}", "MPa", a=a5, size=30)
            cv.value(1150, y, "ultimate", f"{p['uts_MPa']:.0f}", "MPa", a=a5, size=30)
            cv.value(1410, y, "uniform elongation", f"{p['ue_pct']:.1f}", "%", a=a5, size=30)
            cv.value(1680, y, "bars' yield", f"{ten:.0f}", "MPa", a=a5, size=30, fill=INK2)
        cv.tag(704, 880, "sim", "the twin's PIP model on this alloy's part, not a lab measurement", a=a0)
