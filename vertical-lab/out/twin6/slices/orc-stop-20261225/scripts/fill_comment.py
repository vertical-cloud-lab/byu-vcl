"""Assemble the final tracking comment from the templates.  python fill_comment.py OUT.md VALUES.json
VALUES.json holds every placeholder (END, STOPLINE, KEEPN, KEEPGB, COPYLINE, BASE, TREE, ENDCHK, TASKROWS, KEEPTIME,
SAVESCSV, NEWESTCSV, G3GB, G3LINE, RESUMELINE, GATELINE, DATATABLE, ONLYORC, NOTES)."""
import json, re, sys
out, vals = sys.argv[1], json.load(open(sys.argv[2]))
parts = [open("/tmp/rec/final_template.md").read(), open("/tmp/rec/final_s1.md").read(),
         open("/tmp/rec/final_sections.md").read(), open("/tmp/rec/final_s4.md").read(),
         "### Notes\n\n{NOTES}\n", "### Data table\n\n{DATATABLE}\n\n**Still only on ORC:**\n\n{ONLYORC}\n"]
s = "\n".join(p.strip() + "\n" for p in parts)
for k, v in vals.items(): s = s.replace("{" + k + "}", str(v))
left = sorted(set(re.findall(r"\{[A-Z0-9]+\}", s)))
if left: print("unfilled:", left)
s += "\n[View job run](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/51741765495) · [Branch](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/twin-round6)\n"
open(out, "w").write(s)
print(len(s), "chars")
