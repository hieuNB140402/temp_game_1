"""The swords of Heaven's Iron Judgment. Nothing comes out of the sky: ash runs from his plate along the stones, and the swords of the fallen come up in it round the
enemy, some of the men with them, hands on the hilt (blades); they go to ash and settle over the enemy as one great sword with their names down the blade; it comes
down with his own cut, stands, bursts and goes home (heaven_sword). hrip and hcut are his two cuts. Origin: the enemy's feet at home.
Usage: python -I sky.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
import ruin as RUIN  # noqa: E402
from cuts3 import GOLD, ORANGE, RUST, WHITE, Frame, dust, save  # noqa: E402

W, OX, TOP = 268, 204.0, 178                                                      # TOP: how high over the floor the scene reaches (art px)
CUT, BURST = 1.50, 1.77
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
                    if q < 7 and a < 3 and g[q][min(2, int((u + 3) / 2))]: col = ASH.PALE if u < 0 else ASH.LAMP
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
            if great and d < 2.6: px(x, y, (30, 12, 16) if d > 1.9 else ASH.LAMP if u + v < 0 else (101, 82, 108))
    if great:                                                                                        # the medallion on the guard
        for y in range(y2 - 6, y3 + 9):
            for x in range(w):
                u, v = x + 0.5 - cx, y + 0.5 - (y2 + gh / 2 + 1); d = math.hypot(u, v)
                if d > 10: continue
                arm = (abs(u) < 1.3 + 0.1 * abs(v) and abs(v) < 5.4) or (abs(v + 1) < 1.2 + 0.12 * abs(u) and abs(u) < 4.8)
                px(x, y, z[0] if d > 9.1 or 6.0 < d < 6.9 else z[4 if u + v < -7 else 3 if u + v < 0 else 2 if u + v < 7 else 1] if d >= 6.9 else ((236, 214, 178) if u + v < 1 else (176, 138, 110)) if arm else (52, 30, 42))
    return im, on


GREAT = sword(35, 122, 98, 30, IRON, BRONZE, True)


def paste(f, pic, x0, y0, low, gone=None, noise=None, hot=0.0):
    im, on = pic; h, w = on.shape; H = f.a.shape[0]; x0, y0 = int(round(x0)), int(round(y0)); a, b, c, d = max(0, x0), min(f.a.shape[1], x0 + w), max(0, y0), min(H, low, y0 + h)
    if a >= b or c >= d: return
    s = (slice(c - y0, d - y0), slice(a - x0, b - x0)); m = on[s].copy(); part = im[s].astype(float) * (1 - hot) + np.array(GOLD) * hot; part = part.astype(np.uint8)
    if gone is not None:
        yy = np.arange(h)[s[0]][:, None] / h; e = noise[s] * 0.62 + 0.38 * (1 - yy); part[(e < gone + 0.26)] = GOLD; part[(e < gone + 0.09)] = WHITE; m &= e >= gone
    f.a[c:d, a:b][m] = np.concatenate([part[m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def grain(pic, r, n=2): h, w = pic[1].shape; return r.random((h // n + 1, w // n + 1)).repeat(n, 0).repeat(n, 1)[:h, :w]


CM = ((44, 50, 62), (58, 65, 78), (74, 82, 96), (94, 103, 116), (122, 131, 142))                      # (bastion.py still uses these tones)
HX, STAND, MEET, FALLS = OX + 14, 0.56, 1.10, 1.435                                                       # where the great sword stands; the shield on the stones; their swords leave; it comes down
HANG = TOP - 92                                                                                      # how high its point waits


def graves(shape, gy):
    """The swords of the fallen in the stones, and some who stand with their hands on the hilt: (picture, box, when it settles, when it leaves, seed, bw)."""
    out = []; r = np.random.default_rng(8)
    for k, (x, low, sz, far, lean) in enumerate(((20, 9, 0.92, 1, -4), (50, 8, 1.0, 1, 3), (104, 9, 0.9, 1, -2), (146, 8, 1.04, 1, 5), (176, 9, 0.94, 1, -5), (236, 8, 1.0, 1, 4), (260, 9, 0.9, 1, -3), (36, 2, 1.16, 0, 5), (128, 1, 1.2, 0, -5), (160, 2, 1.1, 0, 3), (246, 2, 1.16, 0, -4))):
        im, on = sword(int(8.4 * sz), int(43 * sz), int(22 * sz), int(11 * sz), HAZE if far else MIDI, DULL if far else MIDB, seed=k); h, w = on.shape; g = Frame(shape[1], shape[0]); RUIN.put(g, im, on, w / 2, h, lean, x, gy - low + 9 * sz, low=shape[0]); g.a[gy - low + 1:] = 0; im2, on2 = g.a[..., :3] * 0.78 + ASH.ashen(g.a[..., :3]) * 0.22, g.a[..., 3] > 0
        out.append(((lambda t, a=im2, b=on2: (a, b)), (x - 14, gy - low - int(52 * sz), x + 14, gy - low), STAND + 0.02 + 0.0011 * abs(x - 150) + r.uniform(0, 0.05), MEET + r.uniform(0, 0.10), 100 + k, 3))
    for k, (x, low, deep, con) in enumerate(((66, 6, 0.44, 0.74), (204, 5, 0.40, 0.76), (14, 1, 0.22, 1.0))):
        im, on = sword(9, 38, 22, 10, MIDI, MIDB, seed=30 + k); h, w = on.shape; y = gy - low; man = ASH.still(shape, x, y, lambda t: 4 if t < MEET - 0.06 else 5, deep, con, kind="haul")

        def pic(t, man=man, im=im, on=on, x=x, y=y, h=h, w=w, deep=deep):
            a, b = man(t); g = Frame(shape[1], shape[0]); paste(g, (im, on), x + 21 - w / 2, y - 40, y + 1); m = g.a[..., 3] > 0; a = a.copy(); a[m] = (g.a[..., :3][m] * 0.8 + ASH.ashen(g.a[..., :3][m]) * 0.2) * (1 - deep * 0.4) + np.array((70, 56, 84)) * deep * 0.4; a[b] = man(t)[0][b]; return a, b | m
        out.append((pic, (x - 18, y - 52, x + 34, y), STAND + 0.10 + 0.03 * k, MEET + 0.04 + 0.03 * k, 130 + k, 3))
    return out


def blades(frames=66, t0=0.50):
    """Out of the ash his shield beats from the stones their swords come up round the enemy like the markers of graves; then all of it streams to one place over him."""
    H, gy = TOP + 6, TOP; SH = (H, W); r = np.random.default_rng(21); out = []; B = []; G = []
    for pic, box, b, go, seed, bw in graves(SH, gy):
        q = ASH.Body(SH, pic, box, b, 0.15, go, 0.14, seed, bw, 3, 0.0, 2); B.append(q)
        for g in q.grains((OX - 48, gy - 16), (HX, HANG - 40)):
            if g[9]: g = (*g[:2], HX + r.uniform(-13, 13), HANG - abs(r.normal(0, 40)), g[4], r.uniform(0.16, 0.30), r.normal(0, 16), *g[7:])                    # to the great sword, all along its blade
            G.append(g)
    G = np.array(G, float); floor = ASH.pool(SH, 9, 0, W, gy, STAND, MEET + 0.15, 110)
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H)
        for q in B: q.draw(f, t)
        floor(f, t); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(gy))


def heaven_sword(frames=84, t0=1.02):
    """Their swords in one: it settles out of the ash over the enemy, their names down its blade, comes down with his own cut, stands in the stones, and at the last throw
    it is ash again: it bursts upward and goes home to his plate."""
    H, gy = TOP + 14, TOP; SH = (H, W); rng = np.random.default_rng(12); h, w = GREAT[1].shape; out = []; rest = gy - h + 14; hang = HANG - h; x0 = int(round(HX - w / 2)); HOME = (OX - 82.0, gy - 38.0)
    im = GREAT[0] * 0.88 + ASH.ashen(GREAT[0]) * 0.12; up = ASH.Body(SH, ASH.stone(SH, im, GREAT[1], x0, hang), (x0, hang, x0 + w, hang + h), MEET + 0.06, 0.20, 9.0, 0.1, 140, 3, 3, 0.0, 0); low = ASH.stone(SH, im, GREAT[1], x0, rest); low = (lambda q: (lambda t: q))((low(0)[0], low(0)[1] & (np.arange(H)[:, None] <= gy + 1))); down = ASH.Body(SH, low, (x0, rest, x0 + w, gy), -9.0, 0.1, BURST, 0.13, 141, 3, 3, 0.0, 0)
    ys, xs = np.nonzero(low(0)[1]); G = []
    for k in rng.integers(0, len(ys), 1500): b = BURST + rng.uniform(0, 0.13); up1 = (xs[k] + rng.normal(0, 26), ys[k] - rng.uniform(18, 92)); G.append((xs[k], ys[k], *up1, b, 0.20, rng.normal(0, 8), rng.choice((1, 2, 2, 3, 3, 4)), 1 + (rng.random() < 0.35), 0)); G.append((*up1, HOME[0] + rng.uniform(-9, 9), HOME[1] + rng.uniform(-10, 10), b + 0.20, rng.uniform(0.16, 0.30), rng.normal(0, 10), rng.choice((1, 1, 2, 2, 3, 3)), 1 + (rng.random() < 0.25), 1))
    G = np.array(G, float)
    ring = [(rng.uniform(0, 360), rng.uniform(190, 560), rng.uniform(0.14, 0.38)) for _ in range(90)]; flakes = [(rng.uniform(0, 360), rng.uniform(120, 420), rng.uniform(0.2, 0.5), int(rng.choice((1, 2, 2, 3, 4)))) for _ in range(150)]; tone = lambda n: tuple(int(v) for v in ASH.RAMP[n])
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H)
        if t < FALLS: up.draw(f, t); d = int(round(math.sin(t * 80) * 0.7 * ease((t - 1.30) / 0.1) - 4 * ease((t - 1.36) / 0.07))); f.a = np.roll(f.a, d, 0)
        elif t < CUT:
            u = (t - FALLS) / (CUT - FALLS); y = hang - 4 + (rest - hang + 4) * u ** 1.7
            for dx in (-30, -18, -9, 9, 18, 30): f.line(HX + dx, y - 20, HX + dx, y + 40 + (30 - abs(dx)) * 2, 0.3, 2.0, (222, 226, 232) if abs(dx) < 20 else tone(4))
            paste(f, (im, GREAT[1]), x0, y, gy + 1)
        else: down.draw(f, t); d = int(round(3.0 * math.exp(-14 * (t - CUT)) * math.sin((t - CUT) * 60))); f.a = np.roll(f.a, d, 0) if t < BURST else f.a
        z = t - CUT
        if z >= 0:
            cy = gy - 6
            if z < 0.20:                                                                             # the floor throws up the ash that lay on it
                q = z / 0.20; r = 12 + 122 * (1 - (1 - q) ** 2); wd = 4.4 * (1 - q) + 0.4; P = [(HX + r * (1 + 0.04 * math.sin(k * 5.3)) * math.cos(k * math.pi / 24), cy + r * 0.24 * math.sin(k * math.pi / 24)) for k in range(49)]
                for (a, b), (c, d) in zip(P, P[1:]): f.line(a, b, c, d, wd, wd, tone(5 if q < 0.3 else 4 if q < 0.7 else 3))
            for a, v, life in ring:                                                                   # steel on stone
                if z < life: q = math.radians(a); g = lambda s: (HX + math.cos(q) * (10 + v * (s - 0.7 * s * s)), min(gy, cy - abs(math.sin(q)) * (4 + v * 0.75 * s) + 230 * s * s)); e = z / life; f.line(*g(z), *g(max(0, z - 0.034)), 1.8 * (1 - 0.4 * e), 0.3, WHITE if e < 0.25 else GOLD if e < 0.55 else ORANGE if e < 0.8 else RUST)
            for a, v, life, n in flakes:
                if z < life: q = math.radians(a); e = z / life; X, Y = HX + math.cos(q) * (10 + v * (z - 0.9 * z * z)), min(gy, cy - abs(math.sin(q)) * (4 + v * 0.5 * z) + 60 * z * z); f.put((np.abs(f.x - X) < (1.6 if e < 0.5 else 0.8)) & (np.abs(f.y - Y) < (1.1 if e < 0.5 else 0.8)), tone(n))
        ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(gy))


def hrip(): return RUIN._streak("hrip", 0.86, 0.95, 4.6)


def hcut(): return RUIN._streak("hcut", 1.435, 1.51, 4.6)


if __name__ == "__main__":
    for name in ("blades", "heaven_sword", "hrip", "hcut"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
