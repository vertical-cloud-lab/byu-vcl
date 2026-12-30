"""ORC session 427-52681185319: fetch3h.sh (427-51741765495's) for every pack of the session, in order. For each pack
in PACKS: wait for ROOT/<pack>/joblog (the pack's Slurm log name, written at submit), then copy each bundle the log
reports as packed ("packed <base>: ...") to ROOT/<pack>/bundles/ with up to 4 scp streams, none while the runner has
less than FREE_GB free; remembers what it fetched in fetched.txt, so a bundle deleted after upload isn't fetched again.
When the pack's MANIFEST.csv exists on ORC and every bundle in it is here or was fetched, copy MANIFEST.csv and
problems.txt, write "fetched all" to ROOT/<pack>/fetch.log, and go on to the next pack. A failed pack ("Traceback" or
"Error" in its log) is reported and skipped.
  python fetch7.py ROOT pack7a,pack7b,...  [FREE_GB=16]"""
import csv, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
root, packs = sys.argv[1], sys.argv[2].split(",")
FREE = float(os.environ.get("FREE_GB", "16"))
R = "vcl_hpc/runs/427-52681185319"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
def orc(cmd):
    r = subprocess.run(["ssh", "orc", f"bash -lc 'echo __B__; {cmd}'"], capture_output=True, text=True)
    out = ANSI.sub("", r.stdout)
    return out.split("__B__", 1)[1].strip().splitlines() if "__B__" in out else []
def free_gb():
    st = os.statvfs("/"); return st.f_bavail * st.f_frsize / 1e9
def log(p, msg):
    with open(f"{root}/{p}/fetch.log", "a") as fh: fh.write(time.strftime("%H:%M:%S ") + msg + "\n")
def get(p, f):
    dst = f"{root}/{p}/bundles/{f}"
    r = subprocess.run(["scp", "-q", f"orc:{R}/{p}/bundles/{f}", dst + ".part"])
    if r.returncode == 0:
        os.rename(dst + ".part", dst)
        with open(f"{root}/{p}/fetched.txt", "a") as fh: fh.write(f + "\n")
        return f, True
    return f, False
for p in packs:
    os.makedirs(f"{root}/{p}/bundles", exist_ok=True)
    while not os.path.exists(f"{root}/{p}/joblog"):
        time.sleep(20)
    jl = open(f"{root}/{p}/joblog").read().strip()
    log(p, f"fetching {p} ({jl})")
    while True:
        lines = orc(f"grep -E \"^packed |Traceback|Error|^done at|^list:\" ~/{R}/{jl} 2>/dev/null; "
                    f"test -f ~/{R}/{p}/MANIFEST.csv && echo MANIFEST_READY; "
                    f"cd ~/{R}/{p}/bundles 2>/dev/null && ls *.tar.zst 2>/dev/null")
        bad = [x for x in lines if "Traceback" in x or "Error" in x or "not in the inventory" in x or "differs from keep" in x]
        if bad:
            log(p, "the pack failed: " + "; ".join(bad)[:300])
            break
        bases = [m.group(1) for x in lines for m in [re.match(r"^packed ([^:]+):", x)] if m]
        files = [x for x in lines if x.endswith(".tar.zst")]
        have = set(open(f"{root}/{p}/fetched.txt").read().split()) if os.path.exists(f"{root}/{p}/fetched.txt") else set()
        ready = [f for f in files if any(f == b + ".tar.zst" or f.startswith(b + ".part") for b in bases)]
        missing = [f for f in ready if f not in have and not os.path.exists(f"{root}/{p}/bundles/{f}")]
        if missing and free_gb() > FREE + 5:
            n = max(1, min(4, int((free_gb() - FREE) // 5.5)))
            with ThreadPoolExecutor(n) as ex:
                for f, ok in ex.map(lambda f: get(p, f), missing[:n]):
                    log(p, ("fetched " if ok else "FAILED ") + f)
            continue
        if "MANIFEST_READY" in lines and not missing:
            subprocess.run(["scp", "-q", f"orc:{R}/{p}/MANIFEST.csv", f"orc:{R}/{p}/problems.txt", f"{root}/{p}/"])
            names = {r["file"].split("/")[-1] for r in csv.DictReader(open(f"{root}/{p}/MANIFEST.csv")) if r["kind"] == "bundle"}
            have = set(open(f"{root}/{p}/fetched.txt").read().split()) if os.path.exists(f"{root}/{p}/fetched.txt") else set()
            if names <= have:
                log(p, f"fetched all of {p}: {len(names)} bundles")
                break
            log(p, f"manifest lists {len(names - have)} bundles not fetched yet")
        time.sleep(30)
