"""The Skullbeak's effect kit, second round (2026-12-24): black feathers that bend and turn over as they fly, torn black smoke, dark blood.
Hard pixels, three or four flat tones, no translucent copies. The sheets are saved by the Lantern Warlock's fxkit (rows)."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

INK, COAL, NIGHT, SLATE, SHEEN, EDGE = (9, 8, 13), (20, 19, 29), (33, 34, 49), (55, 59, 84), (98, 106, 140), (158, 168, 200)
WINE, GORE, BLOOD, RED = (46, 10, 20), (92, 12, 24), (150, 18, 32), (214, 40, 44)
BONE, PALE = (190, 170, 134), (236, 226, 198)
DUST = ((40, 41, 52), (68, 70, 84), (104, 107, 122))


def noise(h: int, w: int, cell: int, seed: int) -> np.ndarray:
    """Smooth noise 0..1 that repeats every (h, w)."""
    r = np.random.default_rng(seed)
    gh, gw = max(2, -(-h // cell)), max(2, -(-w // cell))
    g = r.random((gh, gw))
    y, x = np.arange(h) / h * gh, np.arange(w) / w * gw
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    a = lambda i, j: g[(y0 + i) % gh][:, (x0 + j) % gw]
    return (a(0, 0) * (1 - fx) + a(0, 1) * fx) * (1 - fy) + (a(1, 0) * (1 - fx) + a(1, 1) * fx) * fy


def smoke_tex(h: int, w: int, cell: int, seed: int) -> tuple:
    """The two noises puff() wants: long torn strands, and a fine tooth."""
    a = noise(h, w, cell, seed)
    yy, xx = np.mgrid[0:h, 0:w]
    k = cell * 1.1
    warp = a[(yy + (noise(h, w, cell, seed + 1) * k).astype(int)) % h, (xx + (noise(h, w, cell, seed + 2) * k * 2).astype(int)) % w]
    return 1.0 - np.abs(warp * 2 - 1) ** 0.8, noise(h, w, 3, seed + 3)


class Pic:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, m, col) -> None:
        self.a[m] = (*col, 255)

    def _win(self, x0, y0, x1, y1):
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(self.w, int(x1) + 1), min(self.h, int(y1) + 1)
        return None if x0 >= x1 or y0 >= y1 else (slice(y0, y1), slice(x0, x1))

    def feather(self, cx, cy, ang, L, W, bend=0.0, turn=1.0, tone=0, blood=0.0, seed=0) -> None:
        """Centred on (cx, cy), the tip along ang (deg, 90 = down). bend: how far the middle bows aside (px); turn: -1..1, the vane seen
        flat (1), edge on (0) or from below (-1). tone 1: nearer the light. blood: 0..1 of the length from the tip is wet."""
        s = self._win(cx - L * 0.6 - abs(bend) - 2, cy - L * 0.6 - abs(bend) - 2, cx + L * 0.6 + abs(bend) + 2, cy + L * 0.6 + abs(bend) + 2)
        if s is None: return
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dx, dy = self.x[s] - cx, self.y[s] - cy
        u, v = (dx * c + dy * sn) / (L / 2.0), -dx * sn + dy * c
        v = v - bend * (0.5 - u * u)
        under, tk = turn < 0, max(0.34, abs(turn))
        up, lo = max(1.1, W * 0.40 * tk), max(1.1, W * 0.62 * tk)          # a flight feather: a narrow leading vane, a wide trailing one
        # the blade: a blunt root, widest past the middle, drawn out to a point
        form = np.where(u < 0.25, np.clip((u + 1.0) / 0.5, 0, 1) ** 0.7, np.sqrt(np.clip(1 - ((u - 0.25) / 0.75) ** 2, 0, 1)))
        side = np.where(v < 0, up, lo) * form
        gap = np.mod(u * L * 0.5 + np.abs(v) * 0.8 + seed * 2.3, 7.0) < 1.2                  # torn barbs
        vane = (np.abs(u) < 1.0) & (np.abs(v) <= side) & ~(gap & (np.abs(v) > side * 0.45) & (side > 1.6))
        shaft = (np.abs(v) <= 0.5) & (u > -1.0) & (u < 0.55)
        a = self.a[s]
        hi, mid, low = (SHEEN, SLATE, NIGHT) if tone else (SLATE, NIGHT, COAL)
        if under: hi, mid, low = mid, low, INK
        a[vane & (v >= 0)] = (*low, 255)
        a[vane & (v < 0)] = (*mid, 255)
        a[vane & (v < 0) & (-v > side - 1.0) & (u < 0.7)] = (*hi, 255)
        a[vane & (v >= 0) & (v > side - 1.0) & (side > 1.6)] = (*INK, 255)
        if side.max() > 1.8: a[shaft & vane] = (*(SHEEN if tone and not under else SLATE), 255)
        a[(np.abs(v) <= 0.5) & (u <= -0.96) & (u > -0.96 - 4.0 / L)] = (*BONE, 255)
        if blood > 0:
            wet = vane & (u > 1.0 - 2.0 * blood)
            a[wet] = (*GORE, 255)
            a[wet & (v < 0)] = (*BLOOD, 255)

    def puff(self, blobs: list, tex: tuple, off: tuple, wear: float, tones=(INK, COAL, NIGHT, SLATE)) -> None:
        """Torn smoke: blobs (x, y, r) only say where it is; two noises (tex: coarse, fine) shape it into ragged wisps. wear 0..1 eats it."""
        f = np.zeros(self.x.shape)
        for x, y, r in blobs:
            if r <= 0.4: continue
            f = np.maximum(f, np.clip(1.0 - np.hypot(self.x - x, self.y - y) / (r * 1.45), 0, 1))
        roll = lambda t, k: np.roll(t, (int(off[1] * k), int(off[0] * k)), (0, 1))[: self.h, : self.w]
        n = roll(tex[0], 1.0) * 0.62 + roll(tex[1], 1.5) * 0.38
        g = f * 0.95 + n * 1.25 - 1.02 - wear * 0.62
        g = np.where(f > 0.04, g, -1)
        up = np.roll(g, 2, 0)
        self.put(g > 0, tones[0])
        self.put(g > 0.09, tones[1])
        self.put((g > 0.16) & (g > up - 0.04), tones[2])
        if len(tones) > 3: self.put((g > 0.22) & (g > up + 0.05), tones[3])

    def stroke(self, pts: list, col) -> None:
        """A tapered curve through (x, y, width) points."""
        for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for k in range(n + 1):
                u = k / n
                self.dot(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, w0 + (w1 - w0) * u, col)

    def dot(self, x, y, w, col) -> None:
        if w < 0.4: return
        if w < 1.5:
            i, j = int(math.floor(x)), int(math.floor(y))
            if 0 <= i < self.w and 0 <= j < self.h: self.a[j, i] = (*col, 255)
            return
        s = self._win(x - w, y - w, x + w, y + w)
        if s is not None: self.a[s][(self.x[s] - x) ** 2 + (self.y[s] - y) ** 2 <= (w / 2.0) ** 2] = (*col, 255)

    def drop(self, x, y, vx, vy, w) -> None:
        """A drop of blood drawn along its way."""
        d = max(1e-6, math.hypot(vx, vy))
        k = min(5.0, d * 0.03)
        self.stroke([(x, y, w), (x - vx / d * k, y - vy / d * k, max(1.0, w - 1.2))], BLOOD)
        self.dot(x, y, max(1.0, w - 1.0), RED)


def save(out: Path, name: str, frames: list, fps: float, pivot: tuple, loop: bool = False) -> None:
    a = [f.a for f in frames]
    h, w = a[0].shape[:2]
    d = Path(out) / name
    d.mkdir(parents=True, exist_ok=True)
    cols = min(len(a), 4096 // w)
    rows = [np.concatenate(a[i:i + cols] + [np.zeros_like(a[0])] * (cols - len(a[i:i + cols])), 1) for i in range(0, len(a), cols)]
    Image.fromarray(np.concatenate(rows, 0)).save(d / "sheet.png")
    ms = 1000.0 / fps
    fr = [{"filename": "%s %d" % (name, k), "frame": {"x": k % cols * w, "y": k // cols * h, "w": w, "h": h}, "duration": round(ms, 2)} for k in range(len(a))]
    m = {"image": "sheet.png", "size": {"w": w * cols, "h": h * len(rows)}, "loop": loop, "pivot": list(pivot)}
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": m}, indent=1))
    print(name, len(a), "frames", (w, h), "%.2f s" % (len(a) / fps), "loop" if loop else "")
