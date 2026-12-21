# 130point live-listing search, driven with real mouse and keyboard input.
#   python3 search130.py "robotiq 2f-85" out.jsonl
import sys, json, re, time, random; sys.path.insert(0, ".")
import cdp
term, out = sys.argv[1], sys.argv[2]
c = cdp.CDP()
if "130point.com/search" not in (c.eval("location.href") or ""):
    cdp.omnibox_go(c, "https://130point.com/search"); time.sleep(5)
c.eval("window.scrollTo(0, 0)"); time.sleep(0.8)
for attempt in range(3):
    cdp.human_click(c, 'input[placeholder^="Search by player"]')
    time.sleep(0.4); cdp.xdo("key", "ctrl+a"); time.sleep(0.2); cdp.xdo("key", "BackSpace"); time.sleep(0.2)
    cdp.human_type(term); time.sleep(0.7)
    if (c.eval("""(document.querySelector('input[placeholder^="Search by player"]')||{}).value""") or "").strip().lower() == term.lower():
        break
cdp.xdo("key", "Return")
SEL_VALUE_JS = """(document.querySelector('input[placeholder^="Search by player"]')||{}).value"""
def live_label():
    t = c.eval("document.body.innerText") or ""
    m = re.search(r"Live \((\d+)\)", t); so = re.search(r"Sold \((\d+)\)", t)
    v = c.eval(SEL_VALUE_JS) or ""
    return (so.group(1) if so else "?", m.group(1) if m else "?", v.strip().lower())
t0 = time.time(); hist = []
while time.time() - t0 < 35:
    time.sleep(1.5)
    hist.append(live_label())
    if time.time() - t0 > 9 and len(hist) >= 3 and hist[-1] == hist[-2] == hist[-3] and hist[-1][2] == term.lower():
        break
label = hist[-1]
if label[1] not in ("0", "?"):
    if not cdp.human_click(c, "button, [role=tab]", "Live ("):
        print("no Live tab found"); 
    time.sleep(6)
    for _ in range(max(2, int(label[1]) // 10)):
        cdp.wheel(6); time.sleep(1.5)
rows = []
import importlib.util
spec = importlib.util.spec_from_file_location("cards", "cards.py")
JS = open("cards.py").read().split('JS = r"""')[1].split('"""')[0]
for r in c.call_js(JS):
    if len(re.findall(r"\$[\d,]+\.\d\d", r["text"])) != 1:
        continue
    r["term"] = term
    rows.append(r)
with open(out, "a") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(f"{term!r}: sold {label[0]}, live {label[1]}, cards kept {len(rows)}")
