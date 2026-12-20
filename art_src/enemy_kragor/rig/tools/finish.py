"""Index map -> final 128 PNG: a 1 px outline (palette index 0) outside the silhouette wherever the edge pixel is not already dark, then the
3 row lift that puts the feet on row 119 like Malvok. python -I finish.py <idx.npy> <palette.json> <out.png> [lift]"""
import json, sys
import numpy as np
from PIL import Image
idx = np.load(sys.argv[1]); meta = json.load(open(sys.argv[2])); lift = int(sys.argv[4]) if len(sys.argv) > 4 else 3
pal = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in meta["palette"]], np.uint8)
dark = np.isin(idx, meta["dark"])
solid = idx >= 0
p = np.pad(solid, 1); pd = np.pad(dark, 1)
ring = ~solid & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
# the neighbour that makes this ring pixel: if every solid 4-neighbour is already dark, no extra outline is needed
nb_solid = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
nb_dark = np.stack([pd[:-2, 1:-1], pd[2:, 1:-1], pd[1:-1, :-2], pd[1:-1, 2:]])
needs = ring & (nb_solid & ~nb_dark).any(0)
out = np.where(needs, 0, idx)
img = np.zeros(out.shape + (4,), np.uint8); img[out >= 0, :3] = pal[out[out >= 0]]; img[out >= 0, 3] = 255
img = np.roll(img, -lift, 0)
Image.fromarray(img).save(sys.argv[3])
ys, xs = np.nonzero(img[:, :, 3]); print("art px", xs.max() - xs.min() + 1, "x", ys.max() - ys.min() + 1, "rows", ys.min(), "-", ys.max(), "outline px added", int(needs.sum()))
