#!/usr/bin/env python
"""catalog_classify.py - catalog census of stock-material suppliers from their XML sitemaps.

Usage:
    python -I catalog_classify.py <downloads_dir> <out_dir> [--debug SITE]

Reads the raw sitemap files saved by fetch_sitemaps.py under <downloads_dir>/<site>/sitemaps/ (plus
sitemap_manifest.jsonl for the fetch time of each file), and two single pages saved by fetch_few.py under
<downloads_dir>/<site>/pages/ (Lesker's Material Deposition Chart, used to resolve opaque pgid codes).
Writes into <out_dir>:

    catalog_material_form_counts.csv         vendor x vendor_type x material_class x material_family x form
    catalog_material_form_detail_counts.csv  same, plus form_detail (e.g. 'sputtering target', 'tread plate')
    catalog_element_counts.csv               118 elements x research suppliers and metals stockists
    catalog_coverage.csv                     per vendor: URLs counted, shares unclassified / not in URL,
                                             plus one row per vendor looked at but not counted
    catalog_unknown_examples.txt             URLs that fell through the rules (for auditing)

Nothing here touches the network. Every count is a count of URLs in a downloaded sitemap (Strem: catalog
numbers, sizes merged; Professional Plastics: SKUs, language copies merged); the keyword rules below decide
the bucket. The rules are deliberately plain regexes over the URL slug so that they can be read and argued
with. 'not in URL' means the vendor's URL scheme does not carry that attribute (a per-material page, an opaque
code); 'unknown' means the rules missed. Known failure modes are listed in catalog_notes.md.
"""
import collections
import csv
import gzip
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------


def norm(s):
    """lower-case, turn every non-alphanumeric run into one space, pad with spaces."""
    s = unquote(html.unescape(s)).lower()
    s = s.replace("aluminum", "aluminium")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " " + s.strip() + " "


def page_urls(path):
    """Page URLs of a sitemap file: the first <loc> inside each <url> (image locs are skipped)."""
    body = path.read_bytes()
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return [html.unescape(m.decode("utf-8", "replace").strip())
            for m in re.findall(rb"<url>\s*<loc>\s*(.*?)\s*</loc>", body, flags=re.S)]


def manifest(downloads, site):
    """{sitemap url: (file path, fetched_utc)} for the successfully fetched sitemap files of a site."""
    out = {}
    mf = downloads / site / "sitemap_manifest.jsonl"
    if not mf.exists():
        return out
    for line in mf.read_text().splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("status") == 200 and r.get("file"):
            p = downloads / site / "sitemaps" / r["file"]
            if p.exists():
                out[r["url"]] = (p, r["fetched_utc"])
    return out


def urls_from(downloads, site, pattern):
    """(urls, source sitemap urls, latest fetch time) for sitemap URLs matching regex `pattern`."""
    mf = manifest(downloads, site)
    urls, srcs, times = [], [], []
    for u, (p, t) in mf.items():
        if re.search(pattern, u):
            got = page_urls(p)
            if got:
                urls += got
                srcs.append(u)
                times.append(t)
    seen, uniq = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq, srcs, (max(times) if times else "")


# ----------------------------------------------------------------------------
# chemical elements (symbol, IUPAC name, other spellings used in slugs)
# ----------------------------------------------------------------------------
ELEMENTS = [
    ("H", "hydrogen", []), ("He", "helium", []), ("Li", "lithium", []), ("Be", "beryllium", []),
    ("B", "boron", []), ("C", "carbon", []), ("N", "nitrogen", []), ("O", "oxygen", []),
    ("F", "fluorine", []), ("Ne", "neon", []), ("Na", "sodium", []), ("Mg", "magnesium", []),
    ("Al", "aluminium", ["aluminum"]), ("Si", "silicon", []), ("P", "phosphorus", ["phosphorous"]),
    ("S", "sulfur", ["sulphur"]), ("Cl", "chlorine", []), ("Ar", "argon", []), ("K", "potassium", []),
    ("Ca", "calcium", []), ("Sc", "scandium", []), ("Ti", "titanium", []), ("V", "vanadium", []),
    ("Cr", "chromium", []), ("Mn", "manganese", []), ("Fe", "iron", []), ("Co", "cobalt", []),
    ("Ni", "nickel", []), ("Cu", "copper", []), ("Zn", "zinc", []), ("Ga", "gallium", []),
    ("Ge", "germanium", []), ("As", "arsenic", []), ("Se", "selenium", []), ("Br", "bromine", []),
    ("Kr", "krypton", []), ("Rb", "rubidium", []), ("Sr", "strontium", []), ("Y", "yttrium", []),
    ("Zr", "zirconium", []), ("Nb", "niobium", ["columbium"]), ("Mo", "molybdenum", []),
    ("Tc", "technetium", []), ("Ru", "ruthenium", []), ("Rh", "rhodium", []), ("Pd", "palladium", []),
    ("Ag", "silver", []), ("Cd", "cadmium", []), ("In", "indium", []), ("Sn", "tin", []),
    ("Sb", "antimony", []), ("Te", "tellurium", []), ("I", "iodine", []), ("Xe", "xenon", []),
    ("Cs", "caesium", ["cesium"]), ("Ba", "barium", []), ("La", "lanthanum", []), ("Ce", "cerium", []),
    ("Pr", "praseodymium", []), ("Nd", "neodymium", []), ("Pm", "promethium", []),
    ("Sm", "samarium", []), ("Eu", "europium", []), ("Gd", "gadolinium", []), ("Tb", "terbium", []),
    ("Dy", "dysprosium", []), ("Ho", "holmium", []), ("Er", "erbium", []), ("Tm", "thulium", []),
    ("Yb", "ytterbium", []), ("Lu", "lutetium", []), ("Hf", "hafnium", []), ("Ta", "tantalum", []),
    ("W", "tungsten", ["wolfram"]), ("Re", "rhenium", []), ("Os", "osmium", []), ("Ir", "iridium", []),
    ("Pt", "platinum", []), ("Au", "gold", []), ("Hg", "mercury", []), ("Tl", "thallium", []),
    ("Pb", "lead", []), ("Bi", "bismuth", []), ("Po", "polonium", []), ("At", "astatine", []),
    ("Rn", "radon", []), ("Fr", "francium", []), ("Ra", "radium", []), ("Ac", "actinium", []),
    ("Th", "thorium", []), ("Pa", "protactinium", []), ("U", "uranium", []), ("Np", "neptunium", []),
    ("Pu", "plutonium", []), ("Am", "americium", []), ("Cm", "curium", []), ("Bk", "berkelium", []),
    ("Cf", "californium", []), ("Es", "einsteinium", []), ("Fm", "fermium", []),
    ("Md", "mendelevium", []), ("No", "nobelium", []), ("Lr", "lawrencium", []),
    ("Rf", "rutherfordium", []), ("Db", "dubnium", []), ("Sg", "seaborgium", []), ("Bh", "bohrium", []),
    ("Hs", "hassium", []), ("Mt", "meitnerium", []), ("Ds", "darmstadtium", []),
    ("Rg", "roentgenium", []), ("Cn", "copernicium", []), ("Nh", "nihonium", []),
    ("Fl", "flerovium", []), ("Mc", "moscovium", []), ("Lv", "livermorium", []),
    ("Ts", "tennessine", []), ("Og", "oganesson", []),
]
NAME2SYM = {}
for _sym, _name, _alts in ELEMENTS:
    NAME2SYM[_name] = _sym
    for _a in _alts:
        NAME2SYM[_a] = _sym
SYM2NAME = {s: n for s, n, _ in ELEMENTS}
SYMLOWER = {s.lower(): s for s, _, _ in ELEMENTS}
NONMETALS = {"H", "He", "B", "C", "N", "O", "F", "Ne", "Si", "P", "S", "Cl", "Ar", "Ge", "As", "Se",
             "Br", "Kr", "Te", "I", "Xe", "At", "Rn", "Og", "Ts"}

# Stems that name an element without spelling it out (binary compounds and a few oxo-anions).
# Used ONLY by the "name_or_stem" method of the element census.
STEMS = {
    "oxide": ["O"], "dioxide": ["O"], "trioxide": ["O"], "pentoxide": ["O"], "monoxide": ["O"],
    "sesquioxide": ["O"], "peroxide": ["O"], "hydroxide": ["O", "H"], "oxychloride": ["O", "Cl"],
    "hydride": ["H"], "nitride": ["N"], "carbide": ["C"], "boride": ["B"], "diboride": ["B"],
    "hexaboride": ["B"], "silicide": ["Si"], "disilicide": ["Si"],
    "fluoride": ["F"], "chloride": ["Cl"], "bromide": ["Br"], "iodide": ["I"],
    "sulfide": ["S"], "sulphide": ["S"], "disulfide": ["S"], "selenide": ["Se"], "diselenide": ["Se"],
    "telluride": ["Te"], "ditelluride": ["Te"], "phosphide": ["P"], "arsenide": ["As"],
    "antimonide": ["Sb"],
    "nitrate": ["N", "O"], "sulfate": ["S", "O"], "sulphate": ["S", "O"], "carbonate": ["C", "O"],
    "phosphate": ["P", "O"], "silicate": ["Si", "O"], "borate": ["B", "O"],
    "titanate": ["Ti", "O"], "zirconate": ["Zr", "O"], "tungstate": ["W", "O"],
    "molybdate": ["Mo", "O"], "vanadate": ["V", "O"], "chromate": ["Cr", "O"], "chromite": ["Cr", "O"],
    "aluminate": ["Al", "O"], "niobate": ["Nb", "O"], "tantalate": ["Ta", "O"], "ferrite": ["Fe", "O"],
    "stannate": ["Sn", "O"], "manganite": ["Mn", "O"], "manganate": ["Mn", "O"],
    "cobaltite": ["Co", "O"], "germanate": ["Ge", "O"], "acetate": ["C", "O", "H"],
    "alumina": ["Al", "O"], "zirconia": ["Zr", "O"], "silica": ["Si", "O"], "magnesia": ["Mg", "O"],
    "yttria": ["Y", "O"], "ceria": ["Ce", "O"], "titania": ["Ti", "O"], "hafnia": ["Hf", "O"],
    "quartz": ["Si", "O"], "sapphire": ["Al", "O"], "graphite": ["C"], "diamond": ["C"],
    "graphene": ["C"], "brass": ["Cu", "Zn"], "bronze": ["Cu", "Sn"], "steel": ["Fe"],
}

# ----------------------------------------------------------------------------
# material-family rules: (family, class, regex). First match wins, in this order.
# ----------------------------------------------------------------------------


def R(family, klass, pattern):
    return (family, klass, re.compile(r"(?<![a-z0-9])(?:" + pattern + r")(?![a-z0-9])"))


TOP_RULES = [
    R("PVC/acrylic alloy (Kydex, Boltaron)", "polymer", r"kydex|boltaron"),
    R("phenolic / epoxy laminate (G10, FR4, GPO)", "composite",
      r"phenolic|g ?10|fr ?4|g ?11|fr ?5|g ?7|g ?9|garolite|micarta|gpo ?[123]?|glass epoxy|bakelite|"
      r"durostone|laminates?|canvas|linen|glastic|g 10fr 4|phenolics|trespa"),
    R("carbon-fibre composite", "composite", r"carbon fib(?:er|re)s?|cfrp|carbon epoxy"),
    R("fibreglass / FRP", "composite",
      r"fiberglass|fibreglass|frp|grp|extren|pultruded|glass fib(?:er|re)|duragrid|duradek|duragrate|"
      r"composolite|dura ?tread|dura ?shield|dura ?grate|dura ?deck|dura ?grid|safrail|safplank"),
    R("aluminium composite panel (ACM)", "composite", r"acm|alpolic|dibond|alumin(?:i)?um composite"),
]

POLYMER_RULES = [
    R("PEEK", "polymer", r"peek|susta ?peek\w*|ketron|tecapeek|sustapeek|polyetheretherketone|polyether ether ketone"),
    R("PEI (Ultem)", "polymer", r"ultem|susta ?pei\w*|polyetherimide|pei|duratron u\d*|tecapei|semitron esd 410c?"),
    R("PAI (Torlon)", "polymer", r"torlon|polyamide ?imide|pai|duratron t\d*|tecator"),
    R("polyimide", "polymer",
      r"polyimide|vespel|kapton|meldin|duratron d\d*|tecasint|plavis|cirlex|upilex|"
      r"pi (?:film|coil|disc|sheet|rod|tube|powder|foil)"),
    R("PBI", "polymer", r"celazole|polybenzimidazole|pbi|duratron cu60\w*"),
    R("PPS", "polymer", r"pps|ryton|techtron|tecatron|polyphenylene ?sul(?:f|ph)ide|polyphenylenesul(?:f|ph)ide"),
    R("polysulfones (PSU/PES/PPSU)", "polymer",
      r"polysul(?:f|ph)one|sustason ?p\w*|udel|radel|psu|ppsu|pes|polyethersul(?:f|ph)one|polyphenylsulfone"),
    R("PPO (Noryl)", "polymer", r"noryl|susta ?ppo\w*|ppo|ppe|polyphenylene ?oxide|polyphenylene ether"),
    R("PTFE", "polymer", r"ptfe|teflon|rulon|fluorosint|polytetrafluoroethylene"),
    R("other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)", "polymer",
      r"pvdf|kynar|fep|pfa|etfe|tefzel|ectfe|halar|pctfe|aclon|kel f|neoflon|fluoropolymers?|"
      r"polyvinylidene ?fluoride|polychlorotrifluoroethylene|pvf|tedlar"),
    R("UHMW-PE", "polymer", r"uhmw|uhmwpe|tivar|polystone m|ultra high molecular\w*|lub ?x|armor x"),
    R("HDPE", "polymer",
      r"hdpe|high density polyethylene|starboard|seaboard|sanalite|densetec\w*|colorcore|colorboard|"
      r"playground|cutting ?board\w*|cutting colors|color ?core|marine ?board|king\w*"),
    R("LDPE", "polymer", r"ldpe|lldpe|low density polyethylene"),
    R("PET / polyester (incl. PETG, PBT)", "polymer",
      r"pet|petg|pet p|ertalyte\w*|polyesters?|mylar|melinex|tecapet|vivak|polyethylene ?terephthalate|"
      r"pbt|hydex\w*|polybutylene ?terephthalate|polyethylene naphthalate|pen|petp"),
    R("polyethylene (unspecified)", "polymer", r"polyethylene|pe|polythene"),
    R("polypropylene", "polymer", r"polypropylene|pp|propylux|polypro|polystone p"),
    R("PVC / CPVC", "polymer",
      r"pvc|cpvc|upvc|polyvinyl ?chloride|polyvinylchloride|sintra|komatex|flametec|vinyl|trovicel|corzan|celtec"),
    R("ABS", "polymer", r"abs|absylux|acrylonitrile butadiene styrene"),
    R("polystyrene", "polymer", r"polystyrene|hips|styrene|rexolite|ps"),
    R("acetal (POM)", "polymer",
      r"acetal|delrin|pom|polyoxymethylene|tecaform|acetron\w*|celcon|pomalux|sustarin|duracon"),
    R("nylon (polyamide)", "polymer",
      r"nylon|polyamides?|nylatron|nycast|nyloil|tecamid|tecast|pa ?6|pa ?66|pa ?12|pa ?11|ertalon|"
      r"hydlar|zytel|mc ?901|mc ?907|castnylon\w*|nylube|nyloil"),
    R("polycarbonate", "polymer",
      r"polycarbonate|lexan|makrolon|tuffak\w*|zelux|hygard|suntuf|sunsky|palsun"),
    R("acrylic (PMMA)", "polymer",
      r"acrylic\w*|plexiglas+|plexi|pmma|acrylite|lucite\w*|optix|perspex|polymethyl ?methacrylate|duraplex"),
    R("PMP (TPX)", "polymer", r"pmp|polymethylpentene|tpx"),
    R("LCP", "polymer", r"lcp|vectra|liquid crystal polymer"),
    R("cellulosics", "polymer", r"cellulose|cab|butyrate|cellophane|vulcanized fib(?:er|re)"),
    R("aramid (Nomex, Kevlar)", "polymer", r"nomex|kevlar|aramid|polyaramid|twaron"),
    R("other polyaryletherketone (PEK/PEKK)", "polymer", r"pekk|pek|paek"),
    R("biopolymer (PLA, PHB, PCL)", "polymer",
      r"pla|polylactic\w*|polyhydroxy\w*|phb|pcl|polycaprolactone|biopolymers?|starch"),
]

ELASTOMER_RULES = [
    R("silicone rubber", "elastomer", r"silicone"),
    R("fluoroelastomer (FKM/FFKM)", "elastomer",
      r"viton|fkm|ffkm|fluoroelastomer|perfluoroelastomer|kalrez|fluorocarbon"),
    R("nitrile (Buna-N)", "elastomer", r"nitrile|buna|nbr"),
    R("EPDM", "elastomer", r"epdm|ethylene propylene"),
    R("neoprene", "elastomer", r"neoprene|chloroprene"),
    R("polyurethane", "elastomer", r"polyurethane|urethane|hdu"),
    R("rubber (natural / other)", "elastomer", r"rubber|latex|sbr|butyl|santoprene|elastomers?|sorbothane|epichlorohydrin|eva foam"),
]

GENERIC_POLYMER = [
    R("polymer (other / unspecified)", "polymer",
      r"polymers?|plastics?|copolymers?|resins?|polyacrylonitrile|ionomer|polybutylene|polyvinyl\w*|"
      r"polyolefin|poly\w{6,}|semitron\w*|duratron|tooling board|precision board|megasheet"),
]

CERAMIC_RULES = [
    R("tungsten carbide", "ceramic", r"tungsten carbide|carbide blanks?|cemented carbide"),
    R("silicon carbide", "ceramic", r"silicon carbide"),
    R("silicon nitride", "ceramic", r"silicon nitride|sialon"),
    R("boron nitride", "ceramic", r"boron nitride"),
    R("aluminium nitride", "ceramic", r"aluminium nitride|shapal"),
    R("alumina", "ceramic", r"alumina|aluminium oxide|sapphire|ruby|supalox|corundum"),
    R("zirconia", "ceramic", r"zirconia|zirconium (?:di)?oxide|ysz|yttria stabili[sz]ed \w+"),
    R("magnesia", "ceramic", r"magnesia|magnesium oxide"),
    R("silica / quartz", "ceramic", r"quartz|fused silica|silicon dioxide|silica"),
    R("machinable glass-ceramic (Macor)", "ceramic", r"macor|glass ceramic"),
    R("glass", "glass", r"glass|borosilicate|pyrex|soda lime"),
    R("carbon / graphite / diamond", "other",
      r"graphite|pyrolytic \w+|hopg|glassy carbon|vitreous carbon|diamond(?! (?:tread|plate|grip|pattern|expanded))|"
      r"graphene|nanotubes?|fullerenes?"),
    R("organometallic / coordination compound", "other",
      r"acetylacetonate|\w*cyclopentadienyl\w*|\w*propoxide|\w*ethoxide|\w*butoxide|\w*methoxide|"
      r"carbonyl|hexafluorophosphate|triflate|trifluoromethanesulfonate|\w*amide|ethylhexanoate|"
      r"stearate|citrate|oxalate|\w*phosphine\w*|\w*ocene|naphthenate|neodecanoate|tartrate|gluconate|"
      r"lactate|formate|benzoate|\w*sulfonate|\w*porphyrin\w*|phthalocyanine|\w*pyridine\w*|"
      r"\w*phenyl\w*|\w*methyl\w*|\w*ethyl\w*|\w*butyl\w*|\w*propyl\w*"),
    R("salt (nitrate / sulfate / carbonate / phosphate / acetate / hydroxide)", "other",
      r"nitrate|sul(?:f|ph)ate|carbonate|phosphate|acetate|hydroxide|perchlorate|chlorate|"
      r"bromate|iodate|nitrite|sul(?:f|ph)ite|\w*hydrate|cyanide|thiocyanate|\w*borate|"
      r"hexafluoro\w+|tetrafluoro\w+"),
    R("mixed oxide (titanate / zirconate / ferrite / garnet ...)", "ceramic",
      r"titanate|zirconate|niobate|tantalate|ferrite|aluminate|tungstate|molybdate|vanadate|chromite|"
      r"chromate|manganite|manganate|cobaltite|stannate|silicate|garnet|spinel|perovskite|cuprate|"
      r"nickelate|germanate"),
    R("oxide (other)", "ceramic", r"\w*oxide|yttria|ceria|titania|hafnia"),
    R("nitride (other)", "ceramic", r"\w*nitride"),
    R("carbide (other)", "ceramic", r"\w*carbide"),
    R("boride", "ceramic", r"\w*boride"),
    R("silicide", "ceramic", r"\w*silicide"),
    R("fluoride", "other", r"\w*fluoride"),
    R("chalcogenide (sulfide / selenide / telluride)", "other",
      r"\w*sul(?:f|ph)ide|\w*selenide|\w*telluride"),
    R("pnictide (phosphide / arsenide / antimonide)", "other", r"phosphide|arsenide|antimonide"),
    R("halide salt (chloride / bromide / iodide)", "other", r"\w*chloride|\w*bromide|\w*iodide"),
    R("hydride", "other", r"\w*hydride"),
    R("ceramic (unspecified)", "ceramic", r"ceramics?|porcelain|steatite|mullite|cordierite|refractory"),
]

METAL_RULES = [
    R("stainless steel", "metal", r"stainless|inox|aisi 3\d\d\w?|aisi 4\d\d\w?"),
    R("carbon steel", "metal", r"low carbon|mild steel|carbon steel|plain carbon"),
    R("tool steel", "metal",
      r"tool steel|drill rod|high speed (?:tool )?steel|hss|flat stock|ground (?:square )?stock|"
      r"o ?1|a ?2|d ?2|s ?7|h ?13|m ?2|m ?42|w ?1|decarb free|air hardening|oil hardening|"
      r"water hardening|pre hardened"),
    R("alloy steel", "metal",
      r"alloy steel|4130|4140|4150|4340|8620|52100|6150|9310|chromoly|chrome moly|maraging|low alloy|"
      r"(?:cr|mo|ni|mn) (?:\w+ ){0,3}steel|ar ?400f?|ar ?500|a514|t1|armor plate"),
    R("cast iron", "metal", r"cast iron|ductile iron|gr[ae]y iron|dura bar"),
    R("carbon steel", "metal",
      r"steel|a36|1018|1020|1045|1117|1144|12l14|1215|a500|a513|a53|a106|a516|a572|a588|galvani[sz]ed|"
      r"hot rolled|cold rolled|cold finish\w*|rebar|corten|key stock|music wire"),
    R("brass", "metal", r"brass|cu\d+ zn\d+|naval brass|muntz"),
    R("bronze", "metal", r"bronze|cu\d+ sn\d+|gunmetal|oilite"),
    R("copper alloy (other: BeCu, CuNi, nickel silver)", "metal",
      r"beryllium copper|copper beryllium|cu\d+ be\d+|cupro ?nickel|copper nickel|cu\d+ ni\d+|"
      r"nickel silver|constantan|manganin"),
    R("nickel alloy", "metal",
      r"inconel\w*|monel\w*|hastelloy\w*|nichrome|incoloy\w*|nimonic\w*|invar|kovar|mu ?metal|permalloy|waspaloy|"
      r"evanohm\w*|thermocouple alloys?|chromel|"
      r"alumel|nitinol|ni\d+ (?:cr|fe|cu|co|mo|ti|mn|al|ga)\d+"),
    R("cobalt alloy", "metal", r"stellite|cobalt chrom\w+|co\d+ cr\d+|mp35n|elgiloy|l605|havar|phynox"),
    R("solder / fusible alloy", "metal", r"solder|fusible|babbitt|pewter"),
]

NOT_MATERIAL = ("not a stock material (tools, supplies, services)", "other")


def element_family(text):
    """Earliest element name in the text -> (family, class) or None."""
    best = None
    for m in re.finditer(r"(?<![a-z0-9])([a-z]+)(?![a-z0-9])", text):
        w = m.group(1)
        if w in NAME2SYM:
            best = NAME2SYM[w]
            break
    if best is None:
        return None
    name = SYM2NAME[best]
    if best == "Ni":
        return ("nickel alloy", "metal")
    if best == "C":
        return ("carbon / graphite / diamond", "other")
    return (name, "other" if best in NONMETALS else "metal")


def classify_family(text, chem_vendor=False, plastics_vendor=False):
    """Return (family, class). chem_vendor skips the polymer/elastomer trade-name rules, which
    misfire on chemical names (vinyl-, acetal, styrene ...)."""
    groups = []
    if not chem_vendor:
        groups += [TOP_RULES, POLYMER_RULES, ELASTOMER_RULES]
    groups += [CERAMIC_RULES, METAL_RULES]
    for rules in groups:
        for fam, klass, rx in rules:
            if rx.search(text):
                return fam, klass
    ef = element_family(text)
    if ef:
        return ef
    if not chem_vendor:
        for fam, klass, rx in GENERIC_POLYMER:
            if rx.search(text):
                return fam, klass
    return "unknown", "unknown"


# ----------------------------------------------------------------------------
# form rules: (form, detail, regex). First match wins.
# ----------------------------------------------------------------------------


def F(form, detail, pattern):
    return (form, detail, re.compile(r"(?<![a-z0-9])(?:" + pattern + r")(?![a-z0-9])"))


FORM_RULES = [
    F("other", "sputtering target", r"sputtering targets?|sputter targets?|targets?"),
    F("other", "crucible / boat / labware", r"crucibles?|boats?|labware|pouring lip"),
    F("other", "single crystal / wafer / substrate / optic", r"single crystals?|wafers?|substrates?|windows?|lens(?:es)?"),
    F("other", "fastener", r"bolts?|nuts?|washers?|screws?|fasteners?"),
    F("mesh", "mesh / gauze / expanded / perforated / grating",
      r"mesh|gauze|expanded|perforated|gratings?|grates?|wire cloth|weave|traction tread|grip ?strut|"
      r"safety grip|open grip|stair treads?|trench|drain"),
    F("sheet/plate", "tread plate", r"diamond (?:tread|plate|grip)|tread ?plate|tread ?brite|diamond ?tread"),
    F("sheet/plate", "pre-cut plate shapes (circles, rings, gussets)", r"circles?|gussets?|pre ?cut|circles rings"),
    F("other", "trim / edging / architectural part",
      r"trim|edging|j cap|u edging|stair nosing|corner guards?|hand ?rails?|pickets?|scrolls?|spears?|"
      r"ornamental|balusters?|post caps?|speed rail fittings?|fittings?"),
    F("other", "honeycomb", r"honeycombs?"),
    F("powder", "nanopowder / nanoparticles", r"nanopowders?|nanoparticles?|nano ?powder"),
    F("other", "nanomaterial (tubes, wires, dots)",
      r"nanotubes?|nanowires?|nanorods?|quantum dots?|nanofibers?|nanoplatelets?|nanospheres?|"
      r"nanocrystals?|nanofoils?|nanoprisms?|nanocubes?"),
    F("powder", "powder / granules", r"powders?|granules?|micropowders?|microspheres?"),
    F("other", "pellets / shot / lump / ingot / pieces",
      r"pellets?|shot|lumps?|pieces|ingots?|flakes?|chunks?|granular|slugs?|sponge|needles?|"
      r"evaporation materials?|chips?|turnings|rocks?|briquettes?"),
    F("other", "disc", r"discs?|disks?"),
    F("foil", "foil / shim / leaf", r"foils?|shim|shims|leaf|light tight|microfoil|microleaf|ribbons?"),
    F("foil", "film (polymer; counted with foil)", r"films?|membranes?"),
    F("wire", "wire / filament", r"wires?|filaments?|cable|thermocouple"),
    F("tube/pipe", "tube / pipe", r"tubes?|tubing|pipes?|dom|capillar\w+|conduit|sleeves?"),
    F("angle/channel/beam", "structural shape (angle, channel, beam, tee)",
      r"angles?|channels?|beams?|tees?|tee bar|zee|structurals?|structural shapes|wide flange"),
    F("sheet/plate", "sheet / plate / strip / block",
      r"sheets?|plates?|strips?|slabs?|blocks?|panels?|boards?|tooling plate|veneers?"),
    F("rod", "rod / round bar / shafting",
      r"rods?|round bars?|rounds?|shafting|shafts?|dowels?|cylinders?|sticks?"),
    F("bar", "bar (flat, square, hex, rectangular)",
      r"bars?|flats?|squares?|hex|hexagons?|rectang\w+|flat stock|ground stock|key stock|billets?|rebar"),
    F("sheet/plate", "coil", r"coils?"),
    F("other", "fabric / fibre / felt", r"fabrics?|fib(?:er|re)s?|felt|cloth|woven|yarn|roving|wool"),
    F("other", "foam", r"foams?"),
    F("other", "ball / bead / sphere", r"balls?|beads?|spheres?"),
    F("other", "tape", r"tapes?"),
    F("other", "liquid / solution / paste / ink",
      r"solutions?|pastes?|inks?|dispersions?|suspensions?|liquids?|standards?|slurr\w+|gas|concentrate"),
    F("other", "isotope", r"isotopes?"),
    F("other", "profile / extrusion / wear part", r"profiles?|extrusions?|wear ?strips?|accessories"),
    F("other", "shapes / parts / specimens", r"pucks?|specimens?|samples?|parts|springs?|flanges?|bands?|cubes?|"
                                             r"rings?|sleeves?|blanks?|preforms?"),
]

# Fabricated goods, supplies and site pages that are not stock material (checked before the family rules
# for every vendor except the chemical suppliers).
NOT_MATERIAL_RX = re.compile(
    r"(?<![a-z0-9])(?:sneeze guards?|dividers?|partitions?|outrigger pads?|disinfectant|splash guards?|"
    r"aerosol|cubicle|storm panel|hurricane|prep finish|abrasives?|adhesives?|adhesive applicators?|"
    r"cleaners?|degreasers?|lacquers?|paints?|patinas?|polish|primers?|sealants?|gift cards?|"
    r"shipping|returns|policy|policies|contact us|careers?|blog|login|cart|faqs?|about us|privacy|"
    r"track order|request quote|rfq|gallery|industries|line card|company|resources|"
    r"vacuum bagging|mold release|pumps hoses|tools?|clamps?|pins?|clips?|resins? adhesives|epoxies|"
    r"resin systems|starter kits?|kits?|bubblers?|equipment|connectors?|joints?|bladder molds?|bond line|"
    r"dispensing guns?|plugs?|caps|tips|account|hidden|west system|peel ply|bags|fully assembled|collets?|clevis|"
    r"mounted|mounts?|scotch weld|studs?)(?![a-z0-9])")


def classify_form(text):
    for form, detail, rx in FORM_RULES:
        if rx.search(text):
            return form, detail
    return "unknown", "unknown"


# ----------------------------------------------------------------------------
# vendor extractors. Each returns (records, source_urls, retrieved_utc, method, note)
# record = dict(level, text, url, [family, klass, form, detail] overrides)
# ----------------------------------------------------------------------------


def v_metalsupermarkets(dl):
    urls, src, t = urls_from(dl, "metalsupermarkets.com", r"product(-category)?-sitemap\.xml$")
    recs = []
    for u in urls:
        p = urlparse(u).path.strip("/").split("/")
        if p[0] == "product" and len(p) == 2:
            recs.append(dict(level="product", text=norm(p[1]), url=u))
        elif p[0] == "metals" and len(p) >= 2:
            recs.append(dict(level="category", text=norm(p[-1]), url=u))
    m = ("slug keywords: /product/<material>-<shape>-<grade>/ = one product page (material x shape x grade); "
         "/metals/<material>[-<shape>]/ = category page")
    return recs, src, t, m


def v_metalsdepot(dl):
    urls, src, t = urls_from(dl, "metalsdepot.com", r"sitemap\.xml$")
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if not p or not (p[0].endswith("-products") or p[0] in ("specialty-metals",)):
            continue
        lvl = "category" if len(p) <= 2 else "product"
        r = dict(level=lvl, text=norm(" ".join(p)), url=u, formtext=norm(p[-1]) if len(p) > 1 else " ")
        recs.append(r)
    m = ("path keywords: /<material>-products/<shape page>[/<item>]; family from the whole path, "
         "form from the last path segment; non-catalog pages (about, contact, gear) dropped")
    return recs, src, t, m


def v_ims(dl):
    urls, src, t = urls_from(dl, "industrialmetalsupply.com", r"sitemap\.xml$")
    recs = []
    nonmat = {"shop-supplies", "tools", "welding", "fence-rail", "projects", "gift-cards", "hardware",
              "fasteners", "abrasives", "safety", "paint", "clearance", "new-arrivals", "rust-prevention",
              "metal-finishing", "magnets", "books", "remnants", "services"}
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if not p or p[0] != "products" or len(p) < 2:
            continue
        r = dict(level="category", text=norm(" ".join(p[1:])), url=u,
                 formtext=norm(" ".join(p[2:])) if len(p) > 2 else " ")
        if p[1] == "copper-brass":
            # IMS groups copper and brass; the alloy number in the slug tells them apart (110 = copper C110)
            g = p[2] if len(p) > 2 else ""
            if re.match(r"1(?:01|02|10|22)-", g):
                r.update(family="copper", klass="metal", text=norm("copper c110 " + " ".join(p[2:])))
            elif re.match(r"(?:2[2-8]0|3[3-6]0|353|464|485)-", g):
                r.update(family="brass", klass="metal")
            else:
                r.update(family="copper / brass (IMS groups them)", klass="metal")
        if p[1] in nonmat:
            r.update(family=NOT_MATERIAL[0], klass=NOT_MATERIAL[1], form="other", detail="not a stock form")
        recs.append(r)
    m = ("path keywords: /products/<material>/<shape...>; family from path, form from segments after the "
         "material; tool/supply/welding/fence branches counted as 'not a stock material'")
    return recs, src, t, m


def v_ryerson(dl):
    urls, src, t = urls_from(dl, "ryerson.com", r"/store/sitemap/")
    fam = {"carbon": ("carbon steel", "metal"), "stainless-steel": ("stainless steel", "metal"),
           "alloy": ("alloy steel", "metal"), "aluminum": ("aluminium", "metal"),
           "brass-copper-bronze": ("copper / brass / bronze (Ryerson groups them)", "metal"),
           "nickel": ("nickel alloy", "metal")}
    frm = {"bar": None, "tube": ("tube/pipe", "tube / pipe"), "pipe": ("tube/pipe", "tube / pipe"),
           "sheet": ("sheet/plate", "sheet / plate / strip / block"),
           "plate": ("sheet/plate", "sheet / plate / strip / block"),
           "coil": ("sheet/plate", "coil"), "tread-plate": ("sheet/plate", "sheet / plate / strip / block"),
           "structural": ("angle/channel/beam", "structural shape (angle, channel, beam, tee)"),
           "expanded-metal": ("mesh", "mesh / gauze / expanded / perforated / grating"),
           "coiled-bar": ("rod", "rod / round bar / shafting")}
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if len(p) < 2 or p[0] != "store" or p[1] not in fam:
            continue
        r = dict(level="category", text=norm(" ".join(p[1:])), url=u, family=fam[p[1]][0], klass=fam[p[1]][1])
        if len(p) >= 3:
            if p[2] == "bar":
                shape = p[3] if len(p) > 3 else ""
                if shape == "round":
                    r.update(form="rod", detail="rod / round bar / shafting")
                else:
                    r.update(form="bar", detail="bar (flat, square, hex, rectangular)")
            elif p[2] in frm:
                r.update(form=frm[p[2]][0], detail=frm[p[2]][1])
        else:
            r.update(form="unknown", detail="material landing page (no form in URL)")
        recs.append(r)
    m = ("path lookup, no keywords: /store/<material>/<form>/<shape>/; material and form read from fixed "
         "path positions; account/checkout pages dropped")
    return recs, src, t, m


def v_alro(dl):
    urls, src, t = urls_from(dl, "alro.com", r"sitemap\.xml$")
    fam = {"CARBON STEEL": ("carbon steel", "metal"), "ALUMINUM": ("aluminium", "metal"),
           "ALLOY": ("alloy steel", "metal"), "TOOL STEEL": ("tool steel", "metal"),
           "STAINLESS STEEL": ("stainless steel", "metal"), "CAST IRON": ("cast iron", "metal"),
           "BRONZE": ("bronze", "metal"), "COPPER": ("copper", "metal"), "BRASS": ("brass", "metal")}
    frm = {"BARS": ("bar", "bar (Alro 'Bars' includes rounds)"), "PLATE": ("sheet/plate", "sheet / plate / strip / block"),
           "SHEET": ("sheet/plate", "sheet / plate / strip / block"), "PIPE / TUBE": ("tube/pipe", "tube / pipe"),
           "PIPE /": ("tube/pipe", "tube / pipe"),
           "STRUCTURAL": ("angle/channel/beam", "structural shape (angle, channel, beam, tee)"),
           "EXPANDED METAL": ("mesh", "mesh / gauze / expanded / perforated / grating"),
           "GRATING": ("mesh", "mesh / gauze / expanded / perforated / grating"), "OTHER": ("other", "other (Alro 'Other')")}
    recs = []
    for u in urls:
        pu = urlparse(u)
        if "Metals_Gridpt.aspx" in pu.path:
            q = parse_qs(pu.query)
            mat = q.get("Mat", [""])[0].strip().upper()
            typ = q.get("Type", [""])[0].strip().upper()
            gpn = q.get("gpn", [""])[0]
            r = dict(level="product", text=norm(gpn + " " + mat + " " + typ), url=u, vendor_split="Alro (metals)")
            if mat in fam:
                r.update(family=fam[mat][0], klass=fam[mat][1])
            if typ in frm:
                r.update(form=frm[typ][0], detail=frm[typ][1])
            recs.append(r)
        elif "/divPlastics/PlasticsProduct_" in pu.path:
            name = pu.path.split("PlasticsProduct_")[1].replace(".aspx", "")
            name = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Za-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])|(?<=[A-Z])(?=[A-Z][a-z])",
                          " ", name)
            recs.append(dict(level="product", text=norm(name), url=u, plastics=True, noform=True,
                             vendor_split="Alro (plastics)"))
    m = ("metals: query parameters Mat= (material) and Type= (form) of each /divSteel/Metals_Gridpt.aspx "
         "grade page, no keywords; plastics: brand/polymer keywords on /divPlastics/PlasticsProduct_<Name>.aspx")
    return recs, src, t, m


def v_interstate(dl):
    urls, src, t = urls_from(dl, "interstateplastics.com", r"sitemap\.xml$")
    recs = []
    frm = {"sheet": ("sheet/plate", "sheet / plate / strip / block"), "rod": ("rod", "rod / round bar / shafting"),
           "tube": ("tube/pipe", "tube / pipe"), "profile": ("other", "profile / extrusion / wear part"),
           "accessories": ("other", "accessories (fabricated parts, tools, adhesives)"),
           "film": ("foil", "film (polymer; counted with foil)"), "bar": ("bar", "bar (flat, square, hex, rectangular)")}
    for u in urls:
        path = unquote(urlparse(u).path.strip("/"))
        if not path.lower().endswith(".php"):
            continue
        toks = path[:-4].split("-")
        if len(toks) < 3:
            continue
        ftok = toks[-2].lower()
        r = dict(level="product", text=norm(" ".join(toks[:-1])), url=u)
        if ftok in frm:
            r.update(form=frm[ftok][0], detail=frm[ftok][1])
            r["text"] = norm(" ".join(toks[:-2]))
            r["acc"] = ftok == "accessories"
        recs.append(r)
    m = ("slug keywords: <Material words>-<Form>-<SKU>.php = one product page; form is the token before the "
         "SKU code (Sheet, Rod, Tube, Profile, Accessories); family from polymer/brand keywords; "
         "'-cpNNN' content pages dropped")
    return recs, src, t, m


def v_boedeker(dl):
    urls, src, t = urls_from(dl, "boedeker.com", r"ProductSiteMap\.xml$")
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if not p or p[0] != "Product":
            continue
        if len(p) == 2:
            recs.append(dict(level="product", text=norm(p[1]), url=u, noform=True))
        elif len(p) >= 3:
            sku = p[1].upper()
            r = dict(level="sku", text=norm(p[2]), url=u)
            pre = re.match(r"[A-Z]+", sku)
            pre = pre.group(0) if pre else ""
            if pre in ("CS", "S"):
                r.update(form="sheet/plate", detail="sheet / plate (SKU prefix S/CS, thickness + WxL)")
            elif pre in ("CR", "R"):
                r.update(form="rod", detail="rod (SKU prefix R/CR, diameter + length)")
            elif pre in ("CT", "T"):
                r.update(form="tube/pipe", detail="tube (SKU prefix T/CT, OD + ID + length)")
            recs.append(r)
    m = ("/Product/<SKU>/<Material-Name> = one size (SKU); /Product/<Material-Name> = one material page; "
         "family from polymer/brand keywords on the name; form INFERRED from the SKU prefix and its dimension "
         "pattern (S/CS = thickness+WxL -> sheet/plate, R/CR = diameter+length -> rod, T/CT = OD+ID+length -> tube)")
    return recs, src, t, m


def v_plasticsintl(dl):
    urls, src, t = urls_from(dl, "plasticsintl.com", r"xmlsitemap$")
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if len(p) == 2 and p[0] == "products":
            recs.append(dict(level="product", text=norm(p[1]), url=u, noform=True))
    m = "slug keywords: /products/<material-grade> = one material grade page (form rarely in the slug)"
    return recs, src, t, m


def v_goodfellow(dl):
    urls, src, t = urls_from(dl, "goodfellow.com", r"sitemap_us\.xml$")
    khint = {"metals": "metal", "alloys": "metal", "precious-metals": "metal", "rare-earth-metals": "metal",
             "polymers": "polymer", "biopolymers": "polymer", "ceramics": "ceramic", "glasses": "glass",
             "composites": "composite", "polymer-composites": "composite"}
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if len(p) < 2 or p[0] != "usa":
            continue
        if p[1] in ("resources", "brands"):
            continue
        if p[1] == "material":
            if len(p) >= 4:
                r = dict(level="category", text=norm(" ".join(p[3:])), url=u, form="not in URL",
                         detail="material category page (no form in URL)")
                r["khint"] = khint.get(p[2])
                r["gclass"] = p[2]
                recs.append(r)
            continue
        if p[1] == "form":
            if len(p) >= 3:
                recs.append(dict(level="category", text=norm(" ".join(p[2:])), url=u, family="not in URL",
                                 klass="not in URL", formonly=True))
            continue
        if len(p) != 2:
            continue
        slug = p[1]
        if slug.endswith("-group"):
            recs.append(dict(level="product", text=norm(slug[:-6]), url=u, gf=True))
        else:
            recs.append(dict(level="product", text=norm(slug), url=u, gf=True, loose=True))
    m = ("slug keywords: /usa/<material>-<form>-group = one material in one form (several sizes behind it); "
         "other root slugs = single products; /usa/material/<class>/<material> = category (class read from the "
         "path); alloys also matched by composition tokens (cu63 zn37 = brass); 'coil' counted as foil; "
         "resources/brands pages dropped")
    return recs, src, t, m


NEWS_WORDS = set("""the and for with from that how why new researchers scientists study using could can may
will into their its more than make makes made developed develops develop discover discovered finds shows
reveals team university announces what when where who this these those are was were has have been being
our your you we they not but about over under after before first future world next way ways toward
towards without between through during could would should now just like up out off than then also
breakthrough discovery research engineers physicists chemists scientist professor announce announced""".split())
CAS_END = re.compile(r"-\d{2,7}-\d{2}-\d$")
CAS_START = re.compile(r"^\d{2,7}-\d{2}-\d-")


AE_MATERIAL_WORD = re.compile(
    r"(?<![a-z0-9])(?:alloys?|\w*oxides?|\w*nitrides?|\w*carbides?|\w*borides?|\w*silicides?|\w*fluorides?|"
    r"\w*chlorides?|\w*bromides?|\w*iodides?|\w*sul(?:f|ph)ides?|\w*selenides?|\w*tellurides?|\w*ates?|"
    r"sputtering|targets?|powders?|nanoparticles?|nanopowders?|foils?|wires?|rods?|pellets?|isotopes?|"
    r"crystals?|wafers?|solutions?|metal|steel|ceramics?|glass|polymers?)(?![a-z0-9])")


def ae_is_product(slug):
    """American Elements root slugs mix product pages, element essays, country pages and news headlines.
    Product = carries a CAS number at either end; or (no headline word, at most 8 tokens, and at least one
    element name or material/form keyword). '*.html', '*-element-paragraph' and sitemap URLs are dropped."""
    low = slug.lower()
    if low.endswith(".html") or "element-paragraph" in low or low.startswith("sitemap"):
        return False
    if re.sub(r"-0$", "", low) in NAME2SYM:
        return False  # /nitrogen, /fluorine-0 ... are element overview pages, not products
    if CAS_END.search(slug) or CAS_START.search(slug):
        return True
    toks = low.split("-")
    if any(tk in NEWS_WORDS for tk in toks):
        return False
    if len(toks) > 8:
        return False
    t = norm(slug)
    return bool(AE_MATERIAL_WORD.search(t)) or any(w in NAME2SYM for w in t.split())


def v_americanelements(dl):
    urls, src, t = urls_from(dl, "americanelements.com", r"sitemap\.xml\?page=\d+$")
    recs = []
    dropped = collections.Counter()
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if len(p) != 1:
            dropped[p[0] if p else "(root)"] += 1
            continue
        slug = p[0]
        if not ae_is_product(slug):
            dropped["news-like root slug"] += 1
            continue
        r = dict(level="product", text=norm(slug), url=u, chem=True, noform=True)
        if CAS_START.search(slug):
            r["cas_first"] = True
        recs.append(r)
    m = ("root-level slugs only (/cas/, /research/, /event/ dropped); product = slug carries a CAS number at "
         "either end, or has no headline word and <= 8 tokens; family = compound type by suffix keyword "
         "(oxide, nitride, chloride ...) else first element name; polymer trade-name rules switched off")
    v_americanelements.dropped = dropped
    return recs, src, t, m


def v_msc(dl):
    urls, src, t = urls_from(dl, "mscdirect.com", r"sitemap-pdp-navigation-00\.xml$")
    seen = {}
    for u in urls:
        pu = urlparse(u)
        navid = parse_qs(pu.query).get("navid", [None])[0]
        segs = [s for s in pu.path.split("/") if s]
        if not segs or segs[0] != "browse":
            continue
        segs = segs[1:]
        if segs and segs[0] == "tn":
            segs = segs[1:]
        key = navid or pu.path
        if key not in seen or len(segs) > len(seen[key][0]):
            seen[key] = (segs, u)
    recs = []
    nonraw = 0
    for key, (segs, u) in seen.items():
        if not segs:
            continue
        if segs[0] != "Raw-Materials":
            nonraw += 1
            continue
        sub = segs[1:]
        if not sub:
            continue
        r = dict(level="category", text=norm(" ".join(sub)), url=u, formtext=norm(sub[-1]))
        if sub[0] in ("Heat-Treating-Ovens-Accessories", "Scratch-Removers-Cleaning-Chemicals") or \
                re.search(r"Punch|Assortments|Compounds", sub[-1]):
            r.update(family=NOT_MATERIAL[0], klass=NOT_MATERIAL[1], form="other", detail="not a stock form")
        recs.append(r)
    recs.append(dict(level="category", text=" ", url="", family="not a stock material (all other MRO categories)",
                     klass="other", form="other", detail="not a stock form", n=nonraw))
    m = ("category tree: unique navid under /browse/[tn/]Raw-Materials/...; family and form from category-name "
         "keywords; every category outside Raw-Materials is counted in one 'not a stock material' row so the "
         "share of the category tree is visible")
    return recs, src, t, m


def lesker_chart(dl):
    """{(page type, pgid): (material name, formula)} from Lesker's Material Deposition Chart, one public page
    saved by fetch_few.py (robots.txt allows /newweb/deposition_materials/). Each chart row links to the
    sputter-target and evaporation-material pages (?pgid=...) of one material."""
    from bs4 import BeautifulSoup
    d = dl / "lesker.com" / "pages"
    f = d / "www.lesker.com_newweb_deposition_materials_materialdepositionchart.cfm_pgid_0.html"
    out, t = {}, ""
    if not f.exists():
        return out, t
    for line in (dl / "lesker.com" / "pages_manifest.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("file") == f.name:
            t = r["fetched_utc"]
    soup = BeautifulSoup(f.read_bytes(), "lxml")
    for tr in soup.find_all("tr"):
        cells = [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]
        for a in tr.find_all("a"):
            m = re.search(r"depositionmaterials_(sputtertargets|evaporationmaterials)_1\.cfm\?pgid=([A-Za-z0-9_]+)",
                          a.get("href") or "")
            if m and len(cells) >= 3 and cells[1]:
                out[(m.group(1), m.group(2).lower())] = (cells[1], cells[2])
    return out, t


SYMBOLS = {s for s, _, _ in ELEMENTS}


def formula_elements(formula):
    """Element symbols in a chart formula such as 'Al 2 O 3' or 'Al/Cu 99/1 wt%'."""
    return [x for x in re.findall(r"[A-Z][a-z]?", formula) if x in SYMBOLS]


def v_lesker(dl):
    urls, src, t = urls_from(dl, "lesker.com", r"sitemap\.xml$")
    chart, tchart = lesker_chart(dl)
    recs = []
    for u in urls:
        pu = urlparse(u)
        q = parse_qs(pu.query).get("pgid", [""])[0].lower()
        if not q or q == "0":
            continue
        kind = ("sputtertargets" if "depositionmaterials_sputtertargets_1.cfm" in pu.path else
                "evaporationmaterials" if "depositionmaterials_evaporationmaterials_1.cfm" in pu.path else None)
        if kind is None:
            continue
        r = dict(level="product", url=u, chem=True)
        if kind == "sputtertargets":
            r.update(form="other", detail="sputtering target")
        else:
            r.update(form="other", detail="pellets / shot / lump / ingot / pieces")
        if (kind, q) in chart:
            name, formula = chart[(kind, q)]
            r.update(text=norm(name), lesker_name=name, lesker_formula=formula)
        else:
            r.update(text=" ", family="unknown (pgid not in chart)", klass="unknown")
            mm = re.fullmatch(r"([a-z]{1,2})\d*", q)
            sym = mm and {k.lower(): k for k in SYMBOLS}.get(mm.group(1))
            if sym and [e[0] for e in ELEMENTS].index(sym) < 83 and sym not in ("Tc", "Pm", "He", "Ne", "Ar", "Kr", "Xe"):
                r["lesker_prefix_sym"] = sym
        recs.append(r)
    m = ("deposition-material pages only (?pgid=<code>, one page per material and source type: sputter target or "
         "evaporation material); the opaque pgid is resolved to a material name and formula through the links of "
         "Lesker's public Material Deposition Chart page (fetched once, " + (tchart or "n/a") + "); family from "
         "the name, elements from the formula")
    return recs, src, t, m


def v_strem(dl):
    urls, src, t = urls_from(dl, "strem.com", r"sitemap-product-1\.xml$")
    seen = {}
    for u in urls:
        m = re.search(r"/product/(\d{2})-(\d{4})", u)
        if m:
            seen.setdefault(m.group(1) + "-" + m.group(2), (m.group(1), u))
    recs = []
    for cat, (pre, u) in seen.items():
        recs.append(dict(level="catalog number", text=" ", url=u, family="chemical (name not in URL)",
                         klass="other", form="not in URL", detail="catalog number; sizes merged",
                         strem_prefix=pre))
    m = ("product sitemap: /product/<NN-NNNN>-<size>; sizes merged into one catalog number; URLs carry no name, "
         "so family and form are not classified; the 2-digit prefix is read as the atomic number of the principal "
         "element for the element census only")
    return recs, src, t, m


def v_rockwest(dl):
    urls, src, t = urls_from(dl, "rockwestcomposites.com", r"sitemap\.xml$")
    recs = []
    opaque = 0
    for u in urls:
        pu = urlparse(u)
        path = pu.path.strip("/")
        if not path or pu.query or "demandware" in path or "/" in path:
            continue
        if path.endswith(".html"):
            opaque += 1
            continue
        r = dict(level="category", text=norm(path), url=u)
        recs.append(r)
    v_rockwest.product_pages = opaque
    m = ("category slugs only (/carbon-fiber-plates, /fiberglass-tubes ...); product pages are numeric or coded "
         "(46412-fwg.html, t-rnd-472.html) and are not classified; search/filter URLs dropped")
    return recs, src, t, m


def v_emco(dl):
    urls, src, t = urls_from(dl, "emcoplastics.com", r"sitemap\.xml$")
    recs = []
    for u in urls:
        p = [s for s in urlparse(u).path.split("/") if s]
        if len(p) != 1:
            continue
        recs.append(dict(level="page", text=norm(p[0]), url=u, noform=True))
    m = ("root-level page slugs (material, brand, service and industry pages are mixed; blog dropped); family "
         "from polymer/brand keywords; a slug with no material keyword stays 'unknown' and may not be a product")
    return recs, src, t, m


def v_dragonplate(dl):
    urls, src, t = urls_from(dl, "dragonplate.com", r"sitemap\.xml$")
    recs = []
    for u in urls:
        pu = urlparse(u)
        path = pu.path.strip("/")
        if not path or pu.query or "/" in path:
            continue
        recs.append(dict(level="product", text=norm(path.replace("_", "-")), url=u))
    m = ("root slugs = one product page per size (carbon-fibre sheet/tube/angle ...); family and form from slug "
         "keywords; 'carbon' without 'fiber' is read as carbon-fibre composite because the shop sells nothing else")
    return recs, src, t, m


# Professional Plastics SKU codes: <form letter><material code><colour code><dimensions>, e.g.
# snylbk1.250x24.000x48.000ext = Sheet NYLon BlacK 1.25 x 24 x 48; rnylna3.250ext = Rod nylon natural 3.25 dia;
# tvincl.750x1.250x100ft = Tube vinyl clear ID x OD x length. Only s/r/t are decoded as forms; the material code
# table covers the common codes and leaves the rest 'unknown'.
PP_FORM = {"s": ("sheet/plate", "sheet (SKU prefix s, thickness x W x L)"),
           "r": ("rod", "rod (SKU prefix r, diameter [x length])"),
           "t": ("tube/pipe", "tube (SKU prefix t, ID x OD x length)")}
PP_NOT = ("sneezeguard", "fabwedgeseal", "hscrew", "hweld", "fit", "hpad", "hnut", "hbolt", "hwasher", "fabduct",
          "fabkwik", "fabmiss", "fabp", "fabs", "cleaner", "pulltap", "oring", "hferrul", "hdri", "cem")
PP_MAT = [
    ("plexi", "acrylic (PMMA)"), ("optix", "acrylic (PMMA)"), ("acrylite", "acrylic (PMMA)"), ("acr", "acrylic (PMMA)"),
    ("pmma", "acrylic (PMMA)"), ("lexan", "polycarbonate"), ("makrolon", "polycarbonate"), ("tuffak", "polycarbonate"),
    ("pc", "polycarbonate"), ("nylatron", "nylon (polyamide)"), ("nycast", "nylon (polyamide)"),
    ("nyl", "nylon (polyamide)"), ("hdpe", "HDPE"), ("hdcb", "HDPE"), ("ldpe", "LDPE"), ("uhmw", "UHMW-PE"),
    ("durasurf", "UHMW-PE"), ("tivar", "UHMW-PE"), ("pvdf", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("kynar", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("fep", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("pfa", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("etfe", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("ectfe", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("pctfe", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"),
    ("delrin", "acetal (POM)"), ("del", "acetal (POM)"), ("ace", "acetal (POM)"), ("pom", "acetal (POM)"),
    ("ptfe", "PTFE"), ("tfe", "PTFE"), ("rulon", "PTFE"), ("cpvc", "PVC / CPVC"), ("pvc", "PVC / CPVC"),
    ("vin", "PVC / CPVC"), ("peek", "PEEK"), ("ketron", "PEEK"), ("torlon", "PAI (Torlon)"), ("tor", "PAI (Torlon)"),
    ("ultem", "PEI (Ultem)"), ("ult", "PEI (Ultem)"), ("pei", "PEI (Ultem)"),
    ("petg", "PET / polyester (incl. PETG, PBT)"), ("pet", "PET / polyester (incl. PETG, PBT)"),
    ("abs", "ABS"), ("rex", "polystyrene"), ("hips", "polystyrene"), ("noryl", "PPO (Noryl)"), ("nor", "PPO (Noryl)"),
    ("ppsu", "polysulfones (PSU/PES/PPSU)"), ("psu", "polysulfones (PSU/PES/PPSU)"), ("pps", "PPS"),
    ("pp", "polypropylene"), ("vespel", "polyimide"), ("kapton", "polyimide"), ("meldin", "polyimide"),
    ("celazole", "PBI"), ("pbi", "PBI"), ("can", "phenolic / epoxy laminate (G10, FR4, GPO)"),
    ("lin", "phenolic / epoxy laminate (G10, FR4, GPO)"), ("gpo", "phenolic / epoxy laminate (G10, FR4, GPO)"),
    ("g10", "phenolic / epoxy laminate (G10, FR4, GPO)"), ("g11", "phenolic / epoxy laminate (G10, FR4, GPO)"),
    ("fr4", "phenolic / epoxy laminate (G10, FR4, GPO)"), ("fr", "phenolic / epoxy laminate (G10, FR4, GPO)"),
    ("pap", "phenolic / epoxy laminate (G10, FR4, GPO)"), ("sil", "silicone rubber"), ("neo", "neoprene"),
    ("viton", "fluoroelastomer (FKM/FFKM)"), ("epdm", "EPDM"), ("buna", "nitrile (Buna-N)"),
    ("ure", "polyurethane"), ("g", "phenolic / epoxy laminate (G10, FR4, GPO)"),
    ("rich", "phenolic / epoxy laminate (G10, FR4, GPO)"), ("nomex", "aramid (Nomex, Kevlar)"),
    ("macor", "machinable glass-ceramic (Macor)"), ("kyd", "PVC/acrylic alloy (Kydex, Boltaron)"),
    ("vesp", "polyimide"), ("kapt", "polyimide"), ("pim", "polyimide"), ("pi", "polyimide"),
    ("myc", "ceramic (unspecified)"), ("myl", "PET / polyester (incl. PETG, PBT)"),
    ("meline", "PET / polyester (incl. PETG, PBT)"), ("his", "polystyrene"), ("fish", "cellulosics"),
    ("tefzel", "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)"), ("grav", "polymer (other / unspecified)"),
    ("eng", "polymer (other / unspecified)"), ("ty", "polymer (other / unspecified)"),
]
PP_CLASS = {"machinable glass-ceramic (Macor)": "ceramic", "ceramic (unspecified)": "ceramic",
            "silicone rubber": "elastomer", "neoprene": "elastomer", "fluoroelastomer (FKM/FFKM)": "elastomer",
            "EPDM": "elastomer", "nitrile (Buna-N)": "elastomer", "polyurethane": "elastomer",
            "phenolic / epoxy laminate (G10, FR4, GPO)": "composite"}


def v_profplastics(dl):
    urls, src, t = urls_from(dl, "professionalplastics.com", r"sitemap3_\d+\.xml$")
    recs, seen = [], set()
    for u in urls:
        path = urlparse(u).path.strip("/")
        path = re.sub(r"^[a-z]{2}/", "", path)   # the same SKU is listed once per language folder
        if path in seen:
            continue
        seen.add(path)
        code = re.match(r"[a-z]+", path.lower())
        code = code.group(0) if code else ""
        r = dict(level="sku", text=norm(code), url=u)
        if code.startswith(PP_NOT):
            r.update(family=NOT_MATERIAL[0], klass=NOT_MATERIAL[1], form="other", detail="not a stock form")
        else:
            body = code[1:]
            fam = next((f for k, f in PP_MAT if body.startswith(k)), None)
            if fam:
                r.update(family=fam, klass=PP_CLASS.get(fam, "polymer"))
            else:
                r.update(family="unknown (SKU code not decoded)", klass="unknown")
            if code[:1] in PP_FORM:
                r.update(form=PP_FORM[code[:1]][0], detail=PP_FORM[code[:1]][1])
            else:
                r.update(form="unknown", detail="SKU prefix not decoded")
        recs.append(r)
    m = ("SKU sitemaps (sitemap3_*): one URL per SKU, de-duplicated across language folders; form INFERRED from the "
         "first letter of the SKU code and its dimension pattern (s = thickness x W x L sheet, r = diameter rod, "
         "t = ID x OD tube); family from a lookup of the material code that follows (acr = acrylic, nyl = nylon, "
         "tfe = PTFE ...; table PP_MAT); codes outside the table stay 'unknown'")
    return recs, src, t, m


VENDORS = [
    # (vendor, site, extractor, vendor_type)
    ("Metal Supermarkets", "metalsupermarkets.com", v_metalsupermarkets, "metals service center/stockist"),
    ("Metals Depot", "metalsdepot.com", v_metalsdepot, "metals service center/stockist"),
    ("Industrial Metal Supply", "industrialmetalsupply.com", v_ims, "metals service center/stockist"),
    ("Ryerson (online store)", "ryerson.com", v_ryerson, "metals service center/stockist"),
    ("Alro", "alro.com", v_alro, "metals service center/stockist"),
    ("Interstate Advanced Materials", "interstateplastics.com", v_interstate, "plastics distributor"),
    ("Boedeker Plastics", "boedeker.com", v_boedeker, "plastics distributor"),
    ("Plastics International", "plasticsintl.com", v_plasticsintl, "plastics distributor"),
    ("Emco Industrial Plastics", "emcoplastics.com", v_emco, "plastics distributor"),
    ("Professional Plastics", "professionalplastics.com", v_profplastics, "plastics distributor"),
    ("Rock West Composites", "rockwestcomposites.com", v_rockwest, "composites"),
    ("DragonPlate", "dragonplate.com", v_dragonplate, "composites"),
    ("Goodfellow", "goodfellow.com", v_goodfellow, "research/high-purity materials"),
    ("American Elements", "americanelements.com", v_americanelements, "research/high-purity materials"),
    ("Kurt J. Lesker", "lesker.com", v_lesker, "research/high-purity materials"),
    ("Strem Chemicals", "strem.com", v_strem, "research/high-purity materials"),
    ("MSC Industrial", "mscdirect.com", v_msc, "industrial MRO"),
]
SPLIT_TYPE = {"Alro (plastics)": "plastics distributor", "Alro (metals)": "metals service center/stockist"}

UNITS = {
    ("metalsupermarkets.com", "product"): "product page (material x shape x grade)",
    ("metalsupermarkets.com", "category"): "category page",
    ("metalsdepot.com", "category"): "category page",
    ("metalsdepot.com", "product"): "item page (one size)",
    ("industrialmetalsupply.com", "category"): "category page",
    ("ryerson.com", "category"): "category page",
    ("alro.com", "product"): "grade page (metals: material x form x grade; plastics: one brand/grade)",
    ("interstateplastics.com", "product"): "product page (material x form; sizes inside)",
    ("boedeker.com", "product"): "material page",
    ("boedeker.com", "sku"): "SKU page (one size)",
    ("plasticsintl.com", "product"): "material grade page",
    ("emcoplastics.com", "page"): "site page (material pages mixed with service pages)",
    ("rockwestcomposites.com", "category"): "category page",
    ("dragonplate.com", "product"): "product page (one size)",
    ("professionalplastics.com", "sku"): "SKU page (one size)",
    ("goodfellow.com", "product"): "product page (material x form; '-group' pages hold several sizes)",
    ("goodfellow.com", "category"): "category page",
    ("americanelements.com", "product"): "product page (one compound or material)",
    ("lesker.com", "product"): "material page (material x source type)",
    ("strem.com", "catalog number"): "catalog number (sizes merged)",
    ("mscdirect.com", "category"): "category page (category-tree node)",
}

NOTMAT_SITES = {"dragonplate.com", "interstateplastics.com", "industrialmetalsupply.com", "metalsdepot.com", "rockwestcomposites.com",
                "emcoplastics.com", "plasticsintl.com", "boedeker.com", "metalsupermarkets.com"}
EMCO_SERVICE_RX = re.compile(
    r"(?<![a-z0-9])(?:aerospace|forming|sealing|gaskets|materials|displays?|packaging|laser|energy|machine guard|"
    r"fluid handling|industry|industries|finishing|machined|molding|military|oil|services?|processing|"
    r"semiconductor|routing|construction|fabrication|fabricating|electrical|automotive|questions|terms|marine|"
    r"capabilities|cut to size|brochure|wastewater|machining|covid|baskets|supplies|medical|pharmaceutical|"
    r"signs?|printing|thermoforming|bending|polishing|cutting|welding|engraving|assembly|kitting)(?![a-z0-9])")
COMPOSITE_RX = re.compile(r"(?<![a-z0-9])(?:prepregs?|sandwich|honeycomb|core|cores|tow|roving|fabrics?|tapes?|"
                          r"composites?|braided|carbonnect|infinitube|tubes|tubing|rods|plates?|panels?|angles|"
                          r"channels|samples|strato\w*)(?![a-z0-9])")


def resolve(rec, site):
    """Fill family/class/form/detail for one record."""
    text = rec["text"]
    fam, klass = rec.get("family"), rec.get("klass")
    form, detail = rec.get("form"), rec.get("detail")
    if fam is None and site in NOTMAT_SITES and NOT_MATERIAL_RX.search(text):
        fam, klass = NOT_MATERIAL
        form, detail = "other", "not a stock form"
    if fam is None:
        fam, klass = classify_family(text, chem_vendor=rec.get("chem", False))
        if rec.get("chem") and fam == "unknown" and site == "americanelements.com":
            fam, klass = ("organic / other compound (no element or anion keyword in slug)", "other")
        if rec.get("khint") and klass == "unknown":
            fam, klass = "unknown (" + rec["gclass"] + " category)", rec["khint"]
        elif rec.get("khint") in ("polymer", "composite", "glass", "ceramic") and klass in ("metal", "other"):
            klass = rec["khint"]  # Goodfellow states the class in the path; trust it over an element-name hit
        if rec.get("acc") and fam == "unknown":
            fam, klass = NOT_MATERIAL
        if fam == "unknown" and site == "emcoplastics.com" and EMCO_SERVICE_RX.search(text):
            fam, klass = NOT_MATERIAL
            form, detail = "other", "not a stock form"
        if fam == "unknown" and site in ("rockwestcomposites.com", "dragonplate.com") and COMPOSITE_RX.search(text):
            fam, klass = "composite (other / unspecified)", "composite"
        if site == "dragonplate.com" and (fam == "carbon / graphite / diamond" or (fam == "unknown" and re.search(
                r"weave|veneer|satin|tubes?|sheets?|plates?|rods?|strips?|angles?|channels?", text))):
            fam, klass = "carbon-fibre composite", "composite"
    if form is None:
        ftext = rec.get("formtext", text)
        if rec.get("gf"):
            ftext = re.sub(r"(?<![a-z0-9])coils?(?![a-z0-9])", " foil ", ftext)
        form, detail = classify_form(ftext)
        if form == "unknown" and (rec.get("noform") or rec["level"] in ("category", "page")):
            form, detail = "not in URL", "material-level page; form not encoded in URL"
    return fam, klass, form, detail


def element_hits(text, with_stems, with_symbols):
    """Set of element symbols named in a normalised slug."""
    hits = set()
    toks = text.split()
    for i, w in enumerate(toks):
        if w in NAME2SYM:
            if w == "silver" and i > 0 and toks[i - 1] == "nickel":
                continue  # 'nickel silver' contains no silver
            if w == "lead" and i + 1 < len(toks) and toks[i + 1] == "free":
                continue
            if w == "tin" and i + 1 < len(toks) and toks[i + 1] in ("oxide", "doped") and "indium" in toks:
                pass
            hits.add(NAME2SYM[w])
        elif with_stems:
            for stem, syms in STEMS.items():
                if w == stem or (len(stem) > 5 and w.endswith(stem)):
                    hits.update(syms)
                    break
        if with_symbols:
            m = re.fullmatch(r"([a-z]{1,2})(\d{1,3})", w)
            if m and m.group(1) in SYMLOWER:
                hits.add("~" + SYMLOWER[m.group(1)])
    if with_symbols:
        symhits = {h[1:] for h in hits if h.startswith("~")}
        hits = {h for h in hits if not h.startswith("~")}
        if len(symhits) >= 2:  # only trust composition tokens when at least two appear (ni80 cr20)
            hits |= symhits
    return hits


PURE_QUAL = set("""group sizes size high higher purity ultra ultrapure pure metal metals metallic elemental element
isotope isotopes enriched natural grade research annealed hard half soft temper tempered as rolled cold worked
light tight spooled ultrafine fine thin thick nano micro rotatable planar bonded unbonded sputtering target targets
evaporation material materials semiconductor single crystal crystals crystalline polycrystalline amorphous cas
standard reference electronic optical vacuum melted remelted zone refined iii ii iv vi x mm um micron microns in
inch ft dia diameter od id thk length long wide width glassy vitreous pyrolytic hopg spectroscopic
premion puratronic""".split())
PURE_SYN = {"graphite": "C", "diamond": "C", "graphene": "C"}
NUMTOK = re.compile(r"[0-9]+[a-z]?|[0-9]+n[0-9]?")


def pure_element(text):
    """Symbol if the slug names exactly one element and nothing else once form words, purity, sizes, CAS
    numbers and quality words are removed ('osmium-foil-7440-04-2' -> Os, 'high-purity-iron-powder' -> Fe,
    'osmium-iii-chloride' -> None)."""
    t = text
    for _f, _d, rx in FORM_RULES:
        t = rx.sub(" ", t)
    toks = [w for w in t.split() if not NUMTOK.fullmatch(w) and w not in PURE_QUAL]
    if not toks:
        return None
    syms = {PURE_SYN.get(w) or NAME2SYM.get(w) for w in toks}
    if None in syms or len(syms) != 1:
        return None
    return syms.pop()


FAM2ELEM = {"copper / brass (IMS groups them)": "Cu", "stainless steel": "Fe", "carbon steel": "Fe", "tool steel": "Fe", "alloy steel": "Fe", "cast iron": "Fe",
            "brass": "Cu", "bronze": "Cu", "copper alloy (other: BeCu, CuNi, nickel silver)": "Cu",
            "copper / brass / bronze (Ryerson groups them)": "Cu", "nickel alloy": "Ni", "cobalt alloy": "Co",
            "solder / fusible alloy": "Sn"}
CP_GRADE = {"Al": r"1100|1050|1060|1070|1145|1199|1350|pure",
            "Cu": r"(?:c ?)?1(?:01|02|10|22)|c1(?:01|02|10|22)\w*|ofhc|ofe|etp|pure",
            "Ti": r"grade ?[1-4]|gr ?[1-4]|cp|commercially pure|pure",
            "Ni": r"(?:nickel|ni|alloy) ?20[01]|pure",
            "Fe": r"pure iron|armco|electrolytic iron", "Mg": r"pure"}


def stockist_element(fam, text):
    """(base-metal symbol or None, is-commercially-pure) for a metals-stockist listing."""
    sym = FAM2ELEM.get(fam) or NAME2SYM.get(fam)
    if sym is None:
        return None, False
    if fam in FAM2ELEM:
        return sym, False
    rx = CP_GRADE.get(sym)
    if rx:
        return sym, bool(re.search(r"(?<![a-z0-9])(?:" + rx + r")(?![a-z0-9])", text))
    return sym, not re.search(r"(?<![a-z0-9])alloys?(?![a-z0-9])", text)


# Vendors looked at but not counted (one row each in catalog_coverage.csv).
EXTRA_COVERAGE = [
    dict(vendor="McMaster-Carr", vendor_type="industrial MRO", site="mcmaster.com", urls_counted=0,
         sitemap_url="https://www.mcmaster.com/prerenderstable/sitemapindex.xml (not fetched)",
         retrieved_utc="2026-12-02T19:01:49Z",
         note="robots.txt: 'Disallow: /' for 13 AI crawlers, ClaudeBot among them, plus a header saying "
              "content may not be used to train or fine-tune AI; generic agents may crawl /products/ and the sitemap "
              "index (Disallow: /catalog/, /orders, search, spec search, PDFs). Not counted; 3 public landing pages "
              "(raw materials, metals, plastics) read once each with WebFetch (user agent Claude-User, which falls under "
              "the generic rules) as a qualitative cross-check"),
    dict(vendor="US Plastic Corp.", vendor_type="plastics distributor", site="usplastic.com", urls_counted=0,
         urls_in_downloaded_sitemaps=59055 + 707,
         sitemap_url="https://www.usplastic.com/sitemap.xml (+5 child sitemaps)", retrieved_utc="2026-12-02T18:44:59Z",
         note="URLs are opaque (catalog/item.aspx?itemid=NNN, default.aspx?catid=NNN): 59,055 item URLs and 707 "
              "category URLs, no material or form in the URL, so not classified"),
    dict(vendor="Sigma-Aldrich (Merck)", vendor_type="research/high-purity materials", site="sigmaaldrich.com",
         urls_counted=0, sitemap_url="https://www.sigmaaldrich.com/sitemap_index.xml", retrieved_utc="2026-12-02T18:42:10Z",
         note="only the sitemap index (955 child sitemaps) was downloaded; product URLs are catalog numbers, not names"),
    dict(vendor="Thermo Fisher (Alfa Aesar)", vendor_type="research/high-purity materials", site="thermofisher.com",
         urls_counted=0, sitemap_url="https://www.thermofisher.com/store/sitemap/v3/products-index-all.xml",
         retrieved_utc="2026-12-02T18:42:54Z", note="product sitemap returned HTTP 404"),
    dict(vendor="Online Metals", vendor_type="metals service center/stockist", site="onlinemetals.com", urls_counted=0,
         sitemap_url="https://www.onlinemetals.com/sitemap.xml", retrieved_utc="2026-12-02T18:42:10Z",
         note="sitemap returned HTTP 403 (bot wall)"),
    dict(vendor="Speedy Metals", vendor_type="metals service center/stockist", site="speedymetals.com", urls_counted=0,
         sitemap_url="https://www.speedymetals.com/sitemap.xml", retrieved_utc="2026-12-02T18:42:54Z",
         note="sitemap returned HTTP 404"),
    dict(vendor="Curbell Plastics", vendor_type="plastics distributor", site="curbellplastics.com", urls_counted=0,
         sitemap_url="https://www.curbellplastics.com/sitemap_index.xml", retrieved_utc="2026-12-02T18:42:10Z",
         note="sitemap returned HTTP 403 (bot wall)"),
    dict(vendor="eplastics (Ridout)", vendor_type="plastics distributor", site="eplastics.com", urls_counted=0,
         sitemap_url="https://www.eplastics.com/sitemap.xml", retrieved_utc="2026-12-02T18:42:10Z",
         note="sitemap returned HTTP 404"),
    dict(vendor="TAP Plastics", vendor_type="plastics distributor", site="tapplastics.com", urls_counted=0,
         sitemap_url="https://www.tapplastics.com/sitemap.xml (not fetched)", retrieved_utc="2026-12-02T18:40:22Z",
         note="robots.txt disallows ClaudeBot from '/'; not fetched"),
    dict(vendor="Midwest Steel & Aluminum", vendor_type="metals service center/stockist", site="midweststeelsupply.com",
         urls_counted=0, sitemap_url="(not fetched)", retrieved_utc="2026-12-02T18:40:02Z",
         note="robots.txt disallows ClaudeBot from '/'; not fetched"),
    dict(vendor="Grainger", vendor_type="industrial MRO", site="grainger.com", urls_counted=0,
         sitemap_url="https://www.grainger.com/sitemap_index.xml (not fetched)", retrieved_utc="2026-12-02T18:40:03Z",
         note="robots.txt disallows ClaudeBot from '/'; not fetched"),
    dict(vendor="Coremark Metals", vendor_type="metals service center/stockist", site="coremarkmetals.com",
         urls_counted=0, sitemap_url="(not fetched)", retrieved_utc="2026-12-02T18:44:06Z",
         note="robots.txt itself returned HTTP 403; not fetched"),
    dict(vendor="MISUMI USA", vendor_type="industrial MRO", site="us.misumi-ec.com", urls_counted=0,
         sitemap_url="https://us.misumi-ec.com/sitemap/output/sitemap_index.xml (not fetched)",
         retrieved_utc="2026-12-02T18:40:06Z", note="robots.txt read only; sitemap not fetched in this census"),
    dict(vendor="ACME Plastics", vendor_type="plastics distributor", site="acmeplastics.com", urls_counted=0,
         sitemap_url="(not fetched)", retrieved_utc="2026-12-02T18:44:05Z",
         note="robots.txt read only; sitemap not fetched in this census"),
]

RESEARCH = {"goodfellow.com", "americanelements.com", "lesker.com", "strem.com"}
STOCKIST = {"metalsupermarkets.com", "metalsdepot.com", "industrialmetalsupply.com", "ryerson.com", "alro.com",
            "mscdirect.com"}


def total_locs(dl, site, srcs):
    mf = manifest(dl, site)
    n = 0
    for u in srcs:
        if u in mf:
            n += len(page_urls(mf[u][0]))
    return n


def main():
    dl = Path(sys.argv[1])
    out = Path(sys.argv[2])
    debug = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
    out.mkdir(parents=True, exist_ok=True)
    rows = collections.Counter()
    meta, cover, unknown_examples, elem_rows = {}, [], [], []

    for vendor, site, fn, vtype in VENDORS:
        if not (dl / site / "sitemap_manifest.jsonl").exists():
            continue
        recs, srcs, t, method = fn(dl)
        if not recs:
            continue
        src = srcs[0] if len(srcs) == 1 else (
            f"{srcs[0]} (+{len(srcs) - 1} more sitemap files of the same index)" if srcs else "")
        n_in_sitemaps = total_locs(dl, site, srcs)
        stats = collections.defaultdict(collections.Counter)
        ex = []
        ecount = collections.defaultdict(collections.Counter)   # vendor_out -> sym -> n
        epure = collections.defaultdict(set)
        n_base = collections.Counter()
        for r in recs:
            n = r.get("n", 1)
            vout = r.get("vendor_split", vendor)
            vt = SPLIT_TYPE.get(vout, vtype)
            fam, klass, form, detail = resolve(r, site)
            unit = UNITS.get((site, r["level"]), r["level"])
            if r.get("n") and r.get("url") == "":
                unit = "category page (category-tree node)"
            rows[(vout, vt, klass, fam, form, detail, unit)] += n
            meta[vout] = (method, src, t, site, vt)
            st = stats[vout]
            st["n"] += n
            st["units:" + unit] += n
            st["fam_unk"] += n * fam.startswith("unknown")
            st["fam_niu"] += n * (fam == "not in URL" or fam.startswith("chemical (name not in URL)"))
            st["form_unk"] += n * (form == "unknown")
            st["form_niu"] += n * (form == "not in URL")
            st["notmat"] += n * fam.startswith("not a stock material")
            if (fam.startswith("unknown") or form == "unknown") and len(ex) < 400 and r.get("url"):
                ex.append(f"{'F' if fam.startswith('unknown') else '-'}{'S' if form == 'unknown' else '-'} {r['url']}")
            if debug == site:
                print(f"{klass:9s} | {fam[:38]:38s} | {form:12s} | {detail[:28]:28s} | {r['url'][-95:]}")
            # ---- element census
            if site in ("americanelements.com", "goodfellow.com") and r["level"] == "product":
                n_base[vout] += 1
                for sym in element_hits(r["text"], False, with_symbols=(site == "goodfellow.com")):
                    ecount[vout][sym] += 1
                ps = None if " isotope" in r["text"] else pure_element(r["text"])
                if ps and site == "americanelements.com" and not (
                        CAS_END.search(r["url"]) or CAS_START.search(r["url"].rsplit("/", 1)[-1])
                        or classify_form(r["text"])[0] != "unknown"):
                    ps = None  # a product page must show a CAS number or a form word
                if ps:
                    epure[vout].add(ps)
            elif site == "lesker.com" and r.get("lesker_prefix_sym"):
                n_base[vout] += 1
                ecount[vout][r["lesker_prefix_sym"]] += 1
            elif site == "lesker.com" and r.get("lesker_formula") is not None:
                n_base[vout] += 1
                syms = formula_elements(r["lesker_formula"])
                for sym in set(syms):
                    ecount[vout][sym] += 1
                f0 = re.sub(r"\s+", "", r["lesker_formula"])
                if len(set(syms)) == 1 and f0 == syms[0]:
                    epure[vout].add(syms[0])
            elif site == "strem.com":
                n_base[vout] += 1
                z = int(r["strem_prefix"])
                if 3 <= z <= 92 and z != 10:
                    ecount[vout][ELEMENTS[z - 1][0]] += 1
            elif site in STOCKIST and klass == "metal" and r.get("vendor_split", "Alro (metals)") != "Alro (plastics)":
                if site == "mscdirect.com" and not r.get("url"):
                    continue
                n_base[vout] += n
                sym, cp = stockist_element(fam, r["text"])
                if sym:
                    ecount[vout][sym] += n
                    if cp:
                        epure[vout].add(sym)
        for vout, st in stats.items():
            vt = meta[vout][4]
            note = ""
            if site == "rockwestcomposites.com":
                note = f"{getattr(v_rockwest, 'product_pages', 0)} coded product pages (*.html) not classified"
            if site == "americanelements.com":
                note = "dropped (not product pages): " + "; ".join(
                    f"{k}={v}" for k, v in sorted(getattr(v_americanelements, 'dropped', {}).items()))
            cover.append(dict(
                vendor=vout, vendor_type=vt, site=site,
                unit_of_count="; ".join(f"{k[6:]} = {v}" for k, v in st.items() if k.startswith("units:")),
                urls_in_downloaded_sitemaps=n_in_sitemaps, urls_counted=st["n"],
                share_family_unclassified=round(st["fam_unk"] / st["n"], 3),
                share_family_not_in_url=round(st["fam_niu"] / st["n"], 3),
                share_form_unclassified=round(st["form_unk"] / st["n"], 3),
                share_form_not_in_url=round(st["form_niu"] / st["n"], 3),
                share_not_stock_material=round(st["notmat"] / st["n"], 3),
                sitemap_url=src, retrieved_utc=t, method=meta[vout][0], note=note))
        unknown_examples.append(f"\n===== {vendor} ({site}): F = family unclassified, S = form unclassified =====")
        unknown_examples += ex[:150]
        if site in RESEARCH or site in STOCKIST:
            for vout in sorted(set(list(stats.keys()))):
                if vout == "Alro (plastics)":
                    continue
                if site == "strem.com":
                    m = ("Strem catalog-number prefix NN read as the atomic number of the principal element "
                         "(prefixes 03-92; 02 and 10 left unassigned; 93-98 are non-element series); "
                         f"n_listings = catalog numbers, sizes merged; base = {n_base[vout]} catalog numbers; "
                         "pure-element status not determinable from the URL (blank)")
                elif site == "lesker.com":
                    m = ("elements parsed from the formula of each deposition-material page (pgid resolved via "
                         "the Material Deposition Chart); pages whose pgid is not linked from the chart count once "
                         "for the element whose symbol is the pgid prefix (al3 -> Al; only Z <= 83); pure = chart "
                         "formula is a bare element symbol; "
                         f"base = {n_base[vout]} material pages")
                elif site in STOCKIST:
                    m = ("base metal of each metal listing from its material family (steels and cast iron -> Fe, "
                         "brass/bronze -> Cu, nickel/cobalt alloys -> Ni/Co, element-named families -> that "
                         "element); pure = at least one listing of a commercially-pure grade (Al 1xxx, Cu "
                         "101/102/110, Ti grade 1-4, Ni 200/201) or an element-named listing with no 'alloy' word "
                         f"(Zn, Pb, Sn, W, Mo, Ta, Nb ...); all URL levels counted; base = {n_base[vout]} metal listings")
                else:
                    m = ("element name as a whole word in the product URL slug (aluminum/aluminium, cesium/caesium, "
                         "sulfur/sulphur merged" + ("; plus composition tokens such as ni80 cr20 when two or more "
                         "appear" if site == "goodfellow.com" else "") + "); pure = slug names exactly one element "
                         "once form, purity, size, CAS and quality words are removed (isotope pages excluded); "
                         f"base = {n_base[vout]} product URLs; one URL can count for several elements")
                for sym, name, _ in ELEMENTS:
                    pure = "" if site == "strem.com" else (sym in epure[vout])
                    elem_rows.append(dict(vendor=vout, vendor_type=meta[vout][4], symbol=sym, element=name,
                                          n_listings=ecount[vout].get(sym, 0), as_pure_element=pure, method=m,
                                          source_url=meta[vout][1], retrieved_utc=meta[vout][2]))

    # ---- write outputs
    with (out / "catalog_material_form_counts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["vendor", "vendor_type", "material_class", "material_family", "form", "n_listings",
                    "unit_of_count", "source_url", "retrieved_utc"])
        agg = collections.Counter()
        for (vout, vt, klass, fam, form, detail, unit), n in rows.items():
            agg[(vout, vt, klass, fam, form, unit)] += n
        for (vout, vt, klass, fam, form, unit), n in sorted(agg.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][5], -kv[1])):
            w.writerow([vout, vt, klass, fam, form, n, unit, meta[vout][1], meta[vout][2]])
    with (out / "catalog_material_form_detail_counts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["vendor", "vendor_type", "material_class", "material_family", "form", "form_detail", "n_listings",
                    "unit_of_count", "source_url", "retrieved_utc"])
        for (vout, vt, klass, fam, form, detail, unit), n in sorted(rows.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][6], -kv[1])):
            w.writerow([vout, vt, klass, fam, form, detail, n, unit, meta[vout][1], meta[vout][2]])
    with (out / "catalog_element_counts.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["vendor", "vendor_type", "symbol", "element", "n_listings", "as_pure_element",
                                          "method", "source_url", "retrieved_utc"])
        w.writeheader()
        w.writerows(elem_rows)
    with (out / "catalog_coverage.csv").open("w", newline="") as f:
        extra = EXTRA_COVERAGE
        keys = list(cover[0].keys())
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(cover)
        for e in extra:
            w.writerow({k: e.get(k, "") for k in keys})
    (out / "catalog_unknown_examples.txt").write_text("\n".join(unknown_examples) + "\n")
    for c in cover:
        print(f"{c['vendor'][:34]:34s} n={c['urls_counted']:6d} famU={c['share_family_unclassified']:.3f} "
              f"famNIU={c['share_family_not_in_url']:.3f} formU={c['share_form_unclassified']:.3f} "
              f"formNIU={c['share_form_not_in_url']:.3f} notmat={c['share_not_stock_material']:.3f}")


if __name__ == "__main__":
    main()
