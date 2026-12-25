"""Torn-Wing Nightfall: python -I night.py <out dir> [names]. Made for the hero's own pixel (4.96 pt), few flat tones, a one pixel outline, 30 fps (like grave.py).
  (the night itself is his own wings grown over the arena: great.py. He did not put the sun out, docs/story/canon.md: nothing here may look like a sun)
  night_knot                what the gem throws: a knot of screaming souls, flying left (loop; pivot = its middle)
  night_souls               the finisher shakes the dead out of the great wings, with shreds of hide (1.1 s; pivot = his back)
  night_burst_back/_front   the knot bursts where he stood: the souls fly apart, a torn ring on the floor, black thorns, smoke (0.8 s; pivot = the hero's feet, as below)
  night_cut2_*, night_cut3_*, night_prick_*, night_hook_*   the wounds of hits 2, 3, 4 and 5
  night_quills_back/_front  wing quills rain in from the right, stand in the floor round him and crumble (they land LEAD s in)
  night_spout_back/_front   the hook throws him up on a gush of black smoke
  night_rent_back/_front    the night torn open from the sky to the floor
  night_cleft_*             the floor under it
  night_pillar_back/_front  it lands: the dead pour up out of the floor round him"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grave as gr  # noqa: E402
from grave import FPS, INK, K, OUT, V, clamp, ease, fxkit, g, s, z  # noqa: E402

NIGHT, DEEP, MID, HOT, PALE = (14, 7, 22), (52, 20, 72), (124, 34, 104), (208, 84, 158), (250, 206, 236)
BONE, BONE_D = (214, 196, 214), (138, 112, 156)
LEAD = 0.3


# --- the knot of souls bursts ---------------------------------------------------------------------------------------------------------
def burst():
    r = np.random.default_rng(621); w, h, cx, gy = 200, 170, 100.0, 138.0; END = 0.85
    noise = gr.grains(r, h, w); nick = r.uniform(-1, 1, 24)
    puffs = [(r.uniform(0, 6.28), r.uniform(0.7, 1.2), r.uniform(5, 12), r.uniform(0, 0.12), r.uniform(-60, 0)) for _ in range(34)]
    spikes = [(2 * math.pi * i / 13 + r.uniform(-0.14, 0.14), r.uniform(34, 74)) for i in range(13)]
    flee = [(math.radians(d), L, dl) for d, L, dl in ((-118, 66, 0.04), (-28, 72, 0.02), (14, 74, 0.0), (-160, 78, 0.0), (-66, 60, 0.0), (172, 70, 0.05))]
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS; b, f = gr.Frame(w, h), gr.Frame(w, h); e = ease(t / 0.4)
        for y0, R, tilt, w0, dl in ((0, 84, 0.24, 7, 0.05),):
            u = clamp((t - dl) / 0.62)
            if u <= 0: continue
            X, Y = b.x - cx, (b.y - gy - y0) / tilt; d, th = np.hypot(X, Y), np.arctan2(Y, X)
            rad = R * (0.25 + 0.75 * ease(u)); wd = w0 * (1 - u) ** 0.7
            tear = np.interp((th + math.pi) / (2 * math.pi) * 24, np.arange(24), nick) * 3.2 + 2.0 * np.sin(11 * th + 9 * t)
            keep = noise > (u - 0.45) * 1.9
            for F, half in ((b, Y < 0), (f, Y >= 0)):
                for m, col in ((2.6, INK), (1.0, DEEP), (-1.2, MID if u < 0.5 else DEEP), (-3.4, PALE if u < 0.28 else HOT)):
                    if wd + m > 0.5: F.put(half & keep & (np.abs(d - rad - tear) < (wd + m) * (0.75 + 0.35 * np.sin(5 * th))), col)
        cl = [(cx + (14 + 56 * e) * q * math.cos(a), gy + 0.5 * y0 + 0.4 * (14 + 56 * e) * q * math.sin(a) - 18 * t, R * min(1, (t - t0) * 12), (t - t0) / 0.7 if t > t0 else -1) for a, q, R, t0, y0 in puffs]
        s.smoke(b, cl[:24], noise); s.smoke(f, cl[24:], noise)
        for i, (a, L, dl) in enumerate(flee):                                                                             # the dead it was made of, each its own way
            u = (t - dl) / 0.62
            if 0 < u < 1:
                x, y = cx + (12 + L * ease(u)) * math.cos(a), gy - 50 + (8 + 0.62 * L * ease(u)) * math.sin(a) - 10 * u; F = f if i % 2 else b; T = gr.Frame(w, h)
                s.wraith(T, x, y, 0.8, 0.6 * t + i, 1 if math.cos(a) > 0 else -1, 0.4 * u, not i % 2, i); m = (T.a[..., 3] > 0) & (noise > (u - 0.5) * 2.1); F.a[m] = T.a[m]
        if t < 0.3:                                                                                                       # it goes off: a star of black thorns
            thin = 1 - t / 0.3
            for m, col in ((2.0, INK), (0.4, MID), (-1.2, NIGHT)):
                for a, L in spikes:
                    F = f if math.sin(a) > 0.2 else b; l = L * ease(t / 0.08)
                    if 7 * thin + m > 0.5: F.line(cx, gy - 52, cx + l * math.cos(a), gy - 52 + 0.8 * l * math.sin(a), 7 * thin + m, max(0.5, m), col)
        bk.append(b); ft.append(f)
    gr.save(OUT, "night_burst_back", bk, FPS, (cx, gy)); gr.save(OUT, "night_burst_front", ft, FPS, (cx, gy))


def knot():
    fr = []
    for k in range(8):
        f = fxkit.Frame(74, 48); ph = 2 * math.pi * k / 8
        for m, col in ((2.0, INK), (0.6, DEEP), (-1.4, MID), (-3.6, INK)):                                          # the shroud they share, in rags behind them
            for n, (y, L) in enumerate(((-12, 30), (-5, 45), (3, 40), (10, 34), (14, 20))):
                for i in range(9):
                    u, v = i / 9, (i + 1) / 9; w = 9 * (1 - u) ** 0.8 * (0.55 if (i + n) % 4 == 3 else 1) + m
                    if w > 0.4: f.line(20 + L * u, 24 + y * (1 - 0.2 * u) + 3 * u * math.sin(ph + n * 1.7 - 5 * u), 20 + L * v, 24 + y * (1 - 0.2 * v) + 3 * v * math.sin(ph + n * 1.7 - 5 * v), w, max(0.4, w - 0.9), col)
        for n, (x, y, dim) in enumerate(((27, 14, True), (28, 35, True), (17, 24, False))): s.ghoul(f, x + math.cos(ph + 2 * n), y + 1.2 * math.sin(ph + 2 * n), True, dim)
        fr.append(f)
    fxkit.save(OUT, "night_knot", fr, 20.0, (20, 24), True)


def souls():
    """The finisher shakes the dead out of the great wings (pivot = his back)."""
    r = np.random.default_rng(919); w, h, cx, cy = 300, 200, 150, 120; NOISE = np.repeat(np.repeat(r.uniform(0, 1, (h // 2, w // 2)), 2, 0), 2, 1)
    free = [(-88, 6, -120, -40, 0.0, 0.8), (-66, 18, -70, -90, 0.05, 0.9), (-36, -20, -40, -120, 0.12, 0.8), (-20, 14, -110, 10, 0.16, 0.75), (30, -22, 24, -124, 0.08, 0.85), (58, 14, 80, -86, 0.02, 0.9), (88, 4, 130, -30, 0.0, 0.8), (74, -16, 60, -120, 0.18, 0.7)]
    rags = [(r.uniform(-96, 96), r.uniform(-34, 30), r.uniform(-34, 34), r.uniform(-46, 6), r.uniform(1.6, 3.6), r.uniform(0, 6.3), r.uniform(0.55, 1.05)) for _ in range(46)]
    fr = []
    for k in range(33):
        t = (k + 1) / FPS; f = fxkit.Frame(w, h)
        for x, y, vx, vy, R, ph, L in rags:                                                                               # shreds of hide, turning over as they fall
            if t > L: continue
            a = ph + 7 * t; X, Y = cx + x + vx * t, cy + y + vy * t + 120 * t * t; l = R * (1 - 0.5 * t / L); c, q = math.cos(a) * l, math.sin(a) * l * 0.7
            for m, col in ((1.6, INK), (0, DEEP if ph < 4 else MID)): f.line(X - c, Y - q, X + c, Y + q, l * 0.9 + m, 0.8 + m, col)
        for i, (x, y, dx, dy, a, L) in enumerate(free):
            u = (t - a) / L
            if not 0 < u < 1: continue
            T = fxkit.Frame(w, h); s.wraith(T, cx + x + dx * u * 0.6, cy + y + dy * ease(u) * 0.8, 0.66, t * 0.6 + i, 1 if dx > 0 else -1, 0.35 * u, False, i)
            m = T.a[..., 3] > 0
            if u > 0.55: m &= NOISE > (u - 0.55) / 0.45
            f.a[m] = T.a[m]
        fr.append(f)
    fxkit.save(OUT, "night_souls", fr, FPS, (cx, cy))


# --- wounds ----------------------------------------------------------------------------------------------------------------------------
def rents():
    z.Frame, z.FPS = gr.Frame, FPS
    for name, i, a, L, bend, seed in (("cut2", 2, 122, 60, 10, 631), ("cut3", 4, 238, 62, -10, 633), ("prick", 3, 150, 46, 0, 635), ("hook", 4, 264, 66, -14, 637)):
        z.save = lambda out, n, *a_, name=name: gr.save(out, "night_%s_%s" % (name, n.rsplit("_", 1)[1]), *a_)
        z.wound(i, a, L, bend, seed)


# --- the rain of quills ----------------------------------------------------------------------------------------------------------------
def quill(f, x, y, ux, uy, L=17, cut=0.0):
    """A wing quill whose point is at (x, y), flying along (ux, uy); cut: how much of the point is in the floor."""
    p = lambda d, n=0.0: (x - ux * d - uy * n, y - uy * d + ux * n)
    for m, col in ((1.5, INK), (0.0, DEEP)): f.line(*p(max(cut, 6)), *p(L * 0.7), 2.0 + m, 4.0 + m, col); f.line(*p(L * 0.7), *p(L + 3), 4.0 + m, 0.6 + m, col)
    f.line(*p(7, -1.2), *p(L, -1.2), 0.9, 0.9, (92, 52, 118))
    for m, col in ((1.3, INK), (0.0, BONE_D)):
        if cut < 7: f.line(*p(cut), *p(8), 0.7 + m, 1.6 + m, col)
    f.line(*p(max(cut, 1)), *p(L - 2), 0.8, 0.8, BONE)


def quills():
    r = np.random.default_rng(641); W, H, cx, gy = 180, 124, 62, 106; END = LEAD + 1.0
    a = math.radians(141); ux, uy = math.cos(a), math.sin(a); noise = r.uniform(0, 1, (H, W)); q = []
    for i in range(18):
        near = i % 2 == 0; x = -46 + 92 * ((i * 0.618) % 1.0) + r.uniform(-3, 3)
        q.append((x, r.uniform(4, 11) if near else r.uniform(-7, -2), LEAD - 0.09 + 0.2 * ((i * 0.41) % 1.0), r.uniform(-0.62, -0.2), r.uniform(18, 25), near))
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS; b, f = fxkit.Frame(W, H), fxkit.Frame(W, H)
        for x, y, t0, da, L, near in sorted(q, key=lambda v: v[1]):
            F = f if near else b; T = t - t0
            if T < 0:
                d = -T * 620
                if d < 118: quill(F, cx + x - ux * d, gy + y - uy * d, ux, uy, L)
                continue
            old = clamp((T - 0.42) / 0.34)
            if old >= 1: continue
            wob = 0.24 * math.exp(-9 * T) * math.sin(55 * T); aa = a + da + wob; tmp = fxkit.Frame(W, H)
            quill(tmp, cx + x + 3 * math.cos(aa), gy + y + 3 * math.sin(aa), math.cos(aa), math.sin(aa), L, 3)
            m = (tmp.a[..., 3] > 0) & (noise > old * 1.2 - 0.1) & (tmp.y < gy + y + 1); F.a[m] = tmp.a[m]
            for m_, col in ((1.2, INK), (0, DEEP)): F.put(((F.x - cx - x) / (3.4 + m_)) ** 2 + ((F.y - gy - y) / (1.2 + m_ * 0.6)) ** 2 < 1, col)
            if T < 0.2:                                                                                                   # chips of the floor
                for j in range(4):
                    X, Y = cx + x + (j - 1.5) * 46 * T, gy + y - 1 - (34 + 14 * (j % 2)) * T + 240 * T * T; F.put((np.abs(F.x - X) < 1) & (np.abs(F.y - Y) < 1), (120, 96, 138) if j % 2 else (62, 42, 78))
        bk.append(b); ft.append(f)
    fxkit.save(OUT, "night_quills_back", bk, FPS, (cx, gy)); fxkit.save(OUT, "night_quills_front", ft, FPS, (cx, gy))


# --- smoke that rises ------------------------------------------------------------------------------------------------------------------
def gush(name, END, H, rad, n, heads, arms, seed):
    r = np.random.default_rng(seed); w, h = 170, H + 50; cx, gy = 85.0, H + 26.0; noise = gr.grains(r, h, w)
    puffs = [(r.uniform(0, 6.28), r.uniform(0.5, 1.1), r.uniform(6, 13), r.uniform(0, 0.4 * END), r.uniform(0.6, 1.0)) for _ in range(n)]
    souls = [(2 * math.pi * i / max(1, heads), 0.03 + (0.09 if n > 40 else 0.05) * i, r.uniform(0.8, 1.05)) for i in range(heads)]
    hands = [((-1) ** i * (14 + 11 * (i // 2)), r.uniform(26, 44), (-1) ** i * r.uniform(0.05, 0.3), r.uniform(0, 0.1), r.uniform(0, 6), i % 3 != 0) for i in range(arms)]
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS; b, f = gr.Frame(w, h), gr.Frame(w, h); up = ease(t / 0.08) * (1 - clamp((t - 0.55 * END) / (0.35 * END)))
        for m, col in ((1.8, INK), (0, DEEP), (-2.2, NIGHT)): b.put(((b.x - cx) / ((rad + 14) * up + m + 0.1)) ** 2 + ((b.y - gy) / (11 * up + m * 0.6 + 0.1)) ** 2 < 1, col)
        back, front = [], []
        for a, d, R, t0, v in puffs:
            T = t - t0
            if T <= 0: continue
            u = T / (0.55 * END); y = H * v * ease(u); aa = a + 5 * u
            (front if math.sin(aa) > 0.35 else back).append((cx + (rad * (1 - 0.35 * y / H)) * d * math.cos(aa), gy + 8 * math.sin(aa) - y, R * 1.25 * min(1, T * 14), u))
        for x, HH, lean, t0, ph, bh in hands:
            grow = ease((t - t0) / 0.14) * (1 - clamp((t - 0.6 * END) / (0.25 * END))); s.hand(b if bh else f, cx + x, gy + (0 if bh else 7), HH * grow, lean, 0.4 + 0.5 * math.sin(6 * t + ph) ** 2, 1 if x < 0 else -1, t, ph)
        s.smoke(b, back, noise)
        for i, (a, t0, sc) in enumerate(souls):
            u = (t - t0) / (0.62 * END)
            if 0 < u < 1:
                aa = a + 6.0 * u; F = f if math.sin(aa) > 0 else b
                s.wraith(F, cx + (rad + 12) * math.cos(aa), gy - 14 - (H - 24) * ease(u) + 7 * math.sin(aa), sc, t + i, 1 if math.sin(aa) < 0 else -1, clamp((u - 0.6) / 0.4), math.sin(aa) < 0, i)
        s.smoke(f, front, noise); bk.append(b); ft.append(f)
    gr.save(OUT, name + "_back", bk, FPS, (cx, gy)); gr.save(OUT, name + "_front", ft, FPS, (cx, gy))


def spout(): gush("night_spout", 0.7, 110, 20, 30, 2, 4, 651)
def pillar(): gush("night_pillar", 1.25, 190, 34, 62, 8, 8, 653)


# --- the night torn open ---------------------------------------------------------------------------------------------------------------
def rent():
    r = np.random.default_rng(661); W, H, cx, gy = 100, 172, 50, 156; END = 1.0
    ks = np.linspace(-H, 0, 15); mid = np.array([24 * (-y / H) + r.uniform(-4.5, 4.5) * (0 < i < 14) for i, y in enumerate(ks)])
    nl, nr = r.uniform(0.35, 1.25, 30), r.uniform(0.35, 1.25, 30); ky = np.linspace(-H, 4, 30); noise = r.uniform(0, 1, (H // 2 + 1, W // 2 + 1)).repeat(2, 0).repeat(2, 1)[:H, :W]
    twigs = [(y, sg, r.uniform(8, 19), r.uniform(0.3, 0.9)) for y, sg in ((-138, 1), (-118, -1), (-96, 1), (-80, -1), (-58, 1), (-40, -1), (-22, 1))]
    bk, ft = [], []
    for k in range(int(END * FPS)):
        t = (k + 1) / FPS; b, f = fxkit.Frame(W, H), fxkit.Frame(W, H); Y = b.y - gy; X = b.x - cx - np.interp(Y, ks, mid)
        run = -H + (H + 6) * clamp(t / 0.066); shut = clamp((t - 0.4) / 0.5); wd = 8.5 * ease(t / 0.12) * (1 - shut) + 0.6
        on = (Y < run) & (Y < 1) & (noise > (shut - 0.35) * 1.7)
        L, R = wd * np.interp(Y, ky, nl), wd * np.interp(Y, ky, nr); hot = PALE if t < 0.1 else HOT if t < 0.24 else MID
        for y0, sg, l, dn in twigs:                                                                                       # cracks running off it
            if y0 > run or shut > 0.6: continue
            x0 = cx + float(np.interp(y0, ks, mid)); x1, y1 = x0 + sg * l * 0.6, gy + y0 + l * dn; x2, y2 = x0 + sg * l, y1 + l * 0.15
            for m, col in ((1.8, INK), (0, hot)): b.line(x0, gy + y0, x1, y1, 1.8 + m, 1.3 + m, col); b.line(x1, y1, x2, y2, 1.3 + m, 0.5 + m, col)
        for m, col in ((2.4, INK), (1.4, hot), (0.2, DEEP), (-1.6, NIGHT)): b.put(on & (X > -L - m) & (X < R + m) & (L + R + 2 * m > 0.8), col)
        if t > 0.1 and shut < 0.7:                                                                                        # eyes in the dark behind it
            for i, y0 in enumerate((-126, -102, -70, -47)):
                if (k + i * 5) % 17 > 3:
                    x0 = cx + float(np.interp(y0, ks, mid))
                    for d in (-2, 2): b.put((np.abs(b.x - x0 - d) < 1) & (np.abs(Y - y0) < 0.6) & on, HOT)
        if t < 0.14: f.put((Y < run) & (Y < 1) & (np.abs(X) < 2.6 * (1 - t / 0.17)), PALE); f.put((Y < run) & (Y < 1) & (np.abs(X) < 1.0), (255, 246, 255))
        bk.append(b); ft.append(f)
    fxkit.save(OUT, "night_rent_back", bk, FPS, (cx, gy)); fxkit.save(OUT, "night_rent_front", ft, FPS, (cx, gy))


def cleft():
    g.Frame, g.FPS, z.save = gr.Frame, 60.0, lambda out, n, fr, fps, pv: gr.save(out, n.replace("fz_", "night_"), fr[::2], FPS, pv)
    z.cleft()


JOBS = {n: globals()[n] for n in ("knot", "souls", "burst", "rents", "quills", "spout", "pillar", "rent", "cleft")}
if __name__ == "__main__":
    for n in sys.argv[2:] or JOBS: JOBS[n]()
