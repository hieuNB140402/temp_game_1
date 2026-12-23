"""Cuts the owner's icon pack into small masters (at most 256 px, transparent, no Gemini logo).
Usage: <venv python> -I cut_masters.py <folder with the owner's pngs> <out folder>
The pack itself (36 MB) is not in the repository; the masters are all the game needs."""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
SIDE = 256
# name: (file, x0, y0, x1, y1, keep): keep "main" = the biggest piece only, "all" = the sparks too.
PIECES = {
    "coin": ("gold_diamon_stone", 150, 120, 680, 600, "main"),
    "gem": ("gold_diamon_stone", 820, 120, 1380, 600, "main"),
    "stone": ("gold_diamon_stone", 1530, 120, 2040, 600, "main"),
    "ember": ("hellember", 0, 0, 1254, 1254, "all"),
    "chest": ("ruong_chia_khoa", 30, 300, 715, 1160, "main"),
    "chest_gold": ("ruong_chia_khoa", 725, 300, 1545, 1160, "all"),
    "key": ("ruong_chia_khoa", 1560, 300, 2065, 1160, "main"),
    "key_gold": ("ruong_chia_khoa", 2070, 300, 2688, 1160, "all"),
    "nav_home": ("home_hero_shop_chedo_talent", 0, 370, 605, 1070, "all"),
    "nav_hero": ("home_hero_shop_chedo_talent", 605, 370, 1149, 1070, "all"),
    "nav_shop": ("home_hero_shop_chedo_talent", 1149, 370, 1700, 1070, "all"),
    "nav_modes": ("home_hero_shop_chedo_talent", 1700, 370, 2282, 1070, "all"),
    "nav_talents": ("home_hero_shop_chedo_talent", 2282, 370, 2816, 1070, "all"),
    "story": ("cot_truyen", 0, 0, 2048, 2048, "all"),
    "daily": ("diem_danh", 0, 0, 2048, 2048, "all"),
    "quests": ("nhiem_vu", 0, 0, 2048, 2048, "all"),
    "skills_up": ("nang_cap_ki_nang", 0, 0, 2048, 2048, "all"),
    "stats_up": ("xem_nang_cap_nhan_vat", 0, 0, 2048, 2048, "all"),
}


def drop_logo(a: np.ndarray) -> np.ndarray:
    """The Gemini star: a 96 px piece of its own, 60 to 260 px from the right and bottom edges."""
    solid = a[..., 3] > 8 if a[..., 3].min() < 255 else a[..., :3].max(-1) > 24
    lab, _ = ndimage.label(solid, np.ones((3, 3)))
    h, w = solid.shape
    for i, o in enumerate(ndimage.find_objects(lab)):
        bh, bw = o[0].stop - o[0].start, o[1].stop - o[1].start
        if 85 <= bh <= 110 and 85 <= bw <= 110 and w - o[1].stop < 300 and h - o[0].stop < 300:
            grown = ndimage.binary_dilation(lab == i + 1, iterations=6)
            a[grown & ((lab == i + 1) | ~solid)] = 0
            print("  logo removed at", o[1].start, o[0].start)
    return a


def key_black(a: np.ndarray) -> np.ndarray:
    """An opaque sheet on black: the black joined to the border goes, the black inside the drawing stays."""
    dark = a[..., :3].max(-1) < 30
    lab, _ = ndimage.label(dark)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    a[np.isin(lab, edge[edge > 0])] = 0
    return a


def small(a: np.ndarray, side: int) -> Image.Image:
    p = a.astype(np.float32)
    p[..., :3] *= p[..., 3:] / 255.0
    h, w = p.shape[:2]
    k = min(1.0, side / max(h, w))
    size = (max(1, round(w * k)), max(1, round(h * k)))
    ch = [np.asarray(Image.fromarray(p[..., c]).resize(size, Image.BOX if k < 0.5 else Image.LANCZOS)) for c in range(4)]
    q = np.stack(ch, -1).clip(0, 255)
    al = q[..., 3:].copy()
    q[..., :3] = np.where(al > 1, q[..., :3] * 255.0 / np.maximum(al, 1), 0)
    q[al[..., 0] <= 6] = 0
    return Image.fromarray(q.clip(0, 255).round().astype(np.uint8), "RGBA")


os.makedirs(OUT, exist_ok=True)
sheets: dict = {}
for name, (f, x0, y0, x1, y1, keep) in PIECES.items():
    if f not in sheets:
        print(f)
        raw = np.array(Image.open(os.path.join(SRC, f + ".png")).convert("RGBA"))
        opaque = raw[..., 3].min() == 255
        raw = drop_logo(raw)
        sheets[f] = key_black(raw) if opaque else raw
    a = sheets[f][y0:y1, x0:x1].copy()
    lab, n = ndimage.label(a[..., 3] > 40, np.ones((3, 3)))
    if keep == "main":
        sizes = ndimage.sum(a[..., 3] > 40, lab, range(1, n + 1))
        a[~ndimage.binary_dilation(lab == int(np.argmax(sizes)) + 1, iterations=3)] = 0
    ys, xs = np.nonzero(a[..., 3] > 40)
    im = small(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], SIDE)
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
    print("  %s %s" % (name, im.size))
