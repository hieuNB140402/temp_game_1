"""Which rig part owns each pixel of the approved 128 image (work/grid/full_clean_128.png).
The fitted sheet parts (fit.json, full.png space, PIL angles) are composed one at a time, brought onto the 128 grid the clean pass used
(x' = (x + 8) / 16, y' = (y + 7) / 16 - 3: 8 px snap at phase x 0 / y 1, 2:1, a 3 row lift) and the top-most covering part owns the pixel.
Writes <out>/sheet128.npz (per sheet part: mask and RGBA on the 128 grid) and <out>/owners_sheet.npy (-1 or the index into ORDER).
python -I owners.py <sheet parts dir> <fit.json> <full_clean_128.png> <out dir>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

SH, FIT, CLEAN, OUT = Path(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3], Path(sys.argv[4])
OUT.mkdir(parents=True, exist_ok=True)
ORDER = FIT["_order"]                       # back to front
clean = np.asarray(Image.open(CLEAN).convert("RGBA"))
H = W = 128
masks, rgbas = {}, {}
for n in ORDER:
    t = FIT[n]
    p = Image.open(SH / f"sheet_{n}.png").convert("RGBA")
    s = t["scale"]
    p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
    p = p.rotate(t["angle"], resample=Image.BICUBIC, expand=True)
    x0, y0 = round(t["cx"] - p.width / 2), round(t["cy"] - p.height / 2)
    big = Image.new("RGBA", (2048 + 64, 2048 + 64), (0, 0, 0, 0))
    big.alpha_composite(p, (x0 + 8, y0 + 7 - 48 + 48))      # +8 / +7: the clean grid's phase (cell C spans x in [16C - 8, 16C + 8))
    a = np.asarray(big).astype(np.float32)[:2048 + 48, :2048 + 48]
    a = a[:2048, :2048]
    cells = a.reshape(128, 16, 128, 16, 4)
    al = cells[..., 3].mean(axis=(1, 3)) / 255.0
    wsum = cells[..., 3].sum(axis=(1, 3))[..., None]
    rgb = (cells[..., :3] * cells[..., 3:4]).sum(axis=(1, 3)) / np.maximum(1.0, wsum)
    m = al >= 0.5
    m = np.roll(m, -3, 0); rgb = np.roll(rgb, -3, 0)
    masks[n] = m
    rgbas[n] = np.concatenate([rgb, (m * 255.0)[..., None]], -1)
solid = clean[:, :, 3] > 128
owner = np.full((H, W), -1, np.int32)
for i, n in enumerate(ORDER):              # later (front) parts overwrite
    owner[masks[n]] = i
union = np.zeros((H, W), bool)
for n in ORDER:
    union |= masks[n]
iou = (union & solid).sum() / (union | solid).sum()
print(f"sheet parts on the clean grid: IoU {iou:.3f}  clean only {(solid & ~union).sum()}  sheet only {(union & ~solid).sum()}")
np.savez_compressed(OUT / "sheet128.npz", **{f"m_{n}": masks[n] for n in ORDER}, **{f"c_{n}": rgbas[n] for n in ORDER})
np.save(OUT / "owners_sheet.npy", owner)
json.dump(ORDER, open(OUT / "order.json", "w"))
