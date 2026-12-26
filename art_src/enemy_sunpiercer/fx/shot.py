"""Skill 1, Emberstring Shot. On the rig (one cell = his art px): nock (a thread of fire on the string becomes the arrow), loose (the string lets go), foot_plant. In the fight (4.96 pt): arrow_fly, arrow_hit, arrow_break (parried).
The arrow's head is a small eclipse, black with a burning rim, like the ring in his chest. Usage: python -I shot.py <vfx dir> <source dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import fxkit  # noqa: E402
from archer_attacks import NOCK_AT, SHOT_LOOSE, draw_pull  # noqa: E402
from fires import DEEP, F, FIRE, GOLD, RED, WHITE  # noqa: E402
from states import ASH, DUST, dot, puffs, streak  # noqa: E402

COAL = (22, 12, 14); TONES = ((1.0, DEEP), (0.8, RED), (0.56, FIRE), (0.32, GOLD), (0.14, WHITE))


def smooth(seed: int, w: int, h: int, s: int) -> np.ndarray:
    """Tiling noise in blobs of `s` cells, 0..1."""
    r = np.random.default_rng(seed).random((h // s + 1, w // s + 1)); r[-1], r[:, -1] = r[0], r[:, 0]; y, x = np.mgrid[0:h, 0:w] / s; i, j = y.astype(int), x.astype(int); u, v = y - i, x - j; a = lambda di, dj: r[np.minimum(i + di, r.shape[0] - 1), np.minimum(j + dj, r.shape[1] - 1)]
    return (a(0, 0) * (1 - u) + a(1, 0) * u) * (1 - v) + (a(0, 1) * (1 - u) + a(1, 1) * u) * v


def tongue(f: F, x: float, y: float, ang: float, L: float, wid: float, start: float, grit: np.ndarray, wave: float = 0.0, ph: float = 0.0, cool: float = 0.0, bend: float = 0.0) -> None:
    """A torn blade of fire from (x, y) along ang: `start` 0..1 is how much of its root has gone out, cool 0..1 takes the hot tones away."""
    c, s = math.cos(ang), math.sin(ang); u = ((f.x - x) * c + (f.y - y) * s) / max(1.0, L); w = -(f.x - x) * s + (f.y - y) * c - bend * L * u * u - wave * np.sin(u * 7 - ph) * np.clip(u, 0, 1); lim = 1 - 0.34 * grit; half = wid * np.power(np.clip(u, 0, 1), 0.35) * np.sqrt(np.clip(1 - u / lim, 0, 1)) * (0.55 + 0.8 * grit); d = np.abs(w) / np.maximum(0.05, half); m = (u > start * (0.75 + 0.5 * grit)) & (u < lim)
    for k, col in TONES: f.put(m & (d < k * (1 - cool * (0.0 if k > 0.7 else 0.9))), col)


def nock(out: Path) -> None:
    """From the pinch of fire at the string a thread runs to the bow hand and past it, thickens, and the head catches; embers of the bow are drawn along it to the tip."""
    rng = np.random.default_rng(3); W, H, px, py = 108, 46, 56, 23; n = int((SHOT_LOOSE - NOCK_AT) * 30); fr = []; em = [(rng.uniform(-46, 30), rng.uniform(-19, 19), rng.uniform(0.05, 0.36)) for _ in range(20)]
    for i in range(n):
        t = i / 30; T = NOCK_AT + t; p = draw_pull(T); f = F(W, H); nx, tip = px + 14.5 + 20 * p, px - 44 + 20 * p; g = min(1.0, t / 0.2); g = g * g * (3 - 2 * g); head = nx + (tip - nx) * g; y0 = py - 0.5
        if T < 0.63: m = (f.x > head) & (f.x < nx + 1); f.put(m & (np.abs(f.y - y0) < 0.6 + 0.9 * (np.sin(f.x * 0.9 + i * 2) > 0.5)), RED); f.put(m & (np.abs(f.y - y0) < 0.6), GOLD if i % 2 else FIRE)
        for dx, dy, r in ((0, 0, 2.6),): b = np.hypot(f.x - head, f.y - y0); f.put(b < r * (0.6 + 0.4 * g), FIRE); f.put(b < r * 0.6, WHITE)
        for ex, ey, late in em:   # drawn in to the head
            q = (t - late) / 0.16
            if 0 < q < 1: x, y = px + ex + (tip - px - ex) * q * q, y0 + ey * (1 - q * q); streak(f, x, y, tip - px - ex, -ey, 1 + 3 * q, 1.4 + 3.2 * q)
        if T > 0.63:   # the head burns: a flame that is pulled back over the shaft, stronger as he holds
            k = min(1.0, (T - 0.63) / 0.22)
            for j in range(3): L = (6 + 9 * k) * (0.7 + 0.5 * rng.random()); tongue(f, tip + 1, y0, (j - 1) * 0.42 - 0.12, L, 2.2 + 1.2 * k, 0.0, rng.random((H, W)) * 0.6 + 0.2)
            f.put(np.hypot(f.x - tip, f.y - y0) < 1.2 + 1.3 * k, GOLD); f.put(np.hypot(f.x - tip, f.y - y0) < 0.8 + 0.7 * k, WHITE)
        fr.append(f)
    fxkit.save(out, "nock", fr, 30, (px, py))


def loose(out: Path) -> None:
    """The string snaps home: its fire is thrown forward off both limbs, a short torn jet follows the arrow, sparks spray from the thread."""
    rng = np.random.default_rng(6); W, H, px, py, n = 120, 110, 72, 55, 15; fr = []; g = smooth(4, W, H, 4); sp = [(rng.uniform(-38, 38), math.radians(180 + rng.uniform(-34, 34)), rng.uniform(80, 250), rng.uniform(0.12, 0.36)) for _ in range(26)]
    for i in range(n):
        t = i / 30; f = F(W, H); q = t / 0.3
        if q < 1:
            L = 50 * (1 - (1 - min(1, (i + 1) / 3)) ** 2); tongue(f, px + 2, py - 0.5, math.pi, L, 5.5 * (1 - 0.6 * q), q * 1.1, np.roll(g, -5 * i, 1), 1.5, i, q)
            for s in (-1, 1): tongue(f, px + 14 - 6 * min(1, i / 2), py + s * 34, math.pi + s * (0.55 - 0.25 * q), 22 * min(1, (i + 1) / 3), 2.6 * (1 - 0.5 * q), q * 1.2, np.roll(g, -4 * i, 1), 1.0, i, q)
        for y, a, v, life in sp:
            if t < life: k = t / life; streak(f, px + 12 + math.cos(a) * v * t, py + y * (1 - 0.3 * k) + math.sin(a) * v * t + 90 * t * t, math.cos(a) * v, math.sin(a) * v, 6 * (1 - k), 4.6 - 4.2 * k)
        fr.append(f)
    fxkit.save(out, "loose", fr, 30, (px, py))


def plant(out: Path) -> None:
    rng = np.random.default_rng(27); W, H, px, py, n = 64, 22, 30, 18, 15; grit = rng.random((H, W)); it = [(rng.uniform(-5, 5), s * rng.uniform(5, 22), rng.uniform(1, 8), rng.uniform(1.0, 2.4), rng.uniform(0.25, 0.48)) for s in (-1, 1) for _ in range(6)]; fr = []
    for i in range(n): f = F(W, H); puffs(f, i / 30, it, grit, px, py); fr.append(f)
    fxkit.save(out, "foot_plant", fr, 30, (px, py))


if __name__ == "__main__":
    o = Path(sys.argv[1])
    for fn in (nock, loose, plant): fn(o)
