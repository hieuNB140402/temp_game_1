"""The headstone the Gravelayer drags out of the floor: where it lies between his fists (middle) and how it is drawn, whole or in halves (grave). Its films are drawn by tomb.py (Task 20.183)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import gl_attacks as ga  # noqa: E402
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

BASE = (105, 128)               # the enemy's ground point on stone_held
FLY = -ga.FREE_3                # s in the air
W, H = 10.0, 16.0               # half of the headstone
NAMES = ["01110", "10001", "10101", "10011", "01000"]


def middle(r, t: float) -> tuple:
    """The headstone's middle (art px off the enemy's ground point) and its turn, t s from the blow."""
    (x1, y1), (x2, y2) = (r.point("atk_stone_1", n, ga.HIT_3 + t) for n in ("fist_far", "fist_near")); dx, dy, a = ga.stone_way(t); return (x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, a


def grave(s, k: int, x: float, y: float, a: float, light: int = 1, part: int = 0, floor: float = 1e9) -> None:
    """A headstone, turned a degrees about its middle: a round head, a broken foot, a name cut into it (light 0..2). part -1 / 1: only that half, split along a crooked line."""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))

    def shape(ox: float, oy: float) -> tuple:
        X, Y = s.x - x - ox, s.y - y - oy; u = X * c + Y * q; v = X * q - Y * c; m = (np.abs(u) < W) & (v < H - np.maximum(0, np.abs(u) - 3.5) ** 2 * 0.17) & (v > -H + 1.6 * np.abs(np.sin(np.floor(u / 3) * 2.3 + 1)))
        if part: cut = (v * 0.62 + u * 0.16 + 1.5 * np.sin(u * 0.7) + np.sin(u * 1.9)) * part; m &= cut > 0
        return m & (s.y < floor), u, v
    m, u, v = shape(0, 0); side = shape(2, 1)[0] | shape(1, 0.5)[0]; al = m | side; o = np.zeros_like(al); o[1:] |= al[:-1]; o[:-1] |= al[1:]; o[:, 1:] |= al[:, :-1]; o[:, :-1] |= al[:, 1:]
    s.put(k, o & (s.y < floor), st.LINE); s.put(k, side & ~m, st.DARK); s.put(k, m, st.MID); N = np.abs(np.sin(np.floor(u / 2) * 12.9 + np.floor(v / 1.6) * 78.2)) * 437 % 1
    s.put(k, m & (N > 0.86), st.DARK); s.put(k, m & (N < 0.10), st.LIGHT)
    e = np.zeros_like(m); e[1:, 1:] = m[:-1, :-1]; s.put(k, m & ~e, st.PALE); e = np.zeros_like(m); e[:-1, :-1] = m[1:, 1:]; s.put(k, m & ~e, st.DARK)
    s.put(k, m & (v > H - 3.2 - 1.5 * N) & (u > -7) & (N > 0.25), st.LEAF); s.put(k, m & (v < -H + 7) & (N > 0.45), st.D1)      # moss on its head, earth on its foot
    s.put(k, m & (np.abs(u - 5 - 0.8 * np.sin(v * 1.1)) < 0.6) & (v > 3), st.LINE)
    i, j = np.floor((u + 5) / 2).astype(int), np.floor((7 - v) / 2).astype(int); g = np.array([[int(b) for b in row] for row in NAMES], bool); ok = m & (i >= 0) & (i < 5) & (j >= 0) & (j < 5); on = np.zeros_like(m); on[ok] = g[j[ok], i[ok]]; s.put(k, on, (st.DEEP, st.NAME, st.GLOW)[light])
