#!/usr/bin/env python3
"""Speak v2's narration (the lines in shots_v2.json) and write narration_v2.wav, narration_v2.srt and each line's
spoken start and end back into shots_v2.json.

    python3 narrate_v2.py              # cringe check, speak (cached), place, check, write
    python3 narrate_v2.py --check      # only the cringe check and the placement check
    python3 narrate_v2.py --srt        # only narration_v2.srt, from narration_v2.wav and shots_v2.json (no speech)

Voice and settings are v1's and the long-form's (../video-dec18/narrate.py, ../notes/narration.md): Kokoro v1.0,
af_heart, speed 0.96, en-us, spoken from phonemes so that the respellings (SAY) and phoneme overrides (IPA) apply.
Each line is trimmed, levelled to -18 dBFS RMS and placed at its anchor (or 0.25 s after the line before). Every
line must end at least 0.5 s before its shot does. The mix goes to -16 LUFS integrated, -1.5 dBTP (two-pass
loudnorm). Every line must also pass `cringe-filter score -c any` below zero with no `lint` findings
(cringe-filter 0.2.0); the script stops if one doesn't.

Needs kokoro-onnx, soundfile, numpy, scipy, ffmpeg, cringe-filter, and the model files in /tmp/kokoro (see v1's
narrate.py for the URLs).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "video-dec18"))
import narrate as N  # noqa: E402  (v1's: speak, phonemes, cues, srt_time)

SHOTS = HERE / "shots_v2.json"
N.CACHE = Path(tempfile.gettempdir()) / "video_dec18_v2_tts"
N.SAY = {"EDM": "E D M", "SEM": "S E M", "LPBF": "L P B F", "MiR250": "MiR two-fifty"}
N.IPA = {"doser": "dˈoʊsɚ", "MiR": "mˈiːɹ"}
GAP, MARGIN = 0.25, 0.5
TARGET_LUFS, TARGET_TP = -16.0, -1.5
OUT_SR, SR = 48000, N.SR


def cringe(text: str) -> tuple[float, list]:
    s = subprocess.run(["cringe-filter", "score", "-c", "any", "--json", "--text", text], capture_output=True,
                       text=True, check=True)
    li = subprocess.run(["cringe-filter", "lint", "-c", "any", "--json", "-"], input=text, capture_output=True,
                        text=True)
    return float(json.loads(s.stdout)["log_odds"]), json.loads(li.stdout or "[]")


def main(check_only=False):
    import soundfile as sf
    from scipy.signal import resample_poly
    shots = json.loads(SHOTS.read_text())
    dur = float(shots["video"]["duration_s"])
    L = [dict(shot=s["id"], s_end=s["end"], **n) for s in shots["shots"] for n in s["narration"]]
    # 1. the cringe check
    bad = []
    for ln in L:
        sc, li = cringe(ln["text"])
        ln["cringe_score"], ln["cringe_lint"] = round(sc, 3), len(li)
        if sc >= 0 or li:
            bad.append(f"{ln['shot']}: score {sc:+.2f}, lint {[f['rule'] for f in li]}: {ln['text']}")
    if bad:
        raise SystemExit("cringe-filter: lines that fail:\n  " + "\n  ".join(bad))
    # 2. speak and place
    k, prev_end = None, 0.0
    for ln in L:
        y, k = N.speak(ln["text"], k)
        ln["audio"], ln["dur"] = y, len(y) / SR
        ln["start"] = round(max(ln["anchor"], prev_end + GAP), 3)
        ln["end"] = round(ln["start"] + ln["dur"], 3)
        prev_end = ln["end"]
    late = [f"{ln['shot']}: {ln['start']:.2f}-{ln['end']:.2f} s, shot ends {ln['s_end']:.2f} s ({ln['text'][:50]})"
            for ln in L if ln["end"] > ln["s_end"] - MARGIN + 1e-9]
    for ln in L:
        print(f"  {ln['shot']:3s} {ln['start']:7.2f}-{ln['end']:7.2f} s ({ln['dur']:5.2f} s, "
              f"{len(ln['text'].split()):2d} words, slack {ln['s_end'] - ln['end']:5.2f} s, cringe "
              f"{ln['cringe_score']:+.2f})")
    words = sum(len(ln["text"].split()) for ln in L)
    print(f"  {words} words, speech {sum(ln['dur'] for ln in L):.1f} s of {dur:.0f} s")
    if late:
        raise SystemExit("narration: lines too late:\n  " + "\n  ".join(late))
    if check_only:
        return
    # 3. the mix, loudness, subtitles
    mix = np.zeros(int(dur * SR) + 1, np.float32)
    for ln in L:
        i = int(round(ln["start"] * SR))
        mix[i:i + len(ln["audio"])] += ln["audio"][: max(0, len(mix) - i)]
    mix48 = resample_poly(mix, OUT_SR // SR, 1).astype(np.float32)[: int(dur * OUT_SR)]
    raw = Path(tempfile.gettempdir()) / "video_dec18_v2_narration_raw.wav"
    sf.write(str(raw), mix48, OUT_SR, subtype="FLOAT")
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af",
                         f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True, check=True)
    m = json.loads(p1.stderr[p1.stderr.rindex("{"): p1.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = HERE / "narration_v2.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar",
                    str(OUT_SR), "-ac", "1", "-c:a", "pcm_s16le", "-t", f"{dur:.3f}", str(out)], check=True)
    p2 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "loudnorm=print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True, check=True)
    m2 = json.loads(p2.stderr[p2.stderr.rindex("{"): p2.stderr.rindex("}") + 1])
    print(f"  narration_v2.wav: {m2['input_i']} LUFS, true peak {m2['input_tp']} dBTP", flush=True)
    (HERE / "narration_v2.srt").write_text("\n".join(srt_rows(L, dur, out)))
    by = {}
    for ln in L:
        by.setdefault(ln["shot"], []).append(ln)
    for s in shots["shots"]:
        s["narration"] = [dict(anchor=ln["anchor"], start=ln["start"], end=ln["end"], text=ln["text"],
                               cringe_score=ln["cringe_score"], cringe_lint=ln["cringe_lint"])
                          for ln in by.get(s["id"], [])]
        ends = [ln["end"] for ln in by.get(s["id"], [])]
        s["narration_slack_s"] = round(s["end"] - max(ends), 3) if ends else None
    shots["narration"] = dict(file="narration_v2.wav", srt="narration_v2.srt",
                              voice=f"Kokoro v1.0 {N.VOICE}, speed {N.SPEED}", sample_rate=OUT_SR,
                              loudness_lufs=float(m2["input_i"]), true_peak_dbtp=float(m2["input_tp"]), words=words,
                              margin_s=MARGIN, cringe="cringe-filter 0.2.0: score -c any < 0 and lint -c any clean, "
                                                      "every line", source="shots_v2.json (narrate_v2.py)")
    SHOTS.write_text(json.dumps(shots, indent=1, ensure_ascii=False) + "\n")
    print("  wrote narration_v2.wav, narration_v2.srt, shots_v2.json", flush=True)


def srt_rows(L, dur, wav=None):
    """The subtitle cues: v1's (a line split by characters into cues of up to two rows), then each split inside a
    line moved to the middle of the longest pause (at least 0.15 s) within 1.2 s of it in the mix, so that no cue
    ends mid-word. Split by characters, "Wire EDM cuts the parts free." ended 0.56 s before its last word did."""
    import soundfile as sf
    y, sr = sf.read(str(wav or HERE / "narration_v2.wav"), dtype="float32")
    if y.ndim > 1:
        y = y.mean(1)
    hop = sr // 100                                   # 10 ms
    n = len(y) // hop
    quiet = np.sqrt((y[: n * hop].reshape(n, hop) ** 2).mean(1)) < 0.02 * float(np.abs(y).max())
    rows, k = [], 0
    for ln in L:
        cs = [list(c) for c in N.cues(ln["text"], ln["start"], ln["end"] + 0.3)]
        for i in range(len(cs) - 1):
            b = cs[i][1]
            j, j1 = max(int((b - 1.2) * 100), int(ln["start"] * 100)), min(int((b + 1.2) * 100), int(ln["end"] * 100))
            best = None
            while j < j1:
                if quiet[j]:
                    e = j
                    while e < n and quiet[e]:
                        e += 1
                    if e - j >= 15 and (best is None or e - j > best[1] - best[0]):
                        best = (j, e)
                    j = e
                else:
                    j += 1
            if best:
                cs[i][1] = cs[i + 1][0] = (best[0] + best[1]) / 200.0
        for a, b, txt in cs:
            k += 1
            rows.append(f"{k}\n{N.srt_time(a)} --> {N.srt_time(min(b, dur))}\n{txt}\n")
    return rows


def srt_only():
    shots = json.loads(SHOTS.read_text())
    L = [dict(shot=s["id"], **n) for s in shots["shots"] for n in s["narration"]]
    (HERE / "narration_v2.srt").write_text("\n".join(srt_rows(L, float(shots["video"]["duration_s"]))))
    print("  wrote narration_v2.srt", flush=True)


if __name__ == "__main__":
    if "--srt" in sys.argv:
        srt_only()
    else:
        main(check_only="--check" in sys.argv)
