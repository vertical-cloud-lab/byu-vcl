"""Round 21, part 4: the checks, contact sheets and uploads of highlight_r21.py's two cuts.

`audit` is longform_cut_audit.py scaled down to a cut of a few minutes, reading the MP4 itself:

1. **The file**: 1280 x 720 at 30 fps, its length against the record, an audio stream.
2. **Every part is the file it names**: three frames of each part (at 25, 50 and 75 % of it, clear of the dissolves),
   frame-exact from the cut, against the source's frame for the same moment (the kept clip file at its own rate, PR
   #406's cut, the verdict card, the committed footage, the speed render, the cards), above our band. PSNR 30 dB or
   more is a match; here, with the parts lossless and one final encode, it should be 40 or more.
3. **Black or frozen stretches**: `blackdetect` (0.4 s or more) and `freezedetect` (4 s or more) at 5 fps. A freeze in
   a card or the verdict is by design; one in a moving shot is compared with the shot's own file over the same frames.
4. **The sound**: EBU R128 over the whole cut (-16 LUFS, true peak -1.5 dBTP, within 1 LU and 0.5 dB).
5. **The captions**: the subtitles (every line inside the cut, none overlapping the next, each inside its own shot);
   and on screen, our band over the clip's own (the first navy rule under row 520 is ours, at band_top, in every
   sampled frame, so no caption of the source shows above or through it).
6. **The chapters**: YouTube's rules (the first at 0:00, at least three, each at least 10 s) and the description's
   length with the triggering link.

`narration-check` hears every line back with faster-whisper (base.en and small.en) from its own WAV, as
`longform.py narration-check` does, and again (small.en) from the finished MP4's sound over the line's subtitle time.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import highlight_r21 as R  # noqa: E402
import highlight as HL  # noqa: E402
import longform as L  # noqa: E402

W, H, FPS = R.W, R.H, R.FPS
PSNR_MATCH = 30.0
FREEZE_S = 4.0
TARGET_LUFS, TARGET_TP = -16.0, -1.5


def record(cut: str) -> tuple[dict, Path]:
    c = R.CUTS[cut]
    od = R.out_dir(cut)
    return json.loads((od / c["record"]).read_text()), od / f"{c['name']}.mp4"


def cut_frame(mp4: Path, n: int) -> np.ndarray:
    return R.frames(mp4, n, 1, FPS)[0]


def expected(cut: str, p: dict, off: float, rec_part: dict) -> tuple[list[np.ndarray], tuple[slice, slice]]:
    """The source's frames for the moment `off` seconds into part p (a few, to absorb rounding), and the region of the
    frame they cover in the cut."""
    top = rec_part.get("band_top", H)
    if p["kind"] in ("clip", "render"):
        k = p["f0"] + int(np.floor(off * p["fps"] + 1e-6))
        fr = R.frames(p["file"], max(p["f0"], k - 1), 3, p["fps"])
        return fr, (slice(0, top - 4), slice(0, W))
    if p["kind"] == "ext":
        x0 = R.FIT_X
        k = p["f0"] + int(round(off * 30))
        fr = R.frames(p["file"], max(p["f0"], k - 1), 3, 30, vf=f"scale={R.FIT_W}:{R.FIT_TOP}:flags=lanczos")
        full = []
        for f in fr:
            a = np.zeros((H, W, 3), np.uint8)
            a[:R.FIT_TOP, x0:x0 + R.FIT_W] = f
            full.append(a)
        return full, (slice(0, R.FIT_TOP - 4), slice(x0, x0 + R.FIT_W))
    if p["kind"] == "still":
        return [np.asarray(R.verdict_image(cut, p))], (slice(0, H), slice(0, W))
    if p["kind"] == "card":
        title, end = R.cards(cut)
        im = title if p["key"] == "title card" else end
        return [np.asarray(im)], (slice(0, H), slice(0, W))
    # the real lab: the footage at the left, from its committed file at the same moment
    bg, (vx, vw, vh) = HL.real_background(p)
    acc = 0.0
    for f, a, b in p["clips"]:
        if off < acc + (b - a):
            t = a + off - acc
            fps = float(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                             "stream=r_frame_rate", "-of", "csv=p=0", str(HERE / f)],
                                            capture_output=True, text=True).stdout.strip()))
            k = int(np.floor(t * fps + 1e-6))
            fr = R.frames(HERE / f, max(0, k - 2), 5, fps, vf=f"scale={vw}:{vh}:flags=lanczos")
            out = []
            for x in fr:
                a_ = np.asarray(bg).copy()
                a_[HL.REAL_TOP:HL.REAL_TOP + vh, vx:vx + vw] = x
                out.append(a_)
            return out, (slice(HL.REAL_TOP, HL.REAL_TOP + vh), slice(vx, vx + vw))
        acc += b - a
    raise ValueError("off past the real lab's footage")


def match_parts(cut: str, rec: dict, mp4: Path) -> list[dict]:
    parts, _ = R.timeline(cut)
    recp = {r["part"]: r for r in rec["parts"]}
    rows = []
    for p in parts:
        rp = recp[p["key"]]
        vals = []
        for f in (0.25, 0.5, 0.75):
            off = p["seconds"] * f
            n = int(round((p["start_s"] + off) * FPS))
            a = cut_frame(mp4, n)
            off_exact = n / FPS - p["start_s"]
            near, (ys, xs) = expected(cut, p, off_exact, rp)
            vals.append(round(max(psnr(a[ys, xs], b[ys, xs]) for b in near), 1))
        row = dict(part=p["key"], kind=p["kind"], start_s=p["start_s"], seconds=round(p["seconds"], 3),
                   source=(rp.get("source") or {}).get("file", p["kind"]), psnr_db=vals, ok=min(vals) >= PSNR_MATCH)
        rows.append(row)
        print(f"  {'ok ' if row['ok'] else 'BAD'} {min(vals):5.1f} dB  {p['start_s']:7.2f} s  {p['key']:13s} "
              f"{row['source']}", flush=True)
    return rows


def psnr(a, b):
    return R.psnr(a, b)


def black_and_frozen(cut: str, mp4: Path) -> dict:
    parts, total = R.timeline(cut)
    vf = f"fps=5,scale=320:180,blackdetect=d=0.4:pix_th=0.08,freezedetect=n=-50dB:d={FREEZE_S}"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-an", "-vf", vf, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    black = [dict(start_s=float(a), end_s=float(b)) for a, b in
             re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", log)]
    starts = [float(v) for v in re.findall(r"freeze_start: ([\d.]+)", log)]
    durs = [float(v) for v in re.findall(r"freeze_duration: ([\d.]+)", log)]
    frozen = []
    for s, d in zip(starts, durs + [None] * (len(starts) - len(durs))):
        d = d if d is not None else total - s
        p = next((q for q in parts if q["start_s"] <= s + 0.5 < q["start_s"] + q["seconds"]), None)
        by_design = bool(p and p["kind"] in ("card", "still"))
        row = dict(start_s=round(s, 2), seconds=round(d, 2), part=p["key"] if p else None, by_design=by_design)
        if not by_design and p is not None and p["kind"] in ("clip", "render", "ext"):
            # does the file itself hold over the same frames? its least-alike sample against the first, as the cut's
            o0 = s - p["start_s"]
            ks = [p["f0"] + int((o0 + i * d / 4) * p["fps"]) for i in range(5)]
            own = [R.frames(p["file"], min(k, p["f1"] - 1), 1, p["fps"])[0][:500] for k in ks]
            cut_ = [R.frames(mp4, int((s + i * d / 4) * FPS), 1, FPS)[0][:500] for i in range(5)]
            own_db = min(psnr(own[0], f) for f in own[1:])
            cut_db = min(psnr(cut_[0], f) for f in cut_[1:])
            row.update(file_least_alike_db=round(own_db, 1), cut_least_alike_db=round(cut_db, 1),
                       in_source=bool(own_db >= cut_db - 3.0))
        frozen.append(row)
    return dict(black=black, frozen=frozen)


def loudness(mp4: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+)", tail).group(1))   # noqa: E731
    return dict(integrated_lufs=get("I"), lra_lu=get("LRA"), true_peak_dbtp=get("Peak"))


def bands_on_screen(cut: str, rec: dict, mp4: Path) -> list[dict]:
    """In the cut itself, at 3 fps over each shot clear of its dissolves: the first navy rule under row 520 is our
    band's (at its band_top), so no caption band of the source starts above ours."""
    parts, _ = R.timeline(cut)
    recp = {r["part"]: r for r in rec["parts"]}
    rows = []
    for p in parts:
        if p["kind"] in ("card", "still"):
            continue
        top = recp[p["key"]]["band_top"]
        until = p.get("band_until") or p["seconds"]
        t0, t1 = p["start_s"] + R.XFADE + 0.05, p["start_s"] + min(until, p["seconds"]) - R.XFADE - 0.05
        ns = range(int(t0 * FPS), int(t1 * FPS), 10)
        fr = R.frames(mp4, ns[0], len(range(ns[0], int(t1 * FPS))), FPS)[::10]
        found = [R.rule_rows(f) for f in fr]
        bad = [f for f in found if f is None or abs(f - top) > 1]
        rows.append(dict(part=p["key"], band_top=top, samples=len(found), rules_seen=sorted({f for f in found if f}),
                         ok=not bad))
        print(f"  {'ok ' if not bad else 'BAD'} {p['key']:13s} band_top {top}: rules seen {rows[-1]['rules_seen']} "
              f"in {len(found)} samples", flush=True)
    return rows


def _plain(o):
    return o.item() if hasattr(o, "item") else str(o)


def audit(cut: str) -> dict:
    rec, mp4 = record(cut)
    od = R.out_dir(cut)
    rep = dict(file=str(mp4.relative_to(HERE)), sha256=R.sha256(mp4), built=rec["built"])
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                      "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,"
                                      "sample_rate,channels", "-of", "json", str(mp4)], capture_output=True, text=True,
                                     check=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    dur = float(info["format"]["duration"])
    rep["container"] = dict(width=v["width"], height=v["height"], fps=round(int(num) / int(den), 3),
                            video_codec=v["codec_name"], audio_codec=a["codec_name"] if a else None,
                            audio_rate=int(a["sample_rate"]) if a else None, seconds=round(dur, 3),
                            record_seconds=rec["seconds"], bytes=int(info["format"]["size"]),
                            ok=(v["width"], v["height"]) == (W, H) and abs(dur - rec["seconds"]) < 0.1 and a is not None
                            and round(int(num) / int(den)) == FPS)
    print(f"file: {v['width']} x {v['height']}, {rep['container']['fps']} fps, {dur:.2f} s against {rec['seconds']} s, "
          f"audio {rep['container']['audio_codec']}", flush=True)
    print("each part against its source:", flush=True)
    parts = match_parts(cut, rec, mp4)
    rep["parts"] = dict(checked=len(parts), matched=sum(r["ok"] for r in parts),
                        lowest_psnr_db=min(min(r["psnr_db"]) for r in parts), rows=parts)
    print(f"parts: {rep['parts']['matched']} of {len(parts)} match (lowest {rep['parts']['lowest_psnr_db']} dB)")
    bf = black_and_frozen(cut, mp4)
    moving = [f for f in bf["frozen"] if not f["by_design"]]
    made = [f for f in moving if not f.get("in_source")]
    rep["black_and_frozen"] = dict(bf, black_count=len(bf["black"]), frozen_by_design=len(bf["frozen"]) - len(moving),
                                   frozen_in_moving_parts=len(moving), frozen_by_the_cut=len(made))
    print(f"black stretches: {len(bf['black'])}; frozen {FREEZE_S:g} s or more: {len(bf['frozen']) - len(moving)} by "
          f"design (cards, the verdict), {len(moving)} in moving shots, {len(moving) - len(made)} of them held in the "
          f"file too", flush=True)
    for f in moving:
        print(f"  held {f['seconds']} s at {f['start_s']} s in {f['part']}: {f}", flush=True)
    ld = loudness(mp4)
    ld["ok"] = abs(ld["integrated_lufs"] - TARGET_LUFS) <= 1.0 and ld["true_peak_dbtp"] <= TARGET_TP + 0.5
    rep["loudness"] = ld
    print(f"loudness: {ld['integrated_lufs']} LUFS (target {TARGET_LUFS}), true peak {ld['true_peak_dbtp']} dBTP, "
          f"LRA {ld['lra_lu']} LU", flush=True)
    srt = od / f"{R.CUTS[cut]['name']}.srt"
    sl = [(L._srt_s(a_), L._srt_s(b_)) for a_, b_ in
          re.findall(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)", srt.read_text())]
    overl = [i for i in range(1, len(sl)) if sl[i][0] < sl[i - 1][1] - 1e-3]
    outside = [i for i, (s, e) in enumerate(sl) if s < 0 or e > dur + 0.05]
    pp = {p["key"]: p for p in R.timeline(cut)[0]}
    spill = []
    for n_ in rec["narration"]:
        p = pp[n_["part"]]
        if n_["t"] < p["start_s"] - 1e-3 or n_["end"] > p["start_s"] + p["seconds"] + 1e-3:
            spill.append(dict(part=n_["part"], t=n_["t"], end=n_["end"], part_end=round(p["start_s"] + p["seconds"], 3)))
    rep["subtitles"] = dict(lines=len(sl), record_lines=len(rec["narration"]), overlapping=len(overl),
                            outside_film=len(outside), outside_own_shot=spill,
                            ok=bool(sl) and not overl and not outside and not spill and len(sl) == len(rec["narration"]))
    print(f"subtitles: {len(sl)} lines, {len(overl)} overlapping, {len(outside)} outside the cut, {len(spill)} running "
          f"past their own shot", flush=True)
    print("captions on screen (our band over the source's):", flush=True)
    bands = bands_on_screen(cut, rec, mp4)
    rep["bands"] = dict(checked=len(bands), ok=all(b["ok"] for b in bands), rows=bands)
    ch = rec["chapters"]
    desc = description(cut, rec, "0000000")
    rep["chapters"] = dict(count=len(ch), first_at_zero=ch[0]["stamp"] == "0:00",
                           shortest_s=min(c["seconds"] for c in ch), description_bytes=len(desc.encode()),
                           with_link_bytes=len(desc.encode()) + 110,
                           ok=ch[0]["stamp"] == "0:00" and len(ch) >= 3 and min(c["seconds"] for c in ch) >= 10
                           and len(desc.encode()) + 110 <= 5000 and "<" not in desc and ">" not in desc)
    print(f"chapters: {len(ch)}, the first at {ch[0]['stamp']}, the shortest {rep['chapters']['shortest_s']} s; "
          f"description {len(desc.encode())} bytes ({len(desc.encode()) + 110} with the link, of 5,000)", flush=True)
    rep["ok"] = all(rep[k]["ok"] for k in ("container", "loudness", "subtitles", "bands", "chapters")) and \
        rep["parts"]["matched"] == rep["parts"]["checked"] and not bf["black"] and not made
    rep["checked"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (od / "check").mkdir(exist_ok=True)
    (od / "check" / "cut_audit.json").write_text(json.dumps(rep, indent=1, default=_plain) + "\n")
    print(f"{'all checks pass' if rep['ok'] else 'SOME CHECKS FAIL'}: {(od / 'check' / 'cut_audit.json').relative_to(HERE)}")
    sheet(cut)
    return rep


def sheet(cut: str, cols: int | None = None):
    """The contact sheet: the cut's frames every few seconds (4 s for the highlight, 2 s for the overview), each
    stamped with its time, at 320 x 180."""
    rec, mp4 = record(cut)
    every = 4.0 if cut == "highlight" else 2.0
    cols = cols or (9 if cut == "highlight" else 8)
    ts = list(np.arange(every / 2, rec["seconds"], every))
    tiles = []
    for t in ts:
        a = R.frames(mp4, int(round(t * FPS)), 1, FPS, vf="scale=320:180:flags=area")[0]
        im = Image.fromarray(a.copy())
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 58, 18), fill=(0, 0, 0))
        d.text((4, 3), HL.stamp(t) if t >= 1 else "0:00", fill=(255, 255, 255), font=L.font(13))
        tiles.append(im)
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new("RGB", (cols * 324 + 4, rows * 184 + 4), (40, 42, 46))
    for i, im in enumerate(tiles):
        out.paste(im, (4 + (i % cols) * 324, 4 + (i // cols) * 184))
    p = R.out_dir(cut) / "check" / "contact_sheet.png"
    p.parent.mkdir(exist_ok=True)
    out.save(p, optimize=True)
    print(f"contact sheet: {p.relative_to(HERE)} ({len(tiles)} frames, one every {every:g} s)")


# ===================================================================================================== narration
def narration_check(cut: str, models=("base.en", "small.en")) -> list[dict]:
    import jiwer
    import soundfile as sf
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    rec, mp4 = record(cut)
    od = R.out_dir(cut)
    rows_in = rec["narration"]
    paths = L.tts(rows_in)
    asr = {m: WhisperModel(m, device="cpu", compute_type="int8") for m in models}
    tmp = Path(tempfile.mkdtemp(prefix="r21_narr_"))
    full = tmp / "cut.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", str(full)],
                   check=True)
    whole, _ = sf.read(str(full), dtype="float32")
    rows, audio = [], []

    def hear(model, y16):
        segs, _ = model.transcribe(y16, language="en", word_timestamps=True, beam_size=5)
        words = [w for sg in segs for w in sg.words]
        return "".join(w.word for w in words).strip(), words

    for i, (ln, p) in enumerate(zip(rows_in, paths)):
        y, sr = sf.read(str(p), dtype="float32")
        audio += [y, np.zeros(sr, np.float32)]
        y16 = resample_poly(y, 2, 3).astype(np.float32)
        ref = L._norm(L.spoken(ln["text"]))
        row = dict(i=i, part=ln["part"], text=ln["text"], spoken=L.spoken(ln["text"]), phonemes=L.phonemes(ln["text"]),
                   seconds=round(len(y) / sr, 2), verbatim_from_narration_json=ln["verbatim"],
                   in_cut_s=[ln["t"], ln["end"]])
        for m, model in asr.items():
            heard, words = hear(model, y16)
            o = jiwer.process_words(ref, L._norm(heard))
            diffs = [(a.type, " ".join(o.references[0][a.ref_start_idx:a.ref_end_idx]),
                      " ".join(o.hypotheses[0][a.hyp_start_idx:a.hyp_end_idx]))
                     for a in o.alignments[0] if a.type != "equal"]
            row[m] = dict(heard=heard, wer=round(o.wer, 3), diffs=diffs,
                          unsure=[(w.word.strip(), round(w.probability, 2)) for w in words if w.probability < 0.5])
        a0, a1 = max(0, int((ln["t"] - 0.15) * 16000)), int((ln["end"] + 0.25) * 16000)
        heard, _ = hear(asr[models[-1]], whole[a0:a1].astype(np.float32))
        o = jiwer.process_words(ref, L._norm(heard))
        row["from_the_mp4"] = dict(model=models[-1], heard=heard, wer=round(o.wer, 3))
        rows.append(row)
        print(f"{i:2d} {row['seconds']:5.1f} s  " + "  ".join(f"{m} {row[m]['wer']:.2f}" for m in asr) +
              f"  mp4 {row['from_the_mp4']['wer']:.2f}" +
              "".join(f"  [{m}: {d}]" for m in asr for d in row[m]["diffs"][:3]), flush=True)
    (od / "check").mkdir(exist_ok=True)
    (od / "check" / "narration_check.json").write_text(json.dumps(dict(
        voice=f"Kokoro v1.0 {L.VOICE}, speed {L.SPEED}", recognizers=[f"faster-whisper {m}" for m in models],
        note="Every line is new for this cut (none is in narration.json word for word), so every line is heard back: "
             "from its own WAV by both recognizers, and from the finished MP4 over its subtitle time by the larger.",
        say=L.SAY, ipa=L.IPA, lines=rows), indent=1, ensure_ascii=False) + "\n")
    wav = tmp / "lines.wav"
    sf.write(str(wav), np.concatenate(audio), L.SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libopus", "-b:a", "32k",
                    str(od / "check" / "lines.ogg")], check=True)
    return rows


# ===================================================================================================== upload
def description(cut: str, rec: dict, commit: str) -> str:
    lf = f"https://www.youtube.com/watch?v={R.LONGFORM['id']}"
    script = f"https://github.com/{R.REPO}/blob/{commit}/vertical-lab/highlight_r21.py"
    chap = [f"{c['stamp']} {c['chapter']}" for c in rec["chapters"]]
    if cut == "highlight":
        lines = ["BYU's vertical cloud lab design study as of 6 December 2026, in 3-D: the alloy route; the lab's own "
                 "atomizer; what the lab model gained, the newest the safety batch; floor space, and PR #410's answer "
                 "to whether the vertical lab is worth it; the whole lab at speed. Narrated.",
                 "",
                 "Every 3-D shot is cut from the clip file round 21's long-form plays, not from a video copy: "
                 f"{lf}",
                 "It replaces every earlier highlight, the newest the 1 December edition, cut from round 18: "
                 "https://www.youtube.com/watch?v=q08kX-WFmWQ",
                 ""] + chap + [
                 "",
                 "Each shot in the full video:"]
        # PR #406's cut starts at 5595.6 s in the long-form (out/longform.json), so this shot's 85.5 s is at 5681;
        # the verdict card starts at 5725.2
        extra = {"floorspace": 5681, "verdict": 5725}
        for p in rec["parts"]:
            s = p.get("source") or {}
            if s.get("in_longform_link"):
                lines.append(f"{p['title']}: {s['in_longform_link']}")
            elif p["part"] in extra:
                lines.append(f"{p['title']}: https://youtu.be/{R.LONGFORM['id']}?t={extra[p['part']]}")
        lines += ["",
                  "A 3-D animation of a design study at BYU's Vertical Cloud Lab, not footage of a working lab: two "
                  "Kardex vertical lift modules hold the instruments on powered trays, and UR12e arms on MiR250 mobile "
                  "bases work at their openings and at the floor machines. Panels that aren't measured are badged "
                  "computed or illustrative. The narration is a synthetic voice (Kokoro, an open text-to-speech "
                  "model).",
                  "The safety batch (PRs #470-#487): eighteen safety topics, from exits and the gas bank to fire "
                  "blankets and a visitor bay, in one floor layout, each prop checked against the robots' docks, lanes "
                  "and reach. A design, not an installation.",
                  "Floor space (PR #406): the same 43 instruments laid out four ways; the vertical lab takes 3,145 sq "
                  "ft against 4,280 for a conventional lab, 27 % less, and needs a 9.15 m high bay. Design layouts, not "
                  "built labs.",
                  "Is it worth it? (PR #410, a queue model replaying the digital twin's year): for the lab the twin "
                  "simulates, no. The mobile arms are 1-2 % busy, so transport never binds; money, the atomizer, the "
                  "printers and people's decisions do. Floor is the one real gain. The twin's figures are simulated.",
                  "",
                  "The real-lab shot is the lab's own AMAZEMET rePowder (https://github.com/vertical-cloud-lab/"
                  "digital-alloy-lab): 630 nickel aluminum bronze, molten and atomizing on 27 Oct 2026 "
                  "(https://youtu.be/2brsz-90seg), and its powder sieved; with 28 Oct's run, 1,015 g came out under "
                  "250 um from 1,938 g charged (DAL PR 286).",
                  "",
                  f"Cut with {script} from the kept clip files (byu-vcl/vertical-lab-renders, round 21).",
                  f"Code, notes and sources: https://github.com/{R.REPO}/tree/{commit}/vertical-lab",
                  f"PR: https://github.com/{R.REPO}/pull/318"]
        return "\n".join(lines)
    lines = ["BYU's vertical cloud lab in under a minute and a half: the whole lab and its floor, laid out for safety; "
             "the stations along its alloy route; then the lab at speed. A 3-D animation of a design study, not "
             "footage of a working lab. Narrated.",
             "",
             "It replaces every earlier overview, the newest the 2 December cut, from an older long-form: "
             "https://www.youtube.com/watch?v=RR4JHfYZnk0",
             ""] + chap + [
             "",
             "Instruments sit on powered trays inside Kardex vertical lift modules, which bring a tray to an opening "
             "when it is needed; robot arms on mobile bases work at the openings and at the machines on the floor. "
             "The alloy route runs from weighing out powders to atomizing, sieving and printing, checking the "
             "powder, machining and testing, sample prep and characterization.",
             "",
             "The safety layout on the floor (exits, a bank of gas cylinders, extinguishers for metal fires, chemical "
             "cabinets, a visitors' bay) is a design, not an installation. The narration is a synthetic voice "
             "(Kokoro, an open text-to-speech model).",
             "",
             f"The full tour, station by station (round 21): {lf}",
             "",
             f"Cut with {script} from the clip files that video plays (byu-vcl/vertical-lab-renders, round 21); the "
             f"closing shot is rendered from the 3-D lab (round 16's scene) with "
             f"https://github.com/{R.REPO}/blob/{commit}/vertical-lab/overview_speed.py",
             f"Code and notes: https://github.com/{R.REPO}/tree/{commit}/vertical-lab",
             f"PR: https://github.com/{R.REPO}/pull/318"]
    return "\n".join(lines)


V8 = HERE / "out" / "r21v8.json"


def keep(cut: str):
    """The cut's MP4 into byu-vcl/vertical-lab-renders under r21/v8/, recorded in out/r21v8.json as r21_keep.py records
    a run's files (path, sha256, bytes, size, fps, frames, seconds, its path and revision in the dataset)."""
    import time
    from huggingface_hub import CommitOperationAdd, HfApi
    import r21_keep as K
    rec, mp4 = record(cut)
    digest = R.sha256(mp4)
    if digest != rec["mp4_sha256"]:
        raise SystemExit("the MP4 isn't the one the record names")
    m = json.loads(V8.read_text()) if V8.exists() else {
        "run": "V8", "issue": "https://github.com/vertical-cloud-lab/byu-vcl/issues/303",
        "dataset": K.REPO_ID, "dataset_dir": "r21/v8", "private": True,
        "note": "Round 21, part 4 (V8): the highlight and the one-minute overview, recut from round 21's kept clip "
                "files by highlight_r21.py (out/highlight/2026-12-06/ and out/highlight/2026-12-06-overview/, where "
                "each MP4 is also committed beside its record, as every edition's is), kept in the dataset under "
                "dataset_dir. Fetch with "
                "hf_hub_download(repo_id, path, repo_type='dataset', revision=...) and HF_TOKEN; check the sha256.",
        "files": {}}
    rel = mp4.name
    e = m["files"].get(rel, {})
    if e.get("sha256") == digest and e.get("hf"):
        print(f"{rel}: already kept at {e['hf']['path']} @ {e['hf']['revision']}")
        return e
    api = HfApi(token=os.environ["HF_TOKEN"])
    ops = [CommitOperationAdd(path_in_repo=f"r21/v8/{rel}", path_or_fileobj=str(mp4))]
    for attempt in range(3):
        try:
            c = api.create_commit(K.REPO_ID, operations=ops, repo_type="dataset",
                                  commit_message=f"r21/v8 (byu-vcl #303, round 21 part 4): {rel}")
            break
        except Exception as ex:                                 # a busy hub: try again
            print(f"HF commit failed ({type(ex).__name__}: {str(ex)[:160]}), retrying", flush=True)
            time.sleep(20 * (attempt + 1))
    else:
        raise SystemExit("HF upload failed three times")
    rev = c.oid[:7] if getattr(c, "oid", None) else ""
    e = dict(kind=cut, file=str(mp4.relative_to(HERE.parent)), sha256=digest, bytes=mp4.stat().st_size,
             **K.probe(mp4), record=str((R.out_dir(cut) / R.CUTS[cut]["record"]).relative_to(HERE)),
             built=rec["built"], round=21, run="V8", hf=dict(repo=K.REPO_ID, path=f"r21/v8/{rel}", revision=rev))
    m["files"][rel] = e
    m["files"] = dict(sorted(m["files"].items()))
    V8.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    rec["kept"] = dict(e["hf"], sha256=digest, manifest="out/r21v8.json")
    (R.out_dir(cut) / R.CUTS[cut]["record"]).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(f"{rel}: {digest[:12]} {e['bytes'] / 1e6:.1f} MB -> {K.REPO_ID}/r21/v8/{rel} @ {rev}")
    return e


def youtube_record(_cut: str | None = None):
    """out/youtube.json: each cut's upload under ../highlight/<edition>/<file> (as the earlier editions are), with
    replaces (every earlier highlight or overview, as Sterling listed them) and hf (its copy under r21/v8/); on the
    upload each one replaced directly, superseded_by; the highlight and overview summaries. Privacy is read back by
    `python3 youtube_upload.py status` afterwards."""
    import youtube_upload as Y
    y = Y.load_record()
    for cut in ("highlight", "overview"):
        c = R.CUTS[cut]
        r, mp4 = record(cut)
        v = r["youtube"][-1]
        rel = f"../highlight/{c['edition']}/{mp4.name}"
        entry = dict(id=v["id"], sha256=v["sha256"], bytes=mp4.stat().st_size, commit=v["description_commit"],
                     uploaded=v["uploaded"], title=v["title"], privacy=v.get("privacy_read_back") or v["privacy"],
                     superseded_by=None, notified_subscribers=False, kind=cut, seconds=int(round(r["seconds"])),
                     cut_from="round 21's kept clip files, the ones x6InOLb7cOE plays (not a video copy)",
                     record=f"out/highlight/{c['edition']}/{c['record']}", hf=r["kept"]["path"],
                     replaces=R.SUPERSEDES[cut], current=True, newest_public=True)
        lst = y["videos"].setdefault(rel, [])
        lst[:] = [u for u in lst if u["id"] != v["id"]] + [entry]
        for lst2 in y["videos"].values():
            for u in lst2:
                if u["id"] in R.SUPERSEDES[cut]:
                    u.pop("current", None)
                    u.pop("newest_public", None)
                    if not u.get("superseded_by"):
                        u["superseded_by"] = v["id"]
    y["highlight"] = {"current": y["videos"][f"../highlight/{R.CUTS['highlight']['edition']}/"
                                             f"{R.CUTS['highlight']['name']}.mp4"][-1]["id"],
                      "newest_public": None, "also_public": [], "note": ""}
    y["overview"] = {"current": y["videos"][f"../highlight/{R.CUTS['overview']['edition']}/"
                                           f"{R.CUTS['overview']['name']}.mp4"][-1]["id"],
                     "newest_public": None, "also_public": [], "note": ""}
    for cut in ("highlight", "overview"):
        cur = y[cut]["current"]
        ups = [u for rel, lst in y["videos"].items() if rel.startswith("../highlight/") for u in lst
               if u.get("kind") == cut]
        y[cut]["newest_public"] = cur
        y[cut]["also_public"] = [u["id"] for u in sorted(ups, key=lambda u: u["uploaded"], reverse=True)
                                 if u["id"] != cur and u.get("privacy") == "public"]
        y[cut]["note"] = (f"Round 21, part 4 (2026-12-06): the {cut}, recut from round 21's kept clip files "
                          f"(highlight_r21.py), is {cur}, public, subscribers not notified. It supersedes "
                          f"{', '.join(R.SUPERSEDES[cut])}, each left as it was"
                          + (f" ({', '.join(y[cut]['also_public'])} still public)" if y[cut]["also_public"] else "")
                          + ": the upload token can't change a video's privacy, so a @claude-youtube run would.")
    Y.save_record(y)
    print(json.dumps({k: y[k] for k in ("highlight", "overview")}, indent=1))


TITLES = {"highlight": "The vertical cloud lab, December 2026: the alloy route, safety and floor space (3-D, narrated)",
          "overview": "The vertical cloud lab: an overview (3-D, narrated, December 2026)"}


def upload(cut: str, privacy: str = "public"):
    """videos().insert with notifySubscribers=False: Sterling asked for both public, subscribers not notified."""
    import youtube_upload as Y
    from googleapiclient.http import MediaFileUpload
    sys.path.insert(0, str(HERE.parent))
    from youtube.yt_service import get_youtube_service, with_triggering_link
    c = R.CUTS[cut]
    rec, mp4 = record(cut)
    digest = R.sha256(mp4)
    if digest != rec["mp4_sha256"]:
        raise SystemExit("the MP4 isn't the one the record names: build again")
    aud = json.loads((R.out_dir(cut) / "check" / "cut_audit.json").read_text())
    if not aud["ok"] or aud["sha256"] != digest:
        raise SystemExit("the audit hasn't passed on this file")
    for v in rec.get("youtube", []):
        if v["sha256"] == digest:
            print(f"already up: https://www.youtube.com/watch?v={v['id']}")
            return v["id"]
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    yt = get_youtube_service("upload")
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != Y.CHANNEL:
        raise SystemExit(f"the token is for channel {me}, not {Y.CHANNEL}")
    title = TITLES[cut]
    assert len(title) <= 100, len(title)
    desc = with_triggering_link(description(cut, rec, commit))
    if len(desc.encode()) > 5000 or "<" in desc or ">" in desc:
        raise SystemExit(f"the description is {len(desc.encode())} bytes or has angle brackets")
    tags = Y.TAGS + (["highlights", "lab safety", "floor space"] if cut == "highlight" else ["overview", "lab safety"])
    body = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "28",
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True}}
    req = yt.videos().insert(part="snippet,status", body=body, notifySubscribers=False,
                             media_body=MediaFileUpload(str(mp4), mimetype="video/mp4", chunksize=8 << 20,
                                                        resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"uploaded {status.progress():.0%}", flush=True)
    vid = resp["id"]
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    rec.setdefault("youtube", []).append(dict(
        id=vid, url=f"https://www.youtube.com/watch?v={vid}", sha256=digest, privacy=privacy,
        privacy_read_back=st.get("privacyStatus"), title=title, notified_subscribers=False,
        description_commit=commit, supersedes=SUPERSEDES_LIST(cut),
        uploaded=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    (R.out_dir(cut) / c["record"]).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    (R.out_dir(cut) / "youtube_description.txt").write_text(desc + "\n")
    print(f"https://www.youtube.com/watch?v={vid} ({st.get('privacyStatus')})")
    return vid


def SUPERSEDES_LIST(cut: str) -> list[str]:            # noqa: N802
    return R.SUPERSEDES[cut]


if __name__ == "__main__":
    globals()[sys.argv[1].replace("-", "_")](sys.argv[2])
