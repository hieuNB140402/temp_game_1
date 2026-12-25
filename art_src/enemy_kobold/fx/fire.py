"""The Kobold Mage's fire, 60 fps, in the kit's own colours: python -I fire.py <out dir>   (out: assets/sprites/vfx/enemy_kobold_mage)
  fire_ball, fire_dart, fire_comet   the balls in flight, drawn flying left (loops, 0.4 s): the Fireball, the volley's two shots, its last big one
  fire_cast    the staff spits: a tongue of flame to the left (0.27 s)
  fire_gather  sparks and threads of fire drawn in to the staff's tip, faster and faster (0.6 s)
  fire_burst   a ball breaks on the hero: flash, rolling fire that tears into smoke, sparks (0.5 s); fire_burst_big the last one's
  fire_orb     the sun hung over the field (loop, 0.8 s); fire_orb_open it is born
  fire_hit     a blow on him: a flint star and burning shreds of robe thrown back (0.45 s)
  burn_down    his own fire comes out over the heap he sank into and eats it (1.6 s; pivot on the ground)
The flames are periodic value noise pushed through the shape and cut at hard levels, so the loops close."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
RAMP = [(96, 26, 16), (178, 48, 18), (240, 104, 26), (255, 178, 62), (255, 238, 170)]     # soot red -> white hot
SMOKE = [(44, 34, 34), (70, 54, 50), (98, 78, 70)]


class Noise:
    """Value noise on a torus of (nx, ny) cells, two octaves, 0..1."""

    def __init__(self, seed: int, nx: int, ny: int):
        r = np.random.default_rng(seed)
        self.g = [r.uniform(0, 1, (ny * k, nx * k)) for k in (1, 2)]
        self.n = (nx, ny)

    def at(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        out = 0
        for k, w in ((1, 0.62), (2, 0.38)):
            g = self.g[k - 1]
            h, wd = g.shape
            u, v = x * k, y * k
            i, j = np.floor(u).astype(int), np.floor(v).astype(int)
            a, b = u - i, v - j
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
            q = lambda jj, ii: g[jj % h, ii % wd]
            out = out + w * ((q(j, i) * (1 - a) + q(j, i + 1) * a) * (1 - b) + (q(j + 1, i) * (1 - a) + q(j + 1, i + 1) * a) * b)
        return out


def heat(f: Frame, h: np.ndarray, levels: tuple = (0.12, 0.3, 0.48, 0.66, 0.84), ramp: list = RAMP) -> None:
    for lv, col in zip(levels, ramp): f.put(h > lv, col)


def dot(f: Frame, x: float, y: float, col: tuple, r: float = 0.55) -> None:
    f.put((np.abs(f.x - x) <= r) & (np.abs(f.y - y) <= r), col)


def ball(name: str, R: float, tail: float, seed: int) -> None:
    N, w, h = 24, int(R * 2 + tail + 10), int(R * 2 + 12)
    cx, cy = R + 5.0, h / 2.0
    no = Noise(seed, 8, 8)
    r = np.random.default_rng(seed)
    sp = [(r.uniform(-0.8, 0.8), int(r.integers(1, 3)), r.uniform(0, 1), r.uniform(0.6, 1.0)) for _ in range(int(6 + R))]
    fr = []
    for k in range(N):
        f, u = Frame(w, h), k / N
        dx, dy = f.x - cx, f.y - cy
        n = no.at(dx / 5.0 - 8 * u, dy / 4.0 + 20)
        s = np.clip(dx / tail, 0, 1)
        sway = 1.6 * np.sin(2 * math.pi * (dx / 26.0 - u)) * s
        half = R * 1.12 * (1 - s) ** 0.8 + 0.4
        trail = np.where(dx > -1, 1.15 - np.abs(dy - sway) / np.maximum(half, 0.1) - 0.35 * s + (n - 0.5) * (0.5 + 1.1 * s), -1)
        d = np.hypot(dx, dy)
        core = 1.5 - (d / R) * 0.95 + (n - 0.5) * 0.35
        heat(f, np.maximum(trail * 0.82, np.where(d < R + 1.4, core, -1)))
        f.disc(cx - R * 0.18, cy - R * 0.12, R * 0.42, RAMP[4])
        for a, m, p, v in sp:
            q = (u * m + p) % 1.0
            if q < 0.92: dot(f, cx + R * 0.5 + q * tail * v, cy + a * R * (1 + q * 0.9), RAMP[3] if q < 0.4 else RAMP[2])
        fr.append(f)
    save(OUT, name, fr, FPS, (cx, cy), True)


def cast() -> None:
    no, r = Noise(3, 8, 8), np.random.default_rng(3)
    sp = [(r.uniform(-32, 32), r.uniform(90, 260), r.uniform(0.1, 0.26)) for _ in range(16)]
    fr = []
    for k in range(16):
        f, t = Frame(58, 40), k / FPS
        cx, cy = 44.0, 20.0
        dx, dy = cx - f.x, f.y - cy
        L = 30 * min(1.0, (k + 1.5) / 4.0)
        back = 26 * max(0.0, (k - 4) / 11.0) ** 1.2
        s = np.clip((dx - back) / max(4.0, L - back), 0, 1)
        n = no.at(dx / 5.0 - t * 40, dy / 4.0 + 9)
        half = 2.0 + 7.5 * np.sin(np.clip(s, 0, 1) * math.pi * 0.72 + 0.35) * (1 - k / 22.0)
        heat(f, np.where((dx > back - 2) & (dx < L), 1.25 - np.abs(dy) / half - 0.4 * s + (n - 0.5) * 0.9 - k * 0.035, -1))
        if k < 5: f.cross(cx, cy, [8, 11, 8, 5, 3][k], RAMP[3]); f.cross(cx, cy, [5, 7, 5, 3, 1][k], RAMP[4])
        for a, v, life in sp:
            if t < life:
                d = 6 + v * t * (1 - t)
                dot(f, cx - d * math.cos(math.radians(a)), cy + d * math.sin(math.radians(a)), RAMP[4] if t < 0.06 else RAMP[3])
        fr.append(f)
    save(OUT, "fire_cast", fr, FPS, (44, 20))


def gather() -> None:
    r = np.random.default_rng(8)
    th = [(r.uniform(0, 360), r.uniform(16, 27), r.uniform(0.0, 0.34), r.uniform(0.2, 0.3), r.uniform(50, 110)) for _ in range(20)]
    fr = []
    for k in range(36):
        f, t = Frame(60, 60), k / FPS
        for a, d0, t0, dur, tw in th:
            u = (t - t0) / dur
            if not 0 < u < 1: continue
            for q in range(6):                                     # a short bright thread, spiralling in
                w = u - q * 0.035
                if w <= 0: break
                d, g = d0 * (1 - w ** 1.8), math.radians(a + tw * w)
                dot(f, 30 + d * math.cos(g), 30 + d * math.sin(g), RAMP[4] if q == 0 else RAMP[3] if q < 3 else RAMP[1])
        g = min(1.0, t / 0.5)
        if k > 30: f.cross(30, 30, [6, 10, 13, 9, 5][k - 31], RAMP[3]); f.cross(30, 30, [4, 6, 8, 5, 2][k - 31], RAMP[4])
        elif k > 4: f.disc(30, 30, 0.8 + 2.6 * g + (0.5 if k % 6 < 3 else 0), RAMP[3]); f.disc(30, 30, 0.4 + 1.6 * g, RAMP[4])
        fr.append(f)
    save(OUT, "fire_gather", fr, FPS, (30, 30))


def burst(name: str, R: float, n_sp: int, seed: int) -> None:
    no, r = Noise(seed, 9, 9), np.random.default_rng(seed)
    W = int(R * 2 + 26)
    c = W / 2.0
    lobes = [(r.uniform(0, 2 * math.pi), r.uniform(0.35, 0.8), r.uniform(0.34, 0.56)) for _ in range(9)]
    sp = [(r.uniform(0, 2 * math.pi), r.uniform(4, 9) * R, r.uniform(0.16, 0.42)) for _ in range(n_sp)]
    fr = []
    for k in range(30):
        f, t = Frame(W, W), k / FPS
        g = 1 - (1 - min(1.0, t / 0.26)) ** 3
        n = no.at(f.x / 5.5, f.y / 5.5 + t * 9)
        h = np.full(f.x.shape, -1.0)
        for a, d, z in lobes:
            x, y = c + math.cos(a) * d * R * g, c + math.sin(a) * d * R * g - 10 * t * t * 4
            h = np.maximum(h, 1.35 - np.hypot(f.x - x, f.y - y) / (R * z * (0.45 + 0.75 * g)))
        h = h * 0.9 + (n - 0.5) * (0.3 + 2.2 * t) - 2.35 * max(0.0, t - 0.07)
        hollow = np.hypot(f.x - c, f.y - c) < R * 1.05 * max(0.0, (t - 0.1) / 0.4)
        sm = (h > -0.42 - t * 0.35) & (h <= 0.14) & (t > 0.12) & (n > 0.36 + t * 0.55) & (np.hypot(f.x - c, f.y - c) < R * 1.35)
        f.put(sm, SMOKE[0]); f.put(sm & (n > 0.5 + t * 0.5), SMOKE[1]); f.put(sm & (n > 0.62 + t * 0.45), SMOKE[2])
        heat(f, np.where(hollow, h - 0.4, h))
        if k < 7:
            q = [0.75, 1.0, 0.95, 0.75, 0.55, 0.36, 0.2][k]
            f.disc(c, c, R * 0.62 * q, RAMP[4])
            for i in range(8):
                a, L = i * math.pi / 4 + 0.2, R * (1.3 if i % 2 else 0.95) * q
                f.line(c, c, c + L * math.cos(a), c + L * math.sin(a), 3.2 * q, 0.3, RAMP[4])
        for a, v, life in sp:
            if t < life:
                d = R * 0.3 + v * t * (1 - 0.9 * t)
                x, y = c + d * math.cos(a), c + d * math.sin(a) + 60 * t * t
                dot(f, x, y, RAMP[4] if t < 0.1 else RAMP[3] if t < 0.24 else RAMP[1], 0.9 if t < 0.12 else 0.55)
        fr.append(f)
    save(OUT, name, fr, FPS, (c, c))


def orb_frame(f: Frame, c: float, R: float, u: float, no: Noise, k: int) -> None:
    dx, dy = f.x - c, f.y - c
    d, a = np.hypot(dx, dy), np.arctan2(dy, dx) / (2 * math.pi) * 12
    n = no.at(a, d / 4.0 - 8 * u)
    heat(f, 1.32 - (d / R) * 0.86 + (n - 0.5) * (0.35 + 0.9 * np.clip(d / R - 0.6, 0, 1)))
    m = no.at(dx / 4.0 + 12 * u, dy / 4.0 + 3)
    f.put((d < R * 0.78) & (m > 0.6), RAMP[2])
    f.put((d < R * 0.7) & (m < 0.44), RAMP[4])


def orb() -> None:
    no, R, c, r = Noise(21, 12, 8), 11.0, 24.0, np.random.default_rng(21)
    sp = [(r.uniform(0, 2 * math.pi), int(r.integers(1, 3)), r.uniform(0, 1)) for _ in range(9)]
    fr = []
    for k in range(48):
        f = Frame(48, 48)
        orb_frame(f, c, R, k / 48, no, k)
        for a, m, p in sp:
            q = (k / 48 * m + p) % 1
            dot(f, c + (R + 8 * q) * math.cos(a + q), c + (R + 8 * q) * math.sin(a + q) - 3 * q, RAMP[3] if q < 0.5 else RAMP[1])
        fr.append(f)
    save(OUT, "fire_orb", fr, FPS, (c, c), True)
    fr = []
    for k in range(18):                                            # born: a ball swelling past its size and back, light thrown out
        f = Frame(70, 70)
        u = k / 18
        g = 1 + 0.45 * math.sin(math.pi * min(1.0, u * 1.25)) if k > 2 else 0.5 + 0.25 * k
        orb_frame(f, 35, R * g, u, no, k)
        if k < 11:
            for i in range(10):
                a, q = i * math.pi / 5, 1 - k / 11
                x0, x1 = R * g + 2 + 14 * (1 - q), R * g + 5 + 18 * (1 - q * q)
                f.line(35 + x0 * math.cos(a), 35 + x0 * math.sin(a), 35 + x1 * math.cos(a), 35 + x1 * math.sin(a), 2.2 * q, 0.6, RAMP[4 if q > 0.5 else 3])
        fr.append(f)
    save(OUT, "fire_orb_open", fr, FPS, (35, 35))


def hit() -> None:
    r = np.random.default_rng(14)
    sh = [(r.uniform(-70, 45), r.uniform(80, 230), r.uniform(0.2, 0.44), r.uniform(0.8, 1.7), r.uniform(0, 6)) for _ in range(16)]
    fr = []
    for k in range(27):
        f, t = Frame(100, 84), k / FPS
        cx, cy = 40.0, 40.0
        for a, v, life, z, w in sh:
            if t > life: continue
            d, q = 4 + v * t * (1 - 0.8 * t), math.radians(a)
            x, y = cx + d * math.cos(q) + 1.5 * math.sin(w + t * 30), cy + d * math.sin(q) + 70 * t * t
            left = 1 - t / life
            f.put((np.abs(f.x - x) < z * left + 0.5) & (np.abs(f.y - y) < z * left * 0.7 + 0.5), RAMP[1])
            f.put((np.abs(f.x - x + 0.5) < z * left) & (np.abs(f.y - y) < z * left * 0.6), RAMP[3] if left > 0.5 else RAMP[2])
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.7, 0.5, 0.36, 0.24, 0.14][k]
            for i, ang in enumerate((-20, 38, 97, 155, 214, 285)):
                L, q = 17 * g * (1.0 if i % 2 else 0.7), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 3.0 * g, 0.3, RAMP[3])
                f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 1.6 * g, 0.3, RAMP[4])
            f.disc(cx, cy, 4.2 * g, RAMP[4])
        fr.append(f)
    save(OUT, "fire_hit", fr, FPS, (40, 40))


def burn() -> None:
    no, r = Noise(31, 10, 30), np.random.default_rng(31)
    sp = [(r.uniform(-20, 20), r.uniform(0.1, 1.2), r.uniform(24, 62), r.uniform(0, 6)) for _ in range(34)]
    fr = []
    for k in range(96):
        f, t = Frame(86, 80), k / FPS
        cx, gy = 43.0, 74.0
        dx, up = f.x - cx, gy - f.y
        size = min(1.0, t / 0.42) ** 0.8 * (1 - max(0.0, (t - 0.85) / 0.7) ** 1.3 if t < 1.55 else 0)
        n = no.at(dx / 6.0, f.y / 7.0 + t * 14)
        tall = 4 + 46 * size * (0.75 + 0.5 * no.at(dx / 9.0 + 5, np.full(dx.shape, t * 5.0)))
        wide = 9 + 15 * min(1.0, t / 0.35)
        s = np.clip(up / np.maximum(tall, 1), 0, 2)
        h = 1.25 - s * 1.0 - (np.abs(dx + 2 * np.sin(up / 7 - t * 9) * s) / (wide * (1.05 - 0.55 * np.clip(s, 0, 1)))) ** 2 * 0.95 + (n - 0.5) * (0.8 + 0.6 * s)
        if size > 0.02: heat(f, np.where(up > -1, h - 0.7 * (1 - size), -1))
        for x, t0, v, w in sp:
            u = t - t0
            if 0 < u < 0.5: dot(f, cx + x + 3 * math.sin(w + u * 9), gy - 6 - v * u * 1.6, RAMP[4] if u < 0.12 else RAMP[3] if u < 0.3 else RAMP[1])
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "burn_down", fr, FPS, (43, 74))


if __name__ == "__main__":      # hatch.py takes the noise and the colours from here
    ball("fire_ball", 5.6, 24, 1)
    ball("fire_dart", 4.0, 19, 2)
    ball("fire_comet", 8.2, 32, 5)
    cast()
    gather()
    burst("fire_burst", 14.0, 26, 11)
    burst("fire_burst_big", 21.0, 44, 12)
    orb()
    hit()
    burn()
