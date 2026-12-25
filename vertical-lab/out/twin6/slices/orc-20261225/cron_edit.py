# Replace the saas_orc and saas_max lines of a crontab (read from argv[1]) with lines that call submit_except.sh,
# leaving every other line byte for byte. Writes the new crontab to argv[2].
import re, sys
src, dst, stamp = sys.argv[1], sys.argv[2], sys.argv[3]
S = "r6c_vertical_parallel_saasbo_generous_s7 r6c_vertical_parallel_saasbo_generous_s10"
M = ("r6c_vertical_parallel_saasbo_generous_s7_saas_max_h-0.25 r6c_vertical_parallel_saasbo_generous_s7_saas_max_h-1.0 "
     "r6c_vertical_parallel_saasbo_generous_s10_saas_max_h-0.25 r6c_vertical_parallel_saasbo_generous_s10_saas_max_h-1.0")
W = "~/vcl_hpc/runs/427-51705904394/submit_except.sh"
want = {"twin6-saas_orc": ("saas_orc", S), "twin6-saas_max": ("saas_max", M)}
lines = open(src).read().split("\n")
out, done = [], set()
for ln in lines:
    m = re.search(r"# (twin6-saas_(?:orc|max))$", ln)
    if m and m.group(1) in want and not ln.lstrip().startswith("#"):
        tag = m.group(1); plan, ids = want[tag]
        old = f"bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/{plan}.json claude/issue-557-20261209-2227"
        assert ln.count(old) == 1, (tag, ln)
        out.append(f"# {stamp} (PR 427, ORC session 427-51705904394): {plan}'s line, leaving out the runs that raise LinAlgError "
                   f"(it called orc.sh submit twin out/twin6/slices/{plan}.json; the old crontab is "
                   f"~/vcl_hpc/runs/427-51705904394/crontab_before_{stamp}.txt)")
        out.append(ln.replace(old, f"bash {W} {plan} {ids}"))
        done.add(tag)
    else:
        out.append(ln)
assert done == set(want), done
open(dst, "w").write("\n".join(out))
