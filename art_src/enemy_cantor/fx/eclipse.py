"""Total Eclipse, 60 fps, one cell = one art px: python -I eclipse.py <out dir> [names]
  ecl_moon                 the dead moon that rises behind him, loses two pieces, falls silent and goes out (pivot = the ground under him; 3.05 s, t = 0 is 1.2 s before the first hit)
  ecl_shard_1, _2          a piece of it on its way (loops, turning)     ecl_burst (HIT)  ecl_break (PARRY)  ecl_pass_1, _2 (DODGE); pivot = hero_home, as in verse.py
  ecl_pour_back, ecl_pour  the shadow under the hero, the hole over him, the darkness that comes down (lands at 1.1 s); pivot = hero_home"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import FPS, Frame, Noise, ease, save  # noqa: E402

OUT = Path(sys.argv[1])
INK, DEEP, VIOLET, BRIGHT, PINK, WHITE = (10, 8, 16), (30, 15, 52), (62, 30, 100), (118, 68, 170), (196, 122, 196), (246, 238, 255)
ASH_D, ASH = (34, 30, 46), (62, 56, 80)
NO = Noise(41, 16, 16)
CHEST = 38.0
OFF = (0.85, 1.53)                                                          # when the pieces leave, on the moon's clock
# the pieces, from the moon's centre: jagged inside, round outside
R0 = 25.0
arc = lambda a0, a1, R=R0: [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 9)]
PIECE = {1: (arc(186, 236), [(-9, -13), (-13, -9), (-11, -5), (-17, -4)]), 2: (arc(136, 180), [(-17, 1), (-12, 4), (-15, 8), (-10, 11)])}


def poly(f, pts, col=None):
    m = np.zeros(f.x.shape, bool); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 != y1: m ^= ((f.y >= min(y0, y1)) & (f.y < max(y0, y1))) & (f.x < x0 + (f.y - y0) * (x1 - x0) / (y1 - y0))
    if col: f.put(m, col)
    return m


def chunk(f, n, x, y, turn, s=1.0, col=True):
    """A piece turning round its own middle: black, two facets, the moon's white rim on its round side."""
    out, inn = PIECE[n]; pts = out + inn; mx, my = np.mean(pts, axis=0); c, q = math.cos(math.radians(turn)) * s, math.sin(math.radians(turn)) * s
    at = lambda p: (x + (p[0] - mx) * c - (p[1] - my) * q, y + (p[0] - mx) * q + (p[1] - my) * c); P = [at(p) for p in pts]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): f.line(x0, y0, x1, y1, 2.2, 2.2, VIOLET)
    poly(f, P, INK); m = at((mx + 1, my)); poly(f, [P[-1], P[-2], m], VIOLET); poly(f, [P[-3], P[-4], m], DEEP)
    for (x0, y0), (x1, y1) in zip(P[:8], P[1:9]): f.line(x0, y0, x1, y1, 1.8, 1.8, WHITE)


def moon():
    W, H, cx, gy = 84, 108, 40.0, 100.0; D = 3.05; fr = []; r = np.random.default_rng(12); cy1 = gy - 57
    bits = [(n, r.uniform(-14, 0), r.uniform(-10, 10), r.uniform(-60, 10), r.uniform(-50, 20), r.uniform(1.0, 2.4), int(r.integers(0, 3))) for n in (0, 1) for _ in range(14)]
    for k in range(int(D * FPS)):
        f, t = Frame(W, H), k / FPS; up = ease(t / 0.75, 2.0); cy = cy1 + 34 * (1 - up); R = R0 * (0.3 + 0.7 * up); hush = np.clip((t - 1.8) / 0.55, 0, 1); out = np.clip((t - 2.68) / 0.24, 0, 1); kick = max([0.0] + [1 - (t - o) / 0.12 for o in OFF if 0 <= t - o < 0.12]); dx, dy = f.x - cx - 1.5 * kick, f.y - cy; sy = max(0.04, 1 - out ** 1.6)
        rad = np.hypot(dx * (1 + 0.2 * out), dy / sy); ang = np.arctan2(dy, dx); live = 1 - hush
        for i in range(17):                                                 # the crown: long and short thorns, breathing; it lies down in the silence
            a = i * 2 * math.pi / 17 + 0.05 * math.sin(t * 3 + i); L = R + (2.5 + (7.5, 3.0, 5.5)[i % 3] * up * (1 + 0.28 * math.sin(k // 5 * 1.1 + i * 2.4)) * (1 + 0.5 * kick)) * live; d = (ang - a + math.pi) % (2 * math.pi) - math.pi; al = rad * np.cos(d); w = np.abs(rad * np.sin(d)); m = (al > 0) & (al < L) & (w < 3.0 * (1 - al / L) * 2.2 + 0.4)
            if live > 0.02 and out == 0: f.put(m, DEEP if i % 2 else VIOLET)
        gone = np.zeros(rad.shape, bool)
        for n, o in enumerate(OFF, 1):
            if t >= o: gone |= poly(f, [(cx + x * 1.12 - (0), cy + y * 1.12) if i < 9 else (cx + x, cy + y) for i, (x, y) in enumerate(PIECE[n][0] + PIECE[n][1])])
        f.a[gone & (rad < R + 1)] = 0; body = ~gone; dark = NO.at(ang * 2.5 + 20, np.full(rad.shape, 3.0)) < hush * 1.15 - 0.1   # the light of the rim goes out piece by piece
        f.put(body & (rad <= R + 1.8), VIOLET); f.put(body & (rad <= R + 0.7), np.where(dark[..., None], VIOLET, WHITE) if False else WHITE); f.put(body & dark & (rad <= R + 0.7), VIOLET if hush < 1 else DEEP); f.put(body & (rad <= R - 1.3), INK)
        if out == 0:
            n = NO.at(dx * 0.16 + 5, dy * 0.16 + 9); f.put(body & (rad <= R - 3.5) & (n > 0.62), DEEP)                                            # old seas on its black face
            for q, o in enumerate(OFF, 1):                                  # the crack runs before the piece goes, and glows a moment in the wound
                u = (t - o + 0.16) / 0.16; pts = [(cx + x, cy + y) for x, y in [PIECE[q][0][-1 if q == 1 else 0]] + (PIECE[q][1] if q == 1 else PIECE[q][1][::-1]) + [PIECE[q][0][0 if q == 1 else -1]]]
                if u > 0 and t < o + 0.22:
                    for (x0, y0), (x1, y1) in list(zip(pts, pts[1:]))[: max(1, int(5 * u + 0.99))]: f.line(x0, y0, x1, y1, 1.6, 1.4, WHITE if k % 4 < 2 or u < 1 else PINK)
                elif t >= o + 0.22:
                    for (x0, y0), (x1, y1) in zip(pts[1:-1], pts[2:-1]): f.line(x0, y0, x1, y1, 1.0, 1.0, BRIGHT if hush < 0.6 else VIOLET)
        elif out < 1: f.line(cx - R * (1 - out * 0.5), cy, cx + R * (1 - out * 0.5), cy, 1.0 + 2 * (1 - out), 1.0 + 2 * (1 - out), WHITE)       # it shuts like an eye
        if t > 2.9: f = Frame(W, H); z = 1 - (t - 2.9) / 0.15; f.line(cx - 12 * z, cy, cx + 12 * z, cy, 1.4 * z, 1.4 * z, WHITE)
        for n, x, y, vx, vy, z, c in bits:
            q = t - OFF[n]
            if 0 < q < 0.38: X, Y = cx - 14 + x * 0.5 + vx * q, cy + (-9 if n == 0 else 7) + y * 0.7 + vy * q + 150 * q * q; z2 = z * (1 - q / 0.5); f.put((np.abs(f.x - X) < z2 * 0.6) & (np.abs(f.y - Y) < z2 * 0.6), (INK, BRIGHT, WHITE)[c])
        if t < 0.75: f.put((f.y > gy - 1 - 0) , (0, 0, 0), 0); f.a[f.y > gy + 1] = 0
        fr.append(f)
    save(OUT, "ecl_moon", fr, FPS, (cx, gy))


def tail(f, x, y, t, L, seed, flat=1.0):
    X, Y = f.x - x, f.y - y; u = X - 2; k = np.clip(1 - (Y / 8.0) ** 2, 0, 1); n = NO.at(np.floor(Y) * 0.6 + seed, u * 0.06 - t * 8 + 40); w = u / np.maximum(L * (0.4 + n) * k, 0.1); m = (u > 0) & (w < 1) & (k > 0.05)
    f.put(m & (n > 0.26 + 0.3 * w), DEEP); f.put(m & (n > 0.42 + 0.35 * w), VIOLET); f.put(m & (n > 0.6 + 0.3 * w), BRIGHT)


def shard(n):
    fr = []
    for k in range(24): f = Frame(72, 44); T = k / 24; tail(f, 20, 22, T * 2, 34, n * 5); chunk(f, n, 20, 22, (-360 if n == 1 else 360) * T, 0.95); fr.append(f)
    save(OUT, "ecl_shard_%d" % n, fr, FPS, (20, 22), True)


def passing(n):
    fr = []
    for k in range(20):
        f, t = Frame(150, 70), k / FPS; x, y = 112 - 330 * t, 32 + 40 * t; e = max(0.0, (t - 0.16) / 0.16); tail(f, x, y, t, 34 * (1 - e), n * 5); chunk(f, n, x, y, (-900 if n == 1 else 900) * t, 0.95); f.a[NO.at(f.x * 0.45, f.y * 0.45) < e] = 0; fr.append(f)
    save(OUT, "ecl_pass_%d" % n, fr, FPS, (112, 32 + CHEST))


def splinters(name, a0, a1, star, count, seed, back):
    """The piece bursts: splinters over a0..a1 degrees, a hard small star."""
    r = np.random.default_rng(seed); cx, cy = 60.0, 42.0; fr = []; sp = [(r.uniform(a0, a1), r.uniform(80, 260), r.uniform(0.18, 0.42), r.uniform(1.6, 4.6), r.uniform(-20, 20), int(r.integers(0, 4))) for _ in range(count)]
    for k in range(27):
        f, t = Frame(120, 92), k / FPS
        for a, v, life, L, w, c in sp:
            if t > life: continue
            q = math.radians(a); d = 3 + v * t * (1 - 0.8 * t); x, y = cx + d * math.cos(q), cy + d * math.sin(q) + 130 * t * t; b = q + w * t; z = L * (1 - 0.7 * t / life); ex, ey = z * math.cos(b), z * math.sin(b)
            f.line(x - ex, y - ey, x + ex, y + ey, 3.4 * (1 - 0.5 * t / life), 1.2, INK if c < 3 else VIOLET); f.line(x - ex * 0.7, y - ey * 0.7, x + ex, y + ey, 1.1, 0.9, (WHITE, BRIGHT, VIOLET, PINK)[c])
        if k < 7:
            z = (0.8, 1.0, 0.95, 0.7, 0.45, 0.25, 0.12)[k]
            for w, col, m in ((5.4, VIOLET, 1.0), (3.2, BRIGHT, 0.86), (1.6, WHITE, 0.72)):
                for i, a in enumerate(star): L = (24 if i % 2 == 0 else 13) * z * m; q = math.radians(a); f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), w * z, 0.3, col)
        fr.append(f)
    save(OUT, name, fr, FPS, (cx + back, cy + CHEST))


PW, PH, PX, PY, LAND, PD, TOP = 104, 104, 52.0, 94.0, 1.1, 1.95, 76.0
HOLE, OPEN, END = PY - TOP, 0.62, 1.5


def pour_back():
    fr = []
    for k in range(int(PD * FPS)):
        f, t = Frame(PW, PH), k / FPS; u = ease(t / 0.9, 1.6); shut = np.clip((t - 1.55) / 0.36, 0, 1); w, h = 6 + 22 * u + 8 * ease((t - LAND) / 0.12), 1.6 + 3 * u + 1.6 * ease((t - LAND) / 0.12); q = ((f.x - PX) / w) ** 2 + ((f.y - PY) / h) ** 2; n = NO.at(f.x * 0.6, f.y * 0.8); e = NO.at(np.arctan2(f.y - PY, f.x - PX) * 2.5 + 9, np.full(f.x.shape, t * 3)); lim = 0.75 + 0.5 * e
        m = (q <= lim) & (n > shut * 1.2 - 0.1); f.put(m, DEEP); f.put(m & (q <= lim * 0.72), INK); f.put(m & (q > lim * 0.9) & (e > 0.52), BRIGHT)
        if t > LAND: crown(f, t - LAND, -1.5, 0.75, 3)
        fr.append(f)
    save(OUT, "ecl_pour_back", fr, FPS, (PX, PY))


def crown(f, q, dy, s, seed):
    """The darkness thrown up where it lands: two waves running out along the stones, torn, white on their crests."""
    d = 12 + 34 * ease(q / 0.42, 1.8); die = np.clip((q - 0.22) / 0.4, 0, 1); ax = np.abs(f.x - PX); n = NO.at(np.floor(f.x) * 0.42 + seed, np.full(f.x.shape, q * 5 + seed)); saw = lambda p, o: 1 - np.abs(((f.x * p + o + 0.12 * np.sin(f.x)) % 1) * 2 - 1); tooth = np.maximum(saw(0.17, seed * 0.3) ** 1.3, 0.75 * saw(0.29, seed * 0.7) ** 1.5); h = s * (30 * ease(q / 0.09) * (1 - die) * np.exp(-((ax - d) / 8.0) ** 2) * (0.12 + 1.0 * tooth) * (0.55 + 0.7 * n) + 6 * (1 - die) * (ax < d) * n)
    y = PY + dy - f.y; m = (y >= -1.5) & (y < h) & (h > 1.0); f.put(m, INK); f.put(m & (y > h - 5.5), DEEP); f.put(m & (y > h - 3.4), VIOLET); f.put(m & (y > h - 1.7), np.array(WHITE) if False else (WHITE if q < 0.2 else BRIGHT))


def pour():
    r = np.random.default_rng(6); fr = []; drops = [(r.uniform(-1, 1), r.uniform(50, 150), r.uniform(0, 0.25), r.uniform(0.9, 2.2), int(r.integers(0, 3))) for _ in range(26)]
    for k in range(int(PD * FPS)):
        f, t = Frame(PW, PH), k / FPS; X = f.x - PX; op = ease((t - OPEN) / 0.16) * (1 - np.clip((t - 1.55) / 0.14, 0, 1)); g = 0.88
        if t > g:                                                           # the stream: falls from the hole, lands, and lets go of it at the end
            tip = HOLE + (PY - HOLE) * min(1.0, (t - g) / (LAND - g)) ** 1.8; cut = HOLE + (PY + 4 - HOLE) * np.clip((t - END) / 0.22, 0, 1) ** 1.7; edge = NO.at(np.sign(X) * 4 + 9, f.y * 0.11 - t * 9 + 60); wd = (8.2 + 4.2 * edge) * (1 if t < END else 1 - 0.5 * np.clip((t - END) / 0.22, 0, 1)); near = np.clip((tip - f.y) / 16, 0, 1) if t < LAND else 1.0; top = np.clip((f.y - cut) / 14, 0, 1) if t >= END else 1.0; wd = wd * np.sqrt(near) * np.sqrt(top)
            m = (f.y >= max(HOLE, cut)) & (f.y <= tip) & (np.abs(X) < wd); v = NO.at(np.floor(X) * 0.75 + 30, f.y * 0.045 - t * 7 + 50); f.put(m, INK); f.put(m & (v > 0.52), DEEP); f.put(m & (v > 0.68), VIOLET); f.put(m & (np.abs(X) > wd - 2.3), VIOLET); f.put(m & (np.abs(X) > wd - 1.2), WHITE if False else BRIGHT); f.put(m & (v > 0.79), WHITE)
            f.put(m & (np.abs(X) > wd - 1.2) & (edge > 0.56), WHITE)
        if op > 0.02:                                                       # the hole: the moon lying on its side
            a = 17 * op; b = 4.6 * op; q = (X / (a + 1.6)) ** 2 + ((f.y - HOLE) / (b + 1.6)) ** 2
            for i in range(11): z = (i - 5) / 5; L = (4 + 3 * ((i * 7) % 3)) * op * (1 + 0.3 * math.sin(k // 4 + i * 2)); x0 = PX + a * z * 0.96; y0 = HOLE - b * math.sqrt(max(0, 1 - z * z)); f.line(x0, y0 + 1, x0 + 5 * z, y0 - L, 2.6, 0.5, DEEP if i % 2 else VIOLET)
            back = f.y <= HOLE; keep = (t <= g) | back | (np.abs(X) > 11); f.put((q <= 1) & keep, VIOLET); f.put(((X / (a + 0.6)) ** 2 + ((f.y - HOLE) / (b + 0.6)) ** 2 <= 1) & keep, WHITE); f.put(((X / max(a - 1.2, 0.1)) ** 2 + ((f.y - HOLE) / max(b - 1.1, 0.1)) ** 2 <= 1) & keep, INK)
        if t >= LAND:
            q = t - LAND; crown(f, q, 4.0, 1.0, 11)
            for s, v, t0, z, c in drops:
                u = q - t0
                if 0 < u < 0.4: x, y = PX + s * (10 + 95 * u), PY - v * u + 300 * u * u; f.put((np.abs(f.x - x) < z * 0.55) & (np.abs(f.y - y) < z * 0.8) & (y < PY + 5), (INK, VIOLET, WHITE)[c])
        fr.append(f)
    save(OUT, "ecl_pour", fr, FPS, (PX, PY))


ALL = {"ecl_moon": moon, "ecl_shard_1": lambda: shard(1), "ecl_shard_2": lambda: shard(2), "ecl_pass_1": lambda: passing(1), "ecl_pass_2": lambda: passing(2), "ecl_burst": lambda: splinters("ecl_burst", 110, 250, (170, 215, 260, 305, 350, 35, 80, 125), 26, 4, 0),
       "ecl_break": lambda: splinters("ecl_break", -75, 75, (0, 45, 90, 135, 180, 225, 270, 315), 24, 9, -6), "ecl_pour_back": pour_back, "ecl_pour": pour}
for n in sys.argv[2:] or ALL: ALL[n]()
