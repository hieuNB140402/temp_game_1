"""Bakes the poses the dodge leaves behind, on the art grid, for states.py: python -I shades.py <built rig dir>. Run it again when the art changes."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
here = Path(__file__).parent; rig = sys.argv[1]
sys.path.insert(0, str(here.parent / "rig" / "tools")); sys.argv = ["x", rig]
import preview as p  # noqa: E402
p.K = 1.0; G = p.r["grid"]
S = p.r["size"]; gx, gy = (v / p.r["scale"] for v in p.r["ground"])   # ground is in display units
bg = np.array([62, 66, 82])
for name, clip, t in (("shade_0", "parry_dodge", 0.0), ("shade_1", "parry_dodge", 0.05), ("rush_0", "veyr_strike", 0.09), ("rush_1", "veyr_strike", 0.15), ("rush_2", "veyr_strike", 0.21)):
    a = np.asarray(p.draw(p.r["anims"][clip], t).convert("RGB")).astype(int)
    c = np.full((90, 80, 3), bg)   # cells: the left edge 45 units (270 rig px) before her ground, the top 102 over it
    for r in range(90):
        for k in range(80):
            y, x = int(gy) - 612 + G // 2 + r * G, int(gx) - 270 + G // 2 + k * G
            if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: c[r, k] = a[y, x]
    on = np.abs(c - bg).sum(2) > 14
    Image.fromarray(np.dstack([c, on * 255]).astype(np.uint8)).save(here / f"{name}.png"); print(name, on.shape, int(on.sum()))
