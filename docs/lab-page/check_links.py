"""Check every external link on the lab page, and the page's text rules.

    python3 docs/lab-page/check_links.py            # docs/index.html
    python3 docs/lab-page/check_links.py --offline  # text rules only

- DOIs (https://doi.org/...): registered, via https://doi.org/api/handles/
  (publishers often answer scripts with 403, so the handle API is the check).
- YouTube (youtu.be, youtube.com/watch): answers YouTube's oEmbed endpoint,
  so the video exists and can be embedded. Embedded players (data-id) too.
- github.com links: through the API with `gh` when it's available (repos,
  issues, PRs, commits, files at a ref, and #issuecomment anchors, each
  checked to belong to the thread it links), otherwise a plain GET.
- Everything else: GET, following redirects; 2xx or 3xx passes.
- Text rules: no em or en dashes in the visible text, every tag closed.

Exits 1 if anything fails. Standard library only (plus `gh` if present).
"""

import argparse
import html
import html.parser
import json
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

INDEX = pathlib.Path(__file__).resolve().parent.parent / "index.html"
UA = {"User-Agent": "lab-page-link-check/1.0"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Walker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.text, self.links, self.yt = [], [], [], set(), set()
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))
        if tag in ("script", "style"):
            self.skip += 1
        for k in ("href", "src"):
            v = a.get(k) or ""
            if re.match(r"https?://", v):
                self.links.add(html.unescape(v))
        if a.get("data-id"):
            self.yt.add(a["data-id"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in ("script", "style"):
            self.skip -= 1
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append(f"line {self.getpos()[0]}: </{tag}> does not close <{self.stack[-1][0] if self.stack else '-'}>")
            # Recover: pop to the matching tag if there is one.
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break
            return
        self.stack.pop()

    def handle_data(self, data):
        if not self.skip:
            self.text.append((self.getpos()[0], data))

    def handle_comment(self, data):
        pass


def get(url, method="GET", timeout=30):
    req = urllib.request.Request(url, headers=UA, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(200_000) if method == "GET" else b""
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:  # noqa: BLE001
        return None, str(e).encode()


def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    return p.returncode == 0, (json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None)


def check_doi(url):
    doi = urllib.parse.unquote(url.split("doi.org/", 1)[1])
    code, body = get("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/"))
    try:
        ok = code == 200 and json.loads(body).get("responseCode") == 1
    except ValueError:
        ok = False
    return ok, f"DOI {doi}: {'registered' if ok else f'not registered (HTTP {code})'}"


def check_youtube(vid):
    code, body = get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={vid}"))
    title = ""
    if code == 200:
        try:
            title = json.loads(body).get("title", "")[:60]
        except ValueError:
            pass
    return code == 200, f"YouTube {vid}: {'ok, ' + title if code == 200 else f'oEmbed HTTP {code}'}"


def check_github(url):
    u = urllib.parse.urlparse(url)
    parts = [p for p in u.path.split("/") if p]
    if not shutil.which("gh") or len(parts) < 2 or u.netloc != "github.com":
        code, _ = get(url)
        return bool(code and code < 400), f"{url}: HTTP {code}"
    owner, repo = parts[0], parts[1]
    if len(parts) == 1 or repo in ("orgs",):
        code, _ = get(url)
        return bool(code and code < 400), f"{url}: HTTP {code}"
    if len(parts) == 1:
        ok, _ = gh(f"users/{owner}")
        return ok, f"{url}: {'ok' if ok else 'missing'}"
    base = f"repos/{owner}/{repo}"
    if len(parts) == 2:
        ok, _ = gh(base)
    elif parts[2] in ("issues", "pull") and len(parts) >= 4:
        ok, d = gh(f"{base}/issues/{parts[3]}")
        m = re.match(r"issuecomment-(\d+)", u.fragment or "")
        if ok and m:
            ok2, c = gh(f"{base}/issues/comments/{m.group(1)}")
            ok = ok2 and c and c.get("issue_url", "").endswith(f"/issues/{parts[3]}")
    elif parts[2] == "commit" and len(parts) >= 4:
        ok, _ = gh(f"{base}/commits/{parts[3]}")
    elif parts[2] in ("blob", "tree") and len(parts) >= 4:
        ref, path = parts[3], "/".join(parts[4:])
        ok, _ = gh(f"{base}/contents/{urllib.parse.quote(path)}?ref={ref}") if path else gh(f"{base}/commits/{ref}")
    else:
        code, _ = get(url)
        ok = bool(code and code < 400)
    return bool(ok), f"{url}: {'ok' if ok else 'not found'}"


# Hosts that answer every script with 403 or a login wall; reported, not failed.
REFUSE_SCRIPTS = {"scholar.google.com", "www.linkedin.com"}
REPO_ROOT = INDEX.parent.parent


def check(url):
    u = urllib.parse.urlparse(url)
    m = re.match(r"/vertical-cloud-lab/byu-vcl/(?:blob|tree)/main/(.+)", u.path)
    if u.netloc == "github.com" and m and (REPO_ROOT / urllib.parse.unquote(m.group(1))).exists():
        ok, msg = check_github(url)
        return True, msg if ok else f"{url}: not on main yet, but in this checkout (fine if this change adds it)"
    if u.netloc in REFUSE_SCRIPTS:
        code, _ = get(url)
        return True, f"{url}: HTTP {code} (this host refuses scripts; check by hand)"
    if "doi.org/" in url:
        return check_doi(url)
    m = re.match(r"https://(?:youtu\.be/|www\.youtube\.com/watch\?v=)([\w-]{11})", url)
    if m:
        return check_youtube(m.group(1))
    if urllib.parse.urlparse(url).netloc == "github.com":
        return check_github(url)
    code, _ = get(url)
    if code in (403, 405, 429, 999):  # sites that refuse scripts; retry as HEAD, else report
        code2, _ = get(url, method="HEAD")
        code = code2 or code
    return bool(code and code < 400), f"{url}: HTTP {code}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true", help="text rules only, no network")
    ap.add_argument("--index", default=str(INDEX))
    a = ap.parse_args()
    src = pathlib.Path(a.index).read_text(encoding="utf-8")
    w = Walker()
    w.feed(src)
    w.close()
    bad = list(w.errors)
    if w.stack:
        bad += [f"<{t}> opened on line {n} is never closed" for t, n in w.stack if t not in ("html", "body", "head")]
    for n, t in w.text:
        for ch, name in (("—", "em dash"), ("–", "en dash")):
            if ch in t:
                bad.append(f"line {n}: {name} in {t.strip()[:70]!r}")
    print(f"Tags: {'ok' if not w.errors and not w.stack else 'problems'}; dashes: "
          f"{'none' if not any('dash' in b for b in bad) else 'found'}")
    if not a.offline:
        targets = sorted(w.links)
        with ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(check, targets))
            results += list(ex.map(check_youtube, sorted(w.yt)))
        kinds = {"doi": 0, "youtube": 0, "github": 0, "other": 0}
        for (ok, msg), url in zip(results, targets + [f"yt:{v}" for v in sorted(w.yt)]):
            k = "doi" if "doi.org" in url else "youtube" if ("youtu" in url or url.startswith("yt:")) else "github" if "github.com" in url else "other"
            kinds[k] += 1
            if not ok:
                bad.append(msg)
            elif "check by hand" in msg or "not on main yet" in msg:
                print("  NOTE", msg)
        print(f"{len(results)} external checks: {kinds['doi']} DOIs, {kinds['youtube']} YouTube, "
              f"{kinds['github']} GitHub, {kinds['other']} other; {sum(1 for ok, _ in results if not ok)} failed")
    for b in bad:
        print("  FAIL", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
