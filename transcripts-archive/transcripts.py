"""Public, redacted archive of the Vertical Cloud Lab's Claude Code session transcripts on Zenodo.

The `claude-execution-log` artifacts that @claude runs upload expire after 90 days. Each week
this collects the new ones from a set of PUBLIC repos (--sources), cuts each down to the conversation
(prompts, Claude's replies and thinking, every tool call, and the head and tail of each tool
result), redacts secrets and personal details by pattern, has a Claude session review the result
and add redactions or hold transcripts back (REVIEW.md), and publishes a new Zenodo version.
The full, unredacted artifacts are kept privately elsewhere (OneDrive), not here.

Subcommands, in workflow order:
  fetch    download the previous version's index.json (what is already published)
  collect  download new transcript artifacts from the public repos in --sources
  reduce   cut each transcript to its conversation, one JSON event per line
  scan     redact by pattern, in place; write findings.json (counts and context, no values)
  apply    apply the review's edits.json / holds.json, then scan again (must come back clean)
  bundle   pack this week's transcripts into one .tar.gz and update index.json
  publish  new Zenodo version: previous bundles carried over, plus this week's

Never prints a secret: findings record where and what kind, with the value already replaced.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import gzip
import hashlib
import io
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile

# One record per archive; the workflow sets these per archive (defaults: the VCL record).
TITLE = os.environ.get("ARCHIVE_TITLE") or "Vertical Cloud Lab: Claude Code session transcripts (redacted)"
CREATOR = os.environ.get("ARCHIVE_CREATOR") or "Vertical Cloud Lab, Brigham Young University"
COMMUNITIES = os.environ.get("ARCHIVE_COMMUNITIES", "").split()     # Zenodo community slugs
FUNDING_HTML = os.environ.get("ARCHIVE_FUNDING_HTML", "")              # optional funding sentence
WHOSE = os.environ.get("ARCHIVE_WHOSE_HTML") or (
    '<a href="https://github.com/vertical-cloud-lab/">Vertical Cloud Lab</a> at Brigham Young University')
DEFAULT_SOURCES = "vertical-cloud-lab"   # owners (all their public repos) and/or owner/repo
ARTIFACT_PREFIXES = ("claude-execution-log",)
SKIP_SUFFIXES = ("-encrypted", "-logs-encrypted")
HEAD, TAIL = 4000, 1000          # characters kept from each tool result
TEXT_CAP = 20000                 # cap on any single text/thinking block or tool input
GITHUB = "https://github.com/vertical-cloud-lab/byu-vcl/tree/main/transcripts-archive"


def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


# --------------------------------------------------------------------------- GitHub

def gh_api(path: str, raw: bool = False):
    r = subprocess.run(["gh", "api", path], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip()[:200])
    return r.stdout if raw else json.loads(r.stdout.decode("utf-8"))


def cmd_collect(a) -> None:
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seen = set()
    if a.index and pathlib.Path(a.index).exists():
        seen = {t["artifact_id"] for t in json.loads(pathlib.Path(a.index).read_text())["transcripts"]}
    # Public repos only, whatever the token could see: this record is public, and a public repo's
    # artifacts are already downloadable by any signed-in GitHub user until they expire.
    repos = set()
    for src in (a.sources or DEFAULT_SOURCES).split():
        if "/" in src:
            r = gh_api(f"repos/{src}")
            if not r.get("private") and not r.get("archived"):
                repos.add(r["full_name"])
            continue
        page = 1
        while True:
            batch = gh_api(f"users/{src}/repos?type=owner&per_page=100&page={page}")
            repos |= {r["full_name"] for r in batch if not r.get("private") and not r.get("archived")}
            if len(batch) < 100:
                break
            page += 1
    meta, n, todo = [], 0, []
    for repo in sorted(repos):
        page, arts = 1, []
        while True:
            d = gh_api(f"repos/{repo}/actions/artifacts?per_page=100&page={page}")
            arts += d["artifacts"]
            if len(d["artifacts"]) < 100:
                break
            page += 1
        for art in arts:
            name = art["name"]
            if art["expired"] or not name.startswith(ARTIFACT_PREFIXES) or name.endswith(SKIP_SUFFIXES):
                continue
            if art["id"] in seen:
                continue
            todo.append((art["expires_at"], repo, art))
    # What GitHub deletes soonest goes first, across all repos, so a limit never starves a repo.
    todo.sort(key=lambda x: (x[0], x[1], x[2]["id"]))
    for _, repo, art in todo:
        if a.limit and n >= a.limit:
            break
        name, run = art["name"], (art.get("workflow_run") or {}).get("id")
        try:
            z = zipfile.ZipFile(io.BytesIO(gh_api(f"repos/{repo}/actions/artifacts/{art['id']}/zip", raw=True)))
        except Exception as e:
            print(f"{repo} artifact {art['id']}: download failed ({type(e).__name__})")
            continue
        jsons = [i for i in z.namelist() if i.endswith(".json")]
        ages = [i for i in z.namelist() if i.endswith(".json.age")]
        if jsons:
            body = z.read(jsons[0])
        elif ages:
            # Public repos upload the execution file encrypted to the lab's age key (claude.yml).
            if not a.age_identity:
                print(f"{repo} artifact {art['id']}: encrypted, and no --age-identity; skipped")
                continue
            r = subprocess.run([os.environ.get("AGE_BIN", "age"), "-d", "-i", a.age_identity],
                               input=z.read(ages[0]), capture_output=True)
            if r.returncode:
                print(f"{repo} artifact {art['id']}: could not decrypt; skipped")
                continue
            body = r.stdout
        else:
            continue
        stem = f"{repo.replace('/', '__')}__{run}__{art['id']}"
        (out / f"{stem}.json").write_bytes(body)
        info = {}
        try:
            info = gh_api(f"repos/{repo}/actions/runs/{run}")
        except Exception:
            pass
        m = {"file": f"{stem}.jsonl", "repo": repo, "run_id": run, "artifact_id": art["id"],
             "artifact": name, "workflow": info.get("name"), "event": info.get("event"),
             "run_url": info.get("html_url") or f"https://github.com/{repo}/actions/runs/{run}",
             "started_at": info.get("run_started_at") or art["created_at"]}
        if a.reduced:
            # Reduce at once and drop the raw file, so any number of transcripts fits on the runner.
            m = _reduce_to(out / f"{stem}.json", m, pathlib.Path(a.reduced))
            (out / f"{stem}.json").unlink()
            if m is None:
                continue
        meta.append(m)
        n += 1
    if a.reduced:
        _write_reduced_meta(meta, pathlib.Path(a.reduced))
    else:
        (out / "collected.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"collected {n} of {len(todo)} new transcripts from {len(repos)} public repos")
    if a.github_output:
        with open(a.github_output, "a") as fh:
            fh.write(f"count={n}\n")
            # Review jobs to run: one per 20 transcripts, at most 4, each on its own Claude seat.
            fh.write(f"shards={json.dumps(list(range(1, min(4, max(1, math.ceil(n / 20))) + 1)))}\n")


# --------------------------------------------------------------------------- reduce

def _cap(s: str, n: int = TEXT_CAP) -> str:
    return s if len(s) <= n else s[:n] + f"\n[... {len(s) - n} more characters not archived ...]"


def _result_text(c) -> str:
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        parts = []
        for b in c:
            if isinstance(b, dict) and b.get("type") == "text":
                parts.append(b.get("text", ""))
            elif isinstance(b, dict) and b.get("type") == "image":
                parts.append("[image not archived]")
        return "\n".join(parts)
    return json.dumps(c)


def _clip_result(s: str) -> str:
    if len(s) <= HEAD + TAIL + 200:
        return s
    return s[:HEAD] + f"\n[... {len(s) - HEAD - TAIL} characters of tool output not archived ...]\n" + s[-TAIL:]


def reduce_one(src: pathlib.Path) -> tuple[list[dict], dict]:
    msgs = json.loads(src.read_text(encoding="utf-8"))
    ev, stats = [], {"tool_calls": 0, "turns": 0}
    for m in msgs:
        t = m.get("type")
        if t == "system" and m.get("subtype") == "init":
            ev.append({"kind": "session", "model": m.get("model"), "claude_code_version": m.get("claude_code_version"),
                       "tools": len(m.get("tools") or []), "permission_mode": m.get("permissionMode")})
        elif t in ("assistant", "user"):
            content = (m.get("message") or {}).get("content")
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            for b in content or []:
                bt = b.get("type")
                if bt == "text" and b.get("text", "").strip():
                    ev.append({"kind": "prompt" if t == "user" else "reply", "text": _cap(b["text"])})
                elif bt == "thinking" and b.get("thinking", "").strip():
                    ev.append({"kind": "thinking", "text": _cap(b["thinking"])})
                elif bt == "tool_use":
                    stats["tool_calls"] += 1
                    ev.append({"kind": "tool_call", "id": b.get("id"), "tool": b.get("name"),
                               "input": _cap(json.dumps(b.get("input"), ensure_ascii=False))})
                elif bt == "tool_result":
                    ev.append({"kind": "tool_result", "id": b.get("tool_use_id"), "error": bool(b.get("is_error")),
                               "output": _clip_result(_result_text(b.get("content")))})
            if t == "assistant":
                stats["turns"] += 1
        elif t == "result":
            ev.append({"kind": "result", "subtype": m.get("subtype"), "num_turns": m.get("num_turns"),
                       "duration_ms": m.get("duration_ms"), "is_error": m.get("is_error")})
    return ev, stats


def _reduce_to(src: pathlib.Path, m: dict, out: pathlib.Path) -> dict | None:
    """Write src's reduced transcript to out; return its metadata, or None if it can't be parsed."""
    out.mkdir(parents=True, exist_ok=True)
    try:
        ev, stats = reduce_one(src)
    except Exception as e:
        print(f"{m['file']}: could not parse ({type(e).__name__}); skipped")
        return None
    with (out / m["file"]).open("w", encoding="utf-8") as fh:
        for e in ev:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    m.update(stats, raw_bytes=src.stat().st_size, archived_bytes=(out / m["file"]).stat().st_size)
    return m


def cmd_reduce(a) -> None:
    raw, out = pathlib.Path(a.raw), pathlib.Path(a.out)
    meta = json.loads((raw / "collected.json").read_text())
    kept = [_reduce_to(raw / m["file"].replace(".jsonl", ".json"), m, out) for m in meta]
    _write_reduced_meta([m for m in kept if m], out)


def _write_reduced_meta(kept: list, out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "meta.json").write_text(json.dumps(kept, indent=2), encoding="utf-8")
    tot_raw = sum(m["raw_bytes"] for m in kept)
    tot = sum(m["archived_bytes"] for m in kept)
    print(f"reduced {len(kept)} transcripts: {tot_raw / 1e6:.1f} MB -> {tot / 1e6:.1f} MB")


# --------------------------------------------------------------------------- scan / redact

PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(-----END [A-Z ]*PRIVATE KEY-----|$)")),
    # An OpenSSH key body without its BEGIN line (e.g. an env listing that split the lines):
    # it starts with base64 of "openssh-key-v1".
    ("private key", re.compile(r"b3BlbnNzaC1rZXktdjE[A-Za-z0-9+/=]*")),
    ("connection string credentials", re.compile(r"(://)([^/\s:@\"'\\]+:[^/\s@\"'\\]+)(?=@)")),
    ("token", re.compile(
        r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,}|sk-ant-[A-Za-z0-9_-]{30,}|"
        r"sk-(?:proj-)?[A-Za-z0-9_-]{40,}|[sr]k_live_[A-Za-z0-9]{20,}|A(?:KIA|SIA)[0-9A-Z]{16}|"
        r"xox[abprs]-[A-Za-z0-9-]{20,}|xapp-[A-Za-z0-9-]{20,}|hf_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_-]{20,}|"
        r"AIza[0-9A-Za-z_-]{35}|ya29\.[0-9A-Za-z_-]{20,}|npm_[A-Za-z0-9]{36}|pypi-[A-Za-z0-9_-]{50,}|"
        r"dop_v1_[a-f0-9]{64}|"
        # Added 2026-12-06 from the Edison review (Meli et al. NDSS 2019; gitleaks rules):
        r"(?:sk|pk|rk)_(?:test|live)_[0-9A-Za-z]{10,99}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|"
        r"SK[0-9a-fA-F]{32}|key-[0-9a-zA-Z]{32}|1//0[A-Za-z0-9_-]{30,}|"
        r"glsa_[A-Za-z0-9_]{32,}|shp(?:at|ca|pa|ss)_[a-fA-F0-9]{32}|lin_api_[A-Za-z0-9]{40}|"
        r"AccountKey=[A-Za-z0-9+/=]{40,}|"
        # Google OAuth client secrets (the YouTube upload client) and Tailscale keys.
        r"GOCSPX-[A-Za-z0-9_-]{20,}|tskey-[a-z]+-[A-Za-z0-9]+-[A-Za-z0-9]+|tskey-[A-Za-z0-9-]{20,})")),
    # Webhook URLs carry their own secret.
    ("webhook URL", re.compile(
        r"https://(?:discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+|hooks\.slack\.com/(?:services|workflows|triggers)/"
        r"[A-Za-z0-9/_-]+|[a-z0-9-]+\.webhook\.office\.com/[^\s\"'<>)\]]+|outlook\.office\.com/webhook/[^\s\"'<>)\]]+)")),
    ("bot token", re.compile(r"(?<![\w:])\d{8,10}:AA[A-Za-z0-9_-]{30,40}\b")),
    # Signed URLs grant access through their query string.
    ("signed URL", re.compile(
        r"https://[^\s\"'<>]*[?&](?:X-Amz-Signature|X-Goog-Signature|Signature|sig)=[^\s\"'<>&]+[^\s\"'<>]*")),
    ("database URL", re.compile(r"(?i)\bjdbc:[a-z0-9]+://[^\s\"'<>]+[?;&](?:password|pwd)=[^\s\"'<>;&]+")),
    ("age secret key", re.compile(r"AGE-SECRET-KEY-1[0-9A-Z]{50,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("bearer token", re.compile(r"(?i)(bearer )([A-Za-z0-9._~+/=-]{16,})")),
    ("credential assignment", re.compile(
        r"(?i)((?:password|passwd|pwd|secret|token|api[_-]?key|apikey|access[_-]?code|client[_-]?secret|"
        r"private[_-]?key|auth)[\"']?\s?[:=]\s?[\"']?)"
        r"(?!\*\*\*|<|\$|os\.environ|process\.env|\[REDACTED)"
        r"((?=[^\s\"',;)}\\]*\d)(?=[^\s\"',;)}\\]*[A-Za-z])[^\s\"',;)}\\]{8,})")),
    # Hex secrets: commit SHAs and digests are everywhere, so only next to a credential word.
    ("credential (hex)", re.compile(
        r"(?i)((?:secret|token|api[_-]?key|apikey|password|passwd|auth|access[_-]?key|private[_-]?key)"
        r"[\w\"' ]{0,20}?[:=]\s*[\"']?)([0-9a-f]{32,128})\b")),
    ("share link", re.compile(
        r"https://[a-z0-9-]+\.sharepoint\.com/:[a-z]:/[^\s\"'<>)\]]+|https://1drv\.ms/[^\s\"'<>)\]]+|"
        r"https://(?:docs|drive)\.google\.com/(?:document|spreadsheets|presentation|file|forms|drive/folders)/(?:u/\d/)?(?:d/)?"
        r"[A-Za-z0-9_-]{20,}[^\s\"'<>)\]]*|https://drive\.google\.com/(?:open|uc)\?[^\s\"'<>)\]]*id=[A-Za-z0-9_-]{20,}[^\s\"'<>)\]]*|"
        r"https://(?:chatgpt\.com|chat\.openai\.com)/share/[A-Za-z0-9-]{20,}|https://claude\.ai/share/[A-Za-z0-9-]{20,}|"
        r"https://[a-z0-9-]+\.(?:app\.)?box\.com/s/[a-z0-9]{20,}|https://(?:www\.)?dropbox\.com/(?:s|scl/fi|scl/fo)/[^\s\"'<>)\]]+|"
        r"https://forms\.(?:office|cloud\.microsoft)\.com?/[^\s\"'<>)\]]*")),
    ("tailnet name", re.compile(r"\b(?:[a-z0-9-]+\.)?tail[0-9a-f]{4,}\.ts\.net\b")),
    ("e-mail address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("IP address", re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b")),
    ("phone number", re.compile(r"(?<![\w.-])(?:\+1[ .-]?)?(?:\([2-9]\d{2}\) ?|[2-9]\d{2}[-.])\d{3}[-.]\d{4}(?![\w.-])")),
    # International numbers written with a leading +country code.
    ("phone number", re.compile(r"(?<![\w+])\+(?:[2-9]\d{0,2})[ .-]?\(?\d{1,4}\)?(?:[ .-]?\d{2,4}){2,4}(?![\w.-])")),
]
# Documentation placeholders and published test values (Edison review; Basak et al. 2023).
PLACEHOLDERS = re.compile(r"(?i)(EXAMPLE|AKIAIOSFODNN7|wJalrXUtnFEMI|sk_(?:test|live)_1{6,}|x{8,}|0{16,}|<[^>]+>|your[_-]?(?:token|key|secret))")
EMAIL_ALLOW = re.compile(r"(?i)(noreply@anthropic\.com|@users\.noreply\.github\.com|^git@github\.com|@example\.(com|org)"
                         r"|^noreply@github\.com|^actions@github\.com|^\d+\+[\w-]+\[bot\]@)")
IP_ALLOW = re.compile(r"^(0\.0\.0\.0|127\.0\.0\.1|255\.255\.255\.\d+|1\.1\.1\.1|8\.8\.8\.8|\d\.\d\.\d+\.\d+)$")
HIGH_ENTROPY = re.compile(r"(?<![A-Za-z0-9+/_=-])[A-Za-z0-9+/_=-]{32,}(?![A-Za-z0-9+/_=-])")


def _entropy(s: str) -> float:
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in (s.count(ch) for ch in set(s)))


def _is_secretish(tok: str) -> bool:
    if re.fullmatch(r"[0-9a-f]+", tok) or re.fullmatch(r"[0-9A-F]+", tok):
        return False                               # git SHAs, sha256 digests
    if re.fullmatch(r"[A-Za-z]+(?:[-_][A-Za-z0-9]+)*", tok):
        return False                               # words-with-dashes
    if "/" in tok and "+" not in tok:
        # Paths and URLs have word-like segments (with . _ - and short runs); base64 (e.g. the
        # body lines of a private key) has long mixed-case segments and no punctuation but + / =.
        segs = [s for s in tok.split("/") if s]
        if any(c in tok for c in "._-") or all(len(s) <= 24 for s in segs):
            return False
    tok = re.sub(r"^[A-Za-z_]+=", "", tok)          # NAME=value: judge the value
    classes = sum(bool(re.search(p, tok)) for p in (r"[a-z]", r"[A-Z]", r"\d"))
    return len(tok) >= 24 and classes >= 3 and len(re.findall(r"\d", tok)) >= 3 and _entropy(tok) >= 4.3


def redact_text(s: str, counts: dict) -> str:
    for kind, rx in PATTERNS:
        def sub(m, kind=kind):
            v = m.group(0)
            if kind == "e-mail address" and EMAIL_ALLOW.search(v):
                return v
            if kind == "IP address" and IP_ALLOW.match(v):
                return v
            if kind in ("token", "credential assignment", "credential (hex)") and PLACEHOLDERS.search(m.group(m.re.groups or 0)):
                return v
            counts[kind] = counts.get(kind, 0) + 1
            if m.re.groups == 2:          # (prefix)(value): keep the prefix, replace the value
                return m.group(1) + f"[REDACTED {kind}]"
            return f"[REDACTED {kind}]"
        s = rx.sub(sub, s)

    def ent(m):
        v = m.group(0)
        if _is_secretish(v):
            counts["high-entropy string"] = counts.get("high-entropy string", 0) + 1
            return "[REDACTED high-entropy string]"
        # Base64-wrapped secrets: decode long base64 runs and look for a known token inside.
        if len(v) >= 40 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", v):
            try:
                dec = base64.b64decode(v + "=" * (-len(v) % 4), validate=True).decode("utf-8")
            except Exception:
                dec = ""
            if dec and any(rx.search(dec) for k, rx in PATTERNS if k in ("token", "private key", "connection string credentials")):
                counts["base64-wrapped secret"] = counts.get("base64-wrapped secret", 0) + 1
                return "[REDACTED base64-wrapped secret]"
        return v
    return HIGH_ENTROPY.sub(ent, s)


def _scan_file(p: pathlib.Path) -> tuple[dict, list]:
    counts, contexts, lines = {}, [], []
    # Split on newlines only: str.splitlines() also breaks on U+2028, U+0085 and other
    # separators that json.dumps(ensure_ascii=False) leaves inside strings.
    for i, line in enumerate(p.read_text(encoding="utf-8").split("\n")):
        if not line.strip():
            continue
        e = json.loads(line)
        for k in ("text", "input", "output"):
            if isinstance(e.get(k), str):
                before = dict(counts)
                new = redact_text(e[k], counts)
                if new != e[k]:
                    for kind in counts:
                        if counts[kind] != before.get(kind, 0):
                            j = new.find(f"[REDACTED {kind}]")
                            contexts.append({"line": i + 1, "field": k, "kind": kind,
                                             "context": new[max(0, j - 120): j + 160]})
                    e[k] = new
        lines.append(json.dumps(e, ensure_ascii=False))
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return counts, contexts


def _is_jsonl(t: str) -> bool:
    try:
        for line in t.split("\n"):
            if line.strip():
                json.loads(line)
        return True
    except ValueError:
        return False


def _redact_decoded(t: str, sec: str, mark: str):
    """Redact a gitleaks secret whose ends cut through a JSON escape (it stops at the backslash of a
    \\n, say), by replacing it inside the decoded strings. Returns None if it can't be found there."""
    try:
        dec = json.loads(f'"{sec.rstrip(chr(92))}"')
    except ValueError:
        return None
    if len(dec) < 6:
        return None
    hit = False

    def walk(v):
        nonlocal hit
        if isinstance(v, str):
            hit |= dec in v
            return v.replace(dec, mark)
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {walk(k): walk(x) for k, x in v.items()}
        return v

    enc = json.dumps(dec, ensure_ascii=False)[1:-1]
    lines = [json.dumps(walk(json.loads(x)), ensure_ascii=False) if enc in x or dec in x else x
             for x in t.split("\n")]
    new = "\n".join(lines)
    return new if hit and enc not in new and dec not in new else None


def _apply_gitleaks(d: pathlib.Path, report_path: str) -> dict:
    """Redact every secret a gitleaks report found (gitleaks' ~220 maintained service rules).

    gitleaks scans the raw JSONL, so a reported secret is in its JSON-escaped form; the decoded form
    is replaced too. Returns {file: {"gitleaks:<rule>": n}}. The report itself holds the secrets and
    must stay on the runner.
    """
    out = {}
    try:
        findings = json.loads(pathlib.Path(report_path).read_text(encoding="utf-8")) or []
    except Exception as e:
        die(f"could not read the gitleaks report ({type(e).__name__})")
    by_file = {}
    for f in findings:
        sec = f.get("Secret") or f.get("Match") or ""
        if len(sec) >= 6:
            by_file.setdefault(pathlib.Path(f.get("File", "")).name, []).append((f.get("RuleID", "rule"), sec))
    for name, items in by_file.items():
        p = d / name
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        counts = {}
        for rule, sec in sorted(items, key=lambda x: -len(x[1])):
            forms = {sec, json.dumps(sec, ensure_ascii=False)[1:-1]}
            mark, new = f"[REDACTED gitleaks {rule}]", t
            for s in forms:
                if s:
                    new = new.replace(s, mark)
            hit = new != t
            if hit and not _is_jsonl(new):
                new = _redact_decoded(t, sec, mark) or new   # still broken: held back below
            t = new
            if hit:
                counts[f"gitleaks:{rule}"] = counts.get(f"gitleaks:{rule}", 0) + 1
        # A replacement must leave every line valid JSON; otherwise hold the transcript back.
        if _is_jsonl(t):
            p.write_text(t, encoding="utf-8")
        else:
            p.unlink()
            print(f"{name}: a gitleaks redaction broke the JSON; holding that transcript back")
            counts["held (gitleaks)"] = 1
        if counts:
            out[name] = counts
    return out


def cmd_scan(a) -> None:
    d = pathlib.Path(a.dir)
    report, total = {}, 0
    gl = _apply_gitleaks(d, a.gitleaks_report) if a.gitleaks_report else {}
    held = [n for n, c in gl.items() if "held (gitleaks)" in c]
    if held and (d / "meta.json").exists():
        meta = json.loads((d / "meta.json").read_text())
        (d / "meta.json").write_text(json.dumps([m for m in meta if m["file"] not in held], indent=2))
    for name, c in gl.items():
        report.setdefault(name, {"counts": {}, "contexts": []})["counts"].update(c)
        total += sum(c.values())
    for p in sorted(d.glob("*.jsonl")):
        counts, ctx = _scan_file(p)
        if counts:
            r = report.setdefault(p.name, {"counts": {}, "contexts": []})
            for k, v in counts.items():
                r["counts"][k] = r["counts"].get(k, 0) + v
            r["contexts"] = ctx[:60]
            total += sum(counts.values())
    pathlib.Path(a.findings).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"redacted {total} item(s) in {len(report)} of {len(list(d.glob('*.jsonl')))} transcripts")


def cmd_shard(a) -> None:
    """Keep only this review job's share of the transcripts (every --of-th one, in collection order)."""
    d = pathlib.Path(a.dir)
    meta = json.loads((d / "meta.json").read_text())
    mine = meta[a.shard - 1::a.of]
    names = {m["file"] for m in mine}
    for p in d.glob("*.jsonl"):
        if p.name not in names:
            p.unlink()
    (d / "meta.json").write_text(json.dumps(mine, indent=2), encoding="utf-8")
    print(f"review job {a.shard} of {a.of}: {len(mine)} of {len(meta)} transcripts")


def cmd_merge(a) -> None:
    """Join the review jobs' approved folders (--src/*/) into --out. A job with no "publish" verdict adds nothing."""
    out = pathlib.Path(a.out)
    (out / "red").mkdir(parents=True, exist_ok=True)
    meta, summaries, ok = [], [], 0
    for s in sorted(p for p in pathlib.Path(a.src).iterdir() if p.is_dir()):
        try:
            v = json.loads((s / "verdict.json").read_text(encoding="utf-8"))
            part = json.loads((s / "red" / "meta.json").read_text(encoding="utf-8"))
        except Exception as e:
            print(f"{s.name}: no usable result ({type(e).__name__}); left out")
            continue
        if v.get("publish") is not True:
            print(f"{s.name}: not approved; left out")
            continue
        for m in part:
            shutil.copy2(s / "red" / m["file"], out / "red" / m["file"])
        meta += part
        ok += 1
        summaries.append(f"{s.name}: {str(v.get('summary', ''))[:1500]}")
        if (s / "prev-index.json").exists():
            shutil.copy2(s / "prev-index.json", out / "prev-index.json")
        print(f"{s.name}: {len(part)} transcripts")
    (out / "red" / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (out / "verdict.json").write_text(json.dumps({"publish": ok > 0, "summary": " ".join(summaries)}, indent=2),
                                      encoding="utf-8")


def cmd_apply(a) -> None:
    d = pathlib.Path(a.dir)
    edits = json.loads(pathlib.Path(a.edits).read_text()) if a.edits and pathlib.Path(a.edits).exists() else []
    holds = json.loads(pathlib.Path(a.holds).read_text()) if a.holds and pathlib.Path(a.holds).exists() else []
    held = {pathlib.Path(h["file"]).name for h in holds if isinstance(h, dict) and h.get("file")}
    for name in held:
        p = d / pathlib.Path(name).name
        if p.exists():
            p.unlink()
    applied = missed = covered = on_held = 0

    def hold(name, why):
        (d / name).unlink(missing_ok=True)
        held.add(name)
        print(f"{why} {name}; holding that transcript back")

    known = {p.name for p in d.glob("*.jsonl")} | held
    edits = [e for e in (edits if isinstance(edits, list) else [])
             if isinstance(e, dict) and isinstance(e.get("find"), str) and len(e["find"]) >= 4]
    # Longest first, so a string inside a longer one is redacted with it. Its own edit then finds
    # nothing, which is not a miss: `done` holds the strings already replaced in each file.
    edits.sort(key=lambda e: -len(e["find"]))
    done = {}
    for e in edits:
        named = bool(e.get("file")) and e["file"] != "*"
        if named and pathlib.Path(e["file"]).name in held:
            on_held += 1   # that transcript isn't being published anyway
            continue
        if named and pathlib.Path(e["file"]).name not in known:
            named = False   # a mistyped file name: look for the string everywhere instead
        targets = [d / pathlib.Path(e["file"]).name] if named else sorted(d.glob("*.jsonl"))
        reason = re.sub(r"[^\w .,'-]", "", str(e.get("reason") or "review"))[:60]
        find = e["find"]
        # The reviewer reads the raw JSONL, so it may copy a string decoded ("a\nb") or as it
        # appears in the file, JSON-escaped ('a\\nb'). Try both forms against the raw text.
        needles = {json.dumps(find, ensure_ascii=False)[1:-1], find}
        try:
            needles.add(json.dumps(json.loads(f'"{find}"'), ensure_ascii=False)[1:-1])
        except ValueError:
            pass
        hit = False
        for p in targets:
            if not p.exists():
                continue
            t = p.read_text(encoding="utf-8")
            new = t
            used = []
            for n in sorted(needles, key=len, reverse=True):
                if n and n in new:
                    new = new.replace(n, f"[REDACTED by review: {reason}]")
                    used.append(n)
            if new != t:
                try:   # a replacement must leave every line valid JSON
                    for line in new.split("\n"):
                        if line.strip():
                            json.loads(line)
                    p.write_text(new, encoding="utf-8")
                    hit = True
                    done.setdefault(p.name, []).extend(used)
                except ValueError:
                    hold(p.name, "a review edit broke the JSON in")
        if not hit and any(n and n in o for n in needles for t in targets for o in done.get(t.name, [])):
            covered += 1
            hit = True
        if not hit:
            # An edit the code can't apply means a string the review wanted gone may still be there:
            # hold back the transcript it names, or, if it names none, all those its reviewer read.
            where = [t.name for t in targets] if named else (e.get("batch") or [t.name for t in targets])
            for name in where:
                if name not in held:
                    hold(name, "review edit not found in")
        applied += hit
        missed += not hit
    # The final scan must find nothing new: everything it would catch is already replaced.
    leftovers = {}
    for p in sorted(d.glob("*.jsonl")):
        counts, _ = _scan_file(p)
        if counts:
            leftovers[p.name] = counts
    if a.edits:
        # In the review job, hold back just those transcripts; one must not cost the others their week.
        # In the publish job (no edits), anything found here still stops the run.
        for name, counts in leftovers.items():
            (d / name).unlink()
            held.add(name)
            print(f"the final scan still found {counts} in {name}; holding that transcript back")
        leftovers = {}
    meta = json.loads((d / "meta.json").read_text())
    meta = [m for m in meta if m["file"] not in held]
    (d / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"held back {len(held)} transcript(s); applied {applied - covered} review edit(s), "
          f"{covered} already covered by a longer one, {missed} not found, "
          f"{on_held} for transcripts already held back")
    if leftovers:
        die(f"the final scan still redacted items in {len(leftovers)} file(s): {leftovers}")


# --------------------------------------------------------------------------- bundle / Zenodo

def cmd_bundle(a) -> None:
    d, out = pathlib.Path(a.dir), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((d / "meta.json").read_text())
    if not meta:
        # Every new transcript was held back by the review (or none were new): nothing to publish.
        print("nothing to bundle: no transcripts left after the review's holds; no new version this run")
        return
    stamp = a.label or dt.date.today().isoformat()
    prev = json.loads(pathlib.Path(a.index).read_text()) if a.index and pathlib.Path(a.index).exists() else {"transcripts": []}
    # A second run on the same day gets its own archive name: the upload replaces same-name files.
    taken = {t.get("bundle") for t in prev["transcripts"]}
    base, k = stamp, 2
    while f"transcripts-{stamp}.tar.gz" in taken:
        stamp, k = f"{base}.{k}", k + 1
    bundle = out / f"transcripts-{stamp}.tar.gz"
    with tarfile.open(bundle, "w:gz") as tf:
        for m in meta:
            tf.add(d / m["file"], arcname=f"transcripts-{stamp}/{m['file']}")
    for m in meta:
        m["bundle"] = bundle.name
    index = {"title": TITLE, "updated": dt.date.today().isoformat(),
             "transcripts": prev["transcripts"] + meta}
    (out / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    h = hashlib.sha256(bundle.read_bytes()).hexdigest()
    print(f"bundled {len(meta)} transcripts into {bundle.name} ({bundle.stat().st_size / 1e6:.1f} MB, sha256 {h[:12]}...)")


def zenodo():
    import requests
    base = os.environ.get("ZENODO_BASE_URL", "").rstrip("/")
    token = os.environ.get("ZENODO_TOKEN", "")
    if not base.endswith("/api") or not token:
        die("ZENODO_BASE_URL (ending in /api) and ZENODO_TOKEN must be set")
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {token}"

    def call(method, url, ok=(200, 201, 202, 204), **kw):
        r = s.request(method, url if url.startswith("http") else base + url, timeout=900, **kw)
        if r.status_code not in ok:
            die(f"Zenodo {method} {url.split('?')[0].replace(base, '')} -> {r.status_code}: {r.text[:300]}")
        return r
    return base, call


def _mine(call):
    # all_versions: without it the listing shows one entry per record, and an unpublished draft
    # left by a held-back run hides the published version behind it.
    r = call("GET", "/deposit/depositions", params={"q": f'title:"{TITLE}"', "size": 100, "sort": "mostrecent",
                                                    "all_versions": "true"})
    return [d for d in r.json() if d.get("title") == TITLE]


def latest_deposition(call):
    mine = [d for d in _mine(call) if d.get("submitted")]
    if not mine:
        return None
    concepts = {d.get("conceptrecid") for d in mine}
    if len(concepts) > 1:
        print(f"note: {len(concepts)} records titled {TITLE!r}; continuing the newest")
    return max(mine, key=lambda d: d["id"])


def open_draft(call, concept):
    """An unpublished draft of this record, e.g. one left by a run whose review held it back."""
    for d in _mine(call):
        if not d.get("submitted") and (concept is None or d.get("conceptrecid") == concept):
            return d
    return None


def cmd_fetch(a) -> None:
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    _, call = zenodo()
    dep = latest_deposition(call)
    if dep is None:
        print("no published version yet; this will be the first")
        return
    for f in call("GET", f"/deposit/depositions/{dep['id']}/files").json():
        if f["filename"] == "index.json":
            (out / "index.json").write_bytes(call("GET", f["links"]["download"]).content)
    print(f"fetched index.json of version {dep.get('metadata', {}).get('version')} (DOI {dep.get('doi')})")


def request_communities(call, record_id, slugs) -> None:
    """Ask each community to include the published record (one request covers all its versions).

    Runs after publishing, through the records API, so it can only warn: a missing community (the
    sandbox has none of ours), an existing membership or a pending request never undoes a publish.
    The uploading account is a curator of its community, so it then accepts its own request; where
    it isn't (403), the request waits for the community owner in the community's Requests tab.
    """
    for slug in slugs:
        r = call("POST", f"/records/{record_id}/communities", json={"communities": [{"id": slug}]},
                 ok=(200, 201, 400, 403, 404, 409, 422))
        body = r.text[:200].replace("\n", " ")
        if r.status_code not in (200, 201):
            print(f"community {slug}: not requested (HTTP {r.status_code}: {body})")
            continue
        out = r.json() or {}
        errs = out.get("errors") or []
        if errs:
            print(f"community {slug}: not requested ({str(errs)[:160]})")
            continue
        for p in out.get("processed") or []:
            req = p.get("request") or {}
            rid = p.get("request_id") or req.get("id")
            if not rid or req.get("status", "submitted") != "submitted":
                print(f"community {slug}: requested ({req.get('status') or 'no request id'})")
                continue
            a = call("POST", f"/requests/{rid}/actions/accept", json={}, ok=(200, 201, 400, 403, 404, 409))
            print(f"community {slug}: " + ("requested and accepted" if a.status_code in (200, 201) else
                                           f"requested; waiting for the owner (accept: HTTP {a.status_code})"))


DESCRIPTION = """<p>Transcripts of Claude Code sessions run by the {whose}, from the GitHub Actions
<code>@claude</code> workflows in its public repositories ({sources}).
Each transcript is one session: the request that started it, Claude's replies and reasoning, every tool call
(shell commands, file reads and edits, web requests) and the first {head:,} and last {tail:,} characters of each
tool result. Longer tool output is cut, images are not included, and the full, unredacted logs are not part of this record.</p>
<p><strong>Redaction.</strong> Credentials, tokens, keys, e-mail addresses, IP addresses, phone numbers, private
network names and share links are replaced by pattern with <code>[REDACTED kind]</code>. A Claude review then reads the
redacted text for anything the patterns missed (personal details, content from private sources), adds redactions
(<code>[REDACTED by review: reason]</code>) and holds back whole transcripts it is unsure about. If you find something that
should not be here, contact us and the version will be corrected.</p>
<h3>Files</h3>
<ul><li><code>transcripts-DATE.tar.gz</code>: one archive per weekly version. Inside, one JSON Lines file per session,
named <code>owner__repo__run-id__artifact-id.jsonl</code>; each line is an event with <code>kind</code> session, prompt, reply,
thinking, tool_call, tool_result or result.</li>
<li><code>index.json</code>: every transcript in the record, with its repository, workflow run link, start time,
number of turns and tool calls, and which archive it is in.</li></ul>
<p>Every version carries all earlier archives, so the newest version is complete. Made by
<a href="{github}">this workflow</a>.</p>"""


def cmd_publish(a) -> None:
    out = pathlib.Path(a.bundle_dir)
    bundles = sorted(out.glob("transcripts-*.tar.gz"))
    if not bundles:
        print("Nothing to publish this run: the review held back every new transcript.")
        return
    bundle = bundles[-1]
    index = json.loads((out / "index.json").read_text())
    _, call = zenodo()
    today = dt.date.today().isoformat()
    dep = latest_deposition(call)
    draft = open_draft(call, dep.get("conceptrecid") if dep else None)
    if draft is not None:
        print(f"reusing the unpublished draft {draft['id']} left by an earlier run")
    elif dep is None:
        draft = call("POST", "/deposit/depositions", json={}).json()
    else:
        nv = call("POST", f"/deposit/depositions/{dep['id']}/actions/newversion").json()
        draft = call("GET", nv["links"]["latest_draft"]).json()
    # Keep exactly the published version's archives. A reused draft can hold an archive from a run
    # whose review held it back; that one must not ride along into this version.
    keep = set()
    if dep is not None:
        keep = {f["filename"] for f in call("GET", f"/deposit/depositions/{dep['id']}/files").json()}
    keep -= {"index.json", bundle.name}
    for f in call("GET", f"/deposit/depositions/{draft['id']}/files").json():
        if f["filename"] not in keep:
            call("DELETE", f"/deposit/depositions/{draft['id']}/files/{f['id']}")
    bucket = draft["links"]["bucket"]
    for p in (bundle, out / "index.json"):
        with open(p, "rb") as fh:
            call("PUT", f"{bucket}/{p.name}", data=fh)
    n = len(index["transcripts"])
    meta = {"metadata": {
        "title": TITLE, "upload_type": "dataset",
        "description": DESCRIPTION.format(head=HEAD, tail=TAIL, github=GITHUB, whose=WHOSE,
                                          sources=", ".join(sorted({t["repo"] for t in index["transcripts"]})))
        + (f"<p>{FUNDING_HTML}</p>" if FUNDING_HTML else "")
        + f"<p>This version: {n} transcripts in total, the newest in <code>{bundle.name}</code>.</p>",
        "creators": [{"name": CREATOR}],
        "access_right": "open", "license": "cc-by-4.0", "version": bundle.name[len("transcripts-"):-len(".tar.gz")],
        "publication_date": today,
        "keywords": ["Claude Code", "AI agents", "laboratory automation", "self-driving laboratory", "transcripts"],
    }}
    call("PUT", f"/deposit/depositions/{draft['id']}", json=meta)
    if a.publish:
        pub = call("POST", f"/deposit/depositions/{draft['id']}/actions/publish").json()
        print(f"published: DOI {pub.get('doi')} (concept {pub.get('conceptdoi')}) "
              f"{pub.get('links', {}).get('record_html') or pub.get('links', {}).get('html')}")
        request_communities(call, pub.get("record_id") or pub["id"], COMMUNITIES)
    else:
        print(f"left an UNPUBLISHED draft: {draft['links'].get('html')}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("fetch"); p.add_argument("--out", required=True); p.set_defaults(f=cmd_fetch)
    p = sp.add_parser("collect"); p.add_argument("--out", required=True); p.add_argument("--index")
    p.add_argument("--sources", help=f"space-separated owners and/or owner/repo (default {DEFAULT_SOURCES!r})")
    p.add_argument("--github-output")
    p.add_argument("--age-identity", help="age identity file, to decrypt artifacts that public repos upload encrypted")
    p.add_argument("--reduced", help="also reduce each transcript into this folder as it arrives, keeping no raw copy")
    p.add_argument("--limit", type=int, default=0); p.set_defaults(f=cmd_collect)
    p = sp.add_parser("reduce"); p.add_argument("--raw", required=True); p.add_argument("--out", required=True)
    p.set_defaults(f=cmd_reduce)
    p = sp.add_parser("scan"); p.add_argument("--dir", required=True); p.add_argument("--findings", required=True)
    p.add_argument("--gitleaks-report", help="gitleaks JSON report of --dir; its secrets are redacted first")
    p.set_defaults(f=cmd_scan)
    p = sp.add_parser("apply"); p.add_argument("--dir", required=True); p.add_argument("--edits")
    p.add_argument("--holds"); p.set_defaults(f=cmd_apply)
    p = sp.add_parser("shard"); p.add_argument("--dir", required=True); p.add_argument("--shard", type=int, required=True)
    p.add_argument("--of", type=int, required=True); p.set_defaults(f=cmd_shard)
    p = sp.add_parser("merge"); p.add_argument("--src", required=True); p.add_argument("--out", required=True)
    p.set_defaults(f=cmd_merge)
    p = sp.add_parser("bundle"); p.add_argument("--dir", required=True); p.add_argument("--out", required=True)
    p.add_argument("--index"); p.add_argument("--label"); p.set_defaults(f=cmd_bundle)
    p = sp.add_parser("publish"); p.add_argument("--bundle-dir", required=True)
    p.add_argument("--publish", action="store_true"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
