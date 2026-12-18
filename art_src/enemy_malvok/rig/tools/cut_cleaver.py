"""Cut the serrated cleaver out of full.png (blade + crossguard), and paint the grip and pommel that the fist hides, continuing the blade axis.
Writes work/cleaver.png (full px, same 16 px grid) and work/cleaver.json: {"grip": [x, y] (where the fist holds it), "tip": [x, y], "origin": [x, y]}."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FULL = sys.argv[1]
W = Path(sys.argv[2])
im = Image.open(FULL).convert("RGBA")
a = np.asarray(im).copy()

poly = [(40, 1520), (470, 1290), (530, 1170), (590, 1150), (640, 1190), (645, 1350), (690, 1420), (690, 1480), (600, 1500), (360, 1620), (300, 1650), (40, 1650)]
mask = Image.new("L", im.size, 0)
ImageDraw.Draw(mask).polygon(poly, fill=255)
m = np.asarray(mask) > 0
out = np.zeros_like(a)
out[m] = a[m]

G = 16   # full.png's pixel grid
tip = np.array([64.0, 1584.0])
guard = np.array([600.0, 1304.0])
axis = (guard - tip) / np.linalg.norm(guard - tip)
# grip: 5 cells past the guard along the axis, 2 cells thick, dark leather with a lighter wrap every other cell; then a 2x2 pommel
grip_col = [(58, 38, 30, 255), (96, 62, 42, 255)]
outline = (35, 31, 32, 255)
img = Image.fromarray(out, "RGBA")
d = ImageDraw.Draw(img)
normal = np.array([-axis[1], axis[0]])
for k in range(1, 7):
    c = guard + axis * (k * G * 0.95)
    for off in (-0.5, 0.5):
        p = c + normal * off * G
        x, y = int(p[0] // G * G), int(p[1] // G * G)
        d.rectangle([x, y, x + G - 1, y + G - 1], fill=grip_col[k % 2])
pom = guard + axis * (7.2 * G)
x, y = int(pom[0] // G * G), int(pom[1] // G * G)
d.rectangle([x - G, y - G, x + G - 1, y + G - 1], fill=(120, 84, 52, 255))
d.rectangle([x - G, y - G, x + G - 1, y + G - 1], outline=outline, width=4)

arr = np.asarray(img)
ys, xs = np.where(arr[:, :, 3] > 0)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
img.crop((x0, y0, x1, y1)).save(W / "cleaver.png")
grip = guard + axis * (3.0 * G)
json.dump({"grip": [float(grip[0] - x0), float(grip[1] - y0)], "tip": [float(tip[0] - x0), float(tip[1] - y0)], "origin": [int(x0), int(y0)],
           "axis_deg": float(np.degrees(np.arctan2(axis[1], axis[0])))}, open(W / "cleaver.json", "w"), indent=1)
print(x0, y0, x1, y1, "grip", grip, "axis", axis)
