"""Round 21, V4 (#518): the check renders of the changed moments, joined into one video with a card before each.

Each change was checked with the audits on its whole clip and a short render of the moment it changes (scene.py's
VIZ3D_ONLY); the clips themselves are drawn in full once the three render runs are merged. This joins those short
renders, in the order below, for one unlisted upload instead of one per moment (the channel's upload quota is shared
with the other two render runs).

    python3 r21v4_preview.py            # -> out/r21v4/v4_checks.mp4 (the parts that exist; says which are missing)
    python3 r21v4_preview.py upload [NAME]   # v4_checks.mp4 (default) or machining_route.mp4, unlisted, recorded in
                                             # out/youtube.json (../r21v4/NAME), out/r21v4.json and the clip's JSON
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DIR = OUT / "r21v4"
FPS = 15
SIZE = (1280, 720)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TITLE = "Vertical lab, round 21 (V4): the changes, checked"

# (file under out/r21v4/, card title, card lines): the order of the plan's checklist (stalest clip first). The
# machining cell's route (mcell_route.py) is a whole clip, not a check, so it is uploaded on its own
PARTS = [
    ("alloy_charge.mp4", "Chapter 1, the charge",
     ["The multi-doser is powder-doser's v12 (831f0cb), not v5.", "Each cup is dosed under its powder's own funnel;",
      "the arm swaps the funnels when the powder changes."]),
    ("vlm_workflow.mp4", "The 9:22 clip", ["It doses on v12 now: our shuttle, dose post and shutter",
                                           "round v12's balance, in the neutral."]),
    ("alloy_workflow_45.mp4", "Chapter 5, cut and test",
     ["Four bars printed at 45 degrees (PR 328), cut off their plate", "in one pass of the wire EDM, then lifted along",
      "their own axis onto a stand."]),
    ("waste_clip.mp4", "The waste clip, at the powder point",
     ["Our fittings in the neutral (dark grey and black);", "blue stays for Al, orange for Cu."]),
    ("alloy_atomize.mp4", "Chapter 2, the atomizer",
     ["The shoes' brackets and the plate's landing stage", "in the neutral."]),
    ("alloy_prep.mp4", "Chapter 6, sample prep",
     ["The MiR250 stops 20 mm further east at the press:", "its skirt clears the dock target's foot plate."]),
    ("alloy_powder.mp4", "Chapter 4, the XRF",
     ["Back to park the way it came: the arm now stays", "at least 63.8 mm from the bay cameras (it passed",
      "22.9 mm from one)."]),
]


def card(path: Path, title: str, lines: list[str]) -> None:
    im = Image.new("RGB", SIZE, (24, 26, 30))
    d = ImageDraw.Draw(im)
    d.text((80, 90), TITLE, font=ImageFont.truetype(FONT, 26), fill=(170, 175, 182))
    d.text((80, 250), title, font=ImageFont.truetype(FONT_B, 52), fill=(245, 245, 245))
    f = ImageFont.truetype(FONT, 34)
    for i, ln in enumerate(lines):
        d.text((80, 360 + 52 * i), ln, font=f, fill=(225, 225, 225))
    d.text((80, 640), "github.com/vertical-cloud-lab/byu-vcl/issues/518", font=ImageFont.truetype(FONT, 22),
           fill=(150, 155, 162))
    im.save(path)


def build(parts=None) -> Path:
    parts = parts or [p for p in PARTS if (DIR / p[0]).exists()]
    missing = [p[0] for p in PARTS if not (DIR / p[0]).exists()]
    if missing:
        print("missing (left out):", ", ".join(missing))
    tmp = DIR / "_cards"
    tmp.mkdir(parents=True, exist_ok=True)
    args, filt, n = ["ffmpeg", "-v", "error", "-y"], [], 0
    for k, (fn, title, lines) in enumerate(parts):
        c = tmp / f"card{k}.png"
        card(c, title, lines)
        args += ["-loop", "1", "-t", "3.0", "-framerate", str(FPS), "-i", str(c), "-i", str(DIR / fn)]
        for j in (n, n + 1):
            filt.append(f"[{j}:v]scale={SIZE[0]}:{SIZE[1]},fps={FPS},setsar=1,format=yuv420p[v{j}]")
        n += 2
    filt.append("".join(f"[v{j}]" for j in range(n)) + f"concat=n={n}:v=1:a=0[o]")
    dst = DIR / "v4_checks.mp4"
    args += ["-filter_complex", ";".join(filt), "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)]
    subprocess.run(args, check=True)
    print("->", dst, f"({len(parts)} parts)")
    return dst


UPLOADS = {   # name under out/r21v4/ -> (title, the description's first paragraph, kind)
    "v4_checks.mp4": ("Vertical lab, round 21 (V4): the changes, checked in short renders",
                      "Round 21's third render run on the vertical lab (byu-vcl issue 518, PR 318): each change checked "
                      "by the audits on its whole clip and a short render of the moment it changes, a card before each. "
                      "The clips themselves are drawn in full once round 21's three render runs are merged.",
                      "check renders (round 21, V4)"),
    "machining_route.mp4": ("Vertical cloud lab: the machining cell's MiR250, in and out with the cassette (3-D)",
                            "The machining cell's MiR250 route, driven on the lab's floor (round 21, V4: byu-vcl issue "
                            "518, PR 318): in along the aisle, down the lane and the corridor behind the south row, "
                            "backed onto the cell's dock; the unit's arm takes the lidded cassette through the cell's "
                            "front window; out towards tray J.",
                            "clip (round 21, V4)"),
}


def upload(name: str = "v4_checks.mp4") -> None:
    """Unlisted, with the clip's steps (or the parts) timestamped; recorded in out/youtube.json under
    ../r21v4/<name> (the file is kept in the Hugging Face dataset, not the repo) and in out/r21v4.json."""
    sys.path.insert(0, str(HERE.parent / "youtube"))
    import time

    import keep_r21 as K
    import youtube_upload as Y
    from googleapiclient.http import MediaFileUpload
    from yt_service import get_youtube_service, with_triggering_link
    dst = DIR / name
    title, head, kind = UPLOADS[name]
    rec = K.load("v4")
    kept = rec["files"].get(name)
    digest = K.sha256(dst)
    if not kept or kept["sha256"] != digest:
        sys.exit(f"{name}: keep it first (python3 keep_r21.py put v4 out/r21v4/{name}), so the record names its bytes")
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    if name == "v4_checks.mp4":
        t, body = 0.0, []
        for fn, ttl, _ in [p for p in PARTS if (DIR / p[0]).exists()]:
            body.append(f"{Y.stamp(t)} {ttl}")
            t += 3.0 + float(Y.duration(DIR / fn))
        label = "Parts:"
    else:
        body, label = Y.steps(json.loads((DIR / name).with_suffix(".json").read_text()), 3000), "Steps:"
    tail = [f"Rendered from CAD models, not filmed. Kept as {K.REPO} (Hugging Face): {kept['path']}, sha256 {digest}.",
            f"Code, sources and caveats: https://github.com/{Y.REPO}/tree/{commit}/vertical-lab (README.md, notes/)",
            "Issue: https://github.com/vertical-cloud-lab/byu-vcl/issues/518", f"Pull request: {Y.PR}"]
    desc = Y.fit_bytes(head + "\n\n" + label + "\n" + "\n".join(body) + "\n\n" + "\n\n".join(tail), Y.DESC_BYTES)
    yt = get_youtube_service("upload")
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != Y.CHANNEL:
        sys.exit(f"the token is for channel {me}, not {Y.CHANNEL}")
    body = {"snippet": {"title": title, "description": Y.fit_bytes(with_triggering_link(desc), Y.DESC_BYTES),
                        "tags": Y.TAGS, "categoryId": "28", "defaultLanguage": "en"},
            "status": {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False, "embeddable": True}}
    media = MediaFileUpload(str(dst), mimetype="video/mp4", chunksize=8 << 20, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=False)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    entry = dict(id=vid, sha256=digest, bytes=dst.stat().st_size, commit=commit,
                 uploaded=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), title=title, privacy="unlisted",
                 notified_subscribers=False, kind=kind, seconds=round(float(Y.duration(dst))),
                 hf=f"{K.REPO}:{kept['path']}")
    y = json.loads((OUT / "youtube.json").read_text())
    y["videos"].setdefault(f"../r21v4/{name}", []).append(entry)
    Y.save_record(y)
    rec["files"][name]["youtube"] = vid
    K.manifest("v4").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    js = (DIR / name).with_suffix(".json")
    if js.exists():
        d = json.loads(js.read_text())
        d.setdefault("kept", {})["youtube"] = vid
        js.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    print("uploaded", name, "->", f"https://www.youtube.com/watch?v={vid}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "upload":
        upload(sys.argv[2] if len(sys.argv) > 2 else "v4_checks.mp4")
    else:
        build()
