#!/usr/bin/env python3
"""The narrated readout video of the startup survey. Run through animate.py:

    python scripts/startup_landscape/animate.py tts      # speak NARRATION -> $SL_VIDEO_DIR/narration/*.flac, lines.json
    python scripts/startup_landscape/animate.py video    # render, mix and mux -> $SL_VIDEO_DIR/startup_landscape_readout.mp4
    python scripts/startup_landscape/animate.py check-lines   # each line heard back on its own (faster-whisper)
    python scripts/startup_landscape/animate.py check    # the encoded file's audio heard back whole

Each scene is one of animate.py's drawings, driven by the narration: a scene lasts as long as its
lines, and what moves on screen is timed to the line that describes it. A line says only what is on
screen while it is said. Its numbers are in animate.EXPECT, which is checked against the data files. The few
statements taken from the survey's prose instead (who left Citrine, the chief-executive and direction changes,
Emerald Cloud Lab's move, Bruker and Atinary, CuspAI's partners, the companies with no team-size series) are
listed in docs/startup-landscape/video/README.md, with where each was read.

The voice is Kokoro v1.0 (82M parameters, Apache-2.0 open weights), stock voice af_heart at 0.96 speed,
as in the lab's other videos: no reference audio, nobody's voice cloned. `text` is what the subtitles
show; `say` is the same sentence written the way the voice should read it (numbers and years in words).
"""
import json
import math
import multiprocessing
import os
import re
import subprocess
import sys

import numpy as np

import animate as M

A = M.A
NDIR = os.path.join(M.WORK, "narration")
OUT_MP4 = os.path.join(M.WORK, "startup_landscape_readout.mp4")
VOICE, SPEED, SR, OUT_SR = "af_heart", 0.96, 24000, 48000
KOKORO = (os.environ.get("KOKORO_MODEL", "/tmp/kokoro/kokoro-v1.0.onnx"),
          os.environ.get("KOKORO_VOICES", "/tmp/kokoro/voices-v1.0.bin"))
MODEL_SHA256 = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
                "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
LEAD, GAP, TAIL = 0.7, 0.5, 1.1      # seconds of silence before a scene's first line, between lines, after the last
LINE_RMS_DB = -19.0
HALF_RATE = {"team": 2}              # eight panels a frame: drawn at 12.5 fps, each frame shown twice

NARRATION = [  # (scene, id, text, say or None)
    ("title", "t1",
     "This is a readout of the lab's survey of 25 AI-for-materials and self-driving-lab startups: what they raised, "
     "how their teams grew, and who they hire. It draws on registry filings, archived team pages, and 974 job postings.",
     "This is a readout of the lab's survey of twenty-five AI for materials and self-driving-lab startups: what they "
     "raised, how their teams grew, and who they hire. It draws on registry filings, archived team pages, and nine "
     "hundred seventy-four job postings."),
    ("funding", "a1",
     "First, the money. Companies funded before 2024 raised in small steps over many years. Citrine reached $66 million "
     "across six rounds, and Emerald Cloud Lab about $100 million. No single round passed $97 million.",
     "First, the money. Companies funded before twenty twenty-four raised in small steps over many years. Citrine "
     "reached sixty-six million dollars across six rounds, and Emerald Cloud Lab about a hundred million. No single "
     "round passed ninety-seven million."),
    ("funding", "a2",
     "The companies funded since 2024 raise more than that at once. Periodic Labs opened with a $300 million seed. "
     "Lila Sciences raised $550 million in seven months. And CuspAI's Series B alone was $450 million.",
     "The companies funded since twenty twenty-four raise more than that at once. Periodic Labs opened with a three "
     "hundred million dollar seed. Lila Sciences raised five hundred fifty million in seven months. And CuspAI's "
     "Series B alone was four hundred fifty million."),
    ("team", "b1",
     "Second, the people. After a round, a team does not jump; it builds. Periodic had 28 people on LinkedIn a week "
     "after its seed, 36 three months later, and 110 by late November. Lila went from 147 to 567 in sixteen months. "
     "Medra and CuspAI each more than doubled in a year.",
     "Second, the people. After a round, a team does not jump; it builds. Periodic had twenty-eight people on LinkedIn "
     "a week after its seed, thirty-six three months later, and a hundred and ten by late November. Lila went from a "
     "hundred forty-seven to five hundred sixty-seven in sixteen months. Medra and CuspAI each more than doubled in a "
     "year."),
    ("team", "b2",
     "Where no large round came, teams shrank. Citrine went from 84 to 68, Mitra Chem from a peak of 67 to 46, and "
     "Aionics from 17 to 12. Chemify, an older company that kept raising, kept growing.",
     "Where no large round came, teams shrank. Citrine went from eighty-four to sixty-eight, Mitra Chem from a peak of "
     "sixty-seven to forty-six, and Aionics from seventeen to twelve. Chemify, an older company that kept raising, kept "
     "growing."),
    ("team", "b3",
     "These are people who list the company on LinkedIn, read from archived pages. They show the trend, not the payroll.",
     None),
    ("postings", "c1",
     "Third, the jobs. Until 2025, these companies posted a handful of roles a quarter.",
     "Third, the jobs. Until twenty twenty-five, these companies posted a handful of roles a quarter."),
    ("postings", "c2",
     "Then Periodic Labs posted its first 13 roles, a week before it announced its seed. Eight of them were lab hardware "
     "and facilities: automation, controls, mechanical, reliability, robotics and systems engineers, and a facilities "
     "manager.",
     "Then Periodic Labs posted its first thirteen roles, a week before it announced its seed. Eight of them were lab "
     "hardware and facilities: automation, controls, mechanical, reliability, robotics and systems engineers, and a "
     "facilities manager."),
    ("postings", "c3",
     "After the 2025 rounds, postings ran at about a hundred a quarter, nearly half of them Lila's.",
     "After the twenty twenty-five rounds, postings ran at about a hundred a quarter, nearly half of them Lila's."),
    ("postings", "c4",
     "Companies that build labs hire lab people. Computational ones hire for the market: since CuspAI's Series B, "
     "13 of its 22 new roles are in partnerships, programs, product and talent.",
     "Companies that build labs hire lab people. Computational ones hire for the market: since CuspAI's Series B, "
     "thirteen of its twenty-two new roles are in partnerships, programs, product and talent."),
    ("pay", "d1",
     "Fourth, what lab roles pay, from the ranges companies publish. An Emerald Cloud Lab operator: $20 to $26 an hour. "
     "Its shift manager: $70,000 to $90,000 a year. Technicians at Radical AI and Lila: from the high sixties to "
     "$115,000.",
     "Fourth, what lab roles pay, from the ranges companies publish. An Emerald Cloud Lab operator: twenty to twenty-six "
     "dollars an hour. Its shift manager: seventy to ninety thousand dollars a year. Technicians at Radical AI and "
     "Lila: from the high sixties to a hundred fifteen thousand."),
    ("pay", "d2",
     "Periodic pays more: $45 to $67 an hour for a contract lab technician, $200,000 to $250,000 for an automation "
     "engineer, and up to $350,000 for a research scientist.",
     "Periodic pays more: forty-five to sixty-seven dollars an hour for a contract lab technician, two hundred to two "
     "hundred fifty thousand for an automation engineer, and up to three hundred fifty thousand for a research "
     "scientist."),
    ("pay", "d3", "These are the figures to price a staffing plan against.", None),
    ("turnover", "e1",
     "Fifth, who leaves. Emerald Cloud Lab's team page has held near a hundred people for six years, but its "
     "laboratory operations group went from 40 to 6.",
     "Fifth, who leaves. Emerald Cloud Lab's team page has held near a hundred people for six years, but its "
     "laboratory operations group went from forty to six."),
    ("turnover", "e2",
     "At Citrine, the co-founder and chief science officer left in 2022, and five of the seven functional heads "
     "listed in 2019 were gone by the end of 2023.",
     "At Citrine, the co-founder and chief science officer left in twenty twenty-two, and five of the seven functional "
     "heads listed in twenty nineteen were gone by the end of twenty twenty-three."),
    ("turnover", "e3",
     "Mattiq and Aionics changed chief executives, and Orbital and Tetsuwan changed direction.", None),
    ("vcl", "f1",
     "For the Vertical Cloud Lab, three things carry over. One: the nearest staffing model is Emerald Cloud Lab, which "
     "hired in Pittsburgh for Carnegie Mellon's cloud lab: operators, a shift manager and a scientific operations role.",
     None),
    ("vcl", "f2",
     "Two: plan for hiring to trail the money. Periodic's team grew by 8 people in the three months after its seed, "
     "and by 74 in the eleven months after that.",
     "Two: plan for hiring to trail the money. Periodic's team grew by eight people in the three months after its seed, "
     "and by seventy-four in the eleven months after that."),
    ("vcl", "f3",
     "Three: industry money reaches labs like this one through strategic stakes and consortia more than venture "
     "rounds: Bruker's stake in Atinary, and CuspAI's materials foundry, with more than 45 founding partners.",
     "Three: industry money reaches labs like this one through strategic stakes and consortia more than venture "
     "rounds: Bruker's stake in Atinary, and CuspAI's materials foundry, with more than forty-five founding partners."),
    ("limits", "g1",
     "The limits. LinkedIn counts include alumni. Archive coverage is uneven, so posting counts are lower bounds. "
     "No per-person histories were collected. And three companies still have no team-size series.", None),
    ("limits", "g2",
     "Every figure here is drawn from the data in the pull request, with its sources.", None),
]
SCENES = ["title", "funding", "team", "postings", "pay", "turnover", "vcl", "limits"]
CHAPTERS = {"title": "What was surveyed", "funding": "Two funding eras", "team": "Team size after a round",
            "postings": "Who gets hired", "pay": "What lab roles pay", "turnover": "Who leaves",
            "vcl": "What carries over to the Vertical Cloud Lab", "limits": "Limits"}
IPA = {}   # word -> phonemes, for words espeak reads wrongly (none needed so far; see the heard-back check)
_TOK = None


def phonemes(text):
    global _TOK
    if _TOK is None:
        from kokoro_onnx.tokenizer import Tokenizer
        _TOK = Tokenizer()
    if not IPA:
        return _TOK.phonemize(text, lang="en-us")
    pat = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(IPA, key=len, reverse=True))) + r")(?![\w-])")
    out, pos = [], 0
    for m in pat.finditer(text):
        if text[pos:m.start()].strip():
            out.append(_TOK.phonemize(text[pos:m.start()].strip(), lang="en-us"))
        out.append(IPA[m.group(1)])
        pos = m.end()
    if text[pos:].strip():
        out.append(_TOK.phonemize(text[pos:].strip(), lang="en-us"))
    return " ".join(out)


def tts(force=False):
    """Speak each line whose spoken form changed; keep lines.json (text, spoken form, phonemes, seconds)."""
    import soundfile as sf
    os.makedirs(NDIR, exist_ok=True)
    recp = os.path.join(NDIR, "lines.json")
    rec = json.load(open(recp)) if os.path.exists(recp) else {"lines": {}}
    k, keep = None, {}
    for scene, lid, text, say in NARRATION:
        say = say or text
        path = os.path.join(NDIR, lid + ".flac")
        have = rec["lines"].get(lid)
        if not force and have and have.get("say") == say and os.path.exists(path):
            keep[lid] = dict(have, text=text, scene=scene)
            continue
        ph = phonemes(say)
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro(*KOKORO)
        y, sr = k.create(ph, voice=VOICE, speed=SPEED, lang="en-us", is_phonemes=True)
        assert sr == SR, sr
        sf.write(path, np.asarray(y, np.float32), SR, format="FLAC", subtype="PCM_16")
        y, _ = sf.read(path, dtype="float32")
        keep[lid] = {"scene": scene, "text": text, "say": say, "phonemes": ph, "seconds": round(len(y) / SR, 2)}
        print(f"{lid}: {keep[lid]['seconds']:.2f} s", flush=True)
    out = {"voice": f"Kokoro v1.0 {VOICE} (kokoro-onnx, open weights), speed {SPEED}", "rate": SR,
           "model_sha256": MODEL_SHA256, "lines": keep}
    json.dump(out, open(recp, "w"), indent=1, ensure_ascii=False)
    return out


# ------------------------------------------------------------------------------------ timing
def timeline():
    """Scene and line times (seconds from the start of the video), from the recorded line lengths."""
    rec = json.load(open(os.path.join(NDIR, "lines.json")))["lines"]
    t, scenes = 0.0, []
    for name in SCENES:
        lines, u = [], LEAD
        for scene, lid, text, say in NARRATION:
            if scene == name:
                d = rec[lid]["seconds"]
                lines.append({"id": lid, "text": text, "start": round(u, 3), "end": round(u + d, 3)})
                u += d + GAP
        dur = math.ceil((u - GAP + TAIL) * M.VID_FPS) / M.VID_FPS
        scenes.append({"name": name, "start": round(t, 3), "dur": dur, "lines": lines})
        t += dur
    return scenes


def schedule(sc, data):
    """For one scene: t (seconds into it) -> (draw function, *arguments). What moves follows the lines."""
    L = {ln["id"]: (ln["start"], ln["end"], ln["end"] - ln["start"]) for ln in sc["lines"]}
    name, lerp = sc["name"], M.lerp
    if name == "title":
        s, e, d = L["t1"]
        return lambda t: (M.draw_title, lerp([(s, 0), (s + 0.25 * d, 1), (s + 0.5 * d, 1), (s + 0.82 * d, 3)], t),
                          data["facts"])
    if name == "funding":
        (s1, e1, d1), (s2, e2, d2) = L["a1"], L["a2"]
        p, li, cu = M.yr(M.date(2025, 9, 30)), M.yr(M.date(2025, 10, 14)), M.yr(M.date(2026, 7, 20))
        keys = [(0, 2010), (s1 + 0.12 * d1, 2010), (e1, 2024.0), (s2, 2024.0), (s2 + 0.30 * d2, p - 0.02),
                (s2 + 0.42 * d2, li + 0.14), (s2 + 0.55 * d2, li + 0.2), (s2 + 0.80 * d2, cu - 0.02),
                (s2 + 0.92 * d2, cu + 0.14), (e2 + 0.4, M.END)]
        return lambda t: (M.draw_funding, lerp(keys, t), data["fund"])
    if name == "team":
        (s1, e1, d1), (s2, e2, d2) = L["b1"], L["b2"]
        top = [(0, 2023.5), (s1 + 0.12 * d1, 2025.0), (s1 + 0.86 * d1, M.END + 0.02)]
        bot = [(0, 2023.5), (s2, 2023.5), (s2 + 0.85 * d2, M.END + 0.02)]
        return lambda t: (M.draw_team, lerp(top, t), lerp(bot, t), data["team"])
    if name == "postings":
        (s1, e1, d1), (s2, e2, d2), (s3, e3, d3), (s4, e4, d4) = L["c1"], L["c2"], L["c3"], L["c4"]
        keys = [(0, 0), (s1 + 0.3 * d1, 0), (e1, 10), (s2, 10), (s2 + 1.6, 11), (s3, 11), (s3 + 0.75 * d3, 16),
                (s4 + 0.25 * d4, 16), (s4 + 0.25 * d4 + 1.0, 17)]
        return lambda t: (M.draw_postings, lerp(keys, t), data["post"])
    if name == "pay":
        (s1, e1, d1), (s2, e2, d2) = L["d1"], L["d2"]
        keys = [(0, 0), (s1 + 0.28 * d1, 0), (s1 + 0.45 * d1, 1), (s1 + 0.62 * d1, 2), (e1, 6), (s2, 6),
                (s2 + 0.38 * d2, 7), (s2 + 0.70 * d2, 11), (s2 + 0.95 * d2, 13.2)]
        return lambda t: (M.draw_pay, lerp(keys, t), data["pay"])
    if name == "turnover":
        (s1, e1, d1), (s2, e2, d2), (s3, e3, d3) = L["e1"], L["e2"], L["e3"]
        c = [(0, 2020.3), (s1 + 0.18 * d1, 2020.75), (s1 + 0.9 * d1, M.END)]
        n = [(0, 0), (s2, 0), (s2 + 0.8, 1), (s3, 1), (s3 + 0.8, 2), (s3 + 0.5 * d3, 2), (s3 + 0.5 * d3 + 0.8, 3)]
        return lambda t: (M.draw_turnover, lerp(c, t), lerp(n, t), data["cos"])
    if name == "vcl":
        (s1, e1, d1), (s2, e2, d2), (s3, e3, d3) = L["f1"], L["f2"], L["f3"]
        n = [(0, 0), (s1 + 0.3 * d1, 0), (s1 + 0.3 * d1 + 0.8, 1), (s2, 1), (s2 + 0.8, 2), (s3, 2), (s3 + 0.8, 3)]
        return lambda t: (M.draw_cards, lerp(n, t), "What carries over to the Vertical Cloud Lab",
                          "Three things from the survey that bear on staffing and funding an academic cloud lab",
                          M.VCL_ITEMS, M.SRC + "Pay ranges are as posted, 2024.")
    if name == "limits":
        s1, e1, d1 = L["g1"]
        n = [(0, 0), (s1 + 0.10 * d1, 0), (s1 + 0.18 * d1, 1), (s1 + 0.30 * d1, 1), (s1 + 0.38 * d1, 2),
             (s1 + 0.60 * d1, 2), (s1 + 0.68 * d1, 3), (s1 + 0.82 * d1, 3), (s1 + 0.90 * d1, 4)]
        return lambda t: (M.draw_cards, lerp(n, t), "The limits of this readout",
                          "What the numbers can and cannot carry", M.LIMIT_ITEMS,
                          "Data, sources and code: github.com/vertical-cloud-lab/byu-vcl/pull/267 · "
                          "narration: Kokoro v1.0 (open weights), a synthetic voice")
    raise KeyError(name)


def load_data():
    cos, rows = A.load(), M.postings()
    f = M.facts(cos, rows)
    M.check_facts(f)
    return {"cos": cos, "facts": f, "fund": M.prep_funding(cos), "team": M.prep_team(cos),
            "post": M.prep_postings(rows, f), "pay": M.prep_pay(rows)}


# ------------------------------------------------------------------------------------ rendering
_SCENES = _DATA = None


def render_scene(i):
    """Render scene i to its own H.264 file; frames that repeat are drawn once."""
    sc = _SCENES[i]
    at = schedule(sc, _DATA)
    cv = M.Canvas(M.VID_DPI)
    w, h = (int(round(v)) for v in cv.fig.bbox.size)
    out = os.path.join(M.WORK, "scenes", f"{i}_{sc['name']}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                           "-r", str(M.VID_FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-g", "50", out], stdin=subprocess.PIPE)
    surface = np.array([int(M.SURFACE[k:k + 2], 16) for k in (1, 3, 5)], np.float32)
    last, buf, problems, drawn = None, None, set(), 0
    n = int(round(sc["dur"] * M.VID_FPS))
    step = HALF_RATE.get(sc["name"], 1)
    for k in range(n):
        t = (k - k % step) / M.VID_FPS
        draw, *args = at(t)
        key = (draw.__name__,) + tuple(round(a, 4) for a in args if isinstance(a, float))
        if key != last:
            buf, last, drawn = cv.frame(draw, *args), key, drawn + 1
            problems.update(M.layout_problems(cv.fig))
        frame = buf
        if t < 0.4:                                    # each scene fades up from the surface colour
            a = M.ease(t / 0.4)
            frame = (surface * (1 - a) + buf.astype(np.float32) * a).astype(np.uint8)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    assert ff.wait() == 0
    return sc["name"], n, drawn, sorted(problems)


def audio_track(scenes, wav):
    """Each line levelled to LINE_RMS_DB and set at its time; then two-pass loudnorm to -16 LUFS, -1.5 dBTP."""
    import soundfile as sf
    from scipy.signal import resample_poly
    total = scenes[-1]["start"] + scenes[-1]["dur"]
    y = np.zeros(int(round(total * OUT_SR)) + OUT_SR, np.float32)
    for sc in scenes:
        for ln in sc["lines"]:
            x, sr = sf.read(os.path.join(NDIR, ln["id"] + ".flac"), dtype="float32")
            x = resample_poly(x, OUT_SR // sr, 1).astype(np.float32)
            x *= 10 ** (LINE_RMS_DB / 20) / max(float(np.sqrt(np.mean(x ** 2))), 1e-6)
            i0 = int(round((sc["start"] + ln["start"]) * OUT_SR))
            y[i0:i0 + len(x)] += x
    y = y[:int(round(total * OUT_SR))]
    raw = wav.replace(".wav", "_raw.wav")
    sf.write(raw, y, OUT_SR, subtype="FLOAT")            # float, so a peak over full scale is not clipped here
    base = "loudnorm=I=-16:TP=-1.5:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", base + ":print_format=json", "-f", "null",
                        "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                    f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                    "-ar", str(OUT_SR), wav], check=True)
    return m


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def video(only=()):
    global _SCENES, _DATA
    os.makedirs(os.path.join(M.WORK, "scenes"), exist_ok=True)
    _SCENES, _DATA = timeline(), load_data()
    todo = [i for i, sc in enumerate(_SCENES) if not only or sc["name"] in only]
    with multiprocessing.get_context("fork").Pool(min(4, len(todo))) as pool:
        for name, n, drawn, problems in pool.imap_unordered(render_scene, todo):
            print(f"{name}: {n} frames, {drawn} drawn", flush=True)
            for p in problems:
                print(f"  layout: {p}", flush=True)
    wav = os.path.join(M.WORK, "narration.wav")
    loud = audio_track(_SCENES, wav)
    lst = os.path.join(M.WORK, "scenes.txt")
    with open(lst, "w") as fh:
        for i, sc in enumerate(_SCENES):
            fh.write(f"file '{os.path.join(M.WORK, 'scenes', str(i) + '_' + sc['name'] + '.mp4')}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT_MP4], check=True)
    cues, k = [], 0
    for sc in _SCENES:
        for ln in sc["lines"]:
            k += 1
            cues.append(f"{k}\n{srt_time(sc['start'] + ln['start'])} --> {srt_time(sc['start'] + ln['end'])}\n{ln['text']}\n")
    open(OUT_MP4.replace(".mp4", ".srt"), "w").write("\n".join(cues))
    total = _SCENES[-1]["start"] + _SCENES[-1]["dur"]
    rec = {"file": os.path.basename(OUT_MP4), "seconds": round(total, 2), "fps": M.VID_FPS, "size": "1920x1080",
           "voice": f"Kokoro v1.0 {VOICE} (kokoro-onnx, open weights), speed {SPEED}", "loudnorm_input": loud,
           "chapters": [{"t": sc["start"], "title": CHAPTERS[sc["name"]]} for sc in _SCENES], "scenes": _SCENES}
    json.dump(rec, open(OUT_MP4.replace(".mp4", ".json"), "w"), indent=1, ensure_ascii=False)
    print(f"{OUT_MP4}: {total:.1f} s, {os.path.getsize(OUT_MP4) / 1e6:.1f} MB", flush=True)
    return rec


def contact_sheet(times=None):
    """One frame from the end of each scene (and any extra times), tiled, for checking by eye."""
    from PIL import Image
    rec = json.load(open(OUT_MP4.replace(".mp4", ".json")))
    ts = times or [sc["start"] + sc["dur"] - 0.3 for sc in rec["scenes"]]
    tiles = []
    for k, t in enumerate(ts):
        png = os.path.join(M.WORK, f"sheet_{k}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", OUT_MP4, "-frames:v", "1", "-vf",
                        "scale=960:540", png], check=True)
        tiles.append(Image.open(png))
    cols = 2
    sheet = Image.new("RGB", (960 * cols, 540 * math.ceil(len(tiles) / cols)), M.SURFACE)
    for k, im in enumerate(tiles):
        sheet.paste(im, (960 * (k % cols), 540 * (k // cols)))
    out = OUT_MP4.replace(".mp4", "_sheet.png")
    sheet.save(out)
    return out


def norm_words(t):
    from num2words import num2words
    t = t.lower().replace("-", " ").replace("%", " percent")
    t = re.sub(r"\$(\d[\d,]*)(\s*(?:million|thousand))?", lambda m: f"{m.group(1)}{m.group(2) or ''} dollars", t)
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    t = re.sub(r"\b(19|20)(\d\d)\b", lambda m: f"{num2words(int(m.group(1)))} {num2words(int(m.group(2)))}", t)
    t = re.sub(r"\d+", lambda m: num2words(int(m.group(0))), t).replace("-", " ").replace(" and ", " ")
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", t).split())


def check(model="small.en"):
    """The encoded file's own audio, transcribed whole and compared word by word with the script."""
    import jiwer
    import soundfile as sf
    from faster_whisper import WhisperModel
    wav = os.path.join(M.WORK, "check16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT_MP4, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    y, _ = sf.read(wav, dtype="float32")
    wm = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4)
    segs, _ = wm.transcribe(y, language="en", beam_size=5)
    heard = " ".join(s.text.strip() for s in segs)
    ref = " ".join(norm_words(say or text) for _, _, text, say in NARRATION)
    out = {"model": model, "file": os.path.basename(OUT_MP4), "wer": round(jiwer.wer(ref, norm_words(heard)), 4),
           "heard": heard}
    json.dump(out, open(OUT_MP4.replace(".mp4", "_heard.json"), "w"), indent=1, ensure_ascii=False)
    print("word error rate", out["wer"])
    print(heard)
    return out


def check_lines(model="small.en"):
    """Each line's recording transcribed on its own and compared with its script. Recognisers make more
    mistakes on a long file than on one sentence, so this is the check that says whether a word is wrong."""
    import jiwer
    import soundfile as sf
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    wm = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=3)
    res, refs, hyps = {}, [], []
    for _, lid, text, say in NARRATION:
        y, sr = sf.read(os.path.join(NDIR, lid + ".flac"), dtype="float32")
        segs, _ = wm.transcribe(resample_poly(y, 2, 3).astype(np.float32), language="en", beam_size=5)
        heard = " ".join(sg.text.strip() for sg in segs)
        r, h = norm_words(say or text), norm_words(heard)
        al = jiwer.process_words(r, h)
        diffs = [f"{' '.join(al.references[0][c.ref_start_idx:c.ref_end_idx])} -> "
                 f"{' '.join(al.hypotheses[0][c.hyp_start_idx:c.hyp_end_idx])}" for c in al.alignments[0] if c.type != "equal"]
        res[lid] = {"heard": heard, "wer": round(al.wer, 4), "differences": diffs}
        refs.append(r)
        hyps.append(h)
        print(lid, res[lid]["wer"], diffs, flush=True)
    out = {"model": model, "wer": round(jiwer.wer(" ".join(refs), " ".join(hyps)), 4), "lines": res}
    json.dump(out, open(os.path.join(NDIR, "check.json"), "w"), indent=1, ensure_ascii=False)
    print("word error rate over the script", out["wer"])
    return out


def main(cmd):
    if cmd == "tts":
        rec = tts(force="--force" in sys.argv)
        print(f"{sum(v['seconds'] for v in rec['lines'].values()):.1f} s of speech in {len(rec['lines'])} lines")
    elif cmd == "video":
        video([a for a in sys.argv[2:] if not a.startswith("-")])
        print(contact_sheet())
    elif cmd == "sheet":
        print(contact_sheet([float(a) for a in sys.argv[2:]] or None))
    elif cmd == "check":
        check(sys.argv[2] if sys.argv[2:] else "small.en")
    elif cmd == "check-lines":
        check_lines(sys.argv[2] if sys.argv[2:] else "small.en")
    else:
        raise SystemExit(__doc__)
