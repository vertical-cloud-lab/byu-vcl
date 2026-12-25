"""Round 21, group B (#517; PR #318's integration plan, V3): keep each finished render where the long-form build can
fetch it without going through YouTube, and put it on YouTube unlisted.

Sterling (#517, from the plan): "No render survives a runner, and round 19's long-form was 42 parts cut from a YouTube
copy. Upload each finished clip unlisted, and also keep the encoded file somewhere the long-form build can fetch it
without going through YouTube (a dataset under the lab's Hugging Face account, with `HF_TOKEN`, is what the LPBF videos
use). Record each file's path and sha256 in the clip's JSON."

    python3 r21_keep.py status                   # every file of this run: on disk, sha256, its HF copy, its video
    python3 r21_keep.py hf JOB|REL ...           # out/r21/<rel> -> byu-vcl/vertical-lab-renders, r21/v3/<rel>
    python3 r21_keep.py youtube JOB|REL ...      # an unlisted upload of each, subscribers not notified
    python3 r21_keep.py fetch [REL ...]          # the other way, for the long-form: r21/v3/<rel> -> out/r21/<rel>,
                                                 #   each checked against the sha256 recorded here
    python3 r21_keep.py table                    # the README's table of this run's renders, from the manifest
    R21_RUN=m1 python3 r21_keep.py hf Q1         # round 21's merge: the merged-scene queues Q1 and Q2 (render_r21.py)
                                                 #   keep theirs as m1 and m2: r21/m1/<rel>, out/r21m1.json, run M1
                                                 #   (a queue's name stands for its jobs' files)
    R21_RUN=v5 python3 r21_keep.py hf safety_batch    # round 21, part 3: a re-render a fix needed -> r21/v5/
    R21_RUN=v9 python3 r21_keep.py hf machining_route # round 21, V9: the dock camera under the cable tray -> r21/v9/

The dataset is private (V4 made it, issue 518, with one folder per render run: r21/v2/, r21/v3/, r21/v4/); fetching
needs HF_TOKEN. The upload token is YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 (upload and read only).

Each kept file is recorded in three places: the clip's own JSON (out/clean/<clip>.json, the HD render's, which
longform.py reads: a "kept" field with the file's path, sha256, bytes, its path in the dataset and its video); this
run's manifest, out/r21v3.json (every file, with its frames, fps and its audit's counts); and out/youtube.json, under
"../r21/<rel>" (relative to out/mp4, as the highlights are), with superseded_by set on the upload it replaces. The
route diagrams' JSON is out/dag/route_dag.json, one entry a chapter, so each chapter's entry gets the field; the
fabrication tour's join has no JSON of its own, so it is in the other two. out/clean/ is git-ignored, so the clip JSONs
this run records in are added with `git add -f`, as the whole-lab clips' are.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out"
R21 = OUT / "r21"
# round 21's merge (#318, 2026-12-06): R21_RUN=m1 or m2 keeps the two merged-scene render queues' files the same way
# (render_r21.py's Q1 and Q2): out/r21<run>.json, r21/<run>/ in the dataset, "run" M1 or M2; V3's are the default
RUN = os.environ.get("R21_RUN", "v3").lower()
MANIFEST = OUT / f"r21{RUN}.json"
REPO_ID = "byu-vcl/vertical-lab-renders"
HF_DIR = f"r21/{RUN}"
RUN_LABEL = RUN.upper()
ISSUE = 517 if RUN == "v3" else 303
REPO = "vertical-cloud-lab/byu-vcl"

CHAPTERS = {1: "the charge", 2: "atomizing", 3: "sieving and printing", 4: "the powder checked",
            5: "cut and tested", 6: "sample prep", 7: "characterized"}
# titles for the files youtube_upload.py has none for (its LAB and the instrument tables cover the rest)
OWN = {f"dag/route_dag_ch{i}.mp4": (f"Vertical cloud lab: the alloy route, chapter {i} ({c}), as a route diagram (2-D)",
                                     f"The route diagram that opens chapter {i} of the alloy route ({c}) in the "
                                     f"vertical cloud lab's long-form: which station each step uses and where the "
                                     f"sample goes next (route_dag.py, 2-D).")
       for i, c in CHAPTERS.items()}
OWN["safety_batch_r21_props.mp4"] = (
    "Vertical cloud lab: four safety topics' new props, working at height to exposure monitoring (check render)",
    "Round 21's check render of what four safety topics had only on paper: working at height (#484: the lift's bay, "
    "the gear cabinet, the drop-zone kit), respiratory protection (#472: the PAPR shelf, the wash station, the boundary "
    "sign), the chemical hygiene plan (#486: the SDS station, the powder SDS binder, the designated-area sign) and "
    "exposure monitoring (#487: the DustTrak, the HEARING PROTECTION sign), at the safety walk's five new stops.")

# round 21, part 3 (V5): the walk's own title, in place of the file's name that Q1's upload has
OWN["safety_batch.mp4"] = (
    "Vertical cloud lab: the safety batch on the floor, a walk round its 18 topics",
    "A walk round the floor's safety batch (PRs #470-#487): one count and one spot for each item, checked against the "
    "machines, the MiR250s' docks, lanes and turning circles, the arms' reach and the walks to the three doors. This "
    "render's move from the DustTrak to the fume hood rises over the floor through a via point, and the people's door "
    "stop names #473's hand-wash sink.")

# round 21, V9: the route's own title, in place of the file's name that Q1's upload (nEEeoOs6UJ8) has
OWN["machining_route.mp4"] = (
    "Vertical cloud lab: the machining cell's MiR250, in and out with the cassette (3-D, round 21)",
    "A MiR250 with a UR12e drives the machining cell's own way in on the lab's floor: west along the aisle, down the "
    "lane past the Instron 68FM-100, east along the corridor behind the south row, a turn about at the pivot spot, and "
    "backed onto the cell's dock. Its arm reaches through the cell's front window, over the muted light curtain, takes "
    "the lidded cassette (the run's four cups and four plugs) and sets it in a carrier on its cabinet top. Then it "
    "drives out towards tray J, at twice speed.")

def sh(*a) -> str:
    return subprocess.run(a, capture_output=True, text=True, cwd=HERE).stdout


def rels_of(args) -> list[str]:
    """Jobs (render_r21's names), a group of them (Q1, Q2: round 21's merge; with both base-camera halves, their join
    too) or file paths under out/r21/ -> paths under out/r21/."""
    import render_r21 as RR  # (sets render_r16's folder to out/r21/ and adds this run's jobs)
    import render_r16 as R
    out = []
    for a in args:
        if a in R.JOBS:
            out += R.JOBS[a][4]
        elif a in RR.GROUPS:
            out += rels_of(RR.GROUPS[a])
            if {"basecams_vlm", "basecams_atom"} <= set(RR.GROUPS[a]):
                out.append("base_cameras.mp4")
        elif a == "fabjoin":
            out.append("fabrication_tour.mp4")
        else:
            out.append(a)
    return out


def job_of(rel: str) -> str:
    import render_r21  # noqa: F401
    import render_r16 as R
    if rel == "fabrication_tour.mp4":
        return "fabjoin"
    return next((n for n, j in R.JOBS.items() if rel in j[4]), "")


def load(p: Path, empty) -> dict:
    return json.loads(p.read_text()) if p.exists() else empty


def manifest() -> dict:
    return load(MANIFEST, {"run": RUN_LABEL, "issue": f"https://github.com/vertical-cloud-lab/byu-vcl/issues/{ISSUE}",
                           "dataset": REPO_ID, "dataset_dir": HF_DIR, "private": True,
                           "note": ("Round 21's group B renders (the integration plan's V3)" if RUN == "v3" else
                                    "Round 21, part 3 (V5): the re-render a fix touched (the safety walk's move to the "
                                    "fume hood with a via point) and the long-form built from this round's kept files "
                                    "(out/mp4/vertical_lab_longform.mp4, linked into out/r21/ to be kept)"
                                    if RUN == "v5" else
                                    "Round 21, V9: the machining route drawn again with its dock camera under the south "
                                    "row's cable tray (mcell_route.py: CAM_DOCK0, CAM_DOCK and the way out's curve)"
                                    if RUN == "v9" else
                                    f"Round 21's merged-scene renders, queue {RUN_LABEL} (render_r21.py Q{RUN[1:]})")
                                   + ": each file as rendered "
                                   "into out/r21/ (git-ignored), kept in the dataset under dataset_dir. Fetch with "
                                   "`python3 r21_keep.py fetch`. audit: the clip's own inline audit "
                                   "(out/collisions/<clip>.json): frames checked, arm frames in collision, all "
                                   "moving-part frames in collision.", "files": {}})


def save_manifest(m: dict) -> None:
    m["files"] = dict(sorted(m["files"].items()))
    MANIFEST.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")


def probe(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_packets:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    s = (d.get("streams") or [{}])[0]
    num, _, den = s.get("r_frame_rate", "0/1").partition("/")
    return dict(size=[s.get("width"), s.get("height")], fps=round(float(num) / float(den or 1), 3),
                frames=int(s.get("nb_read_packets", 0)), seconds=round(float(d.get("format", {}).get("duration", 0)), 2))


def audit_of(rel: str) -> dict | None:
    a = OUT / "collisions" / (rel[:-4] + ".json")
    if not a.exists():
        return None
    d = json.loads(a.read_text())
    return dict(file=str(a.relative_to(HERE)), fps=d.get("fps"), frames_checked=d.get("frames_checked"),
                arm_frames=d.get("frames_with_collisions"),
                moving_part_frames=d.get("frames_with_collisions_all", d.get("frames_with_collisions")))


def clip_json_path(rel: str) -> Path | None:
    p = OUT / "clean" / (rel[:-4] + ".json")
    return p if p.exists() else None


def record(rel: str, **kw) -> dict:
    """Update the manifest's entry for rel (and the clip's JSON's "kept" field) with kw; returns the entry."""
    import youtube_upload as YU
    p = R21 / rel
    m = manifest()
    e = m["files"].get(rel, {})
    if p.exists():
        digest = YU.sha256(p)
        if e.get("sha256") and e["sha256"] != digest:      # a new render of the file: its old copies don't count
            e = {}
        e.update(dict(job=job_of(rel), file=f"vertical-lab/out/r21/{rel}", sha256=digest, bytes=p.stat().st_size,
                      **probe(p), rendered=dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc)
                      .strftime("%Y-%m-%dT%H:%M:%SZ")))
        a = audit_of(rel)
        if a:
            e["audit"] = a
    e.update(kw)
    m["files"][rel] = e
    save_manifest(m)
    kept = {k: e[k] for k in ("file", "sha256", "bytes", "hf", "youtube", "round", "run") if k in e}
    cj = clip_json_path(rel)
    if cj is not None:
        d = json.loads(cj.read_text())
        d["kept"] = kept
        cj.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    elif rel.startswith("dag/route_dag_ch"):          # the route diagrams' JSON is one file, a chapter each
        dj = OUT / "dag" / "route_dag.json"
        d = json.loads(dj.read_text())
        d["chapters"][rel.removeprefix("dag/route_dag_ch").removesuffix(".mp4")]["kept"] = kept
        dj.write_text(json.dumps(d, indent=1) + "\n")
    return e


def hf(rels: list[str]) -> None:
    from huggingface_hub import CommitOperationAdd, HfApi
    api = HfApi(token=os.environ["HF_TOKEN"])
    todo = [r for r in rels if (R21 / r).exists()]
    for r in rels:
        if r not in todo:
            print(f"{r}: not rendered, skipped")
    if not todo:
        return
    ops = [CommitOperationAdd(path_in_repo=f"{HF_DIR}/{r}", path_or_fileobj=str(R21 / r)) for r in todo]
    for attempt in range(3):
        try:
            c = api.create_commit(REPO_ID, operations=ops, repo_type="dataset",
                                  commit_message=f"{HF_DIR} (byu-vcl #{ISSUE}): {', '.join(todo)}"[:200])
            break
        except Exception as e:                              # a busy hub: try again
            print(f"HF commit failed ({type(e).__name__}: {str(e)[:160]}), retrying", flush=True)
            time.sleep(20 * (attempt + 1))
    else:
        raise SystemExit("HF upload failed three times")
    rev = c.oid[:7] if getattr(c, "oid", None) else ""
    for r in todo:
        e = record(r, round=21, run=RUN_LABEL, hf=dict(repo=REPO_ID, path=f"{HF_DIR}/{r}", revision=rev))
        print(f"{r}: {e['sha256'][:12]} {e['bytes'] / 1e6:.1f} MB -> {REPO_ID}/{HF_DIR}/{r} @ {rev}", flush=True)


def describe(rel: str, commit: str, replaces: list[str], fps: float) -> tuple[str, str]:
    import youtube_upload as YU
    key = Path(rel).stem
    row = YU.table_row(rel)
    if rel in OWN:
        title = OWN[rel][0]
    else:
        title = YU.title_for(rel)
    if len(title) + 11 <= YU.TITLE_CHARS and rel != "safety_batch_r21_props.mp4" and "round 21" not in title:
        title += " (round 21)"
    head = []
    if replaces:
        head.append("Replaces " + ", ".join(f"https://www.youtube.com/watch?v={v}" for v in replaces)
                    + ", an earlier render of the same clip.")
    if rel in OWN:
        head.append(YU.clean(f"{OWN[rel][1]} Part of {REPO}#303."))
    elif row:
        tour = "fabrication tour" if rel.startswith("fabrication/") else "instrument tour"
        where = YU.WHERE_KEY.get(key) or YU.WHERE.get(row.get("where", ""), "")
        head.append(YU.clean(f"{row['model']}: {YU.lower_first(row['title'])}. {where} One clip of the vertical cloud "
                             f"lab's {tour} ({REPO}#303)."))
    elif rel in YU.LAB:
        head.append(YU.clean(f"{YU.LAB[rel][1]} Part of {REPO}#303."))
    else:
        head.append(f"A clip of the vertical cloud lab animations ({REPO}#303).")
    head.append(f"Round 21, part 3's render, 1280 x 720 at {fps:g} fps, on the current code; round 21's long-form takes "
                f"this file from the lab's dataset. Rendered from CAD models, not filmed." if RUN == "v5" else
                f"Round 21, V9's render, 1280 x 720 at {fps:g} fps, on the current code: the camera at the dock is "
                f"under the south row's cable tray now. Round 21's long-form (x6InOLb7cOE) has Q1's earlier render of "
                f"this clip. Rendered from CAD models, not filmed." if RUN == "v9" else
                f"Round 21's render, 1280 x 720 at {fps:g} fps, on the current code (the long-form's copy was cut "
                f"from an older render's YouTube copy). Rendered from CAD models, not filmed.")
    tail = []
    if row and row.get("source"):
        tail.append(YU.clean(f"Built from: {row['source']}"))
    tail.append(f"Code, sources and caveats: https://github.com/{REPO}/tree/{commit}/vertical-lab (README.md, notes/); "
                f"the file is kept with the lab's renders ({HF_DIR}/{rel})")
    tail.append(f"Issue: https://github.com/{REPO}/issues/{ISSUE} · Pull request: {YU.PR}")
    fixed = "\n\n".join(head) + "\n\n" + "\n\n".join(tail)
    budget = YU.DESC_BYTES - len(fixed.encode()) - 40
    body = YU.chapters(rel) if rel == "fabrication_tour.mp4" else None
    label = "Parts:"
    if body is None:
        cj = clip_json_path(rel)
        clip = json.loads(cj.read_text()) if cj else None
        body = YU.steps(clip, max(budget, 200)) if clip else []
        label = "Steps:"
    while body and len("\n".join(body).encode()) > budget:
        body = body[:-1]
    text = "\n\n".join(head) + ("\n\n" + label + "\n" + "\n".join(body) if body else "") + "\n\n" + "\n\n".join(tail)
    return YU.clean(title)[:YU.TITLE_CHARS], YU.fit_bytes(text, YU.DESC_BYTES)


def youtube(rels: list[str], commit: str) -> None:
    sys.path.insert(0, str(ROOT))
    import youtube_upload as YU
    from googleapiclient.errors import HttpError, ResumableUploadError
    from googleapiclient.http import MediaFileUpload
    from youtube.yt_service import get_youtube_service

    yt = get_youtube_service("upload")
    me = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if me != YU.CHANNEL:
        raise SystemExit(f"the token is for channel {me}, not {YU.CHANNEL}")
    rec = YU.load_record()
    for rel in rels:
        p = R21 / rel
        if not p.exists():
            print(f"{rel}: not rendered, skipped")
            continue
        e = record(rel)
        key = f"../r21/{rel}"
        if any(u["sha256"] == e["sha256"] for u in rec["videos"].get(key, [])):
            print(f"{rel}: already up")
            continue
        key4 = f"../r21v4/{rel}"          # V4's own clip (machining_route.mp4), kept under out/r21v4/
        olds = [u["id"] for u in rec["videos"].get(rel, []) + rec["videos"].get(key, []) + rec["videos"].get(key4, [])
                if not u.get("superseded_by")]
        title, desc = describe(rel, commit, olds, e["fps"])
        body = {"snippet": {"title": title, "description": desc, "tags": YU.TAGS, "categoryId": "28",
                            "defaultLanguage": "en"},
                "status": {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False, "embeddable": True}}
        resp = None
        for attempt in range(4):
            try:
                media = MediaFileUpload(str(p), mimetype="video/mp4", chunksize=8 << 20, resumable=True)
                req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=False)
                while resp is None:
                    _, resp = req.next_chunk()
                break
            except (HttpError, ResumableUploadError) as err:
                msg = str(err)
                if "quota" in msg.lower() or "uploadLimitExceeded" in msg:
                    YU.save_record(rec)
                    raise SystemExit(f"{rel}: YouTube refused the upload ({msg[:200]}); stopping")
                print(f"{rel}: attempt {attempt + 1} failed: {msg[:200]}", flush=True)
                time.sleep(15 * (attempt + 1))
        if resp is None:
            print(f"{rel}: not uploaded")
            continue
        vid = resp["id"]
        up = dict(id=vid, sha256=e["sha256"], bytes=e["bytes"], commit=commit,
                  uploaded=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), title=title,
                  privacy="unlisted", notified_subscribers=False, round=21, run=RUN_LABEL, seconds=round(e["seconds"]),
                  file=f"out/r21/{rel} (git-ignored; kept in {REPO_ID}, {HF_DIR}/{rel})", replaces=olds,
                  hf=f"{HF_DIR}/{rel}")       # render_r21.supersedes() reads it, as it does V2's, V3's and V4's
        for lst in (rec["videos"].get(rel, []), rec["videos"].get(key, []), rec["videos"].get(key4, [])):
            for u in lst:
                if u["id"] in olds:
                    u["superseded_by"] = vid
        rec["videos"].setdefault(key, []).append(up)
        YU.save_record(rec)
        record(rel, youtube=vid)
        print(f"{rel}: https://www.youtube.com/watch?v={vid}  {title}", flush=True)


def fetch(rels: list[str]) -> None:
    from huggingface_hub import hf_hub_download
    import youtube_upload as YU
    m = manifest()
    for rel in rels or list(m["files"]):
        e = m["files"][rel]
        if not e.get("hf"):
            print(f"{rel}: not in the dataset")
            continue
        dst = R21 / rel
        if dst.exists() and YU.sha256(dst) == e["sha256"]:
            print(f"{rel}: already here")
            continue
        p = hf_hub_download(REPO_ID, e["hf"]["path"], repo_type="dataset", token=os.environ.get("HF_TOKEN"),
                            revision=e["hf"].get("revision") or None)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(Path(p).read_bytes())
        ok = YU.sha256(dst) == e["sha256"]
        print(f"{rel}: {'ok' if ok else 'SHA256 MISMATCH'} -> {dst.relative_to(HERE)}")
        if not ok:
            raise SystemExit(1)


def status() -> None:
    m = manifest()
    for rel, e in m["files"].items():
        a = e.get("audit") or {}
        print(f"{rel:42s} {e.get('frames', 0):5d} fr {e.get('fps', 0):4g} fps {e.get('bytes', 0) / 1e6:6.1f} MB "
              f"hf={'yes' if e.get('hf') else 'no ':3s} yt={e.get('youtube', '-'):12s} "
              f"audit {a.get('frames_checked', '-')}/{a.get('arm_frames', '-')}/{a.get('moving_part_frames', '-')}")


def table() -> str:
    """The README's table: every file of this run in the order it was rendered, with its length, rate, its own audit's
    counts, its path in the dataset and its video."""
    m = manifest()
    rows = ["| Job | Clip | Length | Drawn at | Frames checked | Arm frames in collision | Moving-part frames | "
            f"In the dataset (`{HF_DIR}/`) | Video |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for rel, e in sorted(m["files"].items(), key=lambda t: (t[1].get("rendered", ""), t[0])):
        a = e.get("audit") or {}
        yt = e.get("youtube")
        none = "its nine clips'" if e.get("job") == "fabjoin" else "2-D, none"
        rows.append(f"| `{e.get('job', '')}` | `{rel[:-4]}` | {e.get('seconds', 0):.1f} s | {e.get('fps', 0):.0f} fps | "
                    f"{a.get('frames_checked', none)} | {a.get('arm_frames', '-')} | "
                    f"{a.get('moving_part_frames', '-')} | `{rel}` | "
                    + (f"[{yt}](https://www.youtube.com/watch?v={yt})" if yt else "not uploaded") + " |")
    return "\n".join(rows)


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("status", [])
    if cmd == "table":
        print(table())
        sys.exit(0)
    if cmd == "hf":
        hf(rels_of(args))
    elif cmd == "youtube":
        youtube(rels_of(args), os.environ.get("R21_COMMIT") or sh("git", "rev-parse", "--short=7", "HEAD").strip())
    elif cmd == "fetch":
        fetch(rels_of(args))
    elif cmd == "record":
        for r in rels_of(args):
            print(r, record(r).get("sha256"))
    else:
        status()
