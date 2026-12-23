"""Cuts the owner's gear sheet (trang_bi.png, 4 x 4) into 16 pictures of 128 px, without the Gemini logo.
Usage: <venv python> -I cut_gear.py <trang_bi.png> <out folder>"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
SIDE, ROOM = 128, 4
NAMES = [["sword", "katana", "grimoire", "spear"], ["ruby_ring", "sapphire_ring", "pendant", "bracelet"],
         ["seal", "scroll", "soulstone", "taiji"], ["plate", "cloak", "vestment", "warplate"]]
XS = [(0, 660), (660, 1240), (1240, 1840), (1840, 2496)]
YS = [(0, 460), (440, 805), (795, 1195), (1185, 1664)]


a = np.array(Image.open(SRC).convert("RGBA"))
lab, _ = ndimage.label(a[..., 3] > 40, np.ones((3, 3)))
boxes = ndimage.find_objects(lab)
owner: dict = {}
for i, o in enumerate(boxes):
    h, w = o[0].stop - o[0].start, o[1].stop - o[1].start
    if 85 <= h <= 110 and 85 <= w <= 110 and a.shape[1] - o[1].stop < 300 and a.shape[0] - o[0].stop < 300:
        print("logo dropped at", o[1].start, o[0].start)
        continue
    cy, cx = (o[0].start + o[0].stop) / 2, (o[1].start + o[1].stop) / 2
    r = min(range(4), key=lambda k: abs(cy - (YS[k][0] + YS[k][1]) / 2))
    c = next(k for k in range(4) if XS[k][0] <= cx < XS[k][1])
    owner.setdefault((r, c), []).append(i + 1)
os.makedirs(OUT, exist_ok=True)
for (r, c), ids in sorted(owner.items()):
    keep = ndimage.binary_dilation(np.isin(lab, ids), iterations=2)
    ys, xs = np.nonzero(keep)
    p = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    p[~keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]] = 0
    p[..., :3] *= p[..., 3:] / 255.0
    k = (SIDE - 2 * ROOM) / max(p.shape[:2])
    size = (round(p.shape[1] * k), round(p.shape[0] * k))
    q = np.stack([np.asarray(Image.fromarray(p[..., ch]).resize(size, Image.BOX)) for ch in range(4)], -1)
    al = q[..., 3:].copy()
    q[..., :3] = np.where(al > 1, q[..., :3] * 255.0 / np.maximum(al, 1), 0)
    im = Image.new("RGBA", (SIDE, SIDE))
    im.paste(Image.fromarray(q.clip(0, 255).round().astype(np.uint8), "RGBA"), ((SIDE - size[0]) // 2, (SIDE - size[1]) // 2))
    im.save(os.path.join(OUT, NAMES[r][c] + ".png"), optimize=True)
