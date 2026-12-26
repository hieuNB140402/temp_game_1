"""Devour the Light: python -I devour.py <rig dir> <out dir> [names]; every sheet twice (…_twin).
  maw         his chest torn open, ribs for teeth; then shut on the light, then thrown wide (half cells, pivot = the floor under him, 30 fps)
  pull        the light of the place running into him (behind both, 30 fps)      tongue_1 / _2   three tongues of night take hold of the hero (until the defence); _out: ripped home; _off: cut
  theft       the light torn off the hero (a hit)      roar_back / _front   all of it given back"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import UP, Figure  # noqa: E402
import syzareth_devour as dv  # noqa: E402
import syzareth_pose as vp  # noqa: E402
from hunt import STONE, gash, sm  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, TOTAL, VOID, abyss, capsule, noise, smoke, thread, west  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
fig = Figure(RIG); FORMS = {"": (TOTAL, None), "_twin": (SUN, MOON)}
W, H, HX, HY = 290, 168, 74.0, 146.0; BX = HX + dv.R / 4.96
BONE = ((44, 32, 28), (92, 74, 58), (158, 136, 100), (222, 204, 158))


def core(T: float) -> np.ndarray:
    """Where the ring in his chest is at game time T, in cells from the floor under him."""
    n = 3 if T >= dv.IMPACT[3] + dv.SPAN[3][0] else (2 if T >= dv.IMPACT[2] + dv.SPAN[2][0] else 1); c = fig.d["anims"]["atk_devour_%d" % n]
    return np.array(fig.at(vp.sample(c, float(np.clip(T - dv.IMPACT[n] - dv.SPAN[n][0], 0, c["duration"]))), "core", (0, 0), UP, 0.0, 0.0))


def open_(T: float) -> float:
    a, b, c = (T - dv.IMPACT[i] for i in (1, 2, 3)); o = sm((a + 0.95) / 0.12) * (1 + 0.12 * math.sin(T * 9))
    for z in (a, b): o += 0.45 * math.exp(-max(0, z) * 6) * (z > -0.02) - 0.18 * sm((z + 0.3) / 0.2) * (z < 0)
    if c > -1.0: o *= 1 - sm((c + 0.82) / 0.14)
    if c > -0.07: o = 1.65 * sm((c + 0.07) / 0.07) * (1 - sm((c - 0.62) / 0.26))
    return o


def rays(f, c, n, r0, r1, seed, a, b, w=1.2) -> None:
    for i in range(n):
        an = 2 * math.pi * (i + 0.6 * math.sin(i * 9.1 + seed)) / n; q = r1 * (0.45 + 0.55 * abs(math.sin(i * 5.3 + seed))); d = np.array([math.cos(an), math.sin(an)]); tn = a if (d[0] < 0 or not b) else b
        if q > r0 + 1: thread(f, [tuple(c + d * r0), tuple(c + d * q)], w, 0.25, (tn[3], tn[4], tn[5]))


def maw(sfx: str) -> None:
    a, b = FORMS[sfx]; w, h, cx, cy = 180, 210, 90.0, 196.0; fr = []; T0 = 0.5
    for k in range(int((dv.IMPACT[3] + 0.95 - T0) * 30)):
        T = T0 + (k + 0.5) / 30; f = Frame(w, h); c = core(T) * 2 + np.array([cx, cy]); o = open_(T); z = T - dv.IMPACT[3]; first = T - dv.IMPACT[1]
        if -1.0 < first < -0.93: rays(f, c, 9, 6, 26, 2.0, a, b)
        if -0.70 < z < -0.05:      # shut on it: it leaks out between the ribs, more and more
            g = (z + 0.70) / 0.65; rays(f, c, 13, 5, 10 + 44 * g ** 2, math.floor(T * 15) * 1.7, a, b, 1.0 + 1.5 * g); s = 5 + 9 * g + 1.5 * math.sin(T * 60) * g - np.hypot(f.x - c[0], f.y - c[1]) + 3 * (noise(f.x * 0.3, f.y * 0.3 + T * 9) - 0.5); side = west(f, c[0], T) if b else np.ones_like(s, bool)
            for tn, m in ((a, side), (b or a, ~side)): f.put((s > 0) & m, tn[3]); f.put((s > 1.6) & m, tn[4]); f.put((s > 3.4) & m, tn[5])
        if o > 0.05 or -0.86 < z < -0.05:
            q = max(o, 0.16); rx, ry = 13 * q, 30 * min(1.35, 0.55 + 0.6 * q) * sm(q * 4); u = (f.y - c[1]) / ry; crook = 5 * q * (noise(f.y * 0.10 + 3, np.full_like(f.x, 2.0)) - 0.5) * 2; sgx = np.where(f.x > c[0], 11.0, 0.0)
            tooth = np.abs(((f.y * 0.115 + sgx * 0.37) % 1) - 0.5) * 2; s = rx * np.clip(1 - np.abs(u) ** 1.25, -1, 1) * (0.62 + 0.75 * tooth * noise(f.y * 0.16 + sgx, np.full_like(f.x, 1.0 + 0.6 * T))) - np.abs(f.x - c[0] - crook)
            if o > 0.05:
                abyss(f, s, a, T, 0.25, 7.0, right=b, cx=c[0], light=(0.0, 0.0), stars=0.02, flow=(18, 0))
                if z > -0.07:      # the way out: all light
                    side = west(f, c[0], T) if b else np.ones_like(s, bool)
                    for tn, m in ((a, side), (b or a, ~side)): f.put((s > 1.2) & m, tn[3]); f.put((s > 2.6) & m, tn[4]); f.put((s > 4.4) & m, tn[5])
                    rays(f, c, 11, 8, 40 * min(1.3, o), math.floor(T * 20) * 1.3, a, b, 2.4)
            for i in range(5):      # the ribs, hinged at the sides, standing off him when he is open and locked over one another when he is shut
                v = (-0.66, -0.34, -0.02, 0.30, 0.60)[i]; e = 1 - abs(v) ** 1.25; by = c[1] + v * ry
                for sg in (-1, 1):
                    base = np.array([c[0] + sg * (rx * e + 3.0), by]); lift = (7 + 11 * (0.5 + 0.5 * math.sin(i * 4.1 + sg * 1.3))) * min(1.3, 0.4 + q); tip = np.array([c[0] + sg * (rx * e - 7 + 15 * min(1.2, q) * (0.3 if o < 0.3 else 1)) - (0 if o > 0.3 else sg * 5), by - lift * (0.25 + 0.75 * q) + 1.5 * sg * (o < 0.3)]); mid = (base + tip) / 2 + np.array([sg * 4.5 * min(1.2, q + 0.3), 2.5])
                    P = [base * (1 - t) ** 2 + mid * 2 * t * (1 - t) + tip * t * t for t in np.linspace(0, 1, 7)]
                    for lay, (dw, col) in enumerate(((1.4, BONE[0]), (0.4, BONE[1]), (-0.5, BONE[2]))):
                        for j in range(6): wd = (4.4 * (1 - j / 6.4) + dw); f.line(*P[j], *P[j + 1], max(0.6, wd * 0.8), max(0.5, wd * 0.8 - 0.7), col)
                    for j in range(5): f.line(P[j][0], P[j][1] - 0.9, P[j + 1][0], P[j + 1][1] - 0.9, 1.0, 0.8, BONE[3])
        fr.append(f)
    save(OUT, "maw" + sfx, fr, (cx, cy), fps=30.0)


def pull(sfx: str) -> None:
    a, b = FORMS[sfx]; fr = []; T0, T1 = 0.55, 2.62; r = np.random.default_rng(31); src = []
    for i in range(150):
        t0 = T0 + (T1 - 0.45 - T0) * (i / 150) ** 0.72; an = r.uniform(0, 2 * math.pi); q = r.uniform(60, 150); src.append((t0, an, q, r.uniform(0.34, 0.6), r.uniform(0.5, 1.15), r.uniform(0.7, 1.5)))
    for k in range(int((T1 - T0) * 30)):
        T = T0 + (k + 0.5) / 30; f = Frame(W, H); c = core(T) + np.array([BX, HY])
        for t0, an, q, dur, tw, wd in src:
            u = (T - t0) / dur
            if not 0 < u < 1.25: continue
            def at(v): v = float(np.clip(v, 0, 1)); rr = q * (1 - v ** 1.8); th = an + tw * v ** 1.5; return (c[0] + math.cos(th) * rr * 1.1, c[1] + math.sin(th) * rr * (0.75 if math.sin(th) < 0 else 0.42))
            h, tl = min(1.0, u), max(0.0, u - 0.25); pts = [at(tl + (h - tl) * i / 6) for i in range(7)]; tn = a if (pts[3][0] < c[0] or not b) else b; thread(f, pts, 0.25, wd, (tn[2], tn[3], tn[4]) if wd < 1.1 else (tn[3], tn[4], tn[5]))
        fr.append(f)
    save(OUT, "pull" + sfx, fr, (HX, HY), fps=30.0)


BOWS = {1: ((-46, -30, 5.0, -44), (-8, 4, 3.8, -26), (26, 20, 4.2, -10)), 2: ((-66, -70, 4.4, -50), (34, 28, 5.4, -14), (-22, -10, 4.0, -34))}      # how far a tongue bows up at a third and at two thirds, its girth, the height it bites


def tongues(n: int, what: int, sfx: str) -> None:
    a, b = FORMS[sfx]; T0 = dv.IMPACT[n]; fr = []; t0, t1 = ((-0.36, 0.34), (0.0, 0.34), (0.0, 0.42))[what]
    for k in range(int(round((t1 - t0) * 60))):
        t = t0 + (k + 1) / 60; f = Frame(W, H); c = core(T0 + t) + np.array([BX, HY]); s = np.full_like(f.x, -9.0); glow = []
        for i, (b1, b2, g, y) in enumerate(BOWS[n]):
            e = np.array([HX + 3 * (i - 1), HY + y]); d = 0.035 * i
            if what == 0: u = min(1.0, max(0.0, (t + 0.36 - d * (t < -0.05)) / 0.36)); reach = 0.16 * math.sin(math.pi * min(1, u * 1.6)) + u ** 3.4 * (1 if u > 0 else 0)
            elif what == 1: reach = 1 - sm(t / 0.24)
            else: reach = 0.42 * (1 - sm(t / 0.26))
            reach = min(1.0, reach); taut = 0.0 if what else sm((t + 0.02) / 0.1); wob = (4 * math.sin(t * 38 + i * 2) * (1 - taut) + 1.2 * math.sin(t * 90 + i) * taut)
            def at(v): bow = (3 * v * (1 - v) ** 2 * b1 + 3 * v * v * (1 - v) * b2) * (1 - 0.55 * taut) + wob * math.sin(math.pi * v); return c + (e - c) * v + np.array([0, bow])
            m = 30; P = [at(reach * j / m) for j in range(m + 1)]
            for j in range(m): wj = lambda q: g * (1 - 0.62 * q) + 1.3 * math.sin(q * 9 - t * 26 + i) * (1 - q); s = np.maximum(s, capsule(f, *P[j], *P[j + 1], max(0.8, 1.15 * wj(j / m)), max(0.8, 1.15 * wj((j + 1) / m))))
            if reach > 0.12:      # its end: two hooked jaws that close as it bites
                v = P[-1] - P[-3]; v /= np.hypot(*v) + 1e-6; nn = np.array([-v[1], v[0]]); gape = (4.6 if what == 0 else 3) * (1 - sm((t + 0.05) / 0.05) if what == 0 else 1) + 1.2
                for sg in (-1, 1): q1 = P[-1] + nn * sg * gape * (0.95 if sg < 0 else 0.7) + v * (4.5 if sg < 0 else 2.5); q2 = P[-1] + nn * sg * (gape * 0.55 - 1.2) + v * (17 if sg < 0 else 11); s = np.maximum(s, np.maximum(capsule(f, *P[-3], *q1, g * 0.62, g * 0.40), capsule(f, *q1, *q2, g * 0.40, 0.2)))      # two fangs, the upper one longer
            glow.append(P)
            if what == 2:      # the parts that were cut off fall and burn away
                for p in range(3): z = 0.45 + 0.19 * p; o = c + (e - c) * z + np.array([-40 * t * (p - 1) - 26 * t, (3 * z * (1 - z) ** 2 * b1 + 3 * z * z * (1 - z) * b2) * 0.5 + 250 * t * t - 40 * t * (p + 1)]); an = 5 * t * (p - 1.5) + 0.6; q = np.array([math.cos(an), math.sin(an)]) * 8 * (1 - t / 0.42); s = np.maximum(s, capsule(f, *(o - q), *(o + q), g * 0.7 * (1 - t / 0.4), g * 0.4 * (1 - t / 0.4)) + 2 * (noise(f.x * 0.3, f.y * 0.3 + t * 8) - 0.5))
        abyss(f, smoke(f, s, t + 2, 6, 0.5), a, t + 1, 0.4 * (what == 0 and t > -0.08), 3.0, right=b, cx=(HX + BX) / 2, stars=0.02, flow=(60, 0))
        if what == 1 or (what == 0 and t > -0.02):      # what it has bitten off runs up inside it
            for i, P in enumerate(glow):
                for q in range(3):
                    v = (t * 4.2 + q / 3 + i * 0.2) % 1; j = int((1 - v) * (len(P) - 5)); tn = a if (P[j][0] < (HX + BX) / 2 or not b) else b; thread(f, [tuple(x) for x in P[j:j + 5]], 0.3, 1.2, (tn[3], tn[4], tn[5]))
        fr.append(f)
    save(OUT, "tongue_%d%s%s" % (n, ("", "_out", "_off")[what], sfx), fr, (HX, HY))


def theft(sfx: str) -> None:
    """His own light, torn off him: a tattered bright shape that is drawn out long and swallowed."""
    a, b = FORMS[sfx]; fr = []; r = np.random.default_rng(8); src = [(r.uniform(-13, 13), r.uniform(-46, -2), r.uniform(0, 0.4), r.uniform(-0.35, 0.35), r.uniform(0.6, 1.5)) for _ in range(60)]; to = core(dv.IMPACT[1] + 0.1) + np.array([BX, HY])
    for k in range(30):
        t = (k + 1) / 60; f = Frame(W, H); u = t / 0.5
        for n in range(9):      # rags of light, each torn off at its own place, drawn out thin
            z = (u - 0.035 * n) / 0.7
            if not 0 < z < 1.1: continue
            x0, y0 = 10 * math.sin(n * 2.4 + 1), -6 - 4.6 * n; g = lambda q: min(1, max(0, q)) ** 2.4; at = lambda q: (HX + x0 + (to[0] - HX - x0) * g(q), HY + y0 + (to[1] - HY - y0) * g(q) - 9 * min(1, max(0, q)) ** 0.5 * (1 - g(q)) + 26 * math.sin(n * 1.7) * q * (1 - min(1, q))); tn = a if (x0 < 0 or not b) else b
            thread(f, [at(z - 0.30 + 0.30 * i / 6) for i in range(7)], 0.4, (3.4 + 1.6 * math.sin(n * 3)) * (1 - 0.5 * z) * sm(z * 3.2), (tn[3], tn[4], tn[5]))
        for x, y, t0, bow, w in src:
            v = (u - t0) / 0.6
            if not 0 < v < 1.2: continue
            def at(z): z = min(1, max(0, z)); e = z ** 2.0; return (HX + x + (to[0] - HX - x) * e, HY + y + (to[1] - HY - y) * e + bow * 70 * z * (1 - z))
            tn = a if (x < 0 or not b) else b; thread(f, [at(v - 0.22 + 0.22 * i / 4) for i in range(5)], 0.3, w, (tn[3], tn[4], tn[5]))
        fr.append(f)
    save(OUT, "theft" + sfx, fr, (HX, HY))


def roar(front: bool, sfx: str) -> None:
    """Clock: 0.10 s before the blow. A torrent out of his chest, through the hero, into the stones behind him."""
    a, b = FORMS[sfx]; fr = []; r = np.random.default_rng(77); end = np.array([HX - 34, HY + 2.0])
    slab = [(r.uniform(-26, 18), r.uniform(-150, 40), r.uniform(120, 330), r.uniform(3, 7), r.uniform(2, 4), r.uniform(-9, 9), r.uniform(0, 3), i % 2) for i in range(26)]
    for k in range(int(1.25 * 60)):
        t = -0.10 + (k + 1) / 60; f = Frame(W, H); c = core(dv.IMPACT[3] + t) + np.array([BX, HY]); d = end - c; L = np.hypot(*d); d = d / L; m = np.array([-d[1], d[0]]); m = m if m[1] > 0 else -m
        q = (f.x - c[0]) * d[0] + (f.y - c[1]) * d[1]; v = (f.x - c[0]) * m[0] + (f.y - c[1]) * m[1]; head = L * min(1.0, ((t + 0.10) / 0.10) ** 1.4); live = 1 - sm((t - 0.46) / 0.24); tail = L * sm((t - 0.50) / 0.30)
        prof = np.clip(q / L, 0, 1.3); beat = (0.8 + 0.5 * math.exp(-max(0, t) * 8)) * (1 + 0.10 * math.sin(t * 55)); wd = (1.5 + 19 * prof ** 0.62) * live * beat; sd_ = np.where(v < 0, 0.0, 40.0)
        fl = noise(q * 0.035 - t * 15, np.abs(v) * 0.05 + sd_); fl2 = noise(q * 0.10 - t * 30 + 50, np.abs(v) * 0.10 + sd_); s = wd * (0.55 + 0.95 * fl * (0.6 + 0.8 * fl2)) - np.abs(v)
        front_ = head - q + 26 * (noise(v * 0.20 + 7, np.full_like(v, t * 6)) - 0.7) * (head < L * 0.999); s = np.minimum(np.minimum(s, front_ * 0.7), (q - tail - 18 * (noise(v * 0.24, np.full_like(v, t * 9)) - 0.3) * (tail > 0)) * 0.7 + 2); s = np.minimum(np.where(q < -2, -9, s), HY + 4 - f.y)
        if live > 0.02:
            show = np.ones_like(s, bool) if not front else (f.x > HX + 40 + 26 * (fl - 0.5)); up = v < 6 * (fl - 0.5); Q = lambda tn, h, ly: abyss(f, np.where(h & show, s + 2.5, -9), tn, t + 1, 0.4, 5.0, light=(0, ly), stars=0.03, flow=(200 * d[0], -200 * d[1]))
            Q(a, np.ones_like(up), -1) if not b else (Q(a, up, -1), Q(b, ~up, 1))
            for tn, h in ((a, up), (b or a, ~up)):
                g = show & h & (s > 0.5); wave = v + 5 * np.sin(q * 0.07 - t * 24) * prof
                for fr_, sh_, w_ in ((0.17, 0.0, 0.17), (0.31, 21.0, 0.13)):
                    rg = 1 - np.abs(2 * noise(q * 0.028 - t * 13 + sh_, wave * fr_ + sh_) - 1); f.put(g & (rg > 1 - w_ * 2.2), tn[2]); f.put(g & (rg > 1 - w_ * 1.5), tn[3]); f.put(g & (rg > 1 - w_ * 0.85), tn[4]); f.put(g & (rg > 1 - w_ * 0.38), tn[5])
                mid = np.abs(wave) / (0.30 * wd + 0.8) + 0.7 * (fl2 - 0.5); f.put(g & (mid < 1.0), tn[3]); f.put(g & (mid < 0.72), tn[4]); f.put(g & (mid < 0.42), tn[5])
            if front:      # a few long tatters of it pass before the hero
                for i in range(7):
                    z = (t * 5 + i * 0.37) % 1; y = (i - 3) * 5.0 * live; p = [tuple(c + d * L * min(1, max(0, z + 0.05 * j - 0.1)) * 1.02 + m * y * min(1, z + 0.3)) for j in range(5)]; tn = a if (y < 0 or not b) else b
                    if 0 < t < 0.62: thread(f, p, 0.3, 1.5, (tn[3], tn[4], tn[5]))
        f.a[f.y > HY + 6] = 0
        if t > 0:      # where it goes into the floor
            u = min(1, t / 0.05) * (1 - sm((t - 0.5) / 0.55)); px = HX - 30
            if not front:
                qx = np.abs(f.x - px); hh = 46 * u * np.exp(-(qx / 17) ** 2) * (0.25 + 1.7 * np.clip(noise(f.x * 0.26, np.full_like(f.x, t * 7)) - 0.25, 0, 1)); s2 = np.minimum(hh - 0.8 - (HY + 3 - f.y), HY + 4 - f.y); abyss(f, s2, a, t, 0.8 * (t < 0.3), 2.0, right=b, cx=px, light=(0, -1)); s3 = (1 - np.hypot((f.x - px - 14) / (40 * min(1, t / 0.12) + 0.1), (f.y - HY - 1) / 5.0)) * 5 * (1 - sm((t - 0.75) / 0.38)) + 2.4 * (noise(f.x * 0.2, f.y * 0.5) - 0.5); abyss(f, s3, a, t, 0.4, 6.0, right=b, cx=px + 14, light=(0, -1), flow=(0, 10))
                f.a[(f.y > HY + 7)] = 0
            for x0, vx, vy, z, y1, sp, q0, sd in slab:
                if sd != front: continue
                y = HY - vy * t + 420 * t * t; x = px + x0 + vx * t
                if y > HY + 3 and t > 0.05: continue
                an = q0 + sp * t; co, sn = math.cos(an), math.sin(an); ax, bx = z * co, y1 * (0.45 + 0.55 * abs(math.sin(an * 1.3 + q0))); P = lambda u_, v_: (x + ax * u_ - bx * v_ * sn, y + z * sn * 0.7 * u_ + bx * v_); quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]
                f.poly(quad, STONE[0]); f.poly([(x + (p[0] - x) * 0.72, y - 0.7 + (p[1] - y) * 0.72) for p in quad], STONE[1] if (an % 3) < 1.6 else STONE[2]); f.line(*quad[1], *quad[2], 1.2, 0.8, (a if not b or sd else b)[4])
        fr.append(f)
    save(OUT, "roar_%s%s" % ("front" if front else "back", sfx), fr, (HX, HY))


CUT = ([(36, -20, -34, 18, 8.6, 4), (28, 2, -24, 28, 3.2, 3), (22, -34, -20, -8, 3.4, -3)], [(200, 340, 6.0, .46), (186, 390, 7.0, .5), (172, 340, 5.6, .46), (214, 260, 4.4, .42), (158, 250, 4.0, .4)])


def main() -> None:
    A = {"maw": maw, "pull": pull, "theft": theft, "roar": lambda s: (roar(True, s), roar(False, s)), "gash_d": lambda s: gash("gash_d", *CUT, tones=FORMS[s], sfx=s)}
    for n in (1, 2): A["tongue_%d" % n] = lambda s, n=n: [tongues(n, q, s) for q in range(3)]
    for n in ONLY or [x + s for x in A for s in FORMS]: s = "_twin" if n.endswith("_twin") else ""; A[n[: len(n) - len(s)]](s)


if __name__ == "__main__": main()
