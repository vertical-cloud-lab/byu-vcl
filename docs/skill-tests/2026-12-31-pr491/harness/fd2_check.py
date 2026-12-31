"""Independent check of a Room 214 layout.json: zone-to-zone gaps, hood-riser distance, oven count.
Rectangles: body (x, y, w, d) grown by 'zone' on the 'front' side (operator zone)."""
import json, math, sys
L = json.load(open(sys.argv[1]))
room = L["room"]; items = L["items"]
# Fill sizes a layout keeps elsewhere from the round-3 fixture (swap w/d when the front turns 90 degrees).
R3 = {it["id"]: it for it in json.load(open("/tmp/evals/tasks/fd2/fixtures/layout.json"))["items"]}
for it in items:
    if "w" not in it or "d" not in it or "zone" not in it:
        b = R3.get(it["id"]) or R3.get(it["id"].split("-")[0] + "-1")
        w, d = b["w"], b["d"]
        if (b["front"] in "NS") != (it.get("front", b["front"]) in "NS"):
            w, d = d, w
        it.setdefault("w", w); it.setdefault("d", d); it.setdefault("zone", b["zone"])
        it["_filled"] = True
def rect(it, with_zone=True):
    x0, y0, x1, y1 = it["x"], it["y"], it["x"] + it["w"], it["y"] + it["d"]
    z = it.get("zone", 0) or 0
    if with_zone:
        f = it.get("front", "N")
        if f == "N": y1 += z
        if f == "S": y0 -= z
        if f == "E": x1 += z
        if f == "W": x0 -= z
    return x0, y0, x1, y1
def gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0); dy = max(b[1] - a[3], a[1] - b[3], 0)
    return math.hypot(dx, dy) if dx and dy else max(dx, dy)
ids = [it.get("id") for it in items]
print("items:", ", ".join(f'{it.get("num")}:{it.get("id")}' + ("*" if it.get("_filled") else "") for it in items), "(* = size and zone filled from round 3)")
print("vacuum ovens:", sum(1 for i in ids if str(i).startswith("VO")))
fh = [it for it in items if str(it.get("id")).startswith("FH")]
riser = room.get("duct_riser")
if isinstance(riser, dict):
    riser = [riser["x"], riser["y"]]
if fh:
    r = rect(fh[0], False); cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    print(f"hood body x {r[0]:.2f}-{r[2]:.2f}, y {r[1]:.2f}-{r[3]:.2f}, front {fh[0].get('front')}; riser {riser}; "
          f"hood-center to riser {math.dist((cx, cy), riser):.2f} m; nearest hood edge to riser {gap(r, (riser[0], riser[1], riser[0], riser[1])):.2f} m")
print("pairs with zone-to-zone gap under 1.2 m (0 = touching or overlapping zones):")
for i, a in enumerate(items):
    for b in items[i + 1:]:
        g = gap(rect(a), rect(b))
        gb = gap(rect(a, False), rect(b, False))
        if g < 1.2:
            print(f"  {a['id']:5s} - {b['id']:5s}: zones {g:.2f} m, bodies {gb:.2f} m")
