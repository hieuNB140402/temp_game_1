"""Cut Malvok's parts out of the labelled sheet (path.png): keep each part's connected pixels plus nearby non-text fragments, drop the label glyphs
and the corner sparkle. Writes work/sheet_<name>.png (RGBA crops) and work/sheet_parts.json ({name: [x, y]} top-left in sheet px)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# component bbox centres (sheet px) -> part name; read off the labelled sheet
SEEDS = {
    "head": (260, 240), "horn_a": (572, 210), "horn_b": (723, 205), "jaw": (258, 481),
    "torso": (663, 760), "cape": (1072, 876), "pauldron_r": (1338, 738), "fore_r": (1436, 952), "claw_r": (1380, 1155),
    "arm_l": (400, 752), "fore_l": (323, 960), "claw_l": (297, 1144), "pelvis": (660, 1100), "loincloth": (660, 1408),
    "thigh_l": (420, 1412), "thigh_r": (840, 1424), "shin_l": (360, 1674), "shin_r": (917, 1695), "foot_l": (333, 1893), "foot_r": (979, 1911),
    "tail_base": (1372, 1433), "tail_mid": (1643, 1578), "tail_tip": (1819, 1480), "sword_sheet": (1848, 882),
}
SPINES = [(1624, 1800), (1508, 1820), (1723, 1844), (1431, 1880), (1780, 1911)]

img = np.asarray(Image.open(SRC).convert("RGBA")).astype(np.int32)
alpha = img[:, :, 3]
lab, n = ndi.label(alpha > 0, structure=np.ones((3, 3)))
objs = ndi.find_objects(lab)


def comp_at(x: int, y: int) -> int:
    best, bd = 0, 1e9
    for i, sl in enumerate(objs):
        ys, xs = sl
        cx, cy = (xs.start + xs.stop) / 2, (ys.start + ys.stop) / 2
        size = (xs.stop - xs.start) * (ys.stop - ys.start)
        if size < 1500:
            continue
        d = (cx - x) ** 2 + (cy - y) ** 2
        if d < bd:
            best, bd = i + 1, d
    return best


def is_text(i: int) -> bool:
    sl = objs[i - 1]
    m = lab[sl] == i
    px = img[sl][m]
    op = px[:, 3] > 160
    if not op.any():
        return True   # pure antialias fringe: decided by distance below
    rgb = px[op, :3]
    mean = rgb.mean()
    sat = (rgb.max(1) - rgb.min(1)).mean()
    return mean < 26 and sat < 7


text_mask = np.zeros_like(alpha, dtype=bool)
for i in range(1, n + 1):
    if is_text(i):
        sl = objs[i - 1]
        text_mask[sl] |= lab[sl] == i
# a glyph's light antialias halo touches the glyph: grow the text mask over low-alpha pixels next to it
halo = ndi.binary_dilation(text_mask, iterations=3) & (alpha < 200)
text_mask |= halo

meta = {}
for name, seed in list(SEEDS.items()) + [(f"spine_{k}", s) for k, s in enumerate(SPINES)]:
    ci = comp_at(*seed)
    core = lab == ci
    near = ndi.binary_dilation(core, iterations=6)
    keep = core.copy()
    # small fragments of the same part (claw tips, spikes) that the antialias split off
    for i in np.unique(lab[near & ~core]):
        if i == 0 or i == ci:
            continue
        sl = objs[i - 1]
        if (sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) > 4000:
            continue   # another part
        if is_text(i):
            continue
        keep |= lab == i
    keep &= ~text_mask
    ys, xs = np.where(keep)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = img[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1]] = 0
    Image.fromarray(crop.astype(np.uint8), "RGBA").save(OUT / f"sheet_{name}.png")
    meta[name] = [int(x0), int(y0)]
(OUT / "sheet_parts.json").write_text(json.dumps(meta, indent=1))
print(json.dumps({k: v for k, v in meta.items()}))
