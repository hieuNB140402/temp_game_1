"""Takes v3_gamelook.py renders (4x supersampled) down to the art-pixel grid, the way the battle shows the hero.

    python3 -I pixelize_v3.py <in dir> <out dir> [colours]

Area-averages each 4x4 block, keeps a pixel where it is at least half covered, snaps every frame's colours to one
shared palette (median cut over all frames), adds a 1-pixel dark outline and scales up 4x with no smoothing.
"""
import glob
import os
import sys

from PIL import Image

IN, OUT = sys.argv[1], sys.argv[2]
NCOL = int(sys.argv[3]) if len(sys.argv) > 3 else 32
SS, UP = 4, 4
OUTLINE = (11, 9, 13, 255)
os.makedirs(OUT, exist_ok=True)
files = sorted(glob.glob(os.path.join(IN, "g_*.png")))
small = []
for f in files:
    im = Image.open(f).convert("RGBA")
    w, h = im.size[0] // SS, im.size[1] // SS
    # premultiplied area average, then un-premultiply
    px = im.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    po = out.load()
    for y in range(h):
        for x in range(w):
            r = g = b = a = 0
            for dy in range(SS):
                for dx in range(SS):
                    pr, pg, pb, pa = px[x * SS + dx, y * SS + dy]
                    r += pr * pa; g += pg * pa; b += pb * pa; a += pa
            if a >= 0.5 * 255 * SS * SS:
                po[x, y] = (r // a, g // a, b // a, 255)
    small.append(out)
# one palette for every frame
strip = Image.new("RGB", (small[0].size[0] * len(small), small[0].size[1]), (0, 0, 0))
for i, s in enumerate(small):
    strip.paste(s.convert("RGB"), (i * s.size[0], 0), s)
pal = strip.quantize(colors=NCOL, method=Image.Quantize.MEDIANCUT)
for f, s in zip(files, small):
    q = s.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGBA")
    q.putalpha(s.getchannel("A"))
    a = s.getchannel("A").load()
    w, h = s.size
    qp = q.load()
    for y in range(h):
        for x in range(w):
            if a[x, y]:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and a[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                qp[x, y] = OUTLINE
    q.resize((w * UP, h * UP), Image.NEAREST).save(os.path.join(OUT, os.path.basename(f)))
print("PIXELIZED", len(files), "frames,", NCOL, "colours ->", OUT)
