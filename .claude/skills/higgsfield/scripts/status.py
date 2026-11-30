#!/usr/bin/env python3
"""Is the Higgsfield profile signed in, until when, and what does the page say about credits?

    ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/status.py [--wait SECONDS]'

Needs the browser up on a higgsfield.ai page (~/higgsfield/hf.sh start https://higgsfield.ai/).
Signed-in state and the session's expiry come from Clerk (window.Clerk), which is reliable.
The credit lines are a heuristic (short visible texts that mention credits), not a confirmed
selector, so read them rather than parsing them blindly. Prints no e-mail addresses.

--wait N polls for up to N seconds until the profile is signed in, e.g. while a person types
the e-mailed code with sign_in.py --code.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import CDP, redact  # noqa: E402

STATUS_JS = """(() => {
  const C = window.Clerk;
  if (!C || !C.loaded) return {clerk_loaded: false};
  const s = C.session;
  const iso = (d) => (d ? new Date(d).toISOString() : null);
  return {clerk_loaded: true, signed_in: !!C.user,
          session_status: s ? s.status : null,
          session_expires_at: s ? iso(s.expireAt) : null,
          session_last_active_at: s ? iso(s.lastActiveAt) : null,
          sign_in_status: C.client && C.client.signIn ? C.client.signIn.status : null};
})()"""

CREDITS_JS = """(() => {
  const seen = new Set(), out = [];
  for (const e of document.querySelectorAll('body *')) {
    if (e.children.length > 3) continue;
    const r = e.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const t = (e.innerText || '').trim().replace(/\\s+/g, ' ');
    if (!t || t.length > 80 || !/credit/i.test(t) || seen.has(t)) continue;
    seen.add(t);
    out.push({text: t, x: Math.round(r.left), y: Math.round(r.top)});
    if (out.length >= 15) break;
  }
  return out;
})()"""


def main(argv):
    wait = 0
    if "--wait" in argv:
        wait = float(argv[argv.index("--wait") + 1])
    cdp = CDP()
    cdp.wait_loaded(60)
    t0 = time.time()
    while True:
        st = cdp.eval(STATUS_JS)
        # Clerk loads a few seconds after the page on the Pi; don't report before it has.
        if st.get("clerk_loaded") and (st.get("signed_in") or time.time() - t0 >= wait):
            break
        if not st.get("clerk_loaded") and time.time() - t0 >= max(wait, 60):
            break
        time.sleep(2 if not st.get("clerk_loaded") else 5)
    print(json.dumps(st))
    if st.get("signed_in"):
        for c in cdp.eval(CREDITS_JS):
            c["text"] = redact(c["text"])
            print("credits?", json.dumps(c))
    return 0 if st.get("signed_in") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
