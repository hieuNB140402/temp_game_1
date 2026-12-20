"""The owner map with the skeleton: part colours, joints (dots) and bones (lines to the parent's joint).
python -I show_rig.py <clean.png> <owners.npy> <out.png> <font> [sheet-only]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk
clean, own, out = sys.argv[1], np.load(sys.argv[2]), sys.argv[3]
font = ImageFont.truetype(sys.argv[4], 14)
names = list(sk.PARTS)
S = 7
rng = np.random.default_rng(11)
cols = (rng.random((len(names) + 1, 3)) * 170 + 60).astype(np.uint8); cols[-1] = (30, 30, 36)
b = Image.fromarray(cols[np.where(own < 0, len(names), own)]).resize((128 * S, 128 * S), Image.NEAREST).convert("RGBA")
c = Image.open(clean).convert("RGBA")
bg = Image.new("RGBA", c.size, (70, 70, 80, 255)); bg.alpha_composite(c)
a = bg.resize((128 * S, 128 * S), Image.NEAREST)
for im in (a, b):
    d = ImageDraw.Draw(im)
    for n, (par, j, z) in sk.PARTS.items():
        x, y = j[0] * S, j[1] * S
        if par:
            pj = sk.PARTS[par][1]
            d.line([(x, y), (pj[0] * S, pj[1] * S)], fill=(0, 255, 180, 255), width=2)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 40, 40, 255))
d = ImageDraw.Draw(b)
for i, n in enumerate(names):
    ys, xs = np.nonzero(own == i)
    if len(ys):
        d.text((xs.mean() * S - 24, ys.mean() * S + 4), n, fill=(0, 0, 0), font=font)
sheet = Image.new("RGB", (128 * S * 2 + 8, 128 * S), (20, 20, 24))
sheet.paste(a.convert("RGB"), (0, 0)); sheet.paste(b.convert("RGB"), (128 * S + 8, 0))
sheet.save(out)
