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
    ox, oy = int(round(gx - 37 * G)), int(round(gy - 78 * G))   # cell (0, 0) of the figure
    c = np.stack([a[max(0, oy) + G // 2 + r * G, [ox + G // 2 + k * G for k in range(-8, 84)]] for r in range(-24, 80)])
    on = np.abs(c - bg).sum(2) > 14
    if name.startswith("shade"): c, on = c[22:], on[22:]
    Image.fromarray(np.dstack([c, on * 255]).astype(np.uint8)).save(here / f"{name}.png"); print(name, on.shape, int(on.sum()))
