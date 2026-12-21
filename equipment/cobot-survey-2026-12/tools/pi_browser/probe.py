import sys, time; sys.path.insert(0, ".")
import cdp
c = cdp.CDP()
def st():
    return (c.eval("location.href"), c.eval("document.title"), c.eval("(performance.getEntriesByType('navigation')[0]||{}).responseStatus"))
url = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 700
cdp.omnibox_go(c, url)
time.sleep(4)
cdp.wander(3)
t0 = time.time()
# give a Cloudflare or other interstitial up to 40 s to clear by itself
while time.time() - t0 < 40:
    title = (c.eval("document.title") or "").lower()
    if not any(k in title for k in ("just a moment", "attention required", "verify", "checking", "access denied", "pardon")):
        break
    time.sleep(4)
h, t, s = st()
print(f"{s} | {t} | {h}")
print(cdp.redact(c.eval("document.body ? document.body.innerText : ''"))[:n].replace("\n", " | "))
