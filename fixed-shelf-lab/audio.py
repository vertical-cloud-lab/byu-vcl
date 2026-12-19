"""Narration and the final mix for the fixed-shelf lab video.

    python3 audio.py tts                  # every line of narration.json spoken by Kokoro -> /tmp/fsl/tts/, durations.json
    python3 audio.py mix timeline.json    # narration placed on the cut's timeline, music ducked under it -> /tmp/fsl/mix.wav

Kokoro v1.0 (open weights, ONNX) runs on the runner, as in vertical-lab/longform.py. The model files are expected in
/tmp/kokoro (kokoro-v1.0.onnx, voices-v1.0.bin, from the kokoro-onnx model-files-v1.0 release).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
TMP = Path(os.environ.get("FSL_TMP", "/tmp/fsl"))     # make2.py uses its own work folder
TTS = TMP / "tts"
SR = 48000
KOKORO_SR = 24000
MODEL = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")


def load_lines():
    return json.loads(Path(os.environ.get("FSL_NARRATION", HERE / "narration.json")).read_text())


def resample(y, sr_in, sr_out):
    from scipy.signal import resample_poly
    g = np.gcd(sr_in, sr_out)
    return resample_poly(y, sr_out // g, sr_in // g).astype(np.float32)


def tts():
    cfg = load_lines()
    TTS.mkdir(parents=True, exist_ok=True)
    k = None
    out = []
    for i, ln in enumerate(cfg["lines"]):
        said = ln.get("say", ln["text"])
        key = hashlib.sha256(f"{cfg['voice']}|{cfg['speed']}|{said}".encode()).hexdigest()[:16]
        wav = TTS / f"{key}.wav"
        if not wav.exists():
            if k is None:
                from kokoro_onnx import Kokoro
                k = Kokoro(*MODEL)
            y, sr = k.create(said, voice=cfg["voice"], speed=cfg["speed"], lang="en-us")
            y = np.asarray(y, dtype=np.float32)
            # trim the model's leading/trailing silence to 40 ms either side
            a = np.flatnonzero(np.abs(y) > 0.01)
            if a.size:
                y = y[max(0, a[0] - int(0.04 * sr)): min(len(y), a[-1] + int(0.04 * sr))]
            y = resample(y, sr, SR)
            sf.write(wav, y, SR)
        d = sf.info(wav).duration
        out.append(dict(i=i, shot=ln["shot"], at=ln["at"], text=ln["text"], wav=str(wav), dur=round(d, 3)))
        print(f"{i:2d} {ln['shot']:9s} {d:5.2f}s  {ln['text']}", flush=True)
    (TMP / "durations.json").write_text(json.dumps(out, indent=1))
    tot = sum(o["dur"] for o in out)
    print(f"{len(out)} lines, {tot:.1f} s of speech")


def lufs_like(x):
    """RMS in dBFS of the louder channel (a stand-in for loudness, good enough to set levels)."""
    x = np.atleast_2d(x)
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def mix(timeline_path):
    tl = json.loads(Path(timeline_path).read_text())
    total = tl["duration"]
    n = int(round(total * SR))
    voice = np.zeros(n, np.float32)
    lines = json.loads((TMP / "durations.json").read_text())
    placed = []
    for ln in lines:
        t0 = tl["shot_start"][ln["shot"]] + ln["at"]
        y, sr = sf.read(ln["wav"], dtype="float32")
        if y.ndim > 1:
            y = y.mean(axis=1)
        a = int(round(t0 * SR))
        b = min(n, a + len(y))
        voice[a:b] += y[: b - a]
        placed.append(dict(text=ln["text"], start=round(t0, 2), end=round(t0 + len(y) / SR, 2)))
    # voice to about -20 dBFS RMS over its speech
    speech = np.abs(voice) > 1e-4
    vr = np.sqrt(np.mean(voice[speech] ** 2)) if speech.any() else 1.0
    voice *= 10 ** (-19.0 / 20) / vr
    # gentle presence: a little high-shelf via first-difference blend
    music, msr = sf.read(tl["music"], dtype="float32")
    if msr != SR:
        music = np.stack([resample(music[:, c], msr, SR) for c in range(music.shape[1])], axis=1)
    if music.shape[0] < n:
        music = np.pad(music, ((0, n - music.shape[0]), (0, 0)))
    music = music[:n]
    mr = np.sqrt(np.mean(music ** 2))
    music *= 10 ** (-23.0 / 20) / mr        # music bed: about 4 dB under the voice when nothing is said
    # duck the music by 9 dB under speech, with 120 ms attack and 450 ms release
    env = np.zeros(n, np.float32)
    for p in placed:
        a = int((p["start"] - 0.12) * SR)
        b = int((p["end"] + 0.25) * SR)
        env[max(0, a): min(n, b)] = 1.0
    from scipy.ndimage import uniform_filter1d
    env = uniform_filter1d(env, size=int(0.45 * SR))
    env = np.clip(env * 1.6, 0, 1)
    gain = 10 ** (-9.0 * env / 20)
    music *= gain[:, None]
    out = music + voice[:, None]
    pk = np.max(np.abs(out))
    if pk > 0.89:
        out *= 0.89 / pk
    sf.write(TMP / "mix.wav", out, SR, subtype="PCM_16")
    (TMP / "narration_placed.json").write_text(json.dumps(placed, indent=1))
    print(f"mix: {total:.1f} s, peak {20*np.log10(np.max(np.abs(out))):.1f} dBFS, rms {lufs_like(out):.1f} dBFS")
    # subtitles for the description / reference
    def ts(t):
        h, r = divmod(t, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
    srt = []
    for i, p in enumerate(placed, 1):
        srt.append(f"{i}\n{ts(p['start'])} --> {ts(p['end'])}\n{p['text']}\n")
    (TMP / "narration.srt").write_text("\n".join(srt))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tts"
    if cmd == "tts":
        tts()
    elif cmd == "mix":
        mix(sys.argv[2])
