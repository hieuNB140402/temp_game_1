"""Pixel tools for Valeria's effects: hard edges, flat tones, one cell = 1 art px = 4.963 pt in battle, the same as every hero.
The effects are written in units of 4.254 pt (6 rig px, like the clips); Frame lays them on the cells. Z = units a cell is wide: 7/6 keeps an effect's size,
1 draws one unit a cell, so that it comes out a sixth larger (the cuts whose radius is her longer sword). save() writes an FxFlip sheet."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image



Z = 7.0 / 6.0


def cells(n: float) -> int: return int(math.ceil(n / Z - 1e-6))


def grain_of(rng, h: float, w: float) -> np.ndarray:
    """Noise, one value a cell."""
    return rng.random((int(math.ceil(h)), int(math.ceil(w))))[:cells(h), :cells(w)]


class Frame:
    def __init__(self, w: float, h: float):
        w, h = cells(w), cells(h)
        self.a = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        self.x, self.y = (xx + 0.5) * Z, (yy + 0.5) * Z

    def put(self, m: np.ndarray, col: tuple, alpha: int = 255) -> None:
        self.a[m] = (*col, alpha)

    def disc(self, cx: float, cy: float, r: float, col: tuple, sy: float = 1.0) -> None:
        r = min(r * Z, r + 0.25)   # a small one still finds a cell
        self.put((self.x - cx) ** 2 + ((self.y - cy) / sy) ** 2 <= r * r, col)

    def line(self, x0: float, y0: float, x1: float, y1: float, w0: float, w1: float, col: tuple) -> None:
        """A tapering stroke from width w0 to w1."""
        if math.hypot(x1 - x0, y1 - y0) < 0.05: return   # no length: the distance test would fill the whole picture
        d = max(1e-6, math.hypot(x1 - x0, y1 - y0))
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        t = ((self.x - x0) * ux + (self.y - y0) * uy) / d
        v = np.abs(-(self.x - x0) * uy + (self.y - y0) * ux)
        half = (w0 + (w1 - w0) * t) / 2.0
        self.put((t >= 0) & (t <= 1) & (v <= np.minimum(half * Z, half + 0.25)), col)   # a hair stays one cell wide

    def cross(self, cx: float, cy: float, r: float, col: tuple) -> None:
        cx, cy = (math.floor(cx / Z) + 0.5) * Z, (math.floor(cy / Z) + 0.5) * Z
        self.put((np.abs(self.x - cx) + 2.2 * np.minimum(np.abs(self.x - cx), np.abs(self.y - cy)) * 1.4 + np.abs(self.y - cy)) <= r, col)


def save(out: Path, name: str, frames: list, fps: float, pivot: tuple, loop: bool = False) -> None:
    a = [f.a for f in frames]
    h, w = a[0].shape[:2]
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    cols = max(1, min(len(a), 2048 // w)); rows = -(-len(a) // cols)   # no sheet wider than 2048
    im = np.zeros((rows * h, cols * w, 4), np.uint8)
    for k, c in enumerate(a): im[k // cols * h:(k // cols + 1) * h, k % cols * w:(k % cols + 1) * w] = c
    Image.fromarray(im).save(d / "sheet.png")
    ms = int(round(1000.0 / fps))
    fr = [{"filename": "%s %d" % (name, k), "frame": {"x": k % cols * w, "y": k // cols * h, "w": w, "h": h}, "duration": ms} for k in range(len(a))]
    m = {"image": "sheet.png", "size": {"w": w * cols, "h": h * rows}, "loop": loop, "pivot": [round(v / Z, 3) for v in pivot]}
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": m}, indent=1))
    print(name, len(a), "frames", (w, h), "%.2f s" % (len(a) / fps), "loop" if loop else "")
