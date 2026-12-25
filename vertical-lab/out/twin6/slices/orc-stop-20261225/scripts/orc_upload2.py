"""Upload files to the lab's Box File Request or OneDrive Request-files link (upload-only), several per form
submission, in headless Chromium, and record per file what the service says it stored, read from the upload API's own
JSON responses: Box's SHA-1 and size (from the file entry its upload or commit call returns), OneDrive's size (its
upload-session PUT returns id and size only; no hash comes back through an upload-only link). The link is read from
BOX_ORC_UPLOAD_LINK / ONEDRIVE_ORC_UPLOAD_LINK and never printed or logged.
  python orc_upload2.py box|onedrive OUT.jsonl BATCH_BYTES FILE [FILE ...]
One JSON line per file: name, bytes, sha256, local sha1 (Box) or quickXorHash (OneDrive), what the service reported,
hash_match / size_match, the batch it went in and its seconds."""
import hashlib, json, os, re, sys, time, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWT
sys.path.insert(0, str(Path(__file__).parent))
from qxh import qxh_file
which, out, batch_bytes = sys.argv[1], sys.argv[2], float(sys.argv[3])
files = [Path(a) for a in sys.argv[4:]]
MAXN = int(os.environ.get("UP_MAX_FILES", "25"))     # OneDrive's request page takes at most 30 files an upload
var = {"box": "BOX_ORC_UPLOAD_LINK", "onedrive": "ONEDRIVE_ORC_UPLOAD_LINK"}[which]
url = re.search(r"https://\S+", os.environ[var].replace("﻿", "")).group(0)
def local_hashes(p):
    h1, h2 = hashlib.sha1(), hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h1.update(b); h2.update(b)
    return h1.hexdigest(), h2.hexdigest()
def entries(o, acc):
    """dicts carrying a file name with a sha1 or size: Box's file entries."""
    if isinstance(o, dict):
        if isinstance(o.get("name"), str) and ("sha1" in o or "size" in o) and o.get("type", "file") == "file":
            acc.append(o)
        for v in o.values():
            entries(v, acc)
    elif isinstance(o, list):
        for v in o:
            entries(v, acc)
def batch(browser, ps, log, bno):
    recs = {}
    for p in ps:
        sha1, sha256 = local_hashes(p)
        r = dict(service=which, name=p.name, bytes=p.stat().st_size, sha256=sha256, batch=bno)
        if which == "box": r["sha1"] = sha1
        else: r["quickXorHash"] = qxh_file(p)
        recs[p.name] = r
    t0 = time.time()
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    got, sess, calls = [], {}, []
    def on_resp(r):
        try:
            m = r.request.method
            host = r.url.split("/")[2]
            if m not in ("POST", "PUT", "PATCH") or not any(h in host for h in ("box", "sharepoint", "microsoft", "live")):
                return
            shape = re.sub(r"personal/[^/]+", "personal/<owner>", re.sub(r"[A-Za-z0-9_!%-]{24,}", "<id>", r.url.split("?")[0].split("/", 3)[-1]))[:160]
            keys = []
            try:
                if "json" in r.headers.get("content-type", ""): keys = sorted(r.json())[:12]
            except Exception: pass
            calls.append(f"{m} {host} {shape} {r.status} {keys}")
            if which == "onedrive" and m == "POST" and "createUploadSession" in r.url:
                mm = re.search(r":/([^/]+):/(?:oneDrive\.)?createUploadSession", r.url.split("?")[0])
                nm = urllib.parse.unquote(mm.group(1)) if mm else None
                try:
                    u = r.json().get("uploadUrl")
                    if u:
                        sess[u.split("?")[0]] = nm
                        calls.append("uploadUrl " + re.sub(r"personal/[^/]+", "personal/<owner>", re.sub(r"[A-Za-z0-9_!%-]{24,}", "<id>", u.split("?")[0].split("/", 3)[-1]))[:160] + " name_ok=" + str(bool(nm) and any(nm.endswith(p.name) for p in ps)))
                except Exception:
                    pass
            if which == "onedrive" and m == "PUT" and r.status in (200, 201):
                cr = r.request.headers.get("content-range", "")
                try:
                    j = r.json()
                except Exception:
                    j = {}
                if not j.get("size"):
                    mm = re.match(r"bytes (\d+)-(\d+)/(\d+)", cr)
                    if mm and int(mm.group(2)) + 1 == int(mm.group(3)):
                        # the session's last range was accepted (201): the server holds all bytes of the declared total
                        j = dict(size=int(mm.group(3)), size_from="content-range of the completed session", id=None)
                nm = sess.get(r.url.split("?")[0])
                if nm is None:      # match on the session's item path if the host or API version differs
                    tail = re.search(r"items/[^?]+", r.url)
                    for k, v in sess.items():
                        if tail and k.endswith(tail.group(0)): nm = v
                got.append(dict(name=nm, size=j.get("size"), id=bool(j.get("id")), keys=sorted(j)[:8], status=r.status))
            if which == "box" and "json" in r.headers.get("content-type", ""):
                acc = []
                entries(r.json(), acc)
                for e in acc:
                    got.append(dict(name=e.get("name"), sha1=e.get("sha1"), size=e.get("size")))
        except Exception:
            pass
    page.on("response", on_resp)
    ok = False
    total = sum(p.stat().st_size for p in ps)
    err = ""
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=120000)
        page.wait_for_timeout(6000)
        page.locator("input[type=file]").first.set_input_files([str(p) for p in ps])
        page.wait_for_timeout(3000 + 200 * len(ps))
        if which == "box":
            done_cb = False
            for loc in (page.get_by_role("checkbox"), page.locator("input[type=checkbox]")):
                try:
                    if loc.count():
                        loc.first.click(timeout=5000); done_cb = True; break
                except Exception:
                    pass
            if not done_cb:
                page.get_by_text(re.compile("By checking this box", re.I)).first.click(timeout=5000)
            page.wait_for_timeout(1000)
            page.get_by_role("button", name=re.compile(r"^\s*submit\s*$", re.I)).first.click()
        else:
            for label, value in (("first name", "ORC"), ("last name", "byu-vcl")):
                bx = page.get_by_placeholder(re.compile(label, re.I))
                if bx.count() == 0: bx = page.get_by_label(re.compile(label, re.I))
                if bx.count(): bx.first.fill(value)
            page.get_by_role("button", name=re.compile(r"^\s*upload\s*$", re.I)).first.click()
        if os.environ.get("UP_WATCH"):
            t_end = time.time() + max(240, 120 + total / 1.5e6)
            last_pct, last_t = None, time.time()
            while time.time() < t_end:
                txt = page.evaluate("() => document.body.innerText")
                if re.search(r"success|submitted|thank|all done|files were sent|uploaded|complete", txt, re.I):
                    break
                mp = re.search(r"(\d+)%", txt)
                pct = mp.group(1) if mp else None
                if pct != last_pct:
                    last_pct, last_t = pct, time.time()
                elif time.time() - last_t > 240:
                    raise PWT(f"stalled at {pct}% for 4 minutes")
                page.screenshot(path=f"/tmp/up/watch_{which}.png")
                print("watch", time.strftime("%H:%M:%S"), "PUTs", sum(1 for c in calls if c.startswith("PUT")), re.sub(r"\s+", " ", txt)[:160], flush=True)
                page.wait_for_timeout(30000)
        page.wait_for_function("() => /success|submitted|thank|all done|files were sent|uploaded|complete/i.test(document.body.innerText)",
                               timeout=int(max(240, 120 + total / 1.5e6) * 1000))
        page.wait_for_timeout(5000)
        ok = True
    except PWT as e:
        ok = False; err = str(e).splitlines()[0][:160]
    finally:
        try: page.screenshot(path=f"/tmp/up/last2_{which}.png")
        except Exception: pass
        ctx.close()
    secs = round(time.time() - t0, 1)
    for nm, r in recs.items():
        mine = [g for g in got if g.get("name") and (g["name"] == nm or g["name"].endswith(nm) or g["name"].startswith(nm.rsplit(".tar.zst", 1)[0]))]
        r["page_done"] = ok
        r["service_reported"] = mine[-2:]
        r["renamed"] = any(g["name"] != nm for g in mine)
        if which == "box":
            r["hash_match"] = any(g.get("sha1") == r["sha1"] for g in mine)
        else:
            r["hash_match"] = None      # no hash comes back through the upload-only link
        r["size_match"] = any(str(g.get("size")) == str(r["bytes"]) for g in mine)
        r["batch_seconds"] = secs; r["batch_files"] = len(ps); r["error"] = err
        if os.environ.get("UP_DEBUG"): r["calls"] = calls[-30:]
        r["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        log.write(json.dumps(r) + "\n")
    log.flush()
    n_ok = sum(1 for r in recs.values() if (r["hash_match"] if which == "box" else r["size_match"]))
    print(f"{which} batch {bno}: {len(ps)} files {total/1e6:.1f} MB page_done={ok} verified={n_ok}/{len(ps)} "
          f"({'SHA-1' if which == 'box' else 'size'}) {secs} s, calls={len(calls)} {err}", flush=True)
    return recs
with sync_playwright() as pw, open(out, "a") as log:
    b = pw.chromium.launch()
    cur, size, bno = [], 0, 0
    for f in files + [None]:
        if f is None or (cur and (size + f.stat().st_size > batch_bytes or len(cur) >= MAXN)):
            if cur:
                bno += 1
                recs = batch(b, cur, log, bno)
                left = [p for p in cur if not (recs[p.name]["hash_match"] if which == "box" else recs[p.name]["size_match"])]
                if left:
                    bno += 1
                    print(f"retrying {len(left)} file(s)", flush=True)
                    batch(b, left, log, bno)
            cur, size = [], 0
        if f is not None:
            cur.append(f); size += f.stat().st_size
    b.close()
