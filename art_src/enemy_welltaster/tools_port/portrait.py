"""His picture in the ARCHIVE: the idle pose on its own grid, one pixel a cell. (tools/rig/archive_portraits.gd draws every unit at 0.8271; one cell of his is 4 rig px, so it would blur him.)
His dark hide is lifted: the card behind it is dark too. Usage: python portrait.py <rig folder> <project>"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; rig, out = sys.argv[1:3]
sys.argv = ["pose", rig]; sp = importlib.util.spec_from_file_location("pose", HERE.parent / "fx" / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.use(rig)
a = np.asarray(m.draw("idle", 0.0)).copy(); ys, xs = np.nonzero(a[..., 3]); on = a[..., 3] > 0; v = a[on][:, :3].astype(float); g = v[:, 1] > v[:, [0, 2]].max(1) * 1.3; v[~g] = np.clip(v[~g] * 1.55 + 14, 0, 215); a[on] = np.concatenate([v, np.full((len(v), 1), 255.0)], 1).astype(np.uint8); im = Image.fromarray(a[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]); im.save(out + "/assets/sprites/ui/archive/enemy_welltaster.png", optimize=True); print(im.size)
