"""Azkarn's state effects: python -I states.py <out dir> <rig source dir> [names]. One cell is one of his own pixels; played on the rig by "loops" (azkarn_states.META).
sparks: a blow on the black sun; spill: what the racing ring throws off; thud: the scythe's butt on the stone; strike: the clock stops; fuse: the ring burns down; sun: the dead sun opens."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "rig/tools"))
import cut_parts as cp  # noqa: E402
from kit import ASH, COAL, FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, save  # noqa: E402

OUT, SRC = Path(sys.argv[1]), Path(sys.argv[2]); TAU = math.tau
HOT = (LIGHT, GOLD, FIRE, RED, WINE)
out3 = lambda u: 1 - (1 - u) ** 3


def ember(f: Frame, x, y, x0, y0, u, big=False) -> None:
    """One spark: a hot head and a tail along its own way, cooling as it goes."""
    c = HOT[min(4, int(u * 5))]; t = HOT[min(4, int(u * 5) + 1)]
    f.line(x0, y0, x, y, 0.6, 1.5 if big else 1.0, t); f.disc(x, y, 1.25 if big and u < 0.6 else 0.72, c)


def fly(f, r_list, t, cx, cy, g=170.0, drag=1.5) -> None:
    for q, v, life, d0, big in r_list:
        if t >= life: continue
        p = lambda s: (cx + d0 * math.cos(q) + v * (1 - math.exp(-drag * s)) / drag * math.cos(q), cy + d0 * math.sin(q) + v * (1 - math.exp(-drag * s)) / drag * math.sin(q) + g * s * s / 2)
        x, y = p(t); a, b = p(max(0, t - 0.045)); ember(f, x, y, a, b, t / life, big)


def sparks() -> None:
    r = np.random.default_rng(4); W, H, cx, cy = 150, 110, 34.0, 56.0; fr = []
    li = [(math.radians(r.uniform(-62, 36)), r.uniform(110, 300), r.uniform(.2, .46), 4, i % 4 == 0) for i in range(15)]
    gl = [(math.radians(a), v, s, w) for a, v, s, w in ((-34, 150, 4.2, 9), (-8, 190, 5.2, -7), (17, 135, 3.6, 12), (-55, 105, 3.2, -11))]
    for k in range(29):
        f, t = Frame(W, H), (k + 1) / 60
        if k < 5:      # the flash: a crooked star torn towards his back
            for a, l in ((-8, 26), (-42, 17), (24, 15), (-80, 9), (70, 8), (172, 8)): q = math.radians(a); f.line(cx, cy, cx + l * (1 - k * .16) * math.cos(q), cy + l * (1 - k * .16) * math.sin(q), 4.4 - k * .7, 0.4, (LIGHT, GOLD, GOLD, FIRE, RED)[k])
        for q, v, s, w in gl:
            if t < 0.42: d = v * (t - 0.7 * t * t); f.shard(cx + 4 + d * math.cos(q), cy + d * math.sin(q) + 150 * t * t, q + w * t, s * (1 - t / 0.42) ** 0.5, INK, COAL, FIRE if t < 0.2 else RED)
        fly(f, li, t, cx, cy); fr.append(f)
    save(OUT, "sparks", fr, (cx, cy))


def spill() -> None:
    """A second of sparks that leave the turning ring along its rim and fall; it closes on itself."""
    r = np.random.default_rng(12); W, H, cx, cy = 150, 140, 75.0, 52.0; N = 60; fr = []
    li = [(r.uniform(0, TAU), i / 22 + r.uniform(0, .03), r.uniform(.42, .8), r.uniform(45, 95), i % 5 == 0) for i in range(22)]
    for k in range(N):
        f = Frame(W, H)
        for a, ph, life, v, big in li:
            t = (k / N - ph) % 1.0
            if t >= life: continue
            p = lambda s: (cx + 31 * math.cos(a) - v * s * math.sin(a), min(cy + 31 * math.sin(a) + v * s * math.cos(a) + 120 * s * s, 129.0))
            x, y = p(t); x0, y0 = p(max(0, t - 0.05)); ember(f, x, y, x0, y0, t / life, big)
        fr.append(f)
    save(OUT, "spill", fr, (cx, cy), loop=True)


def thud() -> None:
    r = np.random.default_rng(9); W, H, cx, cy = 92, 44, 46.0, 36.0; fr = []
    st = [(r.uniform(-2.7, -0.45), r.uniform(60, 135), r.uniform(1.3, 2.7), r.uniform(-12, 12)) for _ in range(11)]
    cr = [(1, .10, 24), (-1, .16, 20), (1, -.12, 13), (-1, -.2, 12)]
    for k in range(34):
        f, t = Frame(W, H), (k + 1) / 60; u = t / 0.57
        for s, sl, l in cr:      # the stone cracks, the cracks glow and go dark
            x, y = cx, cy
            for i in range(4):
                g = min(1.0, max(0.0, out3(min(1, t / .12)) * 4 - i))
                if g <= 0 or u > .92: break
                x1, y1 = x + s * l / 4 * g, y + (sl * l / 4 + (0.9 if i % 2 else -0.7)) * g; f.line(x, y, x1, y1, 1.6 - .3 * i, 1.2 - .25 * i, HOT[min(4, int(u * 5.4))] if u < .75 else INK); x, y = x1, y1
        for s in (-1, 1):      # ash runs low along the floor
            for i in range(5): d = (6 + 6 * i) * out3(min(1, u * 1.15)); rad = (3.1 - .35 * i) * math.sin(math.pi * min(1, u * .9 + .12)); f.disc(cx + s * d, cy + 1 - rad * .5, max(0, rad), COAL if i % 2 else ASH, .62)
        for q, v, s, w in st:
            x, y = cx + v * t * math.cos(q), cy + v * t * math.sin(q) + 260 * t * t
            if y < cy + 3: f.shard(x, y, w * t, s, INK, COAL, ASH)
        if k < 4: f.line(cx, cy + 1, cx, cy - 13 + 3 * k, 5 - k, .6, (LIGHT, GOLD, FIRE, RED)[k])
        fr.append(f)
    save(OUT, "thud", fr, (cx, cy))


def strike() -> None:
    """The clock is stopped: every spike flares outwards once and the light runs back into the ring."""
    W, c = 132, 66.0; fr = []
    for k in range(26):
        f, t = Frame(W, W), (k + 1) / 60; u = t / .43; l = 22 * math.sin(math.pi * min(1, u * 1.05) ** .55) * (1 - .3 * u)
        for i in range(8):
            q = i * TAU / 8; R = 31.5; L = l * (1.0 if i % 2 == 0 else .66)
            if L <= 1: continue
            for w, tone in ((5.2, 3), (3.4, 2), (1.7, 1 if u > .3 else 0)): f.line(c + R * math.cos(q), c + R * math.sin(q), c + (R + L * (.6 + .1 * w)) * math.cos(q), c + (R + L * (.6 + .1 * w)) * math.sin(q), w * (1 - .6 * u), .4, HOT[min(4, tone + int(u * 2))])
        fr.append(f)
    save(OUT, "strike", fr, (c, c))


def fuse() -> None:
    """The ring itself (the owner's picture) burns down from the top like a fuse, clockwise, hour after hour; behind the fire only a thin line of ash is left, and it falls."""
    halo = cp.cut(cp.load(SRC))[1]["halo"]; ys, xs = np.nonzero(halo[..., 3]); W, H, cx, cy = 128, 150, 64.0, 47.5; base = np.zeros((H, W, 4), np.uint8); base[:128] = halo
    yy, xx = np.mgrid[0:H, 0:W] + 0.5; r = np.hypot(xx - cx, yy - cy); th = (np.degrees(np.arctan2(xx - cx, cy - yy)) + 360) % 360; rnd = np.random.default_rng(3); n = rnd.random((H, W)); fr = []; T = 1.62; em = []
    for k in range(126):
        t = (k + 1) / 60; u = min(1.0, t / T); a = 360 * (0.12 * u + 0.88 * u ** 1.55); f = Frame(W, H); o = f.a
        left = th > a; m = base[..., 3] > 0; f.a[m & left] = base[m & left]
        age = (a - th) / 360 * T      # a rough time since the fire went by
        ash = m & ~left & (np.abs(r - 30) < 1.6); fall = np.clip(t - .25 - age * .4 - n * .5, 0, 9) if False else 0
        gone = np.clip((a - th) / 70 - n * 1.2, 0, 1)
        o[ash & (gone < .35)] = (*WINE, 255); o[ash & (gone < .12)] = (*RED, 255); o[ash & (gone >= .35) & (n < 1.15 - (a - th) / 300)] = (*COAL, 255)
        if t > T: o[(o[..., 3] > 0) & (n < (t - T) / .4)] = 0
        if u < 1:
            q = math.radians(a - 90); hx, hy = cx + 30 * math.cos(q), cy + 30 * math.sin(q); fl = 1 + .25 * math.sin(k * 1.9)
            for w, tone in ((5.4, 3), (4.0, 2), (2.7, 1), (1.5, 0)): f.disc(hx, hy, w * fl, HOT[tone])
            for j in range(3): b = q - .16 * (j + 1); f.disc(cx + (31 + 2.4 * j) * math.cos(b) , cy + (31 + 2.4 * j) * math.sin(b) - 1.5 * j, 2.2 - .6 * j, HOT[1 + j])
            if k % 2 == 0: em.append((k, hx, hy, rnd.uniform(-34, 34), rnd.uniform(-46, 6), rnd.uniform(.4, .75), k % 10 == 0))
        for k0, x, y, vx, vy, life, big in em:
            s = (k - k0) / 60
            if 0 < s < life: p = lambda z: (x + vx * z, min(y + vy * z + 80 * z * z, 127)); x1, y1 = p(s); x0, y0 = p(max(0, s - .05)); ember(f, x1, y1, x0, y0, s / life, big)
        fr.append(f)
    save(OUT, "fuse", fr, (cx, cy))


def sun() -> None:
    """The black slides off the sun in his chest: a diamond of light, then a small whole sun that warms him while he comes apart."""
    W, c = 120, 60.0; fr = []; rnd = np.random.default_rng(8); up = [(rnd.uniform(-20, 20), rnd.uniform(-14, 34), rnd.uniform(.45, 1.2), rnd.uniform(14, 34), rnd.uniform(.4, .75)) for _ in range(34)]
    for k in range(104):
        f, t = Frame(W, W), (k + 1) / 60; grow = out3(min(1, t / .8)); die = max(0.0, (t - 1.25) / .45); R = (4.4 + 3.2 * grow) * (1 - die) ** .6 if die < 1 else 0
        if R > 0:
            ray = (9 + 17 * grow) * (1 - .8 * die) * (1 + .06 * math.sin(k * .55))
            for tone, wide, far in ((RED, 7.0, 1.0), (FIRE, 5.0, .86), (GOLD, 3.2, .7), (LIGHT, 1.8, .5)):      # four long rays, four short, broad where they leave the sun
                for i in range(8):
                    q = i * TAU / 8 + .04 * math.sin(k * .1); L = R + ray * (1.0, .4, .72, .4)[i % 4] * far * (1 + .10 * math.sin(k * .33 + i * 2.1)); f.line(c, c, c + L * math.cos(q), c + L * math.sin(q), wide, .3, tone)
            f.disc(c, c, R + 1.6, FIRE); f.disc(c, c, R + .6, GOLD); f.disc(c, c, R - .8, LIGHT)
            s = min(1, t / .55)      # the moon's disc leaving
            if s < 1: m = ((f.x - c - 11 * s ** 1.6) ** 2 + (f.y - c + 5 * s ** 1.6) ** 2 <= 4.6 ** 2) & ((f.x - c) ** 2 + (f.y - c) ** 2 <= (R + 1.6) ** 2); f.put(m, INK)
        for x, y, t0, v, life in up:      # the ash that he is goes up in the light
            s = t - t0
            if 0 < s < life: yy = c + y - v * s; xx = c + x + 3 * math.sin(s * 6 + x); f.disc(xx, yy, .75, HOT[min(4, int(s / life * 5))])
        fr.append(f)
    save(OUT, "sun", fr, (c, c))


if __name__ == "__main__":
    for n in sys.argv[3:] or ["sparks", "spill", "thud", "strike", "fuse", "sun"]: globals()[n]()
