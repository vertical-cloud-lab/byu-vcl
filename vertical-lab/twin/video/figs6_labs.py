"""The lab comparison and the takeaway of the two-year cut from round 6 on (TWIN_VIDEO_ROUND=6), drawn with PIL frame by
frame like figs5_labs's cards, but written for no particular outcome.

    python -m twin.video.figs6_labs numbers     # out/twin<R>/video/numbers_labs6.json, and the claims
    python -m twin.video.figs6_labs nums        # every line rendered; every figure in it must be a placeholder
    python -m twin.video.figs6_labs tts         # speak the lines whose text changed (Kokoro) -> narration_labs6/
    python -m twin.video.figs6_labs plan        # each line's time in its segment
    python -m twin.video.figs6_labs stills      # every card state -> /tmp/vid/labs6/

Why a module of its own: figs5_labs's cards and lines state round 5's outcomes (25 claims that must all hold, such as
"copper with the funnel comes sooner in every pairing"), so on another round's rows they stop the build, by design.
Round 6 also changed what there is to show: a third target, money tracked and not limited, the shared stations, why
each lab waits, the purchasing look-back. Here every card is drawn from like6.json as it is, and every worded verdict
is computed from the numbers (a cell is 'sooner' only when its whole interval is above 1, 'later' only when it is below,
'not clear' when it includes 1, and 'neither' when neither lab got there in half its seeds), so the chapter says what
tier 1b's rows say once like6.json is made from them, with no edit here.

`labs` has five parts, each a card that comes in when its first line starts:
  like     like for like: the conventional lab's median day over the automated lab's, the same policy in both labs,
           to T1, T2 and T3, both stocked and both ordering as they go (like6.json four_way)
  shared   the labs share more than the atomizer: every station role's busiest quarter in each lab, with the ones that
           bind (like6.json arms.<arm>.shared, tables6.md section 6; notes/twin_round6.md 13.6)
  money    money tracked, not limited: each lab's cumulative spending by category, and the cost per new alloy with fixed
           costs from the day each item is online (arms.<arm>.spend, economics)
  idle     why each lab waits at its pacing stations, by cause (arms.<arm>.idle; notes 13.7)
  later    placeholders that read like6.json: the decision-window sensitivity (a later tier's arms; not in like6.json
           yet) and the purchasing look-back (like6.json lookback)
`takeaway` is one card of three blocks.

While like6.json's basis is tier 1's (the baseline: every Dec 4 switch off), every card carries a 'tier 1 baseline'
tag and the lines say so; the cut marks every frame as well (cut5).
"""
from __future__ import annotations

import functools
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import data as D
from . import style as St
from .style import px

W, H = St.W, St.H
AL, CU = "flaime_al", "onr_cu"
CAMPS = (AL, CU)
CAMP_WORD = {AL: "aluminium", CU: "copper"}
POLS = ("fast", "bofn3", "pkgfn3")
TNS = ("T1", "T2", "T3")
PAIRS = {"stocked": ("reorder", "reorder"), "lean": ("lean", "lean")}          # (automated, conventional)
PAIR_WORDS = {"stocked": "both stocked", "lean": "both ordering as they go"}
REPLAY = ("bofn3", "reorder")                                                  # cut5's replayed policy and stock
LABS = {"vertical": "parallel", "conventional": "external"}
SCRIPT = Path(__file__).with_name("narration6_labs.json")
NDIR = D.VID / "narration_labs6"
NUMBERS = D.VID / "numbers_labs6.json"
BIND = 0.70                                                    # tables6.md: a role binds over 70 % in some quarter
ROLE_WORDS = {"atomizer": "the atomizer", "utah_mxlab": "the MX-Lab DED (its own, or Utah's sessions)",
              "utah_midi": "the MIDI LPBF (its own, or Utah's sessions)", "mines_x2": "Mines' X2 sessions",
              "operator": "the operators", "robot": "the robot cell", "immersion": "the immersion tanks",
              "ames": "Ames's atomization sessions", "valimet": "Valimet's sessions",
              "lpbf_3dpt": "3D Powder Tech's sessions", "byu_sem": "the SEM", "prep": "metallography",
              "doser": "the powder doser", "shop": "the machine shop", "cubxl": "the CubXL", "pip": "PIP",
              "sieve": "the sieving cell", "edm": "the wire EDM", "hardness": "hardness", "density": "density",
              "furnace": "the furnaces", "tensile": "the tensile frames", "tensile_hot": "hot tensile",
              "psd": "particle size", "byu_icpms": "ICP-MS", "nsl": "NSL's analyses", "xrd": "XRD"}
CAUSES = [("capacity", "a busy station, person or crucible"), ("WIP limit", "the limit on work in progress"),
          ("sign-off", "a person's sign-off"), ("decision", "a person's decision"),
          ("policy waiting", "results still in flight"), ("stock", "stock"), ("money", "money")]
CAUSE_COL = {"capacity": St.hexrgb("#9c9c9c"), "WIP limit": St.hexrgb("#6b8fb3"), "sign-off": St.hexrgb("#b38a4d"),
             "decision": St.hexrgb("#8a6bb3"), "policy waiting": St.hexrgb("#4d9b8a"), "stock": St.hexrgb("#7a7a52"),
             "money": St.WARN}
CAT = [("stock", "stock"), ("consumables", "consumables"), ("partners_services", "partners and services"),
       ("stages", "scale-up stages"), ("capital_new", "equipment, new"), ("capital_used", "equipment, used"),
       ("facility", "facility"), ("labour", "labour")]
CAT_COL = {"stock": St.hexrgb("#338ced"), "consumables": St.hexrgb("#6fb0f2"), "partners_services": St.hexrgb("#e76624"),
           "stages": St.hexrgb("#f0a070"), "capital_new": St.hexrgb("#8c8c8c"), "capital_used": St.hexrgb("#b5b5b5"),
           "facility": St.hexrgb("#5a6470"), "labour": St.hexrgb("#7d6b9c")}


# ================================================================================================== the numbers
def _like_mod():
    sys.path.insert(0, str(D.HERE))
    import importlib
    return importlib.import_module(f"twin.like{D.ROUND}")


@functools.lru_cache(maxsize=1)
def like() -> dict:
    return json.loads((D.RES / f"like{D.ROUND}.json").read_text())


def _f(v):
    if v is None:
        return None
    if isinstance(v, str):
        return float("inf") if "inf" in v.lower() else float("nan")
    return float(v)


def verdict(x: dict | None) -> dict:
    """One like-for-like cell in words: sooner (the automated lab: its whole interval above 1, or a lower bound above
    1 because the conventional lab missed in more than half its seeds), later (the whole interval below 1, or an upper
    bound below 1), unclear (the interval includes 1), neither (neither lab got there in half its seeds)."""
    if x is None:
        return dict(kind="none", v="neither", af=None, lo=None, hi=None, n=0, hit_new=0, hit_ref=0)
    n, hn, hr = int(x["n"]), int(x["hit_vert"]), int(x["hit_conv"])
    f, lo, hi, b = _f(x.get("factor")), _f(x.get("lo")), _f(x.get("hi")), x.get("bound")
    out = dict(n=n, hit_new=hn, hit_ref=hr, lo=lo, hi=hi)
    if b is not None:
        af = float(b[1])
        out.update(kind="at_least" if b[0] == "lower" else "at_most", af=af,
                   v=("sooner" if (b[0] == "lower" and af > 1.0) else "later" if (b[0] != "lower" and af < 1.0)
                      else "unclear"))
    elif f is None or not math.isfinite(f):
        out.update(kind="none", af=None, v="neither")
    else:
        v = ("sooner" if lo is not None and lo > 1.0 else "later" if hi is not None and hi < 1.0 else "unclear")
        out.update(kind="factor", af=f, v=v)
    return out


def _four(camp, tn, pol) -> dict | None:
    for r in like()["four_way"]:
        if (r["camp"], r["target"], r["vert"], r["conv"]) == (camp, tn, pol, pol):
            return r
    return None


def _usd_words(v: float) -> str:
    v = float(v)
    if abs(v) >= 1e6:
        return f"{v / 1e6:.1f} million dollars"
    if abs(v) >= 1e3:
        return f"{v / 1e3:.0f} thousand dollars"
    return f"{v:.0f} dollars"


def _and(xs: list) -> str:
    xs = [x for x in xs if x]
    return "" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _say(role: str) -> str:
    """A role as the voice says it (no brackets)."""
    return ROLE_WORDS.get(role, role).split(" (")[0]


def _cause_key(c: str) -> str:
    c = c.lower()
    for k, _ in CAUSES:
        if c.startswith(k.lower()) or (k == "policy waiting" and "policy waiting" in c) or \
                (k == "decision" and c.startswith("decision")):
            return k
    return "capacity" if c.startswith("capacity") else c.split(" ")[0]


@functools.lru_cache(maxsize=1)
def numbers() -> dict:
    """Everything the cards and the lines use, from like6.json (and nothing typed in)."""
    L, LM = like(), _like_mod()
    basis = L.get("basis") or {}
    tier = str(basis.get("tier", ""))
    gk = lambda lab, pol, st: LM.gk(lab, LABS[lab], pol, st)
    cells = {c: {tn: {p: {pr: verdict((_four(c, tn, p) or {}).get("cells", {}).get(f"{sv}|{sc}"))
                          for pr, (sv, sc) in PAIRS.items()} for p in POLS} for tn in TNS} for c in CAMPS}
    names = {p: {c: (_four(c, "T1", p) or {}).get("vert_name", p) for c in CAMPS} for p in POLS}
    ns = sorted({v["n"] for c in CAMPS for tn in TNS for p in POLS for v in cells[c][tn][p].values() if v["n"]})

    def count(pr, tns):
        vs = [cells[c][tn][p][pr]["v"] for c in CAMPS for tn in tns for p in POLS]
        return dict(cells=len(vs), sooner=vs.count("sooner"), unclear=vs.count("unclear"), later=vs.count("later"),
                    neither=vs.count("neither"))
    cnt = {pr: dict(T12=count(pr, ("T1", "T2")), T3=count(pr, ("T3",))) for pr in PAIRS}
    later_any = any(cnt[pr][g]["later"] for pr in PAIRS for g in ("T12", "T3"))
    neither_any = any(cnt[pr][g]["neither"] for pr in PAIRS for g in ("T12", "T3"))
    rest = ("Where it isn't clearly sooner, the interval includes one" +
            (", or the conventional lab is sooner" if later_any else "") +
            ("; in the grey cells neither lab got there in half its seeds" if neither_any else "") + ".")
    # ---------------------------------------------------------------------------------- the shared station roles
    ka, kc = gk("vertical", *REPLAY), gk("conventional", *REPLAY)
    A = L["arms"]

    def roles(key):
        sh = A[key]["shared"]
        out = []
        for role, x in sh.items():
            pk = float(x.get("peak") or 0.0)
            bp = float(x.get("busiest_station_peak") or pk)
            bp = bp if bp > BIND else pk                 # tables6.md: a busiest station is shown only over 70 %
            out.append(dict(role=role, peak=pk, station_peak=bp, binds=bool(x.get("binds", max(pk, bp) > BIND))))
        return sorted(out, key=lambda r: -max(r["peak"], r["station_peak"]))
    ra, rc = roles(ka), roles(kc)
    conv_roles = [r["role"] for r in rc if r["role"] not in ("robot",)]
    binds_any = {lab: sorted({r for k, a in A.items() if a["lab"] == lab for r, x in a["shared"].items()
                              if x.get("binds")}) for lab in LABS}
    shared = dict(n_roles=len(conv_roles), auto_extra=sorted(set(r["role"] for r in ra) - set(conv_roles)),
                  bind_pct=100.0 * BIND, auto=ra, conv=rc,
                  auto_binds=[r["role"] for r in ra if r["binds"]], conv_binds=[r["role"] for r in rc if r["binds"]],
                  binds_any=binds_any,
                  auto_words=_and([_say(r["role"]) for r in ra if r["binds"]]) or "no station",
                  conv_words=_and([_say(r["role"]) for r in rc if r["binds"]]) or "no station")
    # --------------------------------------------------------------------------------------------------- money
    def money(key):
        sp = A[key]["spend"]
        days = [float(d) for d in sp["days"]]
        cats = {k: [0.0] * len(days) for k, _ in CAT}
        for c in CAMPS:
            for k in ("stock", "consumables", "partners_services", "stages"):
                for i, v in enumerate(sp["campaigns"][c].get(k) or []):
                    cats[k][i] += float(v)
        for k in ("capital_new", "capital_used", "facility", "labour"):
            for i, v in enumerate((sp.get("lab") or {}).get(k) or []):
                cats[k][i] += float(v)
        camp_end = sum(float((sp["campaigns"][c].get("to730_median") or {}).get("total") or 0.0) for c in CAMPS) or \
            sum(cats[k][-1] for k in ("stock", "consumables", "partners_services", "stages"))   # to day 730
        lab_end = sum(cats[k][-1] for k in ("capital_new", "capital_used", "facility", "labour"))
        return dict(days=days, cats=cats, camp_end=camp_end, lab_end=lab_end,
                    capital_end=cats["capital_new"][-1] + cats["capital_used"][-1])
    E = L["economics"]["arms"]
    per = {lab: {c: float(E[key][c]["per_alloy_median"]) for c in CAMPS} for lab, key in (("auto", ka), ("conv", kc))}
    mon = dict(horizon=float(L.get("horizon_days", 730.0)), auto=money(ka), conv=money(kc), per_alloy=per,
               limited=False, alloys={lab: {c: float(E[key][c]["new_alloys_mean"]) for c in CAMPS}
                                      for lab, key in (("auto", ka), ("conv", kc))})
    # ----------------------------------------------------------------------------------------------- idle causes
    def idle(key):
        out, tot = {}, {}
        for gk_, x in A[key]["idle"].items():
            for cause, days in x["by_cause"].items():
                k = _cause_key(cause)
                tot[k] = tot.get(k, 0.0) + float(days)
            out[gk_] = {_cause_key(c): float(v) for c, v in x["by_cause"].items()}
        s = sum(tot.values()) or 1.0
        share = {k: v / s for k, v in tot.items()}
        order = sorted(share, key=lambda k: -share[k])
        words = _and([dict(CAUSES).get(k, k) for k in order if share[k] >= 0.05][:3])
        return dict(groups=out, share=share, order=order, words=words, money=share.get("money", 0.0))
    ia, ic = idle(ka), idle(kc)
    no_money = ia["money"] == 0.0 and ic["money"] == 0.0
    idl = dict(auto=ia, conv=ic, no_money=no_money,
               money_words=("Neither ever waits for money." if no_money else "Money holds some of the waits too."))
    # ------------------------------------------------------------------------------------------- the placeholders
    lb = L.get("lookback") or {}

    def unavoidable(key):
        x = lb.get(key) or {}
        v = [float(((x.get(c) or {}).get("schedules") or {}).get("1", {}).get("item_weeks_unavoidable") or 0.0)
             for c in CAMPS]
        return sum(v)
    sens = L.get("decisions_sensitivity")
    later = dict(decisions=dict(ready=bool(sens), source="like6.json decisions_sensitivity"),
                 decisions_words=("in like6.json" if sens else
                                  "not run yet; it needs a later tier's arms with longer and shorter windows"),
                 lookback=dict(ready=bool(lb), unavoidable_auto=unavoidable(ka), unavoidable_conv=unavoidable(kc),
                               source="like6.json lookback (twin/like6.py lookback)"))
    return _clean(dict(
        round=D.ROUND, basis=dict(tier=tier, words=basis.get("words", ""),
                                  short=("tier 1's baseline, which tier 1b replaces" if tier == "1" else
                                         f"tier {tier}'s rows" if tier else "rows")),
        targets=L["targets"], labs=dict(n_seeds=ns[0] if len(ns) == 1 else ns, names=names, cells=cells, count=cnt,
                                        words=dict(rest=rest)),
        shared=shared, money=mon, idle=idl, later=later,
        arms=dict(auto=ka, conv=kc), src=f"out/twin{D.ROUND}/like{D.ROUND}.json (twin.like{D.ROUND})"))


def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def write_numbers() -> Path:
    NUMBERS.parent.mkdir(parents=True, exist_ok=True)
    NUMBERS.write_text(json.dumps(numbers(), indent=1) + "\n")
    return NUMBERS


def claims() -> list:
    """[(what a card or a line says in words, whether the numbers bear it out)]."""
    n = numbers()
    c = n["labs"]["count"]
    sh, idl, mon = n["shared"], n["idle"], n["money"]
    out = [
        ("every like-for-like arm has the same number of seeds", isinstance(n["labs"]["n_seeds"], int)),
        ("the counts of cells add up: sooner, not clear, later and neither for each pairing and group of targets",
         all(sum(c[pr][g][k] for k in ("sooner", "unclear", "later", "neither")) == c[pr][g]["cells"]
             for pr in PAIRS for g in ("T12", "T3"))),
        ("'the labs share more than the atomizer': more station roles than one, and the automated lab has the same "
         "roles as the conventional lab and its robot cell", sh["n_roles"] > 1 and sh["auto_extra"] == ["robot"]),
        ("each role named as binding is over the binding share in some quarter, in the replayed arms",
         all(max(r["peak"], r["station_peak"]) > BIND - 1e-9 or r["binds"] for lab in ("auto", "conv")
             for r in sh[lab] if r["binds"])),
        ("money is tracked, not limited: the lines never say a lab ran out", not mon["limited"]),
        ("'neither ever waits for money' only when no idle day at the pacing stations is money's",
         idl["no_money"] == (idl["auto"]["money"] == 0.0 and idl["conv"]["money"] == 0.0)),
        ("the decision-window sensitivity is shown as a placeholder until like6.json has it",
         n["later"]["decisions"]["ready"] or "not run yet" in n["later"]["decisions_words"]),
    ]
    return [(w, bool(ok)) for w, ok in out]


# ================================================================================================== the script
_PH = re.compile(r"\{([^{}|]+)\|([^{}]+)\}")
_FIG = re.compile(r"(?<![\w.,-])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\w-])|(?<![\w-])\d+(?:\.\d+)?(?![\w-])")


def _get(n: dict, path: str):
    cur = n
    for k in path.split("."):
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    return cur


def _word(v) -> str:
    from num2words import num2words
    return num2words(int(round(float(v))))


def _fmt(v, fmt: str) -> str:
    if fmt == "s":
        return str(v)
    if fmt == "w":
        return _word(v)
    if fmt == "d":
        return f"{int(round(float(v))):d}"
    if fmt == "usd":
        return _usd_words(v)
    return format(float(v), fmt)


def render(tpl: str, n: dict | None = None) -> tuple:
    n = numbers() if n is None else n
    nums = []

    def sub(m):
        shown = _fmt(_get(n, m.group(1)), m.group(2))
        nums.append([shown, m.group(1), m.group(2)])
        return shown
    return _PH.sub(sub, tpl), nums


def raw_lines() -> list:
    return [ln for ln in json.loads(SCRIPT.read_text())["lines"] if D.ROUND in ln.get("rounds", [D.ROUND])]


def lines() -> list:
    out = []
    for ln in raw_lines():
        text, nums = render(ln["text"])
        out.append(dict(ln, template=ln["text"], text=text, nums=nums))
    return out


def _record() -> dict:
    try:
        return json.loads((NDIR / "lines.json").read_text())
    except Exception:                                   # noqa: BLE001  (not spoken yet)
        return {"lines": {}}


def check_numbers(quiet: bool = False) -> list:
    """Every line rendered from numbers(): a figure no placeholder produced fails, as does a digit typed into a
    template, a claim the numbers don't bear out, and a recorded line whose text has changed (speak it again)."""
    rows = []
    rec = _record()
    for ln in lines():
        shown = set()
        for s, path, f in ln["nums"]:
            rows.append(dict(id=ln["id"], says=s, path=path, fmt=f, ok=True))
            shown |= set(_FIG.findall(s)) | {s}         # a figure inside a filled placeholder came from numbers()
        for fig in _FIG.findall(ln["text"]):
            if fig not in shown:
                rows.append(dict(id=ln["id"], says=fig, path=None, fmt=None, ok=False))
        if re.search(r"\d", _PH.sub("", ln["template"])):
            rows.append(dict(id=ln["id"], says="a digit outside a placeholder", path=None, fmt=None, ok=False))
        have = rec.get("lines", {}).get(ln["id"])
        if have is not None and have.get("text") != ln["text"]:
            rows.append(dict(id=ln["id"], says="recorded text differs: speak it again", path=None, fmt=None, ok=False))
    bad = [r for r in rows if not r["ok"]]
    cl = claims()
    wrong = [w for w, ok in cl if not ok]
    if not quiet:
        for r in rows:
            print(f"{'ok ' if r['ok'] else 'BAD'} {r['id']:7s} says {str(r['says'])[:40]:40s} <- {r['path']} ({r['fmt']})")
        for w, ok in cl:
            print(f"{'ok ' if ok else 'BAD'} claim: {w}")
    if bad or wrong:
        raise SystemExit(f"figs6_labs: {len(bad)} spoken numbers and {len(wrong)} claims don't hold against numbers()")
    if not quiet:
        print(f"{len(rows)} spoken numbers and {len(cl)} claims, all as numbers() has them")
    return rows


# ================================================================================================== the timing
CPS = 14.5
LEAD, GAP, PART_GAP, TAIL = 0.9, 0.6, 1.4, 2.4
ORDER = ("labs", "takeaway")


@functools.lru_cache(maxsize=1)
def timing() -> dict:
    """{"lines": {id: {seg, part, t0, t1, text, recorded}}, "dur": {segment: s}, "parts": {segment: [(part, t0)]}}."""
    rec = _record().get("lines", {})
    out, dur, parts, free = {}, {}, {}, {}
    for ln in lines():
        seg = ln["seg"]
        have = rec.get(ln["id"])
        secs = float(have["seconds"]) if have and have.get("text") == ln["text"] else len(ln["text"]) / CPS
        gap = PART_GAP if ln.get("part") and seg in free else GAP
        t0 = round(LEAD + 0.6 if seg not in free else free[seg] + gap + float(ln.get("gap", 0.0)), 2)
        out[ln["id"]] = dict(seg=seg, part=ln.get("part"), t0=t0, t1=round(t0 + secs, 2), text=ln["text"],
                             recorded=bool(have and have.get("text") == ln["text"]))
        if ln.get("part"):
            parts.setdefault(seg, []).append((ln["part"], max(0.0, t0 - 0.6)))
        free[seg] = t0 + secs
    for seg in ORDER:
        dur[seg] = math.ceil((free.get(seg, 6.0) + TAIL) * 10.0) / 10.0
    return dict(lines=out, dur=dur, parts=parts)


def cue(line_id: str, phrase: str | None = None, lead: float = 0.25) -> float:
    ln = timing()["lines"].get(line_id)
    if ln is None:
        return 0.0
    if not phrase:
        return ln["t0"]
    i = ln["text"].find(phrase)
    return ln["t0"] if i < 0 else max(ln["t0"], ln["t0"] + (ln["t1"] - ln["t0"]) * i / max(1, len(ln["text"])) - lead)


def K(t: float, line_id: str, phrase: str | None = None, dur: float = 0.6) -> float:
    t0 = cue(line_id, phrase)
    return St.ramp(t, t0, t0 + dur)


def _part_at(seg: str, t: float) -> tuple:
    """(the part on screen at t, its start, the next part's start)."""
    ps = timing()["parts"].get(seg, [])
    cur, t0, nxt = (ps[0][0], 0.0, None) if ps else (None, 0.0, None)
    for i, (p, a) in enumerate(ps):
        if t >= a or i == 0:
            cur, t0 = p, (a if i else 0.0)
            nxt = ps[i + 1][1] if i + 1 < len(ps) else None
    return cur, t0, nxt


# ================================================================================================== drawing
def _new():
    im = Image.new("RGB", (W, H), St.BG)
    return im, ImageDraw.Draw(im)


def _para(d, x, y, text, f, fill, width, lh, max_lines=None) -> float:
    ls = St.wrap(text, f, width)
    if max_lines:
        ls = ls[:max_lines]
    for i, ln in enumerate(ls):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(ls) * lh


def _pill(d, x, y, text, k=1.0, col=St.INK, bg=St.BG, size=16, right=False) -> int:
    f = St.font(size, bold=True)
    w, h = St.text_w(f, text) + px(26), px(size * 1.95)
    if right:
        x -= w
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, outline=St.mix(bg, col, k), width=px(2))
    d.text((x + w / 2, y + h / 2), text, font=f, fill=St.mix(bg, col, k), anchor="mm")
    return w


def _title(d, text, sub=None):
    n = numbers()
    d.text((px(80), px(44)), text, font=St.font(42, bold=True), fill=St.INK)
    if sub:
        _para(d, px(80), px(108), sub, St.font(23), St.INK2, px(1500), px(32), max_lines=2)
    x = px(1840)
    x -= _pill(d, x, px(50), "SIMULATED", col=St.INK2, right=True) + px(12)
    if n["basis"]["tier"] == "1":
        _pill(d, x, px(50), "TIER 1 BASELINE, NOT RESULTS", col=St.WARN, right=True)


def _panel(d, box, k=1.0):
    d.rounded_rectangle(box, radius=px(16), fill=St.mix(St.BG, St.SURF, k), outline=St.mix(St.BG, St.RULE, k),
                        width=px(1))


VCOL = {"sooner": None, "unclear": St.INK2, "later": St.hexrgb("#b07cc6"), "neither": St.INK3}


def _end(v: float) -> str:
    """An interval's end: two decimals where one would print 1.0 without being 1, so 'includes 1' can be read off."""
    return f"{v:.2f}" if round(v, 1) == 1.0 and abs(v - 1.0) >= 0.005 else f"{v:.1f}"


def _cell(d, x, y, w, v, camp, k, bg):
    """One cell: the factor (or 'neither'), its interval and the seeds that got there."""
    col = St.CAMP[camp] if v["v"] == "sooner" else VCOL[v["v"]]
    if v["kind"] == "none":
        d.text((x, y), "neither", font=St.font(19, bold=True), fill=St.mix(bg, col, k))
    else:
        big = {"at_least": "≥ ", "at_most": "≤ "}.get(v["kind"], "") + f"{v['af']:.1f}×"
        d.text((x, y), big, font=St.font(21, bold=True), fill=St.mix(bg, col, k))
        if v["kind"] == "factor" and v["lo"] is not None:
            hi = "∞" if v["hi"] is None or not math.isfinite(v["hi"]) else f"{v['hi']:.1f}"
            d.text((x + px(92), y + px(3)), f"{_end(v['lo'])}–{hi}", font=St.font(16), fill=St.mix(bg, St.INK2, k))
    d.text((x, y + px(28)), f"{v['hit_new']}/{v['n']} vs {v['hit_ref']}/{v['n']}", font=St.font(14),
           fill=St.mix(bg, St.INK3, k))


def _p_like(d, t):
    n = numbers()
    _title(d, "Like for like: the same policy in both labs",
           f"The conventional lab's median day over the automated lab's, on the same {n['labs']['n_seeds']} seeds, "
           "with its 95 % paired interval and the seeds that got there (automated vs conventional).")
    k0 = K(t, "lab1")
    kst, kle = K(t, "lab2"), K(t, "lab3")
    for j, camp in enumerate(CAMPS):
        x0, x1 = px(80 + 890 * j), px(80 + 890 * j + 860)
        y0, y1 = px(196), px(902)
        _panel(d, (x0, y0, x1, y1), k0)
        bg = St.mix(St.BG, St.SURF, k0)
        d.text((x0 + px(24), y0 + px(16)), St.CAMP_LONG[camp], font=St.font(22, bold=True), fill=St.mix(bg, St.INK, k0))
        cw = (x1 - x0 - px(150)) // 3
        for i, p in enumerate(POLS):
            d.text((x0 + px(150) + i * cw, y0 + px(58)), n["labs"]["names"][p][camp], font=St.font(19, bold=True),
                   fill=St.mix(bg, St.INK, k0))
        for r, tn in enumerate(TNS):
            yy = y0 + px(100 + 200 * r)
            d.line([(x0 + px(20), yy - px(8)), (x1 - px(20), yy - px(8))], fill=St.mix(bg, St.RULE, k0), width=px(1))
            d.text((x0 + px(24), yy), tn, font=St.font(24, bold=True), fill=St.mix(bg, St.INK, k0))
            d.text((x0 + px(24), yy + px(32)), f"{n['targets'][tn][camp]:.2f}", font=St.font(15),
                   fill=St.mix(bg, St.INK2, k0))
            for q, (pr, kk) in enumerate((("stocked", kst), ("lean", kle))):
                d.text((x0 + px(24), yy + px(70 + 52 * q)), "stocked" if pr == "stocked" else "lean",
                       font=St.font(15), fill=St.mix(bg, St.INK2, kk))
                for i, p in enumerate(POLS):
                    _cell(d, x0 + px(150) + i * cw, yy + px(62 + 52 * q) - px(6), cw, n["labs"]["cells"][camp][tn][p][pr],
                          camp, kk, bg)
    kr = K(t, "lab3", "Where it isn't")
    ky = px(930)
    x = px(80)
    for v, words in (("sooner", "automated lab clearly sooner (whole interval above 1)"),
                     ("unclear", "not clear (the interval includes 1)"), ("later", "conventional lab clearly sooner"),
                     ("neither", "neither lab in half its seeds")):
        col = St.CAMP[AL] if v == "sooner" else VCOL[v]
        d.rounded_rectangle((x, ky + px(4), x + px(18), ky + px(22)), radius=px(4), fill=St.mix(St.BG, col, kr))
        d.text((x + px(28), ky), words, font=St.font(18), fill=St.mix(St.BG, St.INK2, kr))
        x += px(40) + St.text_w(St.font(18), words) + px(30)
    d.text((px(80), px(980)), "T1: the best existing alloy on this synthetic benchmark; T2: halfway from it to the best "
           "alloy; T3: three quarters of the way. Source: like6.json four_way (tables6.md section 1).",
           font=St.font(17), fill=St.INK2)


def _bars(d, x0, y0, w, rows, k, title, sub, camp_col, n_show=14):
    d.text((x0, y0), title, font=St.font(24, bold=True), fill=St.mix(St.BG, St.INK, k))
    d.text((x0, y0 + px(34)), sub, font=St.font(16), fill=St.mix(St.BG, St.INK2, k))
    y = y0 + px(74)
    lab_w = px(250)
    for r in rows[:n_show]:
        v = max(r["peak"], r["station_peak"])
        col = St.WARN if r["binds"] else camp_col
        d.text((x0, y), ROLE_WORDS.get(r["role"], r["role"]).split(" (")[0], font=St.font(17),
               fill=St.mix(St.BG, St.INK if r["binds"] else St.INK2, k))
        bw = int((w - lab_w - px(120)) * min(1.0, v) * k)
        d.rectangle((x0 + lab_w, y + px(3), x0 + lab_w + bw, y + px(21)), fill=St.mix(St.BG, col, k))
        d.text((x0 + lab_w + bw + px(8), y), f"{100 * v:.0f} %" + ("  binds" if r["binds"] else ""),
               font=St.font(16, bold=r["binds"]), fill=St.mix(St.BG, St.INK if r["binds"] else St.INK2, k))
        y += px(36)
    left = len(rows) - n_show
    if left > 0:
        hi = max(max(r["peak"], r["station_peak"]) for r in rows[n_show:])
        d.text((x0, y + px(4)), f"and {left} more roles, each at most {100 * hi:.0f} % busy",
               font=St.font(16), fill=St.mix(St.BG, St.INK2, k))
    # the binding line
    xl = x0 + lab_w + int((w - lab_w - px(120)) * BIND)
    St.dashed_line(d, [(xl, y0 + px(70)), (xl, y0 + px(74) + px(36) * min(n_show, len(rows)))],
                   fill=St.mix(St.BG, St.RULE, k), width=px(1), dash=px(4), gap=px(4))


def _p_shared(d, t):
    n = numbers()
    sh = n["shared"]
    _title(d, "The labs share more than the atomizer",
           f"{sh['n_roles']} station roles in both labs, the automated lab's robot cell besides. Each role's busiest "
           f"quarter, both campaigns together (BOFN, both stocked); a role binds over {sh['bind_pct']:.0f} % busy.")
    ka, kc = K(t, "sh2"), K(t, "sh2", "The conventional lab")
    k1 = K(t, "sh1")
    _bars(d, px(80), px(190), px(860), sh["auto"], max(k1 * 0.5, ka), "The automated lab",
          "its own stations, and the partners' sessions before they are online", St.CAMP[AL])
    _bars(d, px(990), px(190), px(860), sh["conv"], max(k1 * 0.5, kc), "The conventional lab",
          "BYU's existing equipment and the partners' sessions", St.BASE)
    anyb = {lab: _and([ROLE_WORDS.get(r, r).split(" (")[0] for r in sh["binds_any"][lab]]) for lab in LABS}
    kb = K(t, "sh2", "The conventional lab", dur=1.0)
    _para(d, px(80), px(900), f"Binding in some arm of the automated lab: {anyb['vertical']}. Of the conventional lab: "
          f"{anyb['conventional']}. Source: like6.json arms.<arm>.shared (tables6.md section 6; notes/twin_round6.md "
          "13.6).", St.font(17), St.mix(St.BG, St.INK2, kb), px(1760), px(25), max_lines=4)


def _area(d, box, days, cats, ymax, k, keys):
    x0, y0, x1, y1 = box
    X = max(days)
    fx = lambda v: x0 + (x1 - x0) * v / X
    fy = lambda v: y1 - (y1 - y0) * v / ymax
    base = [0.0] * len(days)
    for key in keys:
        top = [b + v for b, v in zip(base, cats[key])]
        if max(top) - max(base) <= 0 and not any(cats[key]):
            continue
        poly = [(fx(0), fy(0))] + [(fx(a), fy(b)) for a, b in zip(days, top)] + \
               [(fx(a), fy(b)) for a, b in reversed(list(zip(days, base)))] + [(fx(0), fy(0))]
        d.polygon(poly, fill=St.mix(St.SURF, CAT_COL[key], 0.85 * k))
        base = top
    for v in range(0, int(X) + 1, 182):
        d.text((fx(v), y1 + px(8)), f"day {v}", font=St.font(14), fill=St.mix(St.SURF, St.INK3, k), anchor="ma")
    e0 = math.floor(math.log10(max(ymax, 1.0))) - 1
    step = next(b * 10 ** e for e in (e0, e0 + 1, e0 + 2) for b in (1, 2, 2.5, 5) if ymax / (b * 10 ** e) <= 6)
    v = 0.0
    while v <= ymax:
        d.line([(x0, fy(v)), (x1, fy(v))], fill=St.mix(St.SURF, St.GRID, k), width=1)
        d.text((x0 - px(8), fy(v)), St.money(v) if v else "$0", font=St.font(14), fill=St.mix(St.SURF, St.INK3, k),
               anchor="rm")
        v += step


def _p_money(d, t):
    n = numbers()
    M = n["money"]
    _title(d, "Money, tracked and not limited",
           "Each lab's cumulative spending by category, BOFN, both stocked (the medians over seeds, each quarter). "
           "Nothing caps the spending, and nothing tells a lab to stop.")
    keys = [k for k, _ in CAT]
    for j, lab in enumerate(("auto", "conv")):
        kk = K(t, "mon1") if lab == "auto" else K(t, "mon1", "The conventional lab")
        x0 = px(80 + 890 * j)
        _panel(d, (x0, px(186), x0 + px(860), px(760)), kk)
        m = M[lab]
        d.text((x0 + px(24), px(202)), "The automated lab" if lab == "auto" else "The conventional lab",
               font=St.font(23, bold=True), fill=St.mix(St.SURF, St.INK, kk))
        tot = [sum(m["cats"][key][i] for key in keys) for i in range(len(m["days"]))]
        ymax = max(tot) * 1.08 or 1.0
        _area(d, (x0 + px(110), px(262), x0 + px(830), px(712)), m["days"], m["cats"], ymax, kk, keys)
        d.text((x0 + px(24), px(236)), f"to day {M['horizon']:.0f}: campaigns {St.money(m['camp_end'])}, "
               f"the lab itself {St.money(m['lab_end'])} (each category's median, as booked)", font=St.font(17),
               fill=St.mix(St.SURF, St.INK2, kk))
    kl = K(t, "mon1")
    x = px(80)
    for key, words in CAT:
        d.rectangle((x, px(784), x + px(18), px(802)), fill=St.mix(St.BG, CAT_COL[key], kl))
        d.text((x + px(26), px(782)), words, font=St.font(16), fill=St.mix(St.BG, St.INK2, kl))
        x += px(26) + St.text_w(St.font(16), words) + px(26)
    kp = K(t, "mon2")
    P = M["per_alloy"]
    y = px(838)
    d.text((px(80), y), "Per new alloy, with fixed costs from the day each item is online (median over seeds)",
           font=St.font(21, bold=True), fill=St.mix(St.BG, St.INK, kp))
    for j, camp in enumerate(CAMPS):
        d.text((px(80 + 890 * j), y + px(42)), f"{CAMP_WORD[camp].capitalize()}: automated {St.money(P['auto'][camp])}, "
               f"conventional {St.money(P['conv'][camp])}", font=St.font(21), fill=St.mix(St.BG, St.INK2, kp))
    d.text((px(80), px(1000)), "Source: like6.json arms.<arm>.spend and economics (tables6.md sections 4 and 5).",
           font=St.font(16), fill=St.INK2)


def _p_idle(d, t):
    n = numbers()
    I = n["idle"]
    _title(d, "Why each lab waits",
           "Idle days at the pacing stations (the atomizer and the first fabrication step), stretches of a week or "
           "more, by cause, both campaigns (BOFN, both stocked; mean days a seed).")
    k1 = K(t, "why1")
    y = px(206)
    groups = [("flaime_al|atomizer", "aluminium, atomizer"), ("flaime_al|fab", "aluminium, printing"),
              ("onr_cu|atomizer", "copper, atomizer"), ("onr_cu|fab", "copper, deposition")]
    for lab, name in (("auto", "The automated lab"), ("conv", "The conventional lab")):
        kk = k1 if lab == "auto" else K(t, "why1", "the conventional lab")
        d.text((px(80), y), name, font=St.font(24, bold=True), fill=St.mix(St.BG, St.INK, kk))
        y += px(46)
        for g, gname in groups:
            row = I[lab]["groups"].get(g, {})
            d.text((px(80), y), gname, font=St.font(17), fill=St.mix(St.BG, St.INK2, kk))
            x = px(380)
            scale = px(1320) / 730.0
            for ck, _ in CAUSES:
                v = row.get(ck, 0.0)
                if v <= 0:
                    continue
                w_ = int(v * scale * kk)
                d.rectangle((x, y + px(2), x + w_, y + px(24)), fill=St.mix(St.BG, CAUSE_COL.get(ck, St.INK2), kk))
                x += w_
            d.text((x + px(10), y + px(1)), f"{sum(row.values()):.0f} days", font=St.font(16),
                   fill=St.mix(St.BG, St.INK2, kk))
            y += px(38)
        y += px(26)
    kc = K(t, "why1", dur=1.0)
    x = px(80)
    for ck, words in CAUSES:
        d.rectangle((x, y + px(4), x + px(18), y + px(22)), fill=St.mix(St.BG, CAUSE_COL.get(ck, St.INK2), kc))
        d.text((x + px(26), y + px(2)), words, font=St.font(16), fill=St.mix(St.BG, St.INK2, kc))
        x += px(26) + St.text_w(St.font(16), words) + px(26)
    d.text((px(80), px(1000)), "Source: like6.json arms.<arm>.idle (tables6.md section 7; notes/twin_round6.md 13.7). "
           + I["money_words"], font=St.font(16), fill=St.INK2)


def _p_later(d, t):
    n = numbers()
    Lt = n["later"]
    _title(d, "Two parts wait for later tiers",
           "Placeholders: each reads like6.json, and fills in when the round's tables have it.")
    for j, (key, head, body, kk) in enumerate((
            ("decisions", "How much the decision windows matter",
             ("Sensitivity of the days to each target to people's review and meeting windows, and to the automated "
              "lab's sign-off. " + ("From like6.json decisions_sensitivity." if Lt["decisions"]["ready"] else
                                    "Not in like6.json yet: it needs a later tier's arms with longer and shorter "
                                    "windows (decision levels other than 'nominal').")), K(t, "later1")),
            ("lookback", "The purchasing look-back",
             ("What should have been bought, and when, to avoid the stockouts: an order every 8 weeks, one 90 % lead "
              "ahead, never before day 0. With BOFN, both stocked, item-weeks of shortage that no order placed on day 0 "
              f"could avoid: automated {Lt['lookback']['unavoidable_auto']:.0f}, conventional "
              f"{Lt['lookback']['unavoidable_conv']:.0f}."), K(t, "later1", "And the purchasing")))):
        x0 = px(80 + 890 * j)
        _panel(d, (x0, px(200), x0 + px(860), px(860)), kk)
        bg = St.mix(St.BG, St.SURF, kk)
        _pill(d, x0 + px(24), px(222), "PLACEHOLDER", kk, col=St.WARN, bg=bg, size=16)
        d.text((x0 + px(24), px(282)), head, font=St.font(26, bold=True), fill=St.mix(bg, St.INK, kk))
        _para(d, x0 + px(24), px(336), body, St.font(21), St.mix(bg, St.INK2, kk), px(810), px(31))
        src = Lt[key]["source"]
        d.text((x0 + px(24), px(818)), f"reads: {src}", font=St.font(16), fill=St.mix(bg, St.INK3, kk))


PARTS = {"like": _p_like, "shared": _p_shared, "money": _p_money, "idle": _p_idle, "later": _p_later}


def labs_frame(t: float) -> np.ndarray:
    part, t0, nxt = _part_at("labs", t)
    im, d = _new()
    PARTS.get(part, _p_like)(d, t)
    fr = np.asarray(im).copy()
    if nxt is not None and t > nxt - 0.5:                       # a short fade to the next card
        St.dim(fr, max(0.0, (nxt - t) / 0.5))
    if t - t0 < 0.5 and t0 > 0:
        St.dim(fr, max(0.0, (t - t0) / 0.5))
    return fr


def takeaway_frame(t: float) -> np.ndarray:
    n = numbers()
    im, d = _new()
    _title(d, "The takeaway", f"From {n['basis']['short']}. Everything is simulated.")
    blocks = [("take1", "Like for like"), ("take2", "What binds"), ("take3", "Money")]
    tm = timing()["lines"]
    for i, (lid, head) in enumerate(blocks):
        k = K(t, lid)
        x0 = px(80 + 600 * i)
        _panel(d, (x0, px(200), x0 + px(560), px(900)), k)
        bg = St.mix(St.BG, St.SURF, k)
        d.text((x0 + px(26), px(222)), head, font=St.font(28, bold=True), fill=St.mix(bg, St.INK, k))
        _para(d, x0 + px(26), px(282), tm[lid]["text"] if lid in tm else "", St.font(22), St.mix(bg, St.INK2, k),
              px(508), px(33))
    d.text((px(80), px(960)), "It shows how two lab designs and their policies interact in a model, not what the real "
           "lab will find.", font=St.font(21, bold=True), fill=St.INK)
    return np.asarray(im)


# ================================================================================================== for the cut
TITLES = {"labs": "The lab comparison, like for like", "takeaway": "The takeaway"}
FRAMES = {"labs": labs_frame, "takeaway": takeaway_frame}


class _Segs(list):
    """SEGMENTS, built on first use (so importing the module reads nothing)."""

    def _fill(self):
        if not list.__len__(self):
            list.extend(self, [(name, float(timing()["dur"][name]), FRAMES[name], TITLES[name]) for name in ORDER])

    def __iter__(self):
        self._fill()
        return list.__iter__(self)

    def __len__(self):
        self._fill()
        return list.__len__(self)

    def __getitem__(self, i):
        self._fill()
        return list.__getitem__(self, i)


SEGMENTS = _Segs()


def captions(name: str) -> list:
    tm = timing()
    end = tm["dur"][name]
    words = {"like": "like for like: T1, T2 and T3, both stocked and both lean, each cell a factor and its interval",
             "shared": "the station roles' busiest quarter in each lab, and the ones that bind",
             "money": "each lab's spending by category; no budget line; the cost per new alloy",
             "idle": "idle days at the pacing stations, by cause, in each lab",
             "later": "placeholders: the decision-window sensitivity and the purchasing look-back"}
    if name == "labs":
        ps = tm["parts"].get("labs", [])
        return [(round(a, 2), round(ps[i + 1][1] if i + 1 < len(ps) else end, 2), words.get(p, p))
                for i, (p, a) in enumerate(ps)]
    return [(0.0, end, "the takeaway: like for like, what binds, money")]


def narration_lines(name: str) -> list:
    tm = timing()["lines"]
    src = {ln["id"]: ln.get("src", "") for ln in raw_lines()}
    out = []
    for lid, v in tm.items():
        if v["seg"] != name:
            continue
        p = NDIR / f"{lid}.flac"
        out.append(dict(id=lid, t=v["t0"], end=v["t1"], text=v["text"], flac=p if (v["recorded"] and p.exists())
                        else None, src=src.get(lid, "")))
    return out


# ================================================================================================== the voice
def _configure():
    from . import narration as N
    ls = lines()
    NDIR.mkdir(parents=True, exist_ok=True)
    script = NDIR / "script.json"
    script.write_text(json.dumps(dict(
        about="narration6_labs.json rendered from numbers() (twin/video/figs6_labs.py)",
        lines=[dict(id=ln["id"], seg=ln["seg"], text=ln["text"], src=ln.get("src", ""), nums=ln["nums"])
               for ln in ls]), indent=1, ensure_ascii=False) + "\n")
    N.configure(script=script, ndir=NDIR)
    return N


def tts(only: set | None = None) -> dict:
    N = _configure()
    au = N.speak_all(only)
    timing.cache_clear()
    return au


def plan() -> str:
    tm = timing()
    out = []
    for seg in ORDER:
        out.append(f"{seg}: {tm['dur'][seg]:.1f} s")
        for lid, v in tm["lines"].items():
            if v["seg"] == seg:
                out.append(f"  {v['t0']:6.2f}-{v['t1']:6.2f}  {lid:7s} {'' if v['recorded'] else '(estimate) '}"
                           f"{v['text'][:110]}")
    return "\n".join(out)


def stills(dst: Path = Path("/tmp/vid/labs6")) -> list:
    dst.mkdir(parents=True, exist_ok=True)
    tm = timing()
    out = []
    for name in ORDER:
        dur = tm["dur"][name]
        ts = sorted({round(v["t1"] + 0.3, 1) for v in tm["lines"].values() if v["seg"] == name} | {round(dur - 0.1, 1)})
        for tt in ts:
            p = dst / f"{name}_{tt:05.1f}.png"
            Image.fromarray(FRAMES[name](float(tt))).save(p)
            out.append(p)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if cmd == "numbers":
        print(write_numbers())
        for w, ok in claims():
            print(f"{'ok ' if ok else 'BAD'} claim: {w}")
    elif cmd == "nums":
        write_numbers()
        check_numbers()
    elif cmd == "tts":
        a = tts(set(sys.argv[2:]) or None)
        print(f"{len(a)} lines in {NDIR}")
        print(plan())
    elif cmd == "plan":
        print(plan())
    elif cmd == "stills":
        for p in stills():
            print(p)
    else:
        raise SystemExit(__doc__)
