"""The next wave: six anchor parts outside aerospace, on the same engine as #568's six (byu-vcl issue 588).

Thread 5 of the wave planned on DAL issue 569. The parts are DAL PR 630's picks
(``reference-parts/cross-field/ANCHORS_NEXT.md`` at 91b692d), in the wave's order:

    E1-h2-burner, I1-interbody-cage, E2-cooled-vane, N2-irradiation-capsule, I3-patient-specific, N1-debris-filter

Each part's network is FLAIME-style like #568's (``network.build``): composition, powder (dose, press, atomize, sieve:
yield, size distribution, oxygen), print (FT-1's process window: density, defects), heat treatment and HIP,
properties, then the part-level tests and thread 3's gates. On top of that chain, each part gets the nodes its field
thread points to (ANCHORS_NEXT, "What the next wave needs"):

* ``E1``: the share of the micro-injector's 342 holes of 250 um, and its 0.4 mm bores, that print open and to size
  (a geometry node with a ninth design input, the CAD hole diameter), oxidation at 950 C and LCF at 650 C. Its
  composition and powder nodes are P1's (the nickel family's atomizer and sieve coefficients, shared).
* ``I1``: strut size against fatigue (the ninth input is the lattice's nominal strut; FT-1's strut limit, about
  0.4 mm at its usual settings, is built in and scales with the melt pool), and oxygen pickup with powder reuse
  against ASTM F3001's 0.13 wt% (a powder-reuse node).
* ``E2``: crack susceptibility of a gamma-prime superalloy, and stress-rupture life with tests still running:
  censored data with lot-to-lot noise across heat treatments.
* ``N2``: wall thickness against burst pressure (the ninth input is the nominal wall) with FT-1's resolution limit
  built in.
* ``I3``: the design-envelope pass-or-fail check, every part its own lot.
* ``N1``: strut size against pressure drop and debris capture (the ninth input is the nominal strut), with the
  field's go criterion (strut diameter within about 10 % of nominal).

Everything here is simulated, and every coefficient and requirement not cited to a standard is a labeled stand-in.
Values and gates are placeholders until thread 1 (DAL issue 636, ``market/cross-field/part_volumes.csv``) and thread
3 (DAL issue 638, ``qualification/cross-field/test_matrix.csv``) land; ``PH1`` and ``PH3`` mark them.
"""
from __future__ import annotations

import math

import numpy as np

WAVE = "beyond"
ORDER = ("E1-h2-burner", "I1-interbody-cage", "E2-cooled-vane", "N2-irradiation-capsule", "I3-patient-specific",
         "N1-debris-filter")
PH1 = "placeholder until thread 1's market/cross-field/part_volumes.csv (DAL issue 636)"
PH3 = "placeholder until thread 3's qualification/cross-field/test_matrix.csv (DAL issue 638)"
FAMILY = {"E1-h2-burner": "IN718", "I1-interbody-cage": "TI64", "E2-cooled-vane": "GPNI",
          "N2-irradiation-capsule": "SS316", "I3-patient-specific": "TI64", "N1-debris-filter": "IN718"}

# ---------------------------------------------------------------------------------------------- stand-in constants
R_REUSE = 10            # I1: reuses of the worst-case powder in qualification (a process spec's limit; stand-in)
PICK_PRIOR = 0.005      # I1: oxygen picked up per reuse, wt% (the literature's order for Ti-6Al-4V; stand-in)
CELL_K = math.sqrt(2.36 / 0.40)   # I1: cell size over nominal strut, for 60 % nominal porosity (cubic-like lattice)
N1_PITCH = 1.40         # N1: mesh pitch, mm (stand-in; the patent's debris stops are 1.0-2.5 mm)
N1_DREF = 0.55          # N1: the strut at which the filter's pressure drop equals the standard nozzle's (stand-in)
N2_OD = 11.0            # N2: the rabbit housing's OD, mm (part.yaml: 11.0 mm OD, 9.52 mm bore, 0.55 mm wall)
STRUT_LIM = 0.40        # FT-1's estimated strut and wall limit, mm, at its usual melt pool (PRINT_FIRST charts)
W_REF = 123.0           # the twin's melt-pool width at FT-1's usual settings (255 W, 1.25 m/s), um
CREEP_CAP_H = 1000.0    # E2: a discovery rupture test stops at 1,000 h (twice the requirement): censored there
CREEP_DV_CAP_H = 10000.0  # E2: design-value rupture tests run to 10,000 h (thread 3's rows set their calendar time)
ENV_PARTS = 20          # I3: patient parts checked against the envelope after G4, each its own lot

_TI_ELI_X = (("Al", "V", "O", "superheat", "P", "v", "hatch", "T_ht"),
             ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
             ((5.5, 6.5), (3.5, 4.5), (0.05, 0.13), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
              (600.0, 950.0)))
_IN718_X = (("Nb", "C", "Si", "superheat", "P", "v", "hatch", "T_ht"),
            ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
            ((4.75, 5.50), (0.01, 0.08), (0.05, 0.35), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
             (940.0, 1180.0)))


def _x9(base, name, unit, lo, hi):
    return base[0] + (name,), base[1] + (unit,), base[2] + ((lo, hi),)


# ---------------------------------------------------------------------------------------------- requirements
REQ_IN718 = {"tensile_ys": (1034.0, "MPa", "stand-in: YS 1034 MPa, the wrought AMS 5662/5663 minimum commonly quoted "
                            "for aged IN718 (ASTM F3055's own table not checked)"),
             "tensile_el": (12.0, "%", "stand-in: elongation 12 % (as above)"),
             "cryo": (0.0, "", "not checked"), "thermal": (0.0, "", "not checked")}
REQ_E1 = dict(REQ_IN718, **{
    "fatigue": (520.0, "MPa", "stand-in: LCF at 650 C, the stress amplitude for 10^4 cycles (the energy field's twin "
                "campaign: LCF on burner-tip coupons)"),
    "oxid": (1.35, "mg/cm2", "stand-in: mass gain after 500 h at 950 C at most 1.35 mg/cm2 (the field's oxidation at "
             "900-1,000 C)", dict(max=True)),
    "holes": (0.95, "share", "stand-in: at least 95 % of the 342 holes of 250 um open and within +-50 um, with the "
              "0.4 mm bores open, by CT (ANCHORS_NEXT: holes and bores open and to size)", dict(scale=0.25))})
REQ_TI_ELI = {"tensile_ys": (795.0, "MPa", "ASTM F3001 Ti-6Al-4V ELI: YS 795 MPa min (as commonly quoted)"),
              "tensile_el": (10.0, "%", "ASTM F3001: elongation 10 % min"),
              "fatigue": (500.0, "MPa", "not checked as such (feeds the lattice's fatigue)"),
              "cryo": (0.0, "", "not checked"), "thermal": (0.0, "", "not checked")}
REQ_I1 = dict(REQ_TI_ELI, **{
    "o_max": (0.13, "wt%", "ASTM F3001 ELI: oxygen 0.13 wt% max, on powder reused R_REUSE = 10 times (the field: track "
              "oxygen pickup with powder reuse)", dict(max=True, of="o_R")),
    "por_min": (0.50, "fraction", "stand-in: lattice porosity at least 50 % (Tritanium: 55-65 %, widened)",
                dict(of="porosity")),
    "pore_max": (0.75, "mm", "stand-in: mean pore at most 0.75 mm (bone ingrowth; the field's lattices: 0.30-0.65 mm "
                 "pores)", dict(max=True, of="pore")),
    "lat_fat": (25.0, "MPa", "stand-in: lattice compression fatigue strength at 5 x 10^6 cycles (R = 0.1, apparent "
                "stress) at least 25 MPa, a coupon surrogate for ASTM F2077's dynamic tests")})
REQ_GPNI = {"tensile_ys": (750.0, "MPa", "stand-in: room-temperature yield 750 MPa (about cast IN939's)"),
            "tensile_el": (4.0, "%", "stand-in: elongation 4 %"),
            "fatigue": (0.0, "", "not checked"), "cryo": (0.0, "", "not checked"), "thermal": (0.0, "", "not checked"),
            "creep": (math.log10(500.0), "log10 h", "stand-in: stress-rupture life at 900 C and 200 MPa at least 500 h, "
                      "as log10 hours, the margin in decades; discovery tests stop at 1,000 h (censored); tests "
                      "still running count as censored", dict(scale=1.0))}
REQ_316H = {"tensile_ys": (205.0, "MPa", "ASTM A240 316H: YS 205 MPa min"),
            "tensile_el": (35.0, "%", "stand-in: elongation 35 % (A240 lists 40 % for 316H plate)"),
            "fatigue": (0.0, "", "not checked"), "cryo": (0.0, "", "not checked"), "thermal": (0.0, "", "not checked"),
            "burst": (30.0, "MPa", "stand-in: out-of-pile burst of the 11 mm housing at least 30 MPa (10 MPa design "
                      "pressure with a factor of 3)"),
            "wall_dev": (0.05, "mm", "stand-in: the printed wall within +-0.05 mm of the drawing (the field's go "
                         "criterion: walls hold within the drawing's tolerance)", dict(max=True, of="wall_dev"))}
REQ_I3 = dict(REQ_TI_ELI, **{
    "env": (0.15, "mm", "stand-in: profile deviation at most 0.15 mm on the worst-case plate (1.0 mm thick, longest "
            "span), the design envelope's pass-or-fail check, every part its own lot", dict(max=True, of="dev"))})
REQ_N1 = dict(REQ_IN718, **{
    "fatigue": (0.0, "", "not checked"),
    "strut_err": (0.10, "fraction", "the field's go criterion: strut diameter within about 10 % of nominal (mean "
                  "error plus the strut-to-strut scatter)", dict(max=True, of="s_err", scale=0.10)),
    "dp": (1.0, "ratio", "stand-in: pressure-drop coefficient at most the standard nozzle's (Westinghouse: the same "
           "pressure drop), from the printed struts at a 1.4 mm pitch", dict(max=True, of="dp_rel")),
    "debris": (1.0, "mm", "stand-in: mesh opening at most 1.0 mm (the patent's debris stops: 1.0-2.5 mm)",
               dict(max=True, of="opening"))})

# which outputs the optimizers model with a GP per node, and on which inputs (the kinds below). The checks not listed
# here are derived from them by the public formulas in ``derive`` (cell rule, mesh pitch, drawing)
GP_OUTS = {"E1-h2-burner": {"fatigue": "prop", "oxid": "chem", "holes": "geo"},
           "I1-interbody-cage": {"r_strut": "geo", "lat_fat": "latf"},
           "E2-cooled-vane": {"creep": "chem"},
           "N2-irradiation-capsule": {"r_wall": "geo", "burst": "burst"},
           "I3-patient-specific": {"dev": "geoT"},
           "N1-debris-filter": {"r_strut": "geo"}}
# the inputs of each kind of node GP (``policies.NetModel.feat``): 'prop' = the heat node's hardness, the print
# node's density and defects, the powder's oxygen and the heat treatment (as #568's property nodes); 'chem' = the
# composition, density, defects and heat treatment; 'geo' = defects, the powder's D50, FT-1's settings (P, v, hatch)
# and the geometry input; 'geoT' = the same with the heat treatment instead; 'latf' = 'prop' with the printed strut
# and its nominal; 'burst' = hardness, density, defects, the printed wall and its nominal
# the measured outputs a bars set carries beyond tensile (what more_tests books), with the station that measures them
MEASURE = {"holes": ("ct", 2.0), "oxid": ("oxid", 500.0), "fatigue": ("fatigue", 60.0), "r_strut": ("ct", 2.0),
           "lat_fat": ("lat_fat", 60.0), "creep": ("creep", None), "r_wall": ("ct", 2.0), "burst": ("burst", 2.0),
           "dev": ("ct", 2.0)}


# ---------------------------------------------------------------------------------------------- derived checks
def derive(pid, o, x8, sd=None, n_cpn=30):
    """Fill the derived outputs into ``o`` (arrays) from the modeled ones, by the parts' public design rules; with
    ``sd`` (the modeled outputs' scatter), fill their scatter too (``<key>_sd``; a coupon average's for porosity,
    pore, opening and pressure drop, the strut-to-strut scatter for the strut error). ``x8`` is the geometry input in
    mm (I1, N1: nominal strut; N2: nominal wall)."""
    if pid == "I1-interbody-cage":
        r = np.asarray(o["r_strut"], float)
        o["porosity"] = 1.0 - 0.40 * r ** 2
        o["pore"] = x8 * (CELL_K - r)
        if sd is not None:
            s = np.asarray(sd["r_strut"], float) / math.sqrt(n_cpn)
            o["porosity_sd"] = 0.80 * np.abs(r) * s
            o["pore_sd"] = x8 * s
    elif pid == "N1-debris-filter":
        r = np.asarray(o["r_strut"], float)
        d = r * x8
        o["s_err"] = np.abs(r - 1.0)
        o["opening"] = N1_PITCH - d
        k = _k_mesh(d)
        o["dp_rel"] = k / _k_mesh(N1_DREF)
        if sd is not None:
            s = np.asarray(sd["r_strut"], float)
            o["s_err_sd"] = s
            o["opening_sd"] = x8 * s / math.sqrt(n_cpn)
            dk = (_k_mesh(d + 0.005) - _k_mesh(d - 0.005)) / 0.01
            o["dp_rel_sd"] = np.abs(dk) * x8 * s / math.sqrt(n_cpn) / _k_mesh(N1_DREF)
    elif pid == "N2-irradiation-capsule":
        r = np.asarray(o["r_wall"], float)
        o["wall_dev"] = np.abs(r - 1.0) * x8
        if sd is not None:
            o["wall_dev_sd"] = np.asarray(sd["r_wall"], float) * x8
    return o


def _k_mesh(d):
    """A square mesh's pressure-drop coefficient against its strut, at the pitch N1_PITCH (screen form s / (1 - s)^2,
    s the blocked fraction of the face; stand-in)."""
    o = np.clip(N1_PITCH - np.asarray(d, float), 0.05, None)
    s = 1.0 - (o / N1_PITCH) ** 2
    return s / (1.0 - s) ** 2


def o_r(o_build, reuse, pick):
    """I1: oxygen after R_REUSE reuses, from a build's oxygen at its own reuse count and a pickup rate."""
    return o_build + (R_REUSE - reuse) * pick


# ---------------------------------------------------------------------------------------------- the parts' own nodes
def _xnodes(pid):
    from twin.parts6 import network as N     # network imports this module at its end (no import cycle at load)
    Nd = N.Node
    if pid == "E1-h2-burner":
        return (Nd("holes", "Holes, bores\nopen, to size", "print", ("print", "sieve"), (4, 5, 6, 8), ("holes_ok",),
                   (("ct", 2.0),), 600.0, "342 holes of 250 um and the 0.4 mm bores, by CT on a tip printed beside the "
                   "bars; the ninth input is the CAD hole diameter"),
                Nd("oxid", "Oxidation\n(950 C, 500 h)", "properties", ("heat", "print"), (), ("mass_gain",),
                   (("oxid", 500.0),), 600.0, "furnace exposure, mass gain (the field: 900-1,000 C)"))
    if pid == "I1-interbody-cage":
        return (Nd("reuse", "Powder reuse\n(O after 10)", "powder", ("sieve",), (2,), ("o_R",), (("nsl", 0.25),), 150.0,
                   "oxygen picked up per reuse, projected to the process's 10 reuses, against ASTM F3001's 0.13 wt%"),
                Nd("strut", "Struts\n(FT-1 limit)", "print", ("print", "sieve"), (4, 5, 6, 8),
                   ("strut", "porosity", "pore"), (("ct", 2.0),), 600.0,
                   "printed strut against nominal, porosity and pore by the cell rule; struts below FT-1's limit "
                   "(about 0.4 mm at its usual melt pool) break"),
                Nd("lat_fat", "Lattice fatigue\n(F2077 coupon)", "properties", ("strut", "heat"), (), ("s_5e6",),
                   (("lat_fat", 60.0),), 3600.0, "compression-compression at 5 x 10^6 cycles on lattice coupons"))
    if pid == "E2-cooled-vane":
        return (Nd("creep", "Stress rupture\n(900 C, censored)", "properties", ("heat", "print", "calphad"), (),
                   ("log_life",), (("creep", 1000.0),), 4500.0,
                   "three specimens at 900 C and 200 MPa, stopped at 1,000 h; tests still running and run-outs are "
                   "censored; a lot effect across powder lots and heat treatments"),)
    if pid == "N2-irradiation-capsule":
        return (Nd("wall", "Wall\n(FT-1 limit)", "print", ("print", "sieve"), (4, 5, 6, 8), ("wall", "wall_dev"),
                   (("ct", 2.0),), 600.0, "printed wall against nominal by CT; below FT-1's limit the wall is porous"),
                Nd("burst", "Burst\n(out of pile)", "properties", ("wall", "heat", "tensile"), (), ("p_burst",),
                   (("burst", 2.0),), 1200.0, "hydrostatic burst of printed housings"))
    if pid == "I3-patient-specific":
        return (Nd("envelope", "Envelope check\n(every part)", "heat", ("print", "heat"), (4, 5, 6, 7), ("dev",),
                   (("ct", 2.0),), 600.0, "profile deviation of the worst-case plate; every part its own lot, pass or "
                   "fail"),)
    if pid == "N1-debris-filter":
        return (Nd("strut", "Struts\n(FT-1 limit)", "print", ("print", "sieve"), (4, 5, 6, 8), ("strut", "s_err"),
                   (("ct", 2.0),), 600.0, "printed strut against nominal by CT (the field's go criterion: within "
                   "about 10 %)"),
                Nd("hydraulic", "Pressure drop,\ndebris capture", "properties", ("strut",), (), ("dp_rel", "opening"),
                   (), 0.0, "pressure-drop coefficient and mesh opening from the printed struts (the flow loop is "
                   "thread 3's)"))
    return ()


TITLES = {"E1-h2-burner": {"fatigue": "LCF\n(650 C)", "heat": "Solution, age\n(HIP above 1,150 C)"},
          "N1-debris-filter": {"heat": "Solution, age\n(HIP above 1,150 C)"},
          "E2-cooled-vane": {"heat": "Solution, age\n(HIP above 1,180 C)"},
          "N2-irradiation-capsule": {"heat": "Anneal\n(HIP above 1,120 C)"}}   # the truth's HIP thresholds


def _parts():
    from twin.parts6 import network as N
    P = N.Part
    out = {}
    out["E1-h2-burner"] = P(
        "E1-h2-burner", "Hydrogen-ready premix burner tip; stand-in: Stuttgart micro-injector pilot",
        "energy/stuttgart-am-micro-injector-porous-pilot", "Inconel 718", "hot",
        "ground gas turbines burning hydrogen blends (Siemens Energy, GE Vernova, Mitsubishi Power; IPP Renewed)",
        "the whole injector tip at full size (19 tubes, 342 holes), D40", "D40",
        *_x9(_IN718_X, "hole_cad", "mm", 0.18, 0.36),
        ("tensile", "fatigue"), REQ_E1, 99.5,
        5916.0, 20000.0, PH1 + " (PR 630: 5,000-7,000 burners a year for one turbine model at $10,000-40,000, field "
        "estimates; geometric means)",
        "CT of the holes and bores, cold-flow check", "rig tests on hydrogen blends (OEM)", 180.0, 21.0, 300_000.0,
        8_000.0,
        "IN718 LPBF (TruPrint 1000, 75 W, 20 um layers): 19 micro-tubes 0.8 / 0.4 mm, 342 holes of 250 um over 2 mm "
        "(S1, CC BY; grade B)", xchecks=("oxid", "holes"), xnodes=_xnodes("E1-h2-burner"), wave=WAVE)
    out["I1-interbody-cage"] = P(
        "I1-interbody-cage", "Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL",
        "medical-implants/stryker-tritanium-pl-cage", "Ti-6Al-4V ELI", "hot",
        "spine implants under FDA 510(k) (Stryker, Globus, Xtant Medical in Belgrade MT)",
        "the whole cage at full size, 28 x 9 x 10 mm, T3 or D40", "D40",
        *_x9(_TI_ELI_X, "strut_nom", "mm", 0.16, 0.60),
        ("tensile",), REQ_I1, 99.5,
        335_410.0, 3162.0, PH1 + " (PR 630: 250,000-450,000 metal cages a year in the US at $2,000-5,000, field "
        "estimates; geometric means)",
        "CT of the lattice, F2077 static", "F2077 static and dynamic, F2267 subsidence, ISO 10993", 240.0, 21.0,
        150_000.0, 8_000.0,
        "Ti-6Al-4V; 28 x 9 mm footprint, 10 mm, 6 deg; pores 400-500 um, 55-65 % porosity (S5, S6); the field's cage "
        "lattices have 0.16-0.37 mm struts, below FT-1's estimated 0.4 mm", xchecks=("o_max", "por_min", "pore_max",
                                                                                     "lat_fat"),
        xnodes=_xnodes("I1-interbody-cage"), wave=WAVE)
    out["E2-cooled-vane"] = P(
        "E2-cooled-vane", "Cooled first-stage vane; stand-in: PSM's 501F-class row-1 vane (rebuilt to grade C in DAL PR "
        "641: 166 mm span, 247 mm chord), beside the Siemens SGT-800 vane 1 (grade D)",
        "energy/siemens-sgt-800-am-vane-1", "gamma-prime nickel superalloy (IN939 / CM247LC class)", "hot",
        "gas-turbine hot section: OEMs and upgraders (Siemens Energy, GE Vernova, PSM, EthosEnergy)",
        "a trailing-edge coupon with the in-wall cooling (0.6-1 mm channels) and crack coupons, T3", "T3",
        ("Al+Ti", "Hf", "C", "superheat", "P", "v", "hatch", "T_ht"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C"),
        ((4.0, 8.0), (0.0, 1.5), (0.02, 0.16), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (1120.0, 1290.0)),
        ("tensile",), REQ_GPNI, 99.5,
        418.0, 1_732_051.0, PH1 + " (PR 630: 100-1,750 engine sets a year at $1-3 million a set, our estimate; "
        "geometric means)",
        "CT and cold flow of a vane slice", "OEM rig at full load (thermo-crystals), then engine validation", 365.0,
        30.0, 1_000_000.0, 15_000.0,
        "alloy not stated. PSM's 501F-class row-1 vane, rebuilt to grade C by thread 2 (DAL PR 641) from EPRI report "
        "1011622: 166 mm span, 247 mm chord, too big for FT-1 even as a slice, so FT-1 prints a trailing-edge coupon. "
        "Beside it, the SGT-800 vane 1 (S1: in-wall channels, more than 20 % less cooling air, 56 C cooler; EOS "
        "M400-4; grade D)", xchecks=("creep",), xnodes=_xnodes("E2-cooled-vane"), wave=WAVE)
    out["N2-irradiation-capsule"] = P(
        "N2-irradiation-capsule", "Irradiation-test capsule; stand-in: ORNL LPBF 316H HFIR rabbit",
        "nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule", "316H stainless", "hot",
        "test reactors and their users (ORNL HFIR, INL ATR and NSUF, MIT MITR)",
        "the whole capsule at full size, 64 x 11 x 11 mm, T3", "T3",
        ("C", "Mo", "Si", "superheat", "P", "v", "hatch", "T_ht", "wall_nom"),
        ("wt%", "wt%", "wt%", "C", "W", "mm/s", "um", "C", "mm"),
        ((0.04, 0.10), (2.0, 3.0), (0.30, 0.75), (50.0, 250.0), (150.0, 360.0), (600.0, 2500.0), (60.0, 140.0),
         (600.0, 1150.0), (0.15, 0.70)),
        ("tensile",), REQ_316H, 99.5,
        346.0, 1225.0, PH1 + " (PR 630: 200-600 steel capsules a year at $500-3,000, field estimates; geometric means)",
        "CT and dimensions, burst of a housing", "helium leak, experiment safety basis review", 90.0, 14.0,
        40_000.0, 5_000.0,
        "LPBF 316H; housing OD 11.0 mm, bore 9.52 mm, wall 0.55 mm, 64 mm long (part.yaml); the 316L capsule's 0.16 mm "
        "rupture wall is below FT-1's limit", xchecks=("burst", "wall_dev"), xnodes=_xnodes("N2-irradiation-capsule"),
        wave=WAVE)
    out["I3-patient-specific"] = P(
        "I3-patient-specific", "Patient-specific implant; stand-in: KLS Martin IPS mandible plate",
        "medical-implants/kls-martin-ips-implants-mandibular-reconstruction",
        "Ti-6Al-4V ELI (K163579's printed plates are Ti-6Al-4V; its machined ones CP Ti)",
        "hot", "patient-matched CMF and foot devices (KLS Martin, Materialise, Paragon 28 in Englewood CO)",
        "the whole plate at full size, 89.6 x 29.9 x 2.5 mm, T3", "T3", *_TI_ELI_X,
        ("tensile",), REQ_I3, 99.5,
        2000.0, 15_811.0, PH1 + " (PR 630: 500-8,000 implants a year at $10,000-25,000, our and the field's "
        "estimates; geometric means)",
        "dimensional scan of the worst-case plate", "ASTM F382 bending (worst case), ISO 10993", 180.0, 14.0, 120_000.0,
        5_000.0,
        "Ti-6Al-4V plate (K163579's printed version): thickness 1-3 mm, width 7-8.5 mm, length 31-320 mm, hole pitch "
        "8 mm or more (S1)",
        xchecks=("env",), xnodes=_xnodes("I3-patient-specific"), wave=WAVE)
    out["N1-debris-filter"] = P(
        "N1-debris-filter", "Debris-filtering bottom nozzle; stand-in: Westinghouse AMBN (filter strip)",
        "nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley", "Inconel 718 (low-cobalt variant: placeholder)",
        "hot", "LWR fuel vendors and utilities (Westinghouse, Framatome, GNF; Arizona Public Service, Palo Verde)",
        "a full-size filter strip, 8 x 3 cells, D40", "D40",
        *_x9(_IN718_X, "strut_nom", "mm", 0.30, 1.00),
        ("tensile",), REQ_N1, 99.5,
        19_000.0, 4561.0, PH1 + " (PR 630: about 19,000 assemblies a year worldwide at $1,600-13,000 a nozzle, field "
        "estimates; geometric mean price)",
        "CT of the struts", "flow loop (pressure drop, debris), lead use assemblies (vendor)", 365.0, 21.0, 400_000.0,
        6_000.0,
        "Alloy 718 instead of 304; debris resistance 65 % to 96 %, particles 13 times smaller at the same pressure "
        "drop; struts 0.13-1.9 mm in US 11,120,918 (grade C)", xchecks=("strut_err", "dp", "debris"),
        xnodes=_xnodes("N1-debris-filter"), wave=WAVE)
    for pid, t in TITLES.items():
        out[pid].extra["titles"] = t
    return out


SCREEN_TEXT = {
    "E1-h2-burner": "yield and elongation (AMS 5663-type, stand-in), LCF at 650 C, oxidation at 950 C, holes and bores "
                    "open and to size",
    "I1-interbody-cage": "yield and elongation (ASTM F3001 ELI), oxygen after 10 reuses, lattice porosity and pore, "
                         "lattice fatigue",
    "E2-cooled-vane": "yield and elongation (stand-ins), stress-rupture life at 900 C (censored)",
    "N2-irradiation-capsule": "yield and elongation (ASTM A240 316H), burst pressure, wall within the drawing",
    "I3-patient-specific": "yield and elongation (ASTM F3001 ELI), the envelope's profile deviation",
    "N1-debris-filter": "yield and elongation (stand-ins), strut within 10 %, pressure drop, mesh opening",
}


def register(parts: dict, waves: dict):
    from twin.parts6 import network as N
    new = _parts()
    for pid in ORDER:
        parts[pid] = new[pid]
    waves[WAVE] = ORDER
    N.SCREEN_TEXT.update(SCREEN_TEXT)


# ---------------------------------------------------------------------------------------------- placeholder matrix
# Thread 3's columns (DAL qualification/test_matrix.csv); rows: (row_id, level, kind, gate, sequence, test, specimens,
# unit, cost low, cost high, days low, days high, where, depends_on). Every number is a labeled placeholder from the
# field files' qualification routes, until thread 3's qualification/cross-field/test_matrix.csv lands.
_PH_ROWS = {
    "E1-h2-burner": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (IN718 chemistry, PSD, oxygen)", 3, "powder lot",
         1500, 6000, 5, 20, "BYU+outside", ""),
        ("P01", "process", "process", "G2", "", "FT-1 or production LPBF machine qualification", 1, "machine", 3000,
         15000, 10, 30, "BYU", ""),
        ("P02", "process", "build", "G2", "", "Parameter lock for 250 um holes and 0.4 mm bores, witness coupons", 4,
         "build", 2000, 8000, 5, 20, "BYU", "P01"),
        ("P03", "process", "process", "G2", "", "HIP, solution and age qualification", 2, "furnace or HIP run", 3000,
         12000, 10, 30, "outside", "P02"),
        ("M02", "material", "test", "G3", "", "Tensile at room temperature and 650 C", 20, "specimen", 6000, 20000, 10,
         30, "BYU+outside", "P03;M01"),
        ("M03", "material", "test", "G3", "", "LCF at 650 C", 15, "specimen", 20000, 60000, 30, 90, "outside", "P03"),
        ("M04", "material", "test", "G3", "", "Oxidation at 950 C, 500-1,000 h", 6, "specimen", 5000, 15000, 30, 60,
         "outside", "P03"),
        ("T01", "part", "inspection", "G4", "1", "CT of the holes and bores", 3, "part", 1800, 6000, 5, 20, "outside",
         "P03"),
        ("T02", "part", "test", "G4", "2", "Cold-flow (water) check of the injector", 3, "part", 2000, 8000, 3, 10,
         "BYU+outside", "T01"),
        ("T03", "part", "test", "G4", "3", "Atmospheric combustion rig on hydrogen blends to 100 % (flashback, "
         "emissions)", 1, "campaign", 50000, 200000, 30, 90, "outside", "T02"),
        ("T04", "part", "test", "G4", "4", "High-pressure rig at engine conditions", 1, "campaign", 150000, 600000, 60,
         180, "outside", "T03;M02;M03;M04"),
        ("T05", "part", "review", "G5", "", "OEM material specification and field-trial approval (engine validation "
         "is the OEM's program)", 1, "package", 20000, 100000, 30, 120, "outside", "T04")],
    "I1-interbody-cage": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (Ti-6Al-4V ELI, F3001 chemistry, oxygen)", 3,
         "powder lot", 1500, 6000, 5, 20, "BYU+outside", ""),
        ("P01", "process", "process", "G2", "", "Machine qualification", 1, "machine", 3000, 15000, 10, 30, "BYU", ""),
        ("P02", "process", "build", "G2", "", "Worst-case build position and orientation study (lattice coupons)", 4,
         "build", 5000, 20000, 15, 45, "BYU", "P01"),
        ("P03", "process", "process", "G2", "", "Powder reuse study to the reuse limit (oxygen against 0.13 wt%)", 10,
         "build", 4000, 15000, 20, 60, "BYU+outside", "P01;M01"),
        ("P04", "process", "process", "G2", "", "HIP and cleaning validation (powder removal from the lattice)", 3,
         "run", 5000, 25000, 15, 45, "outside", "P02"),
        ("M02", "material", "test", "G3", "", "Tensile (ASTM F3001)", 15, "specimen", 4000, 12000, 10, 30,
         "BYU+outside", "P04"),
        ("M03", "material", "test", "G3", "", "Lattice characterization (ASTM F1854: porosity, pore, strut)", 6,
         "specimen", 3000, 10000, 10, 30, "outside", "P04"),
        ("M04", "material", "test", "G3", "", "Lattice compression fatigue to 5 x 10^6 cycles", 12, "specimen", 15000,
         45000, 30, 90, "outside", "P04"),
        ("T01", "part", "inspection", "G4", "1", "CT of the worst-case cage", 3, "part", 1800, 6000, 5, 20, "outside",
         "P04"),
        ("T02", "part", "test", "G4", "2", "ASTM F2077 static: compression, compression-shear, torsion", 15, "part",
         15000, 40000, 15, 45, "outside", "T01"),
        ("T03", "part", "test", "G4", "3", "ASTM F2077 dynamic to 5 x 10^6 cycles", 18, "part", 40000, 120000, 60, 150,
         "outside", "T02"),
        ("T04", "part", "test", "G4", "4", "ASTM F2267 subsidence and expulsion", 6, "part", 10000, 30000, 20, 60,
         "outside", "T02"),
        ("T05", "part", "test", "G4", "5", "ISO 10993 biocompatibility, cleaning and sterilization validation", 1,
         "program", 30000, 100000, 60, 180, "outside", "T01"),
        ("T06", "part", "review", "G5", "", "510(k) submission and FDA review", 1, "package", 20000, 80000, 120, 300,
         "outside", "T03;T04;T05;M02;M03;M04")],
    "E2-cooled-vane": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (gamma-prime alloy chemistry, PSD, oxygen)", 5,
         "powder lot", 3000, 12000, 10, 30, "BYU+outside", ""),
        ("P01", "process", "build", "G2", "", "Crack-free parameter lock (crack density by metallography)", 4, "build",
         5000, 20000, 15, 45, "BYU", ""),
        ("P02", "process", "process", "G2", "", "HIP and super-solvus solution and age qualification", 3, "run", 8000,
         30000, 15, 45, "outside", "P01"),
        ("M02", "material", "test", "G3", "", "Tensile at room temperature and 900 C", 30, "specimen", 10000, 40000,
         15, 45, "BYU+outside", "P02;M01"),
        ("M03", "material", "test", "G3", "", "Stress rupture to 10,000 h at three conditions (run-outs censored)",
         30, "specimen", 150000, 500000, 420, 900, "outside", "P02;M01"),
        ("M04", "material", "test", "G3", "", "LCF and TMF at 900 C", 15, "specimen", 40000, 120000, 60, 180,
         "outside", "P02"),
        ("M05", "material", "test", "G3", "", "Cyclic oxidation, 1,000 h at 1,000 C", 6, "specimen", 10000, 30000, 45,
         90, "outside", "P02"),
        ("T01", "part", "inspection", "G4", "1", "CT and cooling-channel flow check of a vane slice", 3, "part", 5000,
         20000, 10, 30, "outside", "P02"),
        ("T02", "part", "test", "G4", "2", "Cold flow and hot-air thermography", 2, "part", 10000, 50000, 15, 45,
         "outside", "T01"),
        ("T03", "part", "test", "G4", "3", "OEM rig at full load (thermo-crystals)", 1, "campaign", 300000, 1500000,
         90, 270, "outside", "T02;M03;M04;M05"),
        ("T04", "part", "review", "G5", "", "OEM design and material approval for an engine field trial (the "
         "multi-year validation is the OEM's program)", 1, "package", 50000, 200000, 60, 180, "outside", "T03")],
    "N2-irradiation-capsule": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (316H, C 0.04-0.10 wt%)", 2, "powder lot", 1000,
         4000, 5, 20, "BYU+outside", ""),
        ("P01", "process", "process", "G2", "", "Machine qualification and NQA-1 process control (traveler, records)",
         1, "machine", 5000, 20000, 15, 45, "BYU", ""),
        ("P02", "process", "build", "G2", "", "Thin-wall parameter lock (rings, CT)", 3, "build", 3000, 10000, 10, 30,
         "BYU", "P01"),
        ("M02", "material", "test", "G3", "", "Tensile at room temperature and 650 C", 12, "specimen", 4000, 12000, 10,
         30, "BYU+outside", "P02;M01"),
        ("M03", "material", "test", "G3", "", "Wall thickness and porosity by CT", 10, "ring", 3000, 10000, 5, 20,
         "outside", "P02"),
        ("T01", "part", "inspection", "G4", "1", "CT and dimensional check of capsule housings", 5, "part", 3000, 10000,
         5, 20, "outside", "P02"),
        ("T02", "part", "test", "G4", "2", "Out-of-pile burst of housings", 3, "part", 5000, 25000, 10, 45, "outside",
         "T01"),
        ("T03", "part", "test", "G4", "3", "End-cap weld and helium leak test", 5, "part", 2000, 8000, 5, 20,
         "outside", "T01"),
        ("T04", "part", "review", "G5", "", "Experiment safety basis review and authorization (HFIR or ATR)", 1,
         "package", 20000, 80000, 60, 180, "outside", "T02;T03;M02;M03")],
    "I3-patient-specific": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (Ti-6Al-4V ELI)", 3, "powder lot", 1500, 6000, 5,
         20, "BYU+outside", ""),
        ("P01", "process", "process", "G2", "", "Machine qualification", 1, "machine", 3000, 15000, 10, 30, "BYU", ""),
        ("P02", "process", "process", "G2", "", "Design envelope and worst-case selection (thickness, span, "
         "curvature)", 1, "study", 5000, 20000, 15, 45, "BYU", "P01"),
        ("P03", "process", "process", "G2", "", "Per-part in-process check validation (every part its own lot)", 10,
         "build", 10000, 40000, 20, 60, "BYU", "P02"),
        ("M02", "material", "test", "G3", "", "Tensile (ASTM F3001)", 15, "specimen", 4000, 12000, 10, 30,
         "BYU+outside", "P03;M01"),
        ("T01", "part", "inspection", "G4", "1", "Dimensional scan of the worst-case plate", 3, "part", 1500, 6000, 3,
         10, "BYU", "P03"),
        ("T02", "part", "test", "G4", "2", "Static and fatigue bending of the worst case (ASTM F382)", 12, "part",
         20000, 60000, 30, 90, "outside", "T01;M02"),
        ("T03", "part", "test", "G4", "3", "ISO 10993 biocompatibility, cleaning and sterilization validation", 1,
         "program", 30000, 100000, 60, 180, "outside", "T01"),
        ("T04", "part", "review", "G5", "", "510(k) for the patient-matched envelope", 1, "package", 20000, 80000,
         120, 300, "outside", "T02;T03")],
    "N1-debris-filter": [
        ("M01", "material", "test", "G1", "", "Powder lot acceptance (IN718, cobalt limit a placeholder)", 3,
         "powder lot", 1500, 6000, 5, 20, "BYU+outside", ""),
        ("P01", "process", "process", "G2", "", "Machine qualification under a 10 CFR 50 Appendix B program", 1,
         "machine", 20000, 80000, 30, 90, "BYU+outside", ""),
        ("P02", "process", "build", "G2", "", "Strut-scale parameter lock (strut coupons 0.3-1.0 mm)", 4, "build",
         5000, 20000, 15, 45, "BYU", "P01"),
        ("M02", "material", "test", "G3", "", "Tensile at room temperature and 300 C", 20, "specimen", 6000, 20000, 15,
         45, "BYU+outside", "P02;M01"),
        ("M03", "material", "test", "G3", "", "Strut lattice tensile and fatigue", 15, "specimen", 15000, 45000, 30,
         90, "outside", "P02"),
        ("M04", "material", "test", "G3", "", "Corrosion in PWR primary water (autoclave, 1,000 h)", 6, "specimen",
         20000, 60000, 60, 120, "outside", "P02"),
        ("T01", "part", "inspection", "G4", "1", "CT of the filter strip's struts", 3, "part", 1800, 6000, 5, 20,
         "outside", "P02"),
        ("T02", "part", "test", "G4", "2", "Flow loop: pressure drop and debris capture", 2, "part", 40000, 150000, 30,
         90, "outside", "T01"),
        ("T03", "part", "test", "G4", "3", "Mechanical tests of the nozzle (handling, seismic)", 2, "part", 30000,
         100000, 30, 90, "outside", "T01"),
        ("T04", "part", "review", "G5", "", "Lead use assembly approval (vendor licensing, utility 10 CFR 50.59); "
         "the in-reactor cycles are the vendor's program", 1, "package", 100000, 500000, 120, 365, "outside",
         "T02;T03;M02;M03;M04")],
}
MATRIX_COLS = ("part_id,row_id,level,kind,gate,sequence,test,standard,specimens,specimens_unit,specimens_a_basis,"
               "specimens_b_basis,specimens_reduced,route,cost_low_usd,cost_high_usd,days_low,days_high,byu_or_outside,"
               "lab,depends_on,estimate_method,source,notes").split(",")


def placeholder_matrix_rows():
    """The placeholder test matrix as thread 3's CSV rows (dicts), every row labeled a placeholder."""
    out = []
    for pid in ORDER:
        pre = pid.split("-")[0]
        for (rid, level, kind, gate, seq, test, spec, unit, clo, chi, dlo, dhi, where, deps) in _PH_ROWS[pid]:
            out.append({c: "" for c in MATRIX_COLS} | dict(
                part_id=pid, row_id=f"{pre}-{rid}", level=level, kind=kind, gate=gate, sequence=seq, test=test,
                specimens=spec, specimens_unit=unit, cost_low_usd=clo, cost_high_usd=chi, days_low=dlo, days_high=dhi,
                byu_or_outside=where, depends_on="; ".join(f"{pre}-{d}" for d in deps.split(";") if d),
                estimate_method="placeholder (byu-vcl issue 588, thread 5) from the field files' qualification routes",
                source=PH3))
    return out
