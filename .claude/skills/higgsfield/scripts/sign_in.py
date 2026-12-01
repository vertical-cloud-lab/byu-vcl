#!/usr/bin/env python3
"""Sign the persistent Higgsfield profile in with e-mail + password. One attempt, no retries.

    printf '%s\\n%s\\n' "$HIGGSFIELD_EMAIL" "$HIGGSFIELD_PASSWORD" |
      ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/sign_in.py'

Needs the browser up (~/higgsfield/hf.sh start https://higgsfield.ai/). Reads the e-mail and
password from stdin and types them as X keystrokes with xdotool. Before submitting it reads
each field back and compares it with what was meant. It prints only statuses, never either
value, and takes no screenshots.

Higgsfield signs in through Clerk. Its e-mail path always e-mails a 6-digit code first
("Continue with Email"), then offers "Continue with a password" on the code screen. So every
fresh sign-in also sends a code to the account's inbox, which this script ignores.

On a new device Clerk then asks for a second factor: a 6-digit e-mail code (the only second
factor this account has). The script stops there (exit 10) and leaves the browser on the code
screen. The code then goes in with --code: in a run, from Sterling's reply to a comment
(code_from_comment.py pipes it straight here), or from his own terminal:

    ssh -t "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/sign_in.py --code'

(prompts without echo; or pipe the code in on stdin). Codes expire 10 minutes after they are
sent (status.py prints code_expires_at). --code worked on its first real use, 2026-11-30.
Run interactively with `ssh -t` and no stdin, the main mode prompts for e-mail and password too.

Exit codes: 0 signed in (or already was); 2 bad input; 3 page not as expected;
10 Higgsfield wants a code or another step after the password (stop and ask a person);
11 Higgsfield showed an error (stop: don't retry, repeated failures can lock the account);
12 a human-verification checkbox is still waiting after the wait.
"""
import getpass
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import CDP, click, find, redact, type_secret, xdo  # noqa: E402

HOME_URL = "https://higgsfield.ai/"
EMAIL = "input[name='email']"
PASSWORD = "input[name='password']"
# The code field is a single <input> with opacity 0; the six boxes are drawn over it.
CODE = "input[name='code'][autocomplete='one-time-code']"

STATE_JS = """(() => {
  const C = window.Clerk;
  const s = C && C.client && C.client.signIn;
  const dialogs = [...document.querySelectorAll('[role=dialog], [role=alertdialog]')]
    .filter((d) => d.getBoundingClientRect().width > 0 && !/Cookie Notice/.test(d.innerText));
  return {clerk_loaded: !!(C && C.loaded), signed_in: !!(C && C.user),
          sign_in_status: s ? s.status : null,
          dialog: dialogs.map((d) => d.innerText).join('\\n')};
})()"""


def state(cdp):
    return cdp.eval(STATE_JS)


def wait_for(cdp, pred, timeout, step=0.5):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            v = pred()
        except RuntimeError:
            v = None
        if v:
            return v
        time.sleep(step)
    return None


def say(msg):
    print(redact(msg), flush=True)


CODE_BOX_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  if (!r.width) return null;
  const ox = window.screenX + (window.outerWidth - window.innerWidth) / 2;
  const oy = window.screenY + (window.outerHeight - window.innerHeight);
  return {x: Math.round(ox + r.left + r.width / 2), y: Math.round(oy + r.top + r.height / 2)};
}"""


def enter_code():
    if sys.stdin.isatty():
        code = getpass.getpass("6-digit code from the e-mail (not shown): ").strip()
    else:
        code = sys.stdin.readline().strip()
    if not (len(code) == 6 and code.isdigit()):
        say("need the 6-digit code")
        return 2
    cdp = CDP()
    if state(cdp)["signed_in"]:
        say("already signed in")
        return 0
    box = cdp.call_js(CODE_BOX_JS, CODE)
    if not box:
        say("no code field on the page: the sign-in has to be started again first")
        return 3
    from cdp import click_at
    click_at(box["x"], box["y"])
    time.sleep(0.3)
    xdo("key", "ctrl+a")
    xdo("key", "BackSpace")
    xdo("type", "--delay", "120", "--file", "-", data=code.encode())
    say("code entered")
    t0 = time.time()
    while time.time() - t0 < 45:
        time.sleep(1.0)
        try:
            st = state(cdp)
        except RuntimeError:
            continue
        if st["signed_in"]:
            say("SIGNED_IN")
            return 0
        low = (st["dialog"] or "").lower()
        if any(w in low for w in ("incorrect", "invalid", "expired", "too many", "wrong")):
            # The code screen draws each digit in its own box, so the dialog text can hold the
            # code. Mask every digit before printing it.
            msg = " | ".join(l.strip() for l in (st["dialog"] or "").splitlines() if l.strip())[:300]
            say("ERROR from Higgsfield: " + re.sub(r"\d", "#", msg))
            return 11
    if find(cdp, "button[type=submit]", "Continue"):
        click(cdp, "button[type=submit]", "Continue")
        if wait_for(cdp, lambda: state(cdp)["signed_in"], 30):
            say("SIGNED_IN")
            return 0
    st = state(cdp)
    say(f"not signed in after the code: Clerk status {st['sign_in_status']}")
    return 10


def main():
    if "--code" in sys.argv[1:]:
        return enter_code()
    if sys.stdin.isatty():
        email = input("Higgsfield e-mail: ").strip()
        password = getpass.getpass("Password (not shown): ")
    else:
        lines = sys.stdin.read().splitlines()
        if len(lines) < 2 or not lines[0].strip() or not lines[1]:
            say("need two lines on stdin: e-mail, then password")
            return 2
        email, password = lines[0].strip(), lines[1]

    cdp = CDP()
    if not cdp.eval("location.hostname").endswith("higgsfield.ai"):
        cdp.navigate(HOME_URL)
    if not wait_for(cdp, lambda: state(cdp)["clerk_loaded"], 60):
        say("Clerk did not load on the page")
        return 3
    if state(cdp)["signed_in"]:
        say("already signed in")
        return 0

    if find(cdp, "a", "Reject Advertising Cookies"):
        click(cdp, "a", "Reject Advertising Cookies")
        time.sleep(1.5)

    if not find(cdp, PASSWORD):
        if not find(cdp, EMAIL):
            if not click(cdp, "button", "Get started"):
                say("no 'Get started' button: page not as expected")
                return 3
            if not wait_for(cdp, lambda: find(cdp, EMAIL), 20):
                say("sign-in dialog did not open")
                return 3
        if not type_secret(cdp, EMAIL, email):
            say("e-mail did not type correctly; nothing submitted")
            return 3
        say("e-mail entered")
        # This e-mails a 6-digit code to the account. Clerk runs a Cloudflare Turnstile check
        # first; on this Pi it passed by itself, without a click, within about a minute.
        click(cdp, "button[type=submit]", "Continue with Email")
        say("clicked 'Continue with Email' (Higgsfield e-mails a code now; it is not needed)")
        if not wait_for(cdp, lambda: find(cdp, "button", "Continue with a password"), 180):
            if "Verify you are human" in (state(cdp)["dialog"] or "") or find(cdp, "#clerk-captcha"):
                say("human-verification check still showing after 3 minutes: stopping")
                return 12
            say("no 'Continue with a password' option appeared: stopping")
            return 3
        click(cdp, "button", "Continue with a password")
        if not wait_for(cdp, lambda: find(cdp, PASSWORD), 20):
            say("password field did not appear")
            return 3

    current = cdp.call_js("(sel) => { const e = document.querySelector(sel); return e ? e.value : null; }", EMAIL)
    if current != email:
        if not type_secret(cdp, EMAIL, email):
            say("e-mail field does not hold the right address; nothing submitted")
            return 3
    if not type_secret(cdp, PASSWORD, password):
        xdo("key", "ctrl+a")
        xdo("key", "BackSpace")
        say("password did not type correctly (field cleared); nothing submitted")
        return 3
    say("e-mail and password entered and checked")
    if not click(cdp, "button[type=submit]", "Continue"):
        say("no 'Continue' button")
        return 3
    say("submitted")

    t0 = time.time()
    while time.time() - t0 < 60:
        time.sleep(1.0)
        try:
            st = state(cdp)
        except RuntimeError:
            continue
        if st["signed_in"]:
            say("SIGNED_IN")
            return 0
        text = st["dialog"] or ""
        low = text.lower()
        if any(w in low for w in ("incorrect", "invalid", "wrong", "too many", "locked", "try again", "error")):
            say("ERROR from Higgsfield: " + " | ".join(l.strip() for l in text.splitlines() if l.strip())[:400])
            return 11
        if st["sign_in_status"] in ("needs_second_factor", "needs_client_trust", "needs_new_password"):
            say(f"NEEDS_CODE: Clerk sign-in status {st['sign_in_status']}; it has e-mailed a 6-digit code. "
                "The browser stays on the code screen: have whoever reads the inbox run sign_in.py --code")
            return 10
    st = state(cdp)
    say(f"no result after 60 s: Clerk status {st['sign_in_status']}, signed in {st['signed_in']}")
    return 10


if __name__ == "__main__":
    sys.exit(main())
