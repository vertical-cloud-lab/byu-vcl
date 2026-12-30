#!/usr/bin/env python3
"""Build the ESI file "History of the AI prompts and posted outputs" for the BO Hackathon paper.

Reads the public records (see sessions.py) and writes, in this folder:

  build/ai-history.html               the document the PDF is printed from
  ESI_AI_History_Outputs.html         companion file: every prompt and posted output in full
  ESI_AI_History_Outputs.jsonl        the same, one JSON object per session
  data/sessions.csv                   the session table as data
  data/prompts.jsonl                  the exact prompt text of every session (for the checks)
  data/counts.json                    the counts quoted in the summary
  figures/*.svg                       the figures

Usage, from the repository root (the byu-vcl conversation record, version 2026-12-26):

  curl -sL https://zenodo.org/api/records/25657410/files/conversations-2026.jsonl.gz/content -o /tmp/c.jsonl.gz
  python3 -I docs/bo-hackathon-submission/ai-history/build_history.py /tmp/c.jsonl.gz
  bash docs/bo-hackathon-submission/ai-history/make_pdf.sh

The narrative sections are hand-written in text/*.html; numbers in them are written as {{name}} and filled
from data/counts.json, so they always match the records. Adapted from vertical-cloud-lab/tensegrity-optimization
PR 151 (jmi/ai-history/build_history.py) for two repositories.
"""

import csv
import hashlib
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import sessions as S  # noqa: E402

ARCHIVE_MD5 = S.ARCHIVE_MD5
COMPANION = "ESI_AI_History_Outputs.html"
COMPANION_JSONL = "ESI_AI_History_Outputs.jsonl"
TOOLS = ["LLM summarization script", "GitHub Copilot", "Claude Code", "Edison Scientific"]
TOOL_COLOR = {"LLM summarization script": "#7d5ba6", "Claude Code": "#257de0", "GitHub Copilot": "#f47230",
              "Edison Scientific": "#00b894"}

esc = html.escape


# ---------------------------------------------------------------- helpers

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_line(t):
    t = re.sub(r"<!--[\s\S]*?-->", " ", t)
    t = re.sub(r"<details>[\s\S]*?</details>", " ", t)
    t = re.sub(r"<img[^>]*>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " [image] ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"https?://\S+", "[link]", t)
    t = re.sub(r"@(claude|copilot)(\+[\w.\-]+)?(:\w+)?", "", t, flags=re.I)
    t = re.sub(r"[*`#]+", "", t)
    t = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", t)
    t = re.sub(r"^\s*>\s?", "", t, flags=re.M)
    t = re.sub(r"\s+", " ", t)
    return t.strip(" ,:;.-")


def cut(t, n):
    if len(t) <= n:
        return t
    t = t[:n]
    if " " in t[n // 2:]:
        t = t.rsplit(" ", 1)[0]
    return t.rstrip(" ,;:") + "…"


def request_excerpt(s, n=115):
    if s["tool"] == "Edison Scientific":
        return cut(clean_line(s.get("edison", {}).get("summary") or s["prompt_text"]), n)
    if s.get("summary_files"):
        return "summarize each project's video (prompt not in the record)"
    if s["route"].startswith("command-line interface (commits") or s["route"].startswith("Autofix"):
        return "prompts not recorded"
    if s["route"] == "code review":
        return "review requested (no prompt text)"
    if not s["prompt_text"]:
        return "request not found in the record"
    return cut(clean_line(s["prompt_text"]), n) or "(mention only)"


def result_excerpt(s, n=115):
    if s["tool"] == "Edison Scientific":
        if not s["outputs"]:
            return "no result file"
        body = s["outputs"][0]["body"]
        m = re.search(r"^#{1,4}\s+(.+)$", body, re.M)
        return cut(clean_line(m.group(1) if m else body), n)
    if s.get("summary_files"):
        a, c, f = s["summary_counts"]
        parts = ([f"{a} summary file{'s' if a != 1 else ''} added"] if a else []) + (
            [f"{c} changed"] if c else [])
        return ", ".join(parts) + (f" ({f} marked failed)" if f else "")
    if s["status"] == "commits only":
        subj = [S_commits[c]["subject"] for c in s["commits"] if c in S_commits]
        return cut("; ".join(subj), n)
    if not s["outputs"]:
        return "no reply recorded"
    replies = [o for o in s["outputs"] if o.get("kind") != "pull_request"]
    prs = [o for o in s["outputs"] if o.get("kind") == "pull_request"]
    if not replies and prs:
        return cut(f"opened PR #{prs[0]['number']}: {prs[0].get('title') or ''}", n)
    o = replies[-1] if s["tool"] == "Claude Code" else replies[0]
    body = (o.get("body") or "").strip()
    if s["route"] == "code review":
        m = re.search(r"## Pull request overview\s+([^\n]+)", body)
        return cut(clean_line(m.group(1) if m else body), n)
    if body.startswith("**Claude encountered an error"):
        return cut(clean_line(body.split("\n")[0]), n)
    lines = body.split("\n")
    if lines and lines[0].startswith("**Claude"):
        lines = lines[1:]
    text = "\n".join(lines)
    generic = re.compile(r"(?i)^(todos?|to-?do list|tasks?|task list|progress|plan|checklist|status|"
                         r"steps|work items|summary)\W*$")
    label = re.compile(r"(?i)^(short answer|tl;?dr|answer|bottom line|results?|update|verdict)\W*$")
    tlines = text.split("\n")
    for i, ln in enumerate(tlines):
        m = re.match(r"^#{2,4}\s+(.+)$", ln)
        if not m:
            continue
        h = clean_line(m.group(1))
        if not h or generic.match(h):
            continue
        if label.match(h):
            for nxt in tlines[i + 1:]:
                if clean_line(nxt) and not nxt.startswith("#"):
                    return cut(h + ": " + clean_line(nxt), n)
            continue
        return cut(h, n)
    for ln in lines:
        st = ln.strip()
        if st.startswith(">") or not clean_line(ln) or st == "---" or re.match(r"^[-*]\s*\[[ xX]\]", st):
            continue
        return cut(clean_line(ln), n)
    return "(reply has no text)"


def end_time(s):
    times = [S.ts(s["start"])] if s["start"] else []
    for o in s["outputs"]:
        fields = ("created_at",) if o.get("kind") == "pull_request" else (
            "updated_at", "created_at", "submitted_at")
        for f in fields:
            if o.get(f) and re.match(r"\d{4}-\d\d-\d\dT", o[f]):
                times.append(S.ts(o[f]))
    if s.get("work_finished"):
        times.append(S.ts(s["work_finished"]))
    return max(times) if times else None


def thread_title(rec, n):
    t = rec.threads.get(n)
    return (t or {}).get("title") or ""


def person(handle):
    return S.PERSON.get(handle, "")


def model_label(s):
    m = s["model"]
    if s["model_source"] == "commit trailer":
        return m
    if s["model_source"] == "selector":
        return f"{m} (selector)"
    if s["tool"] == "Edison Scientific":
        return f"job {m}" if m != "not recorded" else "job not recorded"
    if s["model_source"] == "record":
        return m
    return "not recorded"


def tool_label(s):
    r = s["route"]
    if s["tool"] == "Claude Code":
        if r.startswith("command-line"):
            return "Claude Code CLI (commits only)"
        return "Claude Code Action" + (" (print)" if "print" in r else "")
    if s["tool"] == "GitHub Copilot":
        if r == "code review":
            return "Copilot code review"
        if r.startswith("Autofix"):
            return "Copilot Autofix"
        if r.startswith("command-line interface (session"):
            return "Copilot CLI (session export)"
        if r.startswith("command-line"):
            return "Copilot CLI (commits only)"
        return "Copilot coding agent"
    if s["tool"] == "LLM summarization script":
        return "Summarization script (run locally)"
    return "Edison"


def permalink(item):
    if item is None:
        return ""
    if item.get("source") != "archive":
        return "pending"
    return f"{S.ARCHIVE_DOI}, {S.ARCHIVE_FILE}, id {item['id']}"


# ---------------------------------------------------------------- derive

def derive(sessions, recs, commits, heads):
    by_prompt = {}
    for s in sessions:
        for it in s["prompt_items"][:1]:
            by_prompt[(it["kind"], it["id"])] = s
    pr_of_head = {(repo, head): n for (repo, n), head in heads.items()}
    for s in sessions:
        rec = recs[s["repo"]]
        GH = S.gh(s["repo"])
        s["date"] = s["start"][:10]
        s["month"] = s["start"][:7]
        s["tool_label"] = tool_label(s)
        s["model_label"] = model_label(s)
        s["person"] = person(s["requester"])
        s["request"] = request_excerpt(s)
        s["result"] = result_excerpt(s)
        p = s["prompt_items"][0] if s["prompt_items"] else None
        s["prompt_url"] = S.item_url(p) if p else ""
        if s["tool"] == "Edison Scientific":
            s["prompt_url"] = (s["edison"]["query_url"] or s["edison"]["answer_url"]
                               or f"{GH}/commit/{s['edison']['first_commit'][:7]}")
        if (s["status"] == "commits only" or s.get("summary_files")) and s["commits"]:
            s["prompt_url"] = f"{GH}/commit/{s['commits'][0][:7]}"
        if not p and s["outputs"] and s["outputs"][0].get("url", "").startswith(GH + "/"):
            s["prompt_url"] = s["prompt_url"] or s["outputs"][0]["url"]
        s["output_url"] = s["outputs"][0].get("url", "") if s["outputs"] else ""
        s["permalink"] = permalink(p) if p and p.get("kind") in S.ITEM_KINDS else (
            "pending" if s.get("pending") else "")
        if not s["permalink"]:
            if s["tool"] == "Edison Scientific" and s["edison"]["first_commit"]:
                s["permalink"] = ("repository files (no Zenodo record), commit "
                                  + s["edison"]["first_commit"][:7])
            elif s["tool"] == "Edison Scientific" or s.get("summary_files") or s["status"] == "commits only":
                s["permalink"] = "repository commit (no Zenodo record)"
            elif s["outputs"] and s["outputs"][0].get("kind") in S.ITEM_KINDS:
                s["permalink"] = permalink(s["outputs"][0]) + " (reply)"
        # what came of it
        cs = [commits[c] for c in s["commits"] if c in commits]
        where = []
        if any(c["on_main"] == "1" for c in cs):
            where.append("AC-BO main")
        if any(c["on_revision"] == "1" for c in cs):
            where.append("the revision branch (AC-BO PR #171)")
        if any(c["on_upload_set"] == "1" for c in cs):
            where.append("the upload-set branch (byu-vcl PR #612)")
        s["kept_in"] = where
        came = []
        if cs:
            came.append(f"{len(cs)} commit{'s' if len(cs) != 1 else ''} "
                        + ("on its branch (" if s.get("commits_source") == "branch" else "named (")
                        + ", ".join(c["sha"][:7] for c in cs[:3]) + (", …" if len(cs) > 3 else "")
                        + ")")
            came.append("in " + ", ".join(where) if where else "not in AC-BO main, the revision branch or the upload-set branch")
            prs = sorted({pr_of_head[(s["repo"], b)] for c in cs for b in c["branch_list"]
                          if (s["repo"], b) in pr_of_head and pr_of_head[(s["repo"], b)] != s["thread"]
                          and b in s.get("branches", [])})
            for n in prs:
                if not any(o.get("kind") == "pull_request" and o["number"] == n for o in s["outputs"]):
                    came.append(f"its branch became PR #{n}")
        text = "\n".join(o.get("body") or "" for o in s["outputs"])
        m = re.search(r"opened a new pull request, #(\d+)", text)
        if m:
            came.append(f"new PR #{m.group(1)}")
        for o in s["outputs"]:
            if o.get("kind") == "pull_request":
                came.append(f"opened PR #{o['number']}")
        if "Create PR ➔" in text:
            came.append("branch pushed; PR link offered")
        if s.get("edison"):
            came.append("answer in " + (s["edison"]["answer_file"] or "no answer file"))
            if s["edison"].get("parent_sid"):
                came.append("submitted during " + s["edison"]["parent_sid"])
            elif s["edison"].get("committed_by_sid"):
                came.append("files committed by " + s["edison"]["committed_by_sid"])
        if s.get("summary_files"):
            came = [f"commit {s['commits'][0][:7]} on PR #159, merged into AC-BO main 2025-01-16"]
        if not came:
            came.append({"error": "run failed", "no reply recorded": "no reply",
                         "reply still marked as in progress": "no commit",
                         "no work session or reply recorded": "no reply"}.get(
                             s["status"], "no commit"))
        s["came_of_it"] = "; ".join(came)
        # recorded human follow-up
        end = end_time(s)
        s["followup"] = None
        if s["thread"] is not None and end is not None:
            for r in rec.by_thread.get(s["thread"], []):
                if not S.is_human(r.get("user")):
                    continue
                if p is not None and r["id"] == p["id"]:
                    continue
                if any(r["id"] == q["id"] for q in s["prompt_items"]):
                    continue
                if S.ts(S.item_time(r)) <= end:
                    continue
                nxt = by_prompt.get((r["kind"], r["id"]))
                s["followup"] = {
                    "date": S.item_time(r)[:10], "user": r["user"], "url": S.item_url(r),
                    "text": cut(clean_line(S.item_text(r)), 160),
                    "next_sid": nxt["sid"] if nxt else None,
                    "pending": r.get("source") != "archive",
                }
                break
        merges = [e for e in rec.events_by_thread.get(s["thread"], [])
                  if e["event"] == "merged" and s["start"] and e["created_at"] >= s["start"]]
        s["merged"] = (merges[0]["created_at"][:10], merges[0].get("actor")) if merges else None
    return sessions


S_commits = {}


# ---------------------------------------------------------------- counts

def counts(sessions, rec):
    c = {}
    c["n_sessions"] = len(sessions)
    c["by_tool"] = Counter(s["tool"] for s in sessions)
    c["by_tool_label"] = Counter(s["tool_label"] for s in sessions)
    c["by_model"] = Counter((s["tool"], s["model_label"]) for s in sessions)
    c["by_month_tool"] = defaultdict(Counter)
    for s in sessions:
        c["by_month_tool"][s["month"]][s["tool"]] += 1
    c["by_person_tool"] = defaultdict(Counter)
    for s in sessions:
        who = s["person"] or (s["requester"] or "not recorded")
        c["by_person_tool"][who][s["tool"]] += 1
    c["by_handle"] = Counter(s["requester"] or "not recorded" for s in sessions)
    c["by_status"] = Counter((s["tool_label"], s["status"]) for s in sessions)
    c["pending"] = sum(1 for s in sessions if s["permalink"] == "pending")
    out_chars = 0
    for s in sessions:
        for o in s["outputs"]:
            out_chars += len(o.get("body") or "")
    c["output_chars"] = out_chars
    c["prompt_chars"] = sum(len(s["prompt_text"] or "") for s in sessions)
    c["with_commits"] = sum(1 for s in sessions if s["commits"])
    c["kept"] = sum(1 for s in sessions if s["kept_in"])
    c["no_followup"] = sum(1 for s in sessions if not s["followup"] and s["thread"] is not None)
    c["no_thread"] = sum(1 for s in sessions if s["thread"] is None)
    return c


# ---------------------------------------------------------------- figures

def figures(sessions, outdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": "#999999",
        "axes.labelcolor": "#191919", "xtick.color": "#444444", "ytick.color": "#444444",
        "svg.fonttype": "none", "svg.hashsalt": "ai-history",
    })
    os.makedirs(outdir, exist_ok=True)
    months = sorted({s["month"] for s in sessions})
    data = {t: [sum(1 for s in sessions if s["month"] == m and s["tool"] == t) for m in months]
            for t in TOOLS}
    fig, ax = plt.subplots(figsize=(6.5, 2.7))
    bottom = [0] * len(months)
    x = range(len(months))
    for t in TOOLS:
        ax.bar(x, data[t], bottom=bottom, color=TOOL_COLOR[t], width=0.72,
               edgecolor="white", linewidth=1.0, label=t)
        bottom = [b + v for b, v in zip(bottom, data[t])]
    for i, tot in enumerate(bottom):
        ax.text(i, tot + 0.3, str(tot), ha="center", va="bottom", fontsize=7, color="#191919")
    labels = [S.MONTHS[int(m[5:7]) - 1] + ("\n" + m[:4] if i == 0 or m[:4] != months[i - 1][:4] else "")
              for i, m in enumerate(months)]
    ax.set_xticks(list(x), labels)
    ax.set_ylabel("Sessions")
    ax.spines[["top", "right"]].set_visible(False)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_ylim(0, max(bottom) * 1.12)
    # legend above the plot, clear of the bar labels
    ax.legend(frameon=False, ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=7.5,
              borderaxespad=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "sessions-by-month.svg"), metadata={"Date": None})
    plt.close(fig)

    people = Counter()
    for s in sessions:
        people[s["person"] or s["requester"] or "not recorded"] += 1
    order = [p for p, _ in people.most_common()]
    fig, ax = plt.subplots(figsize=(6.5, 0.28 * len(order) + 0.7))
    left = [0] * len(order)
    y = list(range(len(order)))[::-1]
    for t in TOOLS:
        vals = [sum(1 for s in sessions if (s["person"] or s["requester"] or "not recorded") == p
                    and s["tool"] == t) for p in order]
        ax.barh(y, vals, left=left, color=TOOL_COLOR[t], height=0.66, edgecolor="white",
                linewidth=1.0, label=t)
        left = [a + b for a, b in zip(left, vals)]
    for yy, tot in zip(y, left):
        ax.text(tot + 0.5, yy, str(tot), va="center", fontsize=7, color="#191919")
    ax.set_yticks(y, order)
    ax.set_xlabel("Sessions")
    ax.spines[["top", "right"]].set_visible(False)
    ax.xaxis.grid(True, color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_xlim(0, max(left) * 1.12)
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "sessions-by-person.svg"), metadata={"Date": None})
    plt.close(fig)


# ---------------------------------------------------------------- HTML

def link(url, text):
    if not url:
        return esc(text)
    return f'<a href="{esc(url, quote=True)}">{esc(text)}</a>'


def short_gh(url):
    repo = "byu-vcl " if "/vertical-cloud-lab/byu-vcl/" in (url or "") else "AC-BO "
    m = re.search(r"/(issues|pull)/(\d+)(?:#(issuecomment|discussion_r|pullrequestreview)-?(\d+))?", url or "")
    if not m:
        if re.search(r"/commit/[0-9a-f]+$", url or ""):
            return repo + "commit " + url.rsplit("/", 1)[1][:7]
        if "/blob/" in (url or ""):
            return repo + "file"
        return "GitHub" if url else ""
    kind = {"issuecomment": "comment", "discussion_r": "review comment",
            "pullrequestreview": "review"}.get(m.group(3) or "", "")
    return f"{repo}#{m.group(2)}" + (f" {kind}" if kind else "")


ROW_OF = {}  # GitHub item id or Edison task id prefix -> row, filled in main()


def fill(template, values):
    """Fill {{name}} from values; {{row:ID}} becomes a link to the row whose prompt or
    posted output is the GitHub item ID; {{edison:abcd1234}} to the Edison task's row."""
    def ref(m):
        kind, key = m.group(1), m.group(2)
        sid = ROW_OF.get((kind, key))
        if not sid:
            raise KeyError(f"text template refers to {kind} {key}, which is in no row")
        return link("#p-" + sid, sid)

    def sub(m):
        k = m.group(1)
        if k not in values:
            raise KeyError(f"text template asks for {{{{{k}}}}}, which build_history.py does not compute")
        return str(values[k])
    template = re.sub(r"\{\{(row|edison|commit):([0-9a-f]+)\}\}", ref, template)
    return re.sub(r"\{\{(\w+)\}\}", sub, template)


PERIODS = [("p1", "2025-01", "2025-02"), ("p2", "2025-05", "2025-07"), ("p3", "2026-05", "2026-07"),
           ("p4", "2026-07", "2026-10"), ("p5", "2026-10", "2027-01")]


def period_values(sessions):
    """Per-period counts for the history text: p1_n, p1_claude, p1_people, ..."""
    out = {}
    for name, lo, hi in PERIODS:
        ss = [s for s in sessions if lo <= s["month"] < hi]
        out[f"{name}_n"] = len(ss)
        for tool, short in (("Claude Code", "claude"), ("GitHub Copilot", "copilot"),
                            ("Edison Scientific", "edison"), ("LLM summarization script", "script")):
            out[f"{name}_{short}"] = sum(1 for s in ss if s["tool"] == tool)
        people = Counter(s["person"] for s in ss if s["person"])
        out[f"{name}_people"] = ", ".join(f"{p} {n}" for p, n in people.most_common())
        out[f"{name}_baird"] = people.get("S. G. Baird", 0)
        out[f"{name}_others"] = sum(n for p, n in people.items() if p != "S. G. Baird")
    return out


def session_row(s):
    fu = s["followup"]
    if fu:
        f = (f'{esc(fu["date"])}, {esc(fu["user"])}: '
             + (f'next request {link("#p-" + fu["next_sid"], fu["next_sid"])}'
                if fu["next_sid"] else f'“{esc(fu["text"])}”')
             + f' ({link(fu["url"], short_gh(fu["url"]))})')
    elif s["thread"] is None:
        e = s.get("edison") or {}
        if e.get("parent_sid"):
            f = "no thread; submitted during " + link("#p-" + e["parent_sid"], e["parent_sid"])
        elif e.get("committed_by_sid"):
            f = "no thread; files committed by " + link("#p-" + e["committed_by_sid"], e["committed_by_sid"])
        else:
            f = "no thread"
    else:
        f = "none in the thread"
    if s["merged"]:
        f += f'; PR merged {esc(s["merged"][0])}'
    pl = s["permalink"]
    return (
        f'<tr id="t-{s["sid"]}"><td class="sid">{link("#p-" + s["sid"], s["sid"])}</td>'
        f'<td class="date">{esc(s["date"])}</td>'
        f'<td>{esc(s["requester"] or "not recorded")}</td>'
        f'<td>{esc(s["tool_label"])}<br><span class="model">{esc(s["model_label"]).replace("_", "_<wbr>")}</span></td>'
        f'<td>{esc(s["request"])}</td><td>{esc(s["result"])}</td>'
        f'<td>{esc(s["came_of_it"])}</td><td>{f}</td>'
        f'<td class="links">{link(s["prompt_url"], short_gh(s["prompt_url"]) or "link")}'
        f'<br>{link(COMPANION + "#" + s["sid"], "full text")}</td>'
        f'<td class="perma">{esc(pl.replace(S.ARCHIVE_DOI + ", " + S.ARCHIVE_FILE + ", ", ""))}</td></tr>'
    )


PRE_COLS = 108      # characters of 7.4 pt DejaVu Sans Mono that fit the text width


def pre(text):
    """A <pre> block; hard-wrapped text slightly wider than the box is set smaller so
    its lines do not wrap raggedly. The text itself is unchanged."""
    lines = sorted(len(x) for x in text.split("\n") if x.strip())
    style = ""
    if lines:
        wide = lines[-1] if lines[-1] <= 150 else lines[int(len(lines) * 0.9)]
        if PRE_COLS < wide <= 150:
            style = f' style="font-size: {max(5.4, 7.4 * PRE_COLS / wide):.2f}pt"'
    return f"<pre{style}>{esc(text)}</pre>"


def prompt_block(s, rec):
    head = (f'<div class="pmeta"><b>{s["sid"]}</b> · {esc(s["start"].replace("T", " ").replace("Z", " UTC"))}'
            f' · {esc(s["requester"] or "requester not recorded")} · {esc(s["tool_label"])}'
            f' ({esc(s["model_label"])}) · {link(s["prompt_url"], "GitHub")}'
            f' · permalink: {esc(s["permalink"] or "none")}'
            f' · {link(COMPANION + "#" + s["sid"], "outputs in full")}'
            f' · {link("#t-" + s["sid"], "table row")}</div>')
    parts = [f'<div class="prompt" id="p-{s["sid"]}">', head]
    if s["prompt_text"]:
        if s["prompt_first_text"] is not None:
            parts.append('<div class="plabel">As first posted:</div>'
                         + pre(s["prompt_first_text"]) +
                         '<div class="plabel">As archived (edited later):</div>')
        parts.append(pre(s["prompt_text"]))
        for extra in s["prompt_items"][1:]:
            if extra["kind"] == "review_comment":
                parts.append(f'<div class="plabel">Review comment on <code>{esc(extra.get("path") or "")}</code>'
                             f' ({link(S.item_url(extra), "GitHub")}, id {extra["id"]}):</div>'
                             + pre(extra.get("body") or ""))
    else:
        label = s["request"] or "No prompt text in the record"
        parts.append(f'<div class="plabel">{esc(label)}{"" if label[-1:] in ".?!…" else "."}</div>')
    notes = "; ".join(s["notes"])
    if notes:
        parts.append(f'<div class="pnote">Record note: {esc(notes)}.</div>')
    fu = s["followup"]
    checked = (f'{esc(fu["user"])} on {esc(fu["date"])}: “{esc(fu["text"])}” ({link(fu["url"], short_gh(fu["url"]))})'
               if fu else "not recorded")
    e = s.get("edison") or {}
    if not fu and s["thread"] is None:
        checked = ("no thread of its own; submitted during " + link("#p-" + e["parent_sid"], e["parent_sid"])
                   if e.get("parent_sid") else
                   "no thread of its own; files committed by " + link("#p-" + e["committed_by_sid"], e["committed_by_sid"])
                   if e.get("committed_by_sid") else "no thread of its own; not recorded")
    kept = ("the session's commits are in the history of " + ", ".join(s["kept_in"])
            if s["kept_in"] else "none of the session's commits is in AC-BO main, the revision branch or the "
            "upload-set branch" if s["commits"] else "the session made no commit")
    if e:
        kept = (f"the task files are in the AC-BO repository from commit {e['first_commit'][:7]}"
                if e.get("first_commit") else "not recorded")
    if s.get("summary_files"):
        kept = ("merged into AC-BO main with PR #159 on 2025-01-16; the edited text the manuscript prints is in "
                "_projects/json_summaries/ (companion file, Section B)")
    parts.append(
        '<div class="pout">'
        f'<b>Output:</b> {esc(s["result"])} ({esc(s["came_of_it"])}). '
        f'<b>Next recorded comment by a person:</b> {checked}. '
        f'<b>Kept:</b> {esc(kept)}{"; PR merged " + esc(s["merged"][0]) if s["merged"] else ""}. '
        f'<b>Reason for accepting or rejecting:</b> not recorded.</div></div>')
    return "\n".join(parts)


CSS = """
@page { size: A4; margin: 0.85in 0.8in 0.8in 0.8in;
  @bottom-center { content: "ESI: history of the AI prompts and posted outputs, page " counter(page) " of " counter(pages);
                   font: 8pt 'Liberation Serif', serif; color: #555; } }
@page wide { size: A4 landscape; margin: 0.45in 0.45in 0.55in 0.45in;
  @bottom-center { content: "ESI: history of the AI prompts and posted outputs, page " counter(page) " of " counter(pages);
                   font: 8pt 'Liberation Serif', serif; color: #555; } }
html { font-family: 'Liberation Serif', 'DejaVu Serif', 'Noto Color Emoji', serif; font-size: 10.5pt;
       line-height: 1.38; color: #111; }
body { margin: 0; }
h1 { font-size: 16pt; line-height: 1.25; margin: 0 0 6pt; }
h2 { font-size: 13pt; margin: 18pt 0 6pt; break-after: avoid; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; break-after: avoid; }
p { margin: 0 0 7pt; text-align: justify; hyphens: auto; }
a { color: #1a4f9c; text-decoration: none; }
code, pre, .mono { font-family: 'DejaVu Sans Mono', 'Noto Color Emoji', monospace; }
code { font-size: 0.86em; }
.authors { margin: 0 0 2pt; } .affil { font-size: 9.5pt; color: #333; margin-bottom: 12pt; }
.toc { font-size: 10pt; margin: 6pt 0 10pt; } .toc div { margin: 1pt 0; }
.toc .pg { float: right; }
table.counts { border-collapse: collapse; font-size: 8.5pt; margin: 4pt 0 10pt; }
table.counts th, table.counts td { border-bottom: 0.5pt solid #bbb; padding: 1.5pt 6pt; text-align: left;
  vertical-align: top; }
table.counts .num { text-align: right; }
table.counts thead th { border-bottom: 0.9pt solid #333; }
figure { margin: 8pt 0 10pt; break-inside: avoid; } figure img { width: 100%; }
figcaption { font-size: 9pt; }
.wide { page: wide; }
table.sessions { border-collapse: collapse; width: 100%; font-size: 6.6pt; line-height: 1.22; }
table.sessions thead { display: table-header-group; }
table.sessions th { text-align: left; border-bottom: 0.9pt solid #333; padding: 2pt 3pt; vertical-align: bottom; }
table.sessions td { border-bottom: 0.4pt solid #ccc; padding: 2pt 3pt; vertical-align: top;
                    overflow-wrap: anywhere; }
table.sessions tr { break-inside: avoid; }
table.sessions .sid { white-space: nowrap; } table.sessions .date { white-space: nowrap; }
table.sessions .model { color: #555; } table.sessions .perma { font-family: 'DejaVu Sans Mono', monospace; font-size: 5.8pt; }
.thread { break-inside: avoid-page; }
.thread h3 { font-size: 10.5pt; margin-top: 14pt; border-bottom: 0.6pt solid #999; }
.prompt { margin: 6pt 0 10pt; }
.pmeta { font-size: 8pt; color: #333; margin-bottom: 2pt; break-inside: avoid; break-after: avoid; }
h2, h3, h4 { break-after: avoid; break-inside: avoid; }
pre { orphans: 3; widows: 3; }
.nowrap { white-space: nowrap; }
.plabel { font-size: 8pt; font-style: italic; margin: 3pt 0 1pt; break-after: avoid; }
pre { font-size: 7.4pt; line-height: 1.28; white-space: pre-wrap; overflow-wrap: anywhere;
      background: #f6f6f6; border-left: 1.5pt solid #bbb; padding: 3pt 5pt; margin: 0 0 3pt; }
.pnote, .pout { font-size: 8pt; margin-top: 2pt; }
.pout { color: #222; }
.box { border: 0.6pt solid #999; padding: 5pt 8pt; margin: 6pt 0 10pt; font-size: 9.5pt; break-inside: avoid; }
ul { margin: 0 0 7pt 0; padding-left: 16pt; } li { margin: 0 0 3pt; text-align: justify; }
.small { font-size: 9pt; }
"""


def counts_tables(c, sessions):
    rows = []
    rows.append("<table class=\"counts\"><thead><tr><th>Tool and access route</th><th class=num>Sessions</th>"
                "<th class=num>With commits</th><th class=num>Commits kept</th></tr></thead><tbody>")
    for lab, n in c["by_tool_label"].most_common():
        wc = sum(1 for s in sessions if s["tool_label"] == lab and s["commits"])
        kp = sum(1 for s in sessions if s["tool_label"] == lab and s["kept_in"])
        rows.append(f"<tr><td>{esc(lab)}</td><td class=num>{n}</td><td class=num>{wc}</td><td class=num>{kp}</td></tr>")
    rows.append(f"<tr><td><b>All</b></td><td class=num><b>{c['n_sessions']}</b></td><td class=num><b>{c['with_commits']}</b></td>"
                f"<td class=num><b>{c['kept']}</b></td></tr></tbody></table>")
    t1 = "".join(rows)

    rows = ["<table class=\"counts\"><thead><tr><th>Tool</th><th>Model (and where the record gives it)</th>"
            "<th class=num>Sessions</th></tr></thead><tbody>"]
    for (tool, model), n in sorted(c["by_model"].items(), key=lambda kv: (TOOLS.index(kv[0][0]), -kv[1])):
        rows.append(f"<tr><td>{esc(tool)}</td><td>{esc(model)}</td><td class=num>{n}</td></tr>")
    rows.append("</tbody></table>")
    t2 = "".join(rows)

    months = sorted(c["by_month_tool"])
    rows = ["<table class=\"counts\"><thead><tr><th>Month</th>"
            + "".join(f"<th class=num>{esc(t)}</th>" for t in TOOLS) + "<th class=num>All</th></tr></thead><tbody>"]
    for m in months:
        vals = [c["by_month_tool"][m][t] for t in TOOLS]
        rows.append(f"<tr><td>{S.MONTHS[int(m[5:7]) - 1]} {m[:4]}</td>"
                    + "".join(f"<td class=num>{v}</td>" for v in vals) + f"<td class=num>{sum(vals)}</td></tr>")
    rows.append("</tbody></table>")
    t3 = "".join(rows)

    rows = ["<table class=\"counts\"><thead><tr><th>Person</th><th>GitHub handles</th>"
            + "".join(f"<th class=num>{esc(t)}</th>" for t in TOOLS) + "<th class=num>All</th></tr></thead><tbody>"]
    handles = defaultdict(Counter)
    for s in sessions:
        handles[s["person"] or s["requester"] or "not recorded"][s["requester"] or "none"] += 1
    for who, ct in sorted(c["by_person_tool"].items(), key=lambda kv: -sum(kv[1].values())):
        hs = ", ".join(f"{h} ({n})" for h, n in handles[who].most_common())
        vals = [ct[t] for t in TOOLS]
        rows.append(f"<tr><td>{esc(who)}</td><td>{esc(hs)}</td>"
                    + "".join(f"<td class=num>{v}</td>" for v in vals) + f"<td class=num>{sum(vals)}</td></tr>")
    rows.append("</tbody></table>")
    t4 = "".join(rows)
    return t1, t2, t3, t4


def build_main_html(sessions, recs, c, values, texts):
    t1, t2, t3, t4 = counts_tables(c, sessions)
    values = dict(values, table_tools=t1, table_models=t2, table_months=t3, table_people=t4)
    out = ["<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
           "<title>ESI: History of the AI prompts and posted outputs behind the paper</title>"
           f"<style>{CSS}</style></head><body>"]
    out.append(fill(texts["front"], values))
    out.append(fill(texts["summary"], values))
    # session table
    out.append('<section class="wide"><h2 id="sec-table">2. Session table</h2>')
    out.append(fill(texts["table_intro"], values))
    out.append('<table class="sessions"><colgroup><col style="width:3.2%"><col style="width:5.6%">'
               '<col style="width:6.6%"><col style="width:9.4%"><col style="width:16.6%"><col style="width:16.6%">'
               '<col style="width:12.6%"><col style="width:14%"><col style="width:7.4%"><col style="width:8%">'
               '</colgroup><thead><tr><th>Row</th><th>Date (UTC)</th><th>Asked by</th><th>Tool, model</th>'
               '<th>Request (first words)</th><th>Result (first heading or line)</th><th>What came of it</th>'
               '<th>Next recorded comment by a person</th><th>Links</th><th>Permalink (Zenodo id)</th></tr></thead><tbody>')
    for s in sessions:
        out.append(session_row(s))
    out.append("</tbody></table></section>")
    # prompts by thread
    out.append('<h2 id="sec-prompts">3. Prompts word for word, by thread</h2>')
    out.append(fill(texts["prompts_intro"], values))
    groups = defaultdict(list)
    for s in sessions:
        rec = recs[s["repo"]]
        if s["tool"] == "Edison Scientific":
            g = ("zz-edison", "Edison Scientific tasks (task files on every AC-BO branch)")
        elif s["status"] == "commits only":
            g = ("zz-local", "Local command-line sessions (commits only)")
        else:
            g = (f"{S.SHORT[s['repo']]}-{s['thread']:05d}",
                 f"{S.thread_label(rec, s['thread'])}: {thread_title(rec, s['thread'])}")
        groups[g].append(s)
    for (key, title) in sorted(groups, key=lambda g: (g[0].startswith("zz"), not g[0].startswith("AC-BO"), g[0])):
        ss = groups[(key, title)]
        n = ss[0]["thread"]
        rec = recs[ss[0]["repo"]]
        url = S.thread_url(rec, n) if not key.startswith("zz") else ""
        out.append(f'<h3 id="th-{esc(key)}">{link(url, title) if url else esc(title)}'
                   f' <span class="small nowrap">({len(ss)} session{"s" if len(ss) != 1 else ""})</span></h3>')
        for s in ss:
            out.append(prompt_block(s, recs[s["repo"]]))
    out.append(fill(texts["outputs"], values))
    out.append(fill(texts["missing"], values))
    out.append("</body></html>")
    return "\n".join(out)


COMPANION_CSS = ("body{font-family:'Liberation Serif',Georgia,serif;max-width:60rem;margin:2rem auto;padding:0 1rem;"
                 "line-height:1.4;color:#111} pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.35 "
                 "'DejaVu Sans Mono',monospace;background:#f6f6f6;border-left:3px solid #bbb;padding:.4rem .6rem}"
                 " .meta{font-size:.85rem;color:#333} section{border-top:1px solid #999;margin-top:1.6rem;"
                 "padding-top:.4rem} h2{font-size:1.1rem;margin:.2rem 0} h3{font-size:.95rem;margin:.8rem 0 .2rem}"
                 " a{color:#1a4f9c} table{border-collapse:collapse;font-size:.85rem} td,th{border-bottom:1px solid "
                 "#ccc;padding:2px 6px;text-align:left;vertical-align:top}")


def output_label(o):
    return {"issue_comment": "comment", "review_comment": "review comment", "review": "review",
            "pull_request": "pull request description", "edison_answer": "Edison answer file",
            "summary_file": "summary file"}.get(o["kind"], o["kind"])


def build_companion(sessions, recs, values, summaries):
    out = ["<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
           "<title>ESI companion file: every AI prompt and posted output in full</title>"
           f"<style>{COMPANION_CSS}</style></head><body>"]
    out.append("<h1>ESI companion file: every AI prompt and posted output in full</h1>")
    out.append(fill(
        "<p>Companion to the ESI file <i>History of the AI prompts and posted outputs</i> of the paper "
        "&ldquo;Bayesian Optimization Hackathon for Chemistry and Materials: lessons learned&rdquo; (Digital "
        "Discovery, DD-ART-06-2026-000353, revised). Section A has one section per session, with the anchor of "
        "its row number (for example <code>#S001</code>): the prompt exactly as recorded, then every output the "
        "tool posted, exactly as recorded (for Claude Code the final text of its progress comment, for the Copilot "
        "coding agent its replies and the description of any pull request it opened, for Copilot code review the "
        "review and its comments, for Edison the answer file, and for the January 2025 summarization script the "
        "summary files it wrote). Section B gives each project summary twice: the raw output of January 2025 and "
        "the edited text the manuscript prints, with the commits that changed it. {{n_sessions}} sessions; "
        "{{output_mchars}} million characters of output.</p>"
        "<p>byu-vcl items are reproduced as they appear in the byu-vcl conversation record on Zenodo (version DOI "
        "{{archive_doi}}), including its redactions; items marked pending, and all AC-BO items, as fetched from "
        "GitHub on {{build_date}} with the same redaction rules. At the request of two people who asked to be "
        "taken off the paper, their names, GitHub handles, e-mail names and repository links are replaced by "
        "[name removed] or [link removed] throughout; published citations that list them are kept as published. "
        "Credentials, contact details and private links are removed as well.</p>", values))
    out.append("<h2 id=\"A\">A. Sessions</h2>")
    for s in sessions:
        rec = recs[s["repo"]]
        out.append(f'<section id="{s["sid"]}"><h2>{s["sid"]} · {esc(s["start"])} · '
                   f'{esc(s["tool_label"])} ({esc(s["model_label"])}) · '
                   f'{esc(s["requester"] or "requester not recorded")}</h2>')
        th = f'{S.thread_label(rec, s["thread"])}: {thread_title(rec, s["thread"])}' if s["thread"] else ""
        out.append(f'<div class="meta">{esc(th)} · {link(s["prompt_url"], "request on GitHub")} · '
                   f'permalink: {esc(s["permalink"] or "none")} · status: {esc(s["status"])}'
                   + (f' · runs: {", ".join(esc(r) for r in s["run_ids"])}' if s["run_ids"] else "")
                   + (f' · commits: {", ".join(link(S.gh(s["repo"]) + "/commit/" + c, c[:7]) for c in s["commits"])}'
                      if s["commits"] else "") + "</div>")
        if s["prompt_first_text"] is not None:
            out.append(f"<h3>Prompt as first posted</h3><pre>{esc(s['prompt_first_text'])}</pre>")
        if s["prompt_text"]:
            out.append(f"<h3>Prompt{' as archived' if s['prompt_first_text'] is not None else ''}</h3>"
                       f"<pre>{esc(s['prompt_text'])}</pre>")
        elif s.get("summary_files"):
            out.append("<h3>Prompt</h3><p><i>Not in the record: the script that called the model, and the prompt "
                       "it sent, are not in the repository (see Section 5 of the ESI file).</i></p>")
        for extra in s["prompt_items"][1:]:
            out.append(f"<h3>Review comment on <code>{esc(extra.get('path') or '')}</code> "
                       f"({link(S.item_url(extra), 'GitHub')}, id {extra['id']})</h3>"
                       f"<pre>{esc(extra.get('body') or '')}</pre>")
        if s["notes"]:
            out.append(f'<div class="meta">Record note: {esc("; ".join(s["notes"]))}.</div>')
        for i, o in enumerate(s["outputs"], 1):
            when = o.get("created_at") or o.get("submitted_at") or ""
            out.append(f"<h3>Output {i}: {esc(output_label(o))} by {esc(o.get('user') or '')}, {esc(when)} · "
                       f"{link(o.get('url', ''), 'GitHub')}"
                       + (f" · permalink: {esc(permalink(o))}" if o.get("kind") in S.ITEM_KINDS else "")
                       + "</h3>")
            out.append(f"<pre>{esc(o.get('body') or '')}</pre>")
        if not s["outputs"]:
            out.append("<p><i>No output recorded.</i></p>")
        out.append("</section>")
    out.append(summaries_section(summaries))
    out.append("</body></html>")
    return "\n".join(out)


def summaries_section(summaries):
    raw_last = {}
    for r in summaries:
        if r["kind"] == "raw":
            raw_last[r["project_number"]] = r
    edited = {r["project_number"]: r for r in summaries if r["kind"] == "edited"}
    out = ['<h2 id="B">B. Project summaries: raw (January 2025) and edited (as printed)</h2>',
           "<p>For each project: the last raw output of the January 2025 summarization script "
           "(<code>project_video_summaries/</code>, PR #159), and the edited text in "
           "<code>_projects/json_summaries/</code> at commit 9c09b44 (the head of AC-BO PR #171), which the "
           "manuscript prints through <code>python_scripts/process_summaries.py</code>. The commit list under each "
           "edited summary is every commit that changed its file, with its author as git records it; it shows who "
           "changed the text and when, not what they checked. Earlier drafts of projects 1 to 5 are in the session "
           "rows of January 2025 (Section A).</p>"]
    for n in sorted(set(raw_last) | set(edited), key=lambda x: (x is None, x)):
        r, e = raw_last.get(n), edited.get(n)
        name = (e or r)["project_name"]
        out.append(f'<section id="project-{n}"><h3>Project {n}: {esc(name)}</h3>')
        if r:
            out.append(f'<div class="meta">Raw: {link(S.gh(S.ACBO) + "/blob/" + r["commit"][:7] + "/" + r["path"], r["path"])}'
                       f' at {r["commit"][:7]} ({esc(r["commit_date"][:10])}), status {esc(r["status"])}'
                       + (f', error: {esc(r["error"])}' if r.get("error") else "") + "</div>")
            out.append(f"<pre>{esc(r['summary'] or '(empty)')}</pre>")
        else:
            out.append('<div class="meta">Raw: none (no January 2025 output for this project).</div>')
        if e:
            out.append(f'<div class="meta">Edited: {link(S.gh(S.ACBO) + "/blob/" + e["commit"][:7] + "/" + e["path"], e["path"])}'
                       f' at {e["commit"][:7]}</div>')
            out.append(f"<pre>{esc(e['summary'] or '(empty)')}</pre>")
            out.append("<table><tr><th>Commit</th><th>Date</th><th>Author</th><th>Subject</th></tr>"
                       + "".join(f'<tr><td>{link(S.gh(S.ACBO) + "/commit/" + h["sha"][:7], h["sha"][:7])}</td>'
                                 f'<td>{esc(h["date"][:10])}</td><td>{esc(h["author"])}</td>'
                                 f'<td>{esc(h["subject"])}</td></tr>' for h in e["history"]) + "</table>")
        else:
            out.append('<div class="meta">Edited: none at 9c09b44 (the project is not in the manuscript).</div>')
        out.append("</section>")
    return "\n".join(out)


def companion_jsonl(sessions, recs):
    for s in sessions:
        rec = recs[s["repo"]]
        yield {
            "row": s["sid"], "start_utc": s["start"], "repository": s["repo"], "thread": s["thread"],
            "thread_title": thread_title(rec, s["thread"]) if s["thread"] else "", "asked_by": s["requester"],
            "tool": s["tool"], "access_route": s["route"], "model": s["model_label"], "status": s["status"],
            "github_link": s["prompt_url"], "permalink": s["permalink"], "commits": s["commits"],
            "notes": s["notes"], "prompt": s["prompt_text"], "prompt_as_first_posted": s["prompt_first_text"],
            "prompt_items": [{"kind": it["kind"], "id": it["id"], "url": S.item_url(it),
                              "permalink": permalink(it)} for it in s["prompt_items"]],
            "outputs": [{"kind": o.get("kind"), "id": o.get("id"), "user": o.get("user"),
                         "created_at": o.get("created_at") or o.get("submitted_at"), "url": o.get("url", ""),
                         "permalink": permalink(o) if o.get("kind") in S.ITEM_KINDS else "",
                         "text": o.get("body") or ""} for o in s["outputs"]],
        }


def main():
    archive = sys.argv[1]
    got = md5(archive)
    if got != ARCHIVE_MD5:
        print(f"warning: archive md5 {got} is not the version this history cites ({ARCHIVE_MD5})")
    data = os.path.join(HERE, "data")
    recs = {
        S.ACBO: S.Records(S.ACBO, [], S.read_jsonl_gz(os.path.join(data, "acbo-conversations.jsonl.gz"))),
        S.BYU: S.Records(S.BYU, S.archive_records(archive, S.BYU, S.BYU_THREADS),
                         S.read_jsonl_gz(os.path.join(data, "byu-vcl-threads.jsonl.gz"))),
    }
    commits = S.load_commits(os.path.join(data, "commits.tsv"))
    heads = S.load_heads(os.path.join(data, "pr-heads.tsv"))
    S_commits.update(commits)
    summaries = S.read_jsonl(os.path.join(data, "summaries.jsonl"))
    sessions, skipped = S.build_sessions(recs, commits, heads, os.path.join(data, "edison-tasks.jsonl"),
                                         os.path.join(data, "summaries.jsonl"))
    for s in sessions:
        if s["key"] == f"byu-vcl-issue_comment-{THIS_SESSION_PROMPT}":
            s["notes"].append("this is the session that built this file; its reply was still being written when "
                              "the records were fetched")
    derive(sessions, recs, commits, heads)
    c = counts(sessions, recs)

    pending_items = [r for rec in recs.values() for r in rec.items.values() if r.get("source") != "archive"]
    byu_pending = [r for r in recs[S.BYU].items.values() if r.get("source") != "archive"]
    build_date = max(r["captured"] for rec in recs.values() for r in rec.pending_recs)[:10]
    values = {
        "archive_doi": S.ARCHIVE_DOI, "archive_concept_doi": S.ARCHIVE_CONCEPT_DOI,
        "archive_file": S.ARCHIVE_FILE, "build_date": build_date,
        "n_sessions": c["n_sessions"], "output_mchars": f"{c['output_chars'] / 1e6:.1f}",
        "prompt_kchars": f"{c['prompt_chars'] / 1e3:.0f}", "n_pending": c["pending"],
        "n_pending_items": len(pending_items), "n_byu_pending_items": len(byu_pending),
        "first_byu_pending_date": min((S.item_time(r)[:10] for r in byu_pending), default=""),
        "n_with_commits": c["with_commits"], "n_kept": c["kept"], "n_no_followup": c["no_followup"],
        "n_no_thread": c["no_thread"],
    }
    for lab, n in c["by_tool_label"].items():
        values["n_" + re.sub(r"\W+", "_", lab.lower()).strip("_")] = n
    for t in TOOLS:
        values["n_tool_" + re.sub(r"\W+", "_", t.lower()).strip("_")] = c["by_tool"].get(t, 0)
    for (lab, st), n in c["by_status"].items():
        values["n_" + re.sub(r"\W+", "_", (lab + " " + st).lower()).strip("_")] = n

    def rows_of(pred):
        return [s for s in sessions if pred(s)]
    notfound = rows_of(lambda s: any("not found" in n for n in s["notes"]))
    st = Counter((s["tool"], s["status"]) for s in sessions)
    red = Counter()
    for rec in recs.values():
        for k, n in rec.redactions.items():
            red[k] += n
    export_counts = json.load(open(os.path.join(data, "redaction-counts.json")))
    values.update({
        "first_date": min(s["date"] for s in sessions if s["date"]),
        "last_date": max(s["date"] for s in sessions if s["date"]),
        "n_prompts_verbatim": sum(1 for s in sessions if s["prompt_text"]),
        "n_local_claude": sum(1 for s in sessions if s["tool_label"] == "Claude Code CLI (commits only)"),
        "n_req_notfound": len(notfound),
        "req_notfound_rows": ", ".join(s["sid"] for s in notfound) or "none",
        "n_claude_noreply": st[("Claude Code", "no reply recorded")],
        "n_claude_error": st[("Claude Code", "error")],
        "n_claude_inprogress": st[("Claude Code", "reply still marked as in progress")],
        "n_claude_nostatus": st[("Claude Code", "reply posted (no run-status line)")],
        "n_copilot_failed": st[("GitHub Copilot", "failed")],
        "n_copilot_nofinish": st[("GitHub Copilot", "no finish event")],
        "n_copilot_nowork": st[("GitHub Copilot", "no work session or reply recorded")],
        "n_model_nr": sum(1 for s in sessions if s["model_label"] in ("not recorded", "job not recorded")),
        "n_claude_commits_no_trailer": sum(1 for x in commits.values() if x["author"] == "claude[bot]"
                                           and not S.trailer_models(x)),
        "n_claude_commits": sum(1 for x in commits.values() if x["author"] == "claude[bot]"),
        "n_comment_deleted": sum(1 for rec in recs.values() for e in rec.events.values()
                                 if e["event"] == "comment_deleted"),
        "n_edit_records": sum(len(v) for rec in recs.values() for v in rec.edits.values()),
        "n_commits_acbo": sum(1 for x in commits.values() if x["repo"] == S.ACBO),
        "n_commits_byu": sum(1 for x in commits.values() if x["repo"] == S.BYU),
        "n_edison_noquery": len(rows_of(lambda s: s["tool"] == "Edison Scientific" and not s["prompt_text"])),
        "n_edison_noanswer": len(rows_of(lambda s: s["tool"] == "Edison Scientific" and not s["outputs"])),
        "n_edison_nr": len(rows_of(lambda s: s["tool"] == "Edison Scientific" and not s["requester"])),
        "n_removed_names_archive": red.get("former author: name or handle", 0),
        "n_removed_acbo": export_counts.get("acbo-conversations.jsonl.gz", {}).get("former author: name or handle", 0),
        "n_removed_byu": (export_counts.get("byu-vcl-threads.jsonl.gz", {}).get("former author: name or handle", 0)
                          + red.get("former author: name or handle", 0)),
        "n_removed_email": sum(v.get("e-mail address", 0) for v in export_counts.values()),
        "excluded_threads": "; ".join(f"AC-BO #{n} ({why})" for (repo, n), why in sorted(S.EXCLUDED_THREADS.items())),
        "excluded_commits": ", ".join(sorted(x[:7] for x in skipped)),
        "n_copilot_opus48": sum(1 for s in sessions if s["tool"] == "GitHub Copilot" and s["model"] == "Claude Opus 4.8"),
        "n_acbo_items": sum(1 for r in recs[S.ACBO].items.values()),
        "n_summary_raw": sum(1 for r in summaries if r["kind"] == "raw"),
        "n_summary_edited": sum(1 for r in summaries if r["kind"] == "edited"),
    })

    texts = {}
    for name in ("front", "summary", "table_intro", "prompts_intro", "outputs", "missing"):
        p = os.path.join(HERE, "text", f"{name}.html")
        texts[name] = open(p, encoding="utf-8").read() if os.path.exists(p) else f"<p>[{name}]</p>"

    for s in sessions:
        for it in s["prompt_items"]:
            if it.get("id") is not None:
                ROW_OF.setdefault(("row", str(it["id"])), s["sid"])
        for o in s["outputs"]:
            if o.get("kind") in S.ITEM_KINDS and o.get("id") is not None:
                ROW_OF.setdefault(("row", str(o["id"])), s["sid"])
        if s.get("edison"):
            ROW_OF[("edison", s["edison"]["task_id"][:8])] = s["sid"]
        for sha in s["commits"]:
            ROW_OF.setdefault(("commit", sha[:7]), s["sid"])
    values.update(period_values(sessions))
    hp = os.path.join(HERE, "text", "history.html")
    values["history"] = fill(open(hp, encoding="utf-8").read(), values) if os.path.exists(hp) else ""
    figures(sessions, os.path.join(HERE, "figures"))
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    with open(os.path.join(HERE, "build", "ai-history.html"), "w", encoding="utf-8") as fh:
        fh.write(build_main_html(sessions, recs, c, values, texts))
    with open(os.path.join(HERE, COMPANION), "w", encoding="utf-8") as fh:
        fh.write(build_companion(sessions, recs, values, summaries))
    with open(os.path.join(HERE, COMPANION_JSONL), "w", encoding="utf-8") as fh:
        for row in companion_jsonl(sessions, recs):
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        for r in summaries:
            fh.write(json.dumps({"project_summary": r}, ensure_ascii=False) + "\n")

    with open(os.path.join(data, "sessions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "start_utc", "repository", "thread", "asked_by", "person", "tool", "access_route",
                    "model", "status", "request_first_words", "result_first_line", "what_came_of_it", "commits",
                    "kept_in", "next_comment_by_a_person", "next_comment_url", "pr_merged", "github_link",
                    "permalink", "notes"])
        for s in sessions:
            fu = s["followup"] or {}
            w.writerow([s["sid"], s["start"], s["repo"], s["thread"] or "", s["requester"], s["person"], s["tool"],
                        s["route"], s["model_label"], s["status"], s["request"], s["result"], s["came_of_it"],
                        " ".join(x[:7] for x in s["commits"]), "; ".join(s["kept_in"]),
                        (f'{fu.get("date")} {fu.get("user")}: ' + (f'next request {fu["next_sid"]}'
                         if fu.get("next_sid") else fu.get("text", ""))) if fu else "",
                        fu.get("url", ""), (s["merged"] or [""])[0], s["prompt_url"], s["permalink"],
                        "; ".join(s["notes"])])
    with open(os.path.join(data, "prompts.jsonl"), "w", encoding="utf-8") as fh:
        for s in sessions:
            fh.write(json.dumps({
                "row": s["sid"], "session": s["key"], "repo": s["repo"],
                "items": [{"kind": it["kind"], "id": it["id"], "source": it.get("source", "")}
                          for it in s["prompt_items"]],
                "prompt": s["prompt_text"], "prompt_as_first_posted": s["prompt_first_text"],
                "outputs": [{"kind": o.get("kind"), "id": o.get("id")} for o in s["outputs"]],
                "work_events": [e["id"] for e in ([s["_work"]] if s.get("_work") else [])
                                + s.get("_child_work", [])],
            }, ensure_ascii=False) + "\n")
    cj = {k: (dict(v) if isinstance(v, Counter) else v) for k, v in c.items()
          if k not in ("by_month_tool", "by_person_tool", "by_model", "by_status")}
    cj["by_month_tool"] = {m: dict(v) for m, v in sorted(c["by_month_tool"].items())}
    cj["by_person_tool"] = {p: dict(v) for p, v in c["by_person_tool"].items()}
    cj["by_model"] = [[t, m, n] for (t, m), n in c["by_model"].most_common()]
    cj["by_status"] = [[t, st, n] for (t, st), n in c["by_status"].most_common()]
    cj["values"] = {k: v for k, v in values.items() if not k.startswith("table_") and k != "history"}
    with open(os.path.join(data, "counts.json"), "w", encoding="utf-8") as fh:
        json.dump(cj, fh, indent=1, ensure_ascii=False, sort_keys=True)
    print(f"{len(sessions)} sessions; outputs {c['output_chars']:,} characters")


# The request that started the session building this file (byu-vcl issue 185).
THIS_SESSION_PROMPT = 8203910083


if __name__ == "__main__":
    main()
