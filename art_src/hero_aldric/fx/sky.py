"""The sky of Heaven's Iron Judgment (review round 3). Storm clouds roll in over them in three depths; as he holds his sword up they tear open on a golden light
and the swords of heaven fall out of it, far ones in the haze first, nearer ones after; then the great sword of the order comes down on the enemy, stands
in the stones and bursts into light. sky_back (far and middle clouds, the rift), sky_near (the near clouds, over the sword), blades (the swords behind),
heaven_sword (the great one, with its blow), hrip and hcut (his two cuts). Origin: the enemy's feet at home.
Usage: python -I sky.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ruin as RUIN  # noqa: E402
from cuts3 import GOLD, ORANGE, RUST, WHITE, Frame, dust, save  # noqa: E402

W, OX, TOP = 268, 204.0, 178                                                      # TOP: how high over the floor the scene reaches (art px)
T0, RIP, CUT, BURST, OUT = 0.10, 0.98, 1.50, 1.77, 1.98
ease = lambda u: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, u)))
IRON = ((16, 16, 24), (40, 42, 55), (64, 67, 83), (96, 101, 118), (146, 152, 166), (214, 220, 226))
HAZE = ((52, 59, 71), (68, 77, 90), (82, 92, 105), (96, 107, 119), (114, 125, 136), (136, 147, 156))
MIDI = ((32, 35, 47), (54, 59, 74), (74, 80, 96), (98, 106, 122), (130, 138, 152), (172, 180, 190))
BRONZE = ((44, 26, 26), (96, 56, 40), (150, 92, 54), (206, 140, 78), (250, 202, 128))
DULL = ((52, 59, 71), (74, 78, 88), (90, 92, 98), (108, 108, 110), (126, 126, 126))
MIDB = ((36, 32, 40), (78, 62, 60), (108, 84, 72), (142, 110, 86), (180, 144, 108))
WRAP = ((24, 18, 22), (62, 36, 36), (88, 50, 46), (112, 66, 58))


def sword(bw, bl, gw, gl, c, z, great=False, seed=3):
    """A sword hanging point down: pommel, wrapped grip, winged guard, fullered blade. The great one also has a medallion, a carved ricasso and burning letters."""
    pr = max(3.0, bw * 0.30); gh = max(4, int(bw * 0.36)); y1 = int(2 * pr) + 1; y2 = y1 + gl; y3 = y2 + gh; w = gw + 4; h = y3 + bl; cx = w / 2; r = np.random.default_rng(seed)
    im, on = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)

    def px(x, y, col):
        if 0 <= x < w and 0 <= y < h: im[y, x] = col; on[y, x] = True
    for y in range(y3 - 2, h):                                                                      # the blade
        k = (y - y3) / bl; half = bw / 2 * (1 - 0.16 * k) * (1.0 if k < 0.84 else max(0.0, (1 - k) / 0.16) ** 0.72)
        if great and 0 <= y - y3 < 15: half += 2.6 if 11 <= y - y3 < 14 else 1.2                       # parrying lugs
        for x in range(w):
            u = x + 0.5 - cx; a = abs(u)
            if a > half: continue
            t = (4 if a < half * 0.62 else 5) if u < 0 else (2 if a < half * 0.62 else 3)
            if half > 3 and a < half * 0.26 and k < 0.74: t = 1 if u < 0 else 2                          # the fuller
            if half > 3 and half * 0.26 <= a < half * 0.26 + 1 and k < 0.74: t = 5 if u > 0 else 2
            if r.random() < 0.05 and 0 < t < 5: t -= 1
            col = c[t]
            if great:
                v = y - y3
                if v < 15: col = c[1 if (x + v) % 4 == 0 else 3 if u < 0 else 2]
                elif a < 3.4 and 20 < v < bl * 0.70:                                                     # the letters
                    q = (v - 20) % 11; g = ((1, 1, 1), (1, 0, 0), (1, 1, 0), (1, 0, 0), (1, 1, 1), (0, 0, 1), (0, 1, 1)) if (v - 20) // 11 % 2 else ((0, 1, 0), (1, 1, 1), (0, 1, 0), (0, 1, 0), (1, 1, 1), (1, 0, 1), (1, 0, 1))
                    if q < 7 and a < 3 and g[q][min(2, int((u + 3) / 2))]: col = (255, 236, 168) if u < 0 else (255, 182, 82)
            if a > half - 1: col = c[0]
            px(x, y, col)
    for y in range(y1 - 1, y2 + 1):                                                                  # the grip
        half = bw * 0.13 + 0.9 + (0.5 if abs((y - y1) / gl - 0.5) < 0.16 else 0)
        for x in range(w):
            u = x + 0.5 - cx
            if abs(u) <= half + 1: q = (y + int(u * 0.9)) % 5; px(x, y, z[0] if abs(u) > half else (WRAP[0 if q == 0 else 3 if u < -half * 0.3 else 2 if u < half * 0.4 else 1] if c is IRON else c[0 if q == 0 else 1]))
    for y in range(y2, y3 + (4 if great else 1)):                                                     # the guard: two wings, bent down at the ends
        for x in range(w):
            u = x + 0.5 - cx; a = abs(u) / (gw / 2); mid = y2 + gh * 0.42 + a * a * gh * 0.55; half = gh * (0.52 - 0.22 * a) + (1.4 if a > 0.88 else 0)
            if a > 1 or abs(y + 0.5 - mid) > half: continue
            e = y + 0.5 - mid; t = 4 if e < -half + 1.7 else 3 if e < 0 else 2 if e < half - 1.8 else 1
            if great and int(abs(u)) % 7 == 3 and a < 0.86: t = max(1, t - 2)
            px(x, y, z[0] if abs(e) > half - 0.9 or a > 0.985 else z[t])
    for y in range(int(2 * pr) + 1):                                                                 # the pommel
        for x in range(w):
            u, v = x + 0.5 - cx, y + 0.5 - pr; d = math.hypot(u, v)
            if d <= pr: px(x, y, z[0] if d > pr - 1 else z[4 if u + v < -pr * 0.6 else 3 if u + v < 0 else 2 if u + v < pr * 0.6 else 1])
            if great and d < 2.6: px(x, y, (30, 12, 16) if d > 1.9 else (255, 190, 110) if u + v < 0 else (222, 78, 44))
    if great:                                                                                        # the medallion on the guard
        for y in range(y2 - 6, y3 + 9):
            for x in range(w):
                u, v = x + 0.5 - cx, y + 0.5 - (y2 + gh / 2 + 1); d = math.hypot(u, v)
                if d > 10: continue
                arm = (abs(u) < 1.3 + 0.1 * abs(v) and abs(v) < 5.4) or (abs(v + 1) < 1.2 + 0.12 * abs(u) and abs(u) < 4.8)
                px(x, y, z[0] if d > 9.1 or 6.0 < d < 6.9 else z[4 if u + v < -7 else 3 if u + v < 0 else 2 if u + v < 7 else 1] if d >= 6.9 else ((255, 230, 166) if u + v < 1 else (226, 150, 78)) if arm else (52, 30, 42))
    return im, on


GREAT = sword(35, 122, 98, 30, IRON, BRONZE, True)
FARS = [(34, 0.80, 0.24, 1.08), (62, 0.92, 0.30, 1.22), (92, 0.70, 0.20, 1.13), (118, 0.88, 0.27, 1.32), (150, 0.76, 0.22, 1.17), (176, 1.00, 0.28, 1.27), (232, 0.84, 0.24, 1.11), (256, 0.94, 0.28, 1.24)]     # x, size, -, landing
MIDS = [(46, 1.30, 0, 1.36), (244, 1.36, 0, 1.40), (138, 1.18, 0, 1.44)]


def paste(f, pic, x0, y0, low, gone=None, noise=None, hot=0.0):
    im, on = pic; h, w = on.shape; H = f.a.shape[0]; x0, y0 = int(round(x0)), int(round(y0)); a, b, c, d = max(0, x0), min(f.a.shape[1], x0 + w), max(0, y0), min(H, low, y0 + h)
    if a >= b or c >= d: return
    s = (slice(c - y0, d - y0), slice(a - x0, b - x0)); m = on[s].copy(); part = im[s].astype(float) * (1 - hot) + np.array(GOLD) * hot; part = part.astype(np.uint8)
    if gone is not None:
        yy = np.arange(h)[s[0]][:, None] / h; e = noise[s] * 0.62 + 0.38 * (1 - yy); part[(e < gone + 0.26)] = GOLD; part[(e < gone + 0.09)] = WHITE; m &= e >= gone
    f.a[c:d, a:b][m] = np.concatenate([part[m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def grain(pic, r, n=2): h, w = pic[1].shape; return r.random((h // n + 1, w // n + 1)).repeat(n, 0).repeat(n, 1)[:h, :w]


# ---- the clouds
CF = ((70, 80, 92), (86, 97, 109), (102, 113, 124), (120, 131, 140), (144, 154, 160))
CM = ((44, 50, 62), (58, 65, 78), (74, 82, 96), (94, 103, 116), (122, 131, 142))
CN = ((24, 26, 36), (36, 39, 51), (50, 54, 67), (68, 73, 87), (94, 100, 114))
LIT = ((112, 66, 48), (176, 104, 56), (236, 164, 80), (255, 222, 142))


def lobes(seed, deep, r0, r1, n):
    r = np.random.default_rng(seed); L = []
    for row in range(n):
        y = deep * (row + 0.35) / n; x = -30 + r.uniform(0, 14)
        while x < W + 30: q = r.uniform(r0, r1) * (1.12 - 0.35 * row / n); L.append((x, y + r.uniform(-3, 3) - q * 0.35 + 7 * math.sin(x * 0.045 + seed) * row / n, q, r.uniform(0, 6.3))); x += q * r.uniform(0.85, 1.25)
    return sorted(L, key=lambda l: l[1])


def cloud(f, L, c, t, part, down, lit, drift, keep=1.0):
    """Lobes shaded in flat tones, those near the rift lit gold on the side that faces it."""
    Hh, Ww = f.a.shape[:2]
    for x, y, q, ph in L:
        s = -1 if x < OX else 1; near = math.exp(-((x - OX) / 46) ** 2); X = x + s * part * (0.35 + 0.65 * near) + drift * t + 1.2 * math.sin(t * 2.2 + ph); Y = y + down + 0.8 * math.sin(t * 2.7 + ph * 2); q1 = q * keep
        if q1 < 1.5: continue
        a, b, u0, v0 = max(0, int(X - q1 - 1)), min(Ww, int(X + q1 + 2)), max(0, int(Y - q1 - 1)), min(Hh, int(Y + q1 * 0.8 + 2))
        if a >= b or u0 >= v0: continue
        dx, dy = (f.x[u0:v0, a:b] - X) / q1, (f.y[u0:v0, a:b] - Y) / (q1 * np.where(f.y[u0:v0, a:b] > Y, 0.74, 1.0)); rr = dx * dx + dy * dy; wob = 0.10 * np.sin(np.arctan2(dy, dx) * 5 + ph); m = rr < (0.94 + wob) ** 2
        l = -0.45 * dx - 0.75 * dy + 0.12 * np.sin(dx * 7 + ph) ; k = np.clip(((l + 1.0) / 2.0 * 5), 0, 4).astype(int); k = np.where((rr > 0.72) & (dy > 0.2), 0, k); col = np.array(c, np.uint8)[k]
        if lit > 0 and near * lit > 0.12:
            g = -s * dx * 0.8 - 0.35 * dy; lim = 1.0 - near * lit * 1.05
            for j, cc in enumerate(LIT): col[g > lim + j * 0.17] = cc
        f.a[u0:v0, a:b][m] = np.concatenate([col[m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def when(t, lag): return -96 * (1 - ease((t - T0 - lag) / 0.42)) - 100 * ease((t - OUT - lag * 0.5) / 0.30)


def sky_back(frames=136):
    H = 104; far, mid = lobes(5, 60, 13, 21, 4), lobes(11, 44, 13, 20, 3); out = []; rng = np.random.default_rng(3); jag = rng.random(64); rays = [(rng.uniform(-34, 34), rng.uniform(0.6, 2.2), rng.uniform(0, 6)) for _ in range(9)]
    for i in range(frames):
        t = T0 + i / 60; f = Frame(W, H); o = ease((t - RIP) / 0.34) * (1 + 0.25 * ease((t - CUT) / 0.1)); shut = 1 - ease((t - OUT) / 0.22)
        cloud(f, far, CF, t, 30 * o, when(t, 0.0), 0.75 * min(1, o), 3)
        if o > 0.02 and shut > 0.02:                                                                # the light in the rift
            a = np.arctan2(f.y - 14, f.x - OX); n = np.interp((a + math.pi) / (2 * math.pi) * 64, np.arange(65), np.append(jag, jag[0])); d = np.hypot((f.x - OX) / (40 * o * shut), (f.y - 14 - when(t, 0) * 0) / (30 * o * shut)) + 0.30 * (n - 0.5) + 0.03 * math.sin(t * 30)
            for lim, cc in ((1.0, (150, 82, 50)), (0.90, (222, 142, 68)), (0.76, (255, 204, 110)), (0.56, (255, 236, 178)), (0.32, WHITE)): f.put(d < lim, cc)
            for x, wd, ph in rays:                                                                   # shafts of it
                L = (54 + 30 * math.sin(ph)) * min(1, o) * shut * (0.8 + 0.2 * math.sin(t * 9 + ph)); f.line(OX + x * 0.7, 26, OX + x * 1.35, 26 + L, wd, 0.3, (255, 226, 150) if wd > 1.3 else (232, 182, 104))
        cloud(f, mid, CM, t, 46 * o, when(t, 0.07), 1.0 * min(1, o), -4); out.append(f)
    return out, (OX, float(TOP))


def sky_near(frames=130):
    H = 48; L = lobes(23, 20, 13, 19, 2); out = []
    for i in range(frames): t = T0 + 0.06 + i / 60; f = Frame(W, H); o = ease((t - RIP - 0.03) / 0.36); cloud(f, L, CN, t, 60 * o + 10 * ease((t - CUT) / 0.1), when(t, 0.12), 0.8 * o, 6); out.append(f)
    return out, (OX, float(TOP))


def blades(frames=72, t0=0.94):
    H, gy = TOP + 6, TOP; rng = np.random.default_rng(8); S = []
    for k, (x, s, _, land) in enumerate(FARS): p = sword(int(11 * s), int(62 * s), int(28 * s), int(12 * s), HAZE, DULL, seed=k); S.append((x, p, land, gy - 7, grain(p, rng), CF))
    for k, (x, s, _, land) in enumerate(MIDS): p = sword(int(12 * s), int(64 * s), int(32 * s), int(13 * s), MIDI, MIDB, seed=30 + k); S.append((x, p, land, gy - 2, grain(p, rng), CM))
    D = [(x + rng.uniform(-5, 5), land + rng.uniform(0, .03), rng.uniform(-34, 34), rng.uniform(0, 9), rng.uniform(1, 2.8), low, c) for x, p, land, low, _, c in S for _ in range(7)]; out = []
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H)
        for k, (x, p, land, low, n, c) in enumerate(S):
            h, w = p[1].shape; u = (t - land + 0.13) / 0.13
            if u <= 0: continue
            fall = min(1, u); y = low - h * 0.90 - 190 * (1 - fall ** 1.6) + (0 if t < land else 1.6 * math.exp(-16 * (t - land)) * math.sin((t - land) * 70)); g = (t - BURST - 0.04 - abs(x - OX) * 0.0006) / 0.17
            if g < 1: paste(f, p, x - w / 2, y, low, g if g > 0 else None, n)
            if fall < 1: f.line(x, y - 34, x, y - 2, 0.3, 2.0, GOLD if k < 8 else WHITE)
            elif t < land + 0.06: f.line(x - 9, low - 1, x + 9, low - 1, 1.6, 1.6, GOLD); [f.line(x, low - 2, x + s * 11, low - 9 - 3 * s, 1.1, 0.4, ORANGE) for s in (-1, 1)]
        for x, b, vx, up, r, low, c in D:
            z = (t - b) / 0.5
            if 0 <= z < 1: q = r * (1.1 - z); f.disc(x + vx * z * 0.6, low - 1 - up * z, q, c[1]) if q > 0.7 else None; f.disc(x + vx * z * 0.6 - 0.6, low - 1.8 - up * z, q * 0.6, c[3]) if q > 1.2 else None
        out.append(f)
    return out, (OX, float(gy))


HX, SINK = OX + 14, 0.13                                                                                 # where the great sword stands: he is shoved back by then


def heaven_sword(frames=78, t0=1.02):
    H, gy = TOP + 14, TOP; rng = np.random.default_rng(12); h, w = GREAT[1].shape; n = grain(GREAT, rng); out = []; rest = gy - h + 14.0; hang = gy - h - 92.0
    ring = [(rng.uniform(0, 360), rng.uniform(190, 600), rng.uniform(0.16, 0.46)) for _ in range(150)]; mote = [(rng.uniform(-13, 13), rng.uniform(-150, -4), rng.uniform(-40, 40), rng.uniform(20, 130), rng.uniform(0.2, 0.5), rng.uniform(0.7, 1.9)) for _ in range(90)]; pull = [(rng.uniform(0, 360), rng.uniform(20, 46), rng.uniform(0, 0.4)) for _ in range(34)]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); tip = lambda y: y + h
        if t < 1.435: y = hang - 74 * (1 - ease((t - t0) / 0.34)) - 5 * ease((t - 1.36) / 0.07) + 0.8 * math.sin(t * 90) * ease((t - 1.1) / 0.2)      # it comes out of the rift and hangs, trembling
        else: u = min(1.0, (t - 1.435) / (CUT - 1.435)); y = hang - 5 + (rest - hang + 5) * u ** 1.7 + (3.5 * math.exp(-14 * (t - CUT)) * math.sin((t - CUT) * 60) if t > CUT else 0)
        g = (t - BURST) / 0.20; HOT = 0.55 * math.exp(-18 * abs(t - CUT))
        if t < 1.435:
            for a, r0, b in pull:                                                                    # light drawn to its point
                z = ((t - t0 - b) % 0.26) / 0.26
                if t - t0 > b: q = math.radians(a); f.line(HX + math.cos(q) * r0 * (1 - z), tip(y) - 6 + math.sin(q) * r0 * (1 - z), HX + math.cos(q) * r0 * min(1, 1.25 - z), tip(y) - 6 + math.sin(q) * r0 * min(1, 1.25 - z), 1.0, 0.3, GOLD if z < 0.6 else WHITE)
        elif t < CUT:
            for dx in (-30, -18, -9, 9, 18, 30): f.line(HX + dx, y - 20, HX + dx, y + 40 + (30 - abs(dx)) * 2, 0.3, 2.0, WHITE if abs(dx) < 20 else GOLD)
        if g < 1: paste(f, GREAT, HX - w / 2, y, gy + 1, g if g > 0 else None, n, HOT)
        if t < 1.435: d = 2.5 + 3.5 * ease((t - 1.12) / 0.3); [f.line(HX - ax * d * 2.2, tip(y) - 3 - ay * d * 2.2, HX + ax * d * 2.2, tip(y) - 3 + ay * d * 2.2, 0.4, 0.4, GOLD) for ax, ay in ((1, 0), (0, 1))]; f.disc(HX, tip(y) - 3, d * 0.62, GOLD); f.disc(HX, tip(y) - 3, d * 0.36, WHITE)
        z = t - CUT
        if z >= 0:
            cy = gy - 6
            for lag, big in ((0.0, 122), (0.05, 88), (0.10, 56)):
                if 0 <= z - lag < 0.20:
                    q = (z - lag) / 0.20; r = 12 + big * (1 - (1 - q) ** 2); wd = 4.4 * (1 - q) + 0.4; P = [(HX + r * math.cos(k * math.pi / 24), cy + r * 0.24 * math.sin(k * math.pi / 24)) for k in range(49)]
                    for (a, b), (c, d) in zip(P, P[1:]): f.line(a, b, c, d, wd, wd, WHITE if q < 0.3 else GOLD if q < 0.7 else ORANGE)
            for a, v, life in ring:
                if z < life: q = math.radians(a); G = lambda s: (HX + math.cos(q) * (10 + v * (s - 0.7 * s * s)), min(gy, cy - abs(math.sin(q)) * (4 + v * 0.75 * s) + 230 * s * s)); e = z / life; f.line(*G(z), *G(max(0, z - 0.034)), 1.8 * (1 - 0.4 * e), 0.3, WHITE if e < 0.25 else GOLD if e < 0.55 else ORANGE if e < 0.8 else RUST)
        z = t - BURST
        if z >= 0:
            for x, yy, vx, vy, life, r in mote:
                if z < life: e = z / life; f.disc(HX + x + vx * z, gy + yy - vy * z, r * (1 - 0.6 * e), WHITE if e < 0.3 else GOLD if e < 0.7 else ORANGE)
        out.append(f)
    return out, (OX, float(gy))


def pillar(frames=30, t0=1.75):
    """The light the sword leaves: a column from the stones to the sky, behind the enemy it throws; it thins out to threads."""
    H, gy = TOP + 6, TOP; rng = np.random.default_rng(31); jag = rng.random(TOP + 8); th = [(rng.uniform(-34, 34), rng.uniform(0, 0.12), rng.uniform(0.5, 1.7), rng.uniform(40, 150)) for _ in range(26)]; out = []
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); z = t - BURST + 0.01
        if z >= 0:
            grow = min(1.0, z / 0.06); wd = 23 * grow * (1 - ease((z - 0.10) / 0.24)); top = gy - (TOP + 4) * min(1.0, z / 0.05); yy = np.arange(H); n = jag[np.clip(yy + int(t * 240) % 40, 0, TOP + 7)][:, None]; foot = 1 + 0.9 * np.clip((f.y - gy + 20) / 20, 0, 1) ** 2
            if wd > 0.6:
                for share, c in ((1.0, ORANGE), (0.86, GOLD), (0.62, (255, 236, 178)), (0.40, WHITE)): f.put((np.abs(f.x - HX) < wd * share * foot * (0.90 + 0.16 * n)) & (f.y > top) & (f.y < gy + 2), c)
            for x, b, w0, L in th:
                q = (z - b) / 0.26
                if 0 <= q < 1: y = gy - 230 * q ** 1.2; f.line(HX + x, y + L * 0.4, HX + x, y, 0.3, w0 * (1 - 0.6 * q), WHITE if q < 0.3 else GOLD if q < 0.7 else ORANGE)
        out.append(f)
    return out, (OX, float(gy))


def hrip(): return RUIN._streak("hrip", 0.86, 0.95, 4.6)


def hcut(): return RUIN._streak("hcut", 1.435, 1.51, 4.6)


if __name__ == "__main__":
    for name in ("sky_back", "sky_near", "blades", "heaven_sword", "pillar", "hrip", "hcut"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
