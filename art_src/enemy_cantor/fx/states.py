"""The Eclipse Cantor's state effects, 60 fps, one cell = one art px: python -I states.py <out dir>
  verse_hit   a blow on him: a violet star, white splinters and broken crescents of black moon thrown back (0.45 s)
  robe_dust   his knees, feet or staff come down: a low roll of dust (0.6 s)
  stun_moons  three small dead moons circling the helm, each lit on another side (1.6 s loop)
  moon_feast  the staff's moon opens, swells, draws ash and rags out of him, and shuts on itself (1.95 s; pivot = rig point "moon", he stands to the right of it)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import FPS, Frame, Noise, ease, save  # noqa: E402

OUT = Path(sys.argv[1])
INK, DEEP, VIOLET, BRIGHT, PINK, WHITE = (10, 8, 16), (30, 15, 52), (62, 30, 100), (118, 68, 170), (196, 122, 196), (246, 238, 255)
ASH_D, ASH, ASH_L = (34, 30, 46), (62, 56, 80), (104, 96, 124)


def crescent(f, x, y, r, a, thick=0.55, rim=WHITE, body=INK):
    """A black moon lit on one side only: disc, then the lit sickle that opens towards the angle a (deg)."""
    q = math.radians(a); d = np.hypot(f.x - x, f.y - y); cut = np.hypot(f.x - x + r * thick * math.cos(q), f.y - y + r * thick * math.sin(q))
    f.put(d <= r + 0.9, DEEP); f.put(d <= r, body); f.put((d <= r) & (cut > r), rim)


def verse_hit():
    r = np.random.default_rng(4); fr = []; cx, cy = 42.0, 40.0
    sp = [(r.uniform(-65, 45), r.uniform(80, 230), r.uniform(0.2, 0.44), r.uniform(1.6, 3.4)) for _ in range(12)]; bits = [(r.uniform(-55, 40), r.uniform(60, 140), r.uniform(1.8, 3.0), r.uniform(0, 360), r.uniform(-700, 700)) for _ in range(5)]
    for k in range(27):
        f, t = Frame(104, 84), k / FPS
        for a, v, z, a0, w in bits:
            if t > 0.38 and k % 2: continue
            q = math.radians(a); d = 4 + v * t * (1 - 0.7 * t); crescent(f, cx + d * math.cos(q), cy + d * math.sin(q) + 90 * t * t, z, a0 + w * t, 0.6)
        for a, v, life, L in sp:
            if t > life: continue
            q = math.radians(a); d = 5 + v * t * (1 - 0.8 * t); n = L * (1 - t / life) + 0.8; x, y = cx + d * math.cos(q), cy + d * math.sin(q); ex, ey = x + n * math.cos(q), y + n * math.sin(q)
            f.line(x - math.cos(q), y - math.sin(q), ex, ey, 2.4, 1.0, VIOLET); f.line(x, y, ex, ey, 1.1, 0.9, WHITE if t < life * 0.6 else PINK)
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.7, 0.5, 0.36, 0.24, 0.14][k]
            for w, c, z in ((5.0, VIOLET, 1.0), (3.0, BRIGHT, 0.86), (1.4, WHITE, 0.7)):
                for i, ang in enumerate((-20, 38, 97, 155, 214, 285)):
                    L, q = 18 * g * (1.0 if i % 2 else 0.66) * z, math.radians(ang); f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), w * g, 0.3, c)
        fr.append(f)
    save(OUT, "verse_hit", fr, FPS, (cx, cy))


def robe_dust():
    r = np.random.default_rng(6); puffs = [(sg, r.uniform(3, 30), r.uniform(1.8, 4.4), r.uniform(0, 0.12), r.uniform(2, 8)) for sg in (-1, 1) for _ in range(10)]; hole = r.uniform(0, 1, (30, 96)); fr = []
    for k in range(36):
        f, t = Frame(96, 30), k / FPS
        for col, grow, up in ((ASH_D, 0.0, 0.0), (ASH, -1.0, 0.8), (ASH_L, -2.2, 1.5)):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.46
                if not 0 < u < 1: continue
                q = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if q > 0.5: x, y = 48 + sg * (8 + d * ease(u)), 26 - q * 0.5 - rise * u - up; f.put(((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= q * q) & (hole > u * 1.3 - 0.35), col)
        f.put(f.y > 27, (0, 0, 0), 0); fr.append(f)
    save(OUT, "robe_dust", fr, FPS, (48, 26))


def stun_moons():
    fr, N = [], 96
    for k in range(N):
        f = Frame(52, 30); cx, cy = 26.0, 17.0
        st = sorted((math.sin(2 * math.pi * (k / N + i / 3)), i) for i in range(3))
        for dep, i in st:
            q = 2 * math.pi * (k / N + i / 3); x, y = cx + 11.5 * math.cos(q), cy + 3.2 * math.sin(q); z = 2.5 + 0.4 * dep; back = dep < -0.35
            crescent(f, round(x * 2) / 2, round(y * 2) / 2, z, (200, 90, -20)[i], (0.42, 0.42, 0.42)[i], BRIGHT if back else WHITE, INK)
        fr.append(f)
    save(OUT, "stun_moons", fr, FPS, (cx, cy), True)


def moon_feast():
    r = np.random.default_rng(12); W, cx, cy, D = 92, 34.0, 34.0, 1.95; fr = []; no = Noise(5, 14, 14)
    tips = [(-1.9, 9.5), (-0.95, 7.6), (-0.2, 7.2), (0.75, 7.4), (2.3, 7.5), (3.1, 9.0), (-2.75, 8.2), (1.45, 5.6)]
    rag = [(r.uniform(16, 42), r.uniform(-2, 46), r.uniform(0.5, 1.28), r.uniform(0.3, 0.46), r.uniform(-13, 13), r.uniform(0.9, 2.2), int(r.integers(0, 4))) for _ in range(92)]
    for k in range(int(D * FPS)):
        f, t = Frame(W, W), k / FPS; T = k // 3 * 3 / FPS
        shut = max(0.0, min(1.0, (t - 1.46) / 0.26)); grow = 1 + 0.95 * ease((t - 0.08) / 0.42) + 0.06 * math.sin(t * 22) * (t > 0.4); R = 4.7 * grow * (1 - shut ** 2.2); dx, dy = f.x - cx, f.y - cy; rad = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
        for x0, y0, t0, life, side, z, c in rag:                                 # ash and rags on their way in: slow off him, then fast and thin
            u = (t - t0) / life
            if not 0 < u < 1: continue
            def at(v): e = v ** 2.0; m = side * math.sin(math.pi * v) * 0.8; return cx + x0 * (1 - e) - y0 / 50 * m, cy + y0 * (1 - e) + x0 / 50 * m
            (xa, ya), (xb, yb) = at(u), at(max(0.0, u - 0.05 - 0.14 * u)); f.line(xb, yb, xa, ya, 0.7, z * (1 - 0.4 * u) + 0.7, (INK, DEEP, VIOLET, BRIGHT)[c])
            if c == 3 and u > 0.5: f.put((np.abs(f.x - xa) < 0.7) & (np.abs(f.y - ya) < 0.7), WHITE)
        if R > 0.8:
            far = 1 + 0.9 * ease((t - 0.05) / 0.35) * (1 - shut)
            for w, c, z in ((2.4, DEEP, 1.0), (1.5, VIOLET, 0.8), (0.8, BRIGHT, 0.62)):
                for i, (a, L) in enumerate(tips):
                    q = a + 0.16 * math.sin(T * 5 + i * 2.1); L2 = (R + (L - 4.0) * far * (1 + 0.3 * math.sin(T * 11 + i * 1.7))) * z; d = (ang - q + math.pi) % (2 * math.pi) - math.pi; al = rad * np.cos(d); f.put((al > 0) & (al < L2) & (np.abs(rad * np.sin(d)) < w * grow * (1 - al / max(L2, 0.1)) + 0.3), c)
            wob = (no.at(np.cos(ang) * 2 + 5, np.sin(ang) * 2 + 5 + T * 4) - 0.5) * 2.2
            f.put(rad <= R + 1.8 + wob, VIOLET); f.put(rad <= R + 0.9 + wob * 0.5, BRIGHT); f.put(rad <= R + 0.2, WHITE); f.put(rad <= R - 1.1 - 0.25 * (grow - 1), INK)
            gap = np.abs((ang - T * 6 + math.pi) % (2 * math.pi) - math.pi) < 0.3; f.put(gap & (rad <= R + 0.2) & (rad > R - 1.3), PINK)
        g = t - 1.70                                                            # shut: a thin cross of light, a few black splinters, nothing
        if 0 <= g < 0.12:
            z = 1 - g / 0.12
            for L, a in ((17, 0), (13, 90)):
                for s in (0, 180): q = math.radians(a + s); f.line(cx, cy, cx + L * z * math.cos(q), cy + L * z * math.sin(q), 2.6 * z, 0.3, BRIGHT); f.line(cx, cy, cx + L * z * 0.8 * math.cos(q), cy + L * z * 0.8 * math.sin(q), 1.4 * z, 0.3, WHITE)
        if 0 <= g < 0.24:
            for i in range(7): q = i * 0.9 + 0.4; d = 4 + 60 * g * (1 - g); x, y = cx + d * math.cos(q), cy + d * math.sin(q) + 50 * g * g; f.line(x, y, x + 2.4 * (1 - g / 0.24) * math.cos(q), y + 2.4 * (1 - g / 0.24) * math.sin(q), 1.6, 0.8, VIOLET if i % 2 else INK)
        fr.append(f)
    save(OUT, "moon_feast", fr, FPS, (cx, cy))


verse_hit(); robe_dust(); stun_moons(); moon_feast()
