"""Apply a hand pixel map (json: row -> [first column, string], '.' keeps) to an index map; write the PNG and a zoomed review next to the native
source. python -I paint.py <idx128.npy> <palette.json> <map.json> <native_posterised.png> <out dir> [x0,y0,x1,y1]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
idx = np.load(sys.argv[1]); meta = json.load(open(sys.argv[2])); hand = json.load(open(sys.argv[3]))
pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in meta["palette"]], np.uint8)
nat = Image.open(sys.argv[4]).convert("RGBA"); O = Path(sys.argv[5]); O.mkdir(parents=True, exist_ok=True)
x0, y0, x1, y1 = (int(v) for v in (sys.argv[6] if len(sys.argv) > 6 else "32,18,62,52").split(","))
out = idx.copy()
for r, v in hand.items():
    if r.startswith("_"): continue
    c0, s = v
    for i, ch in enumerate(s):
        if ch != ".": out[int(r), c0 + i] = -1 if ch == " " else int(ch, 16)
np.save(O / "idx128.npy", out)
img = np.zeros(out.shape + (4,), np.uint8); img[out >= 0, :3] = pal[out[out >= 0]]; img[out >= 0, 3] = 255
Image.fromarray(img).save(O / "grid128.png")
Z = 20; w, h = x1 - x0, y1 - y0
def panel(im):
    b = Image.new("RGBA", im.size, (60, 60, 70, 255)); b.alpha_composite(im); return b.convert("RGB")
a = panel(Image.fromarray(img)).crop((x0, y0, x1, y1)).resize((w * Z, h * Z), Image.NEAREST)
n = panel(nat).crop((x0 * 2, y0 * 2, x1 * 2, y1 * 2)).resize((w * Z, h * Z), Image.NEAREST)
g = panel(Image.fromarray(img)).resize((512, 512), Image.NEAREST)
for im in (a, n):
    d = ImageDraw.Draw(im)
    for x in range(w + 1):
        if (x0 + x) % 5 == 0: d.line((x * Z, 0, x * Z, h * Z), fill=(200, 200, 90)); d.text((x * Z + 2, 2), str(x0 + x), fill=(255, 255, 0))
    for y in range(h + 1):
        if (y0 + y) % 5 == 0: d.line((0, y * Z, w * Z, y * Z), fill=(200, 200, 90)); d.text((2, y * Z + 2), str(y0 + y), fill=(255, 255, 0))
small = panel(Image.fromarray(img)).crop((x0 - 10, y0 - 10, x1 + 10, y1 + 10)).resize(((w + 20) * 4, (h + 20) * 4), Image.NEAREST)
sheet = Image.new("RGB", (2 * w * Z + 20 + small.width + 20, max(h * Z, small.height)), (30, 30, 36))
sheet.paste(a, (0, 0)); sheet.paste(n, (w * Z + 20, 0)); sheet.paste(small, (2 * w * Z + 40, 0))
sheet.save(O / "review.png"); print("ok", sheet.size)
