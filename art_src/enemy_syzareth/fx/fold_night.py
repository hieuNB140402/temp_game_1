"""The Closing Night, third version: python -I fold_night.py <rig dir> <out dir> [names]. His wings are the covers and the place is the page: struck, it is pressed flat; shut, it is folded away to
one thread; bitten, it opens again out of the line of the teeth. Pivot = the hero's feet, the wings' their shoulders.
  cn_wing_n (_out, _off), cn_stroke_n   closing.py's, his own wings, their skin gone black      cn_fold_1_bend / _2_bend   the arena pressed to the floor, then thrown up
  cn_shut   both covers close over the arena      cn_rings, cn_jaws, cn_bite   the ring of an eclipse in the black, nearer each time, and the skull out of it      cn_open   the light comes back
  cn_press_n_bend   over the fighters: the hero himself is crushed, and springs back"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closing as C  # noqa: E402
from bend import BLACK, COAL, Pull, night, press, save_pull  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import noise  # noqa: E402

OUT, ONLY, sm = C.OUT, C.ONLY, C.sm
W, H, HX, HY = 404, 310, 128.0, 224.0
C.abyss = lambda f, s, a, t, *_, light=(-0.6, -0.8), **k: night(f, s, COAL, heat=0.95, light=light, wrap=-0.1, t=t)
C.smoke = lambda f, s, *a, **k: s
C.VOID = BLACK
C.save = lambda out, name, fr, piv, fps=60.0: save(out, "cn_" + name, fr, piv, fps=fps)
for _n, _t in C.TEX.items():      # the skin of the great wings is night; the bones and the burning veins stay
    if _n.startswith("wing"): c = _t[..., :3].astype(int); v = c.max(-1); _t[(v < 74) & (_t[..., 3] > 0), :3] = 0; k = (v >= 74) & (v < 110) & (_t[..., 3] > 0); _t[k, :3] = (c[k] * 0.62).astype(np.uint8)


def fold(n: int) -> None:
    """Clock: 0.14 s before the blow. The place gives way under the wing: pressed down to its floor (1), or thrown up (2); it holds, and springs back past itself."""
    fr = []; base = HY + 2
    for k in range(int(0.72 * 60)):
        t = -0.14 + (k + 1) / 60; p = Pull(W, H); up = np.maximum(base - p.y, 0); q = sm((t + 0.14) / 0.14) ** 2 * (1 - sm((t - 0.10) / 0.14)) - 0.16 * math.sin(math.pi * min(1, max(0, t - 0.20) / 0.26)); near = np.exp(-((p.x - HX - 20) / 130) ** 2); a = noise(p.x * 0.11 + n, np.full_like(p.x, 3.0))
        if n == 1: s = 1 + 1.25 * q * near * (0.75 + 0.5 * a); src = up * s; p.dy = up - np.minimum(src, HY + 60); p.gain = np.where(up > 0, 1 - 0.55 * q * near * np.clip(up / 90, 0, 1) + 1.5 * max(0, q) * near * np.clip((a - 0.62) * 5, 0, 1), 1)
        else: s = 1 - 0.62 * q * near * (0.75 + 0.5 * a); p.dy = up - up * s; p.dx = -26 * q * near * np.clip(up / 80, 0, 1) * -1; p.gain = np.where(up > 0, 1 + 1.5 * max(0, q) * near * np.clip((a - 0.60) * 5, 0, 1), 1)
        if t > 0.02: v = t - 0.02; p.wave(HX, HY - (4 if n == 1 else 30), 10 + 420 * v, 26, 22 * max(0, 1 - v / 0.42), sy=0.5 if n == 1 else 1.0, gain=0.8 * max(0, 1 - v / 0.36))
        fr.append(p)
    save_pull(OUT, "cn_fold_%d_bend" % n, fr, (HX, HY))


def cover(f, x, edge, side, t):
    """A side of the place that has shut: everything beyond `edge` is nothing; its torn rim keeps one line."""
    j = 3.0 * (noise(f.y * 0.10 + side * 5, np.full_like(f.y, 2.0)) - 0.5) + 1.8 * (noise(np.floor(f.y / 5) * 1.3, np.full_like(f.y, side + 4.0)) - 0.5); return side * (f.x - x) - edge + j


def shut() -> None:
    """Clock: 0.14 s before the third blow. The two covers fall to; what is left of the arena between them is squeezed, thinner and brighter, to one upright thread; it goes out."""
    fr = []
    for k in range(int(0.66 * 60)):
        t = -0.14 + (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); u = sm((t + 0.14) / 0.16); edge = 290 * (1 - u) ** 1.3 + 34 * (1 - sm((t - 0.05) / 0.22)); x = HX + 60 * (1 - u); X = p.x - x
        if edge > 2.2: z = HX - 50 + (X + edge) / (2 * edge) * 215; k = u ** 1.5; p.dx = np.where(np.abs(X) < edge + 4, np.clip((z - p.x) * k, -126, 126), 0); p.gain[:] = 1 + 1.6 * u      # all that is seen on a phone is squeezed into what is left
        L, R = cover(f, x, edge, -1, t), cover(f, x, edge, 1, t); s = np.maximum(L, R)
        if edge > 2.2: night(f, s, COAL, heat=0.6 + 0.4 * u, light=(0, 0), wrap=-1.0, t=t)
        else:
            f.a[:] = (*BLACK, 255); e = (t - 0.24) / 0.22
            if e < 1: h = 150 * (1 - max(0, e)) ** 2; y0 = HY - 30; f.line(HX, y0 - h * 0.9, HX, y0 + min(h, 32), 0.9, 0.9, COAL[3])
        fr.append((p, f))
    save_pull(OUT, "cn_shut", fr, (HX, HY))


def ringed(f, cx, cy, r, w, hot, t, open_=1.0, a0=0.9):
    """The ring of a total eclipse: thin, one side of it hotter, one spark on it."""
    X, Y = f.x - cx, (f.y - cy) / max(0.03, open_); d = np.hypot(X, Y); an = np.arctan2(Y, X); lit = 0.5 + 0.5 * np.cos(an + a0); b = np.abs(d - r) * np.where(open_ < 1, np.clip(np.abs(Y) / np.maximum(d, 1) * open_ + np.abs(X) / np.maximum(d, 1), 0.05, 1), 1)
    f.put(b < w * (0.45 + 0.75 * lit), COAL[1]); f.put((b < w * (0.2 + 0.7 * lit)) & (lit > 0.18), COAL[2]); f.put((b < w * 0.75 * lit) & (lit > 0.55), COAL[3])
    sx, sy = cx + r * math.cos(-a0), cy + r * math.sin(-a0) * open_; l = hot * (3 + 0.45 * r)
    if l > 1.5 and open_ > 0.6: f.line(sx - l, sy, sx + l, sy, 0.8, 0.8, COAL[3]); f.line(sx, sy - l, sx, sy + l, 0.8, 0.8, COAL[3]); f.disc(sx, sy, 1.2 + 1.4 * w * hot, COAL[3])


RG = [(-1.24, 100, 88, 8.0, 0.40, 1.0), (-0.78, 54, 92, 17.0, 0.32, 1.6), (-0.42, 20, 100, 31.0, 0.18, 2.6)]


def rings() -> None:
    fr = []; w, h, hx, hy = C.W, C.H, C.HX, C.HY
    for k in range(int(1.42 * 60)):
        t = -1.28 + (k + 1) / 60; f = Frame(w, h)
        for t0, dx, y, r, life, wd in RG:
            u = (t - t0) / life
            if 0 < u < 1: op = min(1, 5 * u, 6 * (1 - u)); ringed(f, hx + dx - 8 * u, y - 3 * u, r * (1 + 0.16 * u), wd, math.exp(-((u - 0.35) / 0.16) ** 2), t, op)
        if t > -0.25:      # its throat, behind the hero: the ring has taken him in
            p = C.jawkey(t); rx, ry = 30 * p[2] / 2.2, p[3] / 2 + 14; b = np.abs(np.hypot((f.x - hx - p[0]) / rx, (f.y - p[1]) / ry) - 1) * min(rx, ry); lit = 0.5 + 0.5 * np.cos(np.arctan2(f.y - p[1], f.x - hx - p[0]) + 0.7); on = f.y < hy + 6; f.put((b < 0.6 + 1.6 * lit) & on, COAL[1]); f.put((b < 1.4 * lit) & on, COAL[2]); f.put((b < 0.9 * lit) & (lit > 0.6) & on, COAL[3])
        fr.append(f)
    save(OUT, "cn_rings", fr, (hx, hy))


def open_() -> None:
    """Clock: from the last blow. The line of the bite runs through all the black, dims, and 0.62 s later the two halves of the night part along it."""
    fr = []; y0 = HY - 27
    for k in range(int(1.20 * 60)):
        t = (k + 1) / 60; f, p = Frame(W, H), Pull(W, H); u = max(0, (t - 0.62) / 0.40); g = 210 * u ** 2.4 if u > 0 else 0
        if g > 230: fr.append((p, f)); continue
        j = 4.0 * (noise(f.x * 0.07, np.full_like(f.x, 5.0)) - 0.5) + 2.2 * (noise(np.floor(f.x / 6) * 1.7, np.full_like(f.x, 9.0)) - 0.5); Y = f.y - y0 - j * min(1, 0.3 + u * 2); s = np.abs(Y) - g
        if u <= 0:
            f.a[:] = (*BLACK, 255); q = math.exp(-t * 5); b = np.abs(Y)
            f.put(b < 0.6 + 3.2 * q * np.exp(-((f.x - HX) / 90) ** 2), COAL[3] if t < 0.06 else COAL[2] if t < 0.3 else COAL[1]); f.put((b < 0.6 + 1.6 * q) & (np.abs(f.x - HX) < 30 + 260 * q), COAL[3] if t < 0.2 else COAL[2])
        else:
            z = 150.0 / (g + 20); p.dy = np.clip((f.y - y0) * (max(1, z) - 1), -120, 120); p.gain[:] = 1 + 2.4 * max(0, 1 - u); night(f, s, COAL, heat=1.0, light=(0, 0), wrap=-1.0, t=t)
        fr.append((p, f))
    save_pull(OUT, "cn_open", fr, (HX, HY))


JOBS = {"wing_1": lambda: [C.walls(1, w) for w in ("", "_out", "_off")], "wing_2": lambda: [C.walls(2, w) for w in ("", "_out", "_off")], "wing_3": lambda: C.walls(3, ""), "wing_4": lambda: C.walls(4, ""), "stroke": lambda: [C.stroke(n) for n in (1, 2, 3)],
        "fold_1": lambda: fold(1), "fold_2": lambda: fold(2), "shut": shut, "rings": rings, "jaws": C.jaws, "bite": C.bite, "open": open_,
        "press": lambda: [press(OUT, "cn_press_%d_bend" % n, *a) for n, a in ((1, (1.35, 0.58)), (2, (0.80, 1.38)), (3, (0.52, 1.18)), (4, (1.30, 0.55, 26.0)))]}
if __name__ == "__main__":
    for n in ONLY or JOBS: JOBS[n]()
