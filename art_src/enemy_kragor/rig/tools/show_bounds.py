"""The clean image (crop, xS) with owner boundaries and part names. python -I show_bounds.py <clean.png> <owners.npy> <x0,y0,x1,y1> <S> <out.png> <font>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk
c = Image.open(sys.argv[1]).convert("RGBA"); own = np.load(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3].split(",")); S = int(sys.argv[4])
font = ImageFont.truetype(sys.argv[6], 12)
names = list(sk.PARTS)
bg = Image.new("RGBA", c.size, (70, 70, 80, 255)); bg.alpha_composite(c)
im = bg.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
d = ImageDraw.Draw(im)
for y in range(y0, y1):
    for x in range(x0, x1):
        o = own[y, x]
        if x + 1 < 128 and own[y, x + 1] != o and (o >= 0 or own[y, x + 1] >= 0):
            d.line([((x + 1 - x0) * S, (y - y0) * S), ((x + 1 - x0) * S, (y + 1 - y0) * S)], fill=(0, 255, 255, 255), width=2)
        if y + 1 < 128 and own[y + 1, x] != o and (o >= 0 or own[y + 1, x] >= 0):
            d.line([((x - x0) * S, (y + 1 - y0) * S), ((x + 1 - x0) * S, (y + 1 - y0) * S)], fill=(0, 255, 255, 255), width=2)
for i, n in enumerate(names):
    ys, xs = np.nonzero(own == i)
    if len(ys):
        cx, cy = xs.mean(), ys.mean()
        if x0 <= cx < x1 and y0 <= cy < y1:
            d.text(((cx - x0) * S - 20, (cy - y0) * S - 6), n, fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
for v in range(x0, x1 + 1):
    if v % 8 == 0: d.text(((v - x0) * S + 1, 1), str(v), fill=(255, 140, 0), font=font)
for v in range(y0, y1 + 1):
    if v % 8 == 0: d.text((1, (v - y0) * S + 1), str(v), fill=(255, 140, 0), font=font)
im.save(sys.argv[5])
