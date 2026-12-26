"""His picture in the ARCHIVE: the idle pose on its own grid, one pixel a cell. (tools/rig/archive_portraits.gd draws every unit at 0.8271; he is shown at 0.775, so it would blur him.)
Usage: python portrait.py <rig folder> <project>"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; rig, out = sys.argv[1:3]
sys.argv = ["pose", rig]; sp = importlib.util.spec_from_file_location("pose", HERE.parent / "fx" / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
a = np.asarray(m.draw("idle", 0.0)).copy(); ys, xs = np.nonzero(a[..., 3]); im = Image.fromarray(a[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]); im.save(out + "/assets/sprites/ui/archive/enemy_half_given.png", optimize=True); print(im.size)
