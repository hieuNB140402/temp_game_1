"""Snap an AI 'pixel-look' image onto a clean art grid: every art pixel takes the dominant colour of its source block (colours binned to 4 bits
per channel, the winning bin's mean), alpha by block coverage; the grid phase that makes the blocks most uniform wins. Small loose specks (the
Gemini sparkle) are dropped. python -I snap.py <in.png> <block px> <out_grid.png> <out_blowup.png> [phase auto|x,y] [blow-up factor]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src, B = sys.argv[1], float(sys.argv[2])
out_grid, out_big = sys.argv[3], sys.argv[4]
phase = sys.argv[5] if len(sys.argv) > 5 else "auto"
BIG = int(sys.argv[6]) if len(sys.argv) > 6 else 16
a = np.asarray(Image.open(src).convert("RGBA")).astype(np.int32)
H, W = a.shape[:2]
binned = (a[:, :, 0] >> 4) * 256 + (a[:, :, 1] >> 4) * 16 + (a[:, :, 2] >> 4)
solid = a[:, :, 3] > 128


def snap(ox, oy, score_only=False):
    gx = np.floor((np.arange(W) - ox) / B).astype(int) + 1   # +1 so the first partial block is index 0 only if ox > 0
    gy = np.floor((np.arange(H) - oy) / B).astype(int) + 1
    nx, ny = gx.max() + 1, gy.max() + 1
    cell = gy[:, None] * nx + gx[None, :]
    n = nx * ny
    cov = np.bincount(cell[solid], minlength=n)
    tot = np.bincount(cell.ravel(), minlength=n)
    keep = cov > tot / 2
    # dominant bin per cell among solid pixels
    key = cell[solid].astype(np.int64) * 4096 + binned[solid]
    u, cnt = np.unique(key, return_counts=True)
    cells, bins = u // 4096, u % 4096
    order = np.lexsort((-cnt, cells))
    first = np.ones(order.size, bool); first[1:] = cells[order][1:] != cells[order][:-1]
    win_cell, win_bin, win_cnt = cells[order][first], bins[order][first], cnt[order][first]
    if score_only:
        m = keep[win_cell]
        return (win_cnt[m] / np.maximum(1, cov[win_cell][m])).mean()
    best = np.full(n, -1, np.int64); best[win_cell] = win_bin
    sel = solid & (binned == best[cell])
    rgb = np.zeros((n, 3))
    for c in range(3):
        rgb[:, c] = np.bincount(cell[sel], weights=a[:, :, c][sel], minlength=n)
    k = np.bincount(cell[sel], minlength=n)
    rgb /= np.maximum(1, k)[:, None]
    img = np.zeros((ny, nx, 4), np.uint8)
    img[:, :, :3] = np.clip(np.round(rgb), 0, 255).reshape(ny, nx, 3)
    img[:, :, 3] = np.where(keep, 255, 0).reshape(ny, nx)
    return img


if phase == "auto":
    step = max(1, int(B) // 8)
    scores = {(ox, oy): snap(ox, oy, True) for ox in range(0, int(B), step) for oy in range(0, int(B), step)}
    ox, oy = max(scores, key=scores.get)
    print("phase", (ox, oy), "uniformity", round(scores[(ox, oy)], 3), "worst", round(min(scores.values()), 3))
else:
    ox, oy = (int(v) for v in phase.split(","))
g = snap(ox, oy)
op = g[:, :, 3] > 0
lab, nl = ndi.label(op, structure=np.ones((3, 3)))
if nl > 1:
    sizes = ndi.sum(op, lab, range(1, nl + 1))
    for i, s in enumerate(sizes, 1):
        if s < 12:
            g[lab == i] = 0
            print("dropped a loose speck of", int(s), "px")
Image.fromarray(g).save(out_grid)
Image.fromarray(g).resize((g.shape[1] * BIG, g.shape[0] * BIG), Image.NEAREST).save(out_big)
op = g[:, :, 3] > 0
pad = np.pad(op, 1)
edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
lum = g[:, :, :3].astype(float) @ [0.299, 0.587, 0.114]
ys, xs = np.nonzero(op)
print("grid", g.shape[1], "x", g.shape[0], "figure", xs.max() - xs.min() + 1, "x", ys.max() - ys.min() + 1, "art px; edge dark share", round((lum[edge] < 40).mean(), 3))
