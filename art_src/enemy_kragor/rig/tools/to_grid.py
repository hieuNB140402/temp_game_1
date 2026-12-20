"""Kragor -> Malvok's art grid (16 image px per art px, 128 x 128): 8 px native snap, 2:1 majority with bright and red features kept, the
palette learnt from the full pose (plus forced eye and blood reds), a 1 px dark outline, and the eyes placed by hand.
python -I to_grid.py <image 2048 RGBA> <out dir> <skill scripts dir> [palette.json to reuse] [--no-eyes] [--shift-up N]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[3])
import forge_hibit as fh

src = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.int32)
O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
pal_in = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4].endswith(".json") else None
no_eyes = "--no-eyes" in sys.argv
shift = int(sys.argv[sys.argv.index("--shift-up") + 1]) if "--shift-up" in sys.argv else 0
W, B = 128, 8
# 1. native 8 px grid, blocks start at x = 0 and y = 1 (measured on the full pose): dominant 4-bit colour bin, mean of that bin
a = np.pad(src, ((0, 8), (0, 0), (0, 0)))[1:2049, :2048]
solid = a[:, :, 3] > 128
binned = (a[:, :, 0] >> 4) * 256 + (a[:, :, 1] >> 4) * 16 + (a[:, :, 2] >> 4)
cell = (np.arange(2048)[:, None] // B) * 256 + (np.arange(2048)[None, :] // B)
n = 256 * 256
cov = np.bincount(cell[solid], minlength=n)
key = cell[solid].astype(np.int64) * 4096 + binned[solid]
u, cnt = np.unique(key, return_counts=True)
cells, bins = u // 4096, u % 4096
order = np.lexsort((-cnt, cells)); first = np.ones(order.size, bool); first[1:] = cells[order][1:] != cells[order][:-1]
best = np.full(n, -1, np.int64); best[cells[order][first]] = bins[order][first]
sel = solid & (binned == best[cell])
rgb = np.stack([np.bincount(cell[sel], weights=a[:, :, c][sel], minlength=n) for c in range(3)], 1) / np.maximum(1, np.bincount(cell[sel], minlength=n))[:, None]
nat = np.zeros((256, 256, 4), np.uint8)
nat[:, :, :3] = np.clip(np.round(rgb), 0, 255).reshape(256, 256, 3)
nat[:, :, 3] = np.where(cov > 32, 255, 0).reshape(256, 256)
if "--sharpen" in sys.argv:   # crisper forms before the 2:1 step: unsharp mask on the native grid (radius in native px, amount)
    from scipy import ndimage as ndi
    r, k = (float(v) for v in sys.argv[sys.argv.index("--sharpen") + 1].split(","))
    m = nat[:, :, 3] > 0
    f = nat[:, :, :3].astype(np.float32)
    w = ndi.gaussian_filter(m.astype(np.float32), r)
    blur = np.stack([ndi.gaussian_filter(f[:, :, c] * m, r) for c in range(3)], 2) / np.maximum(w, 1e-3)[..., None]
    nat[:, :, :3] = np.where(m[..., None], np.clip(f + k * (f - blur), 0, 255), 0).astype(np.uint8)
# 2. palette
EYE_HI, EYE_LO, BLOOD = (222, 109, 85), (150, 46, 40), (120, 24, 28)
if pal_in:
    meta = json.load(open(pal_in)); pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in meta["palette"]], np.uint8)
else:
    s = nat[:, :, 3] > 0
    pal = np.vstack([fh.kmeans_palette(nat[:, :, :3][s], 28, seed=1), np.array([EYE_HI, EYE_LO, BLOOD], np.uint8)])
K = len(pal)
wpal = pal.astype(np.float32) * fh.RGB_WEIGHTS
luma = pal.astype(np.float32) @ fh.LUMA
idx = fh.index_rgba(nat, pal)
# 3. 2:1 majority; a bright (bone, teeth, glint) or red (blood) pixel that stands out wins its cell
b = idx.reshape(W, 2, W, 2).transpose(0, 2, 1, 3).reshape(-1, 4)
out = fh.mode_downsample_blocks(idx, 2, K, coverage=0.5).reshape(-1)
ok = b >= 0
col = np.where(ok[..., None], wpal[np.clip(b, 0, None)], 0)
cnt = np.maximum(ok.sum(1, keepdims=True), 1)
dist = np.sqrt(((col - (col.sum(1) / cnt)[:, None]) ** 2).sum(-1)) * ok
lum = np.where(ok, luma[np.clip(b, 0, None)], 0)
pr = pal.astype(np.float32)[np.clip(b, 0, None)]
red = (pr[..., 0] > 1.8 * pr[..., 1] + 25) & (pr[..., 0] > 110) & ok
bright = (lum > (lum.sum(1) / cnt[:, 0])[:, None] + 35) & ok
feat = (red & (dist > 30)) | (bright & (dist > 70))
pick = np.where(feat.any(1), np.argmax(np.where(feat, dist + red * 200, -1), 1), -1)
has = (pick >= 0) & (out >= 0)
out[has] = b[has, pick[has]]
small = fh.clean_isolated(out.reshape(W, W), pal)
# 4. the eyes by hand (full-pose px: near eye x 773-783 y 494-502, far eye x 647-653 y 505-513 -> cells (48, 30) and (40, 31))
if not no_eyes:
    hi, lo = K - 3, K - 2
    small[30, 48] = hi; small[30, 47] = lo; small[31, 48] = lo
    small[31, 40] = lo
# 5. outline: a 1 px dark ring where the edge pixel is not already dark
line = np.array([20, 15, 19], np.uint8)
P = np.vstack([pal, line[None]])
s = small >= 0
pad = np.pad(s, 1)
ring = ~s & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
dark_nb = np.zeros_like(s)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    nb = np.roll(np.roll(small, dy, 0), dx, 1); dark_nb |= (nb >= 0) & (luma[np.clip(nb, 0, None)] < 45)
res = np.where(ring & ~dark_nb, K, small)
img = np.zeros((W, W, 4), np.uint8)
img[res >= 0, :3] = P[res[res >= 0]]; img[res >= 0, 3] = 255
if shift:
    img = np.roll(img, -shift, 0)
Image.fromarray(img).save(O / "grid128.png")
Image.fromarray(img).resize((2048, 2048), Image.NEAREST).save(O / "grid128@16.png")
if not pal_in:
    json.dump({"palette": ["#%02x%02x%02x" % tuple(c) for c in pal], "outline": "#141013"}, open(O / "palette.json", "w"), indent=0)
ys, xs = np.nonzero(img[:, :, 3])
print("art px", xs.max() - xs.min() + 1, "x", ys.max() - ys.min() + 1, "rows", ys.min(), "-", ys.max(), "colours", K + 1)
