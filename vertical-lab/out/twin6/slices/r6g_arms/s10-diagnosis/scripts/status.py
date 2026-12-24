"""One-line progress of everything running here: the workflow-command copy (its latest --locals dump), the
instrumented copy (its latest aluminum proposal and any GP fit events), the offline fit."""
import glob, json, re, time, os
D = "/tmp/s10"
now = time.strftime("%H:%M:%S", time.gmtime())
loc = sorted(glob.glob(f"{D}/dumps/dump_*_locals.txt"))
main = ""
if loc:
    txt = open(loc[-1]).read()
    m = re.search(r"Twin6\.run_async.*?\n(?:.*\n)*?\s+step: (\d+)", txt)
    h = txt.splitlines()[0]
    main = f"main: {h[2:21]} day {int(m.group(1)) / 24:.2f} ({h.split(' ', 2)[2]})" if m else f"main: {h}"
last = None
fits = []
for line in open(f"{D}/instr.jsonl"):
    try:
        e = json.loads(line)
    except Exception:
        continue
    if e.get("ev") == "propose" and e.get("key") == "flaime_al":
        last = e
    elif e.get("ev") in ("fit_start", "fit_end", "attempt_end", "fit_data_saved"):
        fits.append(e)
    elif e.get("ev") == "mll_eval":
        fits.append(e)
ins = f"instr: day {last['g'] / 24:.2f} print n {last['nodes']['flaime_al:print[0]']}" if last else "instr: -"
big = [f for f in fits if f.get("n", 0) >= 1000 or f.get("ev") == "mll_eval"]
if big:
    ins += f" | last big-fit event {json.dumps({k: big[-1][k] for k in big[-1] if k not in ('nodes',)})[:300]}"
off = ""
p = f"{D}/fit_n3150_print0.jsonl"
if os.path.exists(p):
    L = [json.loads(x) for x in open(p) if x.strip()]
    ev = [x for x in L if x["ev"] == "mll_eval"]
    end = [x for x in L if x["ev"] in ("attempt_end", "fit_end")]
    off = f"offline n3150: {len(ev)} evals, last f {ev[-1]['f']:.4f}, mean {sum(x['s'] for x in ev) / len(ev):.1f} s" if ev else ""
    if end:
        off += f" | {json.dumps(end[-1])[:300]}"
print(now, "|", main, "|", ins, "|", off)
