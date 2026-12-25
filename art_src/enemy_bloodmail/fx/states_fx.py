"""Bloodmail's effects in his states (EnemyRigLoops, on the rig). Usage: python -I states_fx.py <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import blood as B  # noqa: E402
from fxkit import Frame, save  # noqa: E402


def out_(o: Path, name: str, sh: B.Sheet, fps: float, pivot: tuple, loop: bool = False) -> None: save(o, name, [B.F(a) for a in sh.f], fps, pivot, loop)


def dot(f, x, y, c, w=1, h=1): f.a[max(0, y):y + h, max(0, x):x + w] = (*c, 255)


def drip(o: Path) -> None:
    """A drop gathers at the blade's point, lets go and breaks on the stone: 2.4 s, most of it waiting."""
    L = []
    for k in range(29):
        f = Frame(11, 9)
        if 8 <= k < 16: dot(f, 5, 2, B.RED if k < 12 else B.HOT); (k >= 12) and dot(f, 5, 3, B.RED)
        elif k in (16, 17): y = 4 + (k - 16) * 2; dot(f, 5, y, B.RED, 1, 2); dot(f, 5, y + 1, B.HOT)
        elif k == 18: dot(f, 4, 7, B.HOT, 3); dot(f, 3, 6, B.RED); dot(f, 7, 6, B.RED)
        elif k == 19: dot(f, 3, 7, B.RED, 5); dot(f, 2, 5, B.RED); dot(f, 8, 5, B.RED)
        elif 20 <= k < 24: dot(f, 3, 7, B.DARK, 5); (k < 22) and dot(f, 4, 7, B.RED, 3)
        elif 24 <= k < 27: dot(f, 4, 7, B.DARK, 3)
        L.append(f)
    save(o, "blade_drip", L, 12, (5, 2), True)


def spurt(o: Path) -> None:
    """Out of the chest when he is struck: two torn jets back over the shoulder, one low to the front."""
    s = B.Sheet(84, 66, 33); B.burst(s, [(5, 0.0, 0.02, 32, 30, -28, 18, 70, 190, 0.7, 1.7), (2, 0.0, 0.03, 32, 31, -78, 14, 60, 120, 0.6, 1.2)], 60, 63.0, 330, 4, 0.16); out_(o, "blood_spurt", s, 60, (32, 30))


def leak(o: Path) -> None:
    """Running out of the visor in a thread that thickens and breaks, 1.2 s loop."""
    n, T = 36, 1.2; s = B.Sheet(15, 34, n)
    for k in range(n):
        t = k / n; H = np.zeros((s.h, s.w)); S = np.zeros((s.h, s.w)); hold = 3.0 + 7.0 * (t / 0.55 if t < 0.55 else max(0.0, 1 - (t - 0.55) / 0.12)); w = 0.75
        for y in np.arange(0, hold, 0.8): x = 7 + 0.5 * math.sin(y * 0.7 + t * 6.28); B.stamp(H, s.x, s.y, x, 1 + y, w, x, 2 + y, w)
        for start, off in ((0.55, 0), (0.62, 1), (0.05, 0)):
            a = (t - start) % 1.0 * T; y = 3 + 8 + 130 * a * a
            if y < 30.5: B.stamp(H, s.x, s.y, 7 + off, y - 2.2, 0.5, 7 + off, y, 1.0)
            elif a < 0.62: w2 = min(4.5, (a - 0.36) * 40) * (1 - max(0, a - 0.42) / 0.2) ** 0.5; B.stamp(S, s.x, s.y, 7 + off - w2, 31, 0.8, 7 + off + w2, 31, 0.8)
        B.paint(s.f[k], S, 0); B.paint(s.f[k], H, 0)
    out_(o, "visor_leak", s, 30, (7, 1), True)


def lying(o: Path) -> None:
    n = 42; s = B.Sheet(80, 16, n)                                     # his last: wider, and it dries up with him
    for k in range(n): t = k / 24; u = (1 - max(0.0, 1 - t / 0.6) ** 2.4) * max(0.0, min(1.0, (1.72 - t) / 0.45)); B.pool(s.f[k], s.x, s.y, 38, 8, 33 * u, 5.0 * min(1, u * 1.3), 6, 0)
    out_(o, "blood_last", s, 24, (40, 8))


def climb(o: Path) -> None:
    """It goes home: the pool draws in and runs up the legs and the chest in crawling threads that burn as they enter."""
    n = 40; s = B.Sheet(64, 66, n); rng = np.random.default_rng(8); paths = [((30 + d * 0.9), 60, d, h, st, ph) for d, h, st, ph in ((-7, 32, 0.0, 0.4), (6, 32, 0.08, 3.6), (0, 44, 0.16, 1.1))]
    for k in range(n):
        t = k / 60; a = s.f[k]; H = np.zeros((s.h, s.w))
        for x0, y0, d, h, st, ph in paths:
            q = (t - st) / 0.34
            if not 0 < q < 1.45: continue
            head, tail = min(1.0, q), max(0.0, q - 0.45); pr = None
            for e in np.linspace(tail, head, 16):
                y = y0 - h * e; x = x0 + (2 - d * 0.35) * e + 2.4 * math.sin(e * 7 + ph) * (1 - e * 0.5); r = 1.7 * (0.35 + 0.65 * (e - tail) / max(0.01, head - tail)); pt = (x, y, r); B.stamp(H, s.x, s.y, *(pr or pt), *pt); pr = pt
        B.paint(a, H); a[(H > 0.75)] = (*B.PALE, 255)
    out_(o, "blood_climb", s, 60, (32, 60))


def gush(o: Path) -> None:
    """Everything that held him up falls out of the shell at once."""
    s = B.Sheet(120, 74, 52); B.burst(s, [(46, 0.0, 0.24, 58, 34, 90, 46, 20, 90, 1.6, 5.2), (26, 0.0, 0.14, 58, 32, -90, 62, 50, 150, 1.0, 3.6), (14, 0.02, 0.10, 54, 34, 168, 24, 60, 170, 0.9, 3.0), (14, 0.02, 0.10, 62, 34, 12, 24, 60, 170, 0.9, 3.0)], 60, 68.0, 320, 11, 0.42); out_(o, "blood_gush", s, 60, (62, 68))


def dust(o: Path) -> None:
    """Rust and stone dust knocked up by the falling plates: low torn puffs, three greys."""
    n = 30; s = B.Sheet(104, 22, n); rng = np.random.default_rng(5); P = [(52 + d, abs(d) / 60 * 0.12 + rng.uniform(0, 0.12), d * rng.uniform(0.5, 0.9), rng.uniform(6, 13), rng.uniform(4.5, 7.5)) for d in np.linspace(-34, 34, 17)]
    for k in range(n):
        t = k / 40; H = np.zeros((s.h, s.w))
        for x, b, vx, up, r in P:
            a = t - b
            if a < 0 or a > 0.5: continue
            e = 1 - math.exp(-6 * a); q = a / 0.5; B.stamp(H, s.x, s.y, x + vx * e, 19 - up * e, r * (0.5 + e * 0.6) * (1 - q) ** 0.6, x + vx * e * 1.25, 19 - up * e * 0.5, r * 0.7 * (1 - q) ** 0.6)
        X, Y = np.floor(s.x / 2), np.floor(s.y); q = np.abs(np.sin(X * 12.9898 + Y * 78.233) * 43758.5453) % 1; H = H - (q * 0.45 + max(0.0, t - 0.2) * 0.9)     # torn, not round; it thins as it settles
        a = s.f[k]; a[H > 0] = (52, 44, 52, 255); a[H > 0.2] = (84, 74, 80, 255); a[H > 0.42] = (122, 110, 112, 255)
    out_(o, "heap_dust", s, 40, (52, 19))


if __name__ == "__main__":
    for f in (drip, spurt, leak, lying, climb, gush, dust): f(Path(sys.argv[1]))
