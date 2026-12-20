"""Melt small same-colour clusters (4-connected, <= N px) into the colour that surrounds them most, unless they are a dark line touching other
dark pixels, a bright feature much brighter than their surroundings, an eye or a hand-locked pixel. python -I declutter.py <idx.npy> <palette.json>
<out idx.npy> [N] [lock map.json ...]"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
idx = np.load(sys.argv[1]); meta = json.load(open(sys.argv[2]))
N = int(sys.argv[4]) if len(sys.argv) > 4 else 2
pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in meta["palette"]], np.float32)
# OKLab L without the helper module: sRGB -> linear -> LMS -> cube root, L row only
c = pal / 255.0; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
l = np.cbrt(0.4122214708 * c[:, 0] + 0.5363325363 * c[:, 1] + 0.0514459929 * c[:, 2])
m = np.cbrt(0.2119034982 * c[:, 0] + 0.6806995451 * c[:, 1] + 0.1073969566 * c[:, 2])
s = np.cbrt(0.0883024619 * c[:, 0] + 0.2817188376 * c[:, 1] + 0.6299787005 * c[:, 2])
L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
dark = set(meta["dark"]); eyes = {meta["eye_hi"], meta["eye_lo"]}
lock = np.zeros(idx.shape, bool)
for f in sys.argv[5:]:
    for r, v in json.load(open(f)).items():
        if r.startswith("_"): continue
        c0, st = v
        for i, ch in enumerate(st):
            if ch != ".": lock[int(r), c0 + i] = True
H, W = idx.shape
solid0 = idx >= 0
near_edge = ndi.binary_dilation(~solid0, np.ones((5, 5), bool)) & solid0
changed = 0
for _ in range(3):
    for col in np.unique(idx[idx >= 0]):
        if col in eyes: continue
        lab, n = ndi.label(idx == col)
        if n == 0: continue
        sizes = ndi.sum(np.ones_like(idx), lab, range(1, n + 1))
        for k in np.nonzero(sizes <= N)[0] + 1:
            comp = lab == k
            if (comp & lock).any(): continue
            ring = ndi.binary_dilation(comp, np.ones((3, 3), bool)) & ~comp
            nb = idx[ring]
            nb = nb[nb >= 0]
            if len(nb) < 4: continue          # on the silhouette edge: keep
            vals, cnt = np.unique(nb, return_counts=True)
            maj = vals[np.argmax(cnt)]
            Lc, Ln = L[col], np.median(L[nb])
            if col in dark and np.isin(nb, list(dark)).sum() >= 2: continue      # part of a dark line
            if Lc - Ln > 0.22 and sizes[k - 1] <= 2: continue                   # a glint or a tooth tip
            if Lc - Ln > 0.10 and near_edge[comp].any(): continue               # a claw edge or a spike tip on the silhouette
            if abs(Lc - L[maj]) > 0.30: continue
            idx[comp] = maj; changed += int(comp.sum())
np.save(sys.argv[3], idx); print("melted", changed, "px")
