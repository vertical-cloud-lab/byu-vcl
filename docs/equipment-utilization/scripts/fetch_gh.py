"""Fetch every issue, PR, issue comment and PR review comment in the vertical-cloud-lab org."""
import json, subprocess, sys, os, concurrent.futures as cf
OUT = sys.argv[1]
ORG = "vertical-cloud-lab"

def gh(path):
    r = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True)
    if r.returncode != 0:
        return {"error": r.stderr[-500:]}
    pages = json.loads(r.stdout)
    out = []
    for p in pages:
        out.extend(p if isinstance(p, list) else [p])
    return out

repos = gh(f"orgs/{ORG}/repos?per_page=100&type=all")
json.dump(repos, open(f"{OUT}/repos.json", "w"))
names = [r["name"] for r in repos]
print(len(names), "repos", flush=True)

def one(name):
    res = {}
    for key, path in [
        ("issues", f"repos/{ORG}/{name}/issues?state=all&per_page=100"),
        ("issue_comments", f"repos/{ORG}/{name}/issues/comments?per_page=100"),
        ("review_comments", f"repos/{ORG}/{name}/pulls/comments?per_page=100"),
        ("commits", f"repos/{ORG}/{name}/commits?per_page=100"),
    ]:
        res[key] = gh(path)
    json.dump(res, open(f"{OUT}/{name}.json", "w"))
    return name, {k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}

with cf.ThreadPoolExecutor(6) as ex:
    for name, counts in ex.map(one, names):
        print(name, counts, flush=True)
