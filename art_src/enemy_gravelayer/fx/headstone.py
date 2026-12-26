"""Headstone: the stone he drags out of the floor and lifts (stone_held, on the enemy's ground point, it follows the clip's fists), the hole it leaves (stone_hole_back / _front), its flight (stone_fly), and how
it ends: broken on him (stone_burst), cut in two by a parry (stone_cut), or on the floor behind him (stone_past). Usage: python -I headstone.py <rig.json> <vfx dir>"""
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
        if part: cut = (u * 0.5 + v * 0.35 + 1.3 * np.sin(u * 0.8)) * part; m &= cut > 0
        return m & (s.y < floor), u, v
    m, u, v = shape(0, 0); side = shape(2, 1)[0] | shape(1, 0.5)[0]; al = m | side; o = np.zeros_like(al); o[1:] |= al[:-1]; o[:-1] |= al[1:]; o[:, 1:] |= al[:, :-1]; o[:, :-1] |= al[:, 1:]
    s.put(k, o & (s.y < floor), st.LINE); s.put(k, side & ~m, st.DARK); s.put(k, m, st.MID); N = np.abs(np.sin(np.floor(u / 2) * 12.9 + np.floor(v / 1.6) * 78.2)) * 437 % 1
    s.put(k, m & (N > 0.86), st.DARK); s.put(k, m & (N < 0.10), st.LIGHT)
    e = np.zeros_like(m); e[1:, 1:] = m[:-1, :-1]; s.put(k, m & ~e, st.PALE); e = np.zeros_like(m); e[:-1, :-1] = m[1:, 1:]; s.put(k, m & ~e, st.DARK)
    s.put(k, m & (v > H - 3.2 - 1.5 * N) & (u > -7) & (N > 0.25), st.LEAF); s.put(k, m & (v < -H + 7) & (N > 0.45), st.D1)      # moss on its head, earth on its foot
    s.put(k, m & (np.abs(u - 5 - 0.8 * np.sin(v * 1.1)) < 0.6) & (v > 3), st.LINE)
    i, j = np.floor((u + 5) / 2).astype(int), np.floor((7 - v) / 2).astype(int); g = np.array([[int(b) for b in row] for row in NAMES], bool); ok = m & (i >= 0) & (i < 5) & (j >= 0) & (j < 5); on = np.zeros_like(m); on[ok] = g[j[ok], i[ok]]; s.put(k, on, (st.DEEP, st.NAME, st.GLOW)[light])


def held(o, r) -> None:
    n = int((FLY * 0 + ga.FREE_3 - ga.OUT_3) * 60) + 1; s = st.Sheet(150, 160, n, 60)
    for k in range(n):
        t = ga.OUT_3 + k / 60; x, y, a = middle(r, t)
        grave(s, k, BASE[0] + x, BASE[1] + y, a, 0 if t < -0.9 else 1 if t < -0.66 else 2, floor=BASE[1] + 2 if t < -1.0 else 1e9)
    st.chips(s, [(b, BASE[0] - 20 + d, BASE[1] - 30 - 40 * b, 90 + d * 2, 30, z, 500 + i) for i, (b, d, z) in enumerate(((0.36, -6, 1.6), (0.42, 4, 1.2), (0.5, 8, 1.5), (0.58, -9, 1.1)))], BASE[1] + 1); st.save(o, "stone_held", s, BASE)


def hole(o) -> None:
    """Under his fists: the paving bursts, and once the stone is out a hole is left, edged with thrown earth."""
    n = 116; cx, cy = 110, 60; hx = cx - 22; q = np.random.default_rng(61); s = st.Sheet(200, 80, n, 60)
    for k in range(n):
        t = k / 60; left = (n / 60 - t) / 0.25
        if left < 1 and int(left * 4) % 2 == 0: continue
        w = 13 * min(1.0, 0.45 + t * 1.6); X = (s.x - hx) / w; Y = (s.y - cy - 1) / 3.6; R = np.hypot(X, Y) + 0.22 * st.noise(s, 0, 4.0); s.put(k, R < 1.25, st.DARK); s.put(k, R < 1.0, st.LINE); s.put(k, (R > 1.08) & (R < 1.3) & (Y > 0.2), st.D3)
        for i, c in enumerate([[(-13, 0), (-22, 2), (-31, 0)], [(-10, 3), (-17, 8), (-27, 9)], [(13, 1), (22, 3), (33, 1)], [(11, 4), (17, 8), (28, 9)]]): st.crack(s, k, [(hx + x, cy + y) for x, y in c], min(1.0, t / 0.08), 0.0)
    st.save(o, "stone_hole_back", s, (cx, cy)); s = st.Sheet(200, 80, n, 60)
    st.dust(s, [(0.0 + abs(d) * 0.006, hx + d * 4, cy + 1, d * 9, 3 + 6 * q.random(), 4 + 3.5 * q.random(), 0.4 + 0.25 * q.random()) for d in np.linspace(-5, 5, 13)] + [(0.34 + 0.02 * i, hx + d, cy, d * 2.2, 8, 4.5, 0.4) for i, d in enumerate((-9, -3, 4, 10))], floor=cy + 7)
    st.chips(s, [(b, hx + d, cy, a, v, z, 520 + i) for i, (b, d, a, v, z) in enumerate(((0.0, -8, -125, 150, 2.0), (0.0, 7, -58, 160, 1.7), (0.0, -2, -96, 175, 1.3), (0.34, -8, -140, 140, 2.3), (0.34, 9, -42, 150, 2.0), (0.36, 3, -78, 165, 1.4)))], cy + 5); st.save(o, "stone_hole_front", s, (cx, cy))


def fly(o, a0: float) -> None:
    """End over end, a turn and a quarter, earth and name-light torn off behind it."""
    n = int(FLY * 60) + 2; s = st.Sheet(110, 80, n, 60); cx, cy = 42, 40; N = st.noise(s, 0, 11.0)
    for k in range(n):
        for i, (y0, l, c) in enumerate(((-11, 34, st.D2), (-5, 48, st.D3), (2, 56, st.NAME), (8, 42, st.D3), (13, 26, st.D1))):
            g = min(1.0, k / 5); X = (s.x - cx) / (l * g + 1e-3); s.put(k, (X > 0.12) & (X < 1) & (np.abs(s.y - cy - y0 * (1 - X * 0.35) + X * 9) < 1.6 * (1 - X) + 0.3) & ((np.floor(s.x / 3) * 7 + i * 5 + k * 3) % 9 > X * 6), c)
        grave(s, k, cx, cy, a0 - 440 * k / n, 2)
    st.save(o, "stone_fly", s, (cx, cy))


def bite(o, a: float) -> None:
    """It has reached him: driven against his chest it cracks from the middle, until the blow is settled (burst, cut or past take over)."""
    n = 20; s = st.Sheet(90, 80, n, 60); cx, cy = 45, 40
    for k in range(n):
        x = cx - min(4, k) + (k % 2 if k > 3 else 0); grave(s, k, x, cy, a, 2); g = min(1.0, k / 7)
        for c in ([(0, 0), (-5, -4), (-8, -3), (-13, -7)], [(0, 0), (4, 5), (10, 4), (14, 8)], [(0, 0), (3, -5), (2, -10)], [(0, 0), (-3, 4), (-2, 9)]): st.crack(s, k, [(x + u, cy + v) for u, v in c], g, 1.0 if k > 1 else 0.0)
    st.chips(s, [(0.02, cx - 6, cy + d, an, v, 1.3, 600 + i) for i, (d, an, v) in enumerate(((-8, -110, 120), (8, 150, 90), (-4, -150, 110), (5, -60, 100)))], 78); st.save(o, "stone_bite", s, (cx, cy))


def burst(o) -> None:
    """Broken on him: a dent of white, then the pieces, and the name stays on him for a moment."""
    n = 42; s = st.Sheet(230, 150, n, 60); cx, cy = 122, 62; q = np.random.default_rng(8); A = np.arctan2(s.y - cy, cx - s.x) % 6.283; R = np.hypot(s.x - cx, s.y - cy); an = np.array([0.05, 0.42, 1.15, 2.7, 4.75, 5.55, 5.95]); L = np.array([54, 34, 24, 15, 20, 30, 46])
    for k in range(10):
        u = 1 - (1 - min(1, (k + 1) / 4)) ** 2; near = max(0.0, (k - 1) / 7)
        for a, l in zip(an, L):
            d = np.abs((A - a + 3.1416) % 6.283 - 3.1416); w = 0.24 * (1 - np.clip(R / (l * u + 1e-3), 0, 1)); b = (d < w + 0.02) & (R < l * u) & (R > l * near); s.put(k, b, st.LINE); s.put(k, b & (d < w * 0.85), st.D2); s.put(k, b & (d < w * 0.55), st.PALE); s.put(k, b & (R < l * u * 0.45), st.WHITE if k < 4 else st.LIGHT)
        if k < 4: s.put(k, R < 9 - k * 1.5, st.WHITE)
    st.dust(s, [(0.02, cx + x, cy + y, vx, vy, 5 + 3 * q.random(), 0.4) for x, y, vx, vy in ((-4, -4, -42, -8), (-2, 4, -36, 10), (5, -6, 22, -12), (4, 6, 26, 8), (0, 0, -20, 0))])
    st.chips(s, [(0.0, cx + d, cy, a, v, z, 540 + i) for i, (d, a, v, z) in enumerate(((-6, -165, 165, 5.2), (4, -62, 150, 4.4), (-3, -118, 175, 3.8), (6, -22, 140, 3.4), (-8, 170, 130, 3.0), (0, -95, 150, 2.2), (-5, -145, 200, 2.0), (5, -40, 185, 1.7), (3, 20, 120, 2.0)))], 100, fade=0.2)
    big = [[int(b) for b in row for _ in (0, 1)] for row in NAMES for _ in (0, 1)]
    for k in range(5, 32):
        c = st.WHITE if k < 9 else st.GLOW if k < 17 else st.NAME if k < 25 else st.DEEP
        for j, row in enumerate(big):
            for i, b in enumerate(row):
                if b and ((i * 7 + j * 11) % 13) / 13 < 1.2 - max(0, k - 17) / 13: s.dot(k, cx - 5 + i, cy - 5 + j, c)
    st.save(o, "stone_burst", s, (cx, cy))


def halves(o) -> None:
    """Parried: cut across, one half goes over him, the other past his feet; both break on the floor behind."""
    n = 40; s = st.Sheet(260, 150, n, 60); cx, cy = 180, 80; floor = cy + 38
    for k in range(n):
        t = k / 60
        for p, vx, vy, w, a0 in ((1, -330, -150, -520, -70), (-1, -210, 40, 300, -70)):
            x, y = cx + vx * t, cy + vy * t + 460 * t * t
            if y < floor - 9 and x > 8: grave(s, k, x, y, a0 + w * t, 2 if t < 0.1 else 1, p)
        if k < 5: s.put(k, np.abs((s.x - cx) * 0.5 + (s.y - cy) * 0.87) < (2.2 - k * 0.4) * np.clip(1 - np.hypot(s.x - cx, s.y - cy) / 34, 0, 1) + 0.0, st.WHITE)
    hits = ((0.25, cx - 210 * 0.25, 5), (0.4, cx - 330 * 0.36, 4))
    st.dust(s, [(b, x + d, floor + 1, d * 4, 6, 5, 0.35) for b, x, _ in hits for d in (-7, 0, 7)], floor=floor + 5); st.chips(s, [(b, x + d, floor - 4, a, v, z, 560 + i) for i, (b, x, z) in enumerate(hits) for d, a, v, z in ((-4, -150, 110, z * 0.8), (3, -60, 100, z * 0.65), (0, -100, 130, z * 0.45))], floor + 4); st.save(o, "stone_cut", s, (cx, cy))


def past(o) -> None:
    """Dodged: it goes on, strikes the floor behind him and breaks there."""
    n = 46; s = st.Sheet(230, 130, n, 60); cx, cy = 170, 60; floor = cy + 38; T = 0.13; q = np.random.default_rng(9)
    for k in range(n):
        t = k / 60
        if t < T: grave(s, k, cx - 520 * t, cy + 150 * t + 700 * t * t, -150 - 900 * t, 2)
    x = cx - 520 * T
    for k in range(int(T * 60), n - 6): st.crack(s, k, [(x, floor), (x - 12, floor + 2), (x - 24, floor + 1)], 1.0, max(0.0, 1 - (k / 60 - T) / 0.3)); st.crack(s, k, [(x, floor), (x + 9, floor + 3), (x + 20, floor + 2)], 1.0, max(0.0, 1 - (k / 60 - T) / 0.3))
    st.dust(s, [(T, x + d * 5, floor + 1, d * 12 - 12, 4 + 6 * q.random(), 5 + 3 * q.random(), 0.42) for d in np.linspace(-4, 4, 9)], floor=floor + 6); st.chips(s, [(T, x + d, floor - 3, a, v, z, 580 + i) for i, (d, a, v, z) in enumerate(((-6, -150, 170, 4.6), (4, -70, 140, 4.0), (-2, -112, 190, 3.2), (7, -35, 120, 2.6), (-8, -165, 200, 2.0), (2, -92, 160, 1.6)))], floor + 4); st.save(o, "stone_past", s, (cx, cy))


if __name__ == "__main__": P = RigPath(sys.argv[1]); O = sys.argv[2]; held(O, P); hole(O); A0 = middle(P, ga.FREE_3)[2]; fly(O, A0); bite(O, A0 - 440 * (FLY * 60) / (int(FLY * 60) + 2)); burst(O); halves(O); past(O)
