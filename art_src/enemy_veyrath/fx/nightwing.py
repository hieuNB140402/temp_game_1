"""Torn-Wing Nightfall, redone in black smoke and the dead (2026-12-27), 60 fps, px 4.96: python -I nightwing.py <rig dir> <out dir> [names]. The night is his own wings (great.py, VeyrathWings); no sun, no eclipse.
  ne_knot              what the gem throws: a knot of the dead clutching each other, flying left (0.4 s loop; pivot = its middle)
  ne_burst_back/_front it bursts where he stood: they fly apart in jets of soot (1.0 s; pivot = the hero's feet, as below)
  ne_2 3 5 6           the scythe's cuts (reaper.cut); pivot = the rig point "base"
  ne_hit2 3 4 5_*      what each takes out of him (wronged.hit)
  ne_quills_back/_front black quills hurled in from his wings: they stand in the floor round him and go to ash (they land LEAD s in; 1.35 s)
  ne_rent_back/_front  the night is torn open from the sky to the floor; those behind it press out (1.1 s)
  ne_pillar_back/_front it lands: the dead pour up out of the floor round him (1.3 s)
  ne_souls             the finisher shakes them out of the great wings, with torn feathers (1.15 s; pivot = his back)"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import wronged  # noqa: E402
from blackwind import Flock, feather  # noqa: E402
from fxkit import Frame, save  # noqa: E402
from reaper import ONLY, OUT, cut  # noqa: E402
from shroud import EDGE, FPS, RIM, SOOT, VOID, Air, arm, face, paint  # noqa: E402

LEAD = 0.3


def knot():
    W, H, cx, cy = 140, 92, 46, 46; A = Air(W, H, 201, None, up=-4.0, curl=17.0, thin=1.7, drag=1.1, stir=40.0); fr = []; C = [(-7, -5, 12.0, 0.0), (5, -9, 10.5, 1.6), (4, 7, 11.5, 3.2), (-6, 8, 9.5, 4.7), (15, 0, 10.0, 5.5)]
    for k in range(16 + 24):
        t = k / FPS; q = (k - 16) / 24 * 2 * math.pi
        for i in range(6): A.blow(cx + 4 + 3 * i, cy + (11 - i) * math.sin(i * 2.4 + t * 40), 5.4 - 0.5 * i, 1.15, 330, 90 * math.sin(i * 1.7 + t * 31), 1.0)
        A.step(); A.d *= np.clip((W - 2 - A.x) / 30, 0, 1) ** 0.4
        if k < 16: continue
        f = Frame(W, H); paint(f, A, bite=0.06)
        for i, (x, y, z, ph) in enumerate(sorted(C, key=lambda c: -c[0])):
            X, Y = cx + x + 1.6 * math.sin(q + ph), cy + y + 1.6 * math.cos(q + ph); s = 1 if y < 0 else -1; g = math.pi + 0.45 * s * (0.4 + 0.6 * (i % 2)) + 0.15 * math.sin(q + ph); arm(f, X + 6, Y + 2 * s, g + 0.35 * s + 0.12 * math.sin(q + ph), z * 2.5, 0.3 * s, 2.4, 0.35, 0 if x < 10 else 1, None, s, seed=200 + i); face(f, X, Y, z, g, 0.6 + 0.2 * math.sin(2 * q + ph), 0 if x < 10 else 1, 1.35, None, s)
        fr.append(f)
    save(OUT, "ne_knot", fr, FPS, (cx, cy), True)


def flung(f, x, y, z, g, dim, only, seed, s, t):
    arm(f, x - 5 * math.cos(g), y - 5 * math.sin(g) + 3, g + 0.75 * s, z * 2.4, 0.3, 2.4, 0.15, dim, only, s, seed=seed); face(f, x, y, z, g + 0.12 * math.sin(t * 14 + seed), 0.6 + 0.15 * math.sin(t * 25 + seed), dim, 1.4, only, s)


def burst():
    W, H, cx, gy = 220, 158, 110, 134; r = np.random.default_rng(211); A, C = Air(W, H, 211, gy + 1, up=-40.0, curl=17.0, thin=1.1, drag=1.5, stir=38.0), Air(W, H, 213, gy + 8, up=-20.0, curl=16.0, thin=2.0, drag=1.8, stir=36.0); bk, ft = [], []
    jets = [(a + r.uniform(-0.1, 0.1), r.uniform(0.7, 1.15)) for a in np.linspace(-3.3, 0.15, 10)]; heads = [(-3.0, 0.0, 12.0, 70), (-2.35, 0.02, 13.0, 66), (-1.62, 0.04, 12.0, 60), (-0.9, 0.015, 12.5, 66), (-0.2, 0.03, 11.5, 70)]
    for k in range(60):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        if t < 0.16:
            for a, g in jets: R = 10 + 400 * g * t * (1 - 1.6 * t); A.blow(cx + R * math.cos(a), gy - 40 + R * math.sin(a) * 0.9, 7.8 - 24 * t, 1.4, 560 * g * math.cos(a), 500 * g * math.sin(a), 1.0)
            for s in (-1, 1): C.blow(cx + s * (10 + 330 * t), gy + 4, 4.4, 1.2, s * 430, -30, 1.1)
        A.step(); C.step(); on = paint(b, A, bite=max(0.0, (t - 0.28) / 0.68) * 1.25); wide = nd.binary_dilation(on, iterations=4)
        for i, (a, t0, z, far) in enumerate(heads):
            u = (t - t0) / 0.66
            if 0 < u < 0.88: R = 8 + far * (1 - (1 - u) ** 2.3); flung(b, cx + R * math.cos(a), gy - 42 + R * math.sin(a) * 0.9 - 6 * u, z * min(1, 0.6 + 3 * u), a, 0 if u < 0.45 else 1 if u < 0.7 else 2, None if u < 0.5 else wide, 210 + i, 1 if i % 2 else -1, t)
        paint(f, C, bite=max(0.0, (t - 0.08) / 0.6) * 1.25)
        for g in (b, f): g.put(g.y > gy + 14, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "ne_burst_back", bk, FPS, (cx, gy)); save(OUT, "ne_burst_front", ft, FPS, (cx, gy))


def hits(n, a, seed, name):
    keep = wronged.save; wronged.save = lambda out, m, *q, **w: keep(out, m.replace("vf_hit%d" % n, name), *q, **w); wronged.hit(n, a, seed); wronged.save = keep


def quills():
    W, H, cx, gy = 214, 176, 70, 152; L = 1.35; r = np.random.default_rng(231); A, C = Air(W, H, 231, gy + 2, up=-26.0, curl=14.0, thin=2.4, drag=2.0, stir=28.0), Air(W, H, 233, gy + 10, up=-20.0, curl=14.0, thin=2.6, drag=2.2, stir=26.0); bk, ft = [], []
    Q = [(r.uniform(-50, 62), r.uniform(-9, -1), LEAD + r.uniform(-0.06, 0.07), r.uniform(30, 43), r.uniform(-1.12, -0.80), 0) for _ in range(13)] + [(x, r.uniform(4, 11), LEAD + r.uniform(-0.05, 0.08), r.uniform(24, 32), r.uniform(-1.12, -0.82), 1) for x in (-44, -27, 24, 41, 58)]; Q.sort(key=lambda q: q[1])
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        for i, (x, y, t1, z, g, near) in enumerate(Q):                                        # g: the way it comes, from the upper right; quill first
            G, air = (f, C) if near else (b, A); dx, dy = -math.cos(g), -math.sin(g); gone = (t - 0.88 - 0.02 * (i % 7)) / 0.24
            if t < t1 - 0.17 or gone > 1: continue
            d = max(0.0, t1 - t) * 760; stuck = t >= t1; shiver = 0.10 * math.sin((t - t1) * 80) * math.exp(-(t - t1) * 13) if stuck else 0.0; a = math.atan2(-dy, -dx) + shiver; tipx, tipy = cx + x - dx * d, gy + y - dy * d
            if d > 0: G.line(tipx - dx * z, tipy - dy * z, tipx - dx * (z + 24), tipy - dy * (z + 24), 1.4, 0.5, RIM)
            T = Frame(W, H); feather(T, tipx + math.cos(a) * z * 0.42, tipy + math.sin(a) * z * 0.42, a, z, 0.95, True); T.line(tipx, tipy, tipx + math.cos(a) * z * 0.22, tipy + math.sin(a) * z * 0.22, 1.0, 1.4, (170, 150, 138)); m = T.a[..., 3] > 0; T.a[m, :3] = np.minimum(T.a[m, :3].astype(int) * 3 // 2 + np.array((14, 10, 18)) * (T.a[m, :3].sum(-1) > 45)[:, None], 230).astype(np.uint8)      # they fly in the dark: a tone lighter than the feathers by day
            if stuck: m &= T.y < gy + y + 1
            if gone > 0: m &= r.uniform(0, 1, m.shape) > gone; air.blow(tipx + math.cos(a) * z * 0.4, tipy + math.sin(a) * z * 0.4, 1.8, 0.35, 10, -60, 1.2)
            G.a[m] = T.a[m]
            if stuck and t - t1 < 0.05: air.blow(tipx, gy + y - 1, 2.8, 1.1, 60 if i % 2 else -80, -110, 1.1)
        A.step(); C.step(); q = Frame(W, H); paint(q, A, bite=0.1 + max(0.0, (t - 1.05) / 0.28)); m = (q.a[..., 3] > 0) & (b.a[..., 3] == 0); b.a[m] = q.a[m]; paint(f, C, bite=0.1 + max(0.0, (t - 1.05) / 0.28)); bk.append(b); ft.append(f)
    save(OUT, "ne_quills_back", bk, FPS, (cx, gy)); save(OUT, "ne_quills_front", ft, FPS, (cx, gy))


def rent():
    W, H, cx, gy = 140, 200, 70, 178; L = 1.1; r = np.random.default_rng(241); A, C = (Air(W, H, q, gy + 2, up=-14.0, curl=17.0, thin=1.7, drag=1.7, stir=36.0) for q in (241, 243)); bk, ft = [], []; n = 40; ys = np.linspace(0, gy + 2, n); mid = cx + 5 * np.cumsum(r.uniform(-1, 1, n)) * 0.35; mid += (cx - mid[-1]) * np.linspace(0, 1, n); lj, rj = r.uniform(0.55, 1.35, n), r.uniform(0.55, 1.35, n)
    crowd = [(r.uniform(-9, 9), y, r.uniform(9.5, 13), r.uniform(0, 6)) for y in (30, 74, 112, 148)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); run = min(1.0, t / 0.055); op = (1 - (1 - min(1, max(0, t - 0.02) / 0.14)) ** 2.5) * (1 - max(0.0, (t - 0.74) / 0.3) ** 1.7); m = np.interp(b.y, ys, mid); prof = np.interp(b.y / gy, (0, 0.12, 0.45, 0.8, 1.0), (0.5, 0.9, 1.0, 0.85, 0.45)); wl, wr = (1.0 + 19 * op * prof * np.interp(b.y, ys, j) for j in (lj, rj)); u = b.x - m; hole = (u > -wl) & (u < wr) & (b.y < run * (gy + 2)) & (b.y < gy + 1)
        if t > 1.03: hole[:] = False
        if 0.03 < t < 0.7:
            for y in range(10, gy, 14): s = 1 if (y // 14) % 2 else -1; q = (A if (y // 14) % 3 else C); q.blow(np.interp(y, ys, mid) + s * (17 * op * 0.7), y, 3.4, 0.95, s * (250 if t < 0.2 else 90), -30, 1.0)
        A.step(); C.step(); paint(b, A, bite=max(0.0, (t - 0.55) / 0.5) * 1.25)
        ring = nd.binary_dilation(hole, iterations=2) & ~hole & (b.y < gy + 1); b.put(ring, VOID); b.put(nd.binary_dilation(hole) & ~hole & (b.y < gy + 1), EDGE[1] if t < 0.12 else EDGE[0] if t < 0.32 else (98, 58, 122)); b.put(hole, VOID)
        for i, (x, y, z, ph) in enumerate(crowd):                                              # they press against the edges from behind
            if op > 0.35: s = 1 if i % 2 else -1; X = np.interp(y, ys, mid) + x * op + 1.5 * math.sin(t * 13 + ph); Y = y + 2 * math.sin(t * 9 + ph) + 10 * t; arm(b, X, Y + 4, (0.0 if s > 0 else math.pi) - 0.5 * s + 0.2 * math.sin(t * 12 + ph), 25 * op, 0.3, 2.4, 0.45, 0 if i % 3 else 1, None, s, seed=240 + i) if i != 1 else None; face(b, X, Y, z, -math.pi / 2 + 0.4 * math.sin(ph), 0.6 + 0.2 * math.sin(t * 24 + ph), i % 2, 1.35, hole, s)
        paint(f, C, bite=max(0.0, (t - 0.4) / 0.5) * 1.3)
        if t < 0.05:
            for y0, y1 in zip(range(0, int(run * gy), 6), range(6, int(run * gy) + 6, 6)): f.line(np.interp(y0, ys, mid), y0, np.interp(y1, ys, mid), y1, 1.8, 1.8, EDGE[2])
        for g in (b, f): g.put(g.y > gy + 4, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "ne_rent_back", bk, FPS, (cx, gy)); save(OUT, "ne_rent_front", ft, FPS, (cx, gy))


def pillar():
    W, H, cx, gy = 196, 190, 98, 168; L = 1.3; r = np.random.default_rng(251); A, C = (Air(W, H, q, gy + 4, up=-95.0, curl=15.0, thin=2.1, drag=2.6, stir=30.0) for q in (251, 253)); bk, ft = [], []; dead = [(i * 2.4, 0.10 + 0.08 * i, 12.5 + 1.5 * (i % 3 == 0), 27 + 5 * (i % 3), 112 - 13 * (i % 3)) for i in range(6)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        if t < 0.5:
            for i in range(9): a = i * 0.7 + t * 9; z = math.sin(a); (A if z < 0.45 else C).blow(cx + 27 * math.cos(a), gy - 3 + 3 * z, 4.6 if z < 0.45 else 2.8, 1.15, -50 * math.sin(a), -560 + 330 * t, 0.9)
        if t < 0.1: [C.blow(cx + s * (22 + 300 * t), gy + 5, 4.4, 1.2, s * 400, -26, 1.0) for s in (-1, 1)]
        A.step(); C.step(); bite = max(0.0, (t - 0.48) / 0.55) * 1.25; on, onf = paint(b, A, bite=bite), paint(f, C, bite=min(1.3, bite * 1.2 + 0.05))
        for i, (a0, t0, z, R, top) in enumerate(dead):
            u = (t - t0) / 0.72
            if not 0 < u < 0.94: continue
            a = a0 + 3.4 * u; near = math.sin(a) > 0.55 and u < 0.5; g, m = (f, onf) if near else (b, on); x = cx + R * (1 - 0.35 * u) * math.cos(a); y = gy - 4 - top * (1 - (1 - u) ** 1.7); dim = 0 if u < 0.6 else 1 if u < 0.8 else 2; only = (g.y < gy + 4) if u < 0.65 else nd.binary_dilation(m, iterations=4); s = 1 if i % 2 else -1; q = -math.pi / 2 + 0.35 * math.sin(a * 1.3)
            for w in (-1, 1): arm(g, x + 4 * w, y + 5, q + 0.42 * w, z * 2.5, 0.3, 2.4, 0.2, dim, only, w, seed=250 + 2 * i + w)
            face(g, x, y, z, q, 0.6 + 0.2 * math.sin(t * 25 + i), dim, 1.4, only, s)
        for g in (b, f): g.put(g.y > gy + 13, (0, 0, 0), 0)
        bk.append(b); ft.append(f)
    save(OUT, "ne_pillar_back", bk, FPS, (cx, gy)); save(OUT, "ne_pillar_front", ft, FPS, (cx, gy))


def souls():
    W, H, cx, cy = 300, 210, 150, 126; r = np.random.default_rng(261); A = Air(W, H, 261, None, up=-16.0, curl=16.0, thin=1.6, drag=1.2, stir=34.0); fr = []; F = Flock(26, r, (7.0, 14.0)); S = []
    for i in range(6): a = -2.75 + 2.45 * i / 5 + r.uniform(-0.08, 0.08); S.append((a, r.uniform(22, 48), r.uniform(88, 122), r.uniform(10.5, 13.0), r.uniform(0, 0.10)))
    for i in range(26): a = r.uniform(-3.1, 0.1); R = r.uniform(20, 70); F.set(i, cx + R * math.cos(a), cy - 10 + 0.8 * R * math.sin(a), 210 * math.cos(a) * r.uniform(0.4, 1.2), 170 * math.sin(a) - 30)
    for k in range(69):
        t = k / FPS; f = Frame(W, H); pos = []
        for a, R0, R1, z, t0 in S:
            u = (t - t0) / 0.86
            if u > 0: R = R0 + (R1 - R0) * (1 - (1 - min(1, u)) ** 2.2); x, y = cx + R * math.cos(a), cy - 6 + 0.80 * R * math.sin(a) - 8 * u; pos.append((u, x, y, z, a)); A.blow(x - 8 * math.cos(a), y - 6 * math.sin(a), 5.0 * (1 - 0.6 * u), 1.05, 160 * math.cos(a) * (1 - u), 130 * math.sin(a) * (1 - u), 0.9) if u < 0.7 else None
        A.step(); F.step(A, fall=70.0); on = paint(f, A, bite=max(0.0, (t - 0.62) / 0.5) * 1.25); wide = nd.binary_dilation(on, iterations=4)
        for i, (u, x, y, z, a) in enumerate(pos):
            if u < 0.93: flung(f, x, y, z * min(1, 0.6 + 3 * u), a, 0 if u < 0.55 else 1 if u < 0.78 else 2, None if u < 0.6 else wide, 260 + i, 1 if i % 2 else -1, t)
        F.draw(f, t, keep=1.0 if t < 0.6 else max(0.0, 1 - (t - 0.6) / 0.5)); fr.append(f)
    save(OUT, "ne_souls", fr, FPS, (cx, cy))


JOBS = {"ne_knot": knot, "ne_burst": burst, "ne_2": lambda: cut("ne_2", "atk_nightfall_2", -0.07, 0.05, 0.08, 0.36, 259, [(0.3, 0.4, 10.5, "face"), (0.6, 0.2, 31, "arm")]), "ne_3": lambda: cut("ne_3", "atk_nightfall_3", -0.05, 0.11, 0.06, 0.38, 261, [(0.3, 0.3, 11.0, "face"), (0.7, 0.1, 31, "arm"), (0.85, 0.4, 10.0, "face")], up=-30.0),
        "ne_5": lambda: cut("ne_5", "atk_nightfall_5", -0.085, 0.10, 0.09, 0.38, 267, [(0.35, 0.3, 11.0, "face"), (0.7, 0.1, 32, "arm")]), "ne_6": lambda: cut("ne_6", "atk_nightfall_6", -0.10, 0.045, 0.11, 0.46, 271, [(0.25, 0.2, 12.0, "face"), (0.45, 0.5, 33, "arm"), (0.62, 0.3, 12.5, "face"), (0.85, 0.1, 35, "arm")], hot=1.4),
        "ne_hit2": lambda: hits(2, 128, 411, "ne_hit2"), "ne_hit3": lambda: hits(3, -70, 413, "ne_hit3"), "ne_hit4": lambda: hits(1, 160, 415, "ne_hit4"), "ne_quills": quills, "ne_rent": rent, "ne_pillar": pillar, "ne_souls": souls}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
