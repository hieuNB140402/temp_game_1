"""The well's water, burning green, in flat tones on the Welltaster's pixel (3.31 pt). Sheet: a film of frames; save() writes an FxFlip sheet (<out>/<name>/sheet.png + sheet.json)."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

DEEP, DARK, MID, LIGHT, HOT = (12, 40, 18), (26, 92, 28), (62, 176, 42), (138, 236, 84), (224, 255, 176)
TONES = (DEEP, DARK, MID, LIGHT, HOT)
WATER = ((9, 14, 20), (20, 34, 44), (40, 66, 76), (88, 126, 130), (134, 204, 104))      # the well's water where it drips off his tail (murk.py)


class Sheet:
    def __init__(self, w: int, h: int, n: int, fps: float):
        self.f = np.zeros((n, h, w, 4), np.uint8); self.w, self.h, self.n, self.fps = w, h, n, fps; yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, k: int, m: np.ndarray, c: tuple) -> None: self.f[k][m] = (*c, 255)

    def dot(self, k: int, x: float, y: float, c: tuple, w: int = 1, h: int = 1) -> None:
        x, y = int(math.floor(x)), int(math.floor(y)); self.f[k][max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*c, 255)

    def heat(self, k: int, H: np.ndarray, at: tuple = (0.12, 0.26, 0.44, 0.66, 0.86), tones: tuple = TONES) -> None:
        for v, c in zip(at, tones): self.put(k, H > v, c)


_L = np.random.default_rng(5).random((64, 64))


def noise(x: np.ndarray, y: np.ndarray, px: int = 64, py: int = 64) -> np.ndarray:
    """Smooth value noise that repeats every px, py."""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _L[(b % py) % 64, (a % px) % 64]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v


def burn(w: int, h: int, n: int, source, rise: float, sway: float, cool: float, curl: float = 0.16, sub: int = 2, turns: int = 3, wind=None) -> np.ndarray:
    """Fire that really flows: heat is carried up, bent by slow eddies, and cools. source(k) -> heat put in at frame k (h x w). The eddies repeat after n frames, so after some turns the film
    closes on itself. Returns n x h x w. wind(k) -> (vx, vy) cells a frame, added."""
    from scipy import ndimage as nd
    yy, xx = np.mgrid[0:h, 0:w].astype(float); H = np.zeros((h, w)); out = np.zeros((n, h, w)); P = 16; v = P / n * max(1, round(n * rise * curl / P))      # the eddies climb with the heat
    for k in range(n * turns):
        q = k % n; S = source(q); wx, wy = wind(q) if wind else (0.0, 0.0)
        for j in range(sub):
            a = noise(xx * curl, yy * curl + (q + j / sub) * v, 64, P) - 0.5; b = noise(xx * curl * 2.1 + 7, yy * curl * 2.0 + (q + j / sub) * v * 2 + 5, 64, P) - 0.5
            vx = (a * 2.0 + b * 1.1) * sway + wx; vy = -rise * (0.75 + 0.5 * np.clip(H, 0, 1)) + b * sway * 0.5 + wy; H = nd.map_coordinates(H, [yy - vy / sub, xx - vx / sub], order=1); H = np.maximum(np.clip(H - cool / sub * (0.55 + 0.9 * (b + 0.5)), 0, 2), S)
        if k >= n * (turns - 1): out[q] = H
    return out


class Spray:
    """Burning water as many small bodies: thrown, dragged by the air, bent by eddies, pulled down or carried up. Where they are close they join into sheets and tongues, where they part they
    tear. add() throws some at frame k; film() returns heat, n x h x w. Each body: place, speed (cells a frame), size, life (frames)."""

    def __init__(self, w: int, h: int, n: int, seed: int): self.w, self.h, self.n, self.q, self.b = w, h, n, np.random.default_rng(seed), []

    def add(self, k: float, x: float, y: float, vx: float, vy: float, r: float, life: float, hot: float = 1.0) -> None: self.b.append([k, x, y, vx, vy, r, life, hot])

    def film(self, grav: float, drag: float, swirl: float, stretch: float = 1.6, lift: float = 0.0, floor: float = 1e9, scale: float = 0.11) -> np.ndarray:
        out = np.zeros((self.n, self.h, self.w)); yy, xx = np.mgrid[0:self.h, 0:self.w] + 0.5
        for k0, x, y, vx, vy, r, life, hot in self.b:
            for k in range(int(math.ceil(k0)), self.n):
                a = (k - k0) / life
                if a >= 1: break
                nx = float(noise(np.array(x * scale + 20), np.array(y * scale + k * 0.10 + 20))) - 0.5; ny = float(noise(np.array(x * scale + 50), np.array(y * scale + k * 0.10 + 7))) - 0.5
                vx = vx * drag + nx * swirl; vy = vy * drag + ny * swirl + grav - lift * a; x += vx; y += vy
                if y > floor: y = floor; vy = 0.0; vx *= 0.6
                sp = math.hypot(vx, vy); R = r * (1 - a ** 1.6); L = R * (1 + stretch * min(1.0, sp / 4)); ux, uy = (vx / sp, vy / sp) if sp > 0.05 else (1.0, 0.0); m = int(L * 2 + 3); x0, x1, y0, y1 = max(0, int(x) - m), min(self.w, int(x) + m), max(0, int(y) - m), min(self.h, int(y) + m)
                if x0 >= x1 or y0 >= y1 or R < 0.25: continue
                X, Y = xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y; d = ((X * ux + Y * uy) / L) ** 2 + ((X * uy - Y * ux) / max(R * 0.8, 0.45)) ** 2; out[k, y0:y1, x0:x1] += np.exp(-1.7 * d) * hot * (1 - 0.75 * a)
        return out


def save(out, name: str, s: Sheet, pivot: tuple, loop: bool = False) -> None:
    d = Path(out) / name; d.mkdir(parents=True, exist_ok=True); cols = max(1, min(s.n, 4096 // s.w)); rows = -(-s.n // cols); A = np.zeros((rows * s.h, cols * s.w, 4), np.uint8); fr = []
    for k in range(s.n): x, y = k % cols * s.w, k // cols * s.h; A[y:y + s.h, x:x + s.w] = s.f[k]; fr.append({"filename": "%s %d" % (name, k), "frame": {"x": x, "y": y, "w": s.w, "h": s.h}, "duration": int(round(1000 / s.fps))})
    Image.fromarray(A).save(d / "sheet.png"); (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": A.shape[1], "h": A.shape[0]}, "loop": loop, "pivot": list(pivot)}}))
    e = s.f[..., 3].max(0); print(name, s.n, "frames", (s.w, s.h), "%.2f s" % (s.n / s.fps), "CUT AT THE EDGE" if e[0].any() or e[:, 0].any() or e[:, -1].any() else "")
