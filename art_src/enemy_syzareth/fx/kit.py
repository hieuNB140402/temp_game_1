"""Pixel tools for Syzareth's effects: hard edges, 3 or 4 flat tones a thing. On the rig a cell is one of his own pixels (2 rig px); in the arena effects use the
hero's pixel. save() writes an FxFlip sheet (out/<name>/sheet.png + sheet.json, 60 fps), pack.py then makes it small."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

FPS = 60.0
INK, COAL, ASH = (14, 11, 16), (40, 33, 38), (92, 80, 82)
WINE, RED, FIRE, GOLD, LIGHT = (96, 20, 14), (188, 48, 18), (248, 116, 28), (255, 196, 84), (255, 244, 208)      # the sun
NIGHT, DUSK, VEIL, SILVER, MOON = (26, 20, 42), (66, 58, 104), (124, 128, 186), (198, 210, 244), (250, 252, 255)   # the moon
SUN_T, MOON_T = (WINE, RED, FIRE, GOLD, LIGHT), (NIGHT, DUSK, VEIL, SILVER, MOON)


class Frame:
    def __init__(self, w: int, h: int):
        self.a = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, m: np.ndarray, col: tuple) -> None:
        self.a[m] = (*col, 255)

    def disc(self, cx, cy, r, col, sy=1.0) -> None:
        self.put((self.x - cx) ** 2 + ((self.y - cy) / sy) ** 2 <= r * r, col)

    def line(self, x0, y0, x1, y1, w0, w1, col) -> None:
        d = max(1e-6, math.hypot(x1 - x0, y1 - y0)); ux, uy = (x1 - x0) / d, (y1 - y0) / d
        t = ((self.x - x0) * ux + (self.y - y0) * uy) / d
        self.put((t >= 0) & (t <= 1) & (np.abs(-(self.x - x0) * uy + (self.y - y0) * ux) <= (w0 + (w1 - w0) * t) / 2.0), col)

    def poly(self, pts, col) -> None:
        """A filled convex shape."""
        m = np.ones_like(self.x, bool); s = 0.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]): s += ax * by - bx * ay
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]): m &= ((bx - ax) * (self.y - ay) - (by - ay) * (self.x - ax)) * (1 if s > 0 else -1) >= 0
        self.put(m, col)

    def shard(self, cx, cy, ang, size, dark, mid, edge) -> None:
        """A splinter of black glass: a dark kite, one lit facet, a burning edge."""
        c, s = math.cos(ang), math.sin(ang)
        P = lambda u, v: (cx + (u * c - v * s) * size, cy + (u * s + v * c) * size)
        self.poly([P(1.35, 0), P(0.1, 0.62), P(-0.9, 0.1), P(-0.1, -0.55)], edge)
        self.poly([P(1.0, 0), P(0.1, 0.4), P(-0.9, 0.1), P(-0.1, -0.55)], dark)
        self.poly([P(0.8, -0.05), P(0.0, 0.0), P(-0.6, 0.0), P(-0.1, -0.42)], mid)


def flame(f: Frame, x, y, ang, length, width, tones, wob=0.0) -> None:
    """A tongue of fire from (x, y) along ang (radians), its body bent by wob, in four tones."""
    c, s = math.cos(ang), math.sin(ang)
    dx, dy = f.x - x, f.y - y
    u = (dx * c + dy * s) / max(1.0, length); v = -dx * s + dy * c
    v = v - wob * np.sin(np.clip(u, 0, 1) * 4.2) * width * 0.5
    prof = np.where((u >= -0.06) & (u <= 1), np.power(np.clip(1 - u, 0, 1), 0.75) * np.minimum(1.0, 0.45 + 2.6 * np.clip(u, 0, 1)), -1)
    for k, t in ((1.0, tones[0]), (0.74, tones[1]), (0.46, tones[2]), (0.22, tones[3])):
        f.put((np.abs(v) <= prof * width / 2 * k) & (prof > 0) & (u <= 0.35 + 0.65 * k), t)


THIN = False      # bend.py turns it on: sheets as wide as the field are made light
L_, R_ = 62, 308      # of a sheet 404 cells wide, the columns a phone can see, and 10 more for a shake


def save(out: Path, name: str, frames: list, pivot: tuple, loop: bool = False, fps: float = FPS) -> None:
    a = [f.a if isinstance(f, Frame) else f for f in frames]
    h, w = a[0].shape[:2]
    if THIN and h * w >= 100000 and fps > 45: a, fps = a[::2], fps / 2      # a sheet as wide as the screen: 30 pictures a second, or an attack takes 30 MB
    if THIN and w == 404 and pivot[0] == 128.0:      # what only a fold or a tablet shows goes into a sheet of its own, <name>_wide, which a phone never reads (RigForm.wide)
        rest = [f.copy() for f in a]
        for f in rest: f[:, L_:R_] = 0
        a = [f[:, L_:R_] for f in a]; pivot = (pivot[0] - L_, pivot[1]); w = R_ - L_
        if any(f[..., 3].any() for f in rest): save(out, name + "_wide", rest, (128.001, pivot[1]), loop, fps)
    d = Path(out) / name; d.mkdir(parents=True, exist_ok=True)
    cols = max(1, min(len(a), 4096 // w))
    rows = [np.concatenate(a[i:i + cols] + [np.zeros_like(a[0])] * (cols - len(a[i:i + cols])), 1) for i in range(0, len(a), cols)]
    Image.fromarray(np.concatenate(rows, 0)).save(d / "sheet.png")
    fr = [{"filename": "%s %d" % (name, k), "frame": {"x": k % cols * w, "y": k // cols * h, "w": w, "h": h}, "duration": int(round(1000.0 / fps))} for k in range(len(a))]
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": w * cols, "h": h * len(rows)}, "loop": loop, "pivot": list(pivot)}}))
    print(name, len(a), "frames", (w, h), "%.2f s" % (len(a) / fps), "loop" if loop else "")
