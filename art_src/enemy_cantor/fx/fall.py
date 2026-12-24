"""Fallen Moon, 60 fps, one cell = one art px: python -I fall.py <out dir>   (both: pivot = hero_home, 1.75 s, the moon lands at 1.0 s)
  fall_back    behind the hero: its shadow on the stones closing in, then the black splinters that stand up behind him
  fall_front   the dead moon opening over him, its lower half breaking off, falling and bursting on the ground; the splinters in front, stones, dust"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import FPS, Frame, Noise, ease, save  # noqa: E402

OUT = Path(sys.argv[1])
INK, DEEP, VIOLET, BRIGHT, PINK, WHITE = (10, 8, 16), (30, 15, 52), (62, 30, 100), (118, 68, 170), (196, 122, 196), (246, 238, 255)
ASH_D, ASH, ASH_L = (34, 30, 46), (62, 56, 80), (104, 96, 124)
W, H, CX, GY, HIGH, D, LAND, SNAP = 100, 116, 50.0, 103.0, 76.0, 1.75, 1.0, 0.72
NO = Noise(29, 16, 16)
R0 = 14.0
JAG = [(-17, -1), (-11, 3), (-7, -2), (-2, 4), (3, -1), (7, 3), (12, -3), (17, 0)]            # where the moon breaks


def poly(f, pts, col):
    m = np.zeros(f.x.shape, bool); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 == y1: continue
        m ^= ((f.y >= min(y0, y1)) & (f.y < max(y0, y1))) & (f.x < x0 + (f.y - y0) * (x1 - x0) / (y1 - y0))
    f.put(m, col); return m


def spike(f, x, y, h, w, lean, hide=0.0):
    """A splinter of black moon standing in the stones: two facets, a white edge."""
    if h < 2: return
    tip = (x + lean, y - h); l, r, mid = (x - w, y), (x + w, y + 0.5), (x + lean * 0.35 - w * 0.15, y - h * 0.3)
    keep = f.a.copy(); poly(f, [(l[0] - 1, l[1] + 1), (tip[0], tip[1] - 1.5), (r[0] + 1, r[1] + 1)], INK); poly(f, [l, tip, mid, (x, y)], VIOLET); poly(f, [(x, y), mid, tip, r], DEEP)
    f.line(l[0] + 0.4, l[1], tip[0], tip[1] + 0.5, 1.5, 1.0, WHITE); f.line(mid[0], mid[1], x, y, 1.0, 1.0, BRIGHT)
    if hide > 0: gone = NO.at(f.x * 0.6, f.y * 0.6) < hide; f.a[gone] = keep[gone]


def half(f, x, y, turn=0.0):
    """The falling lower half: jagged above, round and lit below, cut in facets."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); at = lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c); jag = [(a * R0 / 17, b) for a, b in JAG]
    arc = lambda R, a0=0, a1=180: [(R * math.cos(math.radians(a)), R * 1.12 * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 12)]
    poly(f, [at(p) for p in jag + arc(R0 + 1.6)], VIOLET); poly(f, [at(p) for p in jag + arc(R0 + 0.6)], WHITE); poly(f, [at(p) for p in jag + arc(R0 - 1.4)], INK)
    for a, b, d, col in (((-13, 2), (-3, 5), (-6, 12), DEEP), ((-3, 5), (5, 3), (1, 14), VIOLET), ((5, 3), (13, 1), (8, 10), DEEP)): poly(f, [at(a), at(b), at(d)], col)
    for a, b in (((-3, 5), (1, 14)), ((5, 3), (1, 14))): f.line(*at(a), *at(b), 1.0, 1.0, BRIGHT)


def shadow(f, t):
    u = ease(t / 0.9); shut = max(0.0, (t - LAND - 0.35) / 0.4); w, h = 9 + 19 * u, 2 + 2.6 * u; q = ((f.x - CX) / w) ** 2 + ((f.y - GY) / h) ** 2; n = NO.at(f.x * 0.7, f.y * 0.9)
    if t < LAND: f.put((q <= 1) & ((np.floor(f.x) + np.floor(f.y)) % 2 == 0) | (q <= 0.62 * u), DEEP); f.put(q <= 0.36 * u, INK); f.put((np.abs(q - 1) < 0.16) & (NO.at(np.arctan2(f.y - GY, f.x - CX) * 2 + 8, np.full(f.x.shape, t * 6)) > 0.5), BRIGHT)
    else: f.put((q <= 1.15) & (n > shut * 1.2 - 0.1), INK); f.put((q <= 0.8) & (n > 0.5 + shut), DEEP)


BACK = [(-22, 17, 3.4, -8), (-12, 25, 4.0, -5), (0, 31, 4.6, 1), (12, 24, 4.0, 6), (23, 15, 3.2, 9)]
FRONT = [(-17, 11, 3.0, -7), (-7, 8, 2.6, -2), (9, 9, 2.8, 4), (18, 12, 3.0, 7)]


def spikes(f, t, rows, dy):
    for i, (x, h, w, lean) in enumerate(rows):
        u = ease((t - LAND - 0.012 * abs(x) * 0.12) / 0.07); e = max(0.0, (t - LAND - 0.3 - 0.02 * i) / 0.32)
        if u > 0 and e < 1: spike(f, CX + x, GY + dy, h * u * (1 + 0.06 * math.sin(t * 60 + i) * (t < LAND + 0.2)), w, lean * u, e)


def back():
    fr = []
    for k in range(int(D * FPS)): f, t = Frame(W, H), k / FPS; shadow(f, t); spikes(f, t, BACK, 0.5); fr.append(f)
    save(OUT, "fall_back", fr, FPS, (CX, GY))


def front():
    r = np.random.default_rng(31); fr = []; my = GY - HIGH
    crumbs = [(r.uniform(-14, 14), r.uniform(-12, 2), r.uniform(-20, 20), r.uniform(0, 0.16), r.uniform(1.0, 2.6), int(r.integers(0, 3))) for _ in range(22)]
    fly = [(r.uniform(-165, -15), r.uniform(60, 190), r.uniform(1.2, 3.2), r.uniform(0, 6), int(r.integers(0, 4))) for _ in range(26)]
    puff = [(sg, r.uniform(8, 42), r.uniform(2.5, 5.5), r.uniform(0, 0.1), r.uniform(2, 9)) for sg in (-1, 1) for _ in range(9)]; hole = r.uniform(0, 1, (H, W))
    for k in range(int(D * FPS)):
        f, t = Frame(W, H), k / FPS; dx, dy = f.x - CX, f.y - my; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
        if t < LAND:
            open_ = ease(t / 0.3); jit = (k // 2 % 2) * (1 if 0.52 < t < SNAP else 0); gone = max(0.0, (t - SNAP) / 0.24); R = R0 * (0.35 + 0.65 * open_); sx = max(0.08, open_)
            if gone < 1:                                                    # the moon tears open like an eye, then hangs there; when the half is off, the rest crumbles upwards
                ex = np.hypot((dx - jit) / sx, dy); keep = (NO.at(f.x * 0.5, f.y * 0.5 + t) > gone * 1.1 - 0.05); up = np.interp(dx, [a * R0 / 17 for a, _ in JAG], [b for _, b in JAG]); top = np.ones(ex.shape, bool) if t < SNAP else dy < up
                for i in range(9):
                    a = -2.9 + i * 0.7 + 0.12 * math.sin(t * 9 + i); L = R + (3.5 + 3.5 * ((i * 5) % 3) / 2) * open_ * (1 + 0.3 * math.sin(k // 4 * 1.3 + i * 2)); d = (ang - a + math.pi) % (2 * math.pi) - math.pi; al = rad * np.cos(d); f.put(top & keep & (al > 0) & (al < L) & (np.abs(rad * np.sin(d)) < 2.6 * (1 - al / L) + 0.9), VIOLET if i % 2 else DEEP)
                f.put(top & keep & (ex <= R + 1.6), VIOLET); f.put(top & keep & (ex <= R + 0.5), WHITE); f.put(top & keep & (ex <= R - 1.4), INK)
                if t > 0.5:                                                 # the cracks run over it
                    u = ease((t - 0.5) / 0.18); pts = [(CX + a * R0 / 17 + jit, my + b) for a, b in JAG]
                    for (x0, y0), (x1, y1) in list(zip(pts, pts[1:]))[: max(1, int(7 * u))]:
                        if t < SNAP: f.line(x0, y0, x1, y1, 1.6, 1.4, WHITE if k % 4 < 2 else PINK)
                    if u >= 1 and t < SNAP: f.line(CX - 2, my + 4, CX + 1, my + 14, 1.2, 1.0, BRIGHT); f.line(CX + 7, my + 3, CX + 4, my + 12, 1.2, 1.0, BRIGHT)
            if t >= SNAP:                                                   # it comes down, faster and faster
                u = (t - SNAP) / (LAND - SNAP); y = my + (HIGH - 11) * u ** 2.1; v = u ** 1.1
                for i in range(-14, 15, 2):
                    n = float(NO.at(np.array([i * 0.45 + 9.0]), np.array([t * 9]))[0]); L = 52 * v * n * (1 - (i / 17) ** 2)
                    if L > 2: f.line(CX + i, y - 1, CX + i * 0.75, y - 1 - L, 2.4, 0.5, (DEEP, VIOLET, DEEP, BRIGHT)[(i + 14) // 2 % 4])
                half(f, CX, y, 5 * math.sin(u * 4) * (1 - u))
            for x0, y0, vx, t0, z, c in crumbs:
                q = t - SNAP - t0
                if 0 < q < 0.3: X, Y = CX + x0 + vx * q, my + y0 + 260 * q * q; f.put((np.abs(f.x - X) < z * 0.6) & (np.abs(f.y - Y) < z * 0.6), (INK, VIOLET, BRIGHT)[c])
        else:
            q = t - LAND; spikes(f, t, FRONT, 4.0)
            for sg, d, R, t0, rise in puff:
                u = (q - t0) / 0.55
                if not 0 < u < 1: continue
                for col, g, up in ((ASH_D, 0, 0), (ASH, -1.2, 0.9), (ASH_L, -2.8, 1.8)):
                    z = R * (0.4 + 0.6 * min(1.0, u * 4)) + g
                    if z > 0.5: x, y = CX + sg * (14 + d * ease(u)), GY + 5 - z * 0.5 - rise * u - up; f.put(((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= z * z) & (hole > u * 1.3 - 0.35), col)
            for a, v, z, w, c in fly:
                x, y = CX + v * math.cos(math.radians(a)) * q, GY - 4 + v * math.sin(math.radians(a)) * q + 330 * q * q
                if y > GY + 5 or q > 0.6: continue
                b = w + 14 * q; ex, ey = z * math.cos(b), z * math.sin(b); f.line(x - ex, y - ey, x + ex, y + ey, 2.8, 1.8, INK); f.line(x - ex, y - ey, x + ex, y + ey, 1.2, 0.9, (VIOLET, BRIGHT, WHITE, DEEP)[c])
            if q < 0.17:                                                    # the blow: a low hard star, a column that is gone at once
                z = (1.0, 1.0, 0.92, 0.8, 0.66, 0.52, 0.4, 0.28, 0.18, 0.1, 0.05)[min(10, int(q * FPS))]
                for w, col, m in ((7, VIOLET, 1.0), (4.4, BRIGHT, 0.86), (2.4, WHITE, 0.72)):
                    for a, L in ((180, 44), (0, 44), (-90, 62), (-128, 30), (-52, 30), (-152, 26), (-28, 26)): e = math.radians(a); f.line(CX, GY - 3, CX + L * m * (0.55 + 0.45 * z) * math.cos(e), GY - 3 + L * m * (0.55 + 0.45 * z) * math.sin(e), w * z, 0.4, col)
        f.put(f.y > GY + 7, (0, 0, 0), 0); fr.append(f)
    save(OUT, "fall_front", fr, FPS, (CX, GY))


{"fall_back": back, "fall_front": front}[sys.argv[2]]() if len(sys.argv) > 2 else (back(), front())
