"""What falls out of the joined eclipse, and how it comes apart: python -I umbral.py <rig dir> <out dir> [names]
  fall_back, fall_front  Syzygy's last blow, the shadow of the great disc (skies.py): two threads of light find the hero, then the shadow itself comes down between them, black and full of
                         stars, its edges burning like the crown it hangs from; hoops of eclipsed light run down it; on the floor a wreath stands up. Pivot: his feet. From 0.12 s before.
  parting_total/_twin    his end: the eclipse in his chest swallows him; then the moon slides off the sun. Pivot: his chest ring; one cell is one of his own pixels."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import Frame, save  # noqa: E402
from skies import BLOOD, CX, CY, HX, HY, H, R, T_MOON, T_SUN, W, crown, moon_face, put, sm, sun_face  # noqa: E402
from umbra import TOTAL, VOID, capsule, noise  # noqa: E402

OUT, ONLY = Path(sys.argv[2]), sys.argv[3:]; TAU = math.tau
TX, TY = HX, HY - 23; AX, AY = TX - CX, TY - CY; LEN = math.hypot(AX, AY); UX, UY = AX / LEN, AY / LEN      # from the disc's middle to his chest
LEAD, LIFE = 0.12, 0.74


def beam(f: Frame):
    """s: along the shadow (0 the disc, 1 him); q: across it, + on the silver side; flat: the ellipse it stands on."""
    dx, dy = f.x - CX, f.y - CY; return (dx * UX + dy * UY) / LEN, dx * UY - dy * UX, np.hypot((f.x - HX) / 1.0, (f.y - HY) / 0.24)


def width(t: float, s):
    o = 0.10 * sm(t / 0.02) + 0.95 * sm(t / 0.05) + 0.12 * math.exp(-((t - 0.07) / 0.04) ** 2); o *= 1 - sm((t - 0.40) / 0.16)
    return o * np.where(s < 1, 12 + (R * 0.93 - 12) * (1 - np.clip(s, 0, 1)) ** 1.15, 12 + 26 * (np.maximum(s, 1) - 1))      # a true shadow: it narrows to a point, and beyond him it opens


def hoops(t: float) -> list:
    """Where the rings of light are: (s, strength), falling faster and faster."""
    out = []
    for t0 in (0.01, 0.07, 0.13, 0.19, 0.25, 0.31):
        u = (t - t0) / 0.15
        if 0 < u < 1: out.append((0.36 + 0.92 * u ** 1.25, 1 - 0.3 * u))
    return out


def ring(f: Frame, s0: float, w: float, g: float, front: bool) -> None:
    x, y = CX + AX * s0, CY + AY * s0; c, k = UY, -UX      # it lies across the shadow
    a, b = (f.x - x) * c + (f.y - y) * k, -(f.x - x) * k + (f.y - y) * c; r1, r2 = w * 1.18 + 2, (w * 1.18 + 2) * 0.27; e = np.hypot(a / r1, b / r2); half = b > 0 if front else b <= 0; th = 2.4 / r2
    for lo, hi, i in ((1 - th * 0.5, 1 + th * 0.95, 2), (1 - th * 0.4, 1 + th * 0.55, 4), (1 - th * 0.22, 1 + th * 0.22, 6)): m = half & (e > lo) & (e < hi); put(f, m & (a < 0), T_SUN, i); put(f, m & (a >= 0), T_MOON, i)


SPIKES = [(a, l, w, p) for a, l, w, p in zip(*(lambda r: (np.linspace(0, TAU, 27)[:-1] + r.uniform(-0.08, 0.08, 26), r.uniform(9, 16, 26) + 12 * (r.random(26) > 0.66), r.uniform(5.0, 8.0, 26), r.uniform(0, 0.05, 26)))(np.random.default_rng(6)))]


def wreath(f: Frame, t: float, front: bool) -> None:
    """The crown of the eclipse, thrown on the floor: it runs outwards and its points stand up and lean out."""
    if t < 0: return
    rad = 18 + 50 * (1 - math.exp(-t * 6.5)); live = sm(t / 0.05) * (1 - sm((t - 0.26) / 0.30))
    if live <= 0.02: return
    for a, l, w, p in SPIKES:
        c, s = math.cos(a), math.sin(a)
        if (s > 0) != front: continue
        x, y = HX + rad * c, HY + rad * 0.20 * s; h = l * live * (1.15 if abs(c) > 0.6 else 0.75) * (1 + 0.15 * math.sin(t * 40 + p * 200)); tip = (x + c * h * 0.75, y - h); T = T_SUN if c < 0.08 else T_MOON
        if t < p: continue
        for i, u in ((1, 1.0), (3, 0.72), (4, 0.46), (6, 0.20)): f.line(x, y, x + (tip[0] - x) * u, y + (tip[1] - y) * u, w * (0.55 + 0.45 * u), 0.4, tuple(int(v) for v in T[i]))


ROCK = [tuple(v) for v in np.random.default_rng(21).uniform([-1, 0.2, 1.6, -7, 0], [1, 1, 4.4, 7, 6], (26, 5))]


def fall(front: bool) -> None:
    fps = 30.0; fr = []
    for k in range(int((LEAD + LIFE) * fps)):
        t = -LEAD + (k + 0.5) / fps; f = Frame(W, H); s, q, flat = beam(f); side = q > 1.4 * (np.floor(3 * noise(s * 9, s * 0 + 4)) - 1); floor = f.y < HY + 3 * np.sin(f.x * 0.4)
        edge = (np.hypot(f.x - CX, f.y - CY) > R * 1.08) & (s > 0)
        if t < 0:      # two threads of light leave the shoulders of the disc and close on him
            u = sm((t + LEAD) / LEAD * 1.15)
            for sg, T in ((-1, T_SUN), (1, T_MOON)):
                x0, y0 = CX + UY * sg * R * 0.95 + UX * R * 0.4, CY - UX * sg * R * 0.95 + UY * R * 0.4; x1, y1 = TX + 4, TY - 2 + sg * 2; pt = lambda v: (x0 + (x1 - x0) * v + UY * sg * 7 * math.sin(math.pi * v), y0 + (y1 - y0) * v - UX * sg * 7 * math.sin(math.pi * v))
                P = [pt(u * i / 14) for i in range(15)]
                if front:
                    for (xa, ya), (xb, yb) in zip(P, P[1:]): put(f, capsule(f, xa, ya, xb, yb, 1.5, 1.5) > 0, T, 3)
                    for (xa, ya), (xb, yb) in zip(P[6:], P[7:]): put(f, capsule(f, xa, ya, xb, yb, 0.7, 0.7) > 0, T, 6)
                    put(f, np.abs(f.x - P[-1][0]) + np.abs(f.y - P[-1][1]) < 3.5, T, 6)
            fr.append(f); continue
        w = width(t, s); d = np.abs(q) - w; at = w * 0 + (w > 0.6)
        flow = lambda n, v, o: noise(s * n - t * v + o, np.where(side, 40.0, 7.0) + s * 0)
        L = (4.0 + 24 * np.where(s > 1, 1.5, 1.0) * np.clip(0.62 * flow(11, 13, 0) + 0.38 * flow(27, 24, 9) - 0.40, 0, 1) * 2.0) * np.clip(w / 11, 0, 1) * (0.75 + 0.35 * np.clip(s, 0, 1.6))
        if not front:
            for T, hf in ((T_SUN, ~side), (T_MOON, side)):
                for i, u in ((1, 1.0), (2, 0.74), (3, 0.48), (4, 0.28), (5, 0.14)): put(f, edge & floor & hf & (at > 0) & (d >= -0.6) & (d < L * u), T, i)
                put(f, edge & floor & hf & (at > 0) & (np.abs(d) < 0.95), T, 6)
            ins = edge & floor & (d < -0.9); put(f, ins, T_SUN, 0)
            neb = noise(q * 0.10 + 20, s * 5 - t * 9) * 0.6 + noise(q * 0.24, s * 13 - t * 16) * 0.4      # what is inside: other skies, falling
            for T, hf in ((T_SUN, ~side), (T_MOON, side)): put(f, ins & hf & (neb > 0.57), T, 1); put(f, ins & hf & (neb > 0.68), T, 2)
            col = np.floor(q / 2.0); rnd = noise(col * 7.31 + 11, col * 0 + 3); star = ((s * 2.6 - t * (5 + 6 * rnd) + rnd * 17) % 1.0); put(f, ins & (rnd > 0.52) & (star < 0.055 + 0.05 * rnd) & (np.floor(q) % 2 == 0), T_MOON, 5); put(f, ins & (rnd < 0.40) & (star < 0.045) & (np.floor(q) % 2 == 0), T_SUN, 5)
        for s0, g in hoops(t): ring(f, s0, float(width(t, np.array(s0))) * 1.05 + 2, g, front)
        wreath(f, t, front)
        if front:
            for i, (px, sp, z, spin, ph) in enumerate(ROCK):      # stones leave the floor; when it is over they remember their weight
                x = HX + px * 58; up = 62 * sp * sm(t / 0.42) - 420 * max(0.0, t - 0.42) ** 2; y = HY + 3 - up
                if y < HY + 4: f.shard(x + 3 * math.sin(ph + t * 5), y, ph + spin * t, z, (20, 18, 24), (58, 54, 66), tuple(int(v) for v in (T_SUN if px < 0 else T_MOON)[4]))
        fr.append(f)
    save(OUT, "fall_front" if front else "fall_back", fr, (HX, HY), fps=fps)


def parting(form: str) -> None:
    """Clock 0 = 1.0 s of the clip "defeated". To 1.08 he goes into it; at 1.30 the first light breaks past the moon; at 1.76 it is day."""
    r = np.random.default_rng(44); w, h = 330, 250; cx, cy = 190.0, 125.0; fr = []; tone = None if form == "twin" else np.array((VOID,) + tuple(TOTAL), np.uint8); A, B = (T_SUN, T_MOON) if tone is None else (tone, tone)
    th = [(r.uniform(0, TAU), r.uniform(80, 122), r.uniform(0.0, 0.8), r.uniform(0.34, 0.6), r.uniform(0.8, 2.4)) for _ in range(46)]
    for k in range(126):
        t = (k + 1) / 60; f = Frame(w, h)
        for q0, D, t0, life, wd in th:      # what he is made of runs into it
            u = (t - t0) / life
            if not 0 < u < 1: continue
            pos = lambda v: (cx + D * (1 - v ** 2) * math.cos(q0 + 1.3 * v ** 1.6), cy + D * (1 - v ** 2) * math.sin(q0 + 1.3 * v ** 1.6) * 0.92); P = [pos(max(0, u - 0.06 * j)) for j in range(6)]; T = A if P[0][0] < cx else B
            for j in range(5): put(f, capsule(f, *P[j], *P[j + 1], wd * (1 - j / 5) + 0.7, wd * (1 - (j + 1) / 5) + 0.7) > 0, T, 3)
            for j in range(4): put(f, capsule(f, *P[j], *P[j + 1], wd * (1 - j / 5), wd * (1 - (j + 1) / 5)) > 0, T, 0)
        R0 = 7 + 14 * sm(t / 0.5) + 21 * sm((t - 0.70) / 0.36) + 1.2 * math.sin(t * 34) * (0.3 < t < 1.08); part = sm((t - 1.22) / 0.62) ** 1.35; away = sm((t - 1.74) / 0.34); dist = np.hypot(f.x - cx, f.y - cy)
        if t < 1.22:
            crown(f, cx, cy, R0, t, 0.45 + 0.75 * sm((t - 0.80) / 0.26) - 0.35 * sm((t - 1.08) / 0.12), 7.0, tone); put(f, dist < R0 - 0.1, A, 0)
        else:
            mx, my = cx - 1.72 * R0 * part, cy - 1.05 * R0 * part; rs = R0 * (1 - away)
            if rs > 1:
                crown(f, cx, cy, rs, t, (0.85 - 0.25 * part) * (1 - away) + 0.12, 7.0, T_SUN if part > 0.10 else tone)
                if part > 0.004: sun_face(f, cx, cy, rs, t, 7.0)
            rm = R0 * 1.01 * (1 - 0.9 * away); hm = np.hypot(f.x - mx, f.y - my)
            if part < 0.10: put(f, hm < rm, A, 0)
            elif rm > 2: moon_face(f, mx, my, rm, 5.0, max(0.0, 1.0 - 1.5 * part), 1.0, 1.0); put(f, (hm < rm) & (hm > rm - 1.0) & (dist < rs), A, 0)
            z = (t - 1.24) / 0.34
            if 0 < z < 1: s = 46 * math.sin(math.pi * z ** 0.6); ax, ay = np.abs(f.x - cx - R0 * 0.95), np.abs(f.y - cy - R0 * 0.26); put(f, (ax * ay < s * 0.75) & (ax + ay < s), T_SUN, 4); put(f, (ax * ay < s * 0.40) & (ax + ay < s * 0.86), T_SUN, 5); put(f, (ax * ay < s * 0.16) & (ax + ay < s * 0.75), T_SUN, 6)
        for i in range(34):      # at the last only sparks of it are left, going up
            z = (t - 1.66 - 0.010 * i) / 0.42
            if 0 < z < 1: a, l = i * 2.399, 12 + (i * 13 % 43); T = T_SUN if i % 3 else T_MOON; put(f, (np.abs(f.x - cx - l * math.cos(a) * (0.6 + z) - (0 if i % 3 else -1.7 * R0)) < 1.6 * (1 - z) + 0.4) & (np.abs(f.y - cy - l * math.sin(a) * 0.8 + 50 * z) < 1.6 * (1 - z) + 0.4), T, 5 if i % 2 else 6)
        fr.append(f)
    save(OUT, "parting_" + form, fr, (cx, cy))


if __name__ == "__main__":
    for n, fn in {"fall_back": lambda: fall(False), "fall_front": lambda: fall(True), "parting_total": lambda: parting("total"), "parting_twin": lambda: parting("twin")}.items():
        if not ONLY or n in ONLY: fn()
