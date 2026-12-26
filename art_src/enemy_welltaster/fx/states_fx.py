"""The Welltaster's effects in his states (played on the rig by its loops). Usage: python -I states_fx.py <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import fel  # noqa: E402


def flame(o) -> None:
    """The water in his palm (2 s loop): it lies in the hand and burns up in low tongues that lean and tear; a few drops go round the hand as in the picture."""
    n = 48; s = fel.Sheet(50, 48, n, 24); cx, cy = 25, 36; X, Y = s.x - cx, s.y - cy
    def src(k):
        u = k / n; S = np.clip(1.15 - np.hypot(X / 6.6, Y / 1.9), 0, 1) * 0.62
        for x, r, w, ph in ((-3.6, 1.9, 3, 0.1), (0.4, 2.5, 2, 0.55), (3.9, 1.7, 3, 0.8)): S = np.maximum(S, np.clip(1.5 - np.hypot(X - x - 0.9 * math.sin(math.tau * (u * 2 + ph)), Y + 0.6) / r, 0, 1) * (0.78 + 0.34 * math.sin(math.tau * (u * w + ph))))
        return S
    F = fel.burn(50, 48, n, src, 1.5, 1.7, 0.078, 0.24)
    for k in range(n):
        u = k / n; s.heat(k, F[k], (0.10, 0.24, 0.42, 0.62, 0.84))
        for a0, r in ((0.0, 13), (0.36, 11.5), (0.68, 14)):
            for j in range(12):
                a = math.tau * (a0 + u - j * 0.013); x, y = cx + r * math.cos(a), cy - 2 + r * 0.42 * math.sin(a) - 3.0 * math.cos(a)
                if math.sin(a) > -0.35: s.dot(k, x, y, fel.HOT if j == 0 else fel.LIGHT if j < 5 else fel.MID if j < 9 else fel.DARK)
    fel.save(o, "palm_flame", s, (cx, cy), True)


CLEAR = ((40, 58, 74), (84, 118, 138), (142, 184, 200), (206, 234, 240))
STONE = ((46, 44, 46), (80, 78, 76), (118, 114, 106))
HAND = (-31.0, -8.0)          # his hand on the floor, from the point between his feet (cells)


def drops(s, seed: int, n: int, at: tuple, ang: tuple, v: tuple, g: float, t0: tuple = (0, 0.0), floor: float = 1e9, tones=(fel.HOT, fel.LIGHT, fel.MID, fel.DARK), life: tuple = (0.25, 0.5)) -> None:
    """Drops thrown from a place: each leaves a short streak behind it, darkens and is gone (cells, seconds)."""
    q = np.random.default_rng(seed)
    for _ in range(n):
        a, sp, b, l = math.radians(q.uniform(*ang)), q.uniform(*v), q.uniform(*t0) if t0[1] else 0.0, q.uniform(*life); big = q.random() < 0.3; x0, y0 = at[0] + q.normal() * 1.5, at[1] + q.normal()
        for k in range(s.n):
            t = k / s.fps - b
            if t < 0 or t > l: continue
            for j in range(4):
                u = max(0.0, t - j * 0.012); x, y = x0 + math.cos(a) * sp * u, y0 + math.sin(a) * sp * u + g * u * u / 2
                if y < floor: s.dot(k, x, y, tones[min(3, j // 2 + int(3 * t / l))], 2 if big and j < 2 else 1, 2 if big and j < 2 else 1)


def slop(o) -> None:
    """A blow: the water leaps out of his palm, one torn sheet and a handful of drops."""
    s = fel.Sheet(84, 76, 14, 24); c = (40, 40)
    for k in range(7):
        u = (k + 1) / 7; r = 4 + 17 * u ** 0.6; a = np.arctan2(s.y - c[1], s.x - c[0]); d = np.hypot(s.x - c[0], s.y - c[1]); w = 4.4 * (1 - u) + 0.6; n = fel.noise(a * 5 + 30, np.full_like(a, k * 0.5)); on = np.clip(1 - np.abs(a + 1.0) / (1.25 - 0.4 * u), 0, 1)
        s.heat(k, np.clip(1.2 - np.abs(d - r - 5 * (n - 0.5)) / w, 0, 1.2) * np.where(on > 0, (0.5 + 0.9 * n) * on ** 0.4, 0) * (1.1 - 0.5 * u), (0.16, 0.3, 0.45, 0.62, 0.85))
    drops(s, 3, 22, c, (-125, 5), (50, 135), 260); fel.save(o, "slop", s, c)


def land(o) -> None:
    """Both feet and a hand strike the floor: low dust runs out to the sides, grit hops."""
    s = fel.Sheet(150, 40, 14, 24); c = (75, 34)
    for k in range(14):
        u = (k + 1) / 14; q = 1 - (1 - u) ** 2.4
        for side in (-1, 1):
            X = (s.x - c[0]) * side; f = 8 + 52 * q; h = (3 + 9 * math.sin(math.pi * min(1, u * 1.1)) ** 0.7) * np.clip(1 - np.abs(X - f * 0.72) / (f * 0.34 + 4), 0, 1) ** 0.6; n = fel.noise(X * 0.22 - k * 0.5 + 20, s.y * 0.3 + k * 0.25); H = np.where((s.y > c[1] - h * (0.55 + 0.9 * n)) & (h > 1.2), 1.0, 0) * (s.y < c[1] + 1) * (n > 0.22 + 0.55 * u)
            s.put(k, H > 0, STONE[0]); s.put(k, (H > 0) & (n > 0.42 + 0.4 * u), STONE[1]); s.put(k, (H > 0) & (n > 0.62 + 0.3 * u), STONE[2])
    drops(s, 8, 16, c, (-160, -20), (40, 100), 330, floor=c[1] + 1, tones=(STONE[2], STONE[2], STONE[1], STONE[0])); fel.save(o, "land", s, c)


def lake(s, k: int, u: float, cx: float, cy: float, grow: float, amp: float = 1.0) -> None:
    """The spilt water at phase u of a turn: a torn flat pool with a bright crest that wanders round its edge; grow 0..1."""
    X, Y = (s.x - cx) / (25 * grow + 0.01), (s.y - cy) / (4.6 * grow ** 0.6 + 0.01); a = np.arctan2(Y, X); d = np.hypot(X, Y); e = d + 0.30 * (fel.noise(np.cos(a) * 2.2 + 9, np.sin(a) * 2.2 + 9 + 0.0 * u) - 0.5) + 0.10 * amp * np.sin(a * 3 + math.tau * u); r = fel.noise(s.x * 0.16 + 3, s.y * 0.7 + 1); w = np.sin(d * 7 - math.tau * 2 * u + 4 * r)
    s.put(k, e < 1.0, fel.DEEP); s.put(k, e < 0.86, fel.DARK); s.put(k, (e < 0.72) & (w > 0.2), fel.MID); s.put(k, (e < 0.6) & (w > 0.88), fel.LIGHT); s.put(k, (np.abs(e - 0.9) < 0.07) & (np.cos(a - 2.2 + math.sin(math.tau * u)) > 0.45), fel.LIGHT)


def pool(o) -> None:
    """The well's water on the stones round his hand (2.4 s loop); it burns low in three or four places."""
    n = 57; s = fel.Sheet(74, 34, n, 24); cx, cy = 37, 26; q = ((-15, 1.5, 0.0, 1), (-4, 1.9, 0.4, 2), (9, 1.6, 0.7, 1), (17, 1.1, 0.2, 2))
    def src(k):
        S = np.zeros((s.h, s.w)); u = k / n
        for x, r, ph, w in q: S = np.maximum(S, np.clip(1.4 - np.hypot(s.x - cx - x - 1.2 * math.sin(math.tau * (u + ph)), (s.y - cy) * 1.3) / r, 0, 1) * (0.5 + 0.5 * math.sin(math.tau * (u * w + ph))))
        return S
    F = fel.burn(s.w, s.h, n, src, 0.9, 1.3, 0.085, 0.26)
    for k in range(n): lake(s, k, k / n, cx, cy, 1.0); s.heat(k, F[k], (0.12, 0.26, 0.44, 0.66, 0.86))
    fel.save(o, "pool", s, (cx - HAND[0], cy), True)


def pour(o) -> None:
    """It runs out between his fingers and spreads (0.42 s; the pool of `stunned` takes over)."""
    s = fel.Sheet(90, 44, 10, 24); cx, cy = 45, 34
    for k in range(10):
        u = (k + 1) / 10; lake(s, k, 0.0, cx, cy, 1 - (1 - u) ** 2.2, 1.0)
        if k < 7:
            for j in range(5):
                x = cx - 5 + j * 2.6 + math.sin(j * 2.1 + k * 0.6); m = (np.abs(s.x - x) < 0.6 + 0.7 * (j % 2) * (1 - k / 7)) & (s.y > cy - 9 + max(0, k - 3) * 2.4) & (s.y < cy - 9 + 5 * (k + 1)) & (s.y < cy + 1); s.put(k, m, fel.LIGHT if j % 2 else fel.MID)
    drops(s, 5, 20, (cx, cy - 1), (-165, -15), (40, 95), 300, (0.0, 0.1), cy + 2); fel.save(o, "pour", s, (cx - HAND[0], cy))


def drink(o) -> None:
    """The pool draws together, climbs in threads to his hand and is gone from the floor (0.5 s)."""
    s = fel.Sheet(90, 60, 12, 24); cx, cy = 45, 50; q = np.random.default_rng(4)
    for k in range(12):
        u = k / 11; g = max(0.0, 1 - u * 1.25) ** 0.8
        if g > 0.08: lake(s, k, u, cx, cy, g, 1.4)
    for _ in range(26):
        x0, b, l, w = q.uniform(-22, 22), q.uniform(0, 5.5), q.uniform(3.5, 5.5), q.uniform(-7, 7)
        for k in range(12):
            for j in range(9):
                v = (k - b - j * 0.22) / l
                if 0 <= v <= 1: e = v * v; x = cx + x0 * (1 - e) + w * math.sin(math.pi * v); y = cy - 12 * e - 9 * math.sin(math.pi * v) * (1 - v); s.dot(k, x, y, fel.HOT if j < 1 else fel.LIGHT if j < 3 else fel.MID if j < 6 else fel.DARK, 2 if j < 3 else 1)
    fel.save(o, "drink", s, (cx - HAND[0], cy))


def gust(o) -> None:
    """One great beat of the wings: the air strikes the floor and runs out to both sides, long torn threads with grit in them."""
    s = fel.Sheet(180, 44, 13, 24); c = (90, 38); q = np.random.default_rng(12)
    for i in range(26):
        side = 1 if i % 2 else -1; y0, v, b, ln = q.uniform(0, 1) ** 2 * 16, q.uniform(6.5, 11), q.uniform(0, 3), q.uniform(10, 26); col = STONE[2] if i % 3 else fel.MID
        for k in range(13):
            f = (k - b) * v * (1 - 0.028 * (k - b))
            if k < b: continue
            for j in range(int(ln * min(1, (k - b) / 2) * max(0, 1 - (k - b) / 9))):
                x = 12 + f - j
                if x > 8 and x < 86: s.dot(k, c[0] + side * x, c[1] - y0 * (0.4 + x / 80) + 1.2 * math.sin(x * 0.12 + i), col if j < ln * 0.4 else STONE[1] if j < ln * 0.75 else STONE[0])
    fel.save(o, "gust", s, c)


def clear(o) -> None:
    """In his hand the green burns down and out, and what is left is water: clear, still, a little light on it (1.1 s). He drinks; the last of it runs through his fingers."""
    n = 34; s = fel.Sheet(56, 60, n, 30); cx, cy = 28, 34; X, Y = s.x - cx, s.y - cy
    src = lambda k: np.clip(1.3 - np.hypot(X / 5.5, Y / 2.2), 0, 1) * max(0.0, 1 - k / 9); F = fel.burn(56, 60, n, src, 1.3, 1.5, 0.10, 0.24, turns=1)
    for k in range(n):
        full = min(1, max(0, (k - 5) / 5)) * max(0.0, min(1, (31 - k) / 9)); r = 7.0 * full; w = math.sin(k * 0.55)
        if r > 0.8:
            top = -2.6 * full - 1.1 * np.sin(X * 0.55 + k * 0.6) * full - 1.6 * full * np.cos(np.clip(X / r, -1, 1) * 1.5); low = (3.6 + 1.0 * np.sin(X * 1.3 + 1)) * full * np.sqrt(np.clip(1 - (X / (r + 0.4 * w)) ** 2, 0, 1)); on = (np.abs(X) < r) & (Y > top) & (Y < low)
            s.put(k, on, CLEAR[0]); s.put(k, on & (Y < low - 1.2), CLEAR[1]); s.put(k, on & (Y < top + 2.2 + 0.8 * np.sin(X * 0.8 - k * 0.7)), CLEAR[2]); s.put(k, on & (Y < top + 1.2) & (np.sin(X * 0.7 + k * 0.45) > 0.35), CLEAR[3]); s.put(k, on & (np.abs(X - 2.5 * w) < 1) & (np.abs(Y - 0.8) < 0.8), CLEAR[3])
        s.heat(k, F[k] if k < 12 else F[k] * 0, (0.12, 0.26, 0.44, 0.66, 0.86))
    drops(s, 9, 16, (cx - 1, cy + 3), (70, 110), (4, 14), 110, (0.3, 0.9), tones=(CLEAR[3], CLEAR[2], CLEAR[2], CLEAR[1]), life=(0.3, 0.45)); fel.save(o, "clear", s, (cx, cy))


if __name__ == "__main__":
    for f in (flame, slop, land, pool, pour, drink, gust, clear): f(sys.argv[1])
