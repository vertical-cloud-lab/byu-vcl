"""YouTube metadata for the two-year cut (twin/video/cut5.py; rounds 5 and later): title, description, tags, privacy
-> out/twin<R>/video/youtube_meta_twoyears.json.

    TWIN_VIDEO_ROUND=5 python -m twin.video.meta5          # from out/twin5/video/twoyears_record.json, else the plan

Nothing in the description is typed in: each paragraph is made of the cut's own lines as they are spoken, each of
which its module has already checked against the round's tables (figs5_labs.check_numbers, figs5_intro.check_numbers,
cut5.check_own, floorspace_cut, experiments.check_numbers), plus the replayed run's facts (cut5.facts) and the
atomizer footage's credits as the manifest gives them (exp_atomize.al_footage). The chapters are the cut's as built.

The round is the one switch. A preview is unlisted, says "(preview)" in its title, says which results will replace it,
and notifies no one: round 5, and round 6 while its rows are tier 1's baseline (like6.json basis.tier "1"), which
tier 1b replaces. The final video is public and notifies subscribers (notifySubscribers=True; PR 512). The uploader
takes both from this file. TWIN_VIDEO_PREVIEW=1 or 0 forces either; TWIN_VIDEO_PRIVACY overrides the privacy, and
anything but public notifies no one.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

from . import data as D
from . import meta as M



def _baseline() -> dict | None:
    """like<R>.json's basis while a round's rows are a baseline that later rows replace (round 6's tier 1), else None."""
    if D.ROUND < 6:
        return None
    try:
        b = json.loads((D.RES / f"like{D.ROUND}.json").read_text()).get("basis") or {}
    except (OSError, ValueError):
        return None
    return b if str(b.get("tier")) == "1" else None


BASELINE = _baseline()
PREVIEW = {"1": True, "0": False}.get(os.environ.get("TWIN_VIDEO_PREVIEW", ""),
                                     str(D.ROUND) == "5" or BASELINE is not None)
PR = int(os.environ.get("TWIN_VIDEO_PR", "512" if D.ROUND >= 6 else "428"))     # the PR each round's cut is built on
ISSUE = 425
OLD = "97BZNOI5V1w"                       # round 3b's cut, which changed seed partway through its replay
TAGS = M.TAGS + ["Kardex Shuttle", "MiR250", "UR12e", "narrated", "BOFN", "pKGFN", "CALPHAD", "Scheil",
                 "SEM", "floor space", "like for like"]
NAME = "youtube_meta_twoyears.json"


def privacy() -> str:
    return os.environ.get("TWIN_VIDEO_PRIVACY") or ("unlisted" if PREVIEW else "public")


def notify() -> bool:
    """Subscribers hear of the final video only: public, and not a preview."""
    return privacy() == "public" and not PREVIEW


def title() -> str:
    from . import cut5 as C5
    f = C5.facts()
    words = {"one year": "One simulated year", "two years": "Two simulated years"}.get(f["years"],
                                                                                     f"{f['years']} (simulated)")
    t = f"{words} of alloy discovery, from the day the money arrives: round {f['round']}"
    t += " (preview)" if PREVIEW else " (digital twin)"
    return t[:100]


def _lines() -> dict:
    """{id: text} of every line the cut speaks, as spoken."""
    from . import cut5 as C5
    out = {ln["id"]: ln["text"] for ln in C5.resolved()}
    for name in ("figs5_intro", C5.CARDS["labs"][0]):        # round 6's lab chapter is figs6_labs
        m, _ = C5._mod(name)
        if m is not None:
            out.update({ln["id"]: ln["text"] for ln in m.lines()})
    fc, _ = C5._mod("floorspace_cut")
    if fc is not None:
        out.update({"fs." + ln["id"]: ln["text"] for ln in fc.narration_lines()})
    ex, _ = C5._mod("experiments")
    if ex is not None:
        out.update({"exp." + ln["id"]: ln["text"] for ln in ex.script(write=False)})
    return out


def _say(L: dict, *ids) -> str:
    return " ".join(L[i] for i in ids if i in L)


def _previous() -> tuple:
    """(round, YouTube id) of the cut before this round's, as out/youtube.json records it: round 5's preview for round
    6. (None, None) when none is recorded."""
    try:
        rec = json.loads((D.HERE / "out" / "youtube.json").read_text())["videos"]
    except (OSError, ValueError, KeyError):
        return None, None
    for r in range(int(D.ROUND) - 1, 4, -1):
        got = rec.get(f"twin{r}/video/twoyears.mp4") or []
        if got:
            return r, got[-1]["id"]
    return None, None


def _changed() -> str:
    """Round 6 and later: what changed since the previous cut, as the changes card's own heads (figs5_intro), with the
    tag the card shows while the runs replayed are a baseline without the Dec 4 changes."""
    from . import figs5_intro as I
    r_prev, vid = _previous()
    def lc(h):                                       # "EBSD has ..." stays; "A routine ..." -> "a routine ..."
        w = h.split()[0]
        return h if len(w) > 1 and w.isupper() else h[:1].lower() + h[1:]
    heads = [I._fill(it[0]) for it in I.changes_items()]
    d4 = set(I.DEC4_HEADS.get(D.ROUND, ()))
    old = (f"round {r_prev}'s preview (https://www.youtube.com/watch?v={vid})" if vid else "the previous round's cut")
    out = f"What changed from {old}: " + "; ".join(lc(h) for i, h in enumerate(heads) if i not in d4) + "."
    if d4:
        out += " And the Dec 4 changes: " + "; ".join(lc(h) for i, h in enumerate(heads) if i in d4) + "."
        r6 = I._n().get("r6") or {}
        if r6 and not r6.get("dec4_all"):
            out += " " + r6["dec4_words"]
    return out


def footage_credits() -> str:
    """The aluminium runs the atomizing step shows, as the manifest names them: 'run 4yghtr (Al 6063) and ...'."""
    from . import exp_atomize as EA
    ft = EA.al_footage()
    runs, issues = [], []
    for beat in ("melt", "pour", "jar"):
        if beat in ft:
            c = ft[beat]["credit"]
            item = f"{c['run']} ({c['alloy']}, {c['day']})" if beat != "jar" else None
            if item and item not in runs:
                runs.append(item)
            if c["issue"] not in issues:
                issues.append(c["issue"])
    return " and ".join(runs) + (", " + ", ".join(issues) if issues else "")


def description(rec: dict, commit: str) -> str:
    from . import cut5 as C5
    f = C5.facts()
    L = _lines()
    head = ("A simulated benchmark, not lab results: two alloy-discovery campaigns replayed for "
            f"{f['years']} in a digital twin of BYU's Vertical Cloud Lab design, from the day the money arrives. "
            "FLAIME searches aluminium alloys for laser powder bed fusion, ONR copper alloys for blown-powder DED; "
            "they share one lab. Narrated by a synthetic voice: Kokoro v1.0 (open weights), its stock voice af_heart.")
    if PREVIEW and BASELINE is not None:
        head += (f" This is a preview made from round {f['round']}'s baseline runs (tier {BASELINE['tier']}), not its "
                 "results; the same cut will be re-rendered from the runs that replace them.")
    elif PREVIEW:
        head += (f" This is a preview made from round {f['round']}'s results; the same cut will be re-rendered from "
                 f"round {int(f['round']) + 1}'s.")
    pieces = [
        head,
        "The replay, one seed for its whole length: " + _say(L, "rep2", "rep5", "rep6"),
        "The two labs, like for like: " + _say(L, "lab2", "lab3", "lab4"),
        _say(L, "nw1", "nw2", "nw3", "nw4", "sh1", "sh2"),         # round 5's network lines; round 6's shared stations
        _say(L, "mon1", "mon2", "mon3", "why1"),
        "Floor space (design layouts, not built labs): " + _say(L, "fs.f8", "fs.f11", "fs.f12"),
        ("Real: the lab design and its 3-D model; the lab's own atomizer footage and powder photo, from its aluminium "
         f"runs {footage_credits()}; the search spaces in the two proposals; published prices. Simulated: every "
         "alloy, every measurement and every result. The atomizer's cycle and its crucibles are design targets, "
         "shown next to the lab's record. The heat-treatment profile drawn is illustrative."),
        (_changed() if D.ROUND >= 6 else
         f"What changed from round 3b's cut (https://www.youtube.com/watch?v={OLD}, whose replay changed seed "
         f"partway): one continuous replay of {f['years']} on one seed, both campaigns, from day 0 through the "
         "build-out; each experiment beside its data; floor space at matched capacity; aluminium footage for "
         "aluminium; counters that say what they count, and why a curve is flat; spending over time, not a budget "
         "bar."),
        (f"Code: https://github.com/{M.REPO}/tree/{commit}/vertical-lab/twin (the cut: twin/video/cut5.py; notes: "
         f"notes/twin_video.md)\nPR: https://github.com/{M.REPO}/pull/{PR}"),
    ]
    chap = "Chapters\n" + "".join(f"{M.stamp(t)} {ttl}\n" for t, ttl in M.chapters(rec))
    drop = [5, 7]                          # what a long description gives up first: floor space, then what changed
    keep = list(pieces)                    # (the video and the PR say both)

    def join(ps):
        return "\n\n".join(p for p in ps if p) + "\n\n" + chap
    out = join(keep)
    while len(out.encode()) > M.DESC_BYTES and drop:
        keep[drop.pop(0)] = None
        out = join(keep)
    if len(out.encode()) > M.DESC_BYTES:
        raise SystemExit(f"the description is {len(out.encode())} bytes, over {M.DESC_BYTES}")
    return out


def write(rec: dict) -> dict:
    if BASELINE is not None and not PREVIEW:
        raise SystemExit(f"round {D.ROUND}'s rows are tier {BASELINE['tier']}'s baseline, not results: the final video "
                         "waits for the rows that replace them (TWIN_VIDEO_PREVIEW=0 cannot publish a baseline)")
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=D.HERE).stdout.strip()
    meta = dict(title=title(), description=description(rec, commit), tags=TAGS, categoryId="28",
                privacy=privacy(), notifySubscribers=notify(), file=rec.get("file"), seconds=rec.get("seconds"),
                chapters=[dict(stamp=M.stamp(t), title=ttl) for t, ttl in M.chapters(rec)], commit=commit,
                round=str(D.ROUND), preview=PREVIEW, baseline=BASELINE, replay=rec.get("replay"), issue=ISSUE,
                pr=PR)
    D.VID.mkdir(parents=True, exist_ok=True)
    (D.VID / NAME).write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    return meta


if __name__ == "__main__":
    from . import cut5 as C5
    p = D.VID / f"{C5.NAME}_record.json"
    rec = json.loads(p.read_text()) if p.exists() else C5.plan_record()
    m = write(rec) if p.exists() else dict(title=title(), description=description(rec, "HEAD"))
    print(m["title"], f"({len(m['title'])} characters)")
    print(m["description"])
    print(len(m["description"].encode()), "bytes")
