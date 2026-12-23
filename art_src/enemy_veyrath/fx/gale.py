"""Black Gale Wings, 60 fps, one cell = 4 rig px: python -I gale.py <out dir> [names]. Black wind drawn as ribbons that roll up at the head; the far ones go to
the back sheet, so it passes behind and before the hero.
  gale_gather                  the air drawn in round his own feet while the wings go up (0.8 s; pivot = the ground under him)
  gale_wave_back / _front      the beat's wind front: it leaves the wings, reaches the hero at 0.16 s and tears on past him (0.8 s; pivot = the hero's feet)
  twister_back / _front        the whirlwind that closes round the hero, full at 0.5 s (1.15 s; same pivot)
  gale_pull_back / _front      the air ripped back out of him towards the enemy (0.6 s; same pivot)
  downburst_back / _front      the dive lands: the floor cracks in a star, a roll of black wind runs out along it (1.2 s; same pivot)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as g  # noqa: E402
from fxkit import INK, Frame, save  # noqa: E402

OUT, FPS = g.OUT, 60.0
W0, W1, W2, W3, W4 = (33, 24, 52), (66, 47, 98), (116, 90, 158), (178, 156, 212), (238, 230, 252)
NEAR = ((INK, 1.0, 2.4), (W0, 1.0, 0.0), (W1, 0.78, 0.0), (W2, 0.5, 0.0), (W3, 0.28, 0.0), (W4, 0.1, 0.0))
FAR = ((INK, 1.0, 1.8), (W0, 1.0, 0.0), (W1, 0.55, 0.0), (W2, 0.2, 0.0))


def clamp(v): return max(0.0, min(1.0, v))


def ribbon(f, pts, w, cols, a=0.0, z=1.0):
    """A band along pts (its head last), swelling towards the head; only the part a..z of it shows."""
    n = len(pts) - 1
    wid = lambda u: 0.0 if u <= a or u >= z else w * math.sin(math.pi * ((u - a) / (z - a)) ** 1.5) ** 0.7
    for col, m, ink in cols:
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            if u1 <= a or u0 >= z or math.dist(pts[i], pts[i + 1]) < 0.1: continue
            w0, w1 = wid(u0) * m, wid(u1) * m
            if ink: w0, w1 = w0 + ink, w1 + ink
            elif max(w0, w1) < 0.5: continue
            f.line(*pts[i], *pts[i + 1], w0, w1, col)


def curl(x, y, L, r, dr, turn, wav, ph, up):
    """A gust flying towards dr: a long wavering tail, then the head rolls up into a spiral."""
    P = []
    for i in range(15): v = i / 14; P.append((x - dr * L * (1 - v), y + wav * math.sin(v * 4.4 + ph) * (1 - v * 0.5)))
    y1 = P[-1][1]
    for i in range(1, 19):
        v = i / 18; q = v * turn; R = r * (1 - 0.72 * v)
        P.append((x + dr * R * math.sin(q) , y1 - up * (r - R * math.cos(q))))
    return P


def feather(f, x, y, a, L):
    c, s = math.cos(a), math.sin(a)
    f.line(x - c * L, y - s * L, x + c * L, y + s * L, 1.6, 3.8, INK); f.line(x - c * L * 0.7, y - s * L * 0.7, x + c * L * 0.7, y + s * L * 0.7, 0.8, 2.0, W1); f.line(x, y, x + c * L * 0.7, y + s * L * 0.7, 0.6, 0.6, W3)


def gale(name, dr, x0, x1, arrive, end, seed, n):
    """dr -1: the wave (from him, at the right, to the hero and on); +1: the pull."""
    r = np.random.default_rng(seed)
    W, H, cx, gy = 330, 146, 165.0, 128.0
    rib = [(gy - 10 - 104 * (i + r.uniform(0.1, 0.9)) / n, r.uniform(0, 34), r.uniform(70, 124), r.uniform(7, 14), r.uniform(4.4, 7.0), r.uniform(2, 6), r.uniform(0, 6), r.uniform(6, 11.5), 1 if r.uniform() < 0.62 else -1) for i in range(n)]
    order = r.permutation(n)
    fe = [(r.uniform(-20, 30), gy - r.uniform(14, 112), r.uniform(0.8, 1.25), r.uniform(0, 6), r.uniform(-16, 16), r.uniform(3, 5.5)) for _ in range(20)]
    puffs = [(r.uniform(-16, 44), r.uniform(4, 10), r.uniform(0, 0.12), r.uniform(4, 22)) for _ in range(30)]
    noise = r.uniform(0, 1, (H, W))
    bk, ft = [], []
    for k in range(int(end * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        u = t / arrive
        X = cx + (x0 + (x1 - x0) * u if u < 1 else x1 + (x1 - x0) * 0.95 * (1 - math.exp(-(u - 1) * 0.95)))
        gone = clamp((t - arrive - 0.06) / (end - arrive - 0.1))
        for i in order:
            y, lag, L, R, turn, wav, ph, w, up = rib[i]
            F, cols = (b, FAR) if i % 5 < 2 else (f, NEAR)
            grow = clamp(t / 0.07)
            pts = curl(X - dr * lag, y, L * grow, R, dr, turn + 2.2 * t, wav, ph + 9 * t, up)
            ribbon(F, pts, w * (0.8 if F is b else 1.0) * (1 - 0.35 * gone), cols, a=clamp(gone * 1.25 - 0.012 * lag), z=1.0)
        for grow, up, col in ((0.0, 0, g.ASH[0]), (-1.6, 1.2, g.ASH[1]), (-3.6, 2.2, g.ASH[2])):
            for i, (lag, R, t0, rise) in enumerate(puffs):
                v = (t - t0) / 0.55
                if 0 < v < 1: g.ball(f if i % 2 else b, X - dr * (lag + 40 * v), gy + (3 if i % 2 else -3) - R * 0.4 - rise * v - up, R * (0.45 + 0.55 * min(1, v * 4)), v, noise, grow, col)
        for i, (lag, y, sp, a, w, L) in enumerate(fe):
            x = cx + x0 + (X - cx - x0) * sp - dr * lag
            if gone < 0.85: feather(f if i % 3 else b, x, y + 7 * math.sin(t * 13 + a), a + w * t, L)
        for F in (b, f): F.put(F.y > gy + 9, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, name + "_back", bk, FPS, (cx, gy)); save(OUT, name + "_front", ft, FPS, (cx, gy))


def gale_wave(): gale("gale_wave", -1, 118, 0, 0.16, 0.8, 101, 15)


def gale_pull(): gale("gale_pull", 1, -56, 34, 0.12, 0.6, 107, 11)


def helix(bk, ft, cx, gy, rad, hgt, a0, spin, t, w, span, v0, v1, sq=0.24):
    """One band of a whirlwind from height v0 to v1 (0..1); its far half goes to the back sheet."""
    n = 26
    P = []
    for i in range(n + 1):
        v = v0 + (v1 - v0) * i / n
        q = a0 + span * (v - v0) / max(1e-6, v1 - v0) + spin * t
        R = rad(v)
        P.append((cx + R * math.cos(q) + 5 * math.sin(v * 3 + t * 4) * v, gy - hgt * v + sq * R * math.sin(q), math.sin(q), i / n))
    for F, cols, near in ((bk, FAR, False), (ft, NEAR, True)):
        for col, m, ink in cols:
            for (x0, y0, s0, u0), (x1, y1, s1, u1) in zip(P, P[1:]):
                if ((s0 + s1) > 0) != near: continue
                ww = lambda u: w * math.sin(math.pi * u ** 1.3) ** 0.7
                a, b = ww(u0) * m + ink, ww(u1) * m + ink
                if not ink and max(a, b) < 0.5: continue
                F.line(x0, y0, x1, y1, a, b, col)


def twister():
    r = np.random.default_rng(113)
    W, H, cx, gy = 170, 176, 85.0, 158.0
    END, FULL = 1.15, 0.5
    bands = [((i % 13 + r.uniform(0, 0.9)) / 13, r.uniform(0, 6.28), r.uniform(10, 14), r.uniform(5, 9), r.uniform(2.6, 4.4), r.uniform(0.02, 0.09)) for i in range(26)]
    bits = [(r.uniform(0, 1), r.uniform(0, 6.28), r.uniform(9, 15), r.uniform(0.9, 1.25), r.uniform(1.8, 4.2), r.uniform(0, 6)) for _ in range(16)]
    fe = [(r.uniform(0.1, 1), r.uniform(0, 6.28), r.uniform(9, 14), r.uniform(1.0, 1.35), r.uniform(3, 5)) for _ in range(14)]
    puffs = [(r.uniform(0, 6.28), r.uniform(4, 9), r.uniform(0, 0.85), r.uniform(3, 14)) for _ in range(46)]
    noise = r.uniform(0, 1, (H, W))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        up = 1 - (1 - clamp(t / FULL)) ** 2.0
        out = clamp((t - 0.72) / (END - 0.72))
        hgt = 26 + 118 * up
        rad = lambda v: (15 + 40 * v ** 1.35) * (1.0 - 0.18 * math.sin(math.pi * clamp((t - 0.4) / 0.24))) * (1 + 0.5 * out) * (0.55 + 0.45 * up)
        for i, (v, a, sp, w, span, dv) in enumerate(bands):
            if v > 0.25 + 0.8 * up or (i * 7 % 26) / 26 < out * 1.1 - 0.05: continue
            helix(b, f, cx, gy, rad, hgt, a, sp, t, w * (0.55 + 0.45 * up) * (1 - 0.6 * out), span * (1 - 0.4 * out), v, min(1.04, v + dv))
        for i, (v, a, sp, m, z, a0) in enumerate(bits):
            q = a + sp * t; vv = (v + 0.5 * t) % 1.0
            if vv < up and out < 0.8: g.slab(f if math.sin(q) > 0 else b, cx + rad(vv) * m * math.cos(q), gy - hgt * vv + 0.24 * rad(vv) * math.sin(q), z, a0 + 9 * t, i, W2)
        for v, a, sp, m, L in fe:
            q = a + sp * t; vv = (v + 0.3 * t) % 1.0
            if vv < up and out < 0.9: feather(f if math.sin(q) > 0 else b, cx + rad(vv) * m * math.cos(q), gy - hgt * vv + 0.24 * rad(vv) * math.sin(q), q + 1.7, L)
        for grow, lift, col in ((0.0, 0, g.ASH[0]), (-1.6, 1.2, g.ASH[1]), (-3.6, 2.2, g.ASH[2])):
            for a, R, t0, rise in puffs:
                v = (t - t0) / 0.42
                if not 0 < v < 1: continue
                q = a + 7 * v; d = 46 - 24 * v
                g.ball(f if math.sin(q) > 0 else b, cx + d * math.cos(q), gy + 0.22 * d * math.sin(q) - R * 0.4 - rise * v - lift, R * min(1, v * 4), v, noise, grow, col)
        for F in (b, f): F.put(F.y > gy + 14, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "twister_back", bk, FPS, (cx, gy)); save(OUT, "twister_front", ft, FPS, (cx, gy))


def gale_gather():
    r = np.random.default_rng(127)
    W, H, cx, gy = 210, 96, 105.0, 76.0
    bands = [(r.uniform(0, 6.28), r.uniform(0, 0.4), r.uniform(4, 7.5), r.uniform(66, 96), r.uniform(1.4, 2.4)) for _ in range(13)]
    puffs = [(r.uniform(0, 6.28), r.uniform(3, 7), r.uniform(0, 0.5), r.uniform(6, 26)) for _ in range(34)]
    noise = r.uniform(0, 1, (H, W))
    fr = []
    for k in range(int(0.8 * FPS)):
        t = (k + 1) / FPS
        f = Frame(W, H)
        for grow, lift, col in ((0.0, 0, g.ASH[0]), (-1.6, 1.2, g.ASH[1]), (-3.6, 2.2, g.ASH[2])):
            for a, R, t0, rise in puffs:
                v = (t - t0) / 0.32
                if 0 < v < 1: q = a + 1.6 * v; d = 92 - 64 * v; g.ball(f, cx + d * math.cos(q), gy + 0.2 * d * math.sin(q) - rise * v * v - lift, R * min(1, v * 4), v, noise, grow, col)
        for a, t0, w, d0, sp in bands:
            v = (t - t0) / 0.38
            if not 0 < v < 1: continue
            P = []
            for i in range(17):
                s = clamp(v * 1.35 - 0.35 * (1 - i / 16)); q = a + sp * 1.5 * s; d = d0 * (1 - 0.72 * s)
                P.append((cx + d * math.cos(q), gy + 0.2 * d * math.sin(q) - 20 * s ** 2.4))
            ribbon(f, P, w * math.sin(math.pi * v) ** 0.5, NEAR if math.sin(a + sp) > 0 else FAR)
        fr.append(f)
    save(OUT, "gale_gather", fr, FPS, (cx, gy))


def downburst():
    r = np.random.default_rng(131)
    W, H, cx, gy = 270, 130, 135.0, 104.0
    END = 1.2
    arms = [(a + r.uniform(-0.15, 0.15), r.uniform(50, 86), int(r.integers(999))) for a in np.linspace(0, 2 * math.pi, 12)[:-1]]
    rolls = [(a + r.uniform(-0.1, 0.1), r.uniform(0.9, 1.1), r.uniform(8, 13), 1 if i % 2 else -1, r.uniform(4.2, 6.2)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 23)[:-1])]
    puffs = [(r.uniform(0, 6.28), r.uniform(0.8, 1.12), r.uniform(5, 11), r.uniform(0, 0.1), r.uniform(4, 16)) for _ in range(48)]
    stones = [(r.uniform(-165, -15), r.uniform(140, 370), r.uniform(2.4, 5.8), r.uniform(0, 6), r.uniform(-11, 11)) for _ in range(17)]
    fe = [(r.uniform(0, 6.28), r.uniform(60, 150), r.uniform(20, 90), r.uniform(0, 6), r.uniform(-9, 9), r.uniform(3, 5)) for _ in range(16)]
    noise = r.uniform(0, 1, (H, W))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS
        b, f = Frame(W, H), Frame(W, H)
        run, shut = clamp(t / 0.09), clamp((t - 0.8) / 0.38)
        for wide, col in ((2.6, INK), (0.0, g.PINK if t < 0.2 else g.MAG if t < 0.5 else g.VIO)):      # the star in the stones
            for a, L, seed in arms:
                q = np.random.default_rng(seed); x, y, d = cx, gy + 1, 0.0
                for j in range(6):
                    if j / 6 > run: break
                    aa = a + q.uniform(-0.5, 0.5); nx, ny = x + L / 6 * math.cos(aa), y + 0.24 * L / 6 * math.sin(aa)
                    w = (3.6 * (1 - j / 6.5)) * (1 - 0.8 * shut)
                    if col == INK or (w > 1 and shut < 0.9): b.line(x, y, nx, ny, w + wide, w * 0.8 + wide, col)
                    x, y = nx, ny
        d = 14 + 98 * (1 - (1 - clamp(t / 0.75)) ** 2.6)
        old = clamp((t - 0.24) / 0.6)
        for grow, lift, col in ((0.0, 0, g.ASH[0]), (-1.8, 1.4, g.ASH[1]), (-4.0, 2.6, g.ASH[2])):
            for a, m, R, t0, rise in puffs:
                v = (t - t0) / 0.75
                if 0 < v < 1: g.ball(f if math.sin(a) > 0 else b, cx + d * m * 0.92 * math.cos(a), gy + 0.22 * d * m * math.sin(a) - R * 0.4 - rise * v - lift, R * (0.4 + 0.6 * min(1, v * 5)), v, noise, grow, col)
        for a, m, R, up, turn in sorted(rolls, key=lambda q: math.sin(q[0])):       # the roll of wind: a ring of curling heads
            near = math.sin(a) > 0
            sg = 1 if math.cos(a) > 0 else -1
            x, y = cx + d * m * math.cos(a), gy + 0.22 * d * m * math.sin(a) - 4
            pts = curl(x, y, (10 + 0.36 * d) * abs(math.cos(a)) + 7, R * (0.6 + 0.4 * clamp(t / 0.12)), sg, turn + 5 * t, 2.0, a, 1)
            if old < 1: ribbon(f if near else b, pts, (8.5 if near else 6.0) * (1 - 0.5 * old), NEAR if near else FAR, a=old * 0.92)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = cx + v * t * math.cos(q) * 0.8, gy + 3 + v * t * math.sin(q) + 540 * t * t
            if y < gy + 9: g.slab(f if i % 2 else b, x, y, z, a0 + w * t, i, g.PINK if t < 0.16 else g.MAG if t < 0.34 else g.VIO)
        for i, (a, v, h, a0, w, L) in enumerate(fe):
            u = clamp(t / 1.1); e = 1 - (1 - u) ** 2
            if u < 0.95 and not (u > 0.75 and k % 2): feather(f if i % 2 else b, cx + v * 0.75 * e * math.cos(a), gy - h * math.sin(math.pi * min(1, u * 1.15)) + 0.2 * v * e * math.sin(a), a0 + w * t, L)
        for F in (b, f): F.put(F.y > gy + 24, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "downburst_back", bk, FPS, (cx, gy)); save(OUT, "downburst_front", ft, FPS, (cx, gy))


if __name__ == "__main__":
    for n in sys.argv[2:] or ["gale_gather", "gale_wave", "twister", "gale_pull", "downburst"]: globals()[n]()
