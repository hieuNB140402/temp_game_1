"""The Bottom of the Well: the burning wind, the water let go from his hand, the well that comes up round the hero. On the hero's pixel (4.96 pt). Usage: python -I well.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import fel  # noqa: E402
import wt_attacks as wa  # noqa: E402

FPS = 30
ROCK = ((22, 24, 26), (44, 48, 46), (70, 76, 70), (100, 106, 94), (134, 138, 118))


def vein(s, H, k: int): return H * (0.45 + 1.1 * fel.noise(s.x * 0.21 + 0.5 * k, s.y * 0.3 + 11))


def wind(o) -> None:
    """One stroke of both wings, thrown (it flies to the left; its middle): a bent sheet, dense along its front, combed out into long threads behind. A loop of 8 frames."""
    n = 8; w, h = 96, 84; s = fel.Sheet(w, h, n, FPS); cx, cy = 34, 42; q = np.random.default_rng(3); T = [(q.uniform(-1, 1), q.uniform(0, 1), q.uniform(8, 44), q.uniform(0.5, 1.9), q.uniform(0, 5) ** 1.3) for _ in range(120)]
    for k in range(n):
        H = np.zeros((h, w))
        for a, ph, ln, th, lag in T:
            y = cy + a * 36 * (1 - 0.15 * ph); x0 = cx - 18 + 26 * a * a + 5 * math.sin(a * 7 + 1) + 6 * a + lag + 2.0 * math.sin(math.tau * (k / n + ph)); y = y + 1.6 * math.sin(math.tau * (k / n + ph * 3)); L = ln * (1 - 0.55 * abs(a)) * (0.75 + 0.25 * math.sin(math.tau * (k / n + ph * 2))); u = (s.x - x0) / L
            on = (u > 0) & (u < 1); H += np.where(on, np.exp(-((s.y - y - 2.2 * a * np.clip(u, 0, 1)) / (th * (1.1 - 0.8 * np.clip(u, 0, 1)))) ** 2 * 1.6) * (1 - np.clip(u, 0, 1)) ** 0.8 * 1.1, 0)
        s.heat(k, vein(s, H, k), (0.2, 0.5, 1.0, 1.9, 3.0))
    fel.save(o, "well_wind", s, (cx, cy), True)


def struck(o) -> None:
    """The wind breaks on him: it is torn in two round him and blown on behind (the hero's chest)."""
    n = 15; w, h = 126, 104; s = fel.Sheet(w, h, n, FPS); cx, cy = 80, 54; f = fel.Spray(w, h, n, 51); q = f.q
    for a0, v0, m in ((180, 9.5, 26), (156, 9.0, 34), (204, 9.0, 34), (128, 5.5, 14), (232, 5.5, 14)):
        for _ in range(m): a = math.radians(a0 + q.normal() * 9); v = v0 * q.uniform(0.25, 1); f.add(q.uniform(0, 2.2), cx + 6 + q.normal() * 3, cy + q.normal() * 9, v * math.cos(a), v * math.sin(a), q.uniform(0.8, 2.6), q.uniform(5, 13))
    F = f.film(0.02, 0.9, 1.3, 2.6)
    for k in range(n): s.heat(k, vein(s, F[k], k), (0.15, 0.42, 1.0, 2.0, 3.8))
    fel.save(o, "well_struck", s, (cx, cy))


def spill(o) -> None:
    """He turns his hand over: the water runs out of it, a rope that thins and breaks (his palm; own pixel, he hangs some 90 cells up)."""
    n = 26; w, h = 40, 120; s = fel.Sheet(w, h, n, FPS); cx, cy = 20, 8; f = fel.Spray(w, h, n, 61); q = f.q
    for i in range(150): t = i / 150 * 13; f.add(t, cx + q.normal() * (1.6 - 0.8 * i / 150) + 1.2 * math.sin(i * 0.19), cy + q.normal(), q.normal() * 0.12, q.uniform(0.6, 2.2), q.uniform(0.8, 2.3) * (1 - 0.45 * i / 150), q.uniform(11, 16))
    F = f.film(0.62, 0.985, 0.18, 2.4, floor=113)
    for k in range(n): s.heat(k, vein(s, F[k], k), (0.18, 0.45, 1.0, 1.9, 3.2))
    fel.save(o, "spill", s, (cx, cy))


def stone(s, k: int, x: float, y: float, w: float, h: float, seed: int, up: float, dark: int, lit: float) -> None:
    """One cut stone of the curb: its foot at y, `up` of it (0..1) out of the ground: a worn top, a broken corner, a joint of moss."""
    q = np.random.default_rng(seed); X, Y = s.x - x, s.y - (y - h * up); tilt = q.uniform(-0.12, 0.12); top = tilt * X + 0.8 * np.sin(X * 1.3 + seed); on = (np.abs(X) < w / 2 + 0.3 * np.sin(Y * 1.1 + seed)) & (Y > top) & (s.y < y + 0.6); chip = q.uniform(1, 3.4); on &= ~((X * (1 if seed % 2 else -1) > w / 2 - chip) & (Y < top + chip * 0.8)); g = fel.noise(s.x * 0.55 + seed * 3.7, s.y * 0.6 + seed)
    tone = np.where(Y < top + 1.7, 3, np.where(X < -w / 2 + 1.4, 3, np.where(X > w / 2 - 1.5, 1, 2))) - (g > 0.66) - dark; tone = np.clip(tone, 0, 4)
    for i in range(5): s.put(k, on & (tone == i), ROCK[i])
    s.put(k, on & (g < 0.2) & (Y > top + 1.5), ROCK[0]); s.put(k, on & (fel.noise(s.x * 0.8 + 40, s.y * 0.8 + seed) > 0.8), (42, 62, 34))
    if lit > 0: s.put(k, on & (Y < top + 1.0) & (g > 0.72 - 0.45 * lit), fel.MID if lit < 0.7 else fel.LIGHT)


def well(o) -> None:
    """The well (the hero's ground point; from OPEN_3 before the blow). The floor goes wet and black in a ring, the stones of the curb are pushed up out of it one after another, light climbs from the
    bottom; then the water comes up, stands over the hero's head, falls in on itself, and the stones sink. `back` lies behind him, `front` before him."""
    T0 = wa.OPEN_3; n = int((0.95 - T0) * FPS); w, h = 150, 204; cx, cy = 75, 188; rx, ry = 27.0, 7.5; back, front = fel.Sheet(w, h, n, FPS), fel.Sheet(w, h, n, FPS); X, Y = back.x - cx, back.y - cy; e = np.hypot(X / rx, Y / ry)
    q = np.random.default_rng(8); A = [(math.tau * (i + 0.5) / 15 + q.normal() * 0.05, q.uniform(10.5, 14.5), q.uniform(9.0, 14.5), 100 + i, q.uniform(0, 0.22)) for i in range(15)]; A = [a for i, a in enumerate(A) if i != 11]
    fb, ff = fel.Spray(w, h, n, 71), fel.Spray(w, h, n, 72); K = -T0 * FPS
    for f, share in ((fb, 1.0), (ff, 0.40)):
        q2 = f.q
        for i in range(int(330 * share)): t = q2.uniform(0, 11); x = q2.normal() * 8.5; v = q2.uniform(5.0, 17.5) * (1 - 0.026 * min(25, abs(x))) * (1 - 0.04 * t); f.add(K - 0.8 + t, cx + x, cy + q2.normal() * 2, x * 0.03 + q2.normal() * 0.5, -v, q2.uniform(1.2, 4.2), q2.uniform(10, 22))
        for i in range(int(46 * share)): a = math.radians(q2.uniform(-160, -20)); v = q2.uniform(3, 9); f.add(K + q2.uniform(0, 3), cx + q2.normal() * 14, cy - 3, v * math.cos(a), v * math.sin(a), q2.uniform(0.8, 2.2), q2.uniform(8, 16))
        for i in range(int(50 * share)): t = q2.uniform(8, K); a = q2.uniform(0, math.tau); f.add(t, cx + rx * 0.7 * math.cos(a), cy + ry * 0.5 * math.sin(a), 0.0, -q2.uniform(0.2, 1.7) * (0.3 + t / K), q2.uniform(0.6, 1.6), q2.uniform(4, 9))
    Fb, Ff = (f.film(0.50, 0.965, 0.7, 1.9, floor=cy + 2) for f in (fb, ff))
    for k in range(n):
        t = T0 + k / FPS; op = min(1, max(0, (t - T0) / 0.3)); op = op * op * (3 - 2 * op); sink = min(1, max(0, (t - 0.55) / 0.36)); grow = op * (1 - sink ** 2); light = min(1.0, max(0, (t + 0.62) / 0.6)) * (1 - min(1, max(0, (t - 0.3) / 0.3)))
        N = fel.noise(back.x * 0.2 + 5, back.y * 0.5 + 5); r = grow * (1 + 0.16 * (N - 0.5)); on = e < r; back.put(k, on, (8, 12, 10))
        wall = on & (e > r * 0.62) & (Y < 0); back.put(k, wall, ROCK[0]); back.put(k, wall & (N > 0.45), ROCK[1])
        if light > 0:
            lv = r * (0.25 + 0.68 * light); sw = np.sin(e * 9 - t * 16 + 4 * N); m = e < lv; back.put(k, m, fel.DEEP); back.put(k, m & (e < lv * 0.86), fel.DARK); back.put(k, m & (e < lv * 0.8) & (sw > 0.35 - 0.6 * light), fel.MID); back.put(k, m & (e < lv * 0.7) & (sw > 0.9 - 0.7 * light), fel.LIGHT); back.put(k, m & (e < lv * 0.45 * light) & (sw > 1.1 - 0.9 * light), fel.HOT)
        for a, ww, hh, sd, late in sorted(A, key=lambda q: math.sin(q[0])):
            u = min(1, max(0, (t - T0 - 0.10 - late) / 0.17)); u = 1 + 2.0 * (u - 1) ** 3 + 1.0 * (u - 1) ** 2 if u > 0 else 0; u *= 1 - sink
            if u <= 0.04: continue
            far = math.sin(a) < 0; shake = 0.6 * math.sin(t * 60 + sd) * light * (t < 0.1); stone(back if far else front, k, cx + rx * 1.04 * math.cos(a) + shake, cy + ry * 1.04 * math.sin(a) + 2.0, ww * (0.62 + 0.38 * abs(math.sin(a))), hh * (0.85 if far else 0.62), sd, min(1.0, u), 1 if far else 0, light * (0.6 if not far else 1.0))
        back.heat(k, vein(back, Fb[k], k), (0.16, 0.55, 1.5, 3.0, 5.4))
        if k < 14:                                                             # the dust the stones push up
            for j in range(10): a = q.uniform(0, math.tau); (front if math.sin(a) > 0 else back).dot(k, cx + (rx + q.uniform(0, 7)) * math.cos(a), cy + ry * 1.1 * math.sin(a) - q.uniform(0, 6) * k / 8, ROCK[int(q.integers(2, 5))])
    j0 = int(K) + 3; over = fel.Sheet(w, h, n - j0 - 8, FPS)                    # the water before him: only when it takes him
    for k in range(over.n): over.heat(k, vein(over, Ff[k + j0], k), (0.2, 0.6, 1.4, 2.8, 5.0))
    fel.save(o, "well_over", over, (cx, cy)); fel.save(o, "well_back", back, (cx, cy)); fel.save(o, "well_front", front, (cx, cy))


if __name__ == "__main__": wind(sys.argv[2]); struck(sys.argv[2]); spill(sys.argv[2]); well(sys.argv[2])
