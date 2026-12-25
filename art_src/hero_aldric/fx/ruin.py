"""The two towers of Twin Collapse. As he runs, the legion's old castle settles out of the ash that streams off his plate (ash.py): a far skyline, and two tall ruined
towers before it. His shield strikes and two of the fallen put their shoulders to the first: it breaks at the foot, leans over and comes down on the enemy; his sword
brings the second down on top of him, storey into storey; then the stones are ash again and go home.
ruin_far (skyline), ruin_back (the towers while they stand), ruin_front (what falls, the heaps). Origin: the enemy's feet at home.
Usage: python -I ruin.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ash as ASH  # noqa: E402
from castle import Part, crown, masonry, slit, wall  # noqa: E402
from cuts3 import B_WAY, GOLD, ORANGE, RUST, STOP, WHITE, Frame, dust, path, save, streak  # noqa: E402

W, H, OX, GY = 232, 132, 190.0, 122
T0, RISE, HIT, FALL, CUT = 0.16, 0.20, 0.54, 0.80, 1.24
HAZE = ((52, 61, 74), (66, 76, 90), (78, 89, 103), (92, 104, 117), (110, 122, 134))
STONE = ((27, 28, 38), (49, 51, 65), (72, 76, 91), (98, 103, 118), (138, 144, 156))
HAZE, STONE = (tuple(tuple(int(v) for v in np.array(c) * 0.8 + ASH.ashen(c) * 0.2) for c in q) for q in (HAZE, STONE))      # the legion's old walls, with the ash still in them
SH, COMES, HOME = (H, W), (OX - 126.0, GY - 36.0), (OX - 34.0, GY - 38.0)                             # his plate as he sets out, and where he stands at the end


def ruined(w, h, c, seed, over=2, lights=()):
    """A tall tower with a corbelled gallery, lancets, ivy-dark cracks and a crown that has half fallen in."""
    r = np.random.default_rng(seed); p = Part(0, w + 2 * over, h, 0, seed); masonry(p, over, w + over, 9, c, seed, True); crown(p, over, w + over, 0, c, over=over)
    g = int(h * 0.36)                                                                                # the gallery
    for x in range(0, w + 2 * over):
        u = x / (w + 2 * over); t = 4 if u < 0.25 else 3 if u < 0.6 else 2
        for y in range(g, g + 3): p.im[y, x] = c[t if y > g else 4]; p.on[y, x] = True
        for y in range(g + 3, g + 6):
            if x % 4 < 2: p.im[y, x] = c[1 if y < g + 5 else 0]; p.on[y, x] = True
    for sx, sy, on in lights: slit(p, sx, sy, c, on)
    for x0, y0, n in ((w * 0.62, 12, 26), (w * 0.3, h * 0.5, 22), (w * 0.75, h * 0.62, 18)):          # cracks
        x, y = x0 + over, y0
        for _ in range(n):
            xi, yi = int(x), int(y)
            if 0 <= xi < p.im.shape[1] - 1 and 0 <= yi < h: p.im[yi, xi] = c[0]; p.im[yi, xi + 1] = c[min(4, 3)] if r.random() < 0.4 else p.im[yi, xi + 1]
            x += r.choice((-1, 0, 0, 1)); y += 1
    bite = 0
    for x in range(p.im.shape[1]):                                                                   # the fallen corner of the crown
        bite += r.uniform(0.2, 1.9) if x > p.im.shape[1] * 0.48 else 0; n = int(bite)
        p.on[:n, x] = False
        if n and n < h: p.im[n:n + 1, x] = c[4]
    return p


def chunks(p, n, seed):
    """Cut the tower into n drums along ragged courses: (picture, mask, middle height over the floor)."""
    r = np.random.default_rng(seed); h, w = p.on.shape; out = []; edge = [np.zeros(w, int)]
    for k in range(1, n): b = int(h * k / n); j = np.cumsum(r.choice((-1, 0, 1), w)); edge.append(np.clip(b + j - int(j.mean()) + 2 * ((np.arange(w) // 3) % 2), 4, h - 4))
    edge.append(np.full(w, h)); ys = np.arange(h)[:, None]
    for a, b in zip(edge, edge[1:]): m = p.on & (ys >= a) & (ys < b); out.append((m, h - (a.mean() + b.mean()) / 2))
    return out


def put(f, im, on, cx, cy, ang, px, py, k=1.0, tone=None, low=GY + 5):
    """The picture turned by ang about its own (cx, cy), that point at (px, py)."""
    q = math.radians(ang); c, s = math.cos(q), math.sin(q); dx, dy = f.x - px, f.y - py; u = np.floor(cx + (dx * c + dy * s) / k).astype(int); v = np.floor(cy + (-dx * s + dy * c) / k).astype(int); ok = (u >= 0) & (v >= 0) & (u < on.shape[1]) & (v < on.shape[0]) & (f.y < low)
    m = np.zeros_like(ok); m[ok] = on[v[ok], u[ok]]; f.a[m] = np.concatenate([im[v[m], u[m]], np.full((m.sum(), 1), 255, np.uint8)], 1)
    if tone is not None: f.put(m & tone, WHITE)


A = ruined(23, 92, STONE, 41, lights=((8, 18, True), (15, 44, False), (8, 58, True), (13, 76, False)))
B = ruined(27, 104, STONE, 57, lights=((10, 20, True), (18, 22, False), (12, 50, True), (20, 66, True), (9, 82, False)))
AX, BX = OX - 78, OX + 11                                                                            # the feet of the towers
CA, CB = chunks(A, 5, 3), chunks(B, 5, 9)
up = lambda t, b: 1 - (1 - min(1.0, max(0.0, (t - b) / RISE))) ** 2.2


def raised(p, x, b, seed, t1=9.0, gone=0.26):
    """A piece of wall that settles out of the ash, course on course, x the middle of its foot."""
    x0 = int(round(x - p.im.shape[1] / 2)); return ASH.Body(SH, ASH.stone(SH, p.im[:p.h], p.on[:p.h], x0, GY - p.h), (x0, GY - p.h, x0 + p.im.shape[1], GY), b, 0.19, t1, gone, seed, 7, 4, 0.0, 1)


def fell(t):
    """How far the first tower has gone over, 0 .. 1 (it lies)."""
    return min(1.0, max(0.0, (t - HIT - 0.01) / (FALL - HIT - 0.01))) ** 2.1


def lean(f, t):
    u = fell(t); hx = AX + 9
    for k, (m, mid) in enumerate(CA):                                                                  # from the crown (k 0) down
        a = 84 * u * (1 - 0.035 * (len(CA) - 1 - k) * (1 - u)) - 5 * k * u; q = math.radians(a); d = mid * (1 + 0.10 * u * (len(CA) - k) / 5); x, y = hx + d * math.sin(q) - 9 * math.cos(q), GY - d * math.cos(q) - 9 * math.sin(q)
        put(f, A.im, m, A.im.shape[1] / 2, A.h - mid, a + 7 * math.sin(k * 2.1) * u, x, min(y, GY - 9))


def drums(f, t):
    """Storey into storey: every drum of the second drops, the lowest bursts first."""
    if not CUT - 0.05 <= t < CUT + 0.13: return
    z = t - CUT + 0.05; drop = 1500 * z * z + 60 * z
    for k, (m, mid) in enumerate(CB):
        y = GY - mid + drop * (1 - 0.06 * k); a = (6 + 5 * k) * math.sin(k * 1.9 + 0.6) * min(1.0, z / 0.14)
        if y < GY - 8: put(f, B.im, m, B.im.shape[1] / 2, B.h - mid, a, BX + 3 * math.sin(k * 2.3) * z / 0.1, y)


ASHES = tuple(tuple(int(v) for v in ASH.RAMP[n]) for n in range(5))


def rubble(rng, x0, x1, n, high, c=STONE):
    """A heap of blocks: (x, y, w, h, tone, which way it leans), the lowest last."""
    out = []
    for _ in range(n): x = rng.uniform(x0, x1); u = 2 * (x - x0) / (x1 - x0) - 1; y = GY - 1 - high * (1 - abs(u) ** 1.6) * rng.uniform(0, 1) ** 0.8; out.append((x, y, rng.uniform(4, 9.5), rng.uniform(3, 5.4), int(rng.integers(1, 4)), rng.uniform(-0.6, 0.6)))
    return sorted(out, key=lambda b: b[1])


def block(f, x, y, w, h, r, tone, c=STONE):
    ux, uy = math.cos(r) * w / 2, math.sin(r) * w / 2; f.line(x - ux, y - uy, x + ux, y + uy, h + 1.8, h + 1.8, c[0]); f.line(x - ux * 0.9, y - uy * 0.9, x + ux * 0.9, y + uy * 0.9, h, h, c[tone]); f.line(x - ux * 0.8, y - uy * 0.8 - h * 0.32, x + ux * 0.6, y + uy * 0.6 - h * 0.32, 1.3, 1.3, c[min(4, tone + 1)])


def ruin_far(frames=118):
    out = []; o = int(OX); parts = [(wall(0, 104, 30, 0, HAZE, 3, [(14, 15), (44, 15), (80, 15)]), o - 110, 0.0), (wall(0, 60, 38, 0, HAZE, 6, [(12, 16), (36, 16)]), o - 14, 0.03), (ruined(15, 58, HAZE, 5, 2, ((7, 16, True),)), o - 118, 0.05), (ruined(17, 70, HAZE, 8, 2, ((8, 18, True), (8, 40, False))), o - 42, 0.02), (ruined(14, 52, HAZE, 12, 2, ((6, 15, True),)), o + 30, 0.06)]
    S = [raised(p, x + p.im.shape[1] / 2, T0 + 0.04 + b, 70 + n, CUT + 0.08, 0.22) for n, (p, x, b) in enumerate(parts)]; G = np.array([g for b in S for g in b.grains(COMES, HOME)], float); floor = ASH.pool(SH, 5, OX - 120, OX + 38, GY, T0 + 0.05, CUT + 0.3, 90)
    for i in range(frames):
        t = T0 + i / 60; f = Frame(W, H)
        for b in S: b.draw(f, t)
        floor(f, t); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(GY))


def ruin_back(frames=84):
    """The two towers; at the foot of the first, two of the fallen who put their shoulders to it as his shield strikes."""
    rng = np.random.default_rng(6); out = []; TA, TB = raised(A, AX, T0 + 0.06, 81), raised(B, BX, T0 + 0.09, 82); step = lambda t: 13 * min(1.0, max(0.0, (t - HIT + 0.05) / 0.12)) ** 1.6
    push = lambda n: (lambda t: 0 if t < HIT - 0.10 else 5 if t < HIT + 0.02 else 4 if t < HIT + 0.10 else 5); M = []
    for n, (dx, y, deep, con) in enumerate(((-46, GY - 4, 0.36, 0.8), (-20, GY, 0.16, 1.0))):
        def pic(t, n=n, dx=dx, y=y, deep=deep, con=con): return ASH.still(SH, AX + dx + step(t), y, push(n) if n == 0 else int(t > HIT), deep, con, kind="haul" if n == 0 else "kneel")(t)
        M.append(ASH.Body(SH, pic, (AX + dx - 24, y - 54, AX + dx + 34, y), T0 + 0.08 + 0.03 * n, 0.15, FALL + 0.03 + 0.03 * n, 0.17, 90 + n, 3, 3, 0.0, 2))
    G = np.array([g for b in (TA, TB, *M) for g in b.grains(COMES, HOME)], float); grit = [(BX + rng.uniform(-13, 13), b, rng.uniform(1.2, 2.6)) for b in np.linspace(FALL, CUT, 26)]
    for i in range(frames):
        t = T0 + i / 60; f = Frame(W, H)
        if t < CUT - 0.05:
            g = Frame(W, H); TB.draw(g, t); q = int(round(0.8 * math.sin(t * 160) * math.exp(-9 * (t - FALL)))) if t > FALL else 0; g.a = np.roll(g.a, q, 1); m = g.a[..., 3] > 0; f.a[m] = g.a[m]
        if t < HIT + 0.012: TA.draw(f, t)
        elif t < FALL + 0.015: lean(f, t)
        drums(f, t)
        for b in M: b.draw(f, t)
        for x, b, r in grit:                                                                         # the second already loses stones
            z = t - b
            if 0 < z < 0.42 and t < CUT: f.disc(x, GY - 80 + 330 * z * z, r, STONE[2])
        ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(GY))


def ruin_front(frames=104, t0=0.56):
    rng = np.random.default_rng(17); out = []; cx, cy = OX + 6, GY - 26
    burst = lambda n, b, x0, x1, y0, y1, vmax: [(rng.uniform(x0, x1), GY - rng.uniform(y0, y1), b + rng.uniform(0, 0.05), rng.uniform(-165, -15), rng.uniform(60, vmax), rng.uniform(4, 9), rng.uniform(3, 5.2), rng.uniform(-15, 15), rng.uniform(0, 3), int(rng.integers(1, 4))) for _ in range(n)]
    st = burst(26, FALL - 0.01, OX - 52, OX + 28, 4, 30, 260) + burst(44, CUT + 0.03, OX - 26, OX + 34, 2, 44, 330)
    sp = [(x, b, rng.uniform(-170, -10), rng.uniform(120, 420), rng.uniform(0.16, 0.42)) for b, x0, x1, n in ((FALL, OX - 40, OX + 20, 26), (CUT + 0.03, OX - 20, OX + 28, 54)) for x in rng.uniform(x0, x1, n)]
    P = [(rng.uniform(OX - 50, OX + 30), FALL - t0 + rng.uniform(0, 0.06), rng.uniform(-150, 110), rng.uniform(0, 26), rng.uniform(2, 6.0)) for _ in range(54)] + [(rng.uniform(OX - 28, OX + 36), CUT + 0.02 - t0 + rng.uniform(0, 0.12), rng.uniform(-230, 150), rng.uniform(0, 44), rng.uniform(2.5, 7.5)) for _ in range(96)]
    h1, h2 = rubble(rng, OX - 50, OX + 26, 24, 13), rubble(rng, OX - 40, OX + 40, 64, 31); go = [(b, rng.uniform(1.36, 1.54), rng.uniform(-20, 20)) for b in h2]
    G = np.array([(x + rng.uniform(-w / 2, w / 2), y + rng.uniform(-h / 2, h / 2), HOME[0] + rng.uniform(-9, 9), HOME[1] + rng.uniform(-10, 10), g + rng.uniform(0, 0.04), rng.uniform(0.18, 0.32), rng.normal(4, 13), rng.choice((1, 1, 2, 2, 3, 3, 4)), 1 + (rng.random() < 0.3), 1) for (x, y, w, h, _, _), g, _ in go for _ in range(9)], float)
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H)
        if fell(t) >= 0.30 and t < FALL + 0.015: lean(f, t)
        drums(f, t); f.a[:, :int(OX - (12 if t < CUT - 0.1 else 3))] = 0                              # what falls passes behind him, over the enemy
        heap = h1 if t < CUT + 0.04 else h2; b0 = FALL if heap is h1 else CUT + 0.04
        if t >= FALL + 0.02:
            g = min(1.0, (t - b0) / 0.10)
            for n, (x, y, w, h, tone, r) in enumerate(heap):
                if heap is h2 and t > go[n][1]: continue                                              # the stones are ash again and go home
                if heap is h2 and t > go[n][1] - 0.05: block(f, x, y, w, h, r, tone, ASHES); continue
                if n / len(heap) <= g: block(f, x, y, w, h, r, tone)
        for x, y, b, a, v, w, h, spin, r0, tone in st:
            z = t - b
            if z < 0: continue
            q = math.radians(a); X, Y = x + math.cos(q) * v * 0.8 * z, y + math.sin(q) * v * z + 560 * z * z
            if Y < GY + 2: k = max(0.4, 1 - 0.5 * z); block(f, X, Y, w * k, h * k, r0 + spin * z, tone)
        for x, b, a, v, life in sp:
            z = t - b
            if 0 <= z < life: q = math.radians(a); g = lambda z: (x + math.cos(q) * v * z, min(GY, GY - 6 + math.sin(q) * v * z + 300 * z * z)); u = z / life; f.line(*g(z), *g(max(0, z - 0.034)), 1.7 * (1 - 0.4 * u), 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        dust(f, t - t0, P, GY, 0.55); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(GY))


def _streak(name, t0, t1, fat, W1=150, H1=136, ox=100.0, gy=122.0, n=26, cols=(ORANGE, GOLD, WHITE)):
    T, P, d = path(name, ox, gy, 35.0 + B_WAY + STOP); out = []
    for i in range(n):
        t = t0 + i / 60; f = Frame(W1, H1); head = float(np.interp(t + 0.02, T, d)); u = min(1.0, max(0.0, (t - t1) / 0.2)); tail = 0.95 * u ** 0.8
        if head - tail > 0.06: streak(f, P, tail, head, fat * (1 - u) ** 0.7 + 0.3, ((RUST if u > 0.5 else cols[0], 1.0), (cols[1], 0.76), (cols[2] if u < 0.55 else cols[1], 0.46)))
        out.append(f)
    return out, (ox, gy)


def ruincut(): return _streak("ruincut", 1.195, 1.28, 4.6)


def maul(): return _streak("maul", 0.485, 0.59, 4.6)


if __name__ == "__main__":
    for name in ("ruin_far", "ruin_back", "ruin_front", "ruincut", "maul"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
