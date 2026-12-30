#!/usr/bin/env python3
"""Export the commits the AI history needs, with their AI trailers, to data/commits.tsv.

  python3 -I export_commits.py AC-BO-CLONE BYU-VCL-CLONE data/commits.tsv
  python3 -I export_commits.py reclean data/commits.tsv   apply clean.py again to the names, subjects and
                                                          trailers of an existing list, in place (for a change
                                                          to clean.py's rules without a new export)

AC-BO-Hackathon/ac-bo-hackathon.github.io: every commit since 1 January 2025 on every branch, with whether it is
in the history of main and of the revision branch (PR 171, copilot/address-dd-reviewer-feedback). byu-vcl: the
commits of the issue 185 branches in BYU_BRANCHES that are not on main. The last column lists the branches (of
those read) whose history holds the commit. Both clones need these remote branches fetched. Co-author trailers
keep names only (no e-mail addresses). clean.py applies: commits of sessions left out are not listed; the
subjects of the two sessions kept as a row only are not reproduced, and of their byu-vcl commits only those that
changed the manuscript, SI, figures or response letter (MANUSCRIPT_PATHS) are listed.
"""
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clean as cl  # noqa: E402

FMT = "%H%x1f%aI%x1f%an%x1f%cn%x1f%s%x1f%(trailers:key=Co-authored-by,valueonly,separator=%x3b)%x1e"
SINCE = "2025-01-01"
# The issue 185 branches of the sessions in the record; the two kept as a row only are REPLACED_BRANCHES.
BYU_BRANCHES = ["origin/claude/issue-185-20260819-2129", "origin/claude/issue-185-20260820-0543",
                "origin/claude/issue-185-20261127-1859", "origin/claude/issue-185-20261229-1917"]
REPLACED_BRANCHES = BYU_BRANCHES[2:]
# AC-BO commits those two sessions pushed to the revision branch: claude[bot], inside the sessions' windows.
REPLACED_WINDOWS = [("2026-11-27T18:59:00Z", "2026-11-27T20:40:00Z"), ("2026-12-29T19:16:00Z", "2026-12-29T19:35:00Z")]
MANUSCRIPT_PATHS = re.compile(r"^docs/bo-hackathon-submission/(?:manuscript|patches|esi|figures|toc|response|das|ai-history)/"
                              r"|^docs/bo-hackathon-submission/(?:point-by-point-check|reference-check)\.md$")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def branch_map(repo, branches):
    """sha -> the branches (without "origin/") whose history holds it."""
    out = {}
    for b in branches:
        for sha in git(repo, "rev-list", b).split():
            out.setdefault(sha, []).append(b.split("/", 1)[1])
    return out


def replaced(repo, sha, date, author, byu):
    if byu:
        return True
    return author == "claude[bot]" and any(a <= date.replace("+00:00", "Z") <= b for a, b in REPLACED_WINDOWS)


def rows(repo, revs, flags, on, byu=False, replaced_set=frozenset()):
    seen = set()
    for rec in git(repo, "log", "--since=" + SINCE, "--format=" + FMT, *revs).split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, date, author, committer, subject, co = rec.split("\x1f")
        if sha in seen or sha.startswith(cl.DROP_COMMITS):
            continue
        seen.add(sha)
        co = ";".join(re.sub(r"\s*<[^>]*>", "", c).strip() for c in co.split(";") if c.strip())
        clean = lambda s: cl.text(s).replace("\t", " ").replace("\n", " ")
        if sha.startswith(cl.OMIT_COMMIT_MESSAGE):
            subject = cl.OMITTED
        if (byu and sha in replaced_set) or (not byu and replaced(repo, sha, date, author, False)):
            if byu and not any(MANUSCRIPT_PATHS.search(f) for f in git(repo, "show", "--name-only", "--format=", sha).split("\n")):
                continue
            subject = cl.REPLACED_TEXT
        yield [sha, date, clean(author), clean(committer), clean(subject), clean(co)] + [
            str(int(sha in f)) for f in flags] + [";".join(sorted(on.get(sha, [])))]


def main(acbo, byu, out):
    acbo_br = [b for b in git(acbo, "branch", "-r", "--format=%(refname:short)").split() if not b.endswith("/HEAD")
               and b != "origin"]
    a_main = set(git(acbo, "rev-list", "origin/main").split())
    a_rev = set(git(acbo, "rev-list", "origin/copilot/address-dd-reviewer-feedback").split())
    b_br = BYU_BRANCHES
    b_rep = set()
    for b in REPLACED_BRANCHES:
        b_rep |= set(git(byu, "rev-list", b, "--not", "origin/main").split())
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("repo\tsha\tauthor_date\tauthor\tcommitter\tsubject\tcoauthor_names\ton_main\ton_revision\t"
                 "branches\n")
        n = 0
        for r in rows(acbo, acbo_br, [a_main, a_rev], branch_map(acbo, acbo_br)):
            fh.write("\t".join(["AC-BO-Hackathon/ac-bo-hackathon.github.io"] + r) + "\n")
            n += 1
        m = 0
        for r in rows(byu, b_br + ["--not", "origin/main"], [set(), set()], branch_map(byu, b_br), True, b_rep):
            fh.write("\t".join(["vertical-cloud-lab/byu-vcl"] + r) + "\n")
            m += 1
    print(f"AC-BO: {n} commits on {len(acbo_br)} branches; byu-vcl: {m} commits on {len(b_br)} issue 185 branches")


def reclean(path):
    """clean.py's rules applied again to the author, committer, subject and co-author columns. They leave clean
    text unchanged, so only a new or changed rule changes a row."""
    lines = open(path, encoding="utf-8", newline="").read().split("\n")
    out, n = lines[:1], 0
    for line in lines[1:]:
        f = line.split("\t")
        if len(f) > 7:
            new = f[:3] + [cl.text(x).replace("\t", " ").replace("\n", " ") for x in f[3:7]] + f[7:]
            n += new != f
            line = "\t".join(new)
        out.append(line)
    open(path, "w", encoding="utf-8", newline="").write("\n".join(out))
    print(f"{path}: {n} rows changed")


if __name__ == "__main__":
    if sys.argv[1:2] == ["reclean"]:
        reclean(sys.argv[2])
    else:
        main(*sys.argv[1:4])
