"""The Half-Given's blood and light (from the Pyre Eater's kit): hard pixels, flat tones, torn by a noise that climbs. A Fire holds hot puffs with a life of their own; paint() turns their heat into tones, coal-black smoke where
it cools. save() writes an FxFlip sheet (60 fps), enemy_veyrath/fx/pack.py makes it small. On the rig a cell is one of his own pixels; in the arena it is the hero's pixel."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

FPS = 60.0
INK, COAL, SLAG, ASH = (17, 14, 20), (38, 34, 42), (68, 63, 72), (116, 110, 116)
WINE, RED, FIRE, GOLD, LIGHT = (78, 10, 26), (172, 20, 38), (236, 48, 56), (255, 128, 114), (255, 228, 218)      # the cut on his chest, from its dying edge to its light: never orange
TILE = 128


def _noise(n: int, seed: int) -> np.ndarray:
    r = np.random.default_rng(seed).random((n, n)); g = np.arange(TILE) * n / TILE; i = g.astype(int); u = g - i; u = u * u * (3 - 2 * u); j = (i + 1) % n
    a = r[np.ix_(i, i)] * (1 - u)[None] + r[np.ix_(i, j)] * u[None]; b = r[np.ix_(j, i)] * (1 - u)[None] + r[np.ix_(j, j)] * u[None]; return a * (1 - u)[:, None] + b * u[:, None]


WIDE, FINE = _noise(16, 3), _noise(43, 4)


class Frame:
    def __init__(self, w: int, h: int):
        self.a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + 0.5, yy + 0.5

    def put(self, m, col) -> None: self.a[m] = (*col, 255)

    def dot(self, x, y, col, w=1, h=1) -> None:
        x, y = int(math.floor(x)), int(math.floor(y)); H, W = self.a.shape[:2]
        if x < W and y < H and x + w > 0 and y + h > 0: self.a[max(0, y):y + h, max(0, x):x + w] = (*col, 255)

    def disc(self, cx, cy, r, col, sy=1.0) -> None: self.put((self.x - cx) ** 2 + ((self.y - cy) / sy) ** 2 <= r * r, col)

    def line(self, x0, y0, x1, y1, w0, w1, col) -> None:
        d = max(1e-6, math.hypot(x1 - x0, y1 - y0)); ux, uy = (x1 - x0) / d, (y1 - y0) / d; t = ((self.x - x0) * ux + (self.y - y0) * uy) / d
        self.put((t >= 0) & (t <= 1) & (np.abs(-(self.x - x0) * uy + (self.y - y0) * ux) <= (w0 + (w1 - w0) * t) / 2.0), col)

    def poly(self, pts, col) -> None:
        m = np.ones_like(self.x, bool); s = sum(ax * by - bx * ay for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]))
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]): m &= ((bx - ax) * (self.y - ay) - (by - ay) * (self.x - ax)) * (1 if s > 0 else -1) >= 0
        self.put(m, col)

    def rock(self, cx, cy, ang, size, hot: float) -> None:
        """A broken piece of slag: dark, one lit facet, the broken edge still glowing by `hot` 0..1."""
        if size < 1.0: self.dot(cx, cy, heat(hot) if hot > 0 else COAL); return
        c, s = math.cos(ang), math.sin(ang); P = lambda u, v: (cx + (u * c - v * s) * size, cy + (u * s + v * c) * size)
        self.poly([P(1.25, 0.1), P(0.3, 0.85), P(-0.95, 0.4), P(-0.8, -0.6), P(0.4, -0.8)], heat(hot) if hot > 0.08 else INK); self.poly([P(0.95, 0.0), P(0.2, 0.55), P(-0.9, 0.3), P(-0.75, -0.6), P(0.35, -0.75)], COAL); self.poly([P(0.6, -0.2), P(-0.6, -0.1), P(-0.7, -0.55), P(0.3, -0.7)], SLAG)


def heat(q: float) -> tuple: return LIGHT if q > 0.86 else GOLD if q > 0.64 else FIRE if q > 0.42 else RED if q > 0.2 else WINE


class Fire:
    """puffs: [born, life, x, y, vx, vy, r0, r1, rise, drag]; positions in cells, times in seconds."""
    floor = None                                                           # the row nothing sinks under: a puff that comes down on it runs on along it

    def __init__(self, seed: int): self.p: list = []; self.rng = np.random.default_rng(seed)

    def add(self, born, life, x, y, vx, vy, r0, r1, rise=0.0, drag=3.0) -> None: self.p.append((born, life, x, y, vx, vy, r0, r1, rise, drag))

    def field(self, f: Frame, t: float, wob: float = 1.5, warp: float = 5.0, climb: float = 46.0) -> tuple:
        """-> (heat, how smoky) of every cell at time t. A puff is drawn out along its way, and the air bends it (warp), so it licks and does not roll."""
        Y, X = np.floor(f.y + climb * t * 0.7).astype(int), np.floor(f.x).astype(int); fx = f.x + (0.6 * WIDE[Y % TILE, X % TILE] + 0.4 * FINE[Y % TILE, (X + 40) % TILE] - 0.5) * warp * 2; fy = f.y + (WIDE[(Y + 60) % TILE, (X + 31) % TILE] - 0.5) * warp
        H = np.zeros(f.x.shape); S = np.zeros(f.x.shape); h, w = f.x.shape
        for n, (b, life, x, y, vx, vy, r0, r1, rise, drag) in enumerate(self.p):
            a = t - b
            if a < 0 or a >= life: continue
            q = a / life; e = (1 - math.exp(-drag * a)) / max(1e-3, drag); cx = x + vx * e + wob * math.sin(n * 2.4 + a * 9) * q; cy = y + vy * e - rise * a * a * 0.5; r = r0 + (r1 - r0) * (1 - (1 - q) ** 2)
            low = self.floor is not None and cy > self.floor - r * 0.45
            if low: cy = self.floor - r * 0.45
            ux, uy = vx * math.exp(-drag * a), vy * math.exp(-drag * a) - rise * a; sp = math.hypot(ux, uy); st = 1.0 + min(1.3, sp / 90.0); ux, uy = (ux / sp, uy / sp) if sp > 1 else (0.0, -1.0)
            if low: ux, uy = (-1.0 if vx < 0 else 1.0), 0.0
            m = r * st * 1.6 + warp * 2 + 2
            x0, x1, y0, y1 = max(0, int(cx - m)), min(w, int(cx + m + 1)), max(0, int(cy - m)), min(h, int(cy + m + 1))
            if x0 >= x1 or y0 >= y1: continue
            dx, dy = fx[y0:y1, x0:x1] - cx, fy[y0:y1, x0:x1] - cy; along, over = dx * ux + dy * uy, dy * ux - dx * uy; d = np.hypot(along / st, over * (1.0 + 0.35 * np.clip(along / r, -1, 1.5))) / max(0.5, r); g = np.clip(1 - d * d, 0, 1); H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], g ** 0.7 * (1.05 - 0.98 * q)) + 0.10 * g * (1 - q); S[y0:y1, x0:x1] = np.maximum(S[y0:y1, x0:x1], g * (1 - q * 0.6))
        return H, S

    def paint(self, f: Frame, t: float, climb: float = 46.0, smoke: bool = True, tear: float = 0.55, drift: float = 0.0, gain: float = 1.0, warp: float = 5.0) -> None:
        H, S = self.field(f, t, 1.5, warp, climb); X, Y = np.floor(f.x + drift * t).astype(int), np.floor(f.y + climb * t).astype(int)
        n = 0.62 * WIDE[Y % TILE, X % TILE] + 0.38 * FINE[(Y + 17) % TILE, (X + 5) % TILE]; e = H * gain - (n - 0.32) * tear * 1.5
        if smoke: k = S - (n - 0.2) * 0.95; f.put((k > 0.12) & (S > 0), INK); f.put((k > 0.30) & (S > 0), COAL)
        for lo, col in ((0.08, WINE), (0.20, RED), (0.42, FIRE), (0.72, GOLD), (1.0, LIGHT)): f.put((e > lo) & (H > 0), col)


def sparks(f: Frame, t: float, L: list, g: float = 90.0) -> None:
    """L: (born, life, x, y, vx, vy); a spark is one cell, two while it is fast."""
    for b, life, x, y, vx, vy in L:
        a = t - b
        if not 0 <= a < life: continue
        k = (1 - math.exp(-2.2 * a)) / 2.2; px, py = x + vx * k, y + vy * k + g * a * a * 0.5; q = 1 - a / life; f.dot(px, py, heat(q))
        if q > 0.6: f.dot(px - np.sign(vx), py - np.sign(vy + g * a), heat(q - 0.3))


def save(out: Path, name: str, frames: list, pivot: tuple, loop: bool = False, fps: float = FPS) -> None:
    a = [f.a for f in frames]; h, w = a[0].shape[:2]; d = Path(out) / name; d.mkdir(parents=True, exist_ok=True); cols = max(1, min(len(a), 4096 // w))
    for e in a: cut = int((e[0, :, 3] > 0).sum() + (e[:, 0, 3] > 0).sum() + (e[:, -1, 3] > 0).sum()); cut > 6 and print("   touches the edge of its square:", name, cut) if e is a[len(a) // 3] else None
    rows = [np.concatenate(a[i:i + cols] + [np.zeros_like(a[0])] * (cols - len(a[i:i + cols])), 1) for i in range(0, len(a), cols)]; Image.fromarray(np.concatenate(rows, 0)).save(d / "sheet.png")
    fr = [{"filename": "%s %d" % (name, k), "frame": {"x": k % cols * w, "y": k // cols * h, "w": w, "h": h}, "duration": int(round(1000.0 / fps))} for k in range(len(a))]
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": w * cols, "h": h * len(rows)}, "loop": loop, "pivot": list(pivot)}})); print(name, len(a), "frames", (w, h), "%.2f s" % (len(a) / fps), "loop" if loop else "")


IRON, STEEL, EDGE = (30, 26, 36), (74, 68, 84), (150, 144, 158)


def glow(q: float) -> tuple:
    """Hot iron, q 1..0: white, yellow, orange, red, and black again."""
    return LIGHT if q > 0.86 else GOLD if q > 0.68 else FIRE if q > 0.48 else RED if q > 0.28 else WINE if q > 0.1 else IRON


def skin(f: Frame, m: np.ndarray, hot: float = 0.6, light=(-1, -1), sheen: bool = True) -> None:
    """A solid black thing (mask m) with a burning rim: every edge dark red, the edge towards `light` as hot as `hot`; a dull sheen inside."""
    p = np.pad(m, 1); inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; edge = m & ~inner; dx, dy = light; lit = np.zeros_like(m); q = np.pad(m, 1)
    if dx: lit |= m & ~(q[1:-1, :-2] if dx < 0 else q[1:-1, 2:])
    if dy: lit |= m & ~(q[:-2, 1:-1] if dy < 0 else q[2:, 1:-1])
    f.put(m, INK); f.put(edge, RED if hot > 0.25 else WINE); f.put(lit, glow(hot))
    if sheen: d = np.pad(inner, 2); s = inner & ~(d[4:, 2:-2] & d[2:-2, 4:]) & (FINE[np.floor(f.y).astype(int) % TILE, np.floor(f.x * 0.6).astype(int) % TILE] > 0.45); f.put(s & inner, COAL)


class Gore:
    """Black blood: drops [born, life, x, y, vx, vy, r, stretch] that fall, run together where they touch, and lie down on `floor` as a flat pool."""
    def __init__(self, floor=None, g: float = 420.0): self.p: list = []; self.floor = floor; self.g = g

    def add(self, born, life, x, y, vx, vy, r) -> None: self.p.append((born, life, x, y, vx, vy, r))

    def mask(self, f: Frame, t: float) -> np.ndarray:
        F = np.zeros(f.x.shape)
        for b, life, x, y, vx, vy, r in self.p:
            a = t - b
            if a < 0 or a >= life: continue
            px, py, uy = x + vx * a, y + vy * a + self.g * a * a / 2, vy + self.g * a; q = min(1.0, (life - a) / (0.3 * life))
            if self.floor is not None and py > self.floor:
                land = (-vy + math.sqrt(max(0.0, vy * vy + 2 * self.g * max(0.0, self.floor - y)))) / self.g; s = min(1.0, (a - land) / 0.07); px = x + vx * (land + 0.03 * s); rx, ry = r * (1 + 1.5 * s) * (0.4 + 0.6 * q), max(0.8, r * (1 - 0.55 * s) * q); F += np.clip(1.35 - np.hypot((f.x - px) / rx, (f.y - self.floor) / ry), 0, 1.35) ** 2; continue
            sp = math.hypot(vx, uy); st = 1 + min(1.6, sp / 170); cx, cy = (vx / sp, uy / sp) if sp > 1 else (0.0, 1.0); dx, dy = f.x - px, f.y - py; al, ov = dx * cx + dy * cy, dy * cx - dx * cy; F += np.clip(1.35 - np.hypot(al / st, ov * (1 + 0.3 * np.clip(-al / r, 0, 2))) / (r * q ** 0.4), 0, 1.35) ** 2
        return F > 0.14

    def draw(self, f: Frame, t: float, hot: float = 0.6, light=(-1, -1)) -> None:
        """Black through and through; only the upper edge catches the red, broken where the noise is low, so that a drop is a drop and not a ring."""
        m = self.mask(f, t); q = np.pad(m, 1); up = m & ~q[:-2, 1:-1]; low = m & ~q[2:, 1:-1] & ~up; X, Y = np.floor(f.x).astype(int) % TILE, np.floor(f.y).astype(int) % TILE
        f.put(m, INK); f.put(low, WINE); f.put(up, RED); f.put(up & (FINE[Y, X] > 0.5), glow(hot))
