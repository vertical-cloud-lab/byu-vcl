#!/usr/bin/env python3
"""Original, procedurally synthesized music bed for the fixed-shelf lab concept animation.

Every sound is generated here from numpy + scipy: PolyBLEP and additive oscillators,
enveloped notes, biquad filters (time-varying for the sweeps), a tempo-synced ping-pong
delay, a convolution reverb on a synthetic decaying-noise impulse response, sidechain
ducking, gentle bus compression and a look-ahead soft limiter. No samples, downloads,
models or external audio are used, so there is no licensing question.

    python3 fixed-shelf-lab/music.py --duration 215 --out /tmp/fsl/music.wav \
        --sections "0:intro,12:build,40:main,95:break,120:main2,175:lift,200:outro"

Output: 48 kHz stereo float32 WAV, exactly --duration long. A spectrogram PNG with the
sections marked is written next to it, and a JSON summary (bar-rounded section starts,
tempo, key, peak and per-section RMS, and the results of the built-in checks) goes to
stdout. The render is deterministic (fixed seeds). Exit status 2 means a hard check
failed (duration, NaN/inf, peak above -1 dBFS); the files are still written.

Style: ~100 BPM 4/4 ambient electronic in D major / B minor (vi-IV-I-V family): warm
supersaw pad, filtered pluck arpeggio with ping-pong delay, soft sidechained sub bass,
light percussion, sparse glass bells. No lead melody; 1-4 kHz is kept clear for a voice.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import zlib
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
SEED = 20261205
NAMES = ("intro", "build", "main", "break", "main2", "lift", "outro")
DEFAULT_SECTIONS = "0:intro,12:build,40:main,95:break,120:main2,175:lift,200:outro"
DEFAULT_DURATION = 215.0
TARGET_RMS_DB = -20.0     # whole-file RMS of the finished track
CEILING_DB = -1.25        # limiter ceiling (sample peak); margin under the -1.0 dBFS spec
FADE_IN_S = 3.0
FADE_OUT_S = 4.0
RING_S = 5.5              # the final tonic lands on the last bar line at least this long before the end


# ----------------------------------------------------------------------------- utilities
def rng_for(tag):
    """Independent deterministic random stream per layer, so layers never shift each other."""
    return np.random.default_rng([SEED, zlib.crc32(tag.encode())])


def mtof(m):
    return 440.0 * 2.0 ** ((np.asarray(m, dtype=np.float64) - 69.0) / 12.0)


def to_db(x):
    return 20.0 * math.log10(max(float(x), 1e-12))


def rms_db(x):
    x = np.asarray(x, dtype=np.float64)
    return 10.0 * math.log10(max(float(np.mean(x * x)), 1e-24)) if x.size else -240.0


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def pan_gains(p):
    th = (np.clip(p, -1.0, 1.0) + 1.0) * math.pi / 4.0
    return np.cos(th), np.sin(th)


def lane(points, n):
    """Automation lane at audio rate: (time_s, value) breakpoints joined by smoothstep ramps."""
    pts = sorted(points, key=lambda p: p[0])
    tp = np.array([p[0] for p in pts], dtype=np.float64)
    vp = np.array([p[1] for p in pts], dtype=np.float64)
    tc = np.arange(0, n + 128, 64) / SR                       # 750 Hz control rate
    k = np.clip(np.searchsorted(tp, tc, side="right") - 1, 0, len(tp) - 1)
    k1 = np.minimum(k + 1, len(tp) - 1)
    f = smoothstep((tc - tp[k]) / np.maximum(tp[k1] - tp[k], 1e-9))
    return np.interp(np.arange(n) / SR, tc, vp[k] + (vp[k1] - vp[k]) * f)


def saw_bank(freqs, n, phase0):
    """PolyBLEP band-limited sawtooth; one row per constant-frequency voice."""
    dt = (np.asarray(freqs, dtype=np.float64) / SR)[:, None]
    ph = np.arange(n, dtype=np.float64) * dt
    ph += np.asarray(phase0, dtype=np.float64)[:, None]
    ph -= np.floor(ph)                                        # phase in [0, 1)
    y = ph * 2.0
    y -= 1.0
    r, c = np.nonzero(ph < dt)                                # just after the wrap
    x = ph[r, c] / dt[r, 0]
    y[r, c] -= x + x - x * x - 1.0
    r, c = np.nonzero(ph > 1.0 - dt)                          # just before the wrap
    x = (ph[r, c] - 1.0) / dt[r, 0]
    y[r, c] -= x * x + x + x + 1.0
    return y


def rbj(kind, fc, q=0.7071, gain_db=0.0):
    """RBJ-cookbook biquad coefficients; fc may be an array (one filter per element)."""
    w = 2.0 * np.pi * np.asarray(fc, dtype=np.float64) / SR
    cw, al = np.cos(w), np.sin(w) / (2.0 * q)
    if kind == "lp":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif kind == "hp":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif kind == "peak":
        A = 10.0 ** (gain_db / 40.0)
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    else:
        raise ValueError(kind)
    a0 = a[0]
    return np.array(b) / a0, np.array(a) / a0


def biquad(x, kind, fc, q=0.7071, gain_db=0.0):
    b, a = rbj(kind, fc, q, gain_db)
    return signal.lfilter(b, a, x, axis=0)


def butter(x, kind, fc, order=2):
    btype = {"lp": "lowpass", "hp": "highpass", "bp": "bandpass"}[kind]
    return signal.sosfilt(signal.butter(order, fc, btype=btype, fs=SR, output="sos"), x, axis=0)


def tv_filter(x, fc, kind="lp", q=0.7071, stages=1, block=256):
    """Biquad whose cutoff follows an audio-rate lane, recomputed every `block` samples."""
    n = x.shape[0]
    nb = -(-n // block)
    centers = np.minimum(np.arange(nb) * block + block // 2, n - 1)
    b, a = rbj(kind, np.clip(fc[centers], 20.0, 0.45 * SR), q)
    y = np.array(x, dtype=np.float64)
    for _ in range(stages):
        zi = np.zeros((2,) + y.shape[1:])
        for i in range(nb):
            s = slice(i * block, (i + 1) * block)
            y[s], zi = signal.lfilter(b[:, i], a[:, i], y[s], axis=0, zi=zi)
    return y


def place(buf, wave, t, gain=1.0, pan=0.0):
    """Overlap-add a mono one-shot into a stereo buffer at time t (s), equal-power pan."""
    i0 = int(round(t * SR))
    w = wave[max(0, -i0):]
    i0 = max(i0, 0)
    m = min(len(w), buf.shape[0] - i0)
    if m > 0:
        gl, gr = pan_gains(pan)
        buf[i0:i0 + m, 0] += (gain * gl) * w[:m]
        buf[i0:i0 + m, 1] += (gain * gr) * w[:m]


def rise(n):
    """Raised-cosine 0 -> 1 over n samples (click-free attacks)."""
    return 0.5 - 0.5 * np.cos(np.pi * np.arange(n) / max(n, 1))


def fade_tail(w, ms=8.0):
    """Force a one-shot to end at exactly zero."""
    k = min(len(w), max(2, int(ms * 1e-3 * SR)))
    w[len(w) - k:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(1, k + 1) / k))[:, None] if w.ndim == 2 else \
        0.5 + 0.5 * np.cos(np.pi * np.arange(1, k + 1) / k)
    return w


# ----------------------------------------------------------------------------- harmony
# name: (bass MIDI note, pad voicing, arpeggio pool low -> high). Key: D major / B minor.
CHORDS = {
    "Bm7":   (35, (59, 62, 66, 69), (59, 62, 66, 69, 71, 74)),
    "Gmaj7": (31, (59, 62, 66, 71), (55, 59, 62, 66, 67, 71)),
    "D":     (38, (57, 62, 66, 69), (57, 62, 64, 66, 69, 74)),
    "D/F#":  (42, (57, 62, 66, 69), (57, 62, 66, 69, 74, 76)),
    "Asus4": (33, (57, 62, 64, 69), (57, 62, 64, 69, 71, 74)),
    "A":     (33, (57, 61, 64, 69), (57, 61, 64, 69, 71, 73)),
    "Em7":   (40, (59, 62, 67, 71), (55, 59, 62, 64, 67, 71)),
    "F#m7":  (42, (57, 61, 64, 69), (57, 61, 64, 66, 69, 73)),
    "Dfin":  (38, (50, 57, 62, 66, 69, 76), (62, 66, 69, 74, 78, 81)),
}
# One entry per bar; a tuple splits the bar into two half-bar chords.
PROGS = {
    "intro": ("Bm7", "Gmaj7", "D", "Asus4"),                                            # vi IV I V
    "build": ("Bm7", "Gmaj7", "D", "Asus4", "Bm7", "Gmaj7", "D", "A"),
    "main":  ("Bm7", "Gmaj7", "D", "A", "Bm7", "Gmaj7", "D", ("Asus4", "A")),
    "break": ("Gmaj7", "A", "F#m7", "Bm7", "Em7", "F#m7", "Gmaj7", ("Asus4", "A")),    # IV V iii vi ii iii IV V
    "main2": ("Bm7", "Gmaj7", "D/F#", "Asus4", "Bm7", "Gmaj7", "Em7", ("Asus4", "A")),
    "lift":  ("Gmaj7", "A", "Bm7", "D/F#", "Gmaj7", "A", "Bm7", ("Asus4", "A")),        # IV V vi I6, same key
    "outro": ("Bm7", "Gmaj7", "D", "Asus4"),
}
LEAD_IN = {"Bm7": ("Asus4", "A"), "Gmaj7": "D/F#", "Dfin": ("Asus4", "A")}   # turnaround into a section

# Automation breakpoints per section as (fraction of the section, value). Changes between sections
# ramp over one bar, from 3/4 bar before the boundary to 1/4 bar after it.
AUTO = {
    "pad":     {"intro": [(0, 1.0)], "build": [(0, 1.0), (1, 0.9)], "main": [(0, 0.8)], "break": [(0, 1.0)],
                "main2": [(0, 0.8)], "lift": [(0, 0.85)], "outro": [(0, 0.9), (1, 1.0)], "final": [(0, 1.0)]},
    "padfc":   {"intro": [(0, 650), (1, 950)], "build": [(0, 950), (1, 1700)], "main": [(0, 2000), (1, 2200)],
                "break": [(0, 1400), (1, 1900)], "main2": [(0, 2100), (1, 2400)], "lift": [(0, 2700), (1, 3000)],
                "outro": [(0, 2000), (1, 1100)], "final": [(0, 1100), (1, 600)]},
    "arp":     {"intro": [(0, 0.0), (0.45, 0.0), (1, 0.45)], "build": [(0, 0.55), (1, 0.85)], "main": [(0, 0.85)],
                "break": [(0, 0.9)], "main2": [(0, 0.85)], "lift": [(0, 0.95)], "outro": [(0, 0.8), (1, 0.35)],
                "final": [(0, 0.6)]},
    "arpfc":   {"intro": [(0, 450), (1, 650)], "build": [(0, 700), (1, 2600)], "main": [(0, 2800), (1, 2900)],
                "break": [(0, 1700), (1, 2400)], "main2": [(0, 3000)], "lift": [(0, 3600), (1, 3900)],
                "outro": [(0, 2400), (1, 900)], "final": [(0, 1200), (1, 700)]},
    "bass":    {"intro": [(0, 0.0)], "build": [(0, 0.0), (0.35, 0.0), (0.7, 1.0)], "main": [(0, 1.0)],
                "break": [(0, 0.35), (1, 0.45)], "main2": [(0, 1.0)], "lift": [(0, 1.05)],
                "outro": [(0, 0.9), (1, 0.85)], "final": [(0, 0.85)]},
    "padsend": {"intro": [(0, 0.4)], "build": [(0, 0.35)], "main": [(0, 0.3)], "break": [(0, 0.5)],
                "main2": [(0, 0.3)], "lift": [(0, 0.3)], "outro": [(0, 0.45)], "final": [(0, 0.6)]},
}
ARP = {  # (steps per bar, pool index per step; -1 = rest)
    "intro": (8, (0, 2, 4, 3, 1, 3, 5, 2)),
    "build": (16, (0, 2, 4, 3, 1, 3, 5, 3, 0, 2, 4, 3, 1, 4, 3, 2)),
    "main":  (16, (0, 2, 4, 3, 1, 3, 5, 3, 0, 2, 4, 3, 1, 4, 3, 2)),
    "break": (8, (0, 2, 4, -1, 3, 5, -1, 4)),
    "main2": (16, (0, 2, 4, 5, 3, 2, 4, 1, 0, 2, 4, 5, 3, 4, 2, 3)),
    "lift":  (16, (0, 2, 4, 5, 3, 5, 4, 2, 1, 3, 5, 4, 2, 4, 3, 5)),
    "outro": (8, (0, 2, 4, 3, 1, 3, 4, 2)),
}
# Bell motif, a few notes per four bars, all from D major pentatonic: (bar offset, beat, MIDI, velocity)
MOTIF_A = ((0, 0.0, 81, 1.0), (0, 1.5, 78, 0.75), (1, 0.5, 76, 0.6), (2, 0.0, 74, 0.85))    # A5 F#5 E5 .. D5
MOTIF_B = ((0, 0.0, 78, 0.9), (0, 1.5, 81, 0.75), (1, 0.5, 83, 0.6), (2, 1.0, 81, 0.8))     # F#5 A5 B5 .. A5
GROOVE = ("main", "main2", "lift")


def default_sections(duration):
    k = duration / DEFAULT_DURATION
    return ",".join(f"{float(t) * k:.3f}:{n}" for t, n in (p.split(":") for p in DEFAULT_SECTIONS.split(",")))


def parse_sections(spec, duration, bar):
    """'start:name,...' -> [(name, start_bar)], each start rounded to the nearest bar line."""
    items = []
    for part in spec.split(","):
        if part.strip():
            t, name = part.split(":", 1)
            name = name.strip().lower()
            if name not in NAMES:
                raise SystemExit(f"unknown section {name!r}; use {', '.join(NAMES)}")
            items.append((float(t), name))
    items.sort(key=lambda p: p[0])
    last_ok = int((duration - 2.0) // bar)
    out = []
    for t, name in items:
        b = 0 if not out else max(int(round(t / bar)), out[-1][1] + 1)
        if b > last_ok:
            break
        out.append((name, b))
    if not out:
        raise SystemExit("no sections")
    return out


class Plan:
    """Bar grid, sections, chords and the final-chord placement for one render."""

    def __init__(self, duration, spec, bpm):
        self.duration, self.bpm = duration, bpm
        self.beat = 60.0 / bpm
        self.bar = 4.0 * self.beat
        self.n = int(round(duration * SR))
        secs = parse_sections(spec, duration, self.bar)
        self.final_bar = max(int((duration - RING_S) // self.bar), secs[-1][1])
        self.tf = self.final_bar * self.bar
        self.secs = [(nm, b0, secs[i + 1][1] if i + 1 < len(secs) else self.final_bar)
                     for i, (nm, b0) in enumerate(secs)]
        self.spans = [(nm, b0 * self.bar, b1 * self.bar) for nm, b0, b1 in self.secs if b1 > b0]
        self.spans.append(("final", self.tf, duration))
        self.chords = []                                       # (t0, t1, name, section)
        live = [s for s in self.secs if s[2] > s[1]]
        for si, (nm, b0, b1) in enumerate(live):
            prog, nb = PROGS[nm], b1 - b0
            bars = [prog[i % len(prog)] for i in range(nb)]
            nxt = PROGS[live[si + 1][0]][0] if si + 1 < len(live) else "Dfin"
            nxt = nxt[0] if isinstance(nxt, tuple) else nxt
            natural = prog[nb % len(prog)]
            natural = natural[0] if isinstance(natural, tuple) else natural
            if natural != nxt:
                bars[-1] = LEAD_IN.get(nxt, "A")
            for i, e in enumerate(bars):
                t = (b0 + i) * self.bar
                if isinstance(e, tuple):
                    self.chords += [(t, t + self.bar / 2, e[0], nm), (t + self.bar / 2, t + self.bar, e[1], nm)]
                else:
                    self.chords.append((t, t + self.bar, e, nm))
        self.chords.append((self.tf, duration, "Dfin", "final"))
        self._starts = np.array([c[0] for c in self.chords])

    def chord_at(self, t):
        return self.chords[max(0, int(np.searchsorted(self._starts, t + 1e-6, side="right")) - 1)][2]

    def lane(self, key):
        pts, last = [], len(self.spans) - 1
        for j, (nm, t0, t1) in enumerate(self.spans):
            a = t0 + (0.25 * self.bar if j else 0.0)
            b = max(a, t1 - (0.75 * self.bar if j < last else 0.0))
            bp = AUTO[key][nm]
            pts += [(a + f * (b - a), v) for f, v in bp]
            if len(bp) == 1:
                pts.append((b, bp[0][1]))
        return lane(pts, self.n)


def arrange(plan):
    """Every note and hit in the piece, as event lists."""
    rng = rng_for("groove")
    beat, bar = plan.beat, plan.bar
    ev = {k: [] for k in ("arp", "kick", "hat", "shk", "ohat", "clap", "rim", "bell",
                          "riser", "impact", "down", "shimmer")}

    def hum(t, s=0.0012):                                      # a little human timing
        return max(0.0, t + float(rng.normal(0.0, s)))

    live = [s for s in plan.secs if s[2] > s[1]]
    for si, (nm, b0, b1) in enumerate(live):
        nb, T = b1 - b0, b0 * bar
        nxt = live[si + 1][0] if si + 1 < len(live) else "final"
        if nm in GROOVE and si > 0:                            # riser into the groove, soft impact on the one
            ev["riser"].append((T, min(2 * bar, T - live[si - 1][1] * bar)))
            ev["impact"].append((T, 0.9 if nm == "main2" else 1.0))
        if nm == "break":
            ev["down"].append((T, 2 * bar))
        if nm == "outro":
            ev["shimmer"].append((T, 0.8))
            ev["kick"].append((T, 0.75))                       # one last landing, then the drums are gone
        for i in range(nb):
            t, rem = (b0 + i) * bar, nb - i

            def at(bt, s=0.0012, t=t):
                return hum(t + bt * beat, s)
            res, pat = ARP[nm]
            if nm in ("main", "main2") and i % 4 == 3:
                pat = pat[::-1]                                # descending variation every fourth bar
            for k, idx in enumerate(pat):
                if idx < 0 or (nm == "build" and i < nb // 2 and k % 2):
                    continue
                tt = t + k * (4.0 / res) * beat
                pool = CHORDS[plan.chord_at(tt)][2]
                acc = (1.0, 0.62, 0.8, 0.62)[k % 4] if res == 16 else (1.0, 0.75)[k % 2]
                vel = acc * (1.0 + 0.05 * float(rng.standard_normal()))
                ev["arp"].append((hum(tt), pool[idx], vel, 0.2 if k % 2 else -0.2))
            if nm in GROOVE:
                fill = (i % 8 == 7) or rem == 1
                kicks = [0, 1, 2, 3] if nm == "lift" else [0, 2]
                if nm == "main" and i % 4 == 3 and rem > 1:
                    kicks.append(2.5)
                if nm == "main2" and i % 2 == 1 and rem > 1:
                    kicks.append(1.75)
                ev["kick"] += [(at(kb, 0.0005), 1.0 if kb in (0, 2) else 0.75) for kb in kicks]
                ev["clap"] += [(at(1), 0.85), (at(3), 0.85)]
                for hb in (0.5, 1.5, 2.5, 3.5):
                    ev["ohat" if fill and hb == 3.5 else "hat"].append((at(hb), 0.7 if fill and hb == 3.5 else 0.8))
                ev["shk"] += [(at(s / 4), (0.5, 0.28, 0.42, 0.3)[s % 4]) for s in range(16)]
                if fill:
                    ev["hat"] += [(at(hb), 0.4 + 0.15 * j) for j, hb in enumerate((3.0, 3.25, 3.75))]
                    ev["clap"] += [(at(3.5), 0.3), (at(3.75), 0.45)]
                if (i % 2 == 1) if nm == "lift" else (i % 4 == 1):
                    ev["rim"].append((at(3.75), 0.55))
            elif nm == "build":
                fr = i / nb
                if fr >= 0.25:
                    ev["shk"] += [(at(hb), 0.25 + 0.45 * fr) for hb in (0.5, 1.5, 2.5, 3.5)]
                if fr >= 0.5:
                    ev["hat"] += [(at(hb), 0.3 + 0.5 * fr) for hb in (0.5, 1.5, 2.5, 3.5)]
                    ev["shk"] += [(at(s / 4), 0.12 + 0.25 * fr) for s in range(1, 16, 2)]
                if rem <= 2:                                   # soft four-on-the-floor pickup
                    ev["kick"] += [(at(kb, 0.0005), 0.3 + 0.05 * ((2 - rem) * 4 + kb)) for kb in range(4)]
                if rem == 1:
                    ev["hat"] += [(at(hb), 0.35 + 0.12 * j) for j, hb in enumerate((3.0, 3.25, 3.75))]
            elif nm == "break":                                # sparse
                if i == 0:
                    ev["shk"] += [(at(hb), 0.4 - 0.08 * j) for j, hb in enumerate((0.5, 1.5, 2.5, 3.5))]
                if i % 2 == 1 and rem > 2:
                    ev["rim"].append((at(2.0), 0.4))
                if rem <= 2 and nxt in GROOVE:
                    ev["shk"] += [(at(s / 4), 0.08 + 0.4 * ((2 - rem) * 16 + s) / 31) for s in range(16)]
            elif nm == "outro" and i < 2:                      # hats thin out, then nothing
                ev["hat"] += [(at(hb), 0.6 * (1 - (i * 4 + j) / 8)) for j, hb in enumerate((0.5, 1.5, 2.5, 3.5))]
            if nm in GROOVE or nm == "break":
                motif = MOTIF_A if ((i // 4) % 2 == 0) != (nm == "break") else MOTIF_B
                ev["bell"] += [(at(bt), m, v * (1.1 if nm == "break" else 1.0))
                               for bo, bt, m, v in motif if i % 4 == bo]
    tf = plan.tf                                               # the final tonic: slow strum + two bells
    ev["arp"] += [(tf + k * beat / 4, m, 0.75 - 0.08 * k, 0.15 * (-1) ** k) for k, m in enumerate((62, 66, 69, 74))]
    ev["bell"] += [(tf, 74, 0.85), (tf + 2 * beat, 81, 0.5)]
    return ev


# ----------------------------------------------------------------------------- instruments
DETUNE_CENTS = np.array([-17.0, -9.0, -3.5, 3.5, 9.0, 17.0])
DETUNE_PANS = np.array([-0.85, 0.55, -0.3, 0.3, -0.55, 0.85])
BELL_PARTIALS = ((1.0, 1.0, 2.0), (1.0025, 0.35, 2.0), (2.0, 0.3, 1.2), (3.01, 0.11, 0.65),
                 (4.17, 0.05, 0.4), (5.43, 0.025, 0.25))          # (ratio, amplitude, decay s): glass


def place2(buf, w, t, gain=1.0):
    """Overlap-add a stereo one-shot."""
    i0 = int(round(t * SR))
    w = w[max(0, -i0):]
    i0 = max(i0, 0)
    m = min(len(w), buf.shape[0] - i0)
    if m > 0:
        buf[i0:i0 + m] += gain * w[:m]


def render_pad(plan, rng):
    """Six detuned PolyBLEP saws per note panned wide, plus a soft triangle body on the root.
    Slow attack, long release; the low-pass sweep is applied to the whole bus afterwards."""
    n, out = plan.n, np.zeros((plan.n, 2))
    gl, gr = pan_gains(DETUNE_PANS)
    det = 2.0 ** (DETUNE_CENTS / 1200.0)
    for k, (t0, t1, name, sec) in enumerate(plan.chords):
        bass, voicing, _ = CHORDS[name]
        notes = [(m, 1.0) for m in voicing] + ([(voicing[-1] + 12, 0.4)] if sec == "lift" else [])
        i0, hold = int(round(t0 * SR)), int(round((t1 - t0) * SR))
        L = min(hold + int(1.8 * SR), n - i0)
        if L <= 0:
            continue
        env = np.ones(L)
        a = min(L, int((2.5 if k == 0 else min(0.9, 0.6 * (t1 - t0))) * SR))
        env[:a] = rise(a)
        if hold < L:
            env[hold:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, L - hold + 1) / (1.8 * SR))
        for m, g in notes:
            bank = saw_bank(mtof(m) * det, L, rng.random(6))
            out[i0:i0 + L, 0] += (g * env) * (gl @ bank)
            out[i0:i0 + L, 1] += (g * env) * (gr @ bank)
        ph = 2.0 * np.pi * float(mtof(bass + 12)) * np.arange(L) / SR + 2.0 * np.pi * rng.random()
        out[i0:i0 + L] += (0.5 * env * (np.sin(ph) - np.sin(3.0 * ph) / 9.0))[:, None] * 0.7071
    return out


def pluck_wave(m, cache):
    """Additive pluck: saw/square-ish partials whose upper harmonics die faster (a built-in
    closing filter). Band-limited by construction (partials stop at 7 kHz)."""
    if m not in cache:
        f0 = float(mtof(m))
        t = np.arange(int(0.9 * SR)) / SR
        y = np.zeros_like(t)
        for k in range(1, int(7000.0 // f0) + 1):
            amp = (1.0 if k % 2 else 0.55) / k
            y += amp * np.exp(-t / (0.22 / (1.0 + 0.6 * (k - 1)))) * np.sin(2.0 * np.pi * k * f0 * t)
        a = int(0.003 * SR)
        y[:a] *= rise(a)
        cache[m] = fade_tail(y, 20) / np.abs(y).max()
    return cache[m]


def render_arp(plan, ev):
    out, cache = np.zeros((plan.n, 2)), {}
    for t, m, vel, pan in ev["arp"]:
        place(out, pluck_wave(m, cache), t, vel, pan)
    return out


def render_bass(plan):
    """Soft sub: one continuous-phase sine (+ a little 2nd/3rd harmonic, tanh-saturated)
    following the chord roots, gently re-articulated at each chord change. Mono."""
    n = plan.n
    f, art = np.empty(n), np.ones(n)
    w = int(0.05 * SR)
    dip = 1.0 - 0.8 * np.sin(np.pi * np.arange(2 * w) / (2 * w)) ** 2
    for j, (t0, t1, name, _) in enumerate(plan.chords):
        i0, i1 = int(round(t0 * SR)), min(n, int(round(t1 * SR)))
        f[i0:i1] = mtof(CHORDS[name][0])
        if j and w <= i0 <= n - w:
            art[i0 - w:i0 + w] = np.minimum(art[i0 - w:i0 + w], dip)
    a = math.exp(-1.0 / (0.008 * SR))                          # 8 ms glide
    f, _ = signal.lfilter([1.0 - a], [1.0, -a], f, zi=[a * f[0]])
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.22 * np.sin(2.0 * ph) + 0.06 * np.sin(3.0 * ph)
    y = np.tanh(1.5 * x) / math.tanh(1.5 * 1.3)
    return biquad(y * art, "lp", 420.0, 0.6)


def kick_wave():
    t = np.arange(int(0.45 * SR)) / SR
    f = 47.0 + 75.0 * np.exp(-t / 0.028)                       # soft pitch drop, no beater click
    y = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17)
    a = int(0.0015 * SR)
    y[:a] *= rise(a)
    return fade_tail(np.tanh(1.4 * y) / math.tanh(1.4), 30)


def noise_hit(rng, length, attack, tau, kind, fc):
    t = np.arange(int(length * SR)) / SR
    y = butter(rng.standard_normal(len(t)), kind, fc) * np.exp(-t / tau)
    a = max(2, int(attack * SR))
    y[:a] *= rise(a)
    return fade_tail(y, 5) / np.abs(y).max()


def clap_wave(rng):
    t = np.arange(int(0.32 * SR)) / SR
    env = sum(smoothstep((t - d) / 0.0004) * np.exp(-np.maximum(t - d, 0.0) / 0.0035) for d in (0.0, 0.009, 0.018))
    env = env + 0.6 * smoothstep((t - 0.024) / 0.001) * np.exp(-np.maximum(t - 0.024, 0.0) / 0.065)
    y = butter(rng.standard_normal(len(t)) * env, "bp", (900.0, 3800.0))
    a = int(0.0005 * SR)
    y[:a] *= rise(a)
    return fade_tail(y, 10) / np.abs(y).max()


def rim_wave(rng):
    t = np.arange(int(0.12 * SR)) / SR
    y = np.sin(2 * np.pi * 620 * t) * np.exp(-t / 0.012) + 0.45 * np.sin(2 * np.pi * 1290 * t) * np.exp(-t / 0.006)
    y = y + 0.15 * butter(rng.standard_normal(len(t)), "hp", 2500.0) * np.exp(-t / 0.004)
    a = int(0.0004 * SR)
    y[:a] *= rise(a)
    return fade_tail(y, 8) / np.abs(y).max()


def render_drums(plan, ev, rng):
    n = plan.n
    kick, hats, clap, rim = (np.zeros((n, 2)) for _ in range(4))
    kw = kick_wave()
    for t, v in ev["kick"]:
        place(kick, kw, t, v)
    ch = [noise_hit(rng, 0.09, 0.0009, 0.018, "bp", (6500.0, 13000.0)) for _ in range(4)]  # closed hat
    sh = [noise_hit(rng, 0.15, 0.007, 0.035, "bp", (4500.0, 9500.0)) for _ in range(4)]  # shaker
    oh = [noise_hit(rng, 0.45, 0.0010, 0.11, "bp", (6000.0, 14000.0)) for _ in range(2)]  # open hat
    for j, (t, v) in enumerate(ev["hat"]):
        place(hats, ch[j % 4], t, v, 0.25)
    for j, (t, v) in enumerate(ev["shk"]):
        place(hats, sh[j % 4], t, 0.5 * v, -0.3)
    for j, (t, v) in enumerate(ev["ohat"]):
        place(hats, oh[j % 2], t, 0.55 * v, 0.2)
    cw = [clap_wave(rng) for _ in range(2)]
    for j, (t, v) in enumerate(ev["clap"]):
        place(clap, cw[j % 2], t, v, 0.05)
    rw = rim_wave(rng)
    for t, v in ev["rim"]:
        place(rim, rw, t, v, -0.15)
    return kick, hats, clap, rim


def bell_wave(m, cache):
    if m not in cache:
        f0 = float(mtof(m))
        t = np.arange(int(5.0 * SR)) / SR
        y = sum(a * np.exp(-t / tau) * np.sin(2.0 * np.pi * r * f0 * t)
                for r, a, tau in BELL_PARTIALS if r * f0 < 0.45 * SR)
        a = int(0.004 * SR)
        y[:a] *= rise(a)
        cache[m] = fade_tail(y, 1200) / np.abs(y).max()
    return cache[m]


def render_bells(plan, ev):
    out, cache = np.zeros((plan.n, 2)), {}
    for j, (t, m, v) in enumerate(ev["bell"]):
        place(out, bell_wave(m, cache), t, v, (-0.35, 0.35)[j % 2])
    return out


def render_fx(plan, ev, rng):
    """Transitions: filtered-noise risers into the groove sections, a soft sub 'impact' on
    their downbeat, a falling noise sweep into the break, a high shimmer into the outro."""
    out = np.zeros((plan.n, 2))
    for T, dur in ev["riser"]:
        L = max(2, int(dur * SR))
        x = np.arange(L) / L
        y = tv_filter(rng.standard_normal((L, 2)), 300.0 * (5000.0 / 300.0) ** (x ** 1.4), "lp", 0.8, 2, 128)
        place2(out, fade_tail(butter(y, "hp", 250.0) * (x ** 2.5)[:, None], 40), T - dur, 0.3)
    t = np.arange(int(3.0 * SR)) / SR
    boom = np.sin(2.0 * np.pi * np.cumsum(40.0 + 28.0 * np.exp(-t / 0.15)) / SR) * np.exp(-t / 0.55)
    boom[:int(0.006 * SR)] *= rise(int(0.006 * SR))
    shim = butter(rng.standard_normal((len(t), 2)), "hp", 6000.0) * (np.exp(-t / 0.9) * smoothstep(t / 0.03))[:, None]
    impact = fade_tail(0.8 * boom[:, None] + 0.1 * shim, 200)
    for T, v in ev["impact"]:
        place2(out, impact, T, v)
    for T, dur in ev["down"]:
        L = int(dur * SR)
        x = np.arange(L) / L
        y = tv_filter(rng.standard_normal((L, 2)), 4000.0 * (250.0 / 4000.0) ** x, "lp", 0.7, 2, 128)
        place2(out, fade_tail(y * ((1 - x) ** 1.6 * smoothstep(x / 0.03))[:, None], 40), T, 0.3)
    for T, v in ev["shimmer"]:
        place2(out, fade_tail(0.12 * shim * np.exp(-t / 1.5)[:, None], 200), T, v)
    return out


# ----------------------------------------------------------------------------- effects
def pingpong(x, beat, frac=0.75, fb=0.42, repeats=8):
    """Tempo-synced ping-pong delay (dotted eighth): odd repeats left, even repeats right,
    each one a little darker and thinner. x is mono."""
    n, d = len(x), int(round(frac * beat * SR))
    out = np.zeros((n, 2))
    bl, al = rbj("lp", 3200.0, 0.6)
    bh, ah = rbj("hp", 260.0, 0.6)
    e, g = x, 1.0
    for r in range(1, repeats + 1):
        off = r * d
        if off >= n:
            break
        e = signal.lfilter(bl, al, signal.lfilter(bh, ah, e))
        out[off:, (r - 1) % 2] += g * e[:n - off]
        g *= fb
    return out


def reverb_ir(rng, seconds=4.0, rt60=(3.2, 2.5, 1.2), predelay=0.02):
    """Synthetic stereo impulse response: decorrelated noise per channel, exponentially
    decaying per band (lows 3.2 s, mids 2.5 s, highs 1.2 s RT60), soft onset, pre-delay."""
    t = np.arange(int(seconds * SR)) / SR
    chans = []
    for _ in range(2):
        nz = rng.standard_normal(len(t))
        lo, hi = butter(nz, "lp", 500.0), butter(nz, "hp", 4000.0)
        y = sum(b * np.exp(-6.9078 * t / rt) for b, rt in zip((lo, nz - lo - hi, hi), rt60))
        y = fade_tail(y * smoothstep(t / 0.015), 300)
        chans.append(np.concatenate([np.zeros(int(predelay * SR)), y]))
    ir = np.stack(chans, axis=1)
    return ir / np.sqrt(np.mean(np.sum(ir ** 2, axis=0)))


def reverb(send, ir):
    n = send.shape[0]
    wet = np.stack([signal.oaconvolve(send[:, c], ir[:, c])[:n] for c in range(2)], axis=1)
    return butter(butter(wet, "hp", 180.0), "lp", 7000.0)


def duck_env(kicks, n):
    """Sidechain shape per kick (4 ms look-ahead): down in 6 ms, hold, back up by 300 ms."""
    t = np.arange(int(0.32 * SR)) / SR
    shape = np.where(t < 0.006, smoothstep(t / 0.006), 1.0 - smoothstep((t - 0.03) / 0.27))
    env = np.zeros(n)
    for tk, v in kicks:
        i0 = int(round((tk - 0.004) * SR))
        s0 = max(0, -i0)
        i0 = max(0, i0)
        m = min(len(shape) - s0, n - i0)
        if m > 0:
            seg = env[i0:i0 + m]
            np.maximum(seg, v * shape[s0:s0 + m], out=seg)
    return env


def bus_compress(x, thresh_db, ratio=1.6, knee_db=6.0, rms_ms=60.0, smooth_ms=120.0):
    """Gentle stereo-linked RMS bus compressor with a soft knee. Returns (y, max reduction dB)."""
    a = math.exp(-1.0 / (rms_ms * 1e-3 * SR))
    p = signal.lfilter([1.0 - a], [1.0, -a], np.max(x * x, axis=1))
    over = 10.0 * np.log10(p + 1e-12) - thresh_db
    gr = np.where(over <= -knee_db / 2, 0.0,
                  np.where(over >= knee_db / 2, over * (1 - 1 / ratio),
                           (1 - 1 / ratio) * (over + knee_db / 2) ** 2 / (2 * knee_db)))
    a = math.exp(-1.0 / (smooth_ms * 1e-3 * SR))
    gr = signal.lfilter([1.0 - a], [1.0, -a], gr)
    return x * (10.0 ** (-gr / 20.0))[:, None], float(gr.max())


def limit(x, ceiling_db, look_ms=4.0):
    """Look-ahead soft limiter. The gain is the running minimum of the gain each sample needs,
    smoothed by a moving average no wider than that minimum window, so the smoothed gain at a
    peak can never exceed what the peak needs. A tanh knee mops up rounding residue."""
    c = 10.0 ** (ceiling_db / 20.0)
    need = np.minimum(1.0, c / np.maximum(np.max(np.abs(x), axis=1), 1e-12))
    w = 2 * int(look_ms * 1e-3 * SR) + 1
    g = uniform_filter1d(minimum_filter1d(need, size=w, mode="nearest"), size=w, mode="nearest")
    y = x * g[:, None]
    k = 0.98 * c
    ay = np.abs(y)
    y = np.where(ay > k, np.sign(y) * (k + (c - k) * np.tanh((ay - k) / (c - k))), y)
    return y, -to_db(g.min())


def lufs(y):
    """ITU-R BS.1770-4 integrated loudness (K-weighting at 48 kHz, 400 ms blocks, gated)."""
    k = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                       [1.0, -1.69065929318241, 0.73248077421585], y, axis=0)
    k = signal.lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], k, axis=0)
    c = np.concatenate([[0.0], np.cumsum(np.sum(k * k, axis=1))])
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    s = np.arange(0, len(k) - blk + 1, hop)
    z = (c[s + blk] - c[s]) / blk
    z = z[-0.691 + 10 * np.log10(z + 1e-20) > -70.0]
    if not z.size:
        return -70.0
    rel = -0.691 + 10 * math.log10(z.mean()) - 10.0
    z = z[-0.691 + 10 * np.log10(z + 1e-20) > rel]
    return -0.691 + 10 * math.log10(z.mean())


# ----------------------------------------------------------------------------- render
# Layer balance, measured over the groove sections (main, main2, lift) before mastering.
LAYER_RMS = {"pad": -22.0, "arp": -26.0, "bass": -24.0, "kick": -27.0, "hats": -37.0, "clap": -33.0}
LAYER_PEAK = {"rim": -21.0, "bells": -17.0, "fx": -16.0}          # sparse layers: set by peak
REVERB_RMS = -27.0
SENDS = {"arp": 0.25, "dly": 0.25, "bells": 0.7, "clap": 0.35, "rim": 0.25, "hats": 0.05, "fx": 0.3}


def render(plan, log=lambda s: None):
    n, beat = plan.n, plan.beat
    ev = arrange(plan)
    ref = [(int(t0 * SR), int(t1 * SR)) for nm, t0, t1 in plan.spans if nm in GROOVE] or [(0, n)]

    def norm_rms(x, target):
        num = sum(float(np.sum(x[a:b] ** 2)) for a, b in ref)
        den = sum((b - a) * x.shape[1] for a, b in ref)
        return x * 10.0 ** ((target - 10.0 * math.log10(max(num / den, 1e-24))) / 20.0)

    def norm_peak(x, target):
        pk = float(np.abs(x).max())
        return x * (10.0 ** (target / 20.0) / pk) if pk > 0 else x

    t0 = time.time()
    duck = duck_env(ev["kick"], n)
    pad = render_pad(plan, rng_for("pad"))
    pad = butter(tv_filter(pad, plan.lane("padfc"), "lp", q=0.6), "hp", 110.0)
    pad *= (plan.lane("pad") * (1.0 - 0.18 * duck))[:, None]
    pad = norm_rms(pad, LAYER_RMS["pad"])
    log(f"pad done {time.time() - t0:.1f}s")

    arp = render_arp(plan, ev)
    arp = butter(tv_filter(arp, plan.lane("arpfc"), "lp", q=0.7, stages=2), "hp", 180.0)
    arp *= (plan.lane("arp") * (1.0 - 0.12 * duck))[:, None]
    arp = norm_rms(arp, LAYER_RMS["arp"])
    dly = 0.32 * pingpong(arp.mean(axis=1), beat)
    log(f"arp + delay done {time.time() - t0:.1f}s")

    b = render_bass(plan) * plan.lane("bass") * (1.0 - 0.72 * duck)
    bass = norm_rms(np.stack([b, b], axis=1), LAYER_RMS["bass"])
    del b
    kick, hats, clap, rim = render_drums(plan, ev, rng_for("drums"))
    kick = norm_rms(kick, LAYER_RMS["kick"])
    hats = norm_rms(hats, LAYER_RMS["hats"])
    clap = norm_rms(clap, LAYER_RMS["clap"])
    rim = norm_peak(rim, LAYER_PEAK["rim"])
    bells = norm_peak(render_bells(plan, ev), LAYER_PEAK["bells"])
    fx = norm_peak(render_fx(plan, ev, rng_for("fx")), LAYER_PEAK["fx"])
    log(f"bass, drums, bells, fx done {time.time() - t0:.1f}s")

    send = pad * plan.lane("padsend")[:, None]
    for name, x in (("arp", arp), ("dly", dly), ("bells", bells), ("clap", clap), ("rim", rim),
                    ("hats", hats), ("fx", fx)):
        send += SENDS[name] * x
    wet = norm_rms(reverb(send, reverb_ir(rng_for("ir"))), REVERB_RMS)
    del send
    log(f"reverb done {time.time() - t0:.1f}s")

    mix = pad + arp + dly + bass + kick + hats + clap + rim + bells + fx + wet
    del pad, arp, dly, bass, kick, hats, clap, rim, bells, fx, wet

    # master: rumble/DC high-pass, a broad presence dip that leaves room for the narrator,
    # gentle glue compression, fades, loudness normalisation and the look-ahead soft limiter
    y = butter(mix, "hp", 25.0, order=4)
    del mix
    y = biquad(y, "peak", 2600.0, 0.8, -2.5)
    y *= 10.0 ** ((TARGET_RMS_DB - rms_db(y)) / 20.0)
    y, comp_gr = bus_compress(y, TARGET_RMS_DB - 1.0)
    t = np.arange(n) / SR
    y *= (smoothstep(t / FADE_IN_S) * (1.0 - smoothstep((t - (plan.duration - FADE_OUT_S)) / FADE_OUT_S)))[:, None]
    lim_gr = 0.0
    for _ in range(3):
        y *= 10.0 ** ((TARGET_RMS_DB - rms_db(y)) / 20.0)
        y, lim_gr = limit(y, CEILING_DB)
    log(f"master done {time.time() - t0:.1f}s")
    return y.astype(np.float32), {"bus_comp_max_gr_db": round(comp_gr, 2), "limiter_max_gr_db": round(lim_gr, 2),
                                  "events": {k: len(v) for k, v in ev.items() if v}}


# ----------------------------------------------------------------------------- checks
def analyze(y, plan):
    """Measure the finished file: levels per section, transitions, clicks, spectrum, DC."""
    yy = np.asarray(y, dtype=np.float64)
    n = len(yy)
    cs = np.concatenate([[0.0], np.cumsum(np.mean(yy * yy, axis=1))])

    def seg_db(a, b):
        return 10.0 * math.log10(max((cs[b] - cs[a]) / max(b - a, 1), 1e-24))

    def band_share(x):
        f, p = signal.welch(x, fs=SR, nperseg=8192, axis=0)
        p = p.sum(axis=1)
        tot = p[(f >= 20) & (f <= 20000)].sum() + 1e-30
        return {k: float(p[(f >= lo) & (f < hi)].sum() / tot)
                for k, (lo, hi) in (("20-250Hz", (20, 250)), ("1k-4kHz", (1000, 4000)), (">4kHz", (4000, 20001)))}

    starts = [(nm, b0 * plan.bar) for nm, b0, _ in plan.secs]
    ends = [t for _, t in starts[1:]] + [plan.duration]
    sections = []
    for (nm, t0), t1 in zip(starts, ends):
        a, b = int(round(t0 * SR)), min(n, int(round(t1 * SR)))
        sections.append({"name": nm, "start_s": round(t0, 3), "bar": int(round(t0 / plan.bar)),
                         "rms_dbfs": round(seg_db(a, b), 2), "peak_dbfs": round(to_db(np.abs(yy[a:b]).max()), 2),
                         "share_1k_4k": round(band_share(yy[a:b])["1k-4kHz"], 4)})

    w, hop = int(0.5 * SR), int(0.05 * SR)

    def jump(T, span=2.5):                     # largest RMS change between adjacent 0.5 s windows
        best = 0.0
        for i in range(int((T - span) * SR), int((T + span) * SR), hop):
            if FADE_IN_S * SR + w <= i <= n - w - FADE_OUT_S * SR:   # the deliberate fades are exempt
                best = max(best, abs(seg_db(i, i + w) - seg_db(i - w, i)))
        return round(best, 2)

    fade_from = plan.duration - FADE_OUT_S
    trans = [{"into": nm, "at_s": round(t0, 3), "max_jump_db": jump(t0)} for nm, t0 in starts[1:] if t0 + 2.5 < fade_from]
    trans.append({"into": "final chord", "at_s": round(plan.tf, 3), "max_jump_db": jump(plan.tf, 1.5)})
    groove = [(t0, t1) for (nm, t0), t1 in zip(starts, ends) if nm in GROOVE]
    steady = jump(0.5 * (groove[0][0] + groove[0][1]), 5.0) if groove else None

    d = np.max(np.abs(np.diff(yy, axis=0)), axis=1)
    loc = np.sqrt(uniform_filter1d(d * d, size=int(0.02 * SR)))
    sus = np.flatnonzero((d > 0.02) & (d > 8.0 * loc))
    peak, rms = to_db(np.abs(yy).max()), rms_db(yy)
    dc = [float(v) for v in yy.mean(axis=0)]
    share = band_share(yy)
    checks = {
        "duration_ok": abs(n / SR - plan.duration) <= 0.010,
        "finite_ok": bool(np.isfinite(yy).all()),
        "peak_ok": peak <= -1.0,
        "rms_ok": abs(rms - TARGET_RMS_DB) <= 1.0,
        "dc_ok": max(abs(v) for v in dc) < 1e-4,
        "band_1k_4k_ok": share["1k-4kHz"] <= 0.12,
        "clicks_ok": len(sus) == 0,
        "transitions_ok": all(t["max_jump_db"] <= 4.0 for t in trans),
        "ends_silent_ok": seg_db(n - int(0.05 * SR), n) < -60.0,
    }
    return {"peak_dbfs": round(peak, 2), "rms_dbfs": round(rms, 2), "lufs_integrated": round(lufs(yy), 2),
            "sections": sections, "transitions": trans, "steady_state_jump_db": steady,
            "band_share": {k: round(v, 4) for k, v in share.items()},
            "clicks": {"suspects": int(len(sus)), "first_at_s": [round((i + 1) / SR, 4) for i in sus[:5]],
                       "max_sample_step": round(float(d.max()), 4)},
            "dc_offset": [round(v, 7) for v in dc],
            "lr_correlation": round(float(np.corrcoef(yy[:, 0], yy[:, 1])[0, 1]), 3),
            "checks": checks}


def spectrogram_png(y, plan, path):
    """Diagnostic picture: log-frequency spectrogram on a one-hue sequential ramp with the
    1 k / 4 kHz voice band gridded and section starts marked, plus a short-term RMS strip
    on its own axis underneath (dashed line: the final chord)."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy import fft as sfft
    mono = np.asarray(y, dtype=np.float32).mean(axis=1)
    nfft, hop, W, H, HR, L, T, B = 4096, 2048, 1400, 360, 110, 66, 28, 34
    nfr = 1 + (len(mono) - nfft) // hop
    frames = np.lib.stride_tricks.sliding_window_view(mono, nfft)[::hop][:nfr] * np.hanning(nfft).astype(np.float32)
    S = np.abs(sfft.rfft(frames, axis=1, workers=-1)) ** 2
    edges = np.linspace(0, nfr, W + 1).astype(int)
    S = np.add.reduceat(S, edges[:-1], axis=0) / np.diff(edges)[:, None]
    C = np.concatenate([np.zeros((W, 1)), np.cumsum(S, axis=1, dtype=np.float64)], axis=1)
    fe = np.geomspace(30.0, 16000.0, H + 1) * nfft / SR + 0.5

    def cat(x):
        i = np.clip(np.floor(x).astype(int), 0, C.shape[1] - 2)
        return C[:, i] * (1 - (x - i)) + C[:, i + 1] * (x - i)
    D = 10 * np.log10(np.maximum((cat(fe[1:]) - cat(fe[:-1])) / np.diff(fe), 0) + 1e-20)
    top = np.percentile(D, 99.8)
    v = np.clip((D - (top - 75.0)) / 75.0, 0.0, 1.0).T[::-1]
    cols = np.array([[13, 17, 23], [20, 50, 88], [38, 112, 178], [116, 185, 232], [236, 246, 255]], float)
    rgb = np.stack([np.interp(v, [0.0, 0.3, 0.6, 0.85, 1.0], cols[:, c]) for c in range(3)], axis=-1)
    img = Image.new("RGB", (L + W + 14, T + H + 10 + HR + B), (13, 17, 23))
    img.paste(Image.fromarray(rgb.astype(np.uint8)), (L, T))
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    ink, grid, mark = (205, 210, 218), (78, 86, 98), (235, 235, 235)

    def fy(f):
        return T + H - math.log(f / 30.0) / math.log(16000.0 / 30.0) * H

    def x_of(t):
        return L + t / plan.duration * W
    for f, lab in ((100, "100 Hz"), (1000, "1 kHz"), (4000, "4 kHz"), (10000, "10 kHz")):
        d.line([(L, fy(f)), (L + W, fy(f))], fill=grid)
        d.text((4, fy(f) - 6), lab, fill=ink, font=font)
    y0 = T + H + 10
    for nm, b0, _ in plan.secs:
        x = x_of(b0 * plan.bar)
        d.line([(x, T - 4), (x, y0 + HR)], fill=mark)
        d.text((x + 3, 6), nm, fill=ink, font=font)
    for yy in range(T, y0 + HR, 6):
        d.line([(x_of(plan.tf), yy), (x_of(plan.tf), yy + 2)], fill=mark)
    p = np.mean(np.asarray(y, np.float64) ** 2, axis=1)
    cs = np.concatenate([[0.0], np.cumsum(p)])
    w = int(0.4 * SR)
    a = np.clip((np.arange(W) + 0.5) / W * len(p) - w / 2, 0, len(p) - w).astype(int)
    r = 10 * np.log10((cs[a + w] - cs[a]) / w + 1e-12)

    def ry(db):
        return y0 + HR - (min(max(db, -50.0), -5.0) + 50.0) / 45.0 * HR
    d.rectangle([L, y0, L + W, y0 + HR], outline=grid)
    for xx in range(L, L + W, 8):
        d.line([(xx, ry(-20)), (xx + 4, ry(-20))], fill=grid)
    d.text((4, ry(-20) - 6), "-20 dBFS", fill=ink, font=font)
    d.line([(L + i, ry(val)) for i, val in enumerate(r)], fill=(116, 185, 232), width=2)
    d.text((L + 6, y0 + 4), "short-term RMS, 0.4 s window (axis -50 to -5 dBFS)", fill=ink, font=font)
    for s in range(0, int(plan.duration) + 1, 30):
        d.line([(x_of(s), y0 + HR), (x_of(s), y0 + HR + 4)], fill=ink)
        d.text((x_of(s) - 10, y0 + HR + 8), f"{s // 60}:{s % 60:02d}", fill=ink, font=font)
    img.save(path)


def compact_json(d):
    """Valid JSON, one line per key and one line per list item, so the summary stays short."""
    rows = []
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            rows.append(f" {json.dumps(k)}: [\n" + ",\n".join("   " + json.dumps(x) for x in v) + "\n ]")
        else:
            rows.append(f" {json.dumps(k)}: {json.dumps(v)}")
    return "{\n" + ",\n".join(rows) + "\n}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Procedurally synthesized music bed (numpy + scipy only).")
    ap.add_argument("--duration", type=float, default=DEFAULT_DURATION, help="seconds (default 215)")
    ap.add_argument("--out", default="/tmp/fsl/music.wav", help="output WAV (48 kHz stereo float32)")
    ap.add_argument("--sections", default=None,
                    help="comma list of start_seconds:name, names " + ", ".join(NAMES)
                         + " (default: the 215 s plan scaled to --duration)")
    ap.add_argument("--bpm", type=float, default=100.0, help="tempo (default 100)")
    ap.add_argument("--spectrogram", default=None,
                    help="PNG path (default: music_spectrogram.png beside --out; 'none' skips it)")
    args = ap.parse_args(argv)
    if args.duration < 30.0:
        ap.error("--duration must be at least 30 s")
    t_start = time.time()
    plan = Plan(args.duration, args.sections or default_sections(args.duration), args.bpm)
    y, info = render(plan, lambda s: print(f"[music] {s}", file=sys.stderr, flush=True))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out), SR, y)
    sr, y2 = wavfile.read(str(out))                       # check the file as written
    res = analyze(y2, plan)
    res["checks"]["format_ok"] = sr == SR and y2.ndim == 2 and y2.shape[1] == 2
    png = None
    if (args.spectrogram or "").lower() != "none":
        png = Path(args.spectrogram) if args.spectrogram else out.with_name("music_spectrogram.png")
        spectrogram_png(y2, plan, png)
    summary = {"out": str(out), "spectrogram": str(png) if png else None,
               "duration_s": round(len(y2) / sr, 4), "sample_rate": sr, "channels": int(y2.shape[1]),
               "format": "WAV float32", "tempo_bpm": plan.bpm, "time_signature": "4/4",
               "bar_s": round(plan.bar, 4), "key": "D major / B minor (vi-IV-I-V family)", "seed": SEED,
               "final_chord_s": round(plan.tf, 3), **res, "master": info,
               "all_checks_passed": all(res["checks"].values()), "render_s": round(time.time() - t_start, 1)}
    print(compact_json(summary))
    return 0 if all(res["checks"][k] for k in ("duration_ok", "finite_ok", "peak_ok", "format_ok")) else 2


if __name__ == "__main__":
    sys.exit(main())
