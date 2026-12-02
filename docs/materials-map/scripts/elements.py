"""Element reference data and a small formula parser.

Atomic weights are IUPAC abridged standard atomic weights (2021), to the precision
needed for mass fractions. Elements with no stable isotope carry None.
"""

from __future__ import annotations

import re

# (Z, symbol, name, standard atomic weight)
ELEMENTS: list[tuple[int, str, str, float | None]] = [
    (1, "H", "Hydrogen", 1.008), (2, "He", "Helium", 4.0026), (3, "Li", "Lithium", 6.94),
    (4, "Be", "Beryllium", 9.0122), (5, "B", "Boron", 10.81), (6, "C", "Carbon", 12.011),
    (7, "N", "Nitrogen", 14.007), (8, "O", "Oxygen", 15.999), (9, "F", "Fluorine", 18.998),
    (10, "Ne", "Neon", 20.180), (11, "Na", "Sodium", 22.990), (12, "Mg", "Magnesium", 24.305),
    (13, "Al", "Aluminium", 26.982), (14, "Si", "Silicon", 28.085), (15, "P", "Phosphorus", 30.974),
    (16, "S", "Sulfur", 32.06), (17, "Cl", "Chlorine", 35.45), (18, "Ar", "Argon", 39.95),
    (19, "K", "Potassium", 39.098), (20, "Ca", "Calcium", 40.078), (21, "Sc", "Scandium", 44.956),
    (22, "Ti", "Titanium", 47.867), (23, "V", "Vanadium", 50.942), (24, "Cr", "Chromium", 51.996),
    (25, "Mn", "Manganese", 54.938), (26, "Fe", "Iron", 55.845), (27, "Co", "Cobalt", 58.933),
    (28, "Ni", "Nickel", 58.693), (29, "Cu", "Copper", 63.546), (30, "Zn", "Zinc", 65.38),
    (31, "Ga", "Gallium", 69.723), (32, "Ge", "Germanium", 72.630), (33, "As", "Arsenic", 74.922),
    (34, "Se", "Selenium", 78.971), (35, "Br", "Bromine", 79.904), (36, "Kr", "Krypton", 83.798),
    (37, "Rb", "Rubidium", 85.468), (38, "Sr", "Strontium", 87.62), (39, "Y", "Yttrium", 88.906),
    (40, "Zr", "Zirconium", 91.224), (41, "Nb", "Niobium", 92.906), (42, "Mo", "Molybdenum", 95.95),
    (43, "Tc", "Technetium", None), (44, "Ru", "Ruthenium", 101.07), (45, "Rh", "Rhodium", 102.91),
    (46, "Pd", "Palladium", 106.42), (47, "Ag", "Silver", 107.87), (48, "Cd", "Cadmium", 112.41),
    (49, "In", "Indium", 114.82), (50, "Sn", "Tin", 118.71), (51, "Sb", "Antimony", 121.76),
    (52, "Te", "Tellurium", 127.60), (53, "I", "Iodine", 126.90), (54, "Xe", "Xenon", 131.29),
    (55, "Cs", "Caesium", 132.91), (56, "Ba", "Barium", 137.33), (57, "La", "Lanthanum", 138.91),
    (58, "Ce", "Cerium", 140.12), (59, "Pr", "Praseodymium", 140.91), (60, "Nd", "Neodymium", 144.24),
    (61, "Pm", "Promethium", None), (62, "Sm", "Samarium", 150.36), (63, "Eu", "Europium", 151.96),
    (64, "Gd", "Gadolinium", 157.25), (65, "Tb", "Terbium", 158.93), (66, "Dy", "Dysprosium", 162.50),
    (67, "Ho", "Holmium", 164.93), (68, "Er", "Erbium", 167.26), (69, "Tm", "Thulium", 168.93),
    (70, "Yb", "Ytterbium", 173.05), (71, "Lu", "Lutetium", 174.97), (72, "Hf", "Hafnium", 178.49),
    (73, "Ta", "Tantalum", 180.95), (74, "W", "Tungsten", 183.84), (75, "Re", "Rhenium", 186.21),
    (76, "Os", "Osmium", 190.23), (77, "Ir", "Iridium", 192.22), (78, "Pt", "Platinum", 195.08),
    (79, "Au", "Gold", 196.97), (80, "Hg", "Mercury", 200.59), (81, "Tl", "Thallium", 204.38),
    (82, "Pb", "Lead", 207.2), (83, "Bi", "Bismuth", 208.98), (84, "Po", "Polonium", None),
    (85, "At", "Astatine", None), (86, "Rn", "Radon", None), (87, "Fr", "Francium", None),
    (88, "Ra", "Radium", None), (89, "Ac", "Actinium", None), (90, "Th", "Thorium", 232.04),
    (91, "Pa", "Protactinium", 231.04), (92, "U", "Uranium", 238.03), (93, "Np", "Neptunium", None),
    (94, "Pu", "Plutonium", None), (95, "Am", "Americium", None), (96, "Cm", "Curium", None),
    (97, "Bk", "Berkelium", None), (98, "Cf", "Californium", None), (99, "Es", "Einsteinium", None),
    (100, "Fm", "Fermium", None), (101, "Md", "Mendelevium", None), (102, "No", "Nobelium", None),
    (103, "Lr", "Lawrencium", None), (104, "Rf", "Rutherfordium", None), (105, "Db", "Dubnium", None),
    (106, "Sg", "Seaborgium", None), (107, "Bh", "Bohrium", None), (108, "Hs", "Hassium", None),
    (109, "Mt", "Meitnerium", None), (110, "Ds", "Darmstadtium", None), (111, "Rg", "Roentgenium", None),
    (112, "Cn", "Copernicium", None), (113, "Nh", "Nihonium", None), (114, "Fl", "Flerovium", None),
    (115, "Mc", "Moscovium", None), (116, "Lv", "Livermorium", None), (117, "Ts", "Tennessine", None),
    (118, "Og", "Oganesson", None),
]

# Elements whose commodity carries "Is critical mineral 2025 = Yes" in the USGS MCS 2026 data
# release (the 2025 US critical minerals list). Tm is covered only as part of "Rare Earths".
CRITICAL_2025 = set("Al Sb As Ba Be Bi B Ce Cs Cr Co Cu Dy Er Eu F Gd Ga Ge C Hf Ho In Ir La Pb Li Lu Mg Mn Nd Ni Nb "
                    "Pd P Pt K Pr Re Rh Rb Ru Sm Sc Si Ag Ta Te Tb Ti Sn W V Yb Y Zn Zr Tm".split())

Z_OF = {sym: z for z, sym, _, _ in ELEMENTS}
NAME_OF = {sym: name for _, sym, name, _ in ELEMENTS}
WEIGHT = {sym: w for _, sym, _, w in ELEMENTS if w is not None}
SYMBOLS = [sym for _, sym, _, _ in ELEMENTS]


def position(z: int) -> tuple[int, int]:
    """(row, column) in an 18-column table; f-block rows sit at 8 and 9, columns 3-17."""
    if z == 1:
        return 1, 1
    if z == 2:
        return 1, 18
    if 3 <= z <= 10:
        return 2, (z - 2 if z <= 4 else z + 8)
    if 11 <= z <= 18:
        return 3, (z - 10 if z <= 12 else z)
    if 19 <= z <= 36:
        return 4, z - 18
    if 37 <= z <= 54:
        return 5, z - 36
    if 57 <= z <= 70:  # La-Yb
        return 8, z - 57 + 3
    if 89 <= z <= 102:  # Ac-No
        return 9, z - 89 + 3
    if 55 <= z <= 86:
        return 6, (z - 54 if z <= 56 else z - 68)
    if 87 <= z <= 118:
        return 7, (z - 86 if z <= 88 else z - 100)
    raise ValueError(z)


_TOKEN = re.compile(r"([A-Z][a-z]?)(\d*\.?\d*)|(\()|(\))(\d*\.?\d*)")


def parse_formula(formula: str) -> dict[str, float]:
    """Parse 'CaSO4(H2O)2' into {'Ca': 1, 'S': 1, 'O': 6, 'H': 4}."""
    stack: list[dict[str, float]] = [{}]
    for m in _TOKEN.finditer(formula):
        sym, n, open_, close, mult = m.groups()
        if sym:
            stack[-1][sym] = stack[-1].get(sym, 0.0) + (float(n) if n else 1.0)
        elif open_:
            stack.append({})
        elif close:
            grp = stack.pop()
            k = float(mult) if mult else 1.0
            for s, c in grp.items():
                stack[-1][s] = stack[-1].get(s, 0.0) + c * k
    return stack[0]


def mass_fractions(formula: str) -> dict[str, float]:
    comp = parse_formula(formula)
    total = sum(WEIGHT[s] * n for s, n in comp.items())
    return {s: WEIGHT[s] * n / total for s, n in comp.items()}


def frac(formula: str, element: str) -> float:
    """Mass fraction of `element` in `formula`."""
    return mass_fractions(formula).get(element, 0.0)


if __name__ == "__main__":
    assert abs(frac("Al2O3", "Al") - 0.5293) < 5e-4
    assert abs(frac("CaSO4(H2O)2", "Ca") - 0.2328) < 5e-4
    assert position(57) == (8, 3) and position(71) == (6, 3) and position(72) == (6, 4)
    assert position(103) == (7, 3) and position(118) == (7, 18)
    seen = {position(z) for z, *_ in ELEMENTS}
    assert len(seen) == 118
    print("ok")


# USGS names only the United States for Ne, Kr and Xe and lumps every other producer into 'Other countries',
# so their largest producer is unknown: no country shares for them.
NO_CONCENTRATION = {"Ne", "Kr", "Xe"}
