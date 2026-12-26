"""What the Gargoyle's stone effects share ("đá mài đá", 2026-12-26): torn strands of ground stone, square chips that tumble and bounce, dust that is eaten away, flint sparks. Nothing here glows: the only
light is the flint, pale yellow, for the few frames in which stone meets steel. 1 px = 1 art px of the hero (4.96 pt), flat tones, hard edges."""
import math

import numpy as np

from fxkit import Frame, save  # noqa: F401

INK, DARK, MID, LIT, PALE = (24, 22, 27), (54, 51, 56), (96, 90, 88), (146, 137, 126), (206, 197, 180)      # his own greys, and the fresh break
DUST = ((58, 55, 58), (92, 86, 83), (128, 119, 109))
FLINT = ((148, 84, 30), (236, 172, 74), (255, 226, 146), (255, 250, 226))


def lattice(r, h: int, w: int, cell: float) -> np.ndarray:
    """Smooth noise 0..1 with grains of about `cell` px."""
    a = r.uniform(0, 1, (int(h / cell) + 3, int(w / cell) + 3)); y, x = np.mgrid[0:h, 0:w] / cell; i, j = y.astype(int), x.astype(int); v, u = y - i, x - j; v, u = v * v * (3 - 2 * v), u * u * (3 - 2 * u)
    return (a[i, j] * (1 - u) + a[i, j + 1] * u) * (1 - v) + (a[i + 1, j] * (1 - u) + a[i + 1, j + 1] * u) * v


class Chips:
    """Broken stone: each piece (x, y, vx, vy, size, spin) flies, falls, bounces once on the ground line and lies still until it is gone."""
    def __init__(self, r, n, at, ang, v, size, g=330.0, ground=None, t0=0.0, life=(0.3, 0.6)):
        self.g, self.gy = g, ground; self.p = []
        for _ in range(n):
            a, s = math.radians(r.uniform(*ang)), r.uniform(*v); self.p.append((at[0] + r.uniform(-2, 2), at[1] + r.uniform(-3, 3), s * math.cos(a), -s * math.sin(a), r.uniform(*size), r.uniform(-16, 16), r.uniform(0, 6), t0 + r.uniform(0, 0.02), r.uniform(*life)))

    def draw(self, f: Frame, t: float) -> None:
        for x0, y0, vx, vy, z, w, a0, t0, life in self.p:
            u = t - t0
            if u < 0 or u > life or (u > life * 0.8 and int(t * 60) % 2): continue
            x, y, a = x0 + vx * u, y0 + vy * u + self.g * u * u / 2, a0 + w * u
            if self.gy is not None and y > self.gy - z:                                                          # the bounce
                hit = (-vy + math.sqrt(max(0.0, vy * vy + 2 * self.g * (self.gy - z - y0)))) / self.g; k = u - hit; up = 0.32 * (vy + self.g * hit); y = self.gy - z - max(0.0, up * k - self.g * k * k / 2); x = x0 + vx * hit + vx * 0.4 * min(k, 2 * up / self.g); a = a0 + w * hit + w * 0.4 * min(k, 2 * up / self.g)
            block(f, x, y, z, a)


def block(f: Frame, x: float, y: float, z: float, a: float) -> None:
    if z < 0.9: f.put((np.abs(f.x - x) < 0.6) & (np.abs(f.y - y) < 0.6), LIT); return
    c, s = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c; q = f.x - x + f.y - y
    m = (np.abs(u) < z) & (np.abs(v) < z * 0.72) & (u + v < z * 1.25); f.put((np.abs(u) < z + 0.8) & (np.abs(v) < z * 0.72 + 0.8), INK); f.put(m, MID); f.put(m & (q < -0.35 * z), PALE if z > 1.6 else LIT); f.put(m & (q > 0.7 * z), DARK)


def dust(f: Frame, puffs: list, t: float, grain: np.ndarray, cut: float = 0.0) -> None:
    """puffs: (x, y, vx, vy, radius, t0, life). The cloud swells, slows down and is eaten away from its thin places."""
    for k, col in enumerate(DUST):
        for x0, y0, vx, vy, R, t0, life in puffs:
            u = (t - t0) / life
            if u <= 0 or u >= 1: continue
            e = 1 - (1 - u) ** 2.4; rad = R * (0.35 + 0.65 * min(1.0, u * 3.5)) - 1.25 * k
            if rad < 0.6: continue
            x, y = x0 + vx * e, y0 + vy * e; d = ((f.x - x) ** 2 + ((f.y - y - 0.5 * k + 0.9 * k) / 0.72) ** 2) / (rad * rad)
            f.put((d <= 1.0) & (grain > cut + u * 1.15 - 0.22 + 0.25 * d), col)


def strand(f: Frame, pts: np.ndarray, wid: np.ndarray, r_off: float, grain: np.ndarray, eat: float, ink: bool = True) -> None:
    """A torn band along pts (n, 2) of half width wid (n): ink below, stone, a pale broken upper edge; `eat` 0..1 is how much of it is worn away."""
    P = np.stack([f.x, f.y], -1)[..., None, :] - pts[None, None]; d = np.hypot(P[..., 0], P[..., 1]); i = d.argmin(-1); q = np.take_along_axis(d, i[..., None], -1)[..., 0]; w = wid[i]
    tan = np.gradient(pts, axis=0)[i]; side = np.sign(tan[..., 0] * np.take_along_axis(P[..., 1], i[..., None], -1)[..., 0] - tan[..., 1] * np.take_along_axis(P[..., 0], i[..., None], -1)[..., 0]); s = side * q / np.maximum(w, 0.3)      # -1 upper edge .. 1 lower edge
    keep = grain > (eat[i] if isinstance(eat, np.ndarray) else eat); m = (q <= w) & keep & (w > 0.3)
    if ink: f.put((q <= w + 0.9) & keep & (w > 0.6), INK)
    f.put(m, DARK); f.put(m & (s * r_off < 0.35), MID); f.put(m & (s * r_off < -0.3), LIT); f.put(m & (s * r_off < -0.62), PALE)


def spark(f: Frame, x: float, y: float, a: float, L: float, w: float, hot: float) -> None:
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); n = 3 if hot > 0.66 else 2 if hot > 0.33 else 1
    f.line(x, y, x - L * c, y - L * s, w, 0.5, FLINT[n - 1]); f.line(x, y, x - 0.55 * L * c, y - 0.55 * L * s, max(0.8, w * 0.6), 0.5, FLINT[n])


def star(f: Frame, x: float, y: float, z: float, r) -> None:
    """Flint on steel: a small uneven star, no cross, no ring."""
    for k, col in ((1.0, FLINT[1]), (0.72, FLINT[2]), (0.42, FLINT[3])):
        for i, a in enumerate((12, 64, 121, 168, 213, 259, 318)): L = z * k * (1.0, 0.55, 0.8, 1.2, 0.6, 0.9, 0.5)[i]; f.line(x, y, x + L * math.cos(math.radians(a)), y - L * math.sin(math.radians(a)), max(1.0, 0.28 * z * k), 0.4, col)


def splinter(f: Frame, x: float, y: float, a: float, L: float, w: float) -> None:
    """A long flake of stone standing out of the blow: a crooked blade shape, pale on its upper face, ink round it."""
    if L < 2: return
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); u, v = ((f.x - x) * c + (f.y - y) * s) / L, -(f.x - x) * s + (f.y - y) * c
    v = v - 0.09 * L * np.clip(u - 0.45, 0, 1) * np.sign(math.sin(a * 7.3)); h = w * np.where(u < 0.3, 0.45 + 1.8 * np.clip(u, 0, 1), np.clip(1 - (u - 0.3) / 0.7, 0, 1)); up = -1.0 if c > 0 else 1.0
    f.put((u > -0.02) & (u < 1 + 1.2 / L) & (np.abs(v) < h + 0.9), INK); m = (u > 0) & (u < 1) & (np.abs(v) < h); f.put(m, MID); f.put(m & (v * up > 0.1 * w), PALE if w > 1.7 else LIT); f.put(m & (v * up < -0.45 * w), DARK)
