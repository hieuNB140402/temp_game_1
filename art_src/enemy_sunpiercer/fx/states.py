"""Sheets of his states, one cell = one art px: ring_burst (the ring struck), ring_low (it gutters), ring_relit, heel_skid, knee_dust. Usage: python -I states.py <vfx dir> <source dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import fxkit  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402

RAMP = [DEEP, RED, FIRE, GOLD, WHITE]; ASH = [(30, 25, 28), (62, 54, 58), (96, 86, 88)]; DUST = [(52, 52, 58), (84, 86, 92), (122, 124, 130)]


def dot(f: F, x: float, y: float, c: tuple) -> None:
    x, y = math.floor(x), math.floor(y)
    if 0 <= y < f.a.shape[0] and 0 <= x < f.a.shape[1]: f.a[y, x] = (*c, 255)


def streak(f: F, x: float, y: float, vx: float, vy: float, n: float, heat: float) -> None:
    """A spark with the tail it draws: hot at the head."""
    L = math.hypot(vx, vy) + 1e-6
    for k in range(int(n), -1, -1): dot(f, x - vx / L * k, y - vy / L * k, RAMP[max(0, min(4, int(heat - k * 2.6 / max(1.0, n))))])


def burst(out: Path) -> None:
    """The ring is struck: fire is knocked out of it to the right in one torn tongue, sparks and flakes of ash fly on and fall."""
    rng = np.random.default_rng(4); W, H, px, py, n = 84, 64, 20, 32, 20; fr = []; yy, xx = np.mgrid[0:H, 0:W]; grit = rng.random((H, W))
    sp = [(math.radians(rng.uniform(-52, 26)), rng.uniform(90, 230), rng.uniform(0.25, 0.62)) for _ in range(17)]; fl = [(math.radians(rng.uniform(-70, 10)), rng.uniform(50, 130), rng.uniform(0.4, 0.66), int(rng.integers(1, 4))) for _ in range(10)]
    for i in range(n):
        t = i / 30; f = F(W, H); g = min(1.0, (i + 1) / 4); die = max(0.0, (t - 0.08) / 0.2)
        if die < 1:
            u = (f.x - px) * math.cos(-0.22) + (f.y - py) * math.sin(-0.22); w = -(f.x - px) * math.sin(-0.22) + (f.y - py) * math.cos(-0.22); L = 46 * g; q = np.clip(u / L, 0, 1); start = 34 * die; wid = 7.5 * np.sin(np.pi * np.clip(q * 0.86 + 0.14, 0, 1)) * (1 - 0.55 * q) * (1 - die * 0.8) * (0.72 + 0.5 * grit); wave_ = 2.2 * np.sin(u * 0.28 - i * 0.9) * q; d = np.abs(w - wave_) / np.maximum(0.1, wid); m = (u > start) & (u < L * (0.86 + 0.14 * grit))
            for lim, c in ((1.0, RED), (0.72, FIRE), (0.44, GOLD), (0.2, WHITE)): f.put(m & (d < lim - die * 0.3 * (lim < 0.8)), c)
        for a, v, life in sp:
            if t < life: q = t / life; streak(f, px + 4 + math.cos(a) * v * t * (1 - 0.35 * q), py + math.sin(a) * v * t + 120 * t * t, math.cos(a) * v, math.sin(a) * v + 240 * t, 5 * (1 - q), 4.6 - 4.4 * q)
        for a, v, life, z in fl:
            if t < life and i > 1:
                q = t / life; x, y = px + 6 + math.cos(a) * v * t * (1 - 0.3 * q), py + math.sin(a) * v * t + 150 * t * t
                for k in range(z): dot(f, x + (k if (i // 2 + z) % 2 else 0), y + (0 if (i // 2 + z) % 2 else k), ASH[1 if k else 2] if q < 0.7 else ASH[0])
        fr.append(f)
    fxkit.save(out, "ring_burst", fr, 30, (px, py))


def low(out: Path) -> None:
    """The ring gutters: dull iron-red, a bead of light creeps round it now and then, one thin thread of smoke."""
    fr = []; n = 36
    for i in range(n):
        f = F(26, 40); cx, cy = 13.0, 30.0; dx, dy = f.x - cx, f.y - cy; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); p = i / n; f.put(r < 6.2, (30, 20, 23)); band = (r > 2.6) & (r < 4.4); f.put(band, DEEP); f.put(band & (np.cos(a - 2 * math.pi * p) > 0.35), RED); f.put(band & (np.cos(a - 2 * math.pi * p) > 0.9), FIRE); f.put(r < 2.5, (16, 9, 12))
        for k in range(22):
            u = (k / 22 + p) % 1.0; x = cx + 2.4 * math.sin(u * 6 + 1) * u; y = cy - 5 - k
            if k > 1 and math.sin(k * 0.9 - p * 4 * math.pi) > -0.2 - 0.6 * (1 - k / 22): dot(f, cx + 2.6 * math.sin(k * 0.33 - p * 2 * math.pi) * (k / 22), y, ASH[1 if k < 12 else 0])
        fr.append(f)
    fxkit.save(out, "ring_low", fr, 15, (13.0, 30.0), True)


def relit(out: Path) -> None:
    """Sparks out of the air are drawn into the ring; it catches, and the fire climbs out of it once, high, and settles."""
    rng = np.random.default_rng(9); W, H, px, py, n = 64, 70, 32, 46, 26; fr = []; grit = rng.random((H, W)); inn = [(rng.uniform(0, 6.28), rng.uniform(16, 30), rng.uniform(0, 0.13)) for _ in range(16)]
    for i in range(n):
        t = i / 30; f = F(W, H)
        for a, R, late in inn:
            q = (t - late) / 0.22
            if 0 < q < 1: rr = R * (1 - q * q) + 3; x, y = px + math.cos(a + q * 0.7) * rr, py + math.sin(a + q * 0.7) * rr * 0.85; streak(f, x, y, -math.cos(a), -math.sin(a) * 0.85, 1 + 4 * q, 1.5 + 3.2 * q)
        q = (t - 0.27) / 0.5
        if 0 < q < 1:
            h = 25 * math.sin(math.pi * min(0.97, q * 1.12) ** 0.6) + 2; u = (py - 2 - f.y) / max(1.0, h); wid = 7.6 * np.sqrt(np.clip(1 - u, 0, 1)) * (0.4 + 0.75 * np.roll(grit, -2 * i, 0)); x0 = px + 3.4 * np.sin(f.y * 0.34 + i * 0.8) * np.clip(u, 0, 1); d = np.abs(f.x - x0) / np.maximum(0.1, wid); m = (u > 0) & (u < 1); eat = grit > q * 1.1 - 0.25
            for lim, c in ((1.0, RED), (0.7, FIRE), (0.4, GOLD), (0.16, WHITE)): f.put(m & eat & (d < lim * (1 - 0.4 * q)), c)
        fr.append(f)
    fxkit.save(out, "ring_relit", fr, 30, (px, py))


def puffs(f: F, t: float, items: list, grit: np.ndarray, px: float, py: float) -> None:
    for x0, dx, dy, r, life in items:
        q = t / life
        if q >= 1: continue
        e = 1 - (1 - q) ** 2; x, y = px + x0 + dx * e, py - dy * e; m = (((f.x - x) / 1.5) ** 2 + (f.y - y) ** 2 < (r * (0.5 + 0.7 * e)) ** 2) & (grit > q * 1.05 - 0.1) & (f.y < py + 2); f.put(m, DUST[1 if q < 0.55 else 0]); f.put(m & (f.y < y - r * 0.25), DUST[2 if q < 0.45 else 1])


def skid(out: Path) -> None:
    rng = np.random.default_rng(7); W, H, px, py, n = 90, 26, 34, 21, 18; grit = rng.random((H, W)); it = [(b + rng.uniform(-4, 5), rng.uniform(4, 30), rng.uniform(1, 11), rng.uniform(1.0, 2.6), rng.uniform(0.28, 0.56)) for b in (-14, 26) for _ in range(9)]; sp = [(b, rng.uniform(40, 110), rng.uniform(20, 80), rng.uniform(0.15, 0.36)) for b in (-14, 26) for _ in range(5)]; fr = []
    for i in range(n):
        t = i / 30; f = F(W, H); puffs(f, t, it, grit, px, py)
        for b, vx, vy, life in sp:
            if t < life: streak(f, px + b + 6 + vx * t, py - vy * t + 220 * t * t, vx, -vy + 440 * t, 2, 4.4 - 4 * t / life)
        fr.append(f)
    fxkit.save(out, "heel_skid", fr, 30, (px, py))


def knee(out: Path) -> None:
    """The knee and, before it, the foot of the bow come down: grit both ways, embers jump out of the bow's foot."""
    rng = np.random.default_rng(17); W, H, px, py, n = 110, 40, 58, 35, 20; grit = rng.random((H, W)); it = [(rng.uniform(-6, 8), s * rng.uniform(6, 26), rng.uniform(1, 9), rng.uniform(1.2, 3.0), rng.uniform(0.3, 0.62)) for s in (-1, 1) for _ in range(8)] + [(-38 + rng.uniform(-3, 3), s * rng.uniform(3, 12), rng.uniform(1, 6), rng.uniform(0.9, 1.9), rng.uniform(0.25, 0.45)) for s in (-1, 1) for _ in range(4)]
    sp = [(math.radians(rng.uniform(-160, -20)), rng.uniform(50, 130), rng.uniform(0.25, 0.55)) for _ in range(12)]; fr = []
    for i in range(n):
        t = i / 30; f = F(W, H); puffs(f, t, it, grit, px, py)
        for a, v, life in sp:
            if t < life: q = t / life; streak(f, px - 38 + math.cos(a) * v * t, py + math.sin(a) * v * t + 170 * t * t, math.cos(a) * v, math.sin(a) * v + 340 * t, 3 * (1 - q), 4.5 - 4 * q)
        fr.append(f)
    fxkit.save(out, "knee_dust", fr, 30, (px, py))


if __name__ == "__main__":
    o = Path(sys.argv[1])
    for fn in (burst, low, relit, skid, knee): fn(o)
