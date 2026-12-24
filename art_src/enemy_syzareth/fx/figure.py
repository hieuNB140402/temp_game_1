"""His own shape as a flat thing: the silhouette of any pose of the rig, laid on the cells of a sheet through a 2x2 matrix (standing, lying on the floor, or half risen)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "rig/tools")]
import syzareth_pose as vp  # noqa: E402
import syzareth_solve as sv  # noqa: E402

SHOW = 0.9594 / 4.96      # cells (the hero's pixel) for a rig px
SKIP = {"flame_arm_l", "flame_arm_r", "core", "ground"}


class Figure:
    def __init__(self, rig_dir: Path, form: str = ""):
        self.d = json.loads((rig_dir / "rig.json").read_text()); self.P = {p["name"]: p for p in self.d["parts"]}; self.R = vp.Rig(self.P); self.gx, self.gy = self.d["ground"]
        n = self.d["flicker"]["frames"]; self.moved = self.d["forms"]["twin"]["origins"] if form else {}; self.T = {}
        for k, p in self.P.items():
            i = Image.open(rig_dir / form / p["texture"]).convert("RGBA"); i = i.crop((0, 0, i.width // n, i.height)) if k in self.d["flicker"]["parts"] else i; self.T[k] = i.getchannel("A")

    def pose(self, spec: dict) -> dict: return sv.solve(self.R, spec, [])

    def at(self, pose: dict, joint: str, xy: tuple, m: np.ndarray, ox: float, oy: float) -> tuple:
        a, b = self.R.point(pose, joint, xy); v = m @ np.array([a - self.gx, b - self.gy]); return ox + v[0], oy + v[1]

    def mask(self, pose: dict, w: int, h: int, m: np.ndarray, ox: float, oy: float, skip: set = SKIP, sup: int = 3) -> np.ndarray:
        """True where he is. m: rig px about his feet -> cells; (ox, oy) the cell of his feet."""
        im = Image.new("L", (w * sup, h * sup), 0)
        for n in self.P:
            if n in skip: continue
            a, b, c, d, x, y = self.R.matrix(pose, n); o = self.moved.get(n, self.P[n]["origin"]); px, py = o[0] - self.P[n]["pivot"][0], o[1] - self.P[n]["pivot"][1]
            L = np.array([[a, b, a * px + b * py + x - self.gx], [c, d, c * px + d * py + y - self.gy], [0, 0, 1]])
            G = np.eye(3); G[:2, :2] = m * sup; G[0, 2], G[1, 2] = ox * sup, oy * sup; M = G @ L
            if abs(np.linalg.det(M)) < 1e-9: continue
            im.paste(255, (0, 0), self.T[n].transform(im.size, Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()), Image.BILINEAR))
        return np.asarray(im).reshape(h, sup, w, sup).mean((1, 3)) > 96


def field(m: np.ndarray) -> np.ndarray:
    """How deep inside a mask (cells, over 0 = in)."""
    return ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m) + np.where(m, -0.5, 0.5)


UP = np.array([[1.0, 0.0], [0.0, 1.0]]) * SHOW
DOWN = np.array([[0.0, 0.92], [0.42, 0.0]]) * SHOW      # on the stones, its head to the hero


def peel(u: float, big: float = 1.0) -> np.ndarray: return (DOWN * (1 - u) + UP * u) * (1 + (big - 1) * u)
