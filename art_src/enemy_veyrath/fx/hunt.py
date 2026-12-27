"""Veyrath comes in on the wing: python -I hunt.py <out dir> [names]. The hero's pixel (4.96 pt), flat tones, 30 fps; pivot = his place on the floor.
  hunt_soul   the soul flees out of the upper right, looking back; he has it at SNAP, and what is left of it is dragged down his throat while he hangs there
  hunt_wake   the air his stoop tears open: black rags along the line he comes down (rig/tools/veyrath_enter.py STOOP)
  hunt_gust   the beats of his wings on the smoke that lies on the floor
  hunt_land   he drops on the stones: they burst up round his feet and black smoke rolls away over the floor
  hunt_roar_back/_front  his roar: torn rings of black breath on every side of him, the smoke on the floor driven outwards"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "rig", "tools")]
import grave as gr  # noqa: E402
import veyrath_enter as en  # noqa: E402
from grave import FPS, INK, OUT, clamp, ease, fxkit, s  # noqa: E402

PX = 4.963
DEEP, MID, HOT, PALE = (52, 20, 72), (124, 34, 104), (208, 84, 158), (250, 206, 236)
STONE = [(26, 24, 34), (58, 56, 70), (96, 94, 110), (140, 138, 154)]
JAWS = (-92, -282)                                                                   # his open mouth, from where the path has him (screen px)


def road(t):
    k = en.STOOP + en.HANG; return (float(np.interp(t, [q[0] for q in k], [q[1] for q in k])), float(np.interp(t, [q[0] for q in k], [q[2] for q in k])))


def soul():
    w, h, cx, gy = 200, 172, 120.0, 164.0; r = np.random.default_rng(61); fr = []; x1, y1 = (a + b for a, b in zip(road(en.SNAP), JAWS))
    P = [(0.0, 330, -560), (0.12, 226, -600), (0.24, 128, -575), (0.36, 48, -540), (0.46, -26, -512), (en.SNAP, x1, y1)]
    at = lambda t: (cx + np.interp(t, [p[0] for p in P], [p[1] for p in P]) / PX, gy + (np.interp(t, [p[0] for p in P], [p[2] for p in P]) + 9 * math.sin(19 * t)) / PX)
    bits = [(r.uniform(0, 6.28), r.uniform(14, 40), r.uniform(0.14, 0.32)) for _ in range(20)]
    for k in range(int(1.02 * FPS)):
        t = (k + 0.5) / FPS; f = fxkit.Frame(w, h)
        if t < en.SNAP:
            x, y = at(t)
            for m, col in ((2.4, INK), (0.6, DEEP), (-1.0, MID), (-2.6, (190, 170, 204))):                                        # its shroud streams along the way it came
                for off, L, wd, ph in ((-5, 0.17, 5.0, 0.0), (0, 0.24, 6.6, 1.6), (5, 0.19, 5.2, 3.1), (8, 0.12, 3.4, 4.4)):
                    pts = [(lambda q, i: (q[0] + 3, q[1] + off * (1 - 0.3 * i / 9) + 4 * i / 9 * math.sin(ph + 20 * t - 0.8 * i)))(at(t - L * i / 9) if t - L * i / 9 > 0 else (at(0)[0] + 200 * (L * i / 9 - t), at(0)[1]), i) for i in range(10)]
                    for i in range(9):
                        w0 = wd * (1 - i / 9) ** 0.7 * (0.55 if (i + int(ph * 3)) % 4 == 3 else 1) + m
                        if w0 > 0.5: f.line(*pts[i], *pts[i + 1], w0, max(0.5, w0 - 0.8), col)
            s.ghoul(f, x, y, t < 0.34)                                                                                             # it looks back once
        else:
            jx, jy = road(t); jx, jy = cx + (jx + JAWS[0] + 24 * clamp((t - 0.6) / 0.2)) / PX, gy + (jy + JAWS[1] - 14 * clamp((t - 0.6) / 0.2)) / PX; u = t - en.SNAP
            for a, v, life in bits:                                                                                                 # torn: it sprays from between the teeth
                if u < life: d = v * ease(u / life); q = d + 5 * (1 - u / life); f.line(jx + d * math.cos(a), jy + 0.8 * d * math.sin(a), jx + q * math.cos(a), jy + 0.8 * q * math.sin(a), 1.0, 2.2, PALE if u < 0.06 else HOT if u / life < 0.6 else MID)
            q = clamp(u / 0.4)                                                                                                      # its shroud still hangs out and is sucked in
            if q < 1:
                for m, col in ((2.2, INK), (0.4, DEEP), (-1.2, MID)):
                    for off, L, ph in ((-3, 30, 0.0), (2, 24, 2.0), (5, 17, 3.7)):
                        L *= 1 - q; pts = [(jx + L * i / 7 * (0.5 - 0.4 * q) + 3 * i / 7 * math.sin(ph + 22 * t - i), jy + off * (1 - q) * i / 7 - L * i / 7 * 0.8) for i in range(8)]
                        for i in range(7):
                            w0 = 4.4 * (1 - i / 7) ** 0.6 * (1 - 0.5 * q) + m
                            if w0 > 0.5: f.line(*pts[i], *pts[i + 1], w0, max(0.5, w0 - 0.7), col)
        fr.append(f)
    fxkit.save(OUT, "hunt_soul", fr, FPS, (cx, gy))


def wake():
    """From IN to 0.4 s after the snap; three bands of torn dark that hang in the air where the wings and the body went, thin at the old end."""
    w, h, cx, gy = 200, 200, 96.0, 192.0; r = np.random.default_rng(67); noise = gr.grains(r, h * 2, w * 2)[:h, :w]; fr = []
    T = np.linspace(en.IN, en.SNAP + 0.06, 40); way = np.array([road(t) for t in T]) / PX
    n = np.gradient(way, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.maximum(1e-6, np.hypot(*n.T))[:, None]
    bands = ((-26, -44, 5.0, 0.05), (8, -36, 8.0, 0.0), (28, -48, 4.4, 0.04), (-8, -62, 4.0, 0.07))                                  # how far off his line, how high over his feet, width, late
    for k in range(int((en.SNAP - en.IN + 0.44) * FPS)):
        t = en.IN + (k + 0.5) / FPS; f = fxkit.Frame(w, h)
        for m, col in ((1.6, INK), (0.0, (22, 8, 34)), (-2.2, DEEP)):
            for off, up, wd, late in bands:
                for i in range(len(T) - 1):
                    age = t - T[i] - late
                    if age < 0 or T[i] - en.IN < 0.05 * (off < 0): continue
                    ww = wd * min(1.0, age / 0.05) * (1 - age / 0.34) * (0.65 + 0.35 * math.sin(i * 0.9 + off)) + m
                    if ww > 0.5: p, q = way[i] + n[i] * off * (1 + 0.5 * age), way[i + 1] + n[i + 1] * off * (1 + 0.5 * age); f.line(cx + p[0], gy + p[1] + up, cx + q[0], gy + q[1] + up, ww, ww, col)
        gone = clamp((t - en.SNAP) / 0.36); f.a[noise < gone * 1.15 - 0.12] = 0; fr.append(f)
    fxkit.save(OUT, "hunt_wake", fr, FPS, (cx, gy))


def land():
    w, h, cx, gy = 280, 124, 140.0, 98.0; r = np.random.default_rng(71); noise = gr.grains(r, h * 2, w * 2)[:h, :w]; bk = []; ft = []
    puffs = [(2 * math.pi * i / 34 + r.uniform(-0.1, 0.1), r.uniform(0.6, 1.2), r.uniform(4, 11), r.uniform(0, 0.05), r.uniform(4, 20)) for i in range(40)]
    slabs = [(x, r.uniform(-1, 1), H) for x, H in ((-64, 8), (-49, 16), (-36, 24), (-22, 13), (-9, 7), (12, 8), (25, 15), (39, 27), (53, 14), (67, 8))]
    chips = [(math.copysign(r.uniform(17, 52), i % 2 - 0.5), r.uniform(80, 205), r.uniform(1.4, 3.8), r.uniform(0.45, 1.5), r.uniform(-0.7, 0.7)) for i in range(22)]
    cracks = [[(cx, gy)] for _ in range(10)]
    for i, c in enumerate(cracks):
        a = 2 * math.pi * (i + 0.5) / 10 + r.uniform(-0.2, 0.2)
        for j in range(10): x, y = c[-1]; a += r.uniform(-0.5, 0.5); c.append((x + 10 * math.cos(a), y + 2.4 * math.sin(a)))
    for k in range(int(1.3 * FPS)):
        t = (k + 0.5) / FPS; b, f = fxkit.Frame(w, h), fxkit.Frame(w, h); out = clamp((t - 0.85) / 0.45)
        for c in cracks:
            for i in range(min(9, int(2 + 110 * t))): ww = (2.7 - 0.24 * i) * (1 - out); (ww > 0.5) and b.line(*c[i], *c[i + 1], ww + 1, ww + 0.6, INK)
            for i in range(min(7, int(2 + 110 * t))): (t < 0.34) and b.line(*c[i], *c[i + 1], 1, 1, HOT if t < 0.12 else MID)
        for x, lean, H in slabs:                                                                                                        # slabs stood on end by the blow, falling back
            up = ease((t + 0.012) / 0.055) * (1 - clamp((t - 0.36 - 0.004 * abs(x)) / 0.24) ** 2); hh = H * up; F = b if H > 13 else f; y = gy - 2 if H > 13 else gy + 5; tip = x + (0.45 * np.sign(x) + 0.12 * lean) * hh
            if hh > 1.5:
                for m, c3 in ((1.0, INK), (0, STONE[1])): F.put((F.y > y - hh - m) & (F.y < y + m) & (np.abs(F.x - cx - x - (tip - x) * (y - F.y) / max(1, hh)) < (5.0 + 0.09 * H) * (1 - 0.45 * np.clip((y - F.y) / max(1, hh), 0, 1)) + m), c3)
                F.put((F.y > y - hh) & (F.y < y - hh + 1.6) & (np.abs(F.x - cx - tip) < 2.6), STONE[3]); F.put((F.y > y - hh + 1) & (F.y < y) & (np.abs(F.x - cx - x - (tip - x) * (y - F.y) / max(1, hh) + 3) < 1.1), STONE[2])
        for F, near in ((b, False), (f, True)):
            s.smoke(F, [(cx + (20 + 82 * d * ease(u)) * math.cos(a), gy + 0.17 * (20 + 82 * d * ease(u)) * math.sin(a) - 3 - rise * u, R * clamp(u * 6 + 0.2), u if u > 0 else -1) for a, d, R, t0, rise in puffs if (math.sin(a) > 0) == near for u in ((t - t0) / 0.78,)], noise)
        for x, v, R, wide, lean in chips:
            y = v * t - 260 * t * t; X = cx + x * (1 + 2.2 * t)
            if y > 0: D = np.abs(f.x - X + lean * (f.y - gy + y)) * wide + np.abs(f.y - gy + y) / wide ** 0.5; f.put(D < R, STONE[0]); f.put(D < R - 1, STONE[2] if lean > 0 else STONE[1])
        bk.append(b); ft.append(f)
    fxkit.save(OUT, "hunt_land_back", bk, FPS, (cx, gy)); fxkit.save(OUT, "hunt_land_front", ft, FPS, (cx, gy))


def gust():
    """A beat of the wings high over the stones: the black smoke that lies on them is pressed outwards."""
    r = np.random.default_rng(89); w, h, cx, gy = 220, 64, 110.0, 46.0; noise = gr.grains(r, h * 2, w * 2)[:h, :w]
    puffs = [(2 * math.pi * i / 30 + r.uniform(-0.1, 0.1), r.uniform(0.55, 1.1), r.uniform(2.5, 6), r.uniform(0, 0.08), r.uniform(2, 9)) for i in range(30)]; fr = []
    for k in range(int(0.72 * FPS)):
        t = (k + 0.5) / FPS; f = fxkit.Frame(w, h)
        s.smoke(f, [(cx + (16 + 74 * d * ease(u)) * math.cos(a), gy + 0.17 * (16 + 74 * d * ease(u)) * math.sin(a) - 3 - rise * u, R * clamp(u * 5 + 0.2), u if u > 0 else -1) for a, d, R, t0, rise in sorted(puffs, key=lambda p: math.sin(p[0])) for u in ((t - t0) / 0.6,)], noise)
        fr.append(f)
    fxkit.save(OUT, "hunt_gust", fr, FPS, (cx, gy))


def roar():
    """His roar goes out from him on every side: torn rings of black breath in the air behind him, what lies on the floor driven outwards in rings of its own (pivot = his place)."""
    w, h, cx, gy, cy = 280, 190, 140.0, 172.0, 122.0; r = np.random.default_rng(73); noise = gr.grains(r, h * 2, w * 2)[:h, :w]; bk, ft = [], []
    TEETH = 23; tall = r.uniform(0.15, 1.0, (5, TEETH)); skew = r.uniform(0.25, 0.75, (5, TEETH)); wide = np.clip(r.uniform(-1.5, 7.5, (5, 15)), 0, 7); wide[:, -1] = wide[:, 0]; bits = [(r.uniform(-math.pi, math.pi), r.uniform(0, 0.72), r.uniform(170, 300), r.uniform(6, 13)) for _ in range(74)]
    puffs = [(2 * math.pi * i / 30 + r.uniform(-0.1, 0.1), r.uniform(0.8, 1.15), r.uniform(2.6, 6), t0 + r.uniform(0, 0.05), r.uniform(2, 9)) for t0 in (0.02, 0.27, 0.52) for i in range(30)]
    for k in range(int(1.12 * FPS)):
        t = (k + 0.5) / FPS; b, f = fxkit.Frame(w, h), fxkit.Frame(w, h); X, Y = b.x - cx, b.y - cy; d, th = np.hypot(X, Y), np.arctan2(Y, X); air = b.y < gy - 2
        for n in range(5):                                                            # not a hoop: torn off in lengths, tongues of it driven ahead, the back of it frayed
            u = (t - 0.165 * n) / 0.44
            if not 0 < u < 1: continue
            q = ((th + math.pi) / (2 * math.pi) + 0.19 * n) % 1.0; R = 16 + 104 * u ** 0.72; cell = np.minimum((q * TEETH).astype(int), TEETH - 1); v = q * TEETH - cell
            tongue = tall[n][cell] * np.clip(1 - np.abs(v - skew[n][cell]) / np.where(v < skew[n][cell], skew[n][cell], 1 - skew[n][cell]), 0, 1) ** 1.7 * (3 + 15 * math.sin(math.pi * min(1, 0.25 + 0.8 * u)))
            body = np.interp(q * 14, np.arange(15), wide[n]) * (1.6 - 0.9 * u); fray = 3.2 * noise * (0.5 + u); keep = (noise > (u - 0.5) * 1.9) & (body > 1.1)
            for m, col in ((1.2, INK), (0.0, (22, 8, 34)), (-1.8, (40, 18, 56)), (-4.0, DEEP)): b.put(air & keep & (d < R + tongue + m) & (d > R - body - fray - m), col)
        for a, t0, v, L in bits:
            u = (t - t0) / 0.32
            if 0 < u < 1 and cy + (20 + v * (t - t0) + L) * math.sin(a) < gy - 2: q = 20 + v * (t - t0); b.line(cx + q * math.cos(a), cy + q * math.sin(a), cx + (q + L) * math.cos(a), cy + (q + L) * math.sin(a), 1.6, 0.8, HOT if u < 0.35 else MID)
        for F, near in ((b, False), (f, True)):
            s.smoke(F, [(cx + (22 + 96 * e * ease(u)) * math.cos(a), gy + 0.13 * (22 + 96 * e * ease(u)) * math.sin(a) - 3 - rise * u, R * clamp(u * 5 + 0.2), u if u > 0 else -1) for a, e, R, t0, rise in puffs if (math.sin(a) > 0) == near for u in ((t - t0) / 0.56,)], noise)
        bk.append(b); ft.append(f)
    fxkit.save(OUT, "hunt_roar_back", bk, FPS, (cx, gy)); fxkit.save(OUT, "hunt_roar_front", ft, FPS, (cx, gy))


if __name__ == "__main__":
    for name in sys.argv[2:] or ["soul", "wake", "gust", "land", "roar"]: globals()[name]()
