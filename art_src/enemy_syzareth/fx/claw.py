"""His hand, large: a palm and five fingers of three bones with knuckles and long talons, in the colours of his own hide (his picture's hand is 16 pixels wide: grown, it is only a lump).
hand(f, wrist, turn, size, spread, curl, pal, veins, mirror, t): turn 0 = the fingers hang down, + turns them to the left; spread 1 = wide open; curl 0 = straight, 1 = a fist's bend."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from giant import rot  # noqa: E402
from umbra import noise  # noqa: E402

GOLD = ((38, 14, 8), (84, 32, 13), (138, 60, 21), (194, 101, 36), (238, 156, 56), (255, 214, 112)); GOLD_V = ((236, 128, 30), (255, 222, 120))
IRON = ((12, 11, 19), (28, 27, 40), (50, 49, 66), (82, 82, 103), (122, 125, 150), (178, 183, 210)); IRON_V = ((172, 40, 22), (255, 112, 44))
LIGHT = np.array([-0.52, -0.85])


def bone(f, a, b, w0, w1, pal, veins, seed, lift=0.0) -> None:
    """One bone under hide, round, lit from the upper left; w: half widths at both ends."""
    a, b = np.asarray(a, float), np.asarray(b, float); m = max(w0, w1) + 2; H, W = f.x.shape; x0, x1 = max(0, int(min(a[0], b[0]) - m)), min(W, int(max(a[0], b[0]) + m) + 1); y0, y1 = max(0, int(min(a[1], b[1]) - m)), min(H, int(max(a[1], b[1]) + m) + 1)
    if x0 >= x1 or y0 >= y1: return
    X, Y = f.x[y0:y1, x0:x1], f.y[y0:y1, x0:x1]; d = b - a; L = float(np.hypot(*d)) + 1e-6; d = d / L; n = np.array([-d[1], d[0]]); u = np.clip((X - a[0]) * d[0] + (Y - a[1]) * d[1], 0, L); ex, ey = X - a[0] - u * d[0], Y - a[1] - u * d[1]; w = w0 + (w1 - w0) * u / L; r = np.hypot(ex, ey) / w; on = r < 1
    v = (ex * n[0] + ey * n[1]) / w; c = np.sqrt(np.clip(1 - r * r, 0, 1)); lit = (ex * LIGHT[0] + ey * LIGHT[1]) / w * 0.95 + 0.30 * c + lift - 0.20; q1 = noise(u * 0.22 + seed * 7, v * 1.7 + seed); q2 = noise(u * 0.55 + seed, v * 3.0 + 9); z = lit + 0.42 * (q1 - 0.5) + 0.26 * (q2 - 0.5); g = f.a[y0:y1, x0:x1]
    def put(k, col): g[k & on] = (*col, 255)
    put(on, pal[1])
    for lo, i in ((0.02, 2), (0.34, 3), (0.66, 4), (0.95, 5)): put(z > lo, pal[i])
    if min(w0, w1) > 2.4: rg = 1 - np.abs(2 * noise(u * 0.13 + seed * 3, v * 1.5 + u * 0.05 + seed * 5) - 1); put((rg > 0.90) & (r < 0.8), veins[0]); put((rg > 0.955) & (r < 0.72), veins[1])
    put((r > 1 - 1.15 / w) & (lit < 0.55), pal[0])


def talon(f, a, d, size, bend, pal) -> None:
    """A claw of black horn, bent, one bright edge."""
    P = [np.asarray(a, float)]; dr = np.asarray(d, float)
    for i in range(6): dr = rot(bend / 6) @ dr; P.append(P[-1] + dr * size / 6)
    for i in range(6): w = 5.0 * size / 14 * (1 - i / 6.0) ** 0.8; f.line(*P[i], *P[i + 1], w + 1.4, max(0.8, w * 0.82 + 1.2), pal[0])
    for i in range(6): w = 5.0 * size / 14 * (1 - i / 6.0) ** 0.8; f.line(*P[i], *P[i + 1], w, max(0.6, w * 0.8), pal[1])
    for i in range(6): w = 5.0 * size / 14 * (1 - i / 6.0) ** 0.8; o = LIGHT * w * 0.32; f.line(*(P[i] + o), *(P[i + 1] + o * 0.6), 1.2, 0.8, pal[4] if i > 1 else pal[3])
    f.line(*P[4], *P[6], 1.0, 0.7, pal[5])


def hand(f, wrist, turn, size, spread, curl, pal, veins, mirror=1, t=0.0) -> None:
    B = rot(turn) @ np.diag([mirror, 1.0]) * size; at = lambda x, y: np.asarray(wrist, float) + B @ np.array([x, y]); turned = lambda deg: B @ np.array([-math.sin(math.radians(deg)), math.cos(math.radians(deg))]) / size
    ROOTS = [(-10.5, 18.5, 21, (12, 9, 7), 3.7), (-3.8, 21.5, 7, (14, 10.5, 8), 4.2), (3.6, 21.5, -7, (14.5, 11, 8), 4.2), (10.2, 19, -20, (13, 10, 7.5), 4.0)]; T = (11.5, 7.0, -62, (11, 9.5), 4.6)      # fingers from the little one on, then the thumb
    def finger(x, y, sp, segs, w, i, thumb=False):
        k = 1 if x < 0 else -1; ang = sp * (0.30 + 0.75 * spread); p = at(x, y); step = -k * (26 if not thumb else 20) * curl; first = -k * (4 if not thumb else -4) * curl; ang += first; seq = []
        for j, L in enumerate(segs): e = p + turned(ang) * L * size; seq.append((p, e, w * (1 - 0.13 * j), w * (1 - 0.13 * (j + 1)))); p = e; ang += step * (0.8 + 0.35 * j)
        ang -= step * 0.4; talon(f, p - turned(ang) * 1.5 * size, turned(ang), 14.5 * size, -k * mirror * (14 + 26 * curl), pal)
        for j in range(len(seq) - 1, -1, -1): a, b, w0, w1 = seq[j]; bone(f, a, b, w0 * size * 0.86, w1 * size * 0.86, pal, veins, 3.1 * i + j, -0.05 * j)
        for j, (a, b, w0, w1) in enumerate(seq):      # the knuckle stands out
            if j: bone(f, a - turned(0) * 0.4, a + turned(0) * 0.4, w0 * size * 0.99, w0 * size * 0.97, pal, veins, i + j * 2.3, 0.08)
    finger(*T, 9, True)
    for i, r in enumerate(ROOTS): finger(*r, i)
    for i, (x, y, *_ ) in enumerate(ROOTS): bone(f, at(x * 0.42, 3), at(x, y - 1), 5.4 * size, 5.0 * size, pal, veins, 20 + i, 0.04)      # the back of the hand: the long bones to the knuckles
    bone(f, at(3.5, 2), at(10.5, 8), 5.2 * size, 5.0 * size, pal, veins, 27, 0.02)
    for i, (x, y, *_ ) in enumerate(ROOTS): bone(f, at(x, y - 1), at(x, y), 4.7 * size, 4.7 * size, pal, veins, 31 + i, 0.12)
