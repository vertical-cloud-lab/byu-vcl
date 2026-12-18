#!/usr/bin/env python3
"""Speak v3's narration (shots_v3.json) and write narration_v3.wav, narration_v3.srt, and each line's spoken start
and end (and the word times the overlays key on, "cues") back into shots_v3.json.

    python3 narrate_v3.py              # cringe check, speak (cached), place, check, mix, write
    python3 narrate_v3.py --check      # only the cringe check and the placement check

v2's voice and rules (narrate_v2.py): Kokoro v1.0 af_heart, speed 0.96; every line must score below zero on
``cringe-filter score -c any`` with no ``lint`` findings; every line ends at least 0.5 s before its shot does; the
mix goes to -16 LUFS integrated, -1.5 dBTP. Placement:

* a line v3 keeps from v2 starts where v2's did, moved through the time map (timemap_v3.from_v2), so it lands on the
  same picture it did in v2;
* a new or changed line starts at its anchor (shots_v3.json), or 0.25 s after the line before;
* L6b's line is placed so that the pause after "break" starts as the bar breaks (v2's 114.1 s, v3's 118.7 s), as v2
  timed the break to the word.

H1a's footage sound (footage_v3.json ``audio``), when there is a file, goes under the mix from H1a's start at its own
level, ducked by ``duck_db`` while the narration speaks over it (the narration's first line starts 8 s in).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "video-dec18-v2"
for _p in (str(V2), str(HERE.parent / "video-dec18"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import narrate_v2 as NV2  # noqa: E402  (cringe(), srt_rows(); it sets v1's narrate SAY / IPA)
import timemap_v3 as TM  # noqa: E402

N = NV2.N
N.CACHE = Path(tempfile.gettempdir()) / "video_dec18_v3_tts"
SHOTS = HERE / "shots_v3.json"
V2SHOTS = V2 / "shots_v2.json"
import footage_v3 as FV  # noqa: E402

FOOT = FV.SPEC
GAP, MARGIN = 0.25, 0.5
TARGET_LUFS, TARGET_TP = -16.0, -2.0                 # -2.0 before AAC, so the cut stays under -1.5 dBTP after it
OUT_SR, SR = 48000, N.SR
BREAK_T3 = TM.from_v2(114.1, "L6b")          # the bar breaks (program_v2.pull_state: tau 2.3 s after 111.8 s)

# v3's own lines (new or changed from v2), by shot: (text, anchor, the shot whose end bounds it), from the storyboard's
# NEW_LINES (one place for the words); L6b's line is placed on the break and may run on into L6c
import storyboard_v3 as SB  # noqa: E402

NEW = {sid: [(text, "break" if sid == "L6b" else anchor, "L6c" if sid == "L6b" else sid) for anchor, text in lines]
       for sid, lines in SB.NEW_LINES.items()}


def v2_lines():
    """v2's spoken lines {text: (v2 start, v2 end)}."""
    d = json.loads(V2SHOTS.read_text())
    return {n["text"]: (n["start"], n["end"]) for s in d["shots"] for n in s["narration"]}


def lines():
    """Every v3 line in order: dict(shot, bound, text, anchor, v2_start)."""
    d = json.loads(SHOTS.read_text())
    v2 = v2_lines()
    span = {s["id"]: (s["start"], s["end"]) for s in d["shots"]}
    out = []
    for s in d["shots"]:
        if s["id"] in NEW:
            for text, anchor, bound in NEW[s["id"]]:
                out.append(dict(shot=s["id"], bound=bound, s_end=span[bound][1], text=text, anchor=anchor,
                                v2_start=None))
            continue
        for n in s.get("narration", []):
            v = v2.get(n["text"])
            out.append(dict(shot=s["id"], bound=s["id"], s_end=s["end"], text=n["text"], anchor=n["anchor"],
                            v2_start=v[0] if v else None))
    return out                                       # shots in order, each shot's lines in order


def pause_after(y, word_frac, sr=SR, min_len=0.12):
    """The start (s into y) of the longest pause of at least min_len within +-0.6 s of word_frac of the line."""
    hop = sr // 100
    n = len(y) // hop
    env = np.sqrt((y[: n * hop].reshape(n, hop) ** 2).mean(1))
    quiet = env < 0.03 * float(env.max())
    c = int(word_frac * len(y) / hop)
    best = None
    j = max(0, c - 60)
    while j < min(n, c + 60):
        if quiet[j]:
            e = j
            while e < n and quiet[e]:
                e += 1
            if e - j >= int(min_len * 100) and (best is None or e - j > best[1] - best[0]):
                best = (j, e)
            j = e
        else:
            j += 1
    return None if best is None else best[0] / 100.0


def word_times(text, start, dur):
    """{word index: (start, end)} by characters (Kokoro speaks close to evenly), for the overlays' cues."""
    words = text.split()
    total = sum(len(w) + 1 for w in words)
    out, acc = [], 0
    for w in words:
        a = start + dur * acc / total
        acc += len(w) + 1
        out.append((w.strip(".,:;"), a, start + dur * acc / total))
    return out


def main(check_only=False):
    import soundfile as sf
    from scipy.signal import resample_poly
    shots = json.loads(SHOTS.read_text())
    dur = float(shots["video"]["duration_s"])
    L = lines()
    bad = []
    for ln in L:
        sc, li = NV2.cringe(ln["text"])
        ln["cringe_score"], ln["cringe_lint"] = round(sc, 3), len(li)
        if sc >= 0 or li:
            bad.append(f"{ln['shot']}: score {sc:+.2f}, lint {[f['rule'] for f in li]}: {ln['text']}")
    if bad:
        raise SystemExit("cringe-filter: lines that fail:\n  " + "\n  ".join(bad))
    k, prev_end = None, 0.0
    for ln in L:
        y, k = N.speak(ln["text"], k)
        ln["audio"], ln["dur"] = y, len(y) / SR
        if ln["v2_start"] is not None:
            want = TM.from_v2(ln["v2_start"])
        elif ln["anchor"] == "break":
            p = pause_after(y, ln["text"].index("break") / len(ln["text"]) + 0.03)
            ln["break_pause_s"] = p
            want = BREAK_T3 + 0.05 - (p if p is not None else 0.42 * ln["dur"])
        elif ln["anchor"] is None:
            want = 0.0
        else:
            want = ln["anchor"]
        ln["start"] = round(max(want, prev_end + GAP), 3)
        ln["end"] = round(ln["start"] + ln["dur"], 3)
        prev_end = ln["end"]
    late = [f"{ln['shot']}: {ln['start']:.2f}-{ln['end']:.2f} s, bound by {ln['bound']} ending {ln['s_end']:.2f} s "
            f"({ln['text'][:50]})" for ln in L if ln["end"] > ln["s_end"] - MARGIN + 1e-9]
    for ln in L:
        tag = "v2" if ln["v2_start"] is not None else "v3"
        print(f"  {ln['shot']:4s} {tag} {ln['start']:7.2f}-{ln['end']:7.2f} s ({ln['dur']:5.2f} s, "
              f"{len(ln['text'].split()):2d} words, slack {ln['s_end'] - ln['end']:5.2f} s, cringe "
              f"{ln['cringe_score']:+.2f})")
    words = sum(len(ln["text"].split()) for ln in L)
    print(f"  {words} words, speech {sum(ln['dur'] for ln in L):.1f} s of {dur:.1f} s")
    if late:
        raise SystemExit("narration: lines too late:\n  " + "\n  ".join(late))
    if check_only:
        return L
    # the mix: the lines, and H1a's footage sound under them if there is a file
    mix = np.zeros(int(dur * SR) + 1, np.float32)
    for ln in L:
        i = int(round(ln["start"] * SR))
        mix[i:i + len(ln["audio"])] += ln["audio"][: max(0, len(mix) - i)]
    mix48 = resample_poly(mix, OUT_SR // SR, 1).astype(np.float32)[: int(dur * OUT_SR)]
    foot_note = None
    if FOOT.get("audio"):
        mix48, foot_note = _footage_audio(mix48, L, sf)
    raw = Path(tempfile.gettempdir()) / "video_dec18_v3_narration_raw.wav"
    sf.write(str(raw), mix48, OUT_SR, subtype="FLOAT")
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af",
                         f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True, check=True)
    m = json.loads(p1.stderr[p1.stderr.rindex("{"): p1.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = HERE / (f"narration_v3_{FV.VARIANT}.wav" if FV.VARIANT else "narration_v3.wav")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar",
                    str(OUT_SR), "-ac", "1", "-c:a", "pcm_s16le", "-t", f"{dur:.3f}", str(out)], check=True)
    p2 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "loudnorm=print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True, check=True)
    m2 = json.loads(p2.stderr[p2.stderr.rindex("{"): p2.stderr.rindex("}") + 1])
    print(f"  {out.name}: {m2['input_i']} LUFS, true peak {m2['input_tp']} dBTP", flush=True)
    if FV.VARIANT:
        # a variant of the footage (its own sound under the same lines): its own mix only; the lines, their times,
        # the subtitles and the cues are the main cut's
        note = dict(file=out.name, loudness_lufs=float(m2["input_i"]), true_peak_dbtp=float(m2["input_tp"]),
                    footage=FV.SPEC_PATH.name, footage_audio=foot_note)
        (HERE / f"narration_v3_{FV.VARIANT}.json").write_text(json.dumps(note, indent=1) + "\n")
        print(f"  wrote {out.name} (variant '{FV.VARIANT}')", flush=True)
        return L
    srt = NV2.srt_rows([dict(ln) for ln in L], dur, out)
    (HERE / "narration_v3.srt").write_text("\n".join(srt))
    # back into shots_v3.json: each shot's lines, and the overlays' cues
    by = {}
    for ln in L:
        by.setdefault(ln["shot"], []).append(ln)
    for s in shots["shots"]:
        s["narration"] = [dict(anchor=ln["anchor"] if ln["anchor"] != "break" else None, start=ln["start"],
                               end=ln["end"], text=ln["text"], cringe_score=ln["cringe_score"],
                               cringe_lint=ln["cringe_lint"], from_v2=ln["v2_start"] is not None,
                               bound_by=ln["bound"]) for ln in by.get(s["id"], [])]
        ends = [ln["end"] for ln in by.get(s["id"], [])]
        s["narration_slack_s"] = round(s["end"] - max(ends), 3) if ends else None
    shots["cues"] = cues(L)
    shots["narration"] = dict(file="narration_v3.wav", srt="narration_v3.srt",
                              voice=f"Kokoro v1.0 {N.VOICE}, speed {N.SPEED}", sample_rate=OUT_SR,
                              loudness_lufs=float(m2["input_i"]), true_peak_dbtp=float(m2["input_tp"]), words=words,
                              margin_s=MARGIN, footage_audio=foot_note,
                              cringe="cringe-filter 0.2.0: score -c any < 0 and lint -c any clean, every line",
                              source="shots_v3.json (narrate_v3.py)")
    SHOTS.write_text(json.dumps(shots, indent=1, ensure_ascii=False) + "\n")
    print("  wrote narration_v3.wav, narration_v3.srt, shots_v3.json", flush=True)
    return L


def cues(L):
    """Word times the overlays key on (graphics_v3.cue)."""
    out = {}
    for ln in L:
        wt = word_times(ln["text"], ln["start"], ln["dur"])
        if ln["shot"] == "H1b" and ln["text"].startswith("Ultrasonic"):
            out["h1b_plate"] = round(next(a for w, a, b in wt if w == "vibrating") - 0.2, 2)
            out["h1b_droplets_end"] = round(ln["end"] + 0.3, 2)
        if ln["shot"] == "H1b" and ln["text"].startswith("Gas"):
            out["h1b_melt"] = round(ln["start"] + 0.1, 2)
            out["h1b_composition"] = round(next(a for w, a, b in wt if w == "for") - 0.05, 2)
        if ln["shot"] == "L6a":
            out["l6a_catch_word"] = round(next(a for w, a, b in wt if w == "catch"), 2)
    return out


def _footage_audio(mix48, L, sf):
    """H1a's own sound under the narration: from H1a's start at its own level (audio_gain_db), ducked by duck_db
    with 0.3 s ramps around every line that overlaps the footage."""
    a0, a1 = [(s, e) for s_, s, e in TM.shots() if s_ == "H1a"][0]
    raw = Path(tempfile.gettempdir()) / "v3_footage_audio.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(FOOT.get("audio_t_in") or 0.0),
                    "-i", str(FV.path("audio")), "-t", f"{a1 - a0 + 1.5:.2f}", "-ac", "1", "-ar", str(OUT_SR), str(raw)],
                   check=True)
    y, _ = sf.read(str(raw), dtype="float32")
    g = 10 ** (float(FOOT.get("audio_gain_db", 0.0)) / 20)
    n = len(y)
    t = a0 + np.arange(n) / OUT_SR
    env = np.ones(n, np.float32)
    duck = 10 ** (float(FOOT.get("duck_db", -14.0)) / 20)
    for ln in L:
        if ln["end"] < a0 or ln["start"] > a1 + 1.5:
            continue
        w = np.clip(np.minimum((t - (ln["start"] - 0.3)) / 0.3, ((ln["end"] + 0.3) - t) / 0.3), 0, 1)
        env = np.minimum(env, 1 - (1 - duck) * w)
    fade_out = np.clip((a1 + 1.5 - t) / 1.5, 0, 1)                  # out over the first 1.5 s of H1b
    fade_in = np.clip((t - a0) / 0.3, 0, 1)                         # in with the picture (0.3 s from dark)
    y = y * g * env * np.minimum(fade_in, fade_out)
    i = int(a0 * OUT_SR)
    mix48[i:i + n] += y[: max(0, len(mix48) - i)]
    return mix48, dict(file=FOOT["audio"], t_in=FOOT.get("audio_t_in"), gain_db=FOOT.get("audio_gain_db"),
                       duck_db=FOOT.get("duck_db"))


if __name__ == "__main__":
    main(check_only="--check" in sys.argv)
