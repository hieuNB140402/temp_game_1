"""Redraw cloth wraps as clean bands: inside a box, the pixels whose native 2x2 block is mostly cloth (tan) become bands across the limb axis,
P px apart: 1 px dark line, then cloth whose tone follows the native light. python -I wraps.py <idx.npy> <palette.json> <native_posterised.png>
<out idx.npy> <spec.json>   spec: [{"box": [x0, y0, x1, y1], "axis": [dx, dy], "period": 3, "phase": 0}, ...]"""
import json, sys
import numpy as np
from PIL import Image
idx = np.load(sys.argv[1]); meta = json.load(open(sys.argv[2])); spec = json.load(open(sys.argv[5]))
pal = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in json.load(open(sys.argv[2].replace("_contrast", "")))["palette"]]
nat = np.asarray(Image.open(sys.argv[3]).convert("RGBA"))
lut = {c: i for i, c in enumerate(pal)}
ni = np.full(nat.shape[:2], -1)
ys, xs = np.nonzero(nat[:, :, 3])
for y, x in zip(ys, xs): ni[y, x] = lut.get(tuple(int(v) for v in nat[y, x, :3]), -1)
CLOTH = {9, 10, 11, 12, 13}
LINE, DARKC, MIDC, LIGHTC, HI = 3, 9, 10, 12, 13
solid = idx >= 0
p = np.pad(solid, 1)
inner = solid & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
n = 0
for sp in spec:
    x0, y0, x1, y1 = sp["box"]; ax = np.array(sp["axis"], float); ax /= np.linalg.norm(ax); P = sp.get("period", 3); ph = sp.get("phase", 0)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not inner[y, x]: continue
            blk = ni[2 * y:2 * y + 2, 2 * x:2 * x + 2].ravel()
            if (np.isin(blk, list(CLOTH))).sum() < 2: continue
            t = int(np.floor((x * ax[0] + y * ax[1]) + ph)) % P
            light = np.mean([v for v in blk if v in CLOTH])
            if t == 0: c = LINE
            elif t == 1: c = LIGHTC if light >= 11 else MIDC
            else: c = MIDC if light >= 11 else DARKC
            if t == 1 and light >= 12.5: c = HI
            idx[y, x] = c; n += 1
np.save(sys.argv[4], idx); print("wrap px", n)
