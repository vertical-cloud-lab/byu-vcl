import json, subprocess, sys
name = sys.argv[1]
def gh(path):
    r = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True)
    if r.returncode: return {"error": r.stderr[-300:]}
    out = []
    for p in json.loads(r.stdout): out.extend(p if isinstance(p, list) else [p])
    return out
res = {k: gh(p) for k, p in [("issues", f"repos/vertical-cloud-lab/{name}/issues?state=all&per_page=100"),
                             ("issue_comments", f"repos/vertical-cloud-lab/{name}/issues/comments?per_page=100"),
                             ("review_comments", f"repos/vertical-cloud-lab/{name}/pulls/comments?per_page=100")]}
res["commits"] = []
json.dump(res, open(f"/tmp/util/gh/{name}.json", "w"))
print(name, {k: len(v) if isinstance(v, list) else v for k, v in res.items()})
