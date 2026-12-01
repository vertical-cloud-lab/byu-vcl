"""Round 19 (#303, PR #318): where each of the highlight's shots (PR #390, highlight.py's SHOTS) falls in round 19's
long-form, for safety/handoffs.md. PR #390's branch is not touched (it is being recut from round 18's video in its own
thread).

Round 18 carried every shot from round 16's long-form into its own (r18_highlight_map.py, out/r18_highlight_map.json:
t0_18, t1_18, still_18). This carries those times on into round 19's: a shot's time lies in one of round 18's parts
(round 18's out/longform.json, at R18_COMMIT); round 19's part with the same clip and chapter is found in this round's
out/longform.json. Where round 19 took the clip back out of round 18's video (out/r18/), its frames are round 18's, so
the offset is kept. Where the clip was drawn again this round (out/r19/: the turnaround, floor cleaning, the machining
cell, the finale), the moment is carried by its sub-step: the step under the old time in the render round 18's video
used (its sub-step JSON at the commit of the round that drew it), the same step (same caption and label, same
occurrence) in this round's render (out/clean/<clip>.json), and that part's start. A still or card keeps its offset.

    python3 r19_highlight_map.py      # -> out/r19_highlight_map.json and a markdown table
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import r18_highlight_map as M

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
R18_COMMIT = "f6153c0b"           # round 18's long-form build (its out/longform.json; uploaded as ivSOQAFFWHM)
# the commit whose out/clean/<clip>.json describes the frames of a part round 18's long-form took from that folder
FOLDER_COMMIT = {"out/r18/": "f6153c0b", "out/r17/": M.R17_COMMIT, "out/r16/": M.R16_COMMIT, "out/r15/": M.R15_COMMIT}


def main() -> list[dict]:
    m18 = M.git_json(R18_COMMIT, "out/longform.json")
    m19 = json.loads((OUT / "longform.json").read_text())
    prev = json.loads((OUT / "r18_highlight_map.json").read_text())
    rows = []
    for s in prev:
        row = {k: s.get(k) for k in ("key", "title", "t0_18", "t1_18", "still_18")}
        for k in ("t0", "t1", "still"):
            t = s.get(f"{k}_18")
            if t is None:
                continue
            p18 = M.part_at(m18, t)
            if p18 is None:
                row[f"{k}_19"] = None
                continue
            off = t - p18["start_s"]
            p19 = next((p for p in m19["parts"] if p["kind"] == p18["kind"] and M.stem(p) == M.stem(p18)
                        and p.get("chapter") == p18.get("chapter")), None) or \
                next((p for p in m19["parts"] if p["kind"] == p18["kind"] and M.stem(p) == M.stem(p18)), None)
            if p19 is None:
                row[f"{k}_19"] = None
                continue
            src18, src19 = p18.get("src") or "", p19.get("src") or ""
            row["matched_by"] = "the same offset in the same frames (cut from round 18's video)"
            if p18["kind"] == "mp4" and "out/r19/" in src19:
                c18 = next((c for f, c in FOLDER_COMMIT.items() if f in src18), R18_COMMIT)
                s18, f18 = M.subs_of(src18, c18)
                s19, f19 = M.subs_of(src19, None)
                i = next((j for j, sb in enumerate(s18) if sb["start_frame"] / f18 <= off < (sb["end_frame"] + 1) / f18),
                         None)
                j = M.match_sub(s18, i, s19) if i is not None else None
                if j is not None:
                    d = off - s18[i]["start_frame"] / f18
                    off = min(s19[j]["start_frame"] / f19 + d, (s19[j]["end_frame"] + 1) / f19 - 0.05)
                    row["matched_by"] = (f"sub-step {i} -> {j} ({s19[j]['label']}: "
                                         f"{(s19[j].get('caption') or '')[:50]})")
                else:
                    row["matched_by"] = "drawn again; no sub-step match, the same offset"
            row[f"{k}_19"] = round(p19["start_s"] + off, 2)
            row["clip"] = M.stem(p19)
            row["render"] = ("round 19" if "out/r19/" in src19 else
                             "round 18's video" if "out/r18/" in src19 else "earlier")
            row["render_18"] = ("round 18" if "out/r18/" in src18 else "round 17" if "out/r17/" in src18 else
                                "round 16 (recovered)" if "out/r16/" in src18 else "earlier")
        rows.append(row)
    (OUT / "r19_highlight_map.json").write_text(json.dumps(rows, indent=1) + "\n")
    return rows


if __name__ == "__main__":
    rows = main()
    print("| Shot (`SHOTS` key) | Clip in round 19's long-form | Its frames | Round 18: t0-t1 (still) | "
          "**Round 19: t0-t1 (still)** | Matched by |")
    print("| --- | --- | --- | --- | --- | --- |")
    for r in rows:
        t0, t1, st = r.get("t0_19"), r.get("t1_19"), r.get("still_19")
        when = f"**{t0}-{t1} ({st})**, {M.stamp(t0).split('.')[0]}" if t0 is not None else "-"
        frames = ("round 19's render" if r.get("render") == "round 19" else
                  f"{r.get('render_18', '-')}'s, cut from round 18's video")
        print(f"| `{r['key']}` ({r['title']}) | `{r.get('clip', '-')}` | {frames} | "
              f"{r.get('t0_18', '-')}-{r.get('t1_18', '-')} ({r.get('still_18', '-')}) | {when} | "
              f"{r.get('matched_by', '-')} |")
    sys.exit(0)
