"""Death Claw and Tail Spike, redone in black smoke and the dead (2026-12-26), 60 fps, px 4.96: python -I talon.py <rig dir> <out dir> [names]
  rc_claw                 1: four talons straight down, each tearing a line of black out of the air
  rc_wound_back / _front  what they leave in him: four slits, dark blood that turns to smoke; pivot = his chest
  rc_stab                 2: the spike of the tail on its way up through him
  rc_furrow               the stones torn from him to the hero just before it; pivot = the hero's feet
  rc_soul                 what is knocked out of the hero's back: his own dead shape, and splinters; pivot = his chest
  rc_slam                 3: the tail comes over the head and down
  rc_ribs_back / _front   the ribs of something buried close round him out of the rent; pivot = his feet"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
from reaper import rent  # noqa: E402
from shroud import BONE, CELL, COAL, DUSK, EDGE, FPS, RIM, SOOT, VOID, Air, Blade, arm, face, paint  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
GORE = ((58, 14, 26), (122, 22, 38), (190, 44, 54))
STONE = ((52, 50, 62), (98, 96, 110))


def streak(name, clip, ends, t0, t1, lead, life, seed, w=(2.6, 1.4), hot=EDGE, hw=1.5, dead=(), up=-20.0, lines=None, glow=(-9, 9), size=(172, 150, 104.0, 141.0), thin=2.5, sag=0.0):
    """Smoke torn off moving edges. ends: [(joint, outer local point, inner local point)] in rig px."""
    W, H, px, py = size; B = Blade(RIG, W, H, px, py); A = Air(W, H, seed, int(py) + 1, up=up, curl=13.0, thin=thin, drag=3.6, stir=24.0); fr = []; n = 5; souls = [dict(q=q, z=z, kind=k, i=i, pos=None) for q, i, z, k in dead]
    def E(t):
        q = B.pose(clip, t); return [(np.array(B.at(q, j, a)), np.array(B.at(q, j, b))) for j, a, b in ends]
    for k in range(int((lead + t1 + life) * 60)):
        now = -lead + k / FPS
        for j in range(n):
            t = now + j / n / FPS
            if not t0 <= t <= t1: continue
            for (a, c), (a0, _) in zip(E(t), E(t - 0.006)):
                v = (a - a0) / 0.006 * 0.15; A.blow(*a, w[0], 1.35, v[0], v[1] + sag, 0.5); m = a + (c - a) * 0.55; A.blow(*m, w[1], 0.95, v[0] * 0.6, v[1] * 0.6 + sag, 0.7)
        A.step(); f = Frame(W, H); gone = max(0.0, (now - t1) / life); on = paint(f, A, bite=max(0.0, gone * 1.25 - 0.1)); wide = nd.binary_dilation(on, iterations=3)
        for q in souls:
            tq = t0 + (t1 - t0) * q["q"]
            if q["pos"] is None:
                if now < tq: continue
                a, b = E(tq)[q["i"]][0], E(tq - 0.01)[q["i"]][0]; v = (a - b) / 0.01; q["pos"], q["vel"], q["born"], q["ang"] = a.copy(), v * 0.11, now, math.atan2(v[1], v[0])
            q["vel"] = q["vel"] * 0.86 + np.array(A.wind(*q["pos"])) * 0.14; q["pos"] = q["pos"] + q["vel"] / FPS; age = (now - q["born"]) / (life + t1 - tq); dim = 0 if age < 0.42 else 1 if age < 0.66 else 2
            if age > 0.84: continue
            if q["kind"] == "face": face(f, *q["pos"], q["z"], q["ang"], 0.8, dim, 1.3, wide)
            else: arm(f, *q["pos"], q["ang"] + math.pi, q["z"], 0.22, 2.4, 0.25 + 0.5 * age, dim, nd.binary_dilation(on, iterations=5))
        for age, col, g in ((3, hot[0], 1.2), (2, hot[1], 1.0), (1, hot[1], 1.1), (0, hot[2], 0.9)):
            for j in range(6):
                t = now - (age + j / 6) / FPS
                if max(t0 + 0.012, glow[0]) <= t <= min(t1, glow[1]):
                    for (a, _), (b, _) in list(zip(E(t), E(t - 1 / 6 / FPS)))[:lines]: f.line(*b, *a, hw * g, hw * g, col)
        f.put(f.y > py + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, FPS, (px, py))


def point(name, inner=1.0, side=0.0):
    """(joint, local point) of a rig point, pulled in and moved across, in rig px."""
    B = Blade(RIG, 1, 1, 0, 0); n, loc = {"claw": ("hand_front", [-28.0, 52.0])}.get(name) or B.rig["fx_points"][name]; L = math.hypot(*loc); return n, (loc[0] * inner - loc[1] / L * side, loc[1] * inner + loc[0] / L * side)


def pair(name, inner, back, side, side2=None):
    j, a = point(name, inner, side); _, b = point(back[0], back[1], side if side2 is None else side2); return j, a, b


def wound():
    W, H, cx, cy = 124, 116, 62, 52; r = np.random.default_rng(71); A = Air(W, H, 71, None, up=-24.0, curl=14.0, thin=1.9, drag=2.2, stir=30.0); bk, ft = [], []
    slits = [(-11.5, -3, 15, 0.0), (-4, -7, 21, 0.012), (4, -5, 19, 0.024), (11, 0, 13, 0.036)]                                              # x, middle, half length, when
    drops = [(r.uniform(-150, -20), r.uniform(-120, 60), r.uniform(1.4, 2.8), r.uniform(0.25, 0.6)) for _ in range(34)]
    for k in range(int(0.8 * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H); op = lambda t0: min(1.0, max(0.0, t - t0) / 0.04) * (1 - max(0.0, (t - 0.30) / 0.36))
        for x, m, h, t0 in slits:
            if 0 <= t - t0 < 0.16:
                for q in (-0.6, -0.1, 0.45): A.blow(cx + x - 3 + 2 * q, cy + m + h * q, 3.2, 1.15, -190 + 60 * q, 60 * q - 30, 0.9)
        A.step(); paint(b, A, bite=max(0.0, (t - 0.16) / 0.6) * 1.2)
        for i, (vx, vy, z, life) in enumerate(drops):
            if t < life: g = f if i % 3 == 0 else b; x, y = cx + vx * t * (1 - 0.5 * t), cy + vy * t + 210 * t * t; x0, y0 = cx + vx * max(0, t - 0.03), cy + vy * max(0, t - 0.03) + 210 * max(0, t - 0.03) ** 2; q = 1 - t / life; g.line(x0, y0, x, y, 0.6, z * q + 0.7, VOID); g.line(x0, y0, x, y, 0.4, z * q, GORE[1] if t < 0.12 else GORE[0])
        for i, (x, m, h, t0) in enumerate(slits):
            e = op(t0)
            if e <= 0.03: continue
            rr = np.random.default_rng(i + 5); v = (f.y - cy - m) / h; bow = 3.4 * (1 - v * v) - 1.5; n = np.interp(v, np.linspace(-1, 1, 15), rr.uniform(0.55, 1.2, 15)); wd = 2.5 * e * np.clip(1 - v * v, 0, 1) ** 0.6 * n; run = v < -1 + 2 * min(1, (t - t0) / 0.05); d = np.abs(f.x - (cx + x) - bow); on = (np.abs(v) < 1) & run
            f.put(on & (d < wd + 1.0), GORE[0]); f.put(on & (d < wd), VOID); f.put(on & (np.abs(f.x - (cx + x) - bow + wd) < 0.7) & (e > 0.35), GORE[2] if t < 0.10 else GORE[1])
            if t < 0.05: f.put(on & (d < 0.7), EDGE[2])
        bk.append(b); ft.append(f)
    save(OUT, "rc_wound_back", bk, FPS, (cx, cy)); save(OUT, "rc_wound_front", ft, FPS, (cx, cy))


def slab(g, x, y, z, a):
    c, s = math.cos(a), math.sin(a); X, Y = (g.x - x) * c + (g.y - y) * s, -(g.x - x) * s + (g.y - y) * c; g.put((np.abs(X) < z + 0.9) & (np.abs(Y) < z * 0.6 + 0.9), VOID); m = (np.abs(X) < z) & (np.abs(Y) < z * 0.6); g.put(m, STONE[0]); g.put(m & (g.y < y - 0.15 * z), STONE[1])


def furrow():
    """Something runs under the floor from him to the hero: the slabs lift one after another, soot blows out between them."""
    W, H, cx, gy = 170, 74, 40, 62; r = np.random.default_rng(81); A = Air(W, H, 81, gy + 2, up=-46.0, curl=16.0, thin=2.0, drag=2.2, stir=38.0); fr = []; sl = [(70 - 9.5 * i + r.uniform(-3, 3), 0.004 + 0.009 * i, r.uniform(2.4, 4.6), r.uniform(-1.4, 1.4), r.uniform(50, 105)) for i in range(9)]
    for k in range(int(0.75 * 60)):
        t = k / FPS; f = Frame(W, H)
        for x, t0, z, a, v in sl:
            if 0 <= t - t0 < 0.09: A.blow(cx + x, gy - 2, 4.2, 1.35, -150, -230 - v, 1.1)
        A.step(); g = min(1.0, t / 0.08); shut = 1 - max(0.0, (t - 0.5) / 0.25); u = f.x - cx; on = (u > 78 - 92 * g) & (u < 78) & (np.abs(f.y - gy - 0.5 + 0.8 * np.sin(u * 0.45)) < 2.1 * shut); f.put(nd.binary_dilation(on), VOID); f.put(on & (np.sin(u * 0.8) > 0.1), (36, 26, 44)); paint(f, A, bite=max(0.0, (t - 0.12) / 0.6) * 1.25)
        for x, t0, z, a, v in sl:
            q = t - t0
            h = v * 1.6 * q - 300 * q * q
            if q > 0 and h > -1: slab(f, cx + x - 40 * q, gy - 1 - max(0.0, h), z, a + (5 if a > 0 else -5) * q * 2)
        f.put(f.y > gy + 5, (0, 0, 0), 0); fr.append(f)
    save(OUT, "rc_furrow", fr, FPS, (cx, gy))


def soul():
    """Struck out of his back: skull, ribs and arms of his own dead shape in a gout of soot, thrown up and away, dissolving."""
    W, H, cx, cy = 150, 150, 84, 104; r = np.random.default_rng(91); A = Air(W, H, 91, None, up=-34.0, curl=16.0, thin=1.5, drag=1.7, stir=34.0); fr = []; bits = [(r.uniform(-230, -60), r.uniform(-260, -40), r.uniform(2.2, 4.4), r.uniform(0, 6), r.uniform(-16, 16)) for _ in range(12)]; L = 0.95
    for k in range(int(L * 60)):
        t = k / FPS; f = Frame(W, H); e = 1 - (1 - min(1, t / 0.55)) ** 2.4; x, y = cx - 31 * e, cy - 43 * e; lean = -2.0 + 0.22 * e
        if t < 0.26: A.blow(x + 4, y + 8, 7.5 - 12 * t, 1.35, -210 + 480 * t, -330 + 720 * t, 0.8); A.blow(cx - 3, cy, 4.8, 1.25, -110, -260, 1.0)
        A.step(); on = paint(f, A, bite=max(0.0, (t - 0.2) / 0.75) * 1.2); dim = 0 if t < 0.36 else 1 if t < 0.56 else 2; wide = nd.binary_dilation(on, iterations=4)
        if 0.02 < t < 0.74:
            z = min(1.0, 0.55 + 4 * t); c, s = math.cos(lean), math.sin(lean); P = lambda u, v: (x + (u * c - v * s) * z, y + (u * s + v * c) * z); tone = lambda i: BONE[max(0, i - dim)]
            for i in range(5):                                                                    # the ribs, open towards us
                u = 2 - 4.2 * i; wd = (8.6, 9.4, 8.8, 7.2, 5.0)[i]
                for sd in (-1, 1):
                    pts = [P(u, 0), P(u - 0.8, sd * wd * 0.6), P(u - 2.6, sd * wd), P(u - 4.4, sd * wd * 0.72)]
                    for a, b in zip(pts, pts[1:]): f.line(*a, *b, 2.9, 2.7, VOID)
                    for a, b in zip(pts, pts[1:]): f.line(*a, *b, 1.3, 1.0, tone(2 if sd < 0 else 1))
            f.line(*P(7, 0), *P(-20, 0), 3.0, 2.2, VOID); f.line(*P(7, 0), *P(-20, 0), 1.6, 1.0, tone(2))
            for sd, bd, ln, gr in ((1, 0.42, 27, 0.85), (-1, 0.95, 24, 0.7)):                          # folded against its own ribs, one above the other
                f.line(*P(3.2, 0), *P(2.4, sd * 9), 3.0, 3.2, VOID); f.line(*P(3.2, 0), *P(2.4, sd * 9), 1.3, 1.6, tone(2 if sd < 0 else 1))
                arm(f, *P(1.4, sd * 9), lean + math.pi + sd * (bd * 0.62 + 0.04 * math.sin(t * 14)), ln * z, bd, 2.3, gr, min(2, dim + (sd > 0)), None, -sd, seed=4 + sd)
            face(f, *P(15, 0), 8.6 * z, lean, 1.0, dim, 1.35, None)
        for vx, vy, z, a, w in bits:
            if t < 0.55: X, Y = cx + vx * t * (1 - 0.6 * t), cy + vy * t + 330 * t * t; g = a + w * t; f.line(X - z * math.cos(g), Y - z * math.sin(g), X + z * math.cos(g), Y + z * math.sin(g), 2.6, 2.2, VOID); f.line(X - z * math.cos(g), Y - z * math.sin(g), X + z * math.cos(g), Y + z * math.sin(g), 1.3, 0.8, BONE[2] if t < 0.3 else BONE[1])
        fr.append(f)
    save(OUT, "rc_soul", fr, FPS, (cx, cy))


def rib(f, x, gy, h, sd, e, w, seed, tip):
    """One rib of the buried thing: thick, chipped, a bow that closes inwards; e 0..1 grows it out of the floor."""
    n = 16; r = np.random.default_rng(seed); P = []
    for i in range(n + 1):
        v = min(1.0, i / n * e); out = math.sin(min(1.0, v * 1.02) * math.pi * 0.80); P.append((x + sd * (h * 0.34 * out - h * tip * v * v), gy - h * (1 - (1 - v) ** 1.35)))
    ww = [w * (1 - 0.78 * (i / n) ** 1.5) * r.uniform(0.9, 1.1) for i in range(n + 1)]
    for i in range(n): f.line(*P[i], *P[i + 1], ww[i] + 2.0, ww[i + 1] + 2.0, VOID)
    for i in range(n): f.line(*P[i], *P[i + 1], ww[i], ww[i + 1], BONE[1])
    for i in range(n): a, b = P[i], P[i + 1]; f.line(a[0] - ww[i] * 0.2, a[1] - ww[i] * 0.1, b[0] - ww[i + 1] * 0.2, b[1] - ww[i + 1] * 0.1, ww[i] * 0.5, ww[i + 1] * 0.5, BONE[2]); f.line(a[0] + ww[i] * 0.36, a[1], b[0] + ww[i + 1] * 0.36, b[1], ww[i] * 0.26, ww[i + 1] * 0.26, BONE[0])
    for i in range(n):
        if i > n * 0.45: a, b = P[i], P[i + 1]; f.line(a[0] - ww[i] * 0.3, a[1], b[0] - ww[i + 1] * 0.3, b[1], 0.9, 0.9, BONE[3])
    for q in r.integers(2, n - 3, 3): f.line(P[q][0] - ww[q] * 0.5, P[q][1] - 0.5, P[q][0] + ww[q] * 0.25, P[q][1] + 1.0, 0.9, 0.7, BONE[0])


def ribs():
    W, H, cx, gy = 190, 140, 95, 120; L = 1.5; A, C = Air(W, H, 61, gy, up=-50.0, curl=17.0, thin=1.2, drag=1.8, stir=38.0), Air(W, H, 63, gy + 6, up=-26.0, curl=16.0, thin=2.0, drag=2.2, stir=36.0); r = np.random.default_rng(7); bk, ft = [], []
    back = [(-47, 62, 1, 0.05, 5.0, 1), (-33, 84, 1, 0.03, 6.2, 2), (-18, 96, 1, 0.015, 6.4, 3), (47, 64, -1, 0.055, 5.0, 4), (33, 86, -1, 0.035, 6.2, 5), (18, 97, -1, 0.02, 6.4, 6)]; front = [(-41, 50, 1, 0.05, 5.4, 8), (41, 52, -1, 0.06, 5.4, 9)]
    stones = [(r.uniform(-160, -20), r.uniform(90, 230), r.uniform(2.2, 5.2), r.uniform(0, 6), r.uniform(-9, 9)) for _ in range(18)]; heads = [(-9, 0.05, 10.0), (12, 0.12, 8.5)]
    for k in range(int(L * 60)):
        t = k / FPS; b, f = Frame(W, H), Frame(W, H)
        if t < 0.14:
            for x, g, z in ((-41, 0.6, 4.4), (-27, 1.0, 5.6), (-15, 0.45, 3.6), (-3, 1.15, 6.4), (12, 0.7, 4.2), (24, 1.05, 5.8), (39, 0.55, 4.6)): A.blow(cx + x * (1 + t * 2) + 14 * t * math.sin(x), gy - 3 - 260 * g * t, z - 12 * t, 1.4, x * 2.0 + 90 * math.sin(x * 3 + t * 50), -620 * g, 1.1)
            for s in (-1, 1): C.blow(cx + s * (16 + 260 * t), gy + 3, 4.0, 1.2, s * 380, -30, 1.1)
        elif t < 0.5:
            for x in (-34, -12, 11, 33): A.blow(cx + x + 3 * math.sin(t * 21 + x), gy - 1, 3.0, 1.0, 0, -140, 1.0)
        A.step(); C.step(); op = min(1, t / 0.05) * (1 - max(0.0, (t - 1.15) / 0.35)); bite = max(0.0, (t - 0.32) / 1.0) * 1.2; rent(b, cx, gy, op, False, 9, 1 - t / L); on = paint(b, A, bite=bite); wide = nd.binary_dilation(on, iterations=3)
        for x, t0, z in heads:
            u = (t - t0) / 0.6
            if 0 < u < 0.85: h = 74 * (1 - (1 - u) ** 2.2); face(b, cx + x + 5 * math.sin(6 * u + x), gy - 14 - h, z * min(1, 0.6 + 3 * u), -1.57 + 0.2 * math.sin(7 * u + x), 1.0, 0 if u < 0.4 else 1 if u < 0.65 else 2, 1.35, wide, 1 if x > 0 else -1)
        def grown(t0): q = max(0.0, t - t0) / 0.10; a = min(1.0, q) ** 0.7; a *= 1 + 0.04 * math.sin(min(1, max(0, (t - t0 - 0.1) / 0.12)) * math.pi * 2); return a * (1 - max(0.0, (t - 0.98) / 0.36) ** 1.6)
        q_ = min(1.0, max(0.0, (t - 0.13) / 0.11)); shut = 0.42 + 0.58 * q_ * q_ + 0.03 * math.sin(max(0.0, t - 0.24) * 60) * math.exp(-max(0.0, t - 0.24) * 16)      # they stand open for a blink, then clamp
        tip = lambda x, h: shut * (abs(x) + 0.20 * h - 4 - abs(x) * 0.12) / h
        for x, h, sd, t0, w, sdd in back:
            if grown(t0) > 0.1: rib(b, cx + x, gy + 1, h, -sd, grown(t0), w, sdd, tip(x, h))
        rent(f, cx, gy, op, True, 9, 0)
        for x, h, sd, t0, w, sdd in front:
            if grown(t0) > 0.1: rib(f, cx + x, gy + 5, h, -sd, grown(t0), w, sdd, tip(x, h) * 0.86)
        paint(f, C, bite=max(0.0, t / 0.7 * 1.3 - 0.2))
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a); x, y = cx + v * t * math.cos(q), gy + 1 + v * t * math.sin(q) + 360 * t * t
            if y < gy + 5: slab(f if i % 3 == 0 else b, x, y, z, a0 + w * t)
        f.put(f.y > gy + 12, (0, 0, 0), 0); bk.append(b); ft.append(f)
    save(OUT, "rc_ribs_back", bk, FPS, (cx, gy)); save(OUT, "rc_ribs_front", ft, FPS, (cx, gy))


REDHOT = (GORE[1], (214, 70, 74), (255, 224, 212))
JOBS = {"rc_claw": lambda: streak("rc_claw", "atk_rend_1", [pair("claw", q, ("claw", q - 0.4), o) for q, o in ((2.2, -20), (1.85, -7), (1.45, 7), (1.0, 19))], -0.075, 0.055, 0.08, 0.40, 13, (2.7, 1.6), REDHOT, 1.3),
        "rc_wound": wound, "rc_furrow": furrow, "rc_soul": soul, "rc_ribs": ribs,
        "rc_stab": lambda: streak("rc_stab", "atk_rend_2", [pair("barb", 1.05, ("barb_in", 1.0), 0.0), pair("barb", 0.96, ("barb_in", 1.0), -26.0, -10.0), pair("barb", 0.96, ("barb_in", 1.0), 26.0, 10.0)], -0.075, 0.05, 0.085, 0.42, 17, (3.6, 2.4), EDGE, 1.9, (), -20.0, 1, (-0.034, 0.03)),
        "rc_slam": lambda: streak("rc_slam", "atk_rend_3", [pair("barb", 1.05, ("barb_in", 1.0), 0.0), pair("barb", 0.95, ("barb_in", 1.0), -34.0, -16.0), pair("barb", 0.95, ("barb_in", 1.0), 34.0, 16.0)], -0.13, 0.03, 0.14, 0.44, 19, (4.4, 3.4), EDGE, 2.2, ((0.45, 0, 11, "face"), (0.72, 2, 30, "arm"), (0.86, 1, 10, "face")), -20.0, 1)}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
