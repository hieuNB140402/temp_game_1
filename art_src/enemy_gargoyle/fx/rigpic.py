"""A pose of a 64 grid rig as clean art pixels (one cell of the rig's grid = one pixel): every cell looks up the picture that covers its middle, so a
turned part stays on the grid. Used by the entrances (fx/waking.py here; the Spearman and the Kobold share it)."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image


class RigPic:
    def __init__(self, rig_dir: Path, pose_mod):
        self.d = json.loads((rig_dir / "rig.json").read_text())
        self.g = float(self.d["grid"])
        self.ax, self.ay = self.d["ground"]
        self.parts = {p["name"]: p for p in self.d["parts"]}
        self.rig = pose_mod.Rig(self.parts)
        self.img = {n: np.asarray(Image.open(rig_dir / p["texture"]).convert("RGBA")) for n, p in self.parts.items()}

    def pose_at(self, clip: str, t: float) -> dict:
        out = {}
        for tr in self.d["anims"][clip]["tracks"]:
            ks = tr["keys"]
            j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1)
            a, b = ks[max(0, j - 1)], ks[j]
            u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0])))
            out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
        return out

    def draw(self, pose: dict, w: int, h: int, px: float, py: float, only=None) -> np.ndarray:
        """w x h cells, the unit's ground point at (px, py)."""
        out = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        X, Y = (xx + 0.5 - px) * self.g + self.ax, (yy + 0.5 - py) * self.g + self.ay
        for n in sorted(self.parts, key=lambda q: self.parts[q]["z"]):
            if only is not None and n not in only: continue
            p, im = self.parts[n], self.img[n]
            x, y, a = self.rig.world(pose, n)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            u = (X - x) * c + (Y - y) * s + p["pivot"][0] - p["origin"][0]
            v = -(X - x) * s + (Y - y) * c + p["pivot"][1] - p["origin"][1]
            i, j = np.floor(u).astype(int), np.floor(v).astype(int)
            ok = (i >= 0) & (j >= 0) & (i < im.shape[1]) & (j < im.shape[0])
            q = np.zeros((h, w, 4), np.uint8)
            q[ok] = im[j[ok], i[ok]]
            m = q[..., 3] > 128
            out[m] = q[m]
        return out
