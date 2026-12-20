"""Rig-part owner map of the clean 128 image: the top-most rig part (skeleton.Z) whose fitted sheet pieces cover a pixel owns it; pixels no
sheet piece covers (the outline, the back hump) go to the nearest owned pixel's part; then the hand corrections (fixes.json: per part, polygons
in 128 px, applied in file order, each only over solid pixels). python -I owner_map.py <parts dir> <clean.png> <fixes.json> <out owners.npy>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk
P = Path(sys.argv[1]); clean = np.asarray(Image.open(sys.argv[2]).convert("RGBA")); fixes = json.load(open(sys.argv[3])) if Path(sys.argv[3]).exists() else []
z = np.load(P / "sheet128.npz")
names = list(sk.PARTS)
solid = clean[:, :, 3] > 128
own = np.full((128, 128), -1, np.int32)
for n in sorted(names, key=lambda n: sk.PARTS[n][2]):
    m = np.zeros((128, 128), bool)
    for s in sk.SHEET.get(n, []):
        m |= z[f"m_{s}"]
    own[m & solid] = names.index(n)
free = solid & (own < 0)
_, (iy, ix) = ndi.distance_transform_edt(own < 0, return_indices=True)
own[free] = own[iy[free], ix[free]]
for f in fixes:
    img = Image.new("L", (128, 128), 0)
    ImageDraw.Draw(img).polygon([tuple(p) for p in f["poly"]], fill=1)
    m = (np.asarray(img) > 0) & solid
    if "from" in f:
        m &= np.isin(own, [names.index(x) for x in f["from"]])
    own[m] = names.index(f["part"])
own[~solid] = -1
np.save(sys.argv[4], own)
for i, n in enumerate(names):
    print(f"{n:12s} {int((own == i).sum()):5d}", end="   " if i % 4 != 3 else "\n")
print()
