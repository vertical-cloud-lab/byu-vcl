"""Round 21, part 4 (#303, PR #318): where each shot of the highlight and of the one-minute overview falls in round 21's
own clip files and in its long-form (x6InOLb7cOE), so both can be recut from the kept files rather than a YouTube copy.

The highlight's last edition (2026-12-01, q08kX-WFmWQ) timed its shots in round 18's long-form; the overview's
(2026-12-02, RR4JHfYZnk0) in round 19's. Each time is carried the way r18_highlight_map.py and r19_highlight_map.py
carry one: the part of the old long-form it lies in (its out/longform.json at R18_COMMIT or R19_COMMIT), the step under
it in the render that part used (that render's sub-step JSON, out/clean/<clip>.json, at the commit of the round that drew
it), the same step (same caption and label, same occurrence: `match_sub`) in round 21's render (this branch's
out/clean/<clip>.json), and the same distance into it. Round 21 drew every clip these shots use again (M1, M2, V3, V5),
so every alloy, atomizer, safety and floor shot goes through its sub-steps.

Each row then names the kept file (r21/<run>/<clip>.mp4 in byu-vcl/vertical-lab-renders, its sha256 from
out/r21<run>.json, as out/longform_provenance.md lists it) and the frames: the first and last frame of the shot and the
still, at the clip's own rate (15 fps but for vlm_coupling's 30), and the same moments in round 21's long-form (the
part's start in out/longform.json plus the offset).

    python3 r21_highlight_map.py              # -> out/r21_highlight_map.json and two markdown tables
    python3 r21_highlight_map.py check        # each shot's frames against the old edition's still and the long-form
    python3 r21_highlight_map.py recheck      # the long-form half again, allowing a frame or two of slip at a cut,
                                              # and out/r21_highlight_old_vs_new.png (the low old-still scores, seen)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import r18_highlight_map as M

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CACHE = Path(os.environ.get("HIGHLIGHT_CACHE", "/tmp/vertical_lab_highlight"))
R18_COMMIT = "f6153c0b"           # round 18's long-form build (ivSOQAFFWHM): the highlight's 2026-12-01 times
R19_COMMIT = "0b3a493"            # round 19's (IGm5YZ55c0I): the overview's 2026-12-02 times
LONGFORM_ID = "x6InOLb7cOE"       # round 21's long-form, kept as r21/v5/vertical_lab_longform.mp4
# the commit whose out/clean/<clip>.json describes a render under each folder
FOLDER_COMMIT = {"out/r19/": R19_COMMIT, "out/r18/": R18_COMMIT, "out/r17/": M.R17_COMMIT, "out/r16/": M.R16_COMMIT,
                 "out/r15/": M.R15_COMMIT}
# The 2026-12-01 highlight's shots in round 18's long-form (highlight.py at this commit's parent: its SHOTS), and the
# 2026-12-02 overview's in round 19's (highlight_overview.py's SHOTS). The twin's shots and the real footage are not
# in a long-form, and the overview's closing render is its own file: those are listed in `extra`.
HL_OLD = dict(edition="2026-12-01", source="r18", commit=R18_COMMIT, video="ivSOQAFFWHM",
              stills=OUT / "highlight" / "2026-12-01" / "stills")
OV_OLD = dict(edition="2026-12-02-overview", source="r19", commit=R19_COMMIT, video="IGm5YZ55c0I",
              stills=OUT / "highlight" / "2026-12-02-overview" / "stills")


def old_shots() -> tuple[list[dict], list[dict]]:
    """The two editions' shots as they were cut: the highlight's (round 18's times) from its highlight.json, the
    overview's (round 19's) from its overview.json, each with its still's file."""
    hl = json.loads((OUT / "highlight" / "2026-12-01" / "highlight.json").read_text())
    ov = json.loads((OUT / "highlight" / "2026-12-02-overview" / "overview.json").read_text())
    a = [dict(cut="highlight", key=p["part"], title=p.get("chapter"), src=p.get("src"),
              t0=p["src_s"][0], t1=p["src_s"][1], still=p["still_src_s"], still_file=p.get("still"),
              band_top=p.get("band_top"))
         for p in hl["parts"] if p.get("src") == "r18" and p.get("src_s")]
    b = [dict(cut="overview", key=p["part"], title=p.get("title"), src="r19",
              t0=p["src_s"][0], t1=p["src_s"][1], still=p["still_src_s"], still_file=p.get("still"))
         for p in ov["parts"] if p.get("src_s")]
    return a, b


def manifests() -> dict:
    """clip name -> (run, rel, entry) of the kept file round 21's long-form uses, as out/longform_provenance.md names
    it ("round 21 M1: r21/m1/alloy_charge.mp4 ... (sha256 101ba1f0847e)"), with its entry in out/r21<run>.json. The
    provenance, not the latest run: V4's files of the same names are short test renders the long-form doesn't use."""
    import re
    out = {}
    prov = (OUT / "longform_provenance.md").read_text()
    for run, rel, sha in re.findall(r"round 21 \w+: r21/(\w+)/(\S+\.mp4) in \S+ \(sha256 ([0-9a-f]{12})\)", prov):
        man = OUT / f"r21{run}.json"
        if not man.exists():                  # V2 (corrosion clips) has no manifest on this branch; no shot uses it
            continue
        e = json.loads(man.read_text())["files"][rel]
        if not e["sha256"].startswith(sha):
            raise SystemExit(f"{rel}: out/r21{run}.json has {e['sha256'][:12]}, the provenance {sha}")
        out[Path(rel).stem] = (run, rel, e)
    return out


def carry(t: float, m_old: dict, m21: dict, default_commit: str) -> dict | None:
    """One time in an old long-form -> round 21's part, the offset in it, and how the step was matched."""
    p_old = M.part_at(m_old, t)
    if p_old is None:
        return None
    off = t - p_old["start_s"]
    p21 = next((p for p in m21["parts"] if p["kind"] == p_old["kind"] and M.stem(p) == M.stem(p_old)
                and p.get("chapter") == p_old.get("chapter")), None) or \
        next((p for p in m21["parts"] if p["kind"] == p_old["kind"] and M.stem(p) == M.stem(p_old)), None)
    if p21 is None:
        return None
    src_old, src21 = p_old.get("src") or "", p21.get("src") or ""
    how = "the same offset (no sub-steps to match)"
    if p_old["kind"] == "mp4" and "out/r21/" in src21:
        c_old = next((c for f, c in FOLDER_COMMIT.items() if f in src_old), default_commit)
        s_old, f_old = M.subs_of(src_old, c_old)
        s21, f21 = M.subs_of(src21, None)
        # sub-steps that don't describe the old part's frames are no guide: round 18's prep left no out/clean JSON,
        # and its out/alloy_prep.json is a 6 fps draft's (302.67 s against the part's 281.6 s)
        if s_old and abs((s_old[-1]["end_frame"] + 1) / f_old - p_old["seconds"]) > 0.1:
            n21 = (s21[-1]["end_frame"] + 1) / f21 if s21 else 0.0
            how = (f"the same offset: the old render's sub-steps aren't on record (the JSON at {c_old} is "
                   f"{(s_old[-1]['end_frame'] + 1) / f_old:.2f} s at {f_old:g} fps against the part's "
                   f"{p_old['seconds']:.2f} s); round 21's render is {n21:.2f} s")
            return dict(part=p21, off=off, how=how, src_old=src_old, part_old=p_old)
        i = next((j for j, sb in enumerate(s_old) if sb["start_frame"] / f_old <= off < (sb["end_frame"] + 1) / f_old),
                 None)
        j = M.match_sub(s_old, i, s21) if i is not None else None
        if j is not None:
            d = off - s_old[i]["start_frame"] / f_old
            off = min(s21[j]["start_frame"] / f21 + d, (s21[j]["end_frame"] + 1) / f21 - 0.05)
            how = (f"sub-step {i} -> {j} ({s21[j]['label']}: {(s21[j].get('caption') or '')[:60]})"
                   + (f", {d:.2f} s in" if d else ""))
        else:
            how = "no sub-step match; the same offset"
    return dict(part=p21, off=off, how=how, src_old=src_old, part_old=p_old)


def main() -> list[dict]:
    m18 = M.git_json(R18_COMMIT, "out/longform.json")
    m19 = M.git_json(R19_COMMIT, "out/longform.json")
    m21 = json.loads((OUT / "longform.json").read_text())
    kept = manifests()
    hl, ov = old_shots()
    rows = []
    for s in hl + ov:
        m_old, commit = (m18, R18_COMMIT) if s["cut"] == "highlight" else (m19, R19_COMMIT)
        row = dict(s)
        for k in ("t0", "t1", "still"):
            c = carry(s[k], m_old, m21, commit)
            if c is None:
                row[f"{k}_21"] = None
                continue
            p = c["part"]
            row[f"{k}_off"] = round(c["off"], 4)
            row[f"{k}_21"] = round(p["start_s"] + c["off"], 3)
            row.setdefault("matched_by", {})[k] = c["how"]
            row["clip"] = M.stem(p)
            row["part_start_21"] = p["start_s"]
            row["part_seconds_21"] = p["seconds"]
            row["old_src"] = c["src_old"]
            row["old_part_start"] = c["part_old"]["start_s"]
        name = row.get("clip")
        if name in kept:
            run, rel, e = kept[name]
            fps = float(e.get("fps") or 15)
            row.update(run=run, file=f"r21/{run}/{rel}", sha256=e["sha256"], fps=fps, frames_total=e.get("frames"),
                       hf_revision=(e.get("hf") or {}).get("revision"))
            for k in ("t0", "t1", "still"):
                if row.get(f"{k}_off") is not None:
                    row[f"{k}_frame"] = int(round(row[f"{k}_off"] * fps))
        rows.append(row)
    (OUT / "r21_highlight_map.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    return rows


# ===================================================================================================== checks
def _ffmpeg_gray(path: Path, t0: float, n: int, fps: float, size=(320, 180), crop_h: int | None = None):
    """n gray frames from t0 at the file's own rate (no resampling), each downscaled; the top crop_h rows only."""
    import numpy as np
    vf = []
    if crop_h:
        vf.append(f"crop=iw:{crop_h}:0:0")
    vf.append(f"scale={size[0]}:{size[1]}:flags=area,format=gray")
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.4f}", "-i", str(path), "-frames:v", str(n),
                        "-vf", ",".join(vf), "-f", "rawvideo", "-"], capture_output=True, check=True)
    k = len(r.stdout) // (size[0] * size[1])
    return np.frombuffer(r.stdout[:k * size[0] * size[1]], np.uint8).reshape(k, size[1], size[0]).astype(np.float32)


def _gray_png(path: Path, size=(320, 180), crop_h: int | None = None):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("L")
    if crop_h:
        im = im.crop((0, 0, im.width, crop_h))
    return np.asarray(im.resize(size, Image.BOX), np.float32)


def check(rows: list[dict] | None = None, window_s: float = 3.0) -> list[dict]:
    """For each shot: (1) the old edition's still (its picture above the band, from YouTube's copy of the old
    long-form) against round 21's clip file, frame by frame within window_s of the carried still: where the best match
    lies, in clip frames, and how alike (PSNR of 320 x 180 gray, which a re-render with changed props and a YouTube
    encode both pull down; the lag is the test); (2) round 21's long-form (the kept file) at the shot's first frame,
    still and last frame against the clip file at the same moments, full frame: the long-form plays the file frame for
    frame, so these should be 30 dB or more. Writes out/r21_highlight_check.json."""
    import numpy as np
    rows = rows or json.loads((OUT / "r21_highlight_map.json").read_text())
    lf = CACHE / "r21" / "v5" / "vertical_lab_longform.mp4"
    out = []
    for r in rows:
        if not r.get("file"):
            continue
        clip = CACHE / "r21" / r["file"].split("/", 1)[1]
        fps = r["fps"]
        crop = 590                                          # above every band (the highest rule is at 596)
        rec = dict(cut=r["cut"], key=r["key"], file=r["file"])
        old_still = (HL_OLD if r["cut"] == "highlight" else OV_OLD)["stills"] / Path(r["still_file"]).name
        if old_still.exists():
            ref = _gray_png(old_still, crop_h=crop)
            n = int(2 * window_s * fps) + 1
            t_start = max(0.0, r["still_off"] - window_s)
            fr = _ffmpeg_gray(clip, t_start, n, fps, crop_h=crop)
            mse = ((fr - ref[None]) ** 2).mean(axis=(1, 2))
            best = int(np.argmin(mse))
            f_best = int(round(t_start * fps)) + best
            rec.update(old_still=str(old_still.relative_to(HERE)), still_frame=r["still_frame"], best_frame=f_best,
                       lag_frames=f_best - r["still_frame"],
                       best_psnr_db=round(float(10 * np.log10(255 ** 2 / max(mse[best], 1e-6))), 1),
                       at_carried_psnr_db=round(float(10 * np.log10(
                           255 ** 2 / max(mse[min(len(mse) - 1, r['still_frame'] - int(round(t_start * fps)))], 1e-6))), 1))
        vals = []
        for k in ("t0", "still", "t1"):
            off = r[f"{k}_off"] - (0.5 / fps if k == "t1" else 0.0)
            a = _ffmpeg_gray(lf, r["part_start_21"] + off, 1, 30, size=(640, 360))[0]
            b = _ffmpeg_gray(clip, off, 1, fps, size=(640, 360))[0]
            mse = float(((a - b) ** 2).mean())
            vals.append(round(10 * float(np.log10(255 ** 2 / max(mse, 1e-6))), 1))
        rec["longform_psnr_db"] = vals
        rec["longform_ok"] = min(vals) >= 30.0
        out.append(rec)
        print(f"{r['cut']:9s} {r['key']:13s} {r['file']:28s} still f{r['still_frame']:5d}  "
              f"old still best at {rec.get('lag_frames', '-'):>3} fr ({rec.get('best_psnr_db', '-')} dB, "
              f"{rec.get('at_carried_psnr_db', '-')} at the carried frame)  long-form {vals}", flush=True)
    (OUT / "r21_highlight_check.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def recheck(lag: int = 4) -> list[dict]:
    """The long-form half of check(), done again so that a one-frame slip can't pass for a wrong time: for each shot's
    first frame, still and last frame, the clip file's frame against the long-form's frames up to `lag` frames (at 30
    fps) either side of the carried moment, above the band (top 590 rows, where neither the long-form's band nor the
    cut's falls). A frame at a camera cut fails a single-frame test if the two sides round the instant differently;
    the best match and its lag say whether the time is right. Adds longform_best to out/r21_highlight_check.json."""
    import numpy as np
    rows = json.loads((OUT / "r21_highlight_map.json").read_text())
    chk = {(c["cut"], c["key"]): c for c in json.loads((OUT / "r21_highlight_check.json").read_text())}
    lf = CACHE / "r21" / "v5" / "vertical_lab_longform.mp4"
    size, crop = (640, 295), 590
    for r in rows:
        if not r.get("file"):
            continue
        clip = CACHE / "r21" / r["file"].split("/", 1)[1]
        fps = r["fps"]
        best = []
        for k in ("t0", "still", "t1"):
            off = r[f"{k}_off"] - (0.5 / fps if k == "t1" else 0.0)
            b = _ffmpeg_gray(clip, off, 1, fps, size=size, crop_h=crop)[0]
            a = _ffmpeg_gray(lf, r["part_start_21"] + off - lag / 30, 2 * lag + 1, 30, size=size, crop_h=crop)
            mse = ((a - b[None]) ** 2).mean(axis=(1, 2))
            i = int(np.argmin(mse))
            best.append(dict(at=k, psnr_db=round(float(10 * np.log10(255 ** 2 / max(mse[i], 1e-6))), 1),
                             lag_frames=i - lag,
                             at_zero_db=round(float(10 * np.log10(255 ** 2 / max(mse[min(lag, len(mse) - 1)], 1e-6))), 1)))
        c = chk[(r["cut"], r["key"])]
        c["longform_best"] = best
        # right if the long-form's frame at the carried moment already matches, or the best match is at most two
        # long-form frames (67 ms) away; in a still stretch every frame matches and the best lag means nothing
        c["longform_best_ok"] = all(x["at_zero_db"] >= 30.0 or (x["psnr_db"] >= 30.0 and abs(x["lag_frames"]) <= 2)
                                    for x in best)
        print(f"{r['cut']:9s} {r['key']:13s} " + "  ".join(f"{x['at']} {x['psnr_db']:5.1f} dB at {x['lag_frames']:+d} "
                                                      f"({x['at_zero_db']:5.1f} at 0)" for x in best)
              + ("" if c["longform_best_ok"] else "   <-- check"), flush=True)
    (OUT / "r21_highlight_check.json").write_text(json.dumps(list(chk.values()), indent=1) + "\n")
    return list(chk.values())


def old_vs_new(below_db: float = 26.0) -> Path:
    """The old edition's still beside the new one, for each shot whose old still matched round 21's clip by less than
    below_db (check()'s best PSNR): a low score from changed props or text looks different from a wrong moment.
    -> out/r21_highlight_old_vs_new.png"""
    from PIL import Image, ImageDraw
    chk = json.loads((OUT / "r21_highlight_check.json").read_text())
    rows = {(r["cut"], r["key"]): r for r in json.loads((OUT / "r21_highlight_map.json").read_text())}
    new_dir = {"highlight": OUT / "highlight" / "2026-12-06" / "stills",
               "overview": OUT / "highlight" / "2026-12-06-overview" / "stills"}
    pick = [c for c in chk if c.get("best_psnr_db", 99) < below_db]
    w, h = 480, 270
    sheet = Image.new("RGB", (2 * w + 10, len(pick) * (h + 24)), "white")
    d = ImageDraw.Draw(sheet)
    for i, c in enumerate(pick):
        new = next(iter(sorted(new_dir[c["cut"]].glob(f"*_{c['key']}.png"))))
        y = i * (h + 24)
        d.text((4, y + 4), f"{c['cut']} {c['key']} ({rows[(c['cut'], c['key'])]['file']}): left, the old still "
                           f"({Path(c['old_still']).parent.parent.name}); right, the new ({new.name}); old still best "
                           f"{c['best_psnr_db']} dB at {c['lag_frames']:+d} frames", fill="black")
        sheet.paste(Image.open(HERE / c["old_still"]).convert("RGB").resize((w, h)), (0, y + 20))
        sheet.paste(Image.open(new).convert("RGB").resize((w, h)), (w + 10, y + 20))
    out = OUT / "r21_highlight_old_vs_new.png"
    sheet.quantize(256, dither=Image.Dither.NONE).save(out, optimize=True)      # flat renders: 256 colors suffice
    return out


def table(rows: list[dict], cut: str) -> str:
    lines = ["| Shot | Kept file (sha256) | Frames (fps): first-last, still | In x6InOLb7cOE | "
             f"Was ({'round 18' if cut == 'highlight' else 'round 19'}) | Matched by |",
             "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        if r["cut"] != cut:
            continue
        when = f"{M.stamp(r['t0_21'])}-{M.stamp(r['t1_21'])}" if r.get("t0_21") is not None else "-"
        fr = (f"{r['t0_frame']}-{r['t1_frame'] - 1}, {r['still_frame']} ({r['fps']:g})" if r.get("t0_frame") is not None
              else "-")
        how = (r.get("matched_by") or {}).get("t0", "-")
        lines.append(f"| `{r['key']}` | `{r.get('file', '-')}` ({(r.get('sha256') or '')[:12]}) | {fr} | {when} | "
                     f"{r['t0']}-{r['t1']} | {how} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"]:
        check()
        recheck()
    elif sys.argv[1:2] == ["recheck"]:
        recheck()
        print(old_vs_new())
    else:
        rows = main()
        print(table(rows, "highlight"))
        print()
        print(table(rows, "overview"))
