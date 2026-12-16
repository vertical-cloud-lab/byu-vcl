"""Helpers for orc.sh (byu-vcl on BYU's supercomputer). Standard library only, Python 3.9 or newer (a login
node's own python3), so the plan, status and pack steps need no environment.

    python3 twin_orc.py name PLAN              # a round 6 plan's name: its "name", else the file's stem
    python3 twin_orc.py tree PLAN              # the twin tree the plan was made for ("twin_tree")
    python3 twin_orc.py jobs PLAN              # the plan's job numbers
    python3 twin_orc.py todo DIR [--exclude 3,7]   # Slurm --array list of the jobs with runs left, each counted in
                                               # its own worktree (DIR/jobs/job-<k>) by that commit's
                                               # ci/twin_slices.py, less the jobs given (queued ones)
    python3 twin_orc.py accept-gpcheck FILE    # after python -m twin.gpcheck6 exits 1: exit 0 if only torch's BLAS
                                               # and math probe groups differ and every run matches (the rule in
                                               # twin-slices.yml, with round 6b's and 6c's runs counted too)
    python3 twin_orc.py status DIR             # per job: runs, rows, checkpoints, the last GP check's verdict
    python3 twin_orc.py scrub DIR              # home paths, the username and /run/user/<uid> out of every text
                                               # file under DIR; rows and event logs are only checked, and any
                                               # mention stops it
    python3 twin_orc.py orc-status STATUS_MD PLAN  # the fold's status.md, told how to carry on from ORC
    python3 twin_orc.py smoke-summary DIR      # the smoke test's results as a Markdown table
    python3 twin_orc.py lpbf-summary DIR       # an LPBF render's jobs, steps (beside the 12-01 RTX PRO 6000),
                                               # video and frames, from what orc.sh pack lpbf brought back

DIR is a plan's directory, ~/vcl_hpc/twin6/<plan>: the plan's file, ``commit``, ``jobs/job-<k>/`` (one git worktree
a job, at ``commit``) and ``stage/rows-<plan>-<k>/`` (each job's rows, event logs, GP check and manifest, laid out as
twin-slices.yml's ``rows-<plan>-<k>`` artifact, so ``ci/twin_slices.py fold`` takes them unchanged).
"""
from __future__ import annotations

import getpass
import glob
import json
import lzma
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def load(path) -> dict:
    return json.loads(Path(path).read_text())


def name_of(path) -> str:
    return load(path).get("name") or Path(path).stem


def plan_in(d: Path) -> Path:
    files = [Path(p) for p in glob.glob(str(d / "*.json"))]
    if len(files) != 1:
        raise SystemExit(f"expected one plan file in {d.name}, found {len(files)}")
    return files[0]


def array_spec(ids) -> str:
    """1,2,3,5,7,8 -> 1-3,5,7-8"""
    spans = []
    for i in sorted(ids):
        if spans and i == spans[-1][1] + 1:
            spans[-1][1] = i
        else:
            spans.append([i, i])
    return ",".join(f"{a}-{b}" if b > a else f"{a}" for a, b in spans)


def slices_module(d: Path):
    """ci/twin_slices.py from one of the plan's worktrees (all are at the plan's commit)."""
    wts = sorted(glob.glob(str(d / "jobs" / "job-*" / "vertical-lab" / "ci" / "twin_slices.py")))
    if not wts:
        raise SystemExit("no worktrees yet: orc.sh submit twin makes them")
    sys.path.insert(0, str(Path(wts[0]).parent))
    import twin_slices  # noqa: E402

    return twin_slices


def runs_dir(d: Path, job) -> Path:
    return d / "jobs" / f"job-{job}" / "vertical-lab" / "out" / "twin6" / "runs"


def left_by_job(d: Path) -> dict:
    ts = slices_module(d)
    plan = load(plan_in(d))
    out = {}
    for j in plan["jobs"]:
        done = ts.done_ids(runs_dir(d, j["job"]))
        out[int(j["job"])] = [r for r in j["runs"] if r not in done]
    return out


def cmd_todo(d: Path, exclude: str):
    skip = {int(x) for x in re.split(r"[ ,]+", exclude or "") if x.strip()}
    left = left_by_job(d)
    todo = [k for k, rs in left.items() if rs and k not in skip]
    if todo:
        print(array_spec(todo))


def cmd_accept(path) -> int:
    """twin-slices.yml's rule for a GP check that exits 1, with round 6b's and 6c's short runs counted among the
    runs that must match (the workflow's rule counts tier 1's runs and the late runs only) and a run with no
    result counted as a difference rather than an error."""
    d = load(path)
    c = d.get("comparison") or {}
    if c.get("match") is True and not d.get("errors"):
        print("Match: every probe group and every run is identical to the reference.")
        return 0
    probe_bad = sorted(k for k, v in (c.get("probe") or {}).items() if v is not True)
    parts = {}
    for key in ("runs", "late", "runs_dec4", "runs_r6c"):
        for r, v in (c.get(key) or {}).items():
            parts[f"{key}:{r}"] = v
    runs_bad = sorted(r if v is None else f"{r}.{k}" for r, v in parts.items()
                      for k, ok in ((v or {"result": None}).items()) if ok is not True)
    ok = bool(d.get("pin") == "portable" and not d.get("problems") and not d.get("errors")
              and c.get("engine_same") is True and not c.get("versions_differ")
              and len(parts) >= 5 and not runs_bad and probe_bad and set(probe_bad) <= {"torch_blas", "torch_math"})
    cpu = (d.get("env") or {}).get("cpu") or d.get("cpu") or "this CPU"
    msg = (f"GP check on {cpu}: probe groups that differ: {', '.join(probe_bad) or 'none'}; "
           f"runs that differ: {', '.join(runs_bad) or 'none'}")
    if c.get("versions_differ"):
        msg += f"; versions that differ: {c['versions_differ']}"
    print(("Accepted: torch kernels only, every run matches. " if ok else "Stopped: no rows on this node. ") + msg)
    return 0 if ok else 1


def gp_verdict(p: Path) -> str:
    if not p.exists():
        return "-"
    try:
        d = load(p)
    except Exception:
        return "unreadable"
    c = d.get("comparison") or {}
    cpu = (d.get("env") or {}).get("cpu") or d.get("cpu") or "?"
    if c.get("match"):
        return f"match ({cpu})"
    bad = sorted(k for k, v in (c.get("probe") or {}).items() if v is not True)
    return f"differs: {', '.join(bad) or 'runs'} ({cpu})"


def cmd_status(d: Path):
    plan = load(plan_in(d))
    name = plan.get("name") or plan_in(d).stem
    left = left_by_job(d)
    print(f"plan {name}: commit {(d / 'commit').read_text().strip()[:7]}, {plan.get('n_runs')} runs in "
          f"{len(plan['jobs'])} jobs (everything is simulated)")
    print("| Job | Runs | Rows | Checkpoints | Last GP check | Staged |")
    print("|---|---|---|---|---|---|")
    n_rows = 0
    for j in plan["jobs"]:
        k = int(j["job"])
        wt = d / "jobs" / f"job-{k}" / "vertical-lab"
        ck = [r for r in j["runs"] if (wt / "out" / "twin6" / "checkpoints" / f"{r}.ckpt.xz").exists()]
        rows = len(j["runs"]) - len(left[k])
        n_rows += rows
        m = d / "stage" / f"rows-{name}-{k}" / "slices" / name / f"job-{k}" / "manifest.json"
        staged = "-"
        if m.exists():
            mm = load(m)
            staged = f"{mm.get('n_rows')} new, {mm.get('n_waiting')} waiting"
        gp = gp_verdict(wt / "out" / "twin6" / "slices" / name / f"job-{k}" / "gpcheck.json")
        print(f"| {k} | {len(j['runs'])} | {rows} | {len(ck)} | {gp} | {staged} |")
    print(f"\n{n_rows} of {sum(len(j['runs']) for j in plan['jobs'])} runs have rows on ORC; "
          f"jobs with runs left: {array_spec([k for k, rs in left.items() if rs]) or 'none'}")


def cmd_scrub(d: Path) -> int:
    home = os.environ.get("HOME", "")
    homes = sorted({h for h in (home, os.path.realpath(home)) if h and h != "/"}, key=len, reverse=True)
    user = os.environ.get("USER") or getpass.getuser()
    word = re.compile(r"\b" + re.escape(user) + r"\b") if user else None
    uid_word = re.compile(r"\b%d\b" % os.getuid())
    # Unreal's login id is the node's machine id, a dash and the user id as eight hex digits; it prints it as
    # loginid="..." and sends it to Epic as UserID=... (which the editor logs when the upload fails)
    login_id = re.compile(r'(loginid="|UserID=)[^"&\s]+', re.I)
    uid_hex = re.compile(r"(?<![0-9a-f])%08x(?![0-9a-f])" % os.getuid(), re.I)

    def mentions(text: str) -> bool:
        return any(h in text for h in homes) or bool(word and word.search(text))

    changed = checked = 0
    bad = []
    for p in sorted(x for x in d.rglob("*") if x.is_file()):
        rel = p.relative_to(d)
        is_row = p.parent.name == "runs" and p.name.endswith(".jsonl") and not p.name.endswith(".errors.jsonl")
        if p.suffix == ".xz":
            try:
                text = lzma.decompress(p.read_bytes()).decode("utf-8", "replace")
            except Exception:
                continue
            checked += 1
            if mentions(text):
                bad.append(str(rel))
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, ValueError):
            continue                                        # images and other binary files
        if is_row:
            checked += 1
            if mentions(text):
                bad.append(str(rel))
            continue
        new = text
        for h in homes:
            new = new.replace(h, "~")
        if word:
            new = word.sub("<user>", new)
        new = re.sub(r"/run/user/\d+", "/run/user/<uid>", new)   # e.g. Blender's "Failed to create secure directory"
        new = uid_hex.sub("<uid>", login_id.sub(r"\1<loginid>", new))
        if p.suffix not in (".json", ".jsonl", ".tsv", ".csv"):  # logs: the numeric user id anywhere (Unreal's)
            new = uid_word.sub("<uid>", new)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"scrub: {changed} text files had home paths, the username or the user id replaced; {checked} rows and "
          f"event logs checked, {len(bad)} with a mention")
    if bad:
        print("these rows or event logs mention the home directory or the username, so nothing is packed: "
              + ", ".join(bad[:10]))
        return 1
    return 0


def cmd_orc_status(md: Path, plan_rel: str):
    if not md.exists():
        return
    name = md.parent.name                                   # out/twin6/slices/<plan>/status.md
    text = md.read_text()
    text = text.replace("status after workflow run orc-", "status after ORC fetch ")
    text = re.sub(r"^\*\*To carry on:\*\*.*$",
                  f"**To carry on (on ORC):** over the ORC connection, `bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin "
                  f"{plan_rel}`: each job with runs left carries on first the runs it saved in its own worktree "
                  f"(`~/vcl_hpc/twin6/{name}/jobs/job-<k>`). Then `bash hpc/byu_rc/orc.sh fetch twin {plan_rel}` "
                  "from the runner folds the new rows in.", text, flags=re.M)
    md.write_text(text)


def utc(x: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    return datetime.fromtimestamp(int(x), timezone.utc).strftime(fmt) if str(x).isdigit() else x or "?"


def took(secs) -> str:
    m, sec = divmod(max(0, int(secs)), 60)
    h, m = divmod(m, 60)
    return f"{h} h {m} min" if h else f"{m} min {sec} s" if m else f"{sec} s"


def print_jobs(s: Path):
    """orc.sh's sacct files: JobID|JobName|Partition|QOS|State|ExitCode|Submit|Start|End|Elapsed|NodeList, epoch s,
    and for lpbf also |Eligible: a job held by a dependency waits from when it became eligible, not from submission"""
    if not s.exists():
        return
    jobs = [line.split("|") for line in s.read_text().splitlines() if line.count("|") in (10, 11)]
    if not jobs:
        return
    print("**Jobs** (Slurm accounting as last read, by `orc.sh pack` or `status`; times UTC):\n")
    print("| Job | Name | Partition | QOS | Node | State | Submitted | Queue wait | Run time |")
    print("|---|---|---|---|---|---|---|---|---|")
    for job, name, part, qos, state, code, sub, start, _end, elapsed, nodes, *rest in jobs:
        st = state if code in ("", "0:0") else f"{state} ({code})"
        elig = rest[0] if rest and rest[0].isdigit() else sub
        wait = took(int(start) - int(elig)) if elig.isdigit() and start.isdigit() else "not started"
        if elig != sub and elig.isdigit() and sub.isdigit() and int(elig) > int(sub) + 60:
            wait += f", after {took(int(elig) - int(sub))} held for a dependency"
        print(f"| {job} | {name} | {part} | {qos} | {nodes} | {st} | {utc(sub)} | {wait} | {elapsed} |")
    print()


# PR 488's measurements on a rented RTX PRO 6000, 2026-12-01 (lpbf-videos/unreal/README.md, "Measured")
RTX_PRO_6000 = {
    "build": "75 to 140 s a build (video 2, then 745 objects: 126 s), after about 6 min for the first editor start "
             "(the engine's shaders)",
    "rebuild": "as build",
    "render": "about 50 s to start, then 0.14 to 0.2 s a frame alone: video 2's 3,551 frames in about 9 to 13 min",
    "encode": "3 to 4 min for video 2's 3,551 frames, beside another render",
}


LPBF_ORDER = ["video1_intro", "video1_kit", "video1_chamber", "video1_parts", "video1_module", "video1_process",
              "video1_tray", "video1_build", "video2_install", "video3_robots", "video4a_powder", "video4b_print"]


def video_info(v: Path) -> dict:
    """a pack's video.txt: path, bytes, sha256, then ffprobe's key=value lines"""
    if not v.exists():
        return {}
    return dict(line.split(": ", 1) if ": " in line else line.split("=", 1) for line in v.read_text().splitlines()
                if ": " in line or "=" in line)


def mb(kv: dict) -> str:
    return f"{int(kv['bytes']) / 1e6:.1f} MB" if kv.get("bytes", "").isdigit() else "?"


def secs(kv: dict) -> str:
    return f"{float(kv['duration']):.1f} s" if kv.get("duration", "").replace(".", "", 1).isdigit() else "?"


def cmd_lpbf_summary(d: Path):
    d = Path(d)
    if not (d / "scene.txt").exists():
        return lpbf_summary_run(d)
    scene = (d / "scene.txt").read_text().strip()
    print(f"## LPBF render on ORC, {d.resolve().name}: `{scene}`\n")
    print_jobs(d / "sacct.txt")
    t = d / "timing.tsv"                    # chain.sh: step, scene, start, end (epoch s), exit code
    rows = [line.split("\t") for line in t.read_text().splitlines() if line.count("\t") == 4] if t.exists() else []
    if rows:
        print("**Steps** (`chain.sh`'s `timing.tsv`; the 2026-12-01 RTX PRO 6000 beside it):\n")
        print("| Step | Scene | Start (UTC) | Took | Exit | 12-01, RTX PRO 6000 |")
        print("|---|---|---|---|---|---|")
        fj = load(d / "frames.json") if (d / "frames.json").exists() else {}
        for step, name, a, b, code in rows:
            span = took(int(b) - int(a)) if a.isdigit() and b.isdigit() else "?"
            if step == "render" and fj.get("count", 0) > 1 and a.isdigit():
                per = (fj["last"] - fj["first"]) / (fj["count"] - 1)
                span += (f": {took(fj['first'] - int(a))} to the first frame, then {fj['count']} frames in "
                         f"{took(fj['last'] - fj['first'])}, {per:.3f} s a frame")
            print(f"| {step} | {name} | {utc(a, '%H:%M:%S')} | {span} | {code} | {RTX_PRO_6000.get(step, '')} |")
        print()
    frames = sorted((d / "frames").glob("frame_*.png")) if (d / "frames").exists() else []
    v = d / "video.txt"
    if v.exists():
        kv = dict(line.split(": ", 1) if ": " in line else line.split("=", 1) for line in v.read_text().splitlines()
                  if ": " in line or "=" in line)
        size = f"{int(kv['bytes']) / 1e6:.1f} MB" if kv.get("bytes", "").isdigit() else "?"
        dur = f"{float(kv['duration']):.1f} s" if kv.get("duration", "").replace(".", "", 1).isdigit() else "?"
        print(f"**Video** (left on ORC): `{kv.get('path', '?')}`, {kv.get('codec_name', '?')} "
              f"{kv.get('width', '?')}x{kv.get('height', '?')} at {kv.get('r_frame_rate', '?')} fps, "
              f"{kv.get('nb_frames', '?')} frames, {dur}, {size}.\n")
    if frames:
        print(f"**Frames:** {len(frames)} evenly spaced, " + ", ".join(f"`{p.name}`" for p in frames) + ".\n")
    r = d / "build_result.json"
    if r.exists():
        res = load(r)
        flat = {k: v for k, v in res.items() if isinstance(v, (str, int, float, bool)) and len(str(v)) < 120}
        print("**Build result:** " + ", ".join(f"{k} = {v}" for k, v in flat.items()) + "\n")


def lpbf_summary_run(d: Path):
    """orc.sh pack lpbf's layout since 2026-12-09: the run's jobs and timings at the top, a folder per scene"""
    stamp = d.resolve().name
    scenes = [p.name for p in d.iterdir() if p.is_dir() and p.name != "logs"]
    scenes.sort(key=lambda n: (LPBF_ORDER.index(n) if n in LPBF_ORDER else len(LPBF_ORDER), n))
    renders = [n for n in scenes if n != "video1_build"]   # video1_build is the chapters joined, not a render
    joined = ", and video 1's chapters joined" if "video1_build" in scenes else ""
    print(f"## LPBF renders on ORC, {stamp}: {len(renders)} scenes{joined}\n")
    print_jobs(d / "sacct.txt")
    lane = {}
    log = d / "logs" / "chain.log"
    if log.exists():
        for m in re.finditer(r"chain(?:\[(\w+)\])?: build (\S+)", log.read_text(errors="replace")):
            lane[m.group(2)] = m.group(1) or "a"
    steps = {}                                  # scene -> step -> [(start, end, exit)]
    t = d / "timing.tsv"
    for line in (t.read_text().splitlines() if t.exists() else []):
        f = line.split("\t")
        if len(f) == 5 and f[2].isdigit() and f[3].isdigit():
            steps.setdefault(f[1], {}).setdefault(f[0], []).append((int(f[2]), int(f[3]), f[4]))

    def span(rows):
        if not rows:
            return ""
        out = [took(b - a) + ("" if code == "0" else f" (exit {code})") for a, b, code in rows]
        return ", then ".join(out)

    # each scene's rendering window (its first frame to its last): a frame takes several times longer while the other
    # lane renders on the same card, so the pace is labeled alone or beside
    win = {}
    for n in scenes:
        fj = load(d / n / "frames.json") if (d / n / "frames.json").exists() else {}
        if fj.get("count", 0) > 1:
            win[n] = (fj["first"], fj["last"])

    def shared(n) -> float:
        """the share of n's rendering window during which another scene was rendering too"""
        a, b = win[n]
        iv = sorted((max(a, c), min(b, e)) for m, (c, e) in win.items() if m != n and min(b, e) > max(a, c))
        tot, cs, ce = 0.0, None, None
        for x, y in iv:
            if ce is None or x > ce:
                tot += (ce - cs) if ce is not None else 0.0
                cs, ce = x, y
            else:
                ce = max(ce, y)
        tot += (ce - cs) if ce is not None else 0.0
        return tot / (b - a) if b > a else 0.0

    def beside(n) -> str:
        f = shared(n)
        return "alone" if f < 0.05 else f"the other lane rendering {f:.0%} of the time"

    print("**Scenes** (`chain.sh`'s `timing.tsv`, the frames' own times, and the videos; times UTC):\n")
    print("| Scene | Lane | Frames | Build | Render | To the first frame | A frame | Encode | Video |")
    print("|---|---|---|---|---|---|---|---|---|")
    total_frames, first, last, per = 0, None, None, []
    for n in scenes:
        sd = d / n
        st = steps.get(n, {})
        fj = load(sd / "frames.json") if (sd / "frames.json").exists() else {}
        rec = load(sd / "record.json") if (sd / "record.json").exists() else {}
        kv = video_info(sd / "video.txt")
        count = fj.get("count", 0)
        frames = f"{count:,}" + (f" of {rec['n_frames']:,}" if rec.get("n_frames") and rec["n_frames"] != count else "")
        if not count:
            frames = ""
        total_frames += count
        ren = st.get("render", [])
        to_first = per_frame = ""
        if ren and count:
            a = ren[-1][0]
            to_first = took(fj["first"] - a)
            if count > 1:
                pf = (fj["last"] - fj["first"]) / (count - 1)
                per_frame = f"{pf:.3f} s, {beside(n)}"
                per.append((count, pf, shared(n)))
        enc = st.get("encode", []) or st.get("join", [])
        video = f"{mb(kv)}, {secs(kv)}" if kv else ""
        build = span(st.get("build", []) + st.get("rebuild", []))
        print(f"| `{n}` | {lane.get(n, '' if n == 'video1_build' else '?')} | {frames} | {build} | {span(ren)} | "
              f"{to_first} | {per_frame} | {span(enc)} | {video} |")
        for rows in st.values():
            for a, b, _ in rows:
                first = a if first is None else min(first, a)
                last = b if last is None else max(last, b)
    print()
    if first is not None:
        print(f"From the first step's start ({utc(str(first), '%H:%M:%S')}) to the last step's end "
              f"({utc(str(last), '%H:%M:%S')}): {took(last - first)}, {total_frames:,} frames in all. ", end="")
        groups = (("Scenes that rendered alone took", [(c, pf) for c, pf, f in per if f < 0.05]),
                  ("Scenes that rendered while the other lane did too, for most of their time, took",
                   [(c, pf) for c, pf, f in per if f > 0.5]),
                  ("The rest, beside the other lane for part of their time, took",
                   [(c, pf) for c, pf, f in per if 0.05 <= f <= 0.5]))
        for what, rows in groups:
            if rows:
                w = sum(c * pf for c, pf in rows) / sum(c for c, _ in rows)
                print(f"{what} {w:.3f} s a frame ({sum(c for c, _ in rows):,} frames). ", end="")
        print("On 2026-12-01, PR 488's two lanes on a rented RTX PRO 6000 took about 1 h to 1 h 55 min for all eleven "
              "scenes, and on 2026-12-06 `video2_install` alone rendered on this kind of card at 0.123 s a frame.\n")
    vids = [(n, video_info(d / n / "video.txt")) for n in scenes]
    vids = [(n, kv) for n, kv in vids if kv]
    if vids:
        print("**Videos** (left on ORC; size and sha256 as there):\n")
        print("| Video | Path on ORC | Stream | Length | Bytes | sha256 |")
        print("|---|---|---|---|---|---|")
        for n, kv in vids:
            stream = f"{kv.get('codec_name', '?')} {kv.get('width', '?')}x{kv.get('height', '?')} at {kv.get('r_frame_rate', '?')} fps"
            print(f"| `{n}.mp4` | `{kv.get('path', '?')}` | {stream} | {secs(kv)} | {kv.get('bytes', '?')} | "
                  f"`{kv.get('sha256', '?')}` |")
        print()
    k = d / "engine_kept.txt"
    if k.exists():
        print("**The engine's lasting copy** (`MANIFEST.txt` beside it):\n")
        print("```\n" + k.read_text().rstrip() + "\n```\n")
    sheets = [n for n in scenes if (d / n / "contact.jpg").exists()]
    if sheets:
        print("**Contact sheets** (6 evenly spaced frames each):\n")
        for n in sheets:
            fj = load(d / n / "frames.json") if (d / n / "frames.json").exists() else {}
            pick = ", ".join(str(x) for x in fj.get("picked", []))
            print(f"`{n}`" + (f", frames {pick}" if pick else "") + f":\n\n![{n}]({n}/contact.jpg)\n")


def cmd_smoke_summary(d: Path):
    d = Path(d)
    if not d.exists():
        print("no smoke test yet")
        return
    print(f"## Smoke test {d.resolve().name}\n")
    print_jobs(d / "sacct.txt")
    cpu = sorted(d.glob("cpu_task_*.json"))
    print(f"**CPU array:** {len(cpu)} of 4 tasks reported.\n")
    if cpu:
        print("| Task | Node | CPU | CPUs | Seconds |")
        print("|---|---|---|---|---|")
        for p in cpu:
            r = load(p)
            print(f"| {r.get('task')} | {r.get('node')} | {r.get('cpu')} | {r.get('cpus')} | {r.get('seconds')} |")
        print()
    rows = []
    g = d / "gpu.json"
    if g.exists():
        r = load(g)
        rows.append(("Node, GPU, driver", f"{r.get('node')}: {r.get('gpu')}, driver {r.get('driver')}"))
    t = d / "torch.json"
    if t.exists():
        r = load(t)
        if r.get("available"):
            rows.append(("PyTorch", f"{r.get('torch')} (CUDA {r.get('cuda_build')}) on {r.get('device')}, capability "
                         f"{r.get('capability')}; float64 matmul vs CPU, max relative error {r.get('max_rel_err')}; "
                         f"float32 {r.get('fp32_tflops')} TFLOP/s; {'ok' if r.get('ok') else 'FAILED'}"))
        else:
            rows.append(("PyTorch", f"{r.get('torch')} (CUDA {r.get('cuda_build')}): no CUDA device ({r.get('error')})"))
    b = d / "blender.json"
    if b.exists():
        r = load(b)
        rows.append(("Blender", f"{r.get('blender')}: Cycles on {r.get('device_type')} "
                     f"({', '.join(r.get('devices') or []) or 'no GPU'}), {r.get('resolution')} at "
                     f"{r.get('samples')} samples in {r.get('seconds')} s" if r.get("device_type")
                     else f"{r.get('blender')}: {r.get('error')}"))
    v = d / "graphics.json"
    if v.exists():
        r = load(v)
        rows.append(("Vulkan and EGL (Unreal, EEVEE)", f"NVIDIA Vulkan ICD: {r.get('nvidia_vulkan_icd') or 'none'}; "
                     f"libvulkan: {r.get('libvulkan')}; NVIDIA EGL: {r.get('nvidia_egl')}; "
                     f"vulkaninfo: {r.get('vulkaninfo') or 'not installed'}"))
    if rows:
        print("**GPU job:**\n")
        print("| Check | Result |")
        print("|---|---|")
        for k, val in rows:
            print(f"| {k} | {val} |")
        if (d / "blender_frame.png").exists():
            print("\nBlender's frame: `blender_frame.png`.")
    else:
        print("**GPU job:** no results yet.")


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    c, a = argv[0], argv[1:]
    if c == "name":
        print(name_of(a[0]))
    elif c == "tree":
        print(load(a[0])["twin_tree"])
    elif c == "jobs":
        print(" ".join(str(int(j["job"])) for j in load(a[0])["jobs"]))
    elif c == "todo":
        ex = a[a.index("--exclude") + 1] if "--exclude" in a else ""
        cmd_todo(Path(a[0]), ex)
    elif c == "accept-gpcheck":
        return cmd_accept(a[0])
    elif c == "status":
        cmd_status(Path(a[0]))
    elif c == "scrub":
        return cmd_scrub(Path(a[0]))
    elif c == "orc-status":
        cmd_orc_status(Path(a[0]), a[1])
    elif c == "smoke-summary":
        cmd_smoke_summary(Path(a[0]))
    elif c == "lpbf-summary":
        cmd_lpbf_summary(Path(a[0]))
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
