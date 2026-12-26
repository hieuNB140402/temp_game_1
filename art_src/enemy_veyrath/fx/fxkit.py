"""Pixel tools for the Skullbeak's effects: everything is drawn on the art grid with hard edges (1 px = 1 art px, 3.31 pt in battle), in
the bird's own colours. save() writes an FxFlip sheet: <out>/<name>/sheet.png + sheet.json."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

INK, NIGHT, SLATE, STEEL, MIST = (12, 11, 18), (34, 34, 48), (58, 61, 84), (96, 102, 134), (164, 172, 204)
WINE, ROSE, BLOOD, EMBER, HOT = (72, 34, 56), (132, 62, 88), (176, 20, 34), (238, 70, 60), (255, 196, 168)
BONE, PALE = (206, 184, 146), (242, 232, 204)


class Frame:
    def __init__(self, w: int, h: int):
        self.a = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, m: np.ndarray, col: tuple, alpha: int = 255) -> None:
        self.a[m] = (*col, alpha)

    def feather(self, cx: float, cy: float, ang: float, length: float, width: float, bright: bool = False, curve: float = 0.0, outline: bool = True) -> None:
        """A feather centred on (cx, cy), its tip pointing along ang (deg, 0 = right, 90 = down)."""
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dx, dy = self.x - cx, self.y - cy
        u = (dx * c + dy * s) / (length / 2.0)
        v = -dx * s + dy * c - curve * (u * u - 0.4)
        inside = np.abs(u) < 1.0
        hw = np.where(inside, width / 2.0 * np.sqrt(np.clip(1 - np.clip(u, -1, 1) ** 2, 0, 1)) * (0.75 + 0.35 * np.clip(-u, -1, 1)), -9)
        quill = (u < -0.62) & (u > -1.25)
        hw = np.where(quill, 0.55, hw)
        body = np.abs(v) <= hw
        if outline:
            m = (np.abs(v) <= hw + 1.0) & (np.abs(u) < 1.0 + 1.6 / length) | quill & (np.abs(v) < 1.3)
            self.put(m & ~body & (self.a[..., 3] == 0), INK)
        self.put(body & (v >= 0), SLATE if bright else (44, 45, 64))
        self.put(body & (v < 0), STEEL if bright else (78, 83, 112))
        self.put(body & (u > 0.5), ROSE if bright else WINE)
        self.put(body & (u > 0.5) & (v < 0) & (hw > 1.2), EMBER if bright else ROSE)
        self.put((np.abs(v) < 0.55) & (np.abs(u) < 1.05) & (u < (0.72 if bright else -0.45)), PALE if bright else BONE)

    def disc(self, cx: float, cy: float, r: float, col: tuple, sy: float = 1.0) -> None:
        self.put((self.x - cx) ** 2 + ((self.y - cy) / sy) ** 2 <= r * r, col)

    def line(self, x0: float, y0: float, x1: float, y1: float, w0: float, w1: float, col: tuple) -> None:
        """A tapering stroke from width w0 to w1."""
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 0.05: self.disc(x0, y0, w0 / 2.0, col); return          # a stroke of no length would cover the whole sheet
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        t = ((self.x - x0) * ux + (self.y - y0) * uy) / d
        v = np.abs(-(self.x - x0) * uy + (self.y - y0) * ux)
        self.put((t >= 0) & (t <= 1) & (v <= (w0 + (w1 - w0) * t) / 2.0), col)

    def cross(self, cx: float, cy: float, r: float, col: tuple) -> None:
        cx, cy = math.floor(cx) + 0.5, math.floor(cy) + 0.5
        self.put((np.abs(self.x - cx) + 2.2 * np.minimum(np.abs(self.x - cx), np.abs(self.y - cy)) * 1.4 + np.abs(self.y - cy)) <= r, col)


def save(out: Path, name: str, frames: list, fps: float, pivot: tuple, loop: bool = False) -> None:
    a = [f.a for f in frames]
    h, w = a[0].shape[:2]
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    cols = min(len(a), 4096 // w)          # rows: a texture may not be wider than 16384 px (and is smaller this way)
    rows = [np.concatenate(a[i:i + cols] + [np.zeros_like(a[0])] * (cols - len(a[i:i + cols])), 1) for i in range(0, len(a), cols)]
    Image.fromarray(np.concatenate(rows, 0)).save(d / "sheet.png")
    ms = int(round(1000.0 / fps))
    fr = [{"filename": "%s %d" % (name, k), "frame": {"x": k % cols * w, "y": k // cols * h, "w": w, "h": h}, "duration": ms} for k in range(len(a))]
    m = {"image": "sheet.png", "size": {"w": w * cols, "h": h * len(rows)}, "loop": loop, "pivot": list(pivot)}
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": m}, indent=1))
    print(name, len(a), "frames", (w, h), "%.2f s" % (len(a) / fps), "loop" if loop else "")
