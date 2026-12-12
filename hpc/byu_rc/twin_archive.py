#!/usr/bin/env python3
"""twin_archive.py: round 6's twin data on ORC, measured, recorded and packed.

Sterling's rule (2026-12-11, CLAUDE.md "Keep everything an ORC result depends on"): ORC runs keep full provenance and
their intermediate data, every checkpoint included, and a file counts as kept only when a copy with a matching sha256
exists off ORC. This runs on ORC's login node (Python 3.9, no packages) over ~/vcl_hpc/twin6, where orc.sh submit twin
keeps each plan (its plan file, commit, one git worktree a job) and twin_keep.sh keeps every save (keep/).

    python3 twin_archive.py inventory OUT.json [--hash] [--plans a,b]   every file the plans made, by kind
    python3 twin_archive.py measure INV.json [PLANS_DIR]                 the per-plan table, files and bytes by kind
    python3 twin_archive.py forecast INV.json                            every save the round will make, and its size
    python3 twin_archive.py pack INV.json OUT_DIR [--env ENV_DIR]        PROVENANCE.json a job, scrubbed tar.zst
                                                                         bundles of at most ~5 GB, MANIFEST.csv

A file a plan made is what git calls untracked, ignored or modified under a worktree's vertical-lab/out (rows,
events, checkpoints, the slice's ids.log and gpcheck.json), the kept saves and wave logs under keep/, the staged rows
under stage/, and the Slurm logs in ~/vcl_hpc/logs. The worktrees themselves are the repo at the plan's commit, and
aren't packed. Paths are written with ~ for the home directory; the username, user id and full hostnames are scrubbed
from every text file packed, and every binary file packed is checked for them (a mention is reported, not changed).
"""
from __future__ import annotations

import argparse
import calendar
import csv
import getpass
import hashlib
import io
import json
import lzma
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import time
from pathlib import Path

WORK = Path(os.environ.get("VCL_WORK", str(Path.home() / "vcl_hpc")))
HOMES = sorted({h for h in (str(Path.home()), os.path.realpath(str(Path.home()))) if h and h != "/"},
               key=len, reverse=True)
USER = os.environ.get("USER") or getpass.getuser()
UID = os.getuid()
DOMAIN = socket.getfqdn().split(".", 1)[1] if "." in socket.getfqdn() else ""
BUNDLE_MAX = int(float(os.environ.get("BUNDLE_MAX_GB", "5")) * 1e9)
# where twin_keep.sh moves superseded saves (ORC's archive area); written archive:<path under the user's archive dir>
ARCHIVE = Path(os.environ.get("TWIN_KEEP_ARCHIVE", f"/nobackup/archive/usr/{USER}/vcl_hpc/twin6"))
ARCHIVE_ROOT = ARCHIVE.parent.parent
TEXT_SUFFIXES = {".out", ".log", ".json", ".jsonl", ".tsv", ".csv", ".txt", ".md", ".sh", ""}


def real(where: str) -> Path:
    """A path as written in an inventory (~/..., archive:...) back to the file."""
    if where.startswith("archive:"):
        return ARCHIVE_ROOT / where[len("archive:"):]
    if where.startswith("~"):
        return Path(HOMES[-1] + where[1:])
    return Path(where)


def tilde(p) -> str:
    s = str(p)
    if s.startswith(str(ARCHIVE_ROOT) + "/"):
        return "archive:" + s[len(str(ARCHIVE_ROOT)) + 1:]
    for h in HOMES:
        if s == h or s.startswith(h + "/"):
            return "~" + s[len(h):]
    return s


def utc(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))


def stamp(ts: float) -> str:
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(ts))


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plan_dirs(top: Path, only=None) -> list:
    out = [d for d in sorted(top.iterdir()) if d.is_dir() and (d / "commit").is_file()]
    return [d for d in out if not only or d.name in only]


def plan_file(d: Path) -> Path:
    files = sorted(d.glob("*.json"))
    if len(files) != 1:
        raise SystemExit(f"expected one plan file in {d.name}, found {len(files)}")
    return files[0]


def job_dirs(d: Path) -> list:
    return sorted((p for p in (d / "jobs").glob("job-*") if p.is_dir()), key=lambda p: int(p.name[4:]))


def generated(wt: Path) -> list:
    """Files under the worktree's vertical-lab/out that git doesn't have as they are: untracked, ignored or changed."""
    r = subprocess.run(["git", "-C", str(wt), "status", "--porcelain=v1", "-z", "--untracked-files=all",
                        "--ignored=matching", "--", "vertical-lab/out"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"git status failed in {tilde(wt)}: {r.stderr.decode()[-300:]}")
    out = []
    for ent in r.stdout.decode().split("\0"):
        if len(ent) < 4:
            continue
        p = wt / ent[3:]
        if "__pycache__" in p.parts:
            continue
        if p.is_dir():
            out += [q for q in p.rglob("*") if q.is_file() and "__pycache__" not in q.parts]
        elif p.is_file():
            out.append(p)
    return out


def kind_of(rel: str, plan: str) -> str:
    if "/out/twin6/checkpoints/" in rel:
        return "ckpt_tmp" if rel.endswith(".tmp") else "ckpt_live"
    if "/out/twin6/runs/" in rel:
        return "errors" if rel.endswith(".errors.jsonl") else "rows"
    if "/out/twin6/events/" in rel:
        return "events"
    if f"/out/twin6/slices/{plan}/" in rel:
        return "slice_logs"
    return "other"


def entry(path: Path, plan: str, job, kind: str, arc: str, want_hash: bool) -> dict:
    st = path.stat()
    e = dict(plan=plan, job=job, kind=kind, path=tilde(path), arc=arc, bytes=st.st_size, ino=st.st_ino,
             nlink=st.st_nlink, mtime_utc=utc(st.st_mtime))
    if want_hash:
        e["sha256"] = sha256(path)
    return e


def cmd_inventory(out: Path, want_hash: bool, only=None, top: Path = WORK / "twin6"):
    files = []
    for d in plan_dirs(top, only):
        name = d.name
        for f in [plan_file(d)] + [d / x for x in ("commit", "branch", "sif") if (d / x).is_file()]:
            files.append(entry(f, name, None, "plan", f"{name}/plan/{f.name}", want_hash))
        for x in ("index.tsv", "moved.tsv"):
            if (d / "keep" / x).is_file():
                files.append(entry(d / "keep" / x, name, None, "keep_index", f"{name}/plan/keep_{x}", want_hash))
        for wt in job_dirs(d):
            k = int(wt.name[4:])
            seen = set()
            moved = sorted((ARCHIVE / name / "keep" / "ckpt" / wt.name).glob("*/*.ckpt.xz"))
            for p in sorted((d / "keep" / "ckpt" / wt.name).glob("*/*.ckpt.xz")) + moved:
                e = entry(p, name, k, "ckpt_kept", f"{name}/job-{k}/checkpoints/{p.parent.name}/{p.name}", want_hash)
                seen.add(e["ino"])
                files.append(e)
            for p in generated(wt):
                rel = str(p.relative_to(wt))
                kind = kind_of(rel, name)
                if kind == "ckpt_tmp":
                    continue                                  # a save being written: the sweep keeps it once renamed
                if kind == "ckpt_live":
                    st = p.stat()
                    if st.st_ino in seen:
                        continue                              # kept already, under its save time
                    arc = f"{name}/job-{k}/checkpoints/{p.name[:-len('.ckpt.xz')]}/{stamp(st.st_mtime)}.ckpt.xz"
                elif kind in ("rows", "errors"):
                    arc = f"{name}/job-{k}/runs/{p.name}"
                elif kind == "events":
                    arc = f"{name}/job-{k}/events/{p.name}"
                elif kind == "slice_logs":
                    arc = f"{name}/job-{k}/slice/{p.name}"
                else:
                    arc = f"{name}/job-{k}/other/{rel}"
                files.append(entry(p, name, k, kind, arc, want_hash))
            for p in sorted((d / "keep" / "logs" / wt.name).glob("*/*")):
                files.append(entry(p, name, k, "wave_logs", f"{name}/job-{k}/waves/{p.parent.name}/{p.name}",
                                   want_hash))
            st_dir = d / "stage" / f"rows-{name}-{k}"
            for p in sorted(q for q in st_dir.rglob("*") if q.is_file()):
                files.append(entry(p, name, k, "stage", f"{name}/job-{k}/stage/{p.relative_to(st_dir)}", want_hash))
            for p in sorted((WORK / "logs").glob(f"twin6-{name}_*_{k}.out")):
                files.append(entry(p, name, k, "slurm_log", f"{name}/job-{k}/slurm/{p.name}", want_hash))
    inv = dict(made_utc=utc(time.time()), top=tilde(top), hashed=want_hash, files=files)
    out.write_text(json.dumps(inv, indent=1) + "\n")
    print(f"inventory: {len(files)} files, {sum(f['bytes'] for f in files) / 1e9:.3f} GB (apparent), "
          f"{len({f['ino'] for f in files})} inodes -> {out.name}")


# ----------------------------------------------------------------------------------------------------------- measure
KINDS = ["ckpt_kept", "ckpt_live", "rows", "errors", "events", "slice_logs", "wave_logs", "stage", "slurm_log",
         "other", "plan", "keep_index"]


def unique_bytes(fs) -> int:
    seen, n = set(), 0
    for f in fs:
        if f["ino"] not in seen:
            seen.add(f["ino"])
            n += f["bytes"]
    return n


def cmd_measure(inv_path: Path, plans_dir=None):
    inv = json.loads(inv_path.read_text())
    files = inv["files"]
    by = {}
    for f in files:
        by.setdefault(f["plan"], []).append(f)
    out = dict(made_utc=inv["made_utc"], plans={})
    for plan, fs in sorted(by.items()):
        row = {}
        for k in KINDS:
            g = [f for f in fs if f["kind"] == k]
            row[k] = dict(files=len(g), bytes=unique_bytes(g))
        saves = [f for f in fs if f["kind"] in ("ckpt_kept", "ckpt_live")]
        row["saves"] = len({f["ino"] for f in saves})
        row["total_bytes"] = unique_bytes(fs)
        if plans_dir:
            p = json.loads((Path(plans_dir) / f"{plan}.json").read_text())
            row["runs"] = sum(len(j["runs"]) for j in p["jobs"])
            row["jobs"] = len(p["jobs"])
        out["plans"][plan] = row
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------------------------------------------------- forecast
SAVE_RE = re.compile(r"(\S+): stopped at day ([0-9.]+) and saved to out/twin6/checkpoints/\S+ \(([0-9.]+) MB\)")


def save_lines(top: Path) -> dict:
    """Every save the plans' ids.log files report (the slice's own and the wave copies under keep/logs):
    {(plan, run id, day): MB}."""
    out = {}
    for d in plan_dirs(top):
        logs = list(d.glob("jobs/job-*/vertical-lab/out/twin6/slices/*/job-*/ids.log")) + \
            list(d.glob("keep/logs/job-*/*/ids.log"))
        for f in logs:
            for line in f.read_text(errors="replace").splitlines():
                m = SAVE_RE.search(line)
                if m:
                    out[(d.name, m.group(1), float(m.group(2)))] = float(m.group(3))
    return out


def fit_line(pts):
    """Least squares MB = a + b * day over a plan's saves (b >= 0, a >= 0); one point: through the origin."""
    if not pts:
        return None
    if len({d for d, _ in pts}) < 2:
        d, mb = pts[0]
        return 0.0, mb / d
    n = len(pts)
    mx = sum(d for d, _ in pts) / n
    my = sum(m for _, m in pts) / n
    sxx = sum((d - mx) ** 2 for d, _ in pts)
    b = max(0.0, sum((d - mx) * (m - my) for d, m in pts) / sxx)
    a = max(0.0, my - b * mx)
    return a, b


def horizon_of(rid: str) -> int:
    m = re.search(r"_d(\d+)$", rid)
    return int(m.group(1)) if m else 1826           # round 6c's grid: five years unless the id says otherwise


def arm_of(rid: str) -> str:
    return re.sub(r"_s\d+(?=_|$)", "", rid)


PACE_K = (1.0, 1.5, 2.0)


def cmd_forecast(inv_path: Path, top: Path, speed_key: str = "7763"):
    """Every save the round will make, and its size.

    How many. A run that has finished made the saves it made. A run still going is saved at the end of every wave but
    its last, ceil(W) - 1 saves for W waves, and its s-th save falls at day d1 s^(1/k), where d1 is the day its first
    save reached and its cumulative cost grows as day^k. Two ways to get W:
    'plan', the plan's own cost model, W = est_cpu_s x speed / (hours - overhead), with k = ln(1/W) / ln(d1/H) to fit
    the first save (horizon H);
    'pace', the first wave's measured pace, W = (H/d1)^k, for k = 1, 1.5 and 2 (round 6g's cost model has its network
    arms' cost growing as day^1.4-1.8: twin/opt/think6_cost.py, checks/r6g/cost6g.md).
    A run not yet saved takes its arm's median d1/H (an arm is a run id without its seed), else its plan's.
    How big, two models: 'line', each arm's straight line through its runs' first saves (MB = a + b day, b >= 0; the
    runs reached different days in the same wave), its plan's for an arm with none; 'cap', 'line' with no save larger
    than the largest the round has made so far (cap_mb): a bounded GP's matrices stop growing once it fits on its
    subset, and in round 6g's largest first save the largest matrix is already at the subset's size."""
    inv = json.loads(inv_path.read_text())
    saves = save_lines(top)
    cap_mb = max(saves.values(), default=0.0)
    finished = {}
    for f in inv["files"]:
        if f["kind"] == "events":
            finished.setdefault(f["plan"], set()).add(Path(f["arc"]).name.split(".json")[0])
    models = ["plan"] + [f"pace_k{k:g}" for k in PACE_K]
    out = dict(made_utc=utc(time.time()), inventory=inv_path.name, cap_mb=cap_mb, models=models, plans={},
               method=cmd_forecast.__doc__.strip())
    for d in plan_dirs(top):
        name = d.name
        p = json.loads(plan_file(d).read_text())
        sp = p["speeds"][speed_key] / p["speeds"].get("9V45", 1.0)
        wave_h = p["hours"] - p.get("overhead_h", 0.25)
        obs = {}
        made = {}
        for (pl, rid, day), mb in saves.items():
            if pl == name:
                made.setdefault(rid, []).append((day, mb))
        for rid, v in made.items():
            obs[rid] = min(v)                                # the first save: the earliest day
        done = finished.get(name, set())
        arms = {}
        for rid in p["runs"]:
            arms.setdefault(arm_of(rid), []).append(rid)
        frac_plan = sorted(obs[r][0] / horizon_of(r) for r in obs)
        arm_fit, plan_pts = {}, sorted(obs.values())
        for a, rids in arms.items():
            pts = sorted(obs[r] for r in rids if r in obs)
            fr = sorted(obs[r][0] / horizon_of(r) for r in rids if r in obs)
            arm_fit[a] = dict(line=fit_line(pts) or fit_line(plan_pts), n=len(pts),
                              frac=fr[len(fr) // 2] if fr else (frac_plan[len(frac_plan) // 2] if frac_plan else None))
        n_saves = {m: 0 for m in models}
        gb = {m: dict(line=0.0, cap=0.0) for m in models}
        unknown = 0
        for rid, v in p["runs"].items():
            H = horizon_of(rid)
            af = arm_fit[arm_of(rid)]
            if rid in done:                                   # finished: the saves it made
                for m in models:
                    for day, mb in made.get(rid, []):
                        n_saves[m] += 1
                        gb[m]["line"] += mb / 1e3
                        gb[m]["cap"] += mb / 1e3
                continue
            d1 = obs[rid][0] if rid in obs else (af["frac"] * H if af["frac"] else None)
            if not d1 or not af["line"] or d1 >= H:
                unknown += 1
                continue
            a, b = af["line"]
            Wp = v["est_cpu_s"] * sp / 3600.0 / wave_h
            for m in models:
                if m == "plan":
                    W = Wp
                    k = math.log(1.0 / W) / math.log(d1 / H) if W > 1.0 else 1.0
                else:
                    k = float(m[len("pace_k"):])
                    W = (H / d1) ** k
                n = max(0, math.ceil(W) - 1)
                n_saves[m] += n
                for s_ in range(1, n + 1):
                    day = min(H, d1 * s_ ** (1.0 / max(k, 1e-6)))
                    gb[m]["line"] += (a + b * day) / 1e3
                    gb[m]["cap"] += min(a + b * day, cap_mb) / 1e3
        out["plans"][name] = dict(
            runs=len(p["runs"]), finished=len(done & set(p["runs"])), saved=len(obs), jobs=len(p["jobs"]),
            waves_plan=[round(min(x["est_cpu_s"] for x in p["runs"].values()) * sp / 3600 / wave_h, 1),
                        round(max(x["est_cpu_s"] for x in p["runs"].values()) * sp / 3600 / wave_h, 1)],
            first_saves=dict(n=len(obs), mb_min=min((m for _, m in obs.values()), default=None),
                             mb_max=max((m for _, m in obs.values()), default=None),
                             day_min=min((d_ for d_, _ in obs.values()), default=None),
                             day_max=max((d_ for d_, _ in obs.values()), default=None)),
            arms={a: dict(n_first_saves=v["n"], line_mb=dict(a=v["line"][0], b_per_day=v["line"][1]) if v["line"]
                          else None, d1_over_H=v["frac"]) for a, v in arm_fit.items()},
            saves=n_saves, gb=gb, runs_without_a_forecast=unknown)
    tot = dict(saves={m: sum(v["saves"][m] for v in out["plans"].values()) for m in models},
               gb={m: {z: sum(v["gb"][m][z] for v in out["plans"].values()) for z in ("line", "cap")} for m in models})
    out["total"] = tot
    print(json.dumps(out, indent=1))


# -------------------------------------------------------------------------------------------------------------- pack
def scrub_text(text: str, json_like: bool) -> str:
    for h in HOMES:
        text = text.replace(h, "~")
    if USER:
        text = re.sub(r"\b" + re.escape(USER) + r"\b", "<user>", text)
    if DOMAIN:
        text = re.sub(r"\b([A-Za-z0-9-]+)\." + re.escape(DOMAIN) + r"\b", r"\1", text)
    text = re.sub(r"/run/user/\d+", "/run/user/<uid>", text)
    if not json_like:
        text = re.sub(r"\b%d\b" % UID, "<uid>", text)
    return text


def mentions(data: bytes) -> list:
    hit = [h for h in HOMES if h.encode() in data]
    if USER and re.search(rb"(?<![A-Za-z0-9_])" + re.escape(USER.encode()) + rb"(?![A-Za-z0-9_])", data):
        hit.append("username")
    if DOMAIN and DOMAIN.encode() in data:
        hit.append("domain")
    return hit


def record_mentions(obj) -> list:
    """A record's string values (not its numbers, which are data) checked for the home path, the username, the
    domain and the uid as a word (sacct's state reads 'CANCELLED by <uid>')."""
    hit = set()
    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            stack.extend(o.values())
        elif isinstance(o, (list, tuple)):
            stack.extend(o)
        elif isinstance(o, str):
            hit.update(mentions(o.encode()))
            if re.search(r"(?<![0-9A-Za-z])" + str(UID) + r"(?![0-9A-Za-z])", o):
                hit.add("uid")
    return sorted(hit)


def redact_same_length(raw: bytes) -> bytes:
    """The username (so the home path too) and the domain, replaced by as many underscores: a pickle's strings carry
    their lengths, so a same-length change leaves a checkpoint loadable (its paths are module file names)."""
    out = raw
    if USER:
        out = re.sub(rb"(?<![A-Za-z0-9_])" + re.escape(USER.encode()) + rb"(?![A-Za-z0-9_])", b"_" * len(USER), out)
    if DOMAIN:
        out = out.replace(DOMAIN.encode(), b"_" * len(DOMAIN))
    return out


def xz_pass(args):
    """One .xz file: its mentions, and if it has any, a same-length scrubbed copy at dst (lzma preset 1, as ckpt6)."""
    src, dst = args
    raw = lzma.decompress(Path(src).read_bytes())
    hits = mentions(raw)
    if not hits:
        return src, [], None, None, []
    new = redact_same_length(raw)
    assert len(new) == len(raw)
    blob = lzma.compress(new, preset=1)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_bytes(blob)
    return src, hits, hashlib.sha256(blob).hexdigest(), len(blob), mentions(new)


def xz_mentions(path: Path) -> list:
    """Decompress an .xz file in pieces and look for the home path, the username or the domain."""
    d = lzma.LZMADecompressor()
    tail, hits = b"", set()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            chunk = tail + d.decompress(b)
            hits.update(mentions(chunk))
            tail = chunk[-256:]
    return sorted(hits)


def slurm_tasks(plans) -> dict:
    """Every Slurm task of the plans' array jobs since 2026-12-10, with its batch step's MaxRSS."""
    names = ",".join(f"twin6-{p}" for p in plans)
    fmt = "JobID,JobIDRaw,JobName,State,ExitCode,Partition,NodeList,ReqMem,AllocCPUS,Timelimit,Submit,Start,End," \
          "Elapsed,MaxRSS,Constraints"
    env = dict(os.environ, SLURM_TIME_FORMAT="%s")
    if not shutil.which("sacct"):
        return {}
    r = subprocess.run(["sacct", "-n", "-P", "-S", "2026-12-10T00:00", f"--name={names}", "-o", fmt],
                       capture_output=True, text=True, env=env)
    if r.returncode:                                          # an older sacct without Constraints
        fmt = fmt.rsplit(",", 1)[0]
        r = subprocess.run(["sacct", "-n", "-P", "-S", "2026-12-10T00:00", f"--name={names}", "-o", fmt],
                           capture_output=True, text=True, env=env)
    cols = fmt.split(",")
    tasks, rss = {}, {}
    for line in r.stdout.splitlines():
        v = dict(zip(cols, line.split("|")))
        jid = v["JobID"]
        if jid.endswith(".batch"):
            rss[jid[:-6]] = v.get("MaxRSS", "")
            continue
        if "." in jid or "_" not in jid or "[" in jid:
            continue
        tasks[jid] = v
    out = {}
    for jid, v in tasks.items():
        plan = v["JobName"][len("twin6-"):]
        job = int(jid.split("_")[1])

        def t(x):
            return utc(int(x)) if x and x.isdigit() else None

        out.setdefault((plan, job), []).append(dict(
            slurm_job=jid, raw_id=v["JobIDRaw"], state=re.sub(r"\bby \d+", "by <uid>", v["State"]), exit_code=v["ExitCode"],
            partition=v["Partition"], node=v["NodeList"], constraint=v.get("Constraints") or None,
            cpus=int(v["AllocCPUS"] or 0), req_mem=v["ReqMem"], time_limit=v["Timelimit"], submit_utc=t(v["Submit"]),
            start_utc=t(v["Start"]), end_utc=t(v["End"]), elapsed=v["Elapsed"], max_rss=rss.get(jid, "") or None))
    for k in out:
        out[k].sort(key=lambda x: (x["submit_utc"] or "", x["slurm_job"]))
    return out


def cpu_of(log: Path) -> str | None:
    try:
        with open(log, errors="replace") as fh:
            for line in fh:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


def cron_line(plan: str) -> str | None:
    for f in (WORK / "r6g_cron_lines_sif.txt",):
        if f.is_file():
            for line in f.read_text().splitlines():
                if line.endswith(f"# twin6-{plan}"):
                    return scrub_text(line, False)
    return None


def cmd_pack(inv_path: Path, out: Path, env_dir=None, after=()):
    """after: earlier packs' MANIFEST.csv files; a file they hold (same name, same sha256 on ORC) isn't packed again,
    so each pack is the round's next increment, its bundles named <plan>-job-<k>.<pack time>.tar.zst."""
    inv = json.loads(inv_path.read_text())
    if not inv.get("hashed"):
        raise SystemExit("pack needs an inventory made with --hash")
    done = set()
    for m in after:
        with open(m, newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("kind") != "bundle":                  # by name in the archive: a save moved to the
                    done.add((r["file"], r.get("orc_sha256") or r["sha256"]))   # archive area keeps its name
    files = [f for f in inv["files"] if (f["arc"], f["sha256"]) not in done]
    print(f"pack: {len(files)} files to pack ({len(inv['files']) - len(files)} packed before)", flush=True)
    when = stamp(time.time())
    out.mkdir(parents=True, exist_ok=True)
    (out / "bundles").mkdir(exist_ok=True)
    (out / "provenance").mkdir(exist_ok=True)
    plans = sorted({f["plan"] for f in files})
    tasks = slurm_tasks(plans)
    env = {}
    if env_dir:
        for p in sorted(Path(env_dir).iterdir()):
            if p.is_file():
                env[p.name] = dict(bytes=p.stat().st_size, sha256=sha256(p))
    env_hash = hashlib.sha256(json.dumps(env, sort_keys=True).encode()).hexdigest() if env else None
    try:
        tool_commit = subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "HEAD"],
                                     capture_output=True, text=True).stdout.strip()
    except OSError:
        tool_commit = ""
    manifest, problems = [], []
    # every .xz file (saves, event logs) decompressed and checked, in parallel; one that mentions the username gets a
    # same-length scrubbed copy under OUT/scrubbed/, which is what's packed
    from concurrent.futures import ProcessPoolExecutor
    xz = [f for f in files if f["path"].endswith(".xz")]
    jobs = [(str(real(f["path"])), str(out / "scrubbed" / f["arc"])) for f in xz]
    xz_done = {}
    with ProcessPoolExecutor(int(os.environ.get("PACK_WORKERS", "4"))) as ex:
        for src, hits, sha, nb, left in ex.map(xz_pass, jobs, chunksize=4):
            xz_done[src] = (hits, sha, nb, left)
    print(f"xz pass: {len(xz_done)} files, {sum(1 for v in xz_done.values() if v[0])} scrubbed to a same-length copy",
          flush=True)
    groups = {}
    for f in files:
        groups.setdefault((f["plan"], f["job"]), []).append(f)
    for (plan, job), fs in sorted(groups.items(), key=lambda x: (x[0][0], -1 if x[0][1] is None else x[0][1])):
        d = WORK / "twin6" / plan
        # the scrubbed copy of each text file, and a check of each binary one
        # payload: (entry, source, data, sha256, bytes, scrubbed). A text file is read once, scrubbed, and packed from
        # those bytes (a running task's log can grow meanwhile); a binary file (xz rows and saves, written once and
        # renamed into place) is checked for mentions and packed from disk, re-hashed if it changed since the inventory
        payload = []
        for f in sorted(fs, key=lambda x: x["arc"]):
            src = real(f["path"])
            if not src.exists():
                problems.append(f"{f['arc']}: gone since the inventory (a finished run's save, kept under keep/)")
                continue
            if src.name.endswith(".xz"):
                hits, sha_s, nb_s, left = xz_done.get(str(src), ([], None, None, []))
                if left:
                    problems.append(f"{f['arc']}: still mentions {', '.join(left)} after the same-length scrub")
                if hits:
                    f = dict(f, orc_sha256=f["sha256"])
                    payload.append((f, out / "scrubbed" / f["arc"], None, sha_s, nb_s, "same-length"))
                    continue
                st = src.stat()
                same = st.st_ino == f["ino"] and st.st_size == f["bytes"]
                payload.append((f, src, None, f["sha256"] if same else sha256(src), st.st_size, False))
                continue
            raw = src.read_bytes()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                hits = mentions(raw)
                if hits:
                    problems.append(f"{f['arc']}: binary, mentions {', '.join(hits)} (not changed)")
                payload.append((f, src, raw, hashlib.sha256(raw).hexdigest(), len(raw), False))
                continue
            data = scrub_text(text, src.suffix in (".json", ".jsonl", ".tsv", ".csv")).encode()
            if data != raw:
                f = dict(f, orc_sha256=hashlib.sha256(raw).hexdigest())
            payload.append((f, src, data, hashlib.sha256(data).hexdigest(), len(data), data != raw))
        prov = None
        if job is not None:
            p = json.loads(plan_file(d).read_text())
            runs = next((j["runs"] for j in p["jobs"] if int(j["job"]) == job), [])
            ts = tasks.get((plan, job), [])
            for t in ts:
                aid, tid = t["slurm_job"].split("_")
                t["cpu"] = cpu_of(WORK / "logs" / f"twin6-{plan}_{aid}_{tid}.out")
            outs = []
            for f, src, data, sha, nb, scrubbed in payload:
                o = dict(path=f["arc"], kind=f["kind"], bytes=nb, sha256=sha, mtime_utc=f["mtime_utc"])
                if scrubbed:
                    o["scrubbed"] = scrubbed if isinstance(scrubbed, str) else "text"
                    if f.get("orc_sha256"):
                        o["orc_sha256"] = f["orc_sha256"]
                outs.append(o)
            prov = dict(
                campaign="twin round 6g on ORC (issue 557)", plan=plan, job=job, runs=runs,
                plan_file=dict(path=f"out/twin6/slices/{plan}.json", sha256=sha256(plan_file(d))),
                commit=(d / "commit").read_text().strip(), branch=(d / "branch").read_text().strip(),
                twin_tree=p.get("twin_tree"), hours=p.get("hours"), workers=p.get("workers"),
                image=dict(name=Path((d / "sif").read_text().strip()).name) if (d / "sif").is_file() else None,
                command=dict(
                    submit=cron_line(plan),
                    task=f"hpc/byu_rc/twin_slices.sbatch: python -m twin.bench6 ids <run ids> --slice {plan}-{job} "
                         f"--workers $SLURM_CPUS_PER_TASK --hours $HOURS, after python -m twin.gpcheck6"),
                env_lock=dict(sha256=env_hash, files=env) if env else None,
                slurm=ts, outputs=outs, made_utc=utc(time.time()),
                made_by=f"hpc/byu_rc/twin_archive.py pack ({tool_commit[:7]})",
                note="Everything is simulated. Paths in outputs are inside this job's bundle; on ORC they live under "
                     f"~/vcl_hpc/twin6/{plan}/ and ~/vcl_hpc/logs/.")
            if prov["image"] and env.get("image.sha256"):
                prov["image"]["sha256_file"] = "env/image.sha256"
            pj = json.dumps(prov, indent=1).encode() + b"\n"
            left = record_mentions(prov)
            if left:
                problems.append(f"{plan}/job-{job}/PROVENANCE.json: mentions {', '.join(left)}")
            (out / "provenance" / f"{plan}-job-{job}.PROVENANCE.json").write_bytes(pj)
        # bundles of at most BUNDLE_MAX bytes, whole files, in name order
        parts, cur, size = [], [], 0
        for item in payload:
            b = item[4]
            if cur and size + b > BUNDLE_MAX:
                parts.append(cur)
                cur, size = [], 0
            cur.append(item)
            size += b
        if cur or prov:
            parts.append(cur)
        base = (f"{plan}-job-{job}" if job is not None else f"{plan}-plan") + f".{when}"
        for i, part in enumerate(parts, 1):
            name = f"{base}.tar.zst" if len(parts) == 1 else f"{base}.part{i:02d}.tar.zst"
            tmp = out / "bundles" / (name + ".tar")
            with tarfile.open(tmp, "w", format=tarfile.GNU_FORMAT) as tf:
                def add_bytes(arc, data, mtime):
                    ti = tarfile.TarInfo(arc)
                    ti.size, ti.mtime, ti.mode = len(data), int(mtime), 0o644
                    ti.uid = ti.gid = 0
                    ti.uname = ti.gname = ""
                    tf.addfile(ti, io.BytesIO(data))
                if prov is not None and i == 1:
                    add_bytes(f"{plan}/job-{job}/PROVENANCE.json", pj, time.time())
                for f, src, data, sha, nb, scrubbed in part:
                    mt = calendar.timegm(time.strptime(f["mtime_utc"], "%Y-%m-%dT%H:%M:%SZ"))
                    if data is not None:
                        add_bytes(f["arc"], data, mt)
                    else:
                        ti = tf.gettarinfo(str(src), arcname=f["arc"])
                        ti.uid = ti.gid = 0
                        ti.uname = ti.gname = ""
                        ti.mode = 0o644
                        with open(src, "rb") as fh:
                            tf.addfile(ti, fh)
            r = subprocess.run(["zstd", "-q", "-f", "--rm", "-T4", "-3", str(tmp), "-o", str(out / "bundles" / name)])
            if r.returncode:
                raise SystemExit(f"zstd failed on {name}")
            bpath = out / "bundles" / name
            bsum = sha256(bpath)
            manifest.append(dict(file=f"bundles/{name}", bytes=bpath.stat().st_size, sha256=bsum, plan=plan,
                                 job="" if job is None else job, kind="bundle", bundle="",
                                 orc=tilde(bpath), box="", onedrive="", zenodo="", repo=""))
            for f, src, data, sha, nb, scrubbed in part:
                manifest.append(dict(
                    file=f["arc"], bytes=nb, sha256=sha, orc_sha256=f.get("orc_sha256", ""), plan=plan,
                    job="" if job is None else job, kind=f["kind"], bundle=f"bundles/{name}", orc=f["path"],
                    box="", onedrive="", zenodo="", repo=""))
            if prov is not None and i == 1:
                manifest.append(dict(file=f"{plan}/job-{job}/PROVENANCE.json", bytes=len(pj),
                                     sha256=hashlib.sha256(pj).hexdigest(), plan=plan, job=job, kind="provenance",
                                     bundle=f"bundles/{name}",
                                     orc=tilde(out / "provenance" / f"{plan}-job-{job}.PROVENANCE.json"),
                                     box="", onedrive="", zenodo="", repo=""))
        print(f"packed {base}: {len(payload)} files in {len(parts)} bundle(s)", flush=True)
    cols = ["file", "bytes", "sha256", "orc_sha256", "plan", "job", "kind", "bundle", "orc", "box", "onedrive",
            "zenodo", "repo"]
    with open(out / "MANIFEST.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(manifest)
    shutil.rmtree(out / "scrubbed", ignore_errors=True)
    (out / "problems.txt").write_text("".join(x + "\n" for x in problems))
    n_b = sum(1 for m in manifest if m["kind"] == "bundle")
    print(f"pack: {n_b} bundles, {sum(m['bytes'] for m in manifest if m['kind'] == 'bundle') / 1e9:.3f} GB; "
          f"{len(problems)} files with a mention (problems.txt)")


def main(argv) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inventory")
    a.add_argument("out")
    a.add_argument("--hash", action="store_true")
    a.add_argument("--plans", default="")
    a.add_argument("--top", default=str(WORK / "twin6"))
    m = sub.add_parser("measure")
    m.add_argument("inv")
    m.add_argument("plans_dir", nargs="?")
    fc = sub.add_parser("forecast")
    fc.add_argument("inv")
    fc.add_argument("--top", default=str(WORK / "twin6"))
    p = sub.add_parser("pack")
    p.add_argument("inv")
    p.add_argument("out")
    p.add_argument("--env")
    p.add_argument("--after", action="append", default=[], help="an earlier pack's MANIFEST.csv (repeatable)")
    args = ap.parse_args(argv)
    if args.cmd == "inventory":
        cmd_inventory(Path(args.out), args.hash, set(filter(None, args.plans.split(","))) or None, Path(args.top))
    elif args.cmd == "measure":
        cmd_measure(Path(args.inv), args.plans_dir)
    elif args.cmd == "forecast":
        cmd_forecast(Path(args.inv), Path(args.top))
    else:
        cmd_pack(Path(args.inv), Path(args.out), args.env, args.after)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
