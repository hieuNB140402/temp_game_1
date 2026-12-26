"""Two Halves: python -I halves.py <rig dir> <out dir> [names]. Pivot: the hero's feet, unless said.
  bleed_g / bleed_s   the night streaming out of the open side (loop; his chest)     rend  he tears himself apart (his chest)     streak  the silver half's way round the hero
  slash_u1 .. _u4     the four cuts: silver rising, gold falling, silver through, gold through        strain  threads between the halves, through the hero
  shut                they close on him        gash_u1 .. _u5  the wounds (hero's chest)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunt import gash, sm  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, abyss, capsule, noise, smoke, thread  # noqa: E402

OUT, ONLY = Path(sys.argv[2]), sys.argv[3:]


def bleed(w: str) -> None:
    """A torn curtain from skull to groin, blown away from the open side, that comes back on itself after 32 frames."""
    tn, sg = (SUN, 1) if w == "g" else (MOON, -1); W, H, cx, cy = 74, 76, 37, 40; fr = []; N = 32
    for k in range(N):
        a = k / N; f = Frame(W, H); d = (f.x - cx) * sg; y = f.y - cy; tau = math.tau
        lp = lambda sx, sy, s0: noise(f.x * sx * 1.0 + 40 + 2.2 * math.cos(tau * a) * 1.0 + s0, f.y * sy + 2.2 * math.sin(tau * a) + s0)
        ends = np.clip(1 - (np.abs(y + 1) / 34) ** 2.2, 0, 1); tongue = lp(0.015, 0.20, 3); fine = lp(0.05, 0.46, 60); reach = (3 + 27 * np.clip(tongue - 0.30, 0, 1) ** 1.25 + 9 * (fine - 0.5)) * ends
        s = np.minimum((reach - d) * 0.55, (d + 14) * 0.8)
        abyss(f, s, tn, 1.0 + 0.6 * math.sin(tau * a), 0.25, 5.0, light=(-0.8 * sg, -0.4), stars=0.03); f.a[d < -1 + 3 * noise(f.x * 0 + 7, f.y * 0.35)] = 0
        for i in range(3):      # sparks of the thread, drawn off
            u = (a + i * 0.37) % 1; yy = cy - 28 + i * 9 + 3 * math.sin(tau * a + i); x = cx + sg * (4 + 30 * u); f.line(x, yy - 3 * u, x - sg * 4 * (1 - u), yy - 2 * u, 1.3 * (1 - u) + 0.3, 0.5, tn[3 + (i % 2)])
        fr.append(f)
    save(OUT, "bleed_" + w, fr, (cx, cy), loop=True)


def rend() -> None:
    """The seam bursts: a column of torn light, the night thrown out on both sides, each in its colour."""
    W, H, cx, cy = 200, 150, 100, 88; fr = []; r = np.random.default_rng(4); rag = [(r.choice([-1, 1]), r.uniform(-62, 44), r.uniform(120, 330), r.uniform(3, 7), r.uniform(-60, 30)) for _ in range(16)]
    for k in range(36):
        t = (k + 1) / 60; f = Frame(W, H); s = np.full_like(f.x, -9.0)
        for sg, y0, v, z, vy in rag:
            e = 1 - math.exp(-t * 6); x = cx + sg * v * e * 0.27; y = cy + y0 + vy * t + 60 * t * t; q = z * (1 - t / 0.6) ** 0.8; L = 16 * math.exp(-t * 5)
            if q > 0.4: s = np.maximum(s, capsule(f, x, y, x - sg * L, y - vy * 0.03, q, q * 0.3))
        s = smoke(f, s + 2.4 * (noise(f.x * 0.2, f.y * 0.2 + t * 6) - 0.55), t, 5, 0.0, 3.0); abyss(f, s, SUN, t, max(0, 1 - t / 0.2), 5.0, right=MOON, cx=cx, stars=0.03, glow=1.2)
        w = 5.5 * max(0, 1 - t / 0.17) * (0.25 + 1.3 * noise(f.y * 0.30 + 5, f.y * 0 + t * 14)) * np.clip(1.15 - np.abs(f.y - cy - 4) / 56, 0, 1)
        f.put(np.abs(f.x - cx) < w * 1.9, np.array(SUN[4])); f.put((np.abs(f.x - cx) < w * 1.9) & (f.x > cx), MOON[4]); f.put(np.abs(f.x - cx) < w, (255, 252, 236)); fr.append(f)
    save(OUT, "rend", fr, (cx, cy))


def streak() -> None:
    """Where the silver half passed: a long rag of night low behind the hero, from his place on the right to the hero's left. Clock 0 = the tear."""
    W, H, cx, cy = 190, 90, 56, 84; fr = []
    for k in range(48):
        t = (k + 1) / 60; f = Frame(W, H); h = 113 - 155 * sm(t / 0.42); tail = 113 - 155 * sm((t - 0.16) / 0.5); s = np.full_like(f.x, -9.0); P = lambda q: (cx + q, cy - 34 - 8 * math.sin((113 - q) / 155 * math.pi))
        if tail - h > 3:
            n = 14
            for i in range(n): a, b = h + (tail - h) * i / n, h + (tail - h) * (i + 1) / n; s = np.maximum(s, capsule(f, *P(a), *P(b), 15 * (1 - i / n) ** 0.7 + 1, 15 * (1 - (i + 1) / n) ** 0.7 + 1))
            s += 9 * (noise(f.x * 0.05 + t * 2, f.y * 0.22) - 0.62) + 3 * (noise(f.x * 0.2, f.y * 0.3 + t * 5) - 0.5)
        abyss(f, s, MOON, t, 0.2, 5.0, stars=0.03, flow=(30, 0)); fr.append(f)
    save(OUT, "streak", fr, (cx, cy))


# the claws' ways: [(points), half width], the time they take, colours
def arc(x0, y0, x1, y1, bow, n=18):
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; return [(x0 + (x1 - x0) * u + nx * bow * 4 * u * (1 - u), y0 + (y1 - y0) * u + ny * bow * 4 * u * (1 - u)) for u in np.linspace(0, 1, n)]


SLASH = {"slash_u1": (MOON, 0.10, [(arc(-36 + i * 5, -8 + i * 3, 30 + i * 6, -70 + i * 8, 13 - i), w) for i, w in enumerate((4.2, 6.4, 4.8))]),
         "slash_u2": (SUN, 0.10, [(arc(36 - i * 5, -84 + i * 2, -26 + i * 9, -2, -15 + i * 3), w) for i, w in enumerate((5.0, 7.6, 5.4))]),
         "slash_u3": (MOON, 0.13, [(arc(-52, -48 + i * 11, 74, -36 + i * 9, -9 + i * 5), w) for i, w in enumerate((4.6, 7.4, 4.8))]),
         "slash_u4": (SUN, 0.13, [(arc(78, -52 + i * 12, -50, -30 + i * 8, 10 - i * 5), w) for i, w in enumerate((5.0, 8.2, 5.2))])}


def slash(name: str) -> None:
    tn, way, cl = SLASH[name]; W, H, cx, cy = 178, 116, 76, 104; fr = []; pre = 0.06
    for k in range(int((way + 0.36) * 60)):
        t = (k + 1) / 60; f = Frame(W, H); s = np.full_like(f.x, -9.0); er = sm((t - way) / 0.30); hot = max(0, 1 - max(0, t - way * 0.6) / 0.14); tips = []
        for j, (P, wd) in enumerate(cl):
            u1 = min(1, (t + 0.012 - j * 0.008) / way); u0 = 0.92 * sm((t - way * 0.75 - j * 0.02) / 0.34)
            if u1 <= u0 + 0.02: continue
            n = len(P) - 1; Q = lambda u: np.array(P[min(n, int(u * n))]) * (1 - (u * n) % 1 if u < 1 else 1) + (np.array(P[min(n, int(u * n) + 1)]) * ((u * n) % 1) if u < 1 else 0); m = 22; us = np.linspace(u0, u1, m); g = lambda u: wd * (math.sin(math.pi * min(1, 0.06 + 0.94 * ((u - u0) / (u1 - u0 + 1e-6)) ** 1.5)) ** 0.7) * (1 - 0.75 * er) * min(1, (u1 - u0) / 0.45)
            for a, b in zip(us, us[1:]): s = np.maximum(s, capsule(f, *(Q(a) + (cx, cy)), *(Q(b) + (cx, cy)), g(a), g(b)))
            tips.append(Q(u1) + (cx, cy))
        s = np.where(s > -7, s + (1.6 + 4 * er) * (noise(f.x * 0.16, f.y * 0.16 + t * 3) - 0.55), s); abyss(f, s, tn, t, hot, 4.0, stars=0.04, flow=(20, 0), glow=1.5)
        if t < way + 0.03:
            for x, y in tips: f.line(x - 1.5, y, x + 1.5, y, 2.6, 2.6, tn[5])
        fr.append(f)
    save(OUT, name, fr, (cx, cy))


def strain() -> None:
    """Clock 0 = 0.86 s before they close. The two open sides reach for each other through the hero: threads, more and tighter, shaking; the room's light runs along them."""
    W, H, cx, cy = 100, 104, 50, 96; fr = []; r = np.random.default_rng(9); T = [(r.uniform(-86, -12), r.uniform(-86, -12), r.uniform(0, 0.5), r.uniform(0.5, 1.3), r.uniform(0, 6)) for _ in range(5)]
    for k in range(int((0.86 + 0.34) * 60)):
        t = (k + 1) / 60; f = Frame(W, H); gx = -27 - 5 * sm((t - 0.5) / 0.24) + 34 * max(0, (t - 0.74) / 0.12) ** 2; sx = 29 + 4 * sm((t - 0.5) / 0.24) - 34 * max(0, (t - 0.74) / 0.12) ** 2
        if t > 0.84: fr.append(f); continue
        for ya, yb, t0, w, ph in T:
            u = min(1, (t - t0) / 0.14)
            if u <= 0: continue
            sh = 2.2 * t * math.sin(t * 70 + ph); mid = 15 * (1 - 0.8 * sm(t / 0.8)) * math.sin(ph * 2); pt = []
            for q in np.linspace(0, 1, 11): pt.append((cx + gx + (sx - gx) * q, cy + ya + (yb - ya) * q + (mid + sh) * 4 * q * (1 - q)))
            m = 5; a = max(2, int(5 * u) + 1); thread(f, pt[:a][::-1], 0.5 * w, 1.3 * w, (SUN[2], SUN[3], SUN[5])); b = pt[::-1][:a]; thread(f, b[::-1], 0.5 * w, 1.3 * w, (MOON[2], MOON[3], MOON[5]))
            q = (t * 2.2 + ph) % 1
            if u >= 1: x, y = pt[int(q * 10)]; f.line(x - 1.5, y, x + 1.5, y, 1.2, 1.2, (255, 252, 236))
        fr.append(f)
    save(OUT, "strain", fr, (cx, cy))


def shut() -> None:
    """They meet: all the light there is goes into one upright line, then the night bursts out of it, amber to the left, indigo to the right, and tears off."""
    W, H, cx, cy = 230, 180, 115, 152; fr = []; r = np.random.default_rng(12); rag = [(math.radians(q + r.uniform(-7, 7)), r.uniform(200, 460), r.uniform(4, 10), r.uniform(0.32, 0.62)) for q in np.linspace(-172, -8, 15)]
    for k in range(46):
        t = (k + 1) / 60; f = Frame(W, H); s = np.full_like(f.x, -9.0)
        for q, v, z, life in rag:
            u = t / life
            if u >= 1: continue
            e = lambda z_: v * 0.30 * (1 - math.exp(-z_ * 6.5)); x, y = cx + e(t) * math.cos(q), cy - 40 + e(t) * math.sin(q) * 0.9 + 50 * t * t; e0 = e(max(0, t - 0.085)); xb, yb = cx + e0 * math.cos(q), cy - 40 + e0 * math.sin(q) * 0.9 + 50 * t * t; w = z * (1 - u) ** 0.7
            s = np.maximum(s, capsule(f, x, y, xb, yb, w * 0.4, w))
        s = np.where(f.y < cy + 5, smoke(f, s + 4.5 * (noise(f.x * 0.13, f.y * 0.13 + t * 5) - 0.56), t, 7 * max(0, 1 - t * 1.6), 0, 3.0), -9); abyss(f, s, SUN, t, max(0, 1 - t / 0.16), 5.0, right=MOON, cx=cx, stars=0.04, glow=1.4)
        w = (7 * max(0, 1 - t / 0.13) ** 1.2) * (0.25 + 1.3 * noise(f.y * 0.28, f.y * 0 + t * 16)) * np.clip((f.y - 34) / 50, 0, 1); on = (np.abs(f.x - cx) < w * 2) & (f.y < cy + 3); f.put(on & (f.x < cx), SUN[4]); f.put(on & (f.x >= cx), MOON[4]); f.put((np.abs(f.x - cx) < w) & (f.y < cy + 3), (255, 252, 236))
        for i in range(12):      # rays along the floor
            a = -math.pi * (i + 0.5) / 12; L = 96 * min(1, t / 0.05) * max(0, 1 - t / 0.2) * (0.5 + 0.5 * abs(math.sin(i * 5.1)))
            if L > 4: tn = SUN if math.cos(a) < 0 else MOON; f.line(cx + 12 * math.cos(a), cy - 40 + 12 * math.sin(a), cx + (12 + L) * math.cos(a), cy - 40 + (12 + L) * math.sin(a) * 0.9, 2.2 * (1 - t / 0.2), 0.4, tn[5])
        fr.append(f)
    save(OUT, "shut", fr, (cx, cy))


CUTS = {"gash_u1": (MOON, None, [(-22, 26, 20, -30, 5.8, 5), (-30, 14, 8, -34, 3.8, 4), (-8, 30, 28, -18, 3.8, 5)], [(-45, 330, 5.6, .44), (-28, 290, 4.8, .4), (-64, 290, 4.6, .4)]),
        "gash_u2": (SUN, None, [(22, -36, -18, 26, 6.6, -6), (10, -40, -28, 14, 4.0, -5), (30, -24, -4, 30, 4.0, -5)], [(205, 330, 6.0, .46), (180, 300, 5.0, .42), (228, 260, 4.4, .4)]),
        "gash_u3": (MOON, None, [(-40, -4, 40, 2, 7.0, -4), (-34, -16, 36, -12, 3.8, -3), (-34, 10, 34, 16, 3.8, -3)], [(2, 420, 7.0, .48), (-12, 360, 5.4, .44), (14, 340, 5.0, .42)]),
        "gash_u4": (SUN, None, [(42, -8, -40, 4, 7.6, 4), (36, -20, -34, -8, 4.2, 3), (36, 8, -34, 18, 4.2, 3)], [(178, 430, 7.4, .5), (192, 370, 5.8, .46), (164, 350, 5.4, .44)]),
        "gash_u5": (SUN, MOON, [(0, -52, 0, 36, 8.6, 2), (-20, -30, 20, 16, 4.8, 3), (20, -30, -20, 16, 4.8, -3)], [(-168, 380, 7.4, .5), (-12, 380, 7.4, .5), (-140, 330, 5.8, .46), (-40, 330, 5.8, .46), (-90, 400, 6.6, .5)])}


def main() -> None:
    A = {"bleed_g": lambda: bleed("g"), "bleed_s": lambda: bleed("s"), "rend": rend, "streak": streak, "strain": strain, "shut": shut}; A.update({n: (lambda n=n: slash(n)) for n in SLASH}); A.update({n: (lambda n=n, c=c: gash(n, c[2], c[3], tones=(c[0], c[1]))) for n, c in CUTS.items()})
    for n in ONLY or A: A[n]()


if __name__ == "__main__": main()
