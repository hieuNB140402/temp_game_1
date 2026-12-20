"""Flipbook frames (flip_from_gif.py's kNN.png on its canvas) -> one packed sheet in the rig folder and the rig.json clips that show them.
python -I pack_flip.py <rig dir> <frames dir> <spec.json> [<frames dir> <spec.json> ...]   (every skill's frames on one sheet, the first spec's)
spec: {"sheet": "flip_ham.png", "clips": {name: {"duration", "hit", "frames": [[t, k], ...], "fx": {...}, "points": {name: [k, x, y]}}}}
A frame's place: canvas art px (i, j) is art (art_x0 + i, art_y0 + j) of the approved 128 picture, rig px (720 viewport) 4 x + 126, 4 y + 160.
The point of a clip ([k, x, y]: canvas art px in frame k) is written in rig px."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

RIG = Path(sys.argv[1])
SETS = [(Path(sys.argv[i]), json.load(open(sys.argv[i + 1]))) for i in range(2, len(sys.argv) - 1, 2)]
rig = json.loads((RIG / "rig.json").read_text())
G = int(rig.get("grid", 4))


def to_rig(i, j, canvas):
    return [G * (canvas["art_x0"] + i) + 126, G * (canvas["art_y0"] + j) + 160]


PAD = 2
used = [(si, int(k)) for si, (_, spec) in enumerate(SETS) for k in sorted({int(k) for c in spec["clips"].values() for _, k in c["frames"]})]
canvases = [json.loads((fr / "canvas.json").read_text()) for fr, _ in SETS]
crops = {}
for si, k in used:
    a = np.asarray(Image.open(SETS[si][0] / f"k{k:02d}.png").convert("RGBA"))
    ys, xs = np.nonzero(a[:, :, 3])   # a 2 px clear margin round each frame: the unit's outline is drawn inside the frame's quad
    a = np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0))); y0, x0 = int(ys.min()), int(xs.min())
    crops[(si, k)] = (Image.fromarray(a[y0:ys.max() + 1 + 2 * PAD, x0:xs.max() + 1 + 2 * PAD]), x0 - PAD, y0 - PAD)
WMAX = 1024
x = y = row_h = 0
place = {}
for k in sorted(used, key=lambda k: -crops[k][0].height):
    im = crops[k][0]
    if x + im.width + 1 > WMAX:
        x, y, row_h = 0, y + row_h + 1, 0
    place[k] = (x, y); x += im.width + 1; row_h = max(row_h, im.height)
sheet = Image.new("RGBA", (WMAX, y + row_h), (0, 0, 0, 0))
rects, index = [], {}
for si, k in used:
    im, cx, cy = crops[(si, k)]
    sx, sy = place[(si, k)]
    sheet.paste(im, (sx, sy))
    index[(si, k)] = len(rects)
    rects.append([sx, sy, im.width, im.height] + to_rig(cx, cy, canvases[si]))
name0 = SETS[0][1]["sheet"]
old = (rig.get("flip", {}) or {}).get("sheet", "")
if old and old != name0 and (RIG / old).exists(): (RIG / old).unlink()   # one sheet for every flipbook clip
sheet.save(RIG / name0)
rig["flip"] = {"sheet": name0, "rects": rects}
for si, (_, spec) in enumerate(SETS):
    for name, c in spec["clips"].items():
        a = {"duration": c["duration"], "loop": False, "tracks": [], "flip": [[t, index[(si, int(k))]] for t, k in c["frames"]]}
        for k in ("hit", "stay"):
            if k in c: a[k] = c[k]
        if "fx" in c: a["fx"] = c["fx"]
        if "marks" in c: a["marks"] = c["marks"]   # EnemyFlipFx: [t, kind, {params}], places named from the points
        if "points" in c: a["points"] = {p: to_rig(v[1], v[2], canvases[si]) for p, v in c["points"].items()}
        rig["anims"][name] = a
(RIG / "rig.json").write_text(json.dumps(rig, indent=1))
print("sheet", name0, sheet.size, "frames", len(rects), "clips", [n for _, sp in SETS for n in sp["clips"]])
