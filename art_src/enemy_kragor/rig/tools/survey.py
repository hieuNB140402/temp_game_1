"""Survey the two Kragor images: pixel grid (run lengths, best block size), alpha quality, and the parts sheet's connected components
(numbered overlay to name them). python -I survey.py <full.png> <parts.png> <work dir>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

FULL, PARTS, W = sys.argv[1], sys.argv[2], Path(sys.argv[3])


def grid(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.int32)
    rgb = a[:, :, :3]
    # columns where the colour changes from the previous column, summed over rows with alpha
    dx = (np.abs(np.diff(rgb, axis=1)).sum(2) > 24) & (a[:, 1:, 3] > 200)
    dy = (np.abs(np.diff(rgb, axis=0)).sum(2) > 24) & (a[1:, :, 3] > 200)
    cx, cy = dx.sum(0).astype(float), dy.sum(1).astype(float)
    best = {}
    for z in range(6, 40):
        sc = []
        for ph in range(z):
            sc.append(cx[ph::z].sum() / max(1, cx.sum()))
        best[z] = (max(sc), int(np.argmax(sc)))
    top = sorted(best.items(), key=lambda kv: -kv[1][0] * kv[0])[:4]
    al = a[:, :, 3]
    semi = ((al > 0) & (al < 255)).sum() / max(1, (al > 0).sum())
    return {"edges_on_grid": [(z, round(s, 3), ph) for z, (s, ph) in top], "semi_alpha_share": round(float(semi), 4)}


print("full", grid(FULL))
print("parts", grid(PARTS))
img = Image.open(PARTS).convert("RGBA")
al = np.asarray(img)[:, :, 3]
lab, n = ndi.label(al > 40, structure=np.ones((3, 3)))
objs = ndi.find_objects(lab)
comps = []
for i, sl in enumerate(objs, 1):
    ys, xs = sl
    area = int((lab[sl] == i).sum())
    if area < 200:
        continue
    comps.append({"id": i, "x": xs.start, "y": ys.start, "w": xs.stop - xs.start, "h": ys.stop - ys.start, "area": area})
print(len(comps), "components over 200 px (of", n, ")")
for c in comps:
    print(c)
(W / "components.json").write_text(json.dumps(comps))
np.save(W / "labels.npy", lab)
v = Image.new("RGBA", img.size, (255, 255, 255, 255)); v.alpha_composite(img)
d = ImageDraw.Draw(v)
for c in comps:
    d.rectangle([c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]], outline=(0, 160, 255), width=4)
    d.text((c["x"] + 4, c["y"] + 2), str(c["id"]), fill=(255, 0, 0), font_size=44)
v.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(W / "components.png")
