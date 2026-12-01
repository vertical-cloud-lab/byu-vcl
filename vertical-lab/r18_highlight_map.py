"""Round 18 (#303, PR #318): where each of the highlight's shots (PR #390, highlight.py's SHOTS, timed in round 16's
long-form) falls in round 18's long-form, for safety/handoffs.md. PR #390's branch is not touched.

A shot's time in round 16's video lies in one of its parts (round 16's out/longform.json, at R16_COMMIT). For a clip, the
moment is found by its sub-step in that render (its sub-step JSON as round 16 committed it) and carried to the same
sub-step of the render round 18's long-form uses (this round's out/clean/<clip>.json for a clip drawn again; round 17's
for one of its renders; round 16's own for a clip whose frames are round 16's), then to that part's start in round 18's
out/longform.json. A still or card keeps its offset.

    python3 r18_highlight_map.py /path/to/highlight.py      # -> out/r18_highlight_map.json and a markdown table
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
R16_COMMIT, R17_COMMIT = "c59d73ad", "66ca58ee"
R16_VIDEO = "YWbplBXPC84"


def git_json(commit: str, rel: str):
    r = subprocess.run(["git", "show", f"{commit}:./{rel}"], capture_output=True, text=True, cwd=HERE)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def shots(path: Path) -> list[dict]:
    src = path.read_text()
    out = []
    for m in re.finditer(r'dict\(key="(\w+)"[^)]*?src="(\w+)"(.*?)\)(?=,\s*\n\s*(?:#|dict|\]))', src, re.S):
        key, s, body = m.group(1), m.group(2), m.group(3)
        if s != "r16":
            continue
        g = {k: float(v) for k, v in re.findall(r"\b(t0|t1|still)=([0-9.]+)", body)}
        title = re.search(r'title="([^"]+)"', body)
        out.append(dict(key=key, title=title.group(1) if title else key, **g))
    return out


def part_at(meta: dict, t: float) -> dict | None:
    for p in meta["parts"]:
        if p["start_s"] <= t < p["start_s"] + p["seconds"]:
            return p
    return None


def stem(p: dict) -> str:
    return Path(p.get("src") or "").stem


def subs_of(src: str, commit: str | None) -> tuple[list, float]:
    """The sub-steps and frame rate of the render a long-form part was built from."""
    name = Path(src).stem
    cand = []
    if commit is None:
        cand = [OUT / "clean" / f"{name}.json", OUT / f"{name}.json"]
        for c in cand:
            if c.exists():
                m = json.loads(c.read_text())
                if m.get("substeps"):
                    return m["substeps"], float(m.get("fps", 30))
        return [], 30.0
    for rel in (f"out/clean/{name}.json", f"out/{name}.json"):
        m = git_json(commit, rel)
        if m and m.get("substeps"):
            return m["substeps"], float(m.get("fps", 30))
    return [], 30.0


def main(hl: Path) -> list[dict]:
    m16 = git_json(R16_COMMIT, "out/longform.json")
    m18 = json.loads((OUT / "longform.json").read_text())
    rows = []
    for s in shots(hl):
        row = dict(s)
        for k in ("t0", "t1", "still"):
            if k not in s:
                continue
            t = s[k]
            p16 = part_at(m16, t)
            if p16 is None:
                row[f"{k}_18"] = None
                continue
            off = t - p16["start_s"]
            p18 = next((p for p in m18["parts"] if p["kind"] == p16["kind"] and stem(p) == stem(p16)
                        and p.get("chapter") == p16.get("chapter")), None) or \
                next((p for p in m18["parts"] if p["kind"] == p16["kind"] and stem(p) == stem(p16)), None)
            if p18 is None:
                row[f"{k}_18"] = None
                continue
            src18 = p18.get("src") or ""
            if p16["kind"] == "mp4" and "out/r18/" in src18:
                s16, f16 = subs_of(p16["src"], R16_COMMIT)
                s18, f18 = subs_of(src18, None)
                i = next((j for j, sb in enumerate(s16) if sb["start_frame"] / f16 <= off < (sb["end_frame"] + 1) / f16),
                         None)
                if i is not None and i < len(s18) and s18[i]["label"] == s16[i]["label"]:
                    d = off - s16[i]["start_frame"] / f16
                    off = min(s18[i]["start_frame"] / f18 + d, (s18[i]["end_frame"] + 1) / f18 - 0.05)
                    row["matched_by"] = f"sub-step {i} ({s18[i]['label']})"
            elif p16["kind"] == "mp4" and "out/r17/" in src18:
                s16, f16 = subs_of(p16["src"], R16_COMMIT)
                s17, f17 = subs_of(src18, R17_COMMIT)
                i = next((j for j, sb in enumerate(s16) if sb["start_frame"] / f16 <= off < (sb["end_frame"] + 1) / f16),
                         None)
                if i is not None and i < len(s17) and s17[i]["label"] == s16[i]["label"]:
                    d = off - s16[i]["start_frame"] / f16
                    off = min(s17[i]["start_frame"] / f17 + d, (s17[i]["end_frame"] + 1) / f17 - 0.05)
                    row["matched_by"] = f"sub-step {i} ({s17[i]['label']}), round 17's render"
            row[f"{k}_18"] = round(p18["start_s"] + off, 2)
            row["clip"] = stem(p18)
            row["render"] = ("round 18" if "out/r18/" in src18 else "round 17" if "out/r17/" in src18 else
                             "round 16 (recovered)" if "out/r16/" in src18 else "earlier")
        rows.append(row)
    (OUT / "r18_highlight_map.json").write_text(json.dumps(rows, indent=1) + "\n")
    return rows


def stamp(t):
    return f"{int(t // 60)}:{t % 60:05.2f}" if t is not None else "-"


if __name__ == "__main__":
    rows = main(Path(sys.argv[1]))
    print("| Shot | Clip | Render | Round 16: t0-t1, still | Round 18: t0-t1, still |")
    print("| --- | --- | --- | --- | --- |")
    for r in rows:
        print(f"| `{r['key']}` ({r['title']}) | `{r.get('clip', '-')}` | {r.get('render', '-')} | "
              f"{r.get('t0', '-')}-{r.get('t1', '-')}, {r.get('still', '-')} | "
              f"{r.get('t0_18', '-')}-{r.get('t1_18', '-')}, {r.get('still_18', '-')} |")
