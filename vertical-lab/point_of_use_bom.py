"""The bill for point_of_use.py (#452): every item, whether a code or standard requires it or it is recommended (and
on whose word), how many, where on the round-16 floor, what it needs from the building, and a rough price with a
vendor link. notes/point_of_use.md prints it.

Prices were read on public pages on 2026-12-01. basis: "published" (read on the vendor's page), "list" (Webstaurant's
"Retail Price": it shows its own price only in the cart, about 10 % lower), "snippet" (seen only in a search result;
Zoro and some others block page reads), "estimate" (ours). Nothing was ordered, and nobody was asked for a quote.

Counts are for the lab as rendered (round 11's staffing in facility/needs.md: one person on the day shift; ours, two
trained people and up to six visitors); `ten_a_day` gives the count where it changes for PR #332's ten alloys a day
(5-6 FTE). "In PR #318" rows are already in notes/safety.md's bills and are carried here so the total is whole.
"""
from __future__ import annotations

import point_of_use as PU

N = {}
for _k, _v in list(PU.WATER.items()) + list(PU.ITEMS.items()):
    N[_v[0]] = N.get(_v[0], 0) + 1
N["estops"] = N.get("estop", 0) + N.get("wallestop", 0)
ROLES = {}
for _k, _v in PU.ITEMS.items():
    ROLES[_v[5]] = ROLES.get(_v[5], 0) + 1
ST = PU.STAFF
P11, P10 = ST["round 11"], ST["ten a day"]


def row(group, item, need, count, where, services, unit_usd, vendor, url, basis, ten_a_day=None, note="",
        in_pr318=False):
    return dict(group=group, item=item, need=need, count=count, where=where, services=services, unit_usd=unit_usd,
                vendor=vendor, url=url, basis=basis, ten_a_day=ten_a_day, note=note, in_pr318=in_pr318)


Z358 = "ANSI/ISEA Z358.1-2014 (R2020)"
ROWS = [
    # ------------------------------------------------------------------------------------- emergency water
    row("emergency water", "Guardian G1902 combination drench shower and eyewash, stainless bowl, its sign",
        "required at the fume hood: OSHA 1910.151(c), " + Z358 + " B5 (Weck's: NaOH, strong caustic, immediately "
        "adjacent). Recommended (ours) at the west and east ends: the north row without crossing the robot aisle, a "
        "second and third unit; the east one becomes required if the ICP-MS station is built (HNO3, HCl)",
        N["g1902"], "fume hood (in PR #318); east end, at the ICP-MS station's spot (PR #318 drew it only with the "
                    "station); west end against rack W (new)",
        "1-1/4 in tempered water at 30 psi, 20 gpm shower + 0.4 gpm eyewash at once; a floor drain (ours)",
        967.75, "Webstaurant (Global Industrial $1,025.81)",
        "https://www.webstaurantstore.com/guardian-equipment-g1902-safety-station-with-eyewash-and-stainless-steel-bowl/436G1902.html",
        "list", note="1 in PR #318's bill; 1 conditional there; 1 new"),
    row("emergency water", "Thermostatic mixing valve for a shower + eyewash, Guardian G6040, in a cabinet",
        "required: " + Z358 + " 'tepid flushing fluid' (60-100 F)", N["g1902"], "on each G1902's supply",
        "hot water at 140 F and cold", 1073.04, "Webstaurant",
        "https://www.webstaurantstore.com/search/guardian-g6040.html", "list",
        note="safety_other.py priced its predecessor at $994"),
    row("emergency water", "Floor drain under each shower, a 36 in green square kept clear",
        "recommended (ours): ANSI doesn't require one (Minnesota DLI: 'not required unless special hazards are "
        "noted'); here the special hazard is metal powder that makes hydrogen with water (H261), so 1,100 L in "
        "15 min needs somewhere to go", N["g1902"], "under each G1902",
        "a trench in the slab to the sanitary line, a trap primer", 3000.0, "a plumbing contractor", "", "estimate"),
    row("emergency water", "Shower flow alarm: 1-1/4 in flow switch, strobe, 100 dB horn, contacts for remote "
        "monitoring, Guardian AP275-705",
        "recommended (ours): the lab runs lights-out with one person, so a person under a shower may have nobody "
        "near; the switch's contacts go to the on-call alarms (facility/zoning-and-safety.md, 'alarms go to people "
        "on call')", N["g1902"], "on each G1902", "120 VAC, a signal pair to the alarm panel", 1940.82,
        "Webstaurant", "https://www.webstaurantstore.com/search/guardian-ap275.html", "list"),
    row("emergency water", "Hands-free stainless hand-wash sink, knee valve, wall mounted",
        "recommended: the AlSi10Mg SDS 7.1 'Wash hands and face thoroughly after working with material'; No. 32's "
        "doffing order ends with a hand wash on the clean side", N["sink"],
        "the powder area's clean side (west end, rack W) and the people's door", "hot, cold, a drain", 375.95,
        "Global Industrial", "https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep",
        "snippet"),
    row("emergency water", "Guardian G5022 deck-mounted drench hose, two heads, on each sink",
        "recommended (No. 18: Guardian, which doesn't drip). Guardian rates its two-head units to " + Z358 + " 'as "
        "both an eyewash and a drench hose' (0.4 gpm, not an eye/face wash); a drench hose supplements a plumbed "
        "unit and can't replace it", N["sink"], "on each sink", "tempered water (the valve below)", 449.95,
        "Global Industrial", "https://www.globalindustrial.com/p/eye-wash-drench-hose-unit-deck-mounted-g5022",
        "published"),
    row("emergency water", "Thermostatic mixing valve for an eyewash, Guardian G6020", "required for the drench hoses "
        "to count as eyewashes: " + Z358 + " 'tepid'", N["sink"], "under each sink", "hot and cold", 583.17,
        "Webstaurant", "https://www.webstaurantstore.com/search/guardian-g6020.html", "list"),
    row("emergency water", "Two-bottle personal eyewash station (saline)",
        "recommended, supplemental only (" + Z358 + ": personal wash units support, don't replace, a plumbed unit): "
        "a first flush at either Shuttle opening on the way to a G1902", N["bottles"],
        "Shuttle 1's east side at the mouth of the gap between the Shuttles, 1.1-1.5 m up", "none; bottles replaced "
        "by their date", 100.0, "Uline, Grainger and others (not checked)", "", "estimate"),
    row("emergency water", "EMERGENCY SHOWER / EYE WASH sign, aluminium, 10 x 14 in (for the sinks and the bottles; "
        "each G1902 comes with its own)", "required: " + Z358 + " 'a highly visible sign'", N["sink"] + N["bottles"],
        "over each sink, over the bottles", "none", 31.61, "Airgas",
        "https://www.airgas.com/product/Safety-Products/Area-Protection/Safety-Signs/p/A81MFSD550VA", "snippet"),
    row("emergency water", "Eyewash inspection tags, pack of 25", "required in effect: " + Z358 + " weekly "
        "activation, annual inspection (the tag is the record)", 1, "one per unit", "none", 44.0, "Uline",
        "https://www.uline.com/BL_1411/Eyewash-Station-Inspection-Tags", "published"),
    # ------------------------------------------------------------------------------------- the building's part
    row("building work", "Tempered water: a dedicated electric storage heater, about 120 gal at 140 F with 18 kW of "
        "recovery, for one shower's 15 min at a time",
        "required in effect: one G1902's shower needs 300 gal of 85 F water in 15 min, about 117 gal of it 140 F "
        "(ours); a building's domestic heater won't do. A tankless unit would need about 100 kW for 20 gpm in a Utah "
        "winter (Eemax's 41 kW shower unit gives about 14 F of rise at 20 gpm)", 1,
        "the mechanical room, nearest the west end", "a 480 V three-phase circuit of about 25 A; cold water in", 9000.0,
        "a plumbing contractor", "", "estimate"),
    row("building work", "Plumbing runs: hot and cold (or tempered) water to each fixture, drains for the sinks",
        "required for the fixtures above", N["g1902"] + N["sink"],
        "three G1902s, two sinks (the hood's G1902 is already in PR #318's plan, unpriced there)",
        "from the mechanical room, down from the roof steel as safety_other draws it; never over powder", 2500.0,
        "a plumbing contractor", "", "estimate"),
    row("building work", "The e-stop network: a safety relay, cable to each station, wiring into the MiR250s' and "
        "machines' stop circuits",
        "recommended: facility/zoning-and-safety.md 'one emergency-stop network across the floor'; ANSI/A3 R15.06 "
        "and R15.08 risk assessments; a local, hard-wired stop a remote user can't override", 1,
        "a panel by the door; cable in the trays", "24 VDC, safety-rated inputs", 2750.0,
        "an electrical contractor", "", "estimate"),
    # ------------------------------------------------------------------------------------- fire
    row("fire", "Class D: 9 Amerex B570s (7 on posts, 2 on the MiR250s), 2 Amerex 680Rs, 2 Super D pails, posts, "
        "signs, the 811 brackets", "required: NFPA 10 6.5 and OSHA 1910.157(d), Class D within 75 ft of travel; "
        "every powder station 0.5-4.0 m on the round-16 floor, the machining cell's chip bins 7.0 m (re-run here)",
        1, "notes/safety.md", "none", 34500.0, "notes/safety.md's bill", "", "published", in_pr318=True,
        note="carried, not redone"),
    row("fire", "Ordinary extinguishers: 3 Amerex B456 (10 lb ABC) on the racking, clamps, signs",
        "required: NFPA 10 Tables 6.2.1.1 and 6.3.1.1; re-run on the round-16 floor: farthest floor cell 19.0 m "
        "(75 ft is 22.9 m); the Class B hazards 7.4-10.3 m (the machining cell's IPA baths 10.3 m, Shuttle 2's "
        "Form Wash 7.4 m, the hood 9.8 m; 50 ft is 15.2 m)", 1, "notes/safety.md", "none", 444.0,
        "notes/safety.md's bill", "", "published", in_pr318=True, note="carried; no new unit needed"),
    row("fire", "Covered dry-sand bin (20 gal galvanized can with lid, two 50 lb bags of kiln-dried sand) and a "
        "long-handled non-sparking shovel (aluminium bronze)",
        "recommended: facility/zoning-and-safety.md ('covered bins of dry sand (finer than 20 mesh) with long "
        "non-sparking shovels'), the Aluminum Association's F-1 p. 7", N["sand"],
        "behind the powder point; west of the EOS; behind the MIDI; west of the machining cell (its Al and Cu chips)",
        "none", 37.99 + 2 * 9.99 + 311.99, "Zoro (can, shovel), Tractor Supply (sand)",
        "https://zoro.com/ampco-safety-tools-standard-step-round-point-shovel-aluminum-blade-45-14-in-l-yellow-fiberglass-handle-s-81fg/i/G2709567",
        "snippet", note="Behrens 1211 can $37.99; Quikrete commercial sand $9.99 a bag; Ampco S-81FG $311.99"),
    row("fire", "Oxygen monitors: 8 PureAire 99028 with strobes, posts, signs", "recommended (IFC 5307.2 accepts an "
        "O2 alarm where approved; facility/zoning-and-safety.md)", 1, "notes/safety.md", "24 VDC", 21760.0,
        "notes/safety.md's bill", "", "published", in_pr318=True, note="carried, not redone"),
    # ------------------------------------------------------------------------------------- spills, first aid, AED
    row("spills and first aid", "Chemical spill kit, 20 gal drum, HazMat (absorbs 11 gal): New Pig KIT311",
        "recommended: a chemical hygiene plan's spill response (OSHA 1910.1450); facility/zoning-and-safety.md "
        "'spill kits'", ROLES.get("spill_chem", 0), "behind the fume hood, off the walkway (the waste station)",
        "none", 419.99, "Zoro", "https://zoro.com/pig-pig-spill-kit-chemhazmat-white-kit311/i/G7875393", "snippet"),
    row("spills and first aid", "Acid, caustic and solvent neutralizers: Ansul Spill-X 78774",
        "recommended: Weck's (NaOH, KMnO4), the acid aqueous waste, IPA", ROLES.get("spill_chem", 0),
        "with the chemical kit", "none", 812.15, "Spill911", "https://spill911.com/products/ansul-78774", "published"),
    row("spills and first aid", "Metal-powder spill kit: a non-sparking scoop (Ampco S-43) and dustpan (Ampco D-50), "
        "a natural-bristle brush, a lidded steel can; antistatic bags (1,000, shared)",
        "recommended: the AlSi10Mg SDS 6.3 (no compressed air; an explosion-proof vacuum, which the powder point "
        "already has), non-sparking tools (AA F-1)", ROLES.get("spill_powder", 0),
        "beside the north-west ESD stand; west of the EOS", "none", 230.99 + 135.99 + 25.0 + 37.99,
        "Zoro (scoop, pan, can)", "https://zoro.com/ampco-safety-tools-handsugar-scoop-3-x-8-nonsparking-s-43/i/G3183722",
        "snippet", note="bags: Uline S-6597, $189 per 1,000, one carton for both; brush ours"),
    row("spills and first aid", "Antistatic poly bags, 12 x 12 in, 4 mil, 1,000", "recommended (with the powder "
        "kits)", 1, "the powder kits", "none", 189.0, "Uline",
        "https://www.uline.com/Product/Detail/S-6597/Anti-Static-Poly-Bags/12-x-12-4-Mil-Anti-Static-Poly-Bags",
        "published"),
    row("spills and first aid", "Universal (oil and coolant) spill kit, 20 gal drum: Uline S-18303",
        "recommended: the lathe's way oil and coolant", ROLES.get("spill_oil", 0), "west of the machining cell",
        "none", 230.0, "Uline",
        "https://www.uline.com/Product/Detail/S-18303/Universal-Spill-Kits/Universal-Drum-Spill-Kit-20-Gallon",
        "published"),
    row("spills and first aid", "First aid cabinet, ANSI/ISEA Z308.1-2021 Class B, 50 people: First Aid Only 91376",
        "required: OSHA 1910.151(b) 'adequate first aid supplies shall be readily available'; Class B is for "
        "'more complex or high-risk environments'", 2, "on the door's board and the powder area's clean-side board; "
        "farthest walk to one 18.9 m", "none", 365.95, "Global Industrial",
        "https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b",
        "published"),
    row("spills and first aid", "Burn kit: Uline H-4172", "recommended: the crucible hour, the furnace and quench",
        1, "the powder area's clean-side board", "none", 56.0, "Uline",
        "https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use", "published"),
    row("spills and first aid", "AED, fully automatic: ZOLL AED Plus", "recommended: OSHA has no AED standard; "
        "OSHA 3185 'response within 3-5 minutes'; Utah Code 53-2d-803 asks the owner to report its location to the "
        "local dispatch centre within 14 days", 1, "on the door's board; the farthest floor cell an 18 s walk away "
        "(21.1 m)", "none (batteries, pads by date)", 2583.99, "Quill",
        "https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html",
        "published"),
    row("spills and first aid", "AED wall cabinet with door alarm and strobe", "recommended", 1, "the door's board",
        "batteries", 476.20, "Northern Safety",
        "https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light",
        "published"),
    row("spills and first aid", "AED 3-way projecting sign", "recommended", 1, "over the cabinet", "none", 28.0,
        "Uline", "https://www.uline.com/Product/Detail/S-21990/Warehouse-Signs/Projecting-Sign-AED-3-Way",
        "published"),
    # ------------------------------------------------------------------------------------- robots, e-stops, signs
    row("robots and signs", "Emergency-stop station: yellow box, 40 mm red mushroom, turn to release, 2 NC "
        "(Schneider XALK178FH7), on a post or a wall",
        "recommended: one e-stop network across the floor (facility/zoning-and-safety.md); the MiR250s, the arms, "
        "the Shuttles and the machines each keep their own", N["estops"],
        "the door; the west end (rack W); the east end (rack E); behind the Shuttles (rack N); the fume hood's east "
        "side", "the network's cable", 108.13, "Standard Electric Supply",
        "https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7", "published"),
    row("robots and signs", "Yellow/black floor tape, 3 in x 100 ft (Mighty Line): 1 m round each docking position",
        "recommended: the MiR250 user guide 10.7: 'mark the floor area one meter around the docking marker and the "
        "robot when it is at the entry position'; 'it is not allowed to have work stations in operating hazard "
        "zones' (EN 1525, ISO 3691-4)", 5, "13 docks: a 2.8 x 2.58 m box each, 459 ft in all", "none", 153.0,
        "Uline", "https://www.uline.com/Product/Detail/S-21259Y~B/Mighty-Line-Deluxe-Safety-Tape/Mighty-Line-Deluxe-Safety-Tape-3-x-100-Yellow-Black",
        "published"),
    row("robots and signs", "White floor tape, 3 in x 100 ft, for the pedestrian crossing", "recommended (ours)", 1,
        "across the aisle on the walkway's line (x 2.67 m)", "none", 153.0, "Uline (yellow/black price; white not "
        "checked)", "", "estimate", note="and a MiR speed and sound zone over it in the fleet's map"),
    row("robots and signs", "AMR CROSSING floor sign", "recommended", 2, "each end of the crossing", "none", 18.50,
        "Creative Safety Supply",
        "https://www.creativesafetysupply.com/amr-crossing-yellow-with-icon-diamond-floor-sign/", "published"),
    row("robots and signs", "Blue pedestrian-warning spot light for each MiR250 (units 1, 2 and 3)",
        "recommended (ours): warns someone stepping into a robot's path round a machine's corner", 3,
        "on each MiR250's top module, pointing ahead", "the MiR's 48 V (check the light's input range: its listing "
        "says both 10-80 and 10-48 V)", 83.95, "Global Industrial",
        "https://www.globalindustrial.com/p/best-value-led-forkli-pedestrian-safety-warning-light", "published"),
    row("robots and signs", "CAUTION: AGVs AT WORK sign (ANSI)", "recommended", 2, "the door; the west end",
        "none", 18.99, "Creative Safety Supply", "https://www.creativesafetysupply.com/autonomous-guided-vehicle-signs/",
        "published"),
    row("robots and signs", "NFPA 704 placard, 15 in rigid", "required where the fire code official asks: IFC 2024 "
        "5003.5 (Utah since 2026-07-01), at entrances where hazardous materials are stored, used or handled in "
        "quantities requiring a permit; the W for water-reactive powder (facility/zoning-and-safety.md)", 3,
        "the people's door; the powder area's clean-side board; the building's outside door", "none", 91.69,
        "Pollard Water", "https://www.pollardwater.com/product/accuformnmc-15-in-plastic-nfpa-safety-placard-azfd515xt/_/R-7624487",
        "snippet", note="the ratings come from the fire marshal or EHS, not from us"),
    row("robots and signs", "SAFETY GLASSES REQUIRED sign, aluminium", "required in effect: OSHA 1910.133 once the "
        "hazard assessment calls for eye protection; the sign tells visitors", 3, "the door; the west board; the "
        "machining cell's board", "none", 32.0, "Uline",
        "https://www.uline.com/Product/Detail/S-9962A/Workplace-Signs/Safety-Glasses-Required-Sign-Aluminum",
        "published"),
    row("robots and signs", "ESD / powder area sign: ANTISTATIC COAT AND WRIST STRAP, NO WATER, NO COMPRESSED AIR",
        "recommended: the AlSi10Mg SDS (antistatic garments; no water; no compressed air)", N["esd"],
        "on each ESD stand", "none", 30.0, "ComplianceSigns (custom wording)",
        "https://www.compliancesigns.com/pd/attention-esd-protected-area-observe-precautions-sign-nhe-18187",
        "estimate", note="$7-154 by size and material"),
    row("robots and signs", "DO NOT USE WATER ON FIRES IN THIS AREA sign, aluminium", "recommended: the SDS ('not "
        "with water'); facility/zoning-and-safety.md", N["esd"], "each powder area's way in", "none", 19.67,
        "MySafetySign", "https://www.mysafetysign.com/safety-signs/do-not-use-water-on-fires-sign/saf-sku-s-1659",
        "snippet"),
    row("robots and signs", "Laser service kit: 2 DANGER Class 4 laser signs and a lighted LASER IN USE sign",
        "recommended: ANSI Z136.1 (via LIA): the printers are Class 1 enclosures, but service with the interlocks "
        "defeated makes a Class 4 laser-controlled area with an LSO", 1, "kept by the LSO; put up at the EOS, "
        "MIDI, DED or Meltio cell during service", "120 VAC for the lighted sign", 2 * 24.65 + 189.99,
        "SafetySign.com, Phillips Safety", "https://phillips-safety.com/shop/laser/laser-safety-signs/laser-in-use-led-laser-warning-sign/",
        "published"),
    row("robots and signs", "Evacuation map, printed and framed", "recommended: OSHA 1910.38's emergency action "
        "plan", 2, "the door; the west board", "none", 30.0, "local print shop", "", "estimate"),
    # ------------------------------------------------------------------------------------- PPE and gowning
    row("PPE and gowning", "Wall coat rack for 10 coats with a shelf (Uline H-2515S), on the board",
        "recommended: where lab coats go on and come off at each way in", 2, "the door's board (lab coats); the "
        "west board (the branded coats, which never go into a powder area: No. 32)", "none", 190.0, "Uline",
        "https://www.uline.com/Product/Detail/H-2515S/Clothing-Racks-and-Accessories/Wall-Mounted-Coat-Rack-24",
        "published"),
    row("PPE and gowning", "PPE board: two strut posts on base plates, a 1.3 x 1.15 m panel", "recommended (ours)",
        ROLES.get("entrance", 0) + ROLES.get("powder_clean", 0) + ROLES.get("machining", 0),
        "the door; the west end; the machining cell", "none", 150.0, "ours", "", "estimate"),
    row("PPE and gowning", "Fume hood splash board: goggles, face shield, apron, long-cuff gloves", "recommended",
        ROLES.get("hood", 0), "the fume hood's east side", "none", 80.0, "ours", "", "estimate"),
    row("PPE and gowning", "Safety glasses dispenser, acrylic, 14 pairs (Uline H-4157)", "recommended", 3,
        "the door; the west board; the machining board", "none", 88.0, "Uline",
        "https://www.uline.com/Product/Detail/H-4157/Safety-Glasses/Safety-Glasses-Dispenser-14-x-6-1-2-x-8",
        "published"),
    row("PPE and gowning", "Triple glove-box dispenser, acrylic (Uline H-1648)", "recommended", 4,
        "the door; the west board; the machining board; the fume hood", "none", 51.0, "Uline",
        "https://www.uline.com/Product/Detail/H-1648/Latex-Gloves/Glove-Dispenser-Triple-Acrylic", "published"),
    row("PPE and gowning", "Safety glasses, Z87+ (Uvex Genesis S3200), box of 10",
        "required: OSHA 1910.133 (eye protection to ANSI Z87.1 where the hazard assessment finds an eye hazard: "
        "every part of this floor)", 3, "the dispensers: two pairs a person (P), visitors' stock", "none", 135.67,
        "PK Safety", "https://pksafety.com/products/uvex-genesis-lightweight-comfort-safety-glasses-s320-10-box",
        "snippet", ten_a_day=4),
    row("PPE and gowning", "Over-the-glasses visitor specs (Uvex Ultra-spec 2001 OTG)", "required for visitors who "
        "wear glasses (OSHA 1910.133(a)(3))", P11["visitors"], "the door's dispenser", "none", 9.49, "Fullsource",
        "https://www.fullsource.com/uvex-ultra-spec-safety-glasses", "snippet"),
    row("PPE and gowning", "Indirect-vent splash goggles, Z87.1 D3 (Uvex Stealth S3960HS)",
        "required for pouring or swapping corrosives: OSHA 1910.133; Z87.1-2020 'D3' splash, its selection guide "
        "'goggles with indirect ventilation'", 4, "two at the fume hood; two with tray A's acid vials (Shuttle 1)",
        "none", 23.0, "Uline", "https://www.uline.com/Product/Detail/S-18416/Safety-Glasses/Uvex-Stealth-Safety-Goggles",
        "published"),
    row("PPE and gowning", "Face shield with headgear, Z87.1+ (Uvex Bionic S8510)", "required over goggles for "
        "splashes and hot work (OSHA 1910.133)", 2, "the fume hood; the powder area's clean-side board (the "
        "crucible hour)", "none", 35.59, "Zoro", "https://zoro.com/honeywell-uvex-bionic-face-shield-matte-black-frame-clear-lens-s8510/i/G111418043",
        "snippet"),
    row("PPE and gowning", "Chemical apron, neoprene", "recommended (Weck's, the acid waste)", 1, "the fume hood's "
        "splash board", "none", 35.0, "not checked", "", "estimate"),
    row("PPE and gowning", "Long-cuff chemical gloves, 13 in nitrile (Ansell Sol-Vex 37-175), 12 pairs",
        "required: OSHA 1910.138 (chemical burns)", 1, "the fume hood", "none", 33.0, "Global Industrial",
        "https://www.globalindustrial.com/p/117275-9-sol-vex-unsupported-nitrile-line-37-175-9", "published"),
    row("PPE and gowning", "Nitrile exam gloves, 4 mil, box of 100 (a year's use: about 10 pairs a person-day)",
        "required: OSHA 1910.138", 50, "the four glove dispensers", "none", 17.0, "Uline",
        "https://www.uline.com/BL_1019/Uline-Exam-Grade-Nitrile-Gloves", "published", ten_a_day=300),
    row("PPE and gowning", "Cut-resistant gloves, ANSI/ISEA 105 A4 (Ansell HyFlex 11-738), pair",
        "required: OSHA 1910.138 (cuts): chips and swarf, the EDM's wire, the sieves' mesh", 6,
        "the machining board", "none", 13.39, "Zoro",
        "https://www.zoro.com/ansell-cut-resistant-coated-gloves-a4-cut-level-nitrilepolyurethane-10-1-pr-11-738/i/G5579003/",
        "snippet"),
    row("PPE and gowning", "Heat-resistant gloves, 14 in ZetexPlus (Chicago Protective 234-ZP), pair",
        "required: OSHA 1910.138 (thermal burns): the crucible hour, the furnace and quench", 2,
        "the powder area's clean-side board", "none", 79.99, "Zoro",
        "https://zoro.com/chicago-protective-apparel-heat-resistant-gloves-zetexplus-tan-pr-234-zp/i/G6429814",
        "snippet"),
    row("PPE and gowning", "Cryogen set: Tempshield mid-arm cryo gloves, cryo apron, cryo face shield",
        "required for filling or pouring liquid nitrogen or argon: OSHA 1910.132, 1910.138", 1,
        "with the glovebox's N2 dewar (a second with the ICP-MS station's argon dewar)", "none",
        293.40 + 233.74 + 105.01, "Thermo Fisher, CP Lab Safety", "https://www.thermofisher.com/order/catalog/product/189440",
        "published"),
    row("PPE and gowning", "Aluminized set for molten metal: 30 in jacket (Tillman 8230), gloves (Tillman 993), "
        "hood with gold window (NSA H58NLHG)",
        "recommended for abnormal events only: no one pours metal here (the rePowder melts in its argon chamber, "
        "the arms change the crucible); a person reaching a hot crucible after a fault wears it", 1,
        "by the rePowder, on the clean-side board", "none", 328.99 + 66.99 + 461.66, "Zoro, Cyberweld, PK Safety",
        "https://www.zoro.com/tillman-2x-30in-ack-jkt-82302x/i/G3231831/", "snippet"),
    row("PPE and gowning", "Antistatic and flame-resistant coverall for powder work (Portwest UFR21: EN 1149-5, ASTM "
        "F1506, ATPV 8.5)",
        "recommended pending the hazard assessment: NFPA 660 (which replaced NFPA 484) 8.3.2, 'flame-resistant "
        "garments, in accordance with the workplace hazard assessment'; the AlSi10Mg SDS asks for antistatic "
        "garments. The three Portwest AS10 coats the lab has (EN 1149-5, $47.39) are antistatic, 65 % polyester, "
        "not FR", 2 * P11["powder"] + N["esd"], "two a powder worker, one spare on each ESD stand", "none", 106.99,
        "Zoro", "https://www.zoro.com/portwest-fr-antistatic-coverall-l-99-cotton-1-carbon-fiber-7-oz-fabric-weight-navy-large-ufr21/i/G401932372",
        "snippet", ten_a_day=2 * P10["powder"] + N["esd"],
        note="its NFPA 2112 claim is Zoro's, not Portwest's; Bulwark KLL6 is an NFPA 2112 lab coat ($77.96) not "
             "rated antistatic"),
    row("PPE and gowning", "ESD wrist strap with 6 ft coil cord, 1 MOhm (Desco 09100)", "recommended: No. 32 (the "
        "strap stays on while the coat comes off; the AlSi10Mg SDS's static control)", P11["powder"] + N["esd"],
        "one a powder worker, one on each ESD stand's ground plate", "a ground stud at each stand", 25.11,
        "TestEquity", "https://www.testequity.com/product/211ST9100-09100", "snippet",
        ten_a_day=P10["powder"] + N["esd"]),
    row("PPE and gowning", "Wrist strap and footwear tester with foot plate (Desco 19282)", "recommended: test before "
        "going in", 1, "the powder area's clean-side board", "9 V battery", 510.35, "TestEquity",
        "https://www.testequity.com/category/Static-Control/Static-Monitors-And-Testers/Wrist-Strap-And-Footware-Testers/548ST282-19282",
        "snippet"),
    row("PPE and gowning", "Tacky mats, 36 x 45 in, 60-sheet carton (Uline H-1239), a year's use",
        "recommended: Bartosz (9/17 call), No. 32: 'anybody leaving the room with powder on their shoes leaves it on "
        "the mat'", 12, "on each powder area's way out: behind the glovebox, the EOS, the MIDI, the DED",
        "none", 89.0, "Uline", "https://www.uline.com/BL_1762/Clean-Mats", "published", ten_a_day=17),
    row("PPE and gowning", "ESD coat stand: 4 hooks on a frame, its ground plate", "recommended: No. 32 (hang the "
        "coat on the dirty side of the line)", N["esd"], "behind the glovebox (rack N); the EOS's west end; behind "
        "the MIDI; behind the DED", "a ground stud", 200.0, "ours", "", "estimate"),
    row("PPE and gowning", "Lidded static-dissipative glove bin", "recommended: No. 32 ('dirty gloves don't cross "
        "the line')", N["esd"], "on each ESD stand", "none", 80.0, "Uline H-5847 (no lid), Multicomp Pro 20 L (lid)",
        "https://www.uline.com/BL_1537/ESD-Safe-Trash-Can", "estimate"),
    row("PPE and gowning", "Branded lab coat (Genius Lab Gear Louis, embroidered)", "recommended: the general coat "
        "outside the powder areas (No. 32)", P11["people"] + 1, "the door's rack", "none", 87.95,
        "Genius Lab Gear", "https://geniuslabgear.com/collections/lab-coats", "published",
        ten_a_day=P10["people"] + 1, note="one is already bought (No. 32)"),
    row("PPE and gowning", "Disposable visitor lab coats, polypropylene, box of 25 (Uline S-10483)", "recommended",
        1, "the door's rack", "none", 39.0, "Uline",
        "https://uline.com/Product/Detail/S-10483L/Disposable-Clothing/Uline-Economy-Lab-Coat-with-1-Pocket-Snap-Front-Large",
        "snippet"),
    row("PPE and gowning", "Laser safety eyewear, OD 9+ at 950-1000 nm and OD 10+ at 1000-1550 nm (Phillips Safety "
        "KG5+ 9014)", "required for service with the beam reachable: ANSI Z136.1 (eyewear labelled with OD and "
        "wavelength); the LSO's", 2, "kept by the LSO", "none", 290.0, "Phillips Safety",
        "https://phillips-safety.com/shop/laser/laser-safety-glasses/kg5-glass-filters/kg5-laser-safety-glasses-9014-2/",
        "published", note="the vendors' field engineers bring their own"),
    row("PPE and gowning", "Earplug dispenser (Howard Leight LS-500) and a 500-pair refill; 2 earmuffs (Peltor "
        "Optime 105)", "recommended until a noise survey: OSHA 1910.95(c) at 85 dBA (8 h TWA); no published figure "
        "for a Haas ST-10; open blow guns 'in excess of 100 dBA' (EXAIR). Ours: an engineered blow-off nozzle (and "
        "1910.242(b)'s 30 psi)", 1, "the machining board", "none", 270.0 + 94.0 + 2 * 49.0, "Uline",
        "https://www.uline.com/Product/Detail/H-5103/Earplug-Dispensers/Leight-Source-LS-500-Earplug-Dispenser",
        "published"),
]
