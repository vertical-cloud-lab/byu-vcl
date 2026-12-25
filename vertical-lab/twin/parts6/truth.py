"""The ground truth behind each part's network: what each node really returns, and how noisy its measurement is.

The policies never see this module's values except through measurements (``Truth.measure_*``), which carry
heteroscedastic noise: the scatter grows where the physics is worse (porous coupons scatter more in density, defects
widen the scatter in elongation and fatigue, oxygen reads to a fixed fraction of its level, low-yield atomizer runs
are erratic). Every coefficient is a stand-in chosen so that (a) a spec-midpoint alloy with a textbook process does not
pass every gate at once, (b) a feasible region exists for every part, and (c) its location is the alloy family's
known trade (strength against ductility through the heat treatment; oxygen in titanium; carbon in CoCr; copper's
hot cracking and conductivity loss in the aluminum, the 319 question of DAL issue 279). They are not fitted to data.

The process physics follows the twin's round 1 forms (``twin/physics.py``: Rosenthal-like melt pool, lack of fusion
below a volumetric energy window and keyhole porosity above it) in reduced form. FT-1's layer is taken as 30 um.
Per seed, FT-1's effective laser power differs from its setting by a factor (1 + delta), delta ~ N(0, 0.06), as round
4's site offsets (``twin.round4.OFFSETS``); the lab does not know delta.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm

from twin.parts6 import beyond as B
from twin.parts6 import network as N

LAYER_MM = 0.030
# Hot properties at thread 3's test temperatures (stand-ins; this rerun's change). The yield at temperature as a
# fraction of room temperature's, plus the alloy terms below: IN625 at 538 C (P1-M04), 0.645, about 4 % above the
# 0.62 the twin used at 650 C, since IN625's yield changes little between the two; Co-28Cr-6Mo at 870 C and 650 C
# (P3-M03), 0.36 and 0.42 about the 0.40 the twin used at 760 C, following the trend of wrought cobalt alloys (yield a
# few percent higher at 650 C and about a tenth lower at 870 C than at 760 C). P3's fatigue at temperature (P3-M05)
# is taken at 650 C, the lower of thread 3's two, where the tip's body carries its vibratory load: 0.90 of the room
# temperature strength. None of these is fitted to data.
HOT_IN625_538 = 0.645
HOT_COCR = (0.36, 0.42)          # 870 C, 650 C
FAT_COCR_650 = 0.90


def sig(z):
    return 1.0 / (1.0 + np.exp(-np.asarray(z, float)))


# per alloy family: the network's coefficients (stand-ins, see the module docstring)
FAM = {
    "IN625": dict(s0=120.0, rho=8.44, e_lo=55.0, e_hi=115.0, w0=118.0, ymax=0.82, dT0=60.0, o_base=0.020, o_pick=0.012,
                  hip=1120.0, crack_mid=104.0, crack_w=9.0, d_need=99.5),
    "TI64": dict(s0=165.0, rho=4.43, e_lo=45.0, e_hi=100.0, w0=122.0, ymax=0.78, dT0=20.0, o_base=0.0, o_pick=0.030,
                 hip=890.0, crack_mid=95.0, crack_w=11.0, d_need=99.5),
    "COCR": dict(s0=120.0, rho=8.30, e_lo=60.0, e_hi=120.0, w0=115.0, ymax=0.82, dT0=55.0, o_base=0.025, o_pick=0.015,
                 hip=None, crack_mid=108.0, crack_w=9.0, d_need=99.5),
    "ALSI": dict(s0=110.0, rho=2.67, e_lo=55.0, e_hi=88.0, w0=130.0, ymax=0.86, dT0=30.0, o_base=0.040, o_pick=0.050,
                 hip=None, crack_mid=85.0, crack_w=10.0, d_need=99.0),
    # the next wave (issue 588; stand-ins like the rest). IN718's powder coefficients (s0, ymax, o_base, o_pick) are
    # IN625's: E1's and N1's composition and powder nodes are P1's, shared, as ANCHORS_NEXT asks for E1
    "IN718": dict(s0=120.0, rho=8.19, e_lo=55.0, e_hi=112.0, w0=118.0, ymax=0.82, dT0=70.0, o_base=0.020,
                  o_pick=0.012, hip=1150.0, crack_mid=112.0, crack_w=9.0, d_need=99.5),
    # a gamma-prime superalloy (IN939 / CM247LC class): solidification cracking from the freezing range (Hf, C) and
    # strain-age cracking from the gamma-prime fraction (Al + Ti), both in the crack index
    "GPNI": dict(s0=125.0, rho=8.10, e_lo=60.0, e_hi=110.0, w0=115.0, ymax=0.80, dT0=60.0, o_base=0.015,
                 o_pick=0.012, hip=1180.0, crack_mid=95.0, crack_w=8.0, d_need=99.5),
    # 316H: FT-1's own steel family (its second powder is 316L); a wide window and almost no cracking
    "SS316": dict(s0=115.0, rho=7.98, e_lo=45.0, e_hi=105.0, w0=125.0, ymax=0.85, dT0=45.0, o_base=0.030,
                  o_pick=0.015, hip=1120.0, crack_mid=90.0, crack_w=8.0, d_need=99.5),
}
FAMILY_OF = {"P1-injector": "IN625", "P2-tank": "TI64", "P3-fuelnozzle": "COCR", "P4-pylonbracket": "TI64",
             "P5-kickbracket": "TI64", "P6-horn": "ALSI"}
FAMILY_OF.update(B.FAMILY)
O_REF = {"IN625": 0.035, "TI64": 0.16, "COCR": 0.04, "ALSI": 0.09, "IN718": 0.035, "GPNI": 0.035, "SS316": 0.06}
FINE = {"P1-injector": 0.14, "P2-tank": 0.22, "P3-fuelnozzle": 0.15, "P4-pylonbracket": 0.25, "P5-kickbracket": 0.24,
        "P6-horn": 0.14, "E1-h2-burner": 0.14, "I1-interbody-cage": 0.18, "E2-cooled-vane": 0.15,
        "N2-irradiation-capsule": 0.20, "I3-patient-specific": 0.22, "N1-debris-filter": 0.16}


class Truth:
    """One seed's world for one part. ``u`` is the design in [0, 1]^8; ``phys`` maps it to physical units."""

    def __init__(self, part, seed: int):
        self.part = part
        self.fam = FAMILY_OF[part.id]
        self.f = FAM[self.fam]
        self.lo = np.array([b[0] for b in part.x_bounds], float)
        self.hi = np.array([b[1] for b in part.x_bounds], float)
        rng = np.random.default_rng(579_000 + seed)
        self.delta = float(rng.normal(0.0, 0.06))          # FT-1's power offset, unknown to the lab
        self.shift = rng.normal(0.0, 1.0, size=4)           # small per-seed shifts of the optimum's location
        self.rng = np.random.default_rng(579_500 + seed)    # measurement noise
        self.beyond = part.wave != "aerospace"
        if self.beyond:                                     # the next wave's own streams (issue 588), so #568's
            xr = np.random.default_rng(588_000 + seed)      # parts' streams are untouched
            self.pick = float(np.clip(B.PICK_PRIOR + 0.0015 * xr.normal(), 0.002, 0.009))  # I1: O per reuse, wt%
            self.rng_x = np.random.default_rng(588_500 + seed)
            self.seed = int(seed)

    # ------------------------------------------------------------------------------------------ units
    def phys(self, u):
        u = np.clip(np.asarray(u, float), 0.0, 1.0)
        if u.shape[-1] < len(self.lo):                   # a nine-input part read at an eight-input design
            u = np.concatenate([u, np.full(u.shape[:-1] + (len(self.lo) - u.shape[-1],), 0.5)], axis=-1)
        return self.lo + u * (self.hi - self.lo)

    # ------------------------------------------------------------------------------------------ node 0: CALPHAD
    def calphad(self, u):
        """Freezing range (K) and a hot-cracking index in [0, 1] from composition (columns 0-2)."""
        x = self.phys(np.atleast_2d(u))
        a, b, c = x[:, 0], x[:, 1], x[:, 2]
        fam, f = self.fam, self.f
        if fam == "IN625":            # Nb, C, Si: segregation of Nb into Laves, C and Si widen the range
            dT = f["dT0"] + 18.0 * (a - 3.15) + 260.0 * (b - 0.01) + 55.0 * (c - 0.05)
        elif fam == "TI64":           # Al, V, O: a narrow range
            dT = f["dT0"] + 3.0 * (a - 5.5) + 2.0 * (b - 3.5) + 20.0 * (c - 0.06)
        elif fam == "COCR":           # Cr, Mo, C: carbides widen it
            dT = f["dT0"] + 2.0 * (a - 27.0) + 6.0 * (b - 5.0) + 190.0 * (c - 0.02)
        elif fam == "IN718":          # Nb, C, Si: Nb's Laves segregation, C and Si widen the range
            dT = f["dT0"] + 22.0 * (a - 4.75) + 260.0 * (b - 0.01) + 60.0 * (c - 0.05)
        elif fam == "GPNI":           # Al+Ti, Hf, C: Hf and C widen the range; strain-age cracking below
            dT = f["dT0"] + 4.0 * (a - 4.0) + 25.0 * b + 100.0 * (c - 0.02)
        elif fam == "SS316":          # C, Mo, Si: a narrow range
            dT = f["dT0"] + 120.0 * (a - 0.04) + 4.0 * (b - 2.0) + 12.0 * (c - 0.3)
        else:                         # Si, Mg, Cu: Si toward the eutectic narrows it, Cu (319) widens it sharply
            dT = f["dT0"] + 4.5 * (11.0 - a) + 30.0 * (c - 0.0) + 40.0 * (b - 0.2)
        crack = sig((dT - f["crack_mid"]) / f["crack_w"])
        if fam == "GPNI":             # strain-age cracking rises with the gamma-prime fraction (about 9.5 % per wt%)
            gp = 9.5 * a - 12.0
            crack = 1.0 - (1.0 - crack) * (1.0 - sig((gp - 52.0) / 4.0))
        return np.stack([dT, crack], axis=1)

    # ------------------------------------------------------------------------------------------ node 1: atomize
    def atomize(self, u, dT):
        """Atomizer yield (fraction of the charge that becomes powder of any size) and D50 (um), from the melt
        superheat (column 3). DAL's rePOWDER record (atomizer-runs/runs.csv, PR 481): bronze about 75-91 % of the
        charge under 250 um; the aluminum lots coarse, D50 84-161 um by SEM. Hotter melts atomize finer; the yield
        peaks at a superheat that grows with the freezing range."""
        x = self.phys(np.atleast_2d(u))
        s = x[:, 3]
        s_star = self.f["s0"] + 0.8 * dT + 8.0 * self.shift[0]
        y = self.f["ymax"] * np.exp(-((s - s_star) / 120.0) ** 2)
        d50 = 128.0 - 0.42 * (s - 50.0) + 0.12 * dT
        return np.stack([y, d50], axis=1)

    # ------------------------------------------------------------------------------------------ node 2: sieve
    def sieve(self, u, y, d50):
        """Usable fraction (15-53 um, as a fraction of the charge) and oxygen (wt%) after sieving. At D50 84 um this
        gives about 5 % of the charge, DAL's aluminum record (1.6-11.7 % in 15-63 um, PR 481)."""
        x = self.phys(np.atleast_2d(u))
        usable = y * np.exp(-((d50 - 38.0) / 28.0) ** 2)
        pick = self.f["o_pick"] * (38.0 / np.maximum(d50, 10.0)) * (1.0 + 0.5 * sig((x[:, 3] - 190.0) / 25.0))
        base = x[:, 2] if self.fam == "TI64" else self.f["o_base"] * np.ones(len(x))
        return np.stack([usable, base + pick], axis=1)

    # ------------------------------------------------------------------------------------------ node 3: print
    def energy(self, u):
        x = self.phys(np.atleast_2d(u))
        P = x[:, 4] * (1.0 + self.delta)
        v, h = x[:, 5], x[:, 6] / 1000.0
        E = P / (v * h * LAYER_MM)
        w = self.f["w0"] * np.sqrt(np.maximum(P, 1.0) / 100.0) * np.sqrt(500.0 / v)     # melt-pool width, um
        return E, w, x[:, 6]

    def print_(self, u, crack, usable, oxy):
        """Relative density (%) and a defect index in [0, 1] (cracks plus porosity defects) of FT-1 coupons."""
        f = self.f
        E, w, h_um = self.energy(u)
        e_lo = f["e_lo"] * (1.0 + 0.04 * self.shift[1])
        e_hi = f["e_hi"] * (1.0 + 0.04 * self.shift[2])
        lof = 9.0 * np.maximum(0.0, (e_lo - E) / e_lo) ** 1.3
        key = 7.0 * np.maximum(0.0, (E - e_hi) / e_hi) ** 1.5
        hatch = 5.0 * np.maximum(0.0, h_um / (0.85 * w) - 1.0) ** 1.2
        o_ref = O_REF[self.fam]
        oxp = 0.6 * np.maximum(0.0, oxy / o_ref - 1.0)
        powder = 0.0 * usable
        por = lof + key + hatch + oxp + powder + 0.08
        dens = 100.0 - np.minimum(por, 15.0)
        defects = np.clip(0.85 * crack * (E / e_hi) ** 0.8 + 0.03 * (lof + hatch) + 0.02 * key, 0.0, 1.0)
        return np.stack([dens, defects], axis=1)

    # ------------------------------------------------------------------------------------------ node 4: heat
    def hip_on(self, u):
        T = self.phys(np.atleast_2d(u))[:, 7]
        return (T >= self.f["hip"]) if self.f["hip"] else np.zeros(len(T), bool)

    def heat(self, u, dens, defects, oxy):
        """Hardness (HV) and the fraction of porosity a HIP closes (0 without HIP)."""
        x = self.phys(np.atleast_2d(u))
        T = x[:, 7]
        fam = self.fam
        if fam == "IN625":
            hv = 300.0 - 80.0 * sig((T - 1040.0) / 35.0) + 18.0 * (x[:, 0] - 3.65) + 250.0 * (x[:, 1] - 0.03) \
                + 10.0 * (x[:, 2] - 0.2)
        elif fam == "TI64":
            hv = 375.0 - 55.0 * sig((T - 840.0 - 6.0 * self.shift[3]) / 40.0) + 230.0 * (oxy - 0.13) \
                + 8.0 * (x[:, 0] - 6.1) + 3.0 * (x[:, 1] - 4.0)
        elif fam == "COCR":
            hv = 430.0 - 70.0 * sig((T - 1120.0) / 35.0) + 150.0 * (x[:, 2] - 0.15) + 8.0 * (x[:, 1] - 6.0)
        elif fam == "IN718":          # solution and double age: above about 1060 C grains grow and yield falls
            hv = 470.0 - 60.0 * sig((T - 1060.0 - 6.0 * self.shift[3]) / 40.0) + 28.0 * (x[:, 0] - 5.1) \
                + 150.0 * (x[:, 1] - 0.04) + 8.0 * (x[:, 2] - 0.2)
        elif fam == "GPNI":           # hardness with the gamma-prime fraction; a super-solvus solution coarsens grains
            gp = 9.5 * x[:, 0] - 12.0
            solv = 1150.0 + 18.0 * (x[:, 0] - 4.0)
            hv = 360.0 + 3.0 * (gp - 40.0) + 15.0 * x[:, 1] - 25.0 * sig((T - solv - 4.0 * self.shift[3]) / 15.0)
        elif fam == "SS316":          # as-built cells hard; an anneal above about 1000 C softens them
            hv = 235.0 - 70.0 * sig((T - 1000.0 - 6.0 * self.shift[3]) / 40.0) + 300.0 * (x[:, 0] - 0.06) \
                + 8.0 * (x[:, 1] - 2.5)
        else:
            hv = 125.0 - 50.0 * sig((T - 300.0 - 4.0 * self.shift[3]) / 30.0) + 3.0 * (x[:, 0] - 10.0) \
                + 12.0 * x[:, 2] + 40.0 * (x[:, 1] - 0.35) + 20.0 * sig((T - 505.0) / 8.0)
        closure = np.where(self.hip_on(u), 0.9, 0.0)
        return np.stack([hv, closure], axis=1)

    # ------------------------------------------------------------------------------------------ properties
    def props(self, u, dT, crack, usable, oxy, dens, defects, hv, closure):
        """Every property the part could need: ys (MPa), el (%), s_1e7 (MPa), el_77k (%), thermal (MPa or W/m-K), and
        thermal2, a second hot temperature (MPa; P3 only)."""
        x = self.phys(np.atleast_2d(u))
        T = x[:, 7]
        fam = self.fam
        p_eff = (100.0 - dens) * (1.0 - closure)
        d = defects
        if fam == "IN625":
            ys = 2.35 * hv - 12.0 * p_eff
            el = 22.0 + 28.0 * sig((T - 1040.0) / 35.0) - 120.0 * np.maximum(0.0, x[:, 1] - 0.05) - 18.0 * d \
                - 1.2 * p_eff
            fat = 0.45 * (ys + 380.0) * np.exp(-0.30 * p_eff - 1.8 * d)
            cryo = 0.95 * el - 25.0 * d
            therm = HOT_IN625_538 * ys + 40.0 * (x[:, 0] - 3.15)          # yield at 538 C (0.62 at 650 C before)
            therm2 = therm
        elif fam == "TI64":
            ys = 2.55 * hv - 18.0 * p_eff
            el = 7.0 + 9.0 * sig((T - 840.0 - 6.0 * self.shift[3]) / 40.0) - 60.0 * np.maximum(0.0, oxy - 0.12) \
                - 12.0 * d - 1.5 * p_eff
            fat = 0.58 * (ys + 80.0) * np.exp(-0.35 * p_eff - 1.5 * d)
            cryo = 0.8 * el - 40.0 * np.maximum(0.0, oxy - 0.13)
            therm = 0.62 * ys
            therm2 = therm
        elif fam == "COCR":
            ys = 1.9 * hv - 15.0 * p_eff
            el = 6.0 + 14.0 * sig((T - 1120.0) / 35.0) - 25.0 * np.maximum(0.0, x[:, 2] - 0.20) - 15.0 * d \
                - 1.5 * p_eff
            fat = FAT_COCR_650 * 0.42 * (ys + 250.0) * np.exp(-0.30 * p_eff - 1.8 * d)   # at 650 C (RT before)
            cryo = 0.7 * el
            therm = HOT_COCR[0] * ys + 300.0 * (x[:, 2] - 0.02)            # yield at 870 C (0.40 at 760 C before)
            therm2 = HOT_COCR[1] * ys + 300.0 * (x[:, 2] - 0.02)           # yield at 650 C
        elif fam == "IN718":
            ys = 2.45 * hv - 14.0 * p_eff
            el = 10.0 + 14.0 * sig((T - 1060.0 - 6.0 * self.shift[3]) / 40.0) \
                - 120.0 * np.maximum(0.0, x[:, 1] - 0.06) - 18.0 * d - 1.2 * p_eff
            fat = 0.55 * (ys + 120.0) * np.exp(-0.30 * p_eff - 1.8 * d)        # LCF at 650 C, 10^4 cycles (E1)
            cryo = 0.9 * el
            therm = 0.80 * ys
            therm2 = therm
            p_open = (100.0 - dens) * (1.0 - 0.5 * closure)                    # surface-connected pores stay open
            oxid = 1.30 + 0.6 * (x[:, 0] - 5.1) - 2.0 * (x[:, 2] - 0.2) + 0.08 * p_open + 1.5 * d   # 950 C, 500 h
            return dict(ys=ys, el=el, fatigue=fat, cryo=cryo, thermal=therm, thermal2=therm2, oxid=oxid)
        elif fam == "GPNI":
            gp = 9.5 * x[:, 0] - 12.0
            solv = 1150.0 + 18.0 * (x[:, 0] - 4.0)
            ss = sig((T - solv - 4.0 * self.shift[3]) / 10.0)                  # super-solvus: about 3x rupture life
            ys = 2.3 * hv - 15.0 * p_eff
            el = 4.0 + 6.0 * sig((T - solv) / 20.0) - 20.0 * d - 1.0 * p_eff
            fat = 0.45 * (ys + 200.0) * np.exp(-0.30 * p_eff - 1.8 * d)
            # log10 rupture hours at 900 C and 200 MPa: gamma prime, the super-solvus solution, Hf and C at grain
            # boundaries, cracks (which cut it hard) and porosity
            creep = 2.35 + 0.025 * (gp - 40.0) + 0.45 * ss + 0.12 * x[:, 1] + 0.8 * np.minimum(x[:, 2], 0.08) \
                - 1.5 * d - 0.05 * p_eff
            return dict(ys=ys, el=el, fatigue=fat, cryo=0.8 * el, thermal=0.7 * ys, thermal2=0.7 * ys, creep=creep)
        elif fam == "SS316":
            ys = 2.3 * hv - 6.0 * p_eff
            el = 30.0 + 25.0 * sig((T - 1000.0) / 40.0) - 10.0 * d - 1.5 * p_eff
            fat = 0.45 * (ys + 150.0) * np.exp(-0.30 * p_eff - 1.8 * d)
            return dict(ys=ys, el=el, fatigue=fat, cryo=el, thermal=0.7 * ys, thermal2=0.7 * ys,
                        uts=1.05 * ys + 190.0)
        else:
            ys = 2.1 * hv - 4.0 * p_eff
            el = 3.0 + 7.0 * sig((T - 300.0 - 4.0 * self.shift[3]) / 30.0) - 0.8 * x[:, 2] - 8.0 * d - 0.8 * p_eff
            fat = 0.30 * (ys + 100.0) * np.exp(-0.30 * p_eff - 1.8 * d)
            cryo = 0.8 * el
            therm = 118.0 + 45.0 * sig((T - 280.0) / 30.0) - 11.0 * x[:, 2] - 2.0 * (x[:, 0] - 9.0) \
                - 25.0 * (x[:, 1] - 0.3) - 1.5 * p_eff
            therm2 = therm
        return dict(ys=ys, el=el, fatigue=fat, cryo=cryo, thermal=therm, thermal2=therm2)

    # ------------------------------------------------------------------------------------------ the part
    def feature(self, u, d50, dens, defects):
        """A part-level margin for the fine features the first article is judged on (fuel gaps, ports, corrugations,
        walls; the RF horn's roughness): finer powder and an energy near the window's middle print them better."""
        E, _, _ = self.energy(u)
        mid = math.sqrt(self.f["e_lo"] * self.f["e_hi"])
        fine = FINE[self.part.id]
        return fine - 0.004 * np.maximum(0.0, d50 - 40.0) - 0.35 * defects - 0.10 * np.abs(np.log(E / mid)) \
            - 0.04 * np.maximum(0.0, self.f["d_need"] - dens)

    # ------------------------------------------------------------------------------------------ everything
    def chain(self, u, reuse=0):
        """Every node's true outputs at designs ``u`` (n x 8, or n x 9 for a part with a geometry input), as a dict
        of arrays. ``reuse`` (I1 only): how many times the build's powder has been reused (oxygen picks up)."""
        u = np.atleast_2d(np.asarray(u, float))
        if self.beyond:
            return self._chain_x(u, reuse)
        c = self.calphad(u)
        a = self.atomize(u, c[:, 0])
        s = self.sieve(u, a[:, 0], a[:, 1])
        p = self.print_(u, c[:, 1], s[:, 0], s[:, 1])
        h = self.heat(u, p[:, 0], p[:, 1], s[:, 1])
        pr = self.props(u, c[:, 0], c[:, 1], s[:, 0], s[:, 1], p[:, 0], p[:, 1], h[:, 0], h[:, 1])
        out = dict(dT=c[:, 0], crack=c[:, 1], yield_=a[:, 0], d50=a[:, 1], usable=s[:, 0], oxy=s[:, 1],
                   dens=p[:, 0], defects=p[:, 1], hv=h[:, 0], closure=h[:, 1], **pr)
        out["feature"] = self.feature(u, a[:, 1], p[:, 0], p[:, 1])
        out["margin"] = self.margin(out)
        return out

    def margins(self, o) -> dict:
        """Each requirement's relative margin ((value - minimum) / minimum) for the outputs ``o``."""
        if self.beyond:
            return self._margins_x(o)
        req = self.part.req
        m = dict(density=(o["dens"] - self.part.density_min) / 1.0 * 0.5, defects=(0.12 - o["defects"]) / 0.12,
                 ys=(o["ys"] - req["tensile_ys"][0]) / req["tensile_ys"][0],
                 el=(o["el"] - req["tensile_el"][0]) / req["tensile_el"][0])
        for k in N.checks(self.part):
            m[k] = (o[k] - req[k][0]) / req[k][0]
        return m

    def margin(self, o):
        """The coupon-level network output the optimizers maximize: the smallest requirement margin."""
        return np.min(np.stack(list(self.margins(o).values()), axis=0), axis=0)

    # ------------------------------------------------------------------------------------------ measurements
    def n(self, sd):
        return self.rng.normal(0.0, 1.0, size=np.shape(sd)) * sd

    def measure_lot(self, u):
        t = self.chain(u)
        y = t["yield_"] + self.n(0.015 + 0.10 * np.clip(1 - t["yield_"] / self.f["ymax"], 0, 1))
        d50 = t["d50"] + self.n(1.2 + 0.03 * np.abs(t["d50"] - 34.0))
        usable = t["usable"] + self.n(0.02 + 0.05 * (1 - t["usable"]))
        oxy = t["oxy"] * np.exp(self.n(0.08 * np.ones_like(t["oxy"])))
        return dict(yield_=np.clip(y, 0.01, 0.95), d50=d50, usable=np.clip(usable, 0.02, 0.98), oxy=oxy,
                    true=dict(yield_=t["yield_"], usable=t["usable"]))

    def measure_coupons(self, u_list, lot_true_u):
        """Density and defects of coupons printed from one lot (the lot's composition and superheat) at several
        (P, v, hatch) settings. ``u_list``: n x 8 designs (their first four columns are the lot's)."""
        t = self.chain(u_list)
        por = 100.0 - t["dens"]
        dens = t["dens"] + self.n(0.04 + 0.12 * por)
        defects = t["defects"] + self.n(0.015 + 0.20 * t["defects"])
        return dict(dens=np.minimum(dens, 100.0), defects=np.clip(defects, 0.0, 1.0))

    def measure_bars(self, u, n_bars=3, lot=None, reuse=0):
        """A bars build at one setting, heat treated at u's temperature: density, defects, hardness and the mean and
        standard deviation of each needed property over ``n_bars`` bars (heteroscedastic scatter)."""
        if self.beyond:
            return self._bars_x(u, n_bars, lot, reuse)
        t = self.chain(u)
        p_eff = (100.0 - t["dens"]) * (1.0 - t["closure"])
        d = t["defects"]
        sd = dict(ys=8.0 + 3.0 * p_eff + 30.0 * d, el=0.4 + 5.0 * d + 0.6 * p_eff,
                  fatigue=t["fatigue"] * (0.04 + 0.30 * d + 0.03 * p_eff),
                  cryo=0.6 + 4.0 * d + 0.5 * p_eff, thermal=np.abs(t["thermal"]) * (0.02 + 0.05 * d),
                  thermal2=np.abs(t["thermal2"]) * (0.02 + 0.05 * d))
        out = dict(dens=t["dens"] + self.n(0.03 + 0.10 * (100.0 - t["dens"])),
                   defects=np.clip(t["defects"] + self.n(0.015 + 0.2 * t["defects"]), 0, 1),
                   hv=t["hv"] + self.n(4.0 + 0.02 * t["hv"]), closure=t["closure"])
        # every property is drawn (the noise stream stays the same whatever the part checks); a second hot
        # temperature only where the part has one, so the other parts' streams are unchanged by it
        for k in ("ys", "el", "fatigue", "cryo", "thermal") + (("thermal2",) if "thermal2" in N.checks(self.part)
                                                                else ()):
            draws = t[k][:, None] + self.rng.normal(0.0, 1.0, size=(len(t[k]), n_bars)) * sd[k][:, None]
            out[k] = draws.mean(axis=1)
            out[k + "_sd"] = draws.std(axis=1, ddof=1) if n_bars > 1 else sd[k]
        out["true_margin"] = t["margin"]
        return out

    def design_values(self, u, n=12, prog=None, n_lots=1):
        """Thread 3's G3, design values in hand: every needed property from ``n`` specimens (the test matrix's
        tensile count). The twin's allowable is G2's rule, the mean less one standard deviation, now from n
        specimens instead of three bars, so a screen that three bars flattered fails here. (A true B-basis value
        sits further below the mean; the requirements here are stand-ins either way.) Returns (measured, true)."""
        t = self.chain(u)
        p_eff = (100.0 - t["dens"]) * (1.0 - t["closure"])
        d = t["defects"]
        sd = dict(ys=8.0 + 3.0 * p_eff + 30.0 * d, el=0.4 + 5.0 * d + 0.6 * p_eff,
                  fatigue=t["fatigue"] * (0.04 + 0.30 * d + 0.03 * p_eff),
                  cryo=0.6 + 4.0 * d + 0.5 * p_eff, thermal=np.abs(t["thermal"]) * (0.02 + 0.05 * d),
                  thermal2=np.abs(t["thermal2"]) * (0.02 + 0.05 * d))
        if self.beyond:
            return self._dv_x(u, n, prog, n_lots)
        n = max(3, int(n))
        base = [(t["dens"] - self.part.density_min) * 0.5, (0.12 - t["defects"]) / 0.12]
        tr, ms = list(base), list(base)
        for k in ["ys", "el"] + N.checks(self.part):
            tr.append(N.allow(self.part, k, t[k], sd[k]))
            x = t[k][:, None] + self.rng.normal(0.0, 1.0, size=(len(t[k]), n)) * sd[k][:, None]
            ms.append(N.allow(self.part, k, x.mean(axis=1), x.std(axis=1, ddof=1)))
        true = np.min(np.stack(tr, axis=0), axis=0)
        meas = np.min(np.stack(ms, axis=0), axis=0)
        return float(meas[0]), float(true[0])

    def coupon_margin(self, m) -> np.ndarray:
        """The measured network output from a bars result ``m`` (G2's rule: every needed property's mean less one
        standard deviation at or above its minimum; density and defects as measured)."""
        parts = [(m["dens"] - self.part.density_min) * 0.5, (0.12 - m["defects"]) / 0.12]
        if self.beyond:
            for k in ["ys", "el"] + N.checks(self.part):
                o = N.of_key(self.part, k)
                parts.append(N.allow(self.part, k, m[o], m[o + "_sd"]))
            return np.min(np.stack(parts, axis=0), axis=0)
        for k in ["ys", "el"] + N.checks(self.part):
            parts.append(N.allow(self.part, k, m[k], m[k + "_sd"]))
        return np.min(np.stack(parts, axis=0), axis=0)

    def first_article(self, u):
        """The FT-1 piece's acceptance result: a margin, measured once (test-to-test scatter grows with defects)."""
        if self.beyond:
            return self._part_x(u, "fa")
        t = self.chain(u)
        true = np.minimum(t["feature"], t["margin"] + 0.05)
        sd = 0.03 + 0.2 * t["defects"]
        return float((true + self.n(sd))[0]), float(true[0])

    def qualification(self, u):
        """The qualification campaign's outcome on the frozen process: pass if the part-level margin is positive.
        Part-to-part scatter (0.04) and test scatter that grows with defects."""
        if self.beyond:
            return self._part_x(u, "qual")
        t = self.chain(u)
        true = np.minimum(t["feature"] + 0.02, t["margin"] + 0.03)
        sd = 0.04 + 0.25 * t["defects"]
        return float((true + self.n(sd))[0]), float(true[0])

    # ============================================================================================ the next wave
    # (byu-vcl issue 588). Everything below runs only for the six parts outside aerospace (``self.beyond``), on
    # their own random streams, so #568's six run exactly as before.
    def _lim(self, w):
        """FT-1's strut and wall limit (mm) at melt-pool width ``w`` (um): about 0.4 mm at its usual settings
        (PRINT_FIRST's estimate), scaling with the melt pool."""
        return B.STRUT_LIM * (np.asarray(w, float) / B.W_REF)

    def _chain_x(self, u, reuse=0):
        c = self.calphad(u)
        a = self.atomize(u, c[:, 0])
        s = self.sieve(u, a[:, 0], a[:, 1])
        oxy0 = s[:, 1]
        pid = self.part.id
        oxy = oxy0 + (self.pick * np.asarray(reuse, float) if pid == "I1-interbody-cage" else 0.0)
        p = self.print_(u, c[:, 1], s[:, 0], oxy)
        h = self.heat(u, p[:, 0], p[:, 1], oxy)
        pr = self.props(u, c[:, 0], c[:, 1], s[:, 0], oxy, p[:, 0], p[:, 1], h[:, 0], h[:, 1])
        out = dict(dT=c[:, 0], crack=c[:, 1], yield_=a[:, 0], d50=a[:, 1], usable=s[:, 0], oxy=oxy, oxy0=oxy0,
                   dens=p[:, 0], defects=p[:, 1], hv=h[:, 0], closure=h[:, 1], **pr)
        out["o_R"] = oxy0 + B.R_REUSE * self.pick
        out.update(self._extras(u, out))
        x8 = self.phys(u)[:, 8] if len(self.lo) > 8 else None
        B.derive(pid, out, x8)
        if any(n.stage == "print" for n in self.part.xnodes):
            # a part with its own print-geometry node (E1's holes, I1's and N1's struts, N2's wall): that node carries
            # the melt pool's and the energy's effect on the fine features, so the part-level check keeps only the
            # printed powder, the defects and the density (PR 580's proxy, without its energy term)
            d50p = np.clip(20.0 + 0.25 * (a[:, 1] - 20.0), 20.0, 45.0)
            out["feature"] = FINE[pid] - 0.004 * np.maximum(0.0, d50p - 40.0) - 0.35 * p[:, 1] \
                - 0.04 * np.maximum(0.0, self.f["d_need"] - p[:, 0])
        else:
            out["feature"] = self.feature(u, a[:, 1], p[:, 0], p[:, 1])
        out["margin"] = self.margin(out)
        return out

    def _extras(self, u, o):
        """The part's own nodes (true values; ``*_sg`` are their true scatters)."""
        pid = self.part.id
        x = self.phys(u)
        E, w, _ = self.energy(u)
        # the printed powder's median: the 15-53 um sieve cut, a little coarser when the atomized powder is
        d50 = np.clip(20.0 + 0.25 * (o["d50"] - 20.0), 20.0, 45.0)
        d = o["defects"]
        ex = {}
        if pid == "E1-h2-burner":       # holes of 250 um and 0.4 mm bores: CAD diameter less what the melt fills in
            mid = math.sqrt(self.f["e_lo"] * self.f["e_hi"])
            shrink = 0.0006 * (w - 60.0) + 0.0012 * np.maximum(d50 - 20.0, 0.0) + 0.04 * np.maximum(E / mid - 1.0, 0)
            mu = x[:, 8] - shrink
            sg = 0.008 + 0.00025 * np.maximum(d50, 5.0) + 0.05 * d
            frac = norm.cdf((0.30 - mu) / sg) - norm.cdf((0.20 - mu) / sg)
            bore = norm.cdf((mu + 0.15 - 0.33) / (1.5 * sg))
            ex.update(holes=frac * bore, hole_mu=mu)
        elif pid in ("I1-interbody-cage", "N1-debris-filter"):   # struts: nominal plus adhered powder and spill
            dn = x[:, 8]
            pb = sig((self._lim(w) - dn) / 0.03)                 # struts below FT-1's limit break or go missing
            dp = dn + 0.45 * d50 / 1000.0 + 0.6 * np.maximum(0.0, w / 1000.0 - 0.8 * dn)
            ex.update(r_strut=dp / dn * (1.0 - 0.5 * pb), p_break=pb,
                      r_strut_sg=(0.010 + 0.0005 * np.maximum(d50, 5.0) + 0.08 * d) / dn + 0.3 * pb)
            if pid == "I1-interbody-cage":                     # Gibson-Ashby with a roughness and breakage knockdown
                rho = 0.40 * ex["r_strut"] ** 2
                rough = 1.0 - 0.9 * (d50 / 1000.0) / dp
                ex["lat_fat"] = 0.30 * rho ** 1.5 * o["fatigue"] * rough * (1.0 - pb) ** 3
        elif pid == "N2-irradiation-capsule":                  # walls: thin walls below FT-1's limit print porous
            tn = x[:, 8]
            tp = tn + 0.4 * d50 / 1000.0 + 0.8 * np.maximum(0.0, w / 1000.0 - tn)
            pw = (100.0 - o["dens"]) + 6.0 * sig((self._lim(w) - tn) / 0.03)
            teff = np.maximum(tp * (1.0 - 3.0 * pw / 100.0) - 0.025, 0.01)
            ex.update(r_wall=tp / tn, r_wall_sg=(0.008 + 0.0004 * np.maximum(d50, 5.0) + 0.10 * d) / tn,
                      burst=2.0 * teff * o["uts"] / B.N2_OD)
        elif pid == "I3-patient-specific":                     # warp of the worst-case plate after stress relief
            mid = math.sqrt(self.f["e_lo"] * self.f["e_hi"])
            T = x[:, 7]
            ex["dev"] = 0.05 + 0.10 * np.maximum(0.0, E / mid - 0.9) + 0.08 * (1.0 - sig((T - 700.0) / 40.0)) \
                + 0.3 * d + 0.0015 * np.maximum(d50 - 20.0, 0.0)
        return ex

    def _sd_x(self, t):
        """True scatter of every output a bars set or a design-value specimen reads (heteroscedastic)."""
        p_eff = (100.0 - t["dens"]) * (1.0 - t["closure"])
        d = t["defects"]
        sd = dict(ys=8.0 + 3.0 * p_eff + 30.0 * d, el=0.4 + 5.0 * d + 0.6 * p_eff,
                  fatigue=t["fatigue"] * (0.04 + 0.30 * d + 0.03 * p_eff),
                  cryo=0.6 + 4.0 * d + 0.5 * p_eff, thermal=np.abs(t["thermal"]) * (0.02 + 0.05 * d),
                  thermal2=np.abs(t["thermal2"]) * (0.02 + 0.05 * d))
        if "oxid" in t:
            sd["oxid"] = 0.06 + 0.10 * t["oxid"] * (0.5 + 2.0 * d)
        if "creep" in t:
            sd["creep"] = 0.08 + 0.5 * d
        if "holes" in t:
            sd["holes"] = np.sqrt(np.clip(t["holes"] * (1.0 - t["holes"]), 1e-4, None) / 342.0) + 0.005
        if "r_strut" in t:
            sd["r_strut"] = t["r_strut_sg"]
        if "lat_fat" in t:
            sd["lat_fat"] = t["lat_fat"] * (0.06 + 0.4 * d + 0.3 * t["p_break"])
        if "r_wall" in t:
            sd["r_wall"] = t["r_wall_sg"]
        if "burst" in t:
            sd["burst"] = t["burst"] * (0.03 + 0.3 * d)
        if "dev" in t:
            sd["dev"] = 0.012 + 0.05 * d
        sd["o_R"] = 0.004 + 0.04 * t["o_R"]
        return sd

    def lot_effect(self, key, lot, scale=1.0):
        """A lot's offset on an output (standard normal times ``scale``), fixed per seed, output and lot, whatever
        the order of the draws (E2: across powder lots and heat treatments)."""
        k = {"creep": 1, "ys": 2}.get(key, 9)
        return scale * float(np.random.default_rng([588_300, self.seed, k, int(lot)]).normal())

    def _bars_x(self, u, n_bars=3, lot=None, reuse=0):
        pid = self.part.id
        t = self.chain(u, reuse=reuse)
        sd = self._sd_x(t)
        rg = self.rng
        out = dict(dens=t["dens"] + self.n(0.03 + 0.10 * (100.0 - t["dens"])),
                   defects=np.clip(t["defects"] + self.n(0.015 + 0.2 * t["defects"]), 0, 1),
                   hv=t["hv"] + self.n(4.0 + 0.02 * t["hv"]), closure=t["closure"])
        i3 = pid == "I3-patient-specific"
        if i3:                                   # every part its own lot: a build's own offsets (I3)
            out["dens"] = out["dens"] + 0.10 * self.rng_x.normal()
            lot_ys, lot_dev = 15.0 * self.rng_x.normal(), 0.015 * self.rng_x.normal()
        for k in ("ys", "el"):
            draws = t[k][:, None] + rg.normal(0.0, 1.0, size=(len(t[k]), n_bars)) * sd[k][:, None]
            if i3 and k == "ys":
                draws = draws + lot_ys
            out[k] = draws.mean(axis=1)
            out[k + "_sd"] = draws.std(axis=1, ddof=1)
        for k in ("fatigue", "oxid", "lat_fat", "burst"):
            if k in B.GP_OUTS[pid]:
                draws = t[k][:, None] + rg.normal(0.0, 1.0, size=(len(t[k]), n_bars)) * sd[k][:, None]
                out[k] = draws.mean(axis=1)
                out[k + "_sd"] = draws.std(axis=1, ddof=1)
        if "holes" in B.GP_OUTS[pid]:            # CT of one tip: 342 holes, binomial, and the mean hole diameter
            out["holes"] = np.clip(rg.binomial(342, np.clip(t["holes"], 0, 1)) / 342.0 + self.n(0.005 + 0 * t["holes"]),
                                   0.0, 1.0)
            out["holes_sd"] = sd["holes"]
            out["hole_mu"] = t["hole_mu"] + self.n(0.004 + 0 * t["hole_mu"])
        for k in ("r_strut", "r_wall"):          # CT of 30 struts or 8 wall sections: mean and scatter
            if k in B.GP_OUTS[pid]:
                m = 30 if k == "r_strut" else 8
                draws = t[k][:, None] + rg.normal(0.0, 1.0, size=(len(t[k]), m)) * sd[k][:, None]
                out[k] = draws.mean(axis=1)
                out[k + "_sd"] = draws.std(axis=1, ddof=1)
        if "dev" in B.GP_OUTS[pid]:
            out["dev"] = t["dev"] + lot_dev + self.n(0.01 + 0 * t["dev"])
            out["dev_sd"] = sd["dev"] + 0 * t["dev"]
        if "creep" in B.GP_OUTS[pid]:            # three rupture specimens, stopped at the cap: censored there
            lot_e = self.lot_effect("creep", -1 if lot is None else lot, 0.10)
            L = t["creep"][:, None] + lot_e + rg.normal(0.0, 1.0, size=(len(t["creep"]), 3)) * sd["creep"][:, None]
            cap = math.log10(B.CREEP_CAP_H)
            Lc = np.minimum(L, cap)
            out["creep"] = Lc.mean(axis=1)
            out["creep_sd"] = Lc.std(axis=1, ddof=1)
            out["creep_L"] = L[0].tolist()
            out["creep_cens"] = bool(np.any(L[0] > cap))
            out["creep_h"] = float(np.max(10.0 ** Lc[0]))
        if pid == "I1-interbody-cage":           # chemistry of the build (its powder reused ``reuse`` times)
            out["o_build"] = t["oxy"] * np.exp(self.n(0.05 + 0 * t["oxy"]))
            out["reuse"] = int(reuse)
        out["true_margin"] = t["margin"]
        return out

    def derive_meas(self, m, u, pick_est=None):
        """The derived checks from a bars result ``m`` (dict of one-element arrays or floats), as the lab computes
        them: the parts' public design rules on the measured geometry, and (I1) the build's oxygen projected to
        R_REUSE reuses at the lab's estimate of the pickup."""
        pid = self.part.id
        x8 = float(self.phys(np.asarray(u, float)[None, :])[0, 8]) if len(self.lo) > 8 else None
        o = {k: np.atleast_1d(np.asarray(v, float)) for k, v in m.items() if not isinstance(v, (list, bool, str))}
        sd = {k[:-3]: o[k] for k in o if k.endswith("_sd")}
        B.derive(pid, o, x8, sd)
        if pid == "I1-interbody-cage":
            pk = B.PICK_PRIOR if pick_est is None else pick_est
            o["o_R"] = B.o_r(o["o_build"], m.get("reuse", 0), pk)
            o["o_R_sd"] = 0.004 + 0.04 * o["o_R"] + 0.0005 * (B.R_REUSE - m.get("reuse", 0))   # oxygen's scatter
            # and a small allowance for the projection (the reuse study, thread 3's I1-P03, pins it down at G2)
        return o

    def _margins_x(self, o) -> dict:
        req = self.part.req
        m = dict(density=(o["dens"] - self.part.density_min) / 1.0 * 0.5, defects=(0.12 - o["defects"]) / 0.12,
                 ys=(o["ys"] - req["tensile_ys"][0]) / req["tensile_ys"][0],
                 el=(o["el"] - req["tensile_el"][0]) / req["tensile_el"][0])
        for k in N.checks(self.part):
            m[k] = N.margin1(self.part, k, o[N.of_key(self.part, k)])
        return m

    def _dv_x(self, u, n=12, prog=None, n_lots=1):
        """G3 for the next wave: the design values from ``n`` specimens over the program's ``n_lots`` lots, with
        E2's rupture specimens censored at 10,000 h and a lot effect per lot, I1's on powder reused R_REUSE times, and
        I3's with every specimen its own lot. Returns (measured, true)."""
        pid = self.part.id
        reuse = B.R_REUSE if pid == "I1-interbody-cage" else 0
        t = self.chain(u, reuse=reuse)
        sd = self._sd_x(t)
        n = max(3, int(n))
        base = [(t["dens"] - self.part.density_min) * 0.5, (0.12 - t["defects"]) / 0.12]
        tr, ms = list(base), list(base)
        for k in ["ys", "el"] + N.checks(self.part):
            o = N.of_key(self.part, k)
            s_ = sd.get(o, 0.0 * t[o])
            if pid == "I3-patient-specific" and o in ("ys", "dev"):
                s_ = np.sqrt(s_ ** 2 + {"ys": 15.0, "dev": 0.015}[o] ** 2)
            tr.append(N.allow(self.part, k, t[o], s_))
            x = t[o][:, None] + self.rng.normal(0.0, 1.0, size=(len(t[o]), n)) * np.asarray(s_)[..., None]
            if o == "creep":
                lots = [self.lot_effect("creep", 10_000 + 100 * int(prog or 0) + j, 0.10) for j in range(n_lots)]
                x = x + np.array([lots[i % n_lots] for i in range(n)])[None, :]
                x = np.minimum(x, math.log10(B.CREEP_DV_CAP_H))
            ms.append(N.allow(self.part, k, x.mean(axis=1), x.std(axis=1, ddof=1)))
        true = np.min(np.stack(tr, axis=0), axis=0)
        meas = np.min(np.stack(ms, axis=0), axis=0)
        return float(meas[0]), float(true[0])

    def _part_x(self, u, what):
        """First article (``fa``) and the qualification unit (``qual``): as for #568's parts, with I1's unit on
        powder at its reuse limit and I3's piece its own lot."""
        pid = self.part.id
        t = self.chain(u, reuse=B.R_REUSE if (pid == "I1-interbody-cage" and what == "qual") else 0)
        if what == "fa":
            true = np.minimum(t["feature"], t["margin"] + 0.05)
            sd = 0.03 + 0.2 * t["defects"]
        else:
            true = np.minimum(t["feature"] + 0.02, t["margin"] + 0.03)
            sd = 0.04 + 0.25 * t["defects"]
        if pid == "I3-patient-specific":         # the piece's own lot: its warp offset against the envelope
            sd = np.sqrt(sd ** 2 + (0.015 / 0.15) ** 2)
        return float((true + self.n(sd))[0]), float(true[0])

    def patient_yield(self, u, n=B.ENV_PARTS):
        """I3 after G4: ``n`` patient parts, each its own lot and its own geometry (thickness 1-3 mm, thinner warps
        more), checked against the envelope (profile deviation at most 0.15 mm). The parts and their lots are the
        same for every arm at a seed. Returns (share passing, the expected share)."""
        t = self.chain(np.atleast_2d(u))
        rg = np.random.default_rng([588_700, self.seed])
        thick = rg.uniform(1.0, 3.0, size=n)
        g = 1.5 - 0.25 * (thick - 1.0)
        lot = rg.normal(0.0, 0.02, size=n)
        meas = rg.normal(0.0, 0.01, size=n)
        dev = float(t["dev"][0]) * g + lot + meas
        ok = (dev <= self.part.req["env"][0]) & (float(t["margin"][0]) + 0.05 > 0)
        exp = norm.cdf((self.part.req["env"][0] - float(t["dev"][0]) * g) / math.hypot(0.02, 0.01)).mean()
        return float(ok.mean()), float(exp)
