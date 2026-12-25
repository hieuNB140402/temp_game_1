"""What it leaves in the air as it comes in (rig/tools/wip/landing.py), 60 fps: python -I landing.py <out dir>
  enter_plumes  five feathers shaken loose by the braking beat rock down round it and lie a moment (1.25 s; pivot: the stones under it; begins with the beat)"""
import sys
from pathlib import Path

import numpy as np

OUT = sys.argv[1]
sys.path.insert(0, str(Path(__file__).parent))
from states import FPS, Flock  # noqa: E402
from plume import Pic, save  # noqa: E402

W, H, CX, FY = 150, 104, 75, 98
r = np.random.default_rng(11)
fl = Flock(r, 5, (CX, FY - 66), (34, 12), (-160, -20), (40, 120), (14, 20), 3.2, 58, 0.0, (0.0, 0.10))
for i, f in enumerate(fl.f): f["x"] = CX + (-46, -24, 14, 34, 52)[i]
fr = []
for k in range(75):
    p = Pic(W, H)
    fl.draw(p, k / FPS, 1.12, FY)
    fr.append(p)
save(Path(OUT), "enter_plumes", fr, FPS, (CX, FY))
