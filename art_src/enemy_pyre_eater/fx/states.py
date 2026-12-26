"""The Pyre Eater's effects in his states, on the rig (EnemyRigLoops). Usage: python -I states.py <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from kit import FIRE, GOLD, LIGHT, RED, WINE, Fire, Frame, save, sparks  # noqa: E402


def coals(o: Path) -> None:
    """Struck in the chest: the furnace door is knocked open. One gout of fire back over the shoulder, slag and sparks."""
    r = np.random.default_rng(7); F = Fire(7); n = 33; W, H, px, py = 116, 96, 42, 58
    for i in range(26): a = math.radians(r.uniform(-62, -8)); v = r.uniform(70, 230); F.add(r.uniform(0, 0.05), r.uniform(0.16, 0.36), px, py, math.cos(a) * v, math.sin(a) * v, 7.0, r.uniform(2.5, 5.0), 60, 6)
    rocks = [(r.uniform(0, 0.02), math.radians(r.uniform(-80, 10)), r.uniform(80, 170), r.uniform(1.3, 2.8), r.uniform(-14, 14)) for _ in range(9)]; sp = [(r.uniform(0, 0.05), r.uniform(0.25, 0.5), px, py, math.cos(q) * v, math.sin(q) * v) for q, v in ((math.radians(r.uniform(-120, 5)), r.uniform(60, 190)) for _ in range(22))]; L = []
    for k in range(n):
        t = k / 60; f = Frame(W, H); F.paint(f, t, tear=0.7)
        for b, a, v, s, w in rocks:
            q = t - b
            if 0 <= q < 0.5: e = (1 - math.exp(-2.5 * q)) / 2.5; f.rock(px + math.cos(a) * v * e, py + math.sin(a) * v * e + 130 * q * q, w * q, s * (1 - max(0, q - 0.35) / 0.16), 1 - q / 0.4)
        sparks(f, t, sp); L.append(f)
    save(o, "coals", L, (px, py))


def leak(o: Path) -> None:
    """Between the claws over his mouth: tongues that squeeze out, lick up and are choked again (1.2 s loop)."""
    n, T = 72, 1.2; W, H, px, py = 52, 60, 26, 46; r = np.random.default_rng(3); F = Fire(3)
    for c, x, d, m in ((0.12, -7, -118, 1.0), (0.40, 4, -74, 0.8), (0.72, -3, -100, 1.15), (0.98, 7, -62, 0.7)):
        for i in range(9):
            b = c + i * 0.016 + r.uniform(0, 0.01); a = math.radians(d + r.uniform(-13, 13)); v = r.uniform(40, 95) * m
            for s in (0, -T, T): F.add(b + s, r.uniform(0.18, 0.34), px + x, py, math.cos(a) * v, math.sin(a) * v, 4.6 * m, 2.2, 90, 3.4)
    sp = [(b + s, 0.5, px + x, py - 3, vx, -60) for b, x, vx in ((0.2, -8, -26), (0.5, 5, 22), (0.8, -2, -12), (1.05, 8, 30)) for s in (0, -T)]; L = []
    for k in range(n): f = Frame(W, H); F.paint(f, k / 60, tear=0.6, smoke=True, climb=128 / T); sparks(f, k / 60, sp, -20); L.append(f)
    save(o, "leak", L, (px, py), True)



def swallow(o: Path) -> None:
    """He gulps it down: a lump of light under the skin goes from the throat to the chest and bursts along the cracks."""
    n = 40; W, H, px, py = 60, 52, 28, 12; L = []; crack = [(-15, -6), (-9, -1), (13, -8), (21, -12), (-11, 9), (13, 9), (3, 16)]; r = np.random.default_rng(5); sp = [(0.24, r.uniform(0.2, 0.42), px + 1, py + 14, r.uniform(-70, 70), r.uniform(-90, 10)) for _ in range(12)]
    for k in range(n):
        t = k / 60; f = Frame(W, H); q = min(1.0, t / 0.22); y = py + 14 * q * q
        if t < 0.27: [f.disc(px + 1 * q, y, s, c, 1.25) for s, c in ((3.6, RED), (2.8, FIRE), (1.9, GOLD), (1.0, LIGHT))]
        u = (t - 0.22) / 0.4
        if 0 <= u < 1:
            for i, (dx, dy) in enumerate(crack):
                a, b = min(1.0, u * 3.2), max(0.0, u * 2.0 - 0.9); w = 2.6 * (1 - u); x0, y0 = px + 1, py + 14
                if b < a: jx, jy = dx * 0.5 + (dy * 0.22 if i % 2 else -dy * 0.2), dy * 0.5 + (dx * 0.14 if i % 2 else -dx * 0.12); mid = (x0 + jx * a, y0 + jy * a); f.line(x0 + jx * b, y0 + jy * b, *mid, w, w * 0.8, GOLD if u < 0.35 else FIRE); a > 0.5 and f.line(*mid, x0 + dx * a, y0 + dy * a, w * 0.8, 0.8, FIRE if u < 0.5 else RED)
            s = 5.5 * (1 - u) ** 1.5; [f.disc(px + 1, py + 14, s * m, c, 1.3) for m, c in ((1.3, RED), (1.0, FIRE), (0.7, GOLD), (0.4, LIGHT))]
        sparks(f, t, sp, 40); L.append(f)
    save(o, "swallow", L, (px, py))


def body(f: Frame, x, y, s, t, ph, q) -> None:
    """Someone made of fire, a dozen cells tall, climbing: a head, a chest, two arms reached up, the rest a ragged tail. q 1..0 how much of him is left."""
    c = [LIGHT, GOLD, FIRE, RED, WINE][min(4, int((1 - q) * 5))]; d = [GOLD, FIRE, RED, WINE, WINE][min(4, int((1 - q) * 5))]; w = math.sin(t * 5 + ph); s *= 1.25
    f.line(x + w * 0.6, y + 7 * s, x - 2.6 * w, y + 15 * s, 1.9 * s, 0.5, d); f.line(x, y + 1.2 * s, x + w * 0.6, y + 7.5 * s, 2.5 * s, 1.7 * s, c); f.disc(x + 0.4 * w, y - 1.6 * s, 1.15 * s, c, 1.2)
    for k, e in ((-1, 0.0), (1, 1.3)): z = math.sin(t * 6 + ph + e) * 0.8; ex, ey = x + k * (2.5 + z * 0.3) * s, y - (0.6 + z * 0.4) * s; f.line(x + k * 0.9 * s, y + 1.6 * s, ex, ey, 1.1, 1.0, c); f.line(ex, ey, x + k * (1.9 + z) * s, y - 5.4 * s, 1.0, 1.0, c)


def leave(o: Path) -> None:
    """Everyone he swallowed goes up out of his open mouth (2.0 s): a pillar of fire that widens and thins, and in it they climb, one after the other, and are gone."""
    n = 112; W, H, px, py = 120, 150, 58, 140; r = np.random.default_rng(12); F = Fire(12)
    for i in range(150): b = r.uniform(0.0, 1.02) ** 1.1; a = math.radians(-97 + r.uniform(-9, 9)); v = r.uniform(120, 260) * (1 - b * 0.35); F.add(b, r.uniform(0.35, 0.7), px, py, math.cos(a) * v, math.sin(a) * v, 4.2 * (1.15 - b * 0.6), r.uniform(5, 11) * (1.1 - b * 0.6), 40, 2.0)
    men = [(0.10 + i * 0.105, px - 9 + ((i * 7) % 11 - 5) * 3.1, 1.0 + 0.35 * ((i * 5) % 3) / 2, i * 1.9) for i in range(11)]; sp = [(r.uniform(0, 1.2), r.uniform(0.5, 0.9), px, py - 6, r.uniform(-45, 34), r.uniform(-230, -90)) for _ in range(46)]; L = []
    for k in range(n):
        t = k / 60; f = Frame(W, H); F.paint(f, t, tear=0.75, climb=70)
        for b, x1, s, ph in men:
            a = t - b
            if 0 < a < 0.95: e = 1 - (1 - a / 0.95) ** 1.6; body(f, px - 4 * e + (x1 - px) * e ** 1.5, py - 12 - 112 * e, s * min(1, 0.4 + a * 4), t, ph, 1 - a / 0.95)
        sparks(f, t, sp, -30); L.append(f)
    save(o, "leave", L, (px, py))


if __name__ == "__main__":
    for g in (coals, leak, swallow, leave): g(Path(sys.argv[1]))
