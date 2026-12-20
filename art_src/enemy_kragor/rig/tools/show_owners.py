"""Review sheet: the clean 128 image (x6, grid every 8 px) | the owner map with part names. python -I show_owners.py <parts dir> <clean.png> <owners.npy> <names.json> <out.png> [font]"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P, clean, own, names, out = sys.argv[1], sys.argv[2], np.load(sys.argv[3]), json.load(open(sys.argv[4])), sys.argv[5]
font = ImageFont.truetype(sys.argv[6], 15) if len(sys.argv) > 6 else None
S = 6
c = Image.open(clean).convert("RGBA")
bg = Image.new("RGBA", c.size, (70, 70, 80, 255)); bg.alpha_composite(c)
a = bg.resize((128 * S, 128 * S), Image.NEAREST)
d = ImageDraw.Draw(a)
for v in range(0, 129, 8):
    col = (255, 255, 0, 90) if v % 32 else (255, 120, 0, 160)
    d.line([(v * S, 0), (v * S, 128 * S)], fill=col); d.line([(0, v * S), (128 * S, v * S)], fill=col)
    d.text((v * S + 2, 2), str(v), fill=(255, 255, 0), font=font); d.text((2, v * S + 2), str(v), fill=(255, 255, 0), font=font)
rng = np.random.default_rng(5)
cols = (rng.random((len(names) + 1, 3)) * 190 + 50).astype(np.uint8); cols[-1] = (30, 30, 36)
img = cols[np.where(own < 0, len(names), own)]
b = Image.fromarray(img).resize((128 * S, 128 * S), Image.NEAREST)
d2 = ImageDraw.Draw(b)
for i, n in enumerate(names):
    ys, xs = np.nonzero(own == i)
    if len(ys):
        d2.text((xs.mean() * S - 20, ys.mean() * S - 6), n, fill=(0, 0, 0), font=font)
sheet = Image.new("RGB", (128 * S * 2 + 10, 128 * S), (20, 20, 24))
sheet.paste(a.convert("RGB"), (0, 0)); sheet.paste(b.convert("RGB"), (128 * S + 10, 0))
sheet.save(out)
