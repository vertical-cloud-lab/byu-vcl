#!/usr/bin/env python3
"""Export the commits the AI history needs, with their AI trailers, to data/commits.tsv.

  python3 -I export_commits.py AC-BO-CLONE BYU-VCL-CLONE data/commits.tsv

AC-BO-Hackathon/ac-bo-hackathon.github.io: every commit on every branch, with whether it is in the history of
main and of the revision branch (PR 171, copilot/address-dd-reviewer-feedback). byu-vcl: the commits of the
issue 185 branches (claude/issue-185-*) that are not on main, with whether each is in the history of the
upload-set branch (claude/issue-185-20261229-2353, this pull request). Both clones need every remote branch
fetched. Co-author trailers keep names only (no e-mail addresses); subjects get the same removals as the
conversation records.
"""
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import redact  # noqa: E402

FMT = "%H%x1f%aI%x1f%an%x1f%cn%x1f%s%x1f%(trailers:key=Co-authored-by,valueonly,separator=%x3b)%x1e"
UPLOAD_BRANCH = "origin/claude/issue-185-20261229-2353"


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def rows(repo, revs, flags):
    seen = set()
    for rec in git(repo, "log", "--format=" + FMT, *revs).split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, date, author, committer, subject, co = rec.split("\x1f")
        if sha in seen:
            continue
        seen.add(sha)
        co = ";".join(re.sub(r"\s*<[^>]*>", "", c).strip() for c in co.split(";") if c.strip())
        clean = lambda s: redact.text(s).replace("\t", " ").replace("\n", " ")
        yield [sha, date, clean(author), clean(committer), clean(subject), clean(co)] + [
            str(int(sha in f)) for f in flags]


def main(acbo, byu, out):
    acbo_br = [b for b in git(acbo, "branch", "-r", "--format=%(refname:short)").split() if not b.endswith("/HEAD")
               and b != "origin"]
    a_main = set(git(acbo, "rev-list", "origin/main").split())
    a_rev = set(git(acbo, "rev-list", "origin/copilot/address-dd-reviewer-feedback").split())
    b_br = [b for b in git(byu, "branch", "-r", "--format=%(refname:short)").split()
            if b.startswith("origin/claude/issue-185-")]
    b_up = set(git(byu, "rev-list", UPLOAD_BRANCH).split())
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("repo\tsha\tauthor_date\tauthor\tcommitter\tsubject\tcoauthor_names\ton_main\ton_revision\ton_upload_set\n")
        n = 0
        for r in rows(acbo, acbo_br, [a_main, a_rev, set()]):
            fh.write("\t".join(["AC-BO-Hackathon/ac-bo-hackathon.github.io"] + r) + "\n")
            n += 1
        m = 0
        for r in rows(byu, b_br + ["--not", "origin/main"], [set(), set(), b_up]):
            fh.write("\t".join(["vertical-cloud-lab/byu-vcl"] + r) + "\n")
            m += 1
    print(f"AC-BO: {n} commits on {len(acbo_br)} branches; byu-vcl: {m} commits on {len(b_br)} issue 185 branches")


if __name__ == "__main__":
    main(*sys.argv[1:4])
