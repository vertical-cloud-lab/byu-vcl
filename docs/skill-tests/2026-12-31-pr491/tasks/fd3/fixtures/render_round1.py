"""Top-view animation of the sequence: python render_round1.py -> round1_topview.gif (10 fps, with a clock)."""
from PIL import Image, ImageDraw, ImageFont
from arm import CELL, A, keyframes, frames, fk

K = keyframes()
ts, q = frames(K)
S, W, H = 0.42, 820, 760                     # px per mm, image size
def P(x, y):
    return (W / 2 + x * S, H / 2 - y * S)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
imgs = []
for i in range(0, len(ts), 3):              # every 3rd frame -> 10 fps
    t, (a, b) = ts[i], q[i]
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    for name, o in CELL["obstacles"].items():
        x0, y0 = P(o["x"][0], o["y"][1]); x1, y1 = P(o["x"][1], o["y"][0])
        d.rectangle([x0, y0, x1, y1], fill=(200, 200, 200) if o["top"] < 300 else (150, 150, 170), outline="black")
        if not name.startswith("enclosure"):
            d.text((x0 + 2, y0 + 2), name, fill="black", font=small)
    p1, p2 = fk(a, b)
    for s, e in (((0, 0), p1), (p1, p2)):
        d.line([P(*s), P(*e)], fill=(230, 120, 30), width=int(2 * A["link_radius"] * S))
    tx, ty = P(*p2); r = A["tool"]["radius"] * S
    d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(40, 90, 200))
    lab = [k[3] for k in K if k[0] <= t][-1]
    d.text((10, 10), f"{int(t // 60)}:{t % 60:04.1f}  {lab}", fill="black", font=font)
    imgs.append(im)
imgs[0].save("round1_topview.gif", save_all=True, append_images=imgs[1:], duration=100, loop=0)
print("wrote round1_topview.gif,", len(imgs), "frames")
