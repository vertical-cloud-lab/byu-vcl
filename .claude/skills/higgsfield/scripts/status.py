#!/usr/bin/env python3
"""Is the Higgsfield profile signed in, until when, and how many credits are left?

    ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/status.py [--wait SECONDS] [--no-credits]'

Needs the browser up on a higgsfield.ai page (~/higgsfield/hf.sh start https://higgsfield.ai/).
Signed-in state and the session's expiry come from Clerk (window.Clerk). The credit balance and
the plan come from the account menu, which opens while the pointer is over the avatar at the top
right (clicking it opens the account's profile page instead) and closes again after about 2 s.
That menu also shows the account's username, so only the balance and the plan are printed.
Prints no e-mail addresses.

--wait N polls for up to N seconds until the profile is signed in, e.g. while a person types
the e-mailed code with sign_in.py --code. --no-credits skips the account menu.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import CDP, find, xdo  # noqa: E402

STATUS_JS = """(() => {
  const C = window.Clerk;
  if (!C || !C.loaded) return {clerk_loaded: false};
  const s = C.session;
  const si = C.client && C.client.signIn;
  const v = si && si.status === 'needs_second_factor' ? si.secondFactorVerification : null;
  const iso = (d) => (d ? new Date(d).toISOString() : null);
  return {clerk_loaded: true, signed_in: !!C.user,
          session_status: s ? s.status : null,
          session_expires_at: s ? iso(s.expireAt) : null,
          session_last_active_at: s ? iso(s.lastActiveAt) : null,
          sign_in_status: si ? si.status : null,
          // While a sign-in waits on the e-mailed code: when that code stops working.
          // It was sent 10 minutes before this.
          code_expires_at: v && v.status === 'unverified' ? iso(v.expireAt) : null};
})()"""

ACCOUNT_BUTTON = 'button[aria-label="Account menu"]'
# Confirmed 2026-11-30: the open menu is a [role=dialog] holding the username, the plan
# ("Plus Plan"), "Credits" / "1,210 left", "Top-up credits", ..., "Sign Out".
MENU_JS = """(() => {
  const m = [...document.querySelectorAll('[role=dialog], [role=menu]')].find((e) => /Sign Out/.test(e.innerText || ''));
  if (!m) return null;
  const t = m.innerText;
  const c = (t.match(/Credits\\s*([\\d,.]+)\\s+left/i) || [])[1];
  const p = (t.match(/^\\s*([A-Za-z][\\w ]*? Plan)\\s*$/m) || [])[1];
  return {credits_left: c ? Number(c.replace(/,/g, '')) : null, plan: p || null};
})()"""
# Over Chromium's tab strip: outside the page, so nothing on it is hovered.
PARK = ("1200", "20")


def credits(cdp):
    """Hover over the avatar, read the account menu, then move the pointer off the page."""
    b, t0 = None, time.time()
    while time.time() - t0 < 20:  # on a fresh load the header renders a moment after Clerk
        b = find(cdp, ACCOUNT_BUTTON)
        if b:
            break
        time.sleep(0.5)
    if not b:
        return {"credits_left": None, "plan": None, "note": "no account button on this page"}
    r = None
    try:
        for _ in range(2):
            xdo("mousemove", "--sync", *PARK)
            time.sleep(0.5)
            # Arrive with a small wiggle: a single jump onto the button didn't always open it.
            for dx, dy in ((0, 0), (2, 0), (-2, 1), (0, 0)):
                xdo("mousemove", "--sync", str(b["x"] + dx), str(b["y"] + dy))
                time.sleep(0.05)
            for _ in range(12):
                time.sleep(0.25)
                r = cdp.eval(MENU_JS)
                if r and r.get("credits_left") is not None:
                    return r
    finally:
        xdo("mousemove", "--sync", *PARK)
    return r or {"credits_left": None, "plan": None,
                "note": "the account menu did not open (it does on https://higgsfield.ai/; not on /asset/all)"}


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
    if st.get("signed_in") and "--no-credits" not in argv:
        print(json.dumps(credits(cdp)))
    return 0 if st.get("signed_in") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
