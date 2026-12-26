"""A Missed Beat in real coal and ash (2026-12-27): python -I beat.py <rig dir> <out dir> [names]. 60 fps, px 4.96. Pivots: the hero's feet; the gashes: his chest. Clock: 0 = the blow.
  cb_husk              he is gone: what stands there is him in ash; the glow dies in its cracks and it runs down into a heap (from GONE)
  cb_pass              where he went, ash is dragged along behind him (from GONE)
  cb_seam              the cut that has not opened yet: a seam in the air that smoulders like the edge of paper, sheds ash, and brightens (from GONE + 0.02)
  cb_split_back/_front the seam splits like a log in the fire: a jagged gap, slabs of coal thrown off its two sides, then it chokes on its own ash
  cb_burn_1            on him: burnt through, the cracks run out over him, go dark and peel off as flakes
  cb_haul              the scythe dragged home: the ash that is torn along behind the blade itself, coals knocked out of it
  cb_burn_2            on him: torn open towards the scythe, coals and light pulled out after it
  cb_leave, cb_home    he falls to ash behind the hero; at home the heap runs up again into him"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))

from blade import Blade, figure  # noqa: E402  (it also puts the rig tools on the path)
import azkarn_miss as mv  # noqa: E402
from cinder import ASHES, FPS, HOT, PITCH, PLATE, Embers, Fissure, Statue, clamp, field, glow, lump, out3, soot  # noqa: E402
from kit import Frame, save  # noqa: E402
from shroud import Air  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); HOME = 561.6 / 4.96
A, B = (40.0, -80.0), (-40.0, -4.0)


def husk(name, clipt, x0, ring=None, gather=False, clip="atk_miss_1", dur=0.44, hold=0.10, seed=2):
    a, g = figure(RIG, clip, clipt, *([ring] if ring else [])); H, W = a.shape[:2]; foot = int(g[1]); S = Statue(a, foot, seed, wind=14.0); air = Air(W, H, seed, foot, up=-16.0, curl=12.0, thin=2.2, drag=1.8, stir=26.0); E = Embers(seed + 1); fr = []; r = np.random.default_rng(seed); ys, xs = np.nonzero(S.m); n = int((hold + dur + 0.42) * FPS)
    for k in range(n):
        t = k / FPS - hold; f = Frame(W, H); heat = 1.0 if k < 2 else 0.86 * math.exp(-(t + hold) * 4.2)
        u = t / dur
        if 0 < u < 1.0:
            line = np.nonzero(S.m & (np.abs(S.t0 - u) < 0.03))
            if len(line[0]):
                for i in r.integers(0, len(line[0]), 3): air.blow(line[1][i], line[0][i], 3.2, 0.62, r.uniform(-20, 40), 40, 1.0)
                for i in r.integers(0, len(line[0]), 2): E.add(line[1][i], line[0][i], r.uniform(-26, 40), r.uniform(-50, 0), r.uniform(0.15, 0.4), 1.0, 0.3, 40.0)
        if 0.25 < u < 1.3: [air.blow(g[0] + s * (6 + 22 * u), foot - 1, 3.0, 0.7, s * 90, -14, 1.0) for s in (-1, 1)]
        air.step(); E.step(air, foot); soot(f, air, bite=max(0.0, (u - 0.8) * 1.1)); S.draw(f, t, dur, heat, sink=clamp((t - dur - 0.08) / 0.34)); E.draw(f); fr.append(f)
    if gather:      # the same, run backwards, quicker, and then he is there: only a breath of ash falls off him
        fr = [fr[int(i)] for i in np.linspace(n - 14, int(hold * FPS) - 2, 15)]; c = Air(W, H, seed + 5, foot, up=-10.0, curl=12.0, thin=2.6, drag=1.6, stir=30.0); em = nd.binary_dilation(S.m) & ~S.m; yy, xx = np.nonzero(em); D = Embers(seed + 9)
        for i in r.integers(0, len(yy), 34): D.add(xx[i], yy[i], r.uniform(-60, 60), r.uniform(-50, 20), r.uniform(0.08, 0.35), 1.0, 0.4, 90.0)
        for k in range(34):
            f = Frame(W, H)
            if k < 5: [c.blow(xx[i], yy[i], 2.8, 0.7, r.uniform(-90, 90), r.uniform(-40, 50), 1.0) for i in r.integers(0, len(yy), 14)]
            c.step(); D.step(c, foot); soot(f, c, bite=k / 26); D.draw(f); fr.append(f)
    save(OUT, name, fr, (g[0] - x0, g[1]))


LANES = [(-57, 0.3), (-44, 0.8), (-36, 0.95), (-24, 0.5), (-10, 0.3)]      # his robe, his arms, his crown: each drags its own streak


def passed():
    W, H, ox, oy = 176, 92, 46, 78; r = np.random.default_rng(8); air = Air(W, H, 8, oy + 1, up=-8.0, curl=7.0, thin=4.2, drag=1.6, stir=16.0); E = Embers(9); fr = []; x1, x0 = HOME - 8, -30.0
    for k in range(42):
        t = k / FPS; f = Frame(W, H); a, b = x1 + (x0 - x1) * clamp(t / 0.045), x1 + (x0 - x1) * clamp((t + 1 / FPS) / 0.045)
        if t < 0.05:
            for x in np.arange(b, a, 2.4):
                for y, w in LANES:
                    if r.random() < w: air.blow(x + ox, y + oy + r.normal(0, 0.8), r.uniform(1.2, 2.2), r.uniform(0.55, 1.0), r.uniform(-620, -380), r.uniform(-10, 10), 1.3)
                y = r.choice([l[0] for l in LANES]); air.blow(x + ox, oy - 3, 2.6, 0.8, -300, -30, 1.1) if r.random() < 0.6 else None; E.burst(x + ox, y + oy, 1 if r.random() < 0.7 else 0, 300, math.pi, 0.35, (0.12, 0.4), fall=40.0)
        air.step(); E.step(air, oy); soot(f, air, bite=max(0.0, (t - 0.18) / 0.4)); E.draw(f); fr.append(f)
    save(OUT, "cb_pass", fr, (ox, oy))


def seam():
    W, H, ox, oy = 112, 100, 56, 90; r = np.random.default_rng(12); F = Fissure(A, B, 31, 1.0, jag=2.6, step=6.0, twigs=0); P = F.pts + (ox, oy); E = Embers(13); air = Air(W, H, 14, oy, up=-14.0, curl=9.0, thin=2.6, drag=2.0, stir=16.0); fr = []
    for k in range(34):
        t = -0.52 + k / FPS; f = Frame(W, H); run = out3((t + 0.52) / 0.07); near = clamp((t + 0.17) / 0.17); sag = 1.6 * math.sin(t * 60) * near
        for i in range(len(P) - 1):
            if F.u[i] > run: break
            p, q = P[i].copy(), P[i + 1].copy(); z = math.sin(math.pi * (F.u[i] + F.u[i + 1]) / 2); p[1] += sag * math.sin(9 * F.u[i]); q[1] += sag * math.sin(9 * F.u[i + 1]); h = 0.34 + 0.22 * math.sin(i * 2.1 + t * 17) + 0.5 * near + (0.4 if t < -0.45 else 0)
            f.line(*p, *q, 2.6 + 1.8 * near, 2.6 + 1.8 * near, PITCH); f.line(*p, *q, 1.0 + 0.9 * near * z, 1.0 + 0.9 * near * z, glow(clamp(h)) or HOT[0])
            if r.random() < 0.10 + 0.25 * near: E.add(*(p + (q - p) * r.random()), r.uniform(-10, 10), r.uniform(-14, 6), r.uniform(0.08, 0.25), 1.0, 0.35, 60.0)
        for _ in range(2): i = r.integers(0, len(P)); air.blow(P[i][0], P[i][1], 1.9, 0.45, r.uniform(-8, 8), -20, 1.0) if F.u[i] < run else None
        air.step(); E.step(air, oy); T = Frame(W, H); soot(T, air); m = (T.a[..., 3] > 0) & (f.a[..., 3] == 0); f.a[m] = T.a[m]; E.draw(f); fr.append(f)
    save(OUT, "cb_seam", fr, (ox, oy))


def split():
    W, H, ox, oy = 184, 150, 92, 124; r = np.random.default_rng(21); F = Fissure((A[0] + 7, A[1] - 8), (B[0] - 9, B[1] + 2), 47, 7.5, jag=8.0, step=13.0, twigs=9, twig=30.0); F.pts = F.pts + (ox, oy); F.tw = [(u, p + (ox, oy), m + (ox, oy), e + (ox, oy), g) for u, p, m, e, g in F.tw]; G = field(5, H, W, 1.8); bk, ft = [], []
    air, fog = Air(W, H, 22, oy + 2, up=-34.0, curl=15.0, thin=1.8, drag=1.7, stir=32.0), Air(W, H, 23, oy + 9, up=-14.0, curl=13.0, thin=2.6, drag=2.0, stir=28.0); E, N = Embers(24), Embers(25); S = []
    for i in range(30):      # slabs broken off both lips
        u = (i + 0.5) / 30; j = int(u * (len(F.pts) - 1)); s = 1 if i % 2 else -1; p = F.pts[j] + (F.pts[min(len(F.pts) - 1, j + 1)] - F.pts[j]) * (u * (len(F.pts) - 1) - j); v = r.uniform(50, 190) * (0.5 + math.sin(math.pi * u)); S.append((p + F.q * s * 4, F.q * s * v + F.d * r.uniform(-50, 50) + (0, -30), r.uniform(2.2, 5.6) * (0.6 + 0.6 * math.sin(math.pi * u)), r.uniform(0, 6), r.uniform(-11, 11), i, r.uniform(0.35, 0.62), i % 4 == 0))
    for k in range(50):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); op = out3((t + 0.014) / 0.05) * (1 - clamp((t - 0.12) / 0.30) ** 1.4); heat = 1.0 * math.exp(-max(0.0, t - 0.03) * 5.2)
        if t < 0.09:
            for i in range(1, len(F.pts) - 1):
                for s in (-1, 1): q = F.pts[i] + F.q * s * (3 + 130 * t); air.blow(*q, 4.6, 1.15, *(F.q * s * 260 + r.uniform(-60, 60, 2)), 1.1)
                E.burst(*F.pts[i], 3, 330, math.atan2(F.q[1], F.q[0]) + (0 if r.random() < 0.5 else math.pi), 0.5, (0.18, 0.6)); N.burst(*F.pts[i], 1, 260, r.uniform(0, 6.3), 0.6, (0.2, 0.5))
            for s in (-1, 1): fog.blow(ox + s * (8 + 260 * t), oy + 5, 3.4, 0.9, s * 260, -24, 1.0)
        elif t < 0.34:
            for i in r.integers(1, len(F.pts) - 1, 2): air.blow(*F.pts[i], 3.6, 0.95, r.uniform(-30, 30), -60, 1.0)
        air.step(); fog.step(); E.step(air, oy + 2); N.step(air, oy + 8); soot(b, air, bite=max(0.0, (t - 0.34) / 0.44) * 1.2)
        if op > 0.03:
            g, along = F.sdf(b, 1.0, op); g = g + 1.5 * G * (op > 0.3); lip = (g > -2.4 - 1.2 * (G > 0.4)) & (g <= 0); b.put(lip, PITCH); b.put(lip & (G > 0.2), PLATE); b.put(lip & (g > -1.1), glow(heat * 0.8) or PITCH); F.fill(b, g, heat, G)
            F.twigs(b, out3(t / 0.09), PITCH, 2.4); F.twigs(b, out3(t / 0.09), glow(heat * 0.85) or PITCH, 1.0)
        for p, v, R, a, w, i, life, near in S:
            u = t / life
            if u < 1: q = p + v * t * (1 - 0.35 * u) + (0, 230 * t * t); down = q[1] > oy + (7 if near else 1); q[1] = min(q[1], oy + (7 if near else 1)); lump(f if near else b, *q, R * (1 - 0.35 * max(0, u - 0.6) / 0.4), a + (w * t if not down else w * 0.3), clamp(1.05 - 1.7 * u), i + 40)
        soot(f, fog, bite=max(0.0, (t - 0.25) / 0.45) * 1.2); E.draw(b); N.draw(f)
        if t < 0.018: g, _ = F.sdf(b, 1.0, 0.75); b.put(g > 0, HOT[4])
        bk.append(b); ft.append(f)
    save(OUT, "cb_split_back", bk, (ox, oy)); save(OUT, "cb_split_front", ft, (ox, oy))


def burn_1():
    W, H = 104, 104; o = np.array([52.0, 52.0]); r = np.random.default_rng(33); F = Fissure(o + (19, -25), o + (-18, 24), 35, 2.6, jag=4.5, step=7.0, twigs=9, twig=17.0); G, Q = field(36, H, W, 1.5), field(37, H, W, 3.2); air = Air(W, H, 38, None, up=-46.0, curl=12.0, thin=2.4, drag=2.0, stir=26.0); E = Embers(39); fr = []
    for k in range(44):
        t = (k + 0.5) / FPS; f = Frame(W, H); heat = math.exp(-max(0.0, t - 0.04) * 5.0); op = out3(t / 0.045) * (1 - 0.6 * clamp((t - 0.2) / 0.4)); gone = clamp((t - 0.24) / 0.42)
        g, al = F.sdf(f, 1.0, op); tp = np.sin(np.pi * np.clip(al, 0, 1)) ** 0.8; burnt = (g > (-4.6 * out3(t / 0.12) - 2.0 * Q - 1.5 * G) * tp - 0.4) & (g > -13) & (Q * 0.32 + 0.5 > gone * 1.25); hem = burnt & ~nd.binary_erosion(burnt, iterations=1)
        f.put(burnt, PITCH); f.put(burnt & (G > 0.55), PLATE); f.put(burnt & (G > 1.3), ASHES[0]); f.put(hem, glow(0.75 * heat + 0.22 * (gone > 0) * (1 - gone)) or PLATE)
        if gone < 0.9: F.twigs(f, out3(t / 0.08), glow(heat * 0.9) or PITCH, 1.0); F.fill(f, g, heat * (1 - gone * 0.4), G, burnt | (gone < 0.05))
        if t < 0.05: [E.burst(*(F.pts[i]), 4, 250, -0.75, 1.0, (0.15, 0.45)) for i in range(1, len(F.pts) - 1)]
        if 0.18 < t < 0.55:
            yy, xx = np.nonzero(hem)
            if len(yy): [E.add(xx[i], yy[i], r.uniform(-14, 14), r.uniform(-46, -16), 0.05, 1.0, 0.36, 0.0) for i in r.integers(0, len(yy), 2)]; i = r.integers(0, len(yy)); air.blow(xx[i], yy[i], 2.6, 0.6, 0, -34, 1.0)
        air.step(); E.step(air); T = Frame(W, H); soot(T, air); m = (T.a[..., 3] > 0) & (f.a[..., 3] == 0); f.a[m] = T.a[m]; E.draw(f); fr.append(f)
    save(OUT, "cb_burn_1", fr, tuple(o))


def haul():
    b = Blade(RIG, "atk_miss_2", mv.PATH2); W, H, ox, oy = 206, 150, 128, 132; r = np.random.default_rng(4); air = Air(W, H, 41, oy + 2, up=-18.0, curl=16.0, thin=2.0, drag=1.9, stir=34.0); E = Embers(42); fr = []; T0, T1 = -0.07, 0.185; P = lambda t, n: np.array(b.at(float(t), n)) + (ox, oy); C = []
    for k in range(54):
        t = T0 + k / FPS; f = Frame(W, H)
        for s in (t - 0.012, t - 0.006, t):
            if T0 <= s <= T1:
                a0, a1, v0, v1 = P(s, "spear"), P(s, "blade_tip"), P(s - 0.008, "spear"), P(s - 0.008, "blade_tip")
                for u in np.linspace(0.05, 0.95, 6): q = a0 + (a1 - a0) * u; v = (q - (v0 + (v1 - v0) * u)) / 0.008; n = min(1.0, np.hypot(*v) / 300); air.blow(*q, 2.9, 1.05 * n, *(np.clip(v, -650, 650) * 0.5), 1.3); (E.add(*q, *(np.clip(v, -500, 500) * r.uniform(0.15, 0.7) + r.uniform(-40, 40, 2)), r.uniform(0.15, 0.55), 1.0, 0.4) if n > 0.4 and r.random() < 0.55 else None)
                if r.random() < 0.55 and s > -0.03: u = r.random(); q = a0 + (a1 - a0) * u; v = (q - (v0 + (v1 - v0) * u)) / 0.008; C.append((s, q, np.clip(v, -420, 420) * r.uniform(0.2, 0.55) + r.uniform(-30, 30, 2), r.uniform(1.8, 4.4), r.uniform(0, 6), r.uniform(-12, 12), len(C) + 5, r.uniform(0.35, 0.6)))
        air.step(); E.step(air, oy + 1); soot(f, air, bite=max(0.0, (t - 0.28) / 0.45) * 1.2)
        for i in range(9):      # the edge itself: a thin thread of white that lasts a few frames behind the point
            s1 = min(t, T1) - i * 0.0062; s0 = s1 - 0.0062
            if s0 > T0 and t < T1 + 0.03: f.line(*P(s0, "blade_tip"), *P(s1, "blade_tip"), 2.4 - 0.2 * i, 2.6 - 0.2 * i, HOT[max(0, 4 - i // 2)])
        for s, q, v, R, a, w, i, life in C:
            u = (t - s) / life
            if 0 <= u < 1: d = t - s; p = q + v * d + (0, 220 * d * d); down = p[1] > oy; p[1] = min(p[1], oy); lump(f, *p, R * (1 - 0.4 * max(0, u - 0.6) / 0.4), a + w * d * (0.3 if down else 1), clamp(1.0 - 1.6 * u), i)
        E.draw(f); fr.append(f)
    save(OUT, "cb_haul", fr, (ox, oy))


def burn_2():
    W, H = 150, 100; o = np.array([92.0, 52.0]); r = np.random.default_rng(53); F = Fissure(o + (24, 7), o + (-25, -9), 55, 3.6, jag=4.5, step=8.0, twigs=6, twig=15.0); G, Q = field(56, H, W, 1.5), field(57, H, W, 3.0); air = Air(W, H, 58, None, up=-20.0, curl=15.0, thin=2.3, drag=1.6, stir=30.0); E = Embers(59); S = []; fr = []
    for i in range(15): u = r.random(); S.append((F.pts[0] + (F.pts[-1] - F.pts[0]) * u, np.array([-r.uniform(90, 330), r.uniform(-120, 20)]), r.uniform(1.8, 4.6), r.uniform(0, 6), r.uniform(-12, 12), i + 70, r.uniform(0.3, 0.55)))
    for k in range(42):
        t = (k + 0.5) / FPS; f = Frame(W, H); run = 1.0; heat = math.exp(-max(0.0, t - 0.05) * 5.0); op = out3(t / 0.04) * (1 - clamp((t - 0.16) / 0.36) ** 1.2); gone = clamp((t - 0.2) / 0.4)
        if t < 0.10: [air.blow(*(F.pts[i] + (-300 * t, 0)), 3.6, 1.05, -460, -70 + r.uniform(-50, 50), 1.2) for i in range(1, len(F.pts) - 1)]; [E.burst(*F.pts[i], 3, 480, math.pi + 0.2, 0.28, (0.12, 0.45)) for i in range(len(F.pts))]
        air.step(); E.step(air); soot(f, air, bite=max(0.0, (t - 0.2) / 0.4) * 1.2)
        if op > 0.04: g, al = F.sdf(f, run, op); tp = np.sin(np.pi * np.clip(al, 0, 1)) ** 0.8; burnt = (g > (-3.0 - 1.8 * Q - 1.5 * G) * tp - 0.3) & (g > -11) & (Q * 0.32 + 0.5 > gone * 1.2); f.put(burnt, PITCH); f.put(burnt & (G > 0.7), PLATE); hem = burnt & ~nd.binary_erosion(burnt); f.put(hem, glow(0.7 * heat) or PLATE); F.fill(f, g, heat, G); F.twigs(f, out3(t / 0.06), glow(heat * 0.85) or PITCH, 1.0) if gone < 0.8 else None
        for p, v, R, a, w, i, life in S:
            u = t / life
            if u < 1: q = p + v * t + (0, 190 * t * t); lump(f, *q, R * (1 - 0.4 * u), a + w * t, clamp(1.1 - 1.6 * u), i)
        E.draw(f); fr.append(f)
    save(OUT, "cb_burn_2", fr, tuple(o))


JOBS = {"cb_husk": lambda: husk("cb_husk", mv.GONE + 1.59, HOME), "cb_pass": passed, "cb_seam": seam, "cb_split": split, "cb_burn_1": burn_1, "cb_haul": haul, "cb_burn_2": burn_2,
        "cb_leave": lambda: husk("cb_leave", 0.62 + mv.LEFT - 0.001, (mv.BACK - 34) / 4.96, "halo", clip="atk_miss_2", dur=0.34, hold=0.05, seed=6),
        "cb_home": lambda: husk("cb_home", 0.62 + mv.BACKIN + 0.02, HOME, "halo", True, "atk_miss_2", 0.36, 0.03, 3)}
if __name__ == "__main__":
    for n in sys.argv[3:] or JOBS: JOBS[n]()
