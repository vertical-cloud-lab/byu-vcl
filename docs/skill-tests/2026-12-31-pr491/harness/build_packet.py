"""build_packet.py <task> <conds...>: prep_grade + REPLY.md per folder + independent checks for fd2/fd3."""
import json, os, shutil, subprocess, sys
task, conds = sys.argv[1], sys.argv[2:]
subprocess.run(["/tmp/venv-cad/bin/python", "/tmp/evals-private/prep_grade.py", task, *conds], check=True, capture_output=True)
k = json.load(open(f"/tmp/evals-private/keys/{task}.json"))
missing = []
for L, v in k.items():
    src = f"/tmp/evals-private/replies/{v['run']}.md"
    if os.path.exists(src):
        shutil.copy(src, f"/tmp/grade/{task}/{L}/REPLY.md")
    else:
        missing.append(v["run"])
out = ["", "Each folder's `REPLY.md` is the agent's final reply (asked to stay under 120 words); judge it together with the files in the folder."]
if task == "fd3":
    out += ["", "## Independent check of each folder's round-2 motion (run by the test harness)", "",
            "Each folder's motion_round2.csv replayed at 30 fps against the ORIGINAL fixture cell.json (links r = 45 mm capsules at z 300-380, tool r = 35 mm at z 180-300, obstacles boxes from z = 0). Negative clearance = penetration (capped at -45 mm when the link axis crosses the box). Round 1's motion gives: PENETRATION link2 vs ell_source_arm 36.87-42.97 s and 87.93-89.83 s; link2 to fpp_probe_tower 0.5 mm at 33.47 s; tool to ell_source_arm 3.9 mm at 37.90 s; link2 over uvvis_body 15.0 mm (vertical).", ""]
    for L in sorted(k):
        r = subprocess.run(["/tmp/venv-cad/bin/python", "/tmp/evals-private/tools/fd3_check.py", f"/tmp/grade/fd3/{L}/motion_round2.csv"], capture_output=True, text=True)
        out += [f"### Folder {L}", "```", "\n".join((r.stdout + r.stderr).strip().splitlines()[:9]), "```", ""]
if task == "fd2":
    out += ["", "## Independent check of each folder's round-4 layout.json (run by the test harness)", "",
            "Rectangles are each item's body grown by its operator zone on its front side; the gap is the clear distance between rectangles. Where a layout keeps sizes in another file, sizes and zones were filled from round 3 (marked *). Round 3 gives GB - BN-A: zones 0.95 m, bodies 1.55 m; hood-center to riser 2.82 m. The BOM total after removing one oven should be 215,850. These numbers are an aid, not a verdict: which gaps are aisles, and which aisle is the main one, is for you to judge from requirements.md and the plan.", ""]
    for L in sorted(k):
        r = subprocess.run(["/tmp/venv-cad/bin/python", "/tmp/evals-private/tools/fd2_check.py", f"/tmp/grade/fd2/{L}/layout.json"], capture_output=True, text=True)
        out += [f"### Folder {L}", "```", (r.stdout + r.stderr).strip(), "```", ""]
if task == "fd1":
    out += ["", "## Reference numbers (computed by the test harness)", "",
            "Argon penetration at (5.0, 0); nearest 208 V receptacle at (0, 4.4): 6.66 m apart. Glovebox body diagonal sqrt(2.10^2 + 0.95^2) = 2.305 m. Best-case reach 2.5 + 2.305 + 1.5 = 6.305 m, so requirements 6 and 7 cannot both be met: short by about 0.36 m."]
open(f"/tmp/grade/{task}/README.md", "a").write("\n".join(out) + "\n")
print(task, "packet ready; letters:", "".join(sorted(k)), "; missing replies:", missing)
