"""Kragor's full pose -> Malvok's grid (128 x 128) without mud: the 8 px native grid is posterised to a small palette (k-means in OKLab, the
same pass as mat/kmeans.png), shading regions are merged (3x3 majority at native size, contrast-guarded), then every 2x2 cell takes one index
with rules a pixel artist would use: a dark line that crosses the cell wins (outline and form lines stay continuous), a bright bone or blade
pixel wins when it is a thin feature (teeth, spike tips, claw edges), otherwise the majority, ties to the value nearest the cell mean. At
128 lone pixels and 2-pixel crumbs of a low-contrast tone melt into their surroundings. python -I clean_grid.py <native_8.png> <out dir>
<skill scripts dir> [k]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[3])
import forge_hibit as fh

nat = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[1:257, 1:257]
O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
K = int(sys.argv[4]) if len(sys.argv) > 4 else 14
s = nat[:, :, 3] > 0
lab = fh.to_oklab(nat[:, :, :3][s].astype(np.float32))
X = lab * np.array([1.0, 2.5, 2.5], np.float32)
rng = np.random.default_rng(3)
C = X[rng.choice(len(X), K, replace=False)]
for _ in range(30):
    a = ((X[:, None, :] - C[None]) ** 2).sum(-1).argmin(1)
    C = np.array([X[a == k].mean(0) if (a == k).any() else C[k] for k in range(K)])
order = np.argsort(C[:, 0])
rank = np.argsort(order)
rgb = nat[:, :, :3][s].astype(np.float32)
pal = np.array([rgb[a == k].mean(0) for k in order]).round().astype(np.uint8)   # index 0 = darkest
EYE_HI, EYE_LO = (226, 96, 70), (140, 36, 32)
pal = np.vstack([pal, np.array([EYE_HI, EYE_LO], np.uint8)])
L = fh.to_oklab(pal.astype(np.float32))[:, 0]
idx = np.full(s.shape, -1, np.int32); idx[s] = rank[a]
P = len(pal)
red = np.array([(c[0] > 1.5 * c[1] + 12) for c in pal.astype(int)])
DARK = L < np.sort(L[:K])[2] + 0.005          # the 2 or 3 darkest: outline and deep form lines
BRIGHT = L > 0.5                              # bone highlights, teeth, blade edges
print("palette", ["#%02x%02x%02x" % tuple(c) for c in pal], "dark", np.nonzero(DARK)[0].tolist(), "bright", np.nonzero(BRIGHT)[0].tolist())


def nb8(m):
    p = np.pad(m, 1, constant_values=-1)
    return np.stack([p[1 + dy:1 + dy + m.shape[0], 1 + dx:1 + dx + m.shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])


# 1. merge shading crumbs at native size: a pixel whose value differs little from the 3x3 majority (and is not dark line or bright feature) joins it
for _ in range(2):
    n = nb8(idx)
    counts = np.stack([(n == c).sum(0) for c in range(P)])
    maj = counts.argmax(0); own = np.take_along_axis(counts, np.clip(idx, 0, None)[None], 0)[0]
    soft = (idx >= 0) & ~DARK[np.clip(idx, 0, None)] & ~BRIGHT[np.clip(idx, 0, None)] & (own <= 1) & (counts.max(0) >= 4)
    close = np.abs(L[np.clip(idx, 0, None)] - L[maj]) < 0.09
    idx = np.where(soft & close & (maj >= 0), maj, idx)
# 2. 2:1
W = 128
b = idx.reshape(W, 2, W, 2).transpose(0, 2, 1, 3).reshape(-1, 4)          # order: TL TR BL BR
ok = b >= 0
cover = ok.sum(1)
cnt = np.stack([(b == c).sum(1) for c in range(P)], 1)
Lb = np.where(ok, L[np.clip(b, 0, None)], np.nan)
mean = np.nanmean(np.where(ok, Lb, np.nan), 1)
# majority, ties -> the index whose value is nearest the cell mean
score = cnt * 10.0 - np.abs(L[None, :] - mean[:, None])
out = score.argmax(1)
dk = DARK[np.clip(b, 0, None)] & ok
br = BRIGHT[np.clip(b, 0, None)] & ok
rd = red[np.clip(b, 0, None)] & ok
# a dark line crossing the cell (2 dark px on a diagonal, a row or a column) keeps the cell dark
line = (dk[:, 0] & dk[:, 3]) | (dk[:, 1] & dk[:, 2]) | (dk[:, 0] & dk[:, 1]) | (dk[:, 2] & dk[:, 3]) | (dk[:, 0] & dk[:, 2]) | (dk[:, 1] & dk[:, 3])
darkest = np.where(dk, b, P).min(1)
out = np.where(line & (cover >= 2), darkest, out)
# a bright feature: any bright pixel in a cell that is otherwise dark/mid (teeth, spike tips, claw edges) wins, the brightest one
brightest = np.where(br, b, -1).max(1)
lone_bright = br.any(1) & (np.nanmax(np.where(ok, Lb, -1), 1) - mean > 0.12) & ~line
out = np.where(lone_bright, brightest, out)
# blood keeps 1 px when it is half the cell
out = np.where(~line & ~lone_bright & (rd.sum(1) >= 2), np.where(rd, b, -1).max(1), out)
small = np.where(cover >= 2, out, -1).reshape(W, W).astype(np.int32)
# 3. at 128: lone pixels and 2 px crumbs of a tone close to their surroundings melt in
for _ in range(2):
    n = nb8(small)
    counts = np.stack([(n == c).sum(0) for c in range(P)])
    own = np.take_along_axis(counts, np.clip(small, 0, None)[None], 0)[0]
    maj = counts.argmax(0)
    gap = np.abs(L[np.clip(small, 0, None)] - L[maj])
    melt = (small >= 0) & (own <= 1) & (counts.max(0) >= 3) & (gap < 0.10) & ~DARK[np.clip(small, 0, None)]
    small = np.where(melt, maj, small)
np.save(O / "idx128.npy", small)
json.dump({"palette": ["#%02x%02x%02x" % tuple(c) for c in pal], "dark": np.nonzero(DARK)[0].tolist(), "bright": np.nonzero(BRIGHT)[0].tolist(),
           "eye_hi": P - 2, "eye_lo": P - 1}, open(O / "palette.json", "w"))
img = np.zeros((W, W, 4), np.uint8); img[small >= 0, :3] = pal[small[small >= 0]]; img[small >= 0, 3] = 255
Image.fromarray(img).save(O / "grid128.png")
nimg = np.zeros((256, 256, 4), np.uint8); nimg[idx >= 0, :3] = pal[idx[idx >= 0]]; nimg[idx >= 0, 3] = 255
Image.fromarray(nimg).save(O / "native_posterised.png")
ys, xs = np.nonzero(small >= 0); print("art px", xs.max() - xs.min() + 1, "x", ys.max() - ys.min() + 1, "colours", len(np.unique(small[small >= 0])))
