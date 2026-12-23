"""The six anchor parts and their function networks (byu-vcl issue 579, thread 5 of DAL issue 568).

Each part gets a network in the shape of FLAIME's (DAL ``benchmarks/partial_kgfn/dag.py``, ported from
frazier-lab/partial_kgfn: a DAG given by each node's parent nodes, plus the design inputs each node reads and its
cost), grown from composition to qualification:

    composition (CALPHAD)  ->  powder (dose, press, atomize | sieve, PSD, oxygen)  ->  print (FT-1 process window)
      ->  heat treatment  ->  properties (tensile, fatigue, cryo, thermal; the ones the part needs)
      ->  part-level tests (first article, then qualification)  ->  value (volume x price, thread 1)

The design has eight inputs, all scaled to [0, 1] (``Part.x_names``, ``Part.x_bounds``): three composition knobs
inside or near the alloy's specification, the atomizer's melt superheat, FT-1's laser power, scan speed and hatch
spacing, and the heat-treatment temperature.

**What is a placeholder.** The values (annual volume and unit price) wait for thread 1's ``market/part_volumes.csv``
and the gates and their tests wait for thread 3's ``qualification/test_matrix.csv`` (both in digital-alloy-lab).
Until a file lands, ``twin.parts6.sources`` keeps the labeled placeholders below and records which was used. The
property minima are typical published specification minima for each alloy (cited per row), not thread 3's numbers.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

# --------------------------------------------------------------------------------------------- FLAIME's DAG class


class DAG:
    """Directed acyclic graph of a function network, as FLAIME's ``benchmarks/partial_kgfn/dag.py`` (MIT, from
    frazier-lab/partial_kgfn): ``parent_nodes[k]`` lists node k's parents."""

    def __init__(self, parent_nodes: list[list[int]]) -> None:
        self.parent_nodes = parent_nodes
        self.n_nodes = len(parent_nodes)
        self.root_nodes = [k for k in range(self.n_nodes) if len(parent_nodes[k]) == 0]

    def get_n_nodes(self) -> int:
        return self.n_nodes

    def get_parent_nodes(self, k: int) -> list[int]:
        return self.parent_nodes[k]

    def get_root_nodes(self) -> list[int]:
        return self.root_nodes


# --------------------------------------------------------------------------------------------- stages and nodes
STAGES = ("composition", "powder", "print", "heat", "properties", "part")
STAGE_LABEL = {"composition": "Composition", "powder": "Powder", "print": "Print (FT-1)",
               "heat": "Heat treatment", "properties": "Properties", "part": "Part tests and gates"}


@dataclass
class Node:
    key: str
    title: str
    stage: str
    parents: tuple            # parent node keys
    inputs: tuple             # indices into the eight design inputs
    outputs: tuple            # names of the node's measured outputs
    steps: tuple              # ((twin role, hours), ...) booked on round 6's facility, in order
    usd: float                # direct cost of one evaluation (fees, consumables, metal), before the facility's fees
    note: str = ""


@dataclass
class Gate:
    key: str
    title: str
    node: str                 # the node whose result decides it
    rule: str                 # what has to be measured
    tests: str                # the tests, as listed (placeholder until thread 3)
    source: str = "placeholder until thread 3's qualification/test_matrix.csv"


@dataclass
class Part:
    id: str
    name: str
    folder: str
    material: str
    family: str               # 'al' or 'hot': which of the twin's two crucible families the atomizer uses
    role: str
    ft1_piece: str
    bed: str
    x_names: tuple
    x_units: tuple
    x_bounds: tuple
    needs: tuple              # property nodes the part's qualification needs
    req: dict                 # property -> (minimum, unit, source)
    density_min: float        # FT-1 coupons, % of theoretical
    volume_per_yr: float      # placeholder until thread 1
    price_usd: float          # placeholder until thread 1
    value_source: str
    accept_tests: str
    qual_tests: str
    qual_days: float          # placeholder: calendar days the qualification campaign takes once a part is frozen
    accept_days: float        # placeholder: first-article tests
    qual_usd: float
    accept_usd: float
    facts: str = ""
    extra: dict = field(default_factory=dict)
    # the next wave (byu-vcl issue 588): checks beyond tensile, fatigue, cryo and thermal, the part's own nodes, and
    # which wave the part belongs to. Empty for #568's six, so their networks and campaigns are as they were
    xchecks: tuple = ()
    xnodes: tuple = ()
    wave: str = "aerospace"

    @property
    def d(self) -> int:
        """How many design inputs: 8 for #568's six; 9 where a part adds a geometry input (column 8)."""
        return len(self.x_bounds)


PH1 = "placeholder until thread 1's market/part_volumes.csv"
PH3 = "placeholder until thread 3's qualification/test_matrix.csv"

# ASTM/AMS minima used as the coupon requirements (typical published minima for each alloy; thread 3 replaces them)
REQ_IN625 = {"tensile_ys": (414.0, "MPa", "AMS 5599 annealed IN625 sheet: YS 414 MPa min"),
             "tensile_el": (30.0, "%", "AMS 5599: elongation 30 % min"),
             "fatigue": (240.0, "MPa", "stand-in: 10^7-cycle strength of machined AM IN625, about 0.3 x UTS"),
             "cryo": (25.0, "%", "stand-in: elongation at 77 K (LOX/GH2 service), DAL issue 254"),
             "thermal": (240.0, "MPa", "stand-in: yield strength at 538 C, the injector face (thread 3's P1-M04; "
                         "was 650 C before this rerun)")}
REQ_TI64 = {"tensile_ys": (825.0, "MPa", "ASTM F2924 / F3001 Ti-6Al-4V: YS 825 MPa min"),
            "tensile_el": (10.0, "%", "ASTM F2924: elongation 10 % min"),
            "fatigue": (500.0, "MPa", "stand-in: 10^7-cycle strength of HIPed, machined AM Ti-6Al-4V"),
            "cryo": (8.0, "%", "stand-in: elongation at 77 K"),
            "thermal": (500.0, "MPa", "stand-in: yield strength at 300 C")}
REQ_COCR = {"tensile_ys": (450.0, "MPa", "ASTM F75 / F3213 Co-28Cr-6Mo: YS 450 MPa min"),
            "tensile_el": (8.0, "%", "ASTM F75: elongation 8 % min"),
            "fatigue": (300.0, "MPa", "stand-in: 10^7-cycle strength at 650 C (thread 3's P3-M05, high-cycle fatigue "
                        "at temperature; was room temperature before this rerun)"),
            "cryo": (5.0, "%", "stand-in"),
            "thermal": (300.0, "MPa", "stand-in: yield strength at 870 C (thread 3's P3-M03; one check at 760 C "
                        "before this rerun)"),
            "thermal2": (300.0, "MPa", "stand-in: yield strength at 650 C (thread 3's P3-M03, its second "
                         "temperature); the same minimum as at 870 C, the tip's design stress")}
REQ_ALSI = {"tensile_ys": (180.0, "MPa", "ASTM F3318 AlSi10Mg, stress relieved: YS about 180 MPa (stand-in)"),
            "tensile_el": (6.0, "%", "ASTM F3318, stress relieved: elongation about 6 % (stand-in)"),
            "fatigue": (70.0, "MPa", "stand-in: 10^7-cycle strength under random vibration"),
            "cryo": (4.0, "%", "stand-in"),
            "thermal": (130.0, "W/m-K", "stand-in: thermal conductivity, the horn's thermal stability in TVAC")}

# P5: thread 3 judges the titanium bracket against the aluminum part it replaces (P5-M02 tensile "against the aluminum
# part's design values"; P5-M03 fatigue equivalence, passing when the mean and R90 life are above 80 % of the
# baseline's). The original bracket's alloy is not public (thread 3's README: drawing changes and "stress testing" on a
# corrosion-prone aluminum part), so the baseline is a labeled stand-in: wrought 7075-T6, the common aircraft bracket
# alloy and a corrosion-prone one. Life above 80 % at the same stress is strength above 0.8^|b| of the baseline's at
# the same life, for an S-N slope |b| = 0.09 shared by both (Basquin; stand-in): 0.980. The baseline's R90 strength is
# its mean less 1.2816 standard deviations at a 5 % scatter (stand-in). The twin's rule for every other check, mean
# less one standard deviation at or above the minimum, becomes for this one: the mean at or above 0.980 x 160 MPa and
# the 10th percentile (mean less 1.2816 sd) at or above 0.980 x 160 x (1 - 1.2816 x 0.05) MPa.
AL_BASE = dict(alloy="7075-T6 (stand-in; the original bracket's alloy is not public)", ys=476.0, el=8.0,
               s_1e7=160.0, cv=0.05, life_ratio=0.80, b=0.09)
_EQ = AL_BASE["life_ratio"] ** AL_BASE["b"]
REQ_P5 = {"tensile_ys": (AL_BASE["ys"], "MPa", "stand-in baseline 7075-T6 sheet: YS 69 ksi (476 MPa), the minimum "
                         "commonly quoted for AMS-QQ-A-250/12 at 0.040-0.125 in, not checked against its table "
                         "(thread 3's P5-M02: against the aluminum part's design values)"),
          "tensile_el": (AL_BASE["el"], "%", "stand-in baseline 7075-T6 sheet: elongation 8 % (as above)"),
          "fatigue": (round(_EQ * AL_BASE["s_1e7"], 1), "MPa",
                      "fatigue equivalence (thread 3's P5-M03): mean 10^7-cycle strength at or above 0.8^0.09 = 0.980 "
                      "of the 7075-T6 baseline's 160 MPa (stand-in: about the R.R. Moore value usually quoted for "
                      "7075-T6, 159 MPa at 5 x 10^8 cycles), and the 10th percentile (R90) at or above 0.980 of "
                      "the baseline's R90",
                      dict(r90=round(_EQ * AL_BASE["s_1e7"] * (1.0 - 1.2816 * AL_BASE["cv"]), 1))),
          "cryo": (8.0, "%", "not checked"),
          "thermal": (500.0, "MPa", "not checked")}
Z90 = 1.2816      # the standard normal's 90th percentile: R90 is the mean less Z90 standard deviations

TI_X = (("Al", "V", "O", "superheat", "P", "v", "hatch", "T_ht"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
        ((5.5, 6.75), (3.5, 4.5), (0.06, 0.20), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (600.0, 950.0)))

PARTS = {
    "P1-injector": Part(
        "P1-injector", "NASA 1.2K LOX/GH2 shear-coax injector PC020", "nasa-1-2k-shear-coax-injector-pc020",
        "Inconel 625", "hot", "launch-vehicle propulsion; printed LOX/H2 and LOX/CH4 main injectors",
        "face core, 36 mm, D40 plate (PRINT_FIRST #5)", "D40",
        ("Nb", "C", "Si", "superheat", "P", "v", "hatch", "T_ht"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
        ((3.15, 4.15), (0.01, 0.10), (0.05, 0.50), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (870.0, 1150.0)),
        ("tensile", "fatigue", "cryo", "thermal"), REQ_IN625, 99.5,
        12.0, 60_000.0, PH1,
        "CT of the face core, cold-flow (water) test of the elements, proof pressure 1.5 x Pc (720 psia)",
        "hot fire, LOX/GH2 (the original: 11 mainstage tests, over 7,000 s; catalog row)",
        120.0, 30.0, 150_000.0, 15_000.0,
        "IN625, LPBF, LOX/GH2, 32 elements, Pc 720 psia; first hot fire June 2013, over 7,000 s; 0.35 mm fuel gaps "
        "below FT-1's feature limit (reference-parts 561a5fa)"),
    "P2-tank": Part(
        "P2-tank", "SDL / Velo3D half-ESPA propellant tank", "sdl-velo3d-half-espa-titanium-propellant-tank",
        "Ti-6Al-4V", "hot", "spacecraft propulsion; qualified 2024",
        "wall and vane coupon, T3 plate (PRINT_FIRST #6)", "T3", *TI_X,
        ("tensile", "fatigue"), REQ_TI64, 99.5,
        6.0, 40_000.0, PH1 + " (SDL's own estimate: under $40K in 8 to 12 weeks, catalog row)",
        "CT (0.004 in pixels on the original), proof 600 psi, leak",
        "burst (800 psi held 2 min; SN6 burst at 1,875 psi), pressure cycling 40-400 psi (1,005 cycles), "
        "GEVS random vibration 14.1 Grms on 3 axes",
        90.0, 21.0, 60_000.0, 8_000.0,
        "Ti-6Al-4V on a Velo3D Sapphire; stress relief AMS 2801 (593 C, 2 h), HIP AMS 7028 (900 C, 100 MPa, 2 h); "
        "MEOP 400 psi (reference-parts 561a5fa)"),
    "P3-fuelnozzle": Part(
        "P3-fuelnozzle", "GE LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end)", "ge-leap-fuel-nozzle-tip",
        "CoCr (Co-28Cr-6Mo)", "hot", "aircraft engine, FAA-certified production",
        "Delavan exit end, 34 x 34 x 15 mm on D40 (or the LEAP tip at 0.395x)", "D40",
        ("Cr", "Mo", "C", "superheat", "P", "v", "hatch", "T_ht"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
        ((27.0, 30.0), (5.0, 7.0), (0.02, 0.35), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (900.0, 1220.0)),
        ("tensile", "fatigue", "thermal"), REQ_COCR, 99.5,
        25_000.0, 2_500.0, PH1 + " (volume: the low end of GE's planned 25,000-45,000 a year, catalog row)",
        "CT, flow and spray-pattern test of the exit end, dimensional check of the 0.6 mm ports",
        "thermal cycling and an engine-representative rig test (no part-level data is public)",
        150.0, 30.0, 200_000.0, 12_000.0,
        "LEAP tip: 20 welded parts become 1; FAA type certification 2015; alloy not confirmed (CoCr from GE9X and the "
        "TAPS patent); geometry grade D, so the Delavan exit end is the print proxy (reference-parts 561a5fa)"),
    "P4-pylonbracket": Part(
        "P4-pylonbracket", "Arconic A350 XWB pylon bracket", "a350-xwb-pylon-bracket-arconic",
        "Ti-6Al-4V", "hot", "airframe structure, series production since 2017",
        "0.292x on D40, or a full-size section", "D40", *TI_X,
        ("tensile", "fatigue"), REQ_TI64, 99.5,
        200.0, 3_000.0, PH1,
        "CT, dimensional check, static proof load",
        "static ultimate load and a fatigue spectrum test",
        120.0, 21.0, 120_000.0, 8_000.0,
        "Ti-6Al-4V, LPBF then machined (Arconic, Austin); 'non-load-bearing' per Arconic [S10]; no tests or volume "
        "on record (reference-parts 561a5fa)"),
    "P5-kickbracket": Part(
        "P5-kickbracket", "F-22 cockpit kick-panel bracket", "f22-cockpit-kick-panel-bracket",
        "Ti-6Al-4V (was aluminum)", "hot", "defense sustainment spare (Hill AFB, Dec 2018)",
        "whole part at 0.6x, T3 (PRINT_FIRST #10)", "T3", *TI_X,
        ("tensile", "fatigue"), REQ_P5, 99.5,
        20.0, 1_500.0, PH1,
        "CT, fit check, static load",
        "'stress testing' (no numbers on record), then a fleet trial",
        60.0, 14.0, 40_000.0, 5_000.0,
        "only 'titanium powder' is stated, Ti-6Al-4V assumed; the aluminum original was replaced '80 percent of the "
        "time' (reference-parts 561a5fa)"),
    "P6-horn": Part(
        "P6-horn", "PolarCube 118.75 GHz corrugated feed horn", "polarcube-corrugated-feed-horn-118ghz",
        "AlSi10Mg (toward the 319 family, DAL issue 279)", "al", "space RF; printed smallsat feed horns and waveguides",
        "aperture end, 17 x 17 x 14 mm on D40 (PRINT_FIRST #1)", "D40",
        ("Si", "Mg", "Cu", "superheat", "P", "v", "hatch", "T_ht"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
        ((6.0, 11.0), (0.20, 0.45), (0.0, 3.5), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (200.0, 530.0)),
        ("tensile",), REQ_ALSI, 99.0,
        50.0, 4_000.0, PH1,
        "CT, surface roughness (Ra 3.2 um after bead blast on the original), RF gain at 118.75 GHz "
        "(20.32 dB +/- 0.5 dB on the original, NIST CROMMA range)",
        "GEVS random vibration and thermal-vacuum cycling (none reported for the original), RF pattern after",
        75.0, 21.0, 50_000.0, 6_000.0,
        "AlSi10Mg, cone axis vertical, no supports; corrugations 0.71 mm deep on 0.84 mm pitch; 0.282 mm walls near "
        "FT-1's limit (reference-parts 561a5fa)"),
}

ALTERNATES = {
    "P6-horn": ("trident-ii-d5-connector-backshell", "Trident II D5 connector backshell: aluminum, flown (three test "
                "flights, March 2016), fits D40 or T3 at full size; no qualification numbers"),
    "P2-tank": ("bradford-comet-titanium-brackets", "Bradford Comet bracket: titanium, over 100 brackets in orbit, "
                "GEVS vibration and acceptance tests (no numbers)"),
    "P3-fuelnozzle": ("ge90-94b-t25-sensor-housing", "GE90-94B T25 sensor housing: CoCr (one answer says nickel), FAA "
                      "certified Feb 2015, retrofit to more than 400 engines; best fit 0.227x on D40"),
}


# --------------------------------------------------------------------------------------------- the checks
def checks(part) -> list:
    """The property outputs a part's screen (D2) and design values (G3) check beyond tensile yield and elongation:
    the output of each property node in ``needs``, in a fixed order, and a second hot temperature when the part's
    requirements carry one (``thermal2``: P3's 650 C beside 870 C, thread 3's P3-M03)."""
    out = [k for k in ("fatigue", "cryo", "thermal") if k in part.needs]
    if "thermal" in part.needs and "thermal2" in part.req:
        out.append("thermal2")
    return out + list(part.xchecks)


SCREEN_TEXT = {   # what D2 (three bars) and G3 (thread 3's specimen count) check, for the figures' legends
    "P1-injector": "yield and elongation (AMS 5599), fatigue, elongation at 77 K, yield at 538 C",
    "P2-tank": "yield and elongation (ASTM F2924), fatigue",
    "P3-fuelnozzle": "yield and elongation (ASTM F75), fatigue at 650 C, yield at 870 and 650 C",
    "P4-pylonbracket": "yield and elongation (ASTM F2924), fatigue",
    "P5-kickbracket": "yield and elongation against a 7075-T6 bracket (stand-in); fatigue equivalence: mean and R90 "
                      "at or above 0.98 x the baseline's",
    "P6-horn": "yield and elongation (ASTM F3318)",
}


def req_of(part, k):
    return part.req["tensile_" + k] if k in ("ys", "el") else part.req[k]


def allow(part, k, mean, sd):
    """A check's margin from a measured mean and standard deviation. The twin's rule: the mean less one standard
    deviation at or above the minimum, as a fraction of the minimum. A requirement can carry its own rule (a fourth
    entry): P5's fatigue equivalence needs both the mean at or above its minimum and the 10th percentile (the mean
    less ``Z90`` standard deviations, the R90 strength) at or above the baseline's R90 times the same factor."""
    r = req_of(part, k)
    lo = r[0]
    rule = r[3] if len(r) > 3 else None
    if rule and rule.get("r90"):
        r90 = rule["r90"]
        return np.minimum((mean - lo) / lo, (mean - Z90 * sd - r90) / r90)
    if rule and rule.get("max"):            # an upper limit (issue 588): the mean plus one sd at or below it
        return (lo - (mean + sd)) / rule.get("scale", lo)
    if rule and rule.get("scale"):          # a margin in the rule's own units (log rupture life: decades)
        return (mean - sd - lo) / rule["scale"]
    return (mean - sd - lo) / lo


def rule_of(part, k) -> dict:
    r = req_of(part, k)
    return r[3] if len(r) > 3 else {}


def of_key(part, k) -> str:
    """The output a check reads: itself, unless its rule names another (a band's two sides read one output)."""
    return rule_of(part, k).get("of", k)


def margin1(part, k, val):
    """A check's margin on a value without scatter (the truth's network output): (value - minimum) / minimum, or
    (maximum - value) / maximum for an upper limit, or over the rule's own scale."""
    lo = req_of(part, k)[0]
    rule = rule_of(part, k)
    if rule.get("max"):
        return (lo - val) / rule.get("scale", lo)
    return (val - lo) / rule.get("scale", lo)


# --------------------------------------------------------------------------------------------- the network
def build(part: Part) -> list[Node]:
    """The part's nodes in topological order. Design inputs: 0-2 composition, 3 superheat, 4-6 P, v, hatch, 7 T_ht."""
    hot = part.family == "hot"
    hip = part.material.startswith(("Ti", "Inconel"))
    nodes = [
        Node("calphad", "CALPHAD\nand Scheil", "composition", (), (0, 1, 2), ("freezing_range", "crack_index"),
             (("hpc", 0.5),), 2.0, "solidification range and a hot-cracking index (the twin's thermo layer)"),
        Node("atomize", "Dose, press,\natomize", "powder", ("calphad",), (0, 1, 2, 3), ("yield", "d50"),
             (("doser", 1.25), ("atomizer", 3.4 if hot else 2.2)), 260.0 if hot else 60.0,
             "doser weighs the charge, the vacuum press makes the plug, the ultrasonic atomizer melts it"),
        Node("sieve", "Sieve, PSD,\noxygen", "powder", ("atomize",), (0, 1, 2), ("usable", "oxygen"),
             (("sieve", 1.0), ("psd", 0.5), ("nsl", 0.25)), 150.0,
             "15-53 um cut, laser-diffraction PSD, inert-gas-fusion oxygen (outside)"),
        Node("print", "FT-1 process\nwindow", "print", ("calphad", "sieve"), (4, 5, 6), ("density", "defects"),
             (("ft1", 6.0), ("edm", 0.75), ("density", 0.5)), 180.0 if hot else 90.0,
             "a plate of coupons at nine settings around (P, v, hatch); Archimedes density and an optical defect "
             "count"),
        Node("heat", "Heat treat\n(HIP above " + ("900" if hip else "-") + " C)" if hip else "Heat treat",
             "heat", ("calphad", "print"), (7,), ("hardness", "closure"),
             (("furnace", 6.0), ("prep", 1.0), ("hardness", 0.5)), 60.0,
             "stress relief to solution treatment; HIP for Ti and Ni above its threshold (outside service)"),
        Node("tensile", "Tensile\n(E8)", "properties", ("heat", "print", "sieve"), (), ("ys", "el"),
             (("shop", 2.0), ("tensile", 1.5)), 400.0, "three bars, machined"),
    ]
    if "fatigue" in part.needs:
        eq = len(part.req["fatigue"]) > 3 and bool(part.req["fatigue"][3].get("r90"))
        hot_fat = part.id == "P3-fuelnozzle"
        nodes.append(Node("fatigue", "Fatigue\n(" + ("equivalence" if eq else "E466, 650 C" if hot_fat else "E466")
                          + ")", "properties", ("tensile", "print"), (), ("s_1e7",),
                          (("shop", 2.0), ("fatigue", 60.0)), 1800.0,
                          "fatigue equivalence to the aluminum baseline (mean and R90), outside servo-hydraulic frames"
                          if eq else "staircase at 10^7 cycles at 650 C, outside servo-hydraulic frames" if hot_fat
                          else "staircase at 10^7 cycles, outside servo-hydraulic frames"))
    if "cryo" in part.needs:
        nodes.append(Node("cryo", "Cryo tensile\n(77 K)", "properties", ("tensile", "sieve"), (), ("el_77k",),
                          (("shop", 2.0), ("cryo", 3.0)), 900.0, "LN2 bath on a tensile frame (DAL issue 254)"))
    if "thermal" in part.needs:
        al = part.family == "al"
        two = "thermal2" in checks(part)
        temps = {"P1-injector": "538 C", "P3-fuelnozzle": "650, 870 C"}.get(part.id, "")
        nodes.append(Node("thermal", ("Thermal\n(conductivity)" if al else "Hot tensile\n(" + (temps or "hot") + ")"),
                          "properties", ("heat", "calphad"), (),
                          ("k_th",) if al else ("ys_870", "ys_650") if two else ("ys_hot",),
                          (("shop", 1.0),) + (("lfa" if al else "tensile_hot", 2.0),) * (2 if two else 1),
                          1000.0 if two else 500.0,
                          "laser flash conductivity" if al else "elevated-temperature tensile" +
                          (" at two temperatures" if two else "")))
    if part.xnodes:                          # the part's own nodes (issue 588), each after its stage's last node
        order = {s_: i for i, s_ in enumerate(STAGES)}
        for xn in part.xnodes:
            at = max(i for i, n in enumerate(nodes) if order[n.stage] <= order[xn.stage])
            nodes.insert(at + 1, xn)
    props = tuple(n.key for n in nodes if n.stage == "properties")
    geo = tuple(n.key for n in part.xnodes if n.stage in ("print", "heat"))
    titles = (part.extra or {}).get("titles") or {}
    if titles:                               # the next wave's own titles for shared nodes (LCF, HIP)
        nodes = [replace(n, title=titles[n.key]) if n.key in titles else n for n in nodes]
    nodes.append(Node("accept", "First article\n(" + part.bed + ")", "part", ("print", "tensile") + geo, (),
                      ("accept_margin",), (("ft1", 10.0), ("edm", 1.0), ("ct", 2.0), ("accept_rig", 4.0)),
                      part.accept_usd, part.accept_tests))
    q = (part.extra or {}).get("qual_rows")
    if q:                                    # thread 3's program: every row of its test matrix, gates G1-G5
        lo, hi = sum(r["clo"] for r in q), sum(r["chi"] for r in q)
        nodes.append(Node("qual", "Qualification\nG1-G5 (thread 3)", "part",
                          ("accept",) + tuple(p for p in props if p != "tensile"), (), ("qual_margin",),
                          (("qual_ext", 8.0),), (lo * hi) ** 0.5, part.extra.get("qual_tests_t3", part.qual_tests)))
        return nodes
    nodes.append(Node("qual", "Qualification\ntests", "part", ("accept",) + tuple(p for p in props if p != "tensile"),
                      (), ("qual_margin",), (("qual_ext", 8.0),), part.qual_usd, part.qual_tests))
    return nodes


def dag_of(nodes: list[Node]) -> DAG:
    idx = {n.key: i for i, n in enumerate(nodes)}
    return DAG([[idx[p] for p in n.parents] for n in nodes])


GATES = (
    Gate("G1", "Print window", "print", "three FT-1 coupons at or above the part's density minimum, no cracks",
         "Archimedes density, optical defect count, CT on one coupon"),
    Gate("G2", "Coupon allowables", "properties", "every property the part needs at or above its minimum, on the "
         "measured mean less one standard deviation", "tensile (E8), and fatigue (E466), cryo, thermal as needed"),
    Gate("G3", "First article", "accept", "the FT-1 piece passes the part's acceptance tests", "per part (Part."
         "accept_tests)"),
    Gate("G4", "Qualified", "qual", "the frozen process passes the part's qualification tests", "per part (Part."
         "qual_tests)"),
)


def n_design() -> int:
    return 8


# --------------------------------------------------------------------------------------------- the next wave
# byu-vcl issue 588: six anchor parts outside aerospace (DAL PR 630, reference-parts/cross-field/ANCHORS_NEXT.md),
# defined in ``beyond.py`` on this module's classes and added to PARTS, so the twelve networks share one engine.
WAVES = {"aerospace": tuple(PARTS)}
from twin.parts6 import beyond as _beyond  # noqa: E402

_beyond.register(PARTS, WAVES)


def wave_of(pid: str) -> str:
    return PARTS[pid].wave


def wave_parts(wave: str = "aerospace") -> dict:
    return {k: PARTS[k] for k in WAVES[wave]}
