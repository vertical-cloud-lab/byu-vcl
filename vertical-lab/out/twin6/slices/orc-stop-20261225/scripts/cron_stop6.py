import os, subprocess, sys, time, hashlib
S = os.path.expanduser("~/vcl_hpc/runs/427-51741765495")
os.makedirs(S, exist_ok=True)
when = time.strftime("%Y%m%dT%H%MZ", time.gmtime())
old = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=True).stdout
bk = f"{S}/crontab_before_{when}.txt"
open(bk, "w").write(old)
open(os.path.expanduser(f"~/vcl_hpc/logs/crontab_before_{when}_pr427-51741765495.txt"), "w").write(old)
plans = ["tier1b_orc", "bound_max", "decade_pkgfn3", "decade_bofn3", "saas_orc", "saas_max"]
out, n = [], 0
for line in old.splitlines():
    tag = next((p for p in plans if line.rstrip().endswith(f"# twin6-{p}")), None)
    if tag and not line.lstrip().startswith("#"):
        out.append(f"# {when} (PR 427, ORC session 427-51741765495): {tag} stopped for issue 591's planner bugs; "
                   f"its saves are kept (crontab before: ~/vcl_hpc/runs/427-51741765495/crontab_before_{when}.txt)")
        out.append("#OFF " + line)
        n += 1
    else:
        out.append(line)
new = "\n".join(out) + "\n"
nf = f"{S}/crontab_new_{when}.txt"
open(nf, "w").write(new)
if n != 6:
    print("expected 6 lines, found", n, "- not installed"); sys.exit(1)
subprocess.run(["crontab", nf], check=True)
now = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=True).stdout
print("installed:", now == new, "commented:", n, "when:", when)
print("before sha256", hashlib.sha256(old.encode()).hexdigest()[:16], "after sha256", hashlib.sha256(new.encode()).hexdigest()[:16])
print("unchanged lines kept:", sum(1 for l in old.splitlines() if l in new.splitlines()), "of", len(old.splitlines()))
