"""Flatten all org issues/PRs/comments/commits into one table."""
import json, glob, os
import pandas as pd
rows = []
# A fork's commit list is mostly upstream history: keep only commits authored after the fork was made.
FORKED = {r["name"]: r["created_at"] for r in json.load(open("/tmp/util/gh/repos.json")) if r.get("fork")}
for f in glob.glob("/tmp/util/gh/*.json"):
    repo = os.path.basename(f)[:-5]
    if repo == "repos": continue
    d = json.load(open(f))
    issues = {i["number"]: i for i in d.get("issues", []) if isinstance(i, dict) and "number" in i}
    for i in issues.values():
        rows.append(dict(repo=repo, kind="pr" if "pull_request" in i else "issue", number=i["number"], title=i["title"],
                         created=i["created_at"], author=(i.get("user") or {}).get("login"), body=i.get("body") or "",
                         url=i["html_url"], closed=i.get("closed_at"), merged=(i.get("pull_request") or {}).get("merged_at")))
    for c in d.get("issue_comments", []):
        if not isinstance(c, dict): continue
        num = int(c["issue_url"].rsplit("/", 1)[1])
        it = issues.get(num, {})
        rows.append(dict(repo=repo, kind="comment", number=num, title=it.get("title", ""), created=c["created_at"],
                         author=(c.get("user") or {}).get("login"), body=c.get("body") or "", url=c["html_url"],
                         updated=c.get("updated_at")))
    for c in d.get("review_comments", []):
        if not isinstance(c, dict): continue
        num = int(c["pull_request_url"].rsplit("/", 1)[1])
        it = issues.get(num, {})
        rows.append(dict(repo=repo, kind="review_comment", number=num, title=it.get("title", ""), created=c["created_at"],
                         author=(c.get("user") or {}).get("login"), body=c.get("body") or "", url=c["html_url"]))
    for c in d.get("commits", []):
        if not isinstance(c, dict) or "commit" not in c: continue
        if repo in FORKED and c["commit"]["author"]["date"] < FORKED[repo]: continue
        rows.append(dict(repo=repo, kind="commit", number=None, title=c["commit"]["message"].split("\n")[0],
                         created=c["commit"]["author"]["date"], author=(c.get("author") or {}).get("login") or c["commit"]["author"]["name"],
                         body=c["commit"]["message"], url=c["html_url"]))
df = pd.DataFrame(rows)
df["created"] = pd.to_datetime(df["created"], utc=True)
df.to_pickle("/tmp/util/corpus.pkl")
print(df.groupby(["repo", "kind"]).size().unstack(fill_value=0))
print("total", len(df), "chars", df.body.str.len().sum())
print(df.author.value_counts().head(25))
