#!/usr/bin/env python3
"""Speak narration.md with Kokoro and write narration.wav, narration.srt and the lines' timings into shots.json.

    python3 narrate.py            # speak (cached in /tmp/video_dec18_tts), place, check, write
    python3 narrate.py --check    # only the placement check, from the cache

The voice and settings are the long-form's (vertical-lab/longform.py, notes/narration.md): Kokoro v1.0, af_heart, speed
0.96, en-us, spoken from phonemes so that a few respellings (SAY) and phoneme overrides (IPA) apply. Each line is
trimmed of Kokoro's leading and trailing silence, levelled to -18 dBFS RMS, and placed at its anchor time or 0.25 s
after the line before, whichever is later. Every shot's lines must end 0.5 s or more before the shot ends.
The mix is then brought to -16 LUFS integrated (true peak -1.5 dBTP) with ffmpeg's loudnorm, two passes.

Needs: kokoro-onnx, soundfile, numpy, scipy, ffmpeg; the model files in /tmp/kokoro (KOKORO_MODEL, KOKORO_VOICES):
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SHOTS = HERE / "shots.json"
VOICE = os.environ.get("NARRATION_VOICE", "af_heart")
SPEED = float(os.environ.get("NARRATION_SPEED", "0.96"))
SR = 24000                     # Kokoro's rate
OUT_SR = 48000                 # the video's audio rate
KOKORO = (os.environ.get("KOKORO_MODEL", "/tmp/kokoro/kokoro-v1.0.onnx"),
          os.environ.get("KOKORO_VOICES", "/tmp/kokoro/voices-v1.0.bin"))
CACHE = Path(tempfile.gettempdir()) / "video_dec18_tts"
LINE_RMS_DB = -18.0
GAP = 0.25                     # least gap between lines (s)
MARGIN = 0.5                   # a shot's lines end this long before it does (s)
TARGET_LUFS, TARGET_TP = -16.0, -1.5

# As longform.py: the subtitles keep the written form; the voice says these.
SAY = {"SEM": "S E M", "EDM": "E D M", "MiR250": "MiR two-fifty", "UR10e": "U R ten E", "LPBF": "L P B F",
       "build-out": "build out", "1,580": "fifteen hundred and eighty", "11.8": "eleven point eight",
       "1.5": "one and a half", "0.748": "zero point seven four eight"}
IPA = {"doser": "dˈoʊsɚ", "MiR": "mˈiːɹ"}
LINE_RE = re.compile(r"^- \*\*(S\d[a-f]?) @ ([\d.]+) s:\*\* (.+?)\s*$")


def lines() -> list[dict]:
    out = []
    for ln in (HERE / "narration.md").read_text().splitlines():
        m = LINE_RE.match(ln)
        if m:
            out.append(dict(sub=m.group(1), shot=m.group(1)[:2], anchor=float(m.group(2)), text=m.group(3)))
    return out


def _word(keys):
    return re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(keys, key=len, reverse=True))) + r")(?![\w-])")


_TOK = None


def phonemes(text: str) -> str:
    global _TOK
    if _TOK is None:
        from kokoro_onnx.tokenizer import Tokenizer
        _TOK = Tokenizer()
    t = _word(SAY).sub(lambda m: SAY[m.group(1)], text)
    out, pos = [], 0
    for m in _word(IPA).finditer(t):
        if t[pos:m.start()].strip():
            out.append(_TOK.phonemize(t[pos:m.start()].strip()))
        out.append(IPA[m.group(1)])
        pos = m.end()
    if t[pos:].strip():
        out.append(_TOK.phonemize(t[pos:].strip()))
    return " ".join(out)


def speak(text: str, k=None):
    """(mono float32 at SR, trimmed and levelled), Kokoro handle."""
    import soundfile as sf
    CACHE.mkdir(parents=True, exist_ok=True)
    ph = phonemes(text)
    key = hashlib.sha256(f"{VOICE}|{SPEED}|ph|{ph}".encode()).hexdigest()[:16]
    p = CACHE / f"{key}.wav"
    if not p.exists():
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro(*KOKORO)
        y, sr = k.create(ph, voice=VOICE, speed=SPEED, lang="en-us", is_phonemes=True)
        assert sr == SR, sr
        sf.write(str(p), y, sr)
    y, sr = sf.read(str(p), dtype="float32")
    # trim silence: frames of 10 ms under -45 dBFS at either end
    fr = int(0.01 * sr)
    env = np.array([np.sqrt(np.mean(y[i:i + fr] ** 2) + 1e-12) for i in range(0, len(y), fr)])
    loud = np.where(20 * np.log10(env) > -45)[0]
    if len(loud):
        y = y[max(0, (loud[0] - 2) * fr): min(len(y), (loud[-1] + 3) * fr)]
    rms = np.sqrt(np.mean(y ** 2))
    y = y * (10 ** (LINE_RMS_DB / 20) / max(rms, 1e-9))
    pk = np.max(np.abs(y))
    if pk > 10 ** (-1 / 20):
        y = y * (10 ** (-1 / 20) / pk)
    return y.astype(np.float32), k


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cues(text: str, t0: float, t1: float) -> list[tuple[float, float, str]]:
    """Split a long line into cues of at most two 42-character rows, timed by characters."""
    sents = re.split(r"(?<=[.:;?!])\s+", text)
    chunks, cur = [], ""
    for s in sents:
        if cur and len(cur) + 1 + len(s) > 84:
            chunks.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        chunks.append(cur)
    total = sum(len(c) for c in chunks)
    out, t = [], t0
    for c in chunks:
        d = (t1 - t0) * len(c) / total
        out.append((t, t + d, wrap2(c)))
        t += d
    return out


def wrap2(s: str, width: int = 42) -> str:
    if len(s) <= width:
        return s
    words, best = s.split(), None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        score = max(len(a), len(b))
        if best is None or score < best[0]:
            best = (score, a + "\n" + b)
    return best[1]


def main(check_only=False):
    import soundfile as sf
    from scipy.signal import resample_poly
    shots = json.loads(SHOTS.read_text())
    S = {s["id"]: s for s in shots["shots"]}
    dur = float(shots["video"]["duration_s"])
    L, k, prev_end = lines(), None, 0.0
    for ln in L:
        y, k = speak(ln["text"], k)
        ln["audio"], ln["dur"] = y, len(y) / SR
        ln["start"] = round(max(ln["anchor"], prev_end + GAP), 3)
        ln["end"] = round(ln["start"] + ln["dur"], 3)
        prev_end = ln["end"]
    bad = []
    for ln in L:
        s = S[ln["shot"]]
        if ln["end"] > s["end"] - MARGIN + 1e-9:
            bad.append(f"{ln['sub']}: ends {ln['end']:.2f} s, shot {ln['shot']} ends {s['end']:.2f} s")
        for sub in s.get("subshots", []):
            if sub["id"] == ln["sub"] and ln["end"] > sub["end"]:
                print(f"  note: {ln['sub']} runs {ln['end'] - sub['end']:.2f} s into the next sub-shot", flush=True)
    for ln in L:
        print(f"  {ln['sub']:4s} {ln['start']:7.2f}-{ln['end']:7.2f} s ({ln['dur']:.2f} s, {len(ln['text'].split())} words)")
    words = sum(len(ln["text"].split()) for ln in L)
    print(f"  {words} words, speech {sum(l['dur'] for l in L):.1f} s of {dur:.0f} s")
    if bad:
        raise SystemExit("narration: lines too late:\n  " + "\n  ".join(bad))
    if check_only:
        return
    mix = np.zeros(int(dur * SR) + 1, np.float32)
    for ln in L:
        i = int(round(ln["start"] * SR))
        mix[i:i + len(ln["audio"])] += ln["audio"][: max(0, len(mix) - i)]
    mix48 = resample_poly(mix, OUT_SR // SR, 1).astype(np.float32)[: int(dur * OUT_SR)]
    raw = Path(tempfile.gettempdir()) / "video_dec18_narration_raw.wav"
    sf.write(str(raw), mix48, OUT_SR, subtype="FLOAT")
    # two-pass loudnorm to -16 LUFS integrated, -1.5 dBTP
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af",
                         f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True, check=True)
    m = json.loads(p1.stderr[p1.stderr.rindex("{"): p1.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = HERE / "narration.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(OUT_SR),
                    "-ac", "1", "-c:a", "pcm_s16le", "-t", f"{dur:.3f}", str(out)], check=True)
    p2 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af",
                         "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m2 = json.loads(p2.stderr[p2.stderr.rindex("{"): p2.stderr.rindex("}") + 1])
    print(f"  narration.wav: {m2['input_i']} LUFS, true peak {m2['input_tp']} dBTP", flush=True)
    # subtitles
    n, rows = 0, []
    for ln in L:
        for a, b, txt in cues(ln["text"], ln["start"], ln["end"] + 0.3):
            n += 1
            rows.append(f"{n}\n{srt_time(a)} --> {srt_time(min(b, dur))}\n{txt}\n")
    (HERE / "narration.srt").write_text("\n".join(rows))
    # timings into shots.json
    for s in shots["shots"]:
        s["narration"] = [dict(sub=ln["sub"], anchor=ln["anchor"], start=ln["start"], end=ln["end"], text=ln["text"])
                          for ln in L if ln["shot"] == s["id"]]
        s["narration_ends_before_shot_end_s"] = round(s["end"] - max([ln["end"] for ln in L if ln["shot"] == s["id"]]
                                                                     or [s["start"]]), 3)
    # S3's day counter follows the voice: the days it names are on screen when they are said (estimated by the
    # word's character position in its line; Kokoro gives no word times)
    keys = []
    for ln in L:
        if ln["shot"] != "S3":
            continue
        for word, day in (("196", 196.5), ("213", 213.5), ("219", 219.4)):
            i = ln["text"].find(word)
            if i >= 0:
                keys.append((round(ln["start"] + ln["dur"] * i / len(ln["text"]), 2), day))
    s3 = shots["day_map"]["S3"]
    if keys:
        s3["keyframes"] = [[s3["t"][0], s3["day"][0]], *sorted(keys), [s3["t"][1], s3["day"][1]]]
        s3["law"] = "piecewise linear through keyframes [t, day]; the named days land when the narration says them"
    shots["narration"] = dict(file="narration.wav", srt="narration.srt", voice=f"Kokoro v1.0 {VOICE}, speed {SPEED}",
                              sample_rate=OUT_SR, loudness_lufs=float(m2["input_i"]), true_peak_dbtp=float(m2["input_tp"]),
                              words=words, margin_s=MARGIN, source="narration.md (narrate.py)")
    SHOTS.write_text(json.dumps(shots, indent=2, ensure_ascii=False) + "\n")
    print("  wrote narration.wav, narration.srt, shots.json", flush=True)


if __name__ == "__main__":
    main(check_only="--check" in sys.argv)
