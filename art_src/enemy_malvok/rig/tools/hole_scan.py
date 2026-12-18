"""See-through holes in keyed rig frames (preview_seek ... keyed): magenta showing inside the body, enclosed by it, one art pixel or more.
Usage: hole_scan.py <dir with keyed pngs> [out sheet png]"""
import sys, glob, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

res = []
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    key = (a[:, :, 0] > 200) & (a[:, :, 1] < 60) & (a[:, :, 2] > 200)
    fig = ~key
    holes = ndimage.binary_fill_holes(fig) & key
    lab, n = ndimage.label(holes)
    big = []
    for i in range(1, n + 1):
        m = lab == i
        s = int(m.sum())
        if s >= 16:
            cy, cx = ndimage.center_of_mass(m)
            big.append((s, (int(cx), int(cy))))
    res.append((f, sum(s for s, _ in big), big))
bad = [r for r in res if r[1]]
for f, tot, big in bad:
    print(f.split('/')[-1], tot, big[:6])
print("frames", len(res), "with holes", len(bad))
if len(sys.argv) > 2 and bad:
    tiles = []
    for f, tot, big in sorted(bad, key=lambda r: -r[1])[:12]:
        im = Image.open(f).convert('RGB')
        d = ImageDraw.Draw(im)
        for s, (x, y) in big:
            d.rectangle((x - 14, y - 14, x + 14, y + 14), outline=(0, 255, 255), width=2)
        d.text((110, 90), f.split('/')[-1], fill=(255, 255, 255))
        tiles.append(im.crop((100, 80, 620, 620)))
    w, h = tiles[0].size
    sh = Image.new('RGB', (w * 4, h * ((len(tiles) + 3) // 4)))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % 4) * w, (i // 4) * h))
    sh.save(sys.argv[2])
