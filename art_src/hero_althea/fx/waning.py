"""Sanctum of the Waning Moon, drawn new for the owner (2026-12-22, "Trăng tàn dần thành nhật thực"), 60 steps a second, native pixels.
The beats are the skill's: hits at .58 .73 .86 .99 1.12, the pillar at 1.25, the last blow at 1.62 (data/karma_fx.json). A hit-stop halts a sheet but not the
layers' timers, so a sheet that runs through several of them counts them off (`loc`).
  wane_moon   (0.2, behind the enemy) the full moon rises, wanes a fifth with every hit, is eclipsed, and the last blow parts it in two
  wane_shard  (0.4) what each hit breaks off the moon goes into the enemy
  wane_pillar (1.25) the fire of the eclipse comes down
  wane_blade  (1.44, flies) the light the moon has lost, a golden crescent
  wane_cut    (1.62) its cut, golden fire
  wane_floor  (0.3, under her) the circle she floats over; it bursts when she comes down
Usage: python -I waning.py <out folder>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from smooth import CUTS, FIRE_V, VIO, WHITE, band, circle, clamp, crown, ease, flame_tail, line, noise, over, spray, star, trail, write  # noqa: E402
from sovereign import crescent  # noqa: E402

HITS = (0.58, 0.73, 0.86, 0.99, 1.12)
STOPS = [(t, 0.0285) for t in HITS] + [(1.25, 0.057)]
FIRE_G = [(92, 46, 12), (156, 92, 24), (216, 152, 50), (246, 206, 112), (255, 238, 180), (255, 255, 250)]
BODY_G = [(120, 66, 20), (178, 112, 34), (226, 171, 68), (248, 212, 120), (255, 240, 188), (255, 255, 250)]
LUNAR = [(112, 84, 150), (158, 128, 190), (202, 176, 220), (232, 214, 236), (250, 240, 240), (255, 255, 250)]
R = 46


def loc(real, start):
    return real - start - sum(s for t, s in STOPS if start < t < real)


def disc(shape, c, phase, t):
    """The moon: `phase` 1 full .. 0 dark; the light goes from the right to the left."""
    im = np.zeros((*shape, 4), np.uint8)
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    px, py = xs + 0.5 - c[0], ys + 0.5 - c[1]
    d = np.hypot(px, py)
    on = d < R
    w = np.sqrt(np.maximum(R * R - py * py, 0))
    edge = w * (2 * phase - 1)
    lit = on & (px < edge) & (phase > 0.01)
    n = 0.6 * noise(px / 11 + 5, py / 11 + 9) + 0.4 * noise(px / 4.6 + 21, py / 4.6 + 3)
    lum = 0.98 - 0.5 * (d / R) ** 2.2 + 0.9 * (n - 0.52)
    for x, y, r in ((-18, -14, 8), (12, 10, 11), (-8, 20, 6), (20, -20, 7), (-28, 6, 5)):          # seas and craters
        q = np.hypot(px - x, py - y) / r
        lum = lum - 0.3 * (q < 1) + 0.22 * ((q >= 1) & (q < 1.2) & (py > y))
    over(im, on, (14, 6, 26, 255))
    over(im, on & (n > 0.6), (26, 12, 44, 255))
    over(im, on & (d > R - 2), (84, 34, 122, 255))
    for j, col in enumerate(LUNAR):
        over(im, lit & (lum > j / 6 - (9 if j == 0 else 0)), (*col, 255))
    if 0.01 < phase < 0.985:
        over(im, on & (np.abs(px - edge) < 1.3), (230, 142, 255, 255))                             # the burning terminator
        over(im, lit & (edge - px < 1.0), (*WHITE, 255))
    return im


def moon(n=112):
    W, c, T0 = 178, (89, 89), 0.2
    ys, xs = np.mgrid[0:W, 0:W]
    px, py = xs + 0.5 - c[0], ys + 0.5 - c[1]
    d = np.hypot(px, py)
    end = loc(1.62, T0)
    dark = loc(1.25, T0)
    dx, dy = 0.825, 0.565                                                                           # the way of the cut
    side = px * -dy + py * dx
    grain = noise(xs / 5 + 2, ys / 5 + 8)
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((W, W, 4), np.uint8)
        rise = ease(t / 0.3)
        slow = math.floor(t * 30 + 1e-6) / 30                                                        # the flames at 30 a second: a still moon is stored once
        steps = [ease((t - loc(h, T0) + 0.13) / 0.09) for h in HITS]
        phase = 1 - sum(steps) / 5
        ecl = ease((t - dark + 0.1) / 0.12)
        if t < end:
            glow = 0.55 + 0.45 * phase
            for q, a in ((15, 26), (9, 40), (4, 62)):                                                # the halo, in steps
                over(im, (d < R + q + math.sin(5 * slow)) & (d > R - 2), (178, 120, 236, a * rise * glow))
            crown(im, *c, R - 0.5, 3 + 4 * (1 - phase) + 13 * ecl, slow * 11, FIRE_V, 1)
            m = disc((W, W), c, phase, t)
            if rise < 1:                                                                             # it comes out of the dark from below
                over_img(im, m)
                up = (R + 8 - py) / (2 * R + 16) + 0.5 * (grain - 0.5)
                over(im, (up > rise * 1.3 - 0.07) & (im[..., 3] > 200), (*FIRE_V[4], 255))
                im[up > rise * 1.3] = 0
            else:
                over_img(im, m)
            if ecl > 0:                                                                              # the ring of the eclipse
                over(im, (np.abs(d - R + 1) < 1.6 * ecl), (*FIRE_V[4], 255))
                over(im, (np.abs(d - R + 1) < 0.8 * ecl), (*WHITE, 255))
                a = -0.9
                star(im, c[0] + R * math.cos(a), c[1] + R * math.sin(a), 20 * ecl * (0.8 + 0.2 * math.sin(16 * slow)), (255, 220, 160), 1, diag=0.4, core=2)
        else:                                                                                        # parted
            u = (t - end) / (n / 60 - end)
            gap = 13 * (1 - (1 - u) ** 2.2)
            whole = disc((W, W), c, 0, t)
            over(whole, np.abs(d - R + 1) < 1.4, (*FIRE_V[4], 255))
            for s in (-1, 1):
                half = whole.copy()
                keep = (d < R) & (side * s > 0) & (grain > 1.15 * u - 0.1)
                burn = keep & (grain < 1.15 * u + 0.05)
                half[~keep] = 0
                over(half, burn, (*FIRE_V[4], 255))
                over(half, keep & (np.abs(side) < 2.2 * (1 - u)), (*FIRE_G[4], 255))
                ox, oy = int(round(-dy * s * gap + dx * s * 5 * u)), int(round(dx * s * gap + 9 * u * u))
                over_img(im, np.roll(half, (oy, ox), (0, 1)))
        fr.append(im)
    return fr, c


def over_img(im, top):
    a = top[..., 3:4] / 255
    b = im[..., 3:4] / 255
    o = a + b * (1 - a)
    rgb = np.where(o > 0, (top[..., :3] * a + im[..., :3] * b * (1 - a)) / np.maximum(o, 1e-6), 0)
    im[..., :3], im[..., 3:4] = rgb.round().astype(np.uint8), (o * 255).round().astype(np.uint8)


def shards(n=64):
    W, c, T0 = 150, (75, 75), 0.4
    C = np.array((75.0, 86.0))                                                                       # the enemy's chest
    rim = (-0.25, 0.75, -1.15, -2.0, 2.65)
    cuts = (0.6, -0.7, 0.15, -0.35, 0.95)
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((W, W, 4), np.uint8)
        for j, h in enumerate(HITS):
            at = loc(h, T0)
            a = rim[j]
            p0 = np.array(c) + (R - 6) * np.array((math.cos(a), math.sin(a)))
            u = (t - at + 0.12) / 0.12
            if 0 <= u < 1:
                w = u ** 1.6
                way = lambda q: p0 * (1 - q) + C * q + 24 * q * (1 - q) * np.array((-math.sin(a), math.cos(a)))
                p, q = way(w), way(max(0, w - 0.55))
                flame_tail(im, tuple(p), tuple(q), 9, FIRE_V, t * 14, 1, seed=j, embers=5, sway=0.12)
                turn = math.atan2(*(p - way(max(0, w - 0.08)))[::-1]) if u > 0.05 else a + math.pi
                crescent(im, p[0], p[1], 9, t * 8, 1, burn=2, turn=turn)
            v = (t - at) / 0.2
            if 0 <= v < 1:
                d = np.array((math.cos(cuts[j]), math.sin(cuts[j])))
                L = 34 * ease(v / 0.25)
                for wd, col in ((6 * (1 - v), (95, 21, 157)), (4 * (1 - v), (197, 79, 255)), (2 * (1 - v) + 0.4, WHITE)):
                    k = wd / max(6 * (1 - v), 0.1)
                    trail(im, C - d * L * (0.7 + 0.3 * k), C + d * L * (0.7 + 0.3 * k), wd, col, 1 if v < 0.7 else (1 - v) / 0.3)
                star(im, *C, 17 * (1 - v), (230, 142, 255), 1, diag=0.4, core=2 if v < 0.4 else 1)
                spray(im, C, v, 11, 6, 36, j, col=(197, 79, 255))
        fr.append(im)
    return fr, c


def pillar(n=34):
    W, H, c = 112, 132, (56, 118)                                                                    # the pivot is the ground under the enemy
    ys, xs = np.mgrid[0:H, 0:W]
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        front = -4 + 126 * ease(t / 0.075)
        live = 1 - ease((t - 0.36) / 0.2)
        half = (15 + 8 * ease((t - 0.05) / 0.12) + 1.5 * math.sin(26 * t)) * live
        Y = np.clip((c[1] - ys) / 118, 0, 1)
        flare = half * (0.86 + 0.5 * np.exp(-Y * 9)) + 0.01
        X = np.abs(xs + 0.5 - c[0] - 1.6 * np.sin(ys / 9 - 22 * t))
        nz = 0.6 * noise(xs / 4.2 + 3, ys / 15 - 13 * t) + 0.4 * noise(xs / 2.4 + 9, ys / 8 - 20 * t)
        v = 1.45 * (1 - X / flare) + (nz - 0.5) * 0.85
        v = np.where((ys < front - 7 * X / flare) & (ys < c[1] + 1) & (half > 0.8), v, -1)
        if t > 0.06:
            circle(im, *c, 48 * ease((t - 0.05) / 0.12), 11 * ease((t - 0.05) / 0.12), 60 * t, VIO | dict(a=240), live)
        for col, cut in zip(FIRE_V, CUTS):
            over(im, v > cut, (*col, 255))
        if t > 0.06:
            for s in (-1, 1):                                                                        # tongues thrown up at its foot
                for r, hh in ((22, 30), (32, 20), (41, 12)):
                    g = hh * live * ease((t - 0.06) / 0.08) * (0.8 + 0.2 * math.sin(20 * t + r))
                    if g > 3:
                        x = c[0] + s * r * (0.8 + 0.4 * t)
                        flame_tail(im, (x, c[1] - 1), (x + s * 5, c[1] - 1 - g), 8, FIRE_V, t * 15, 1, seed=r + s, embers=2, sway=0.2)
            u = (t - 0.06) / 0.3
            if u < 1:
                band(im, *c, 16 + 36 * u, 4 + 8 * u, 2.4 * (1 - u) + 0.5, (255, 222, 255, 255 * (1 - u)), 1)
            for q in range(3):
                spray(im, c, (t - 0.06 - 0.12 * q) / 0.26, 13, 14, 52, 20 + q, col=(197, 79, 255), asp=0.4)
        fr.append(im)
    return fr, c


def blade(n=16):
    W, c = 150, (104, 98)
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((W, W, 4), np.uint8)
        g = ease(t / 0.06)
        k = clamp((n - i) / 4)
        d = np.array((math.cos(0.72), math.sin(0.72)))
        r = np.array((-d[1], d[0]))
        for s, ln, w in ((-20, 0.6, 12), (20, 0.6, 12), (-11, 0.85, 18), (11, 0.85, 18), (0, 1.0, 22)):
            p = np.array(c) + r * s + d * 13
            flame_tail(im, tuple(p), tuple(p - d * 96 * ln * g), w, FIRE_G, t * 18, k, seed=s + 40, embers=5, sway=0.05)
        crescent(im, *c, 32 * (0.5 + 0.5 * g), t * 9, k, burn=5, turn=0.72, body=BODY_G, fire=FIRE_G)
        fr.append(im)
    return fr, c


def cut(n=50):
    W, H, C = 190, 164, (95, 82)
    ys, xs = np.mgrid[0:H, 0:W]
    rad, O = 106.5, (C[0] - 60, C[1] + 88)                                                           # from the upper left, over and down to the lower right
    d = np.hypot(xs + 0.5 - O[0], ys + 0.5 - O[1])
    th = np.arctan2(O[1] - ys - 0.5, xs + 0.5 - O[0])
    a0, a1 = 1.78, 0.2
    s = (a0 - th) / (a0 - a1)
    rg = np.random.default_rng(9)
    coals = [(math.tau * (q + rg.uniform(-0.4, 0.4)) / 34, rg.uniform(28, 68), rg.uniform(0.55, 1)) for q in range(34)]
    fr = []
    for i in range(n):
        t, u = i / 60, i / n
        v = 1 - (1 - u) ** 2.6
        im = np.zeros((H, W, 4), np.uint8)
        if u < 0.8:
            hot = [FIRE_G[3], FIRE_G[4], FIRE_G[4], FIRE_G[5], WHITE, WHITE]
            crown(im, *C, 6 + 40 * v, 26 * (1 - u / 0.8) ** 1.1, t * 12, FIRE_G if i > 4 else hot, turn=0.3 * t)
            band(im, C[0], C[1] + 38, 16 + 74 * v, 4 + 16 * v, 2.6 * (1 - u) + 0.6, (246, 206, 112, 240 * (1 - u / 0.8)), 1)
        f = ease(t / 0.06)
        live = 1 - ease((t - 0.26) / 0.34)
        if live > 0.02:
            body = np.clip(np.sin(np.pi * np.clip(s, 0, 1)), 0, 1) ** 0.6 * live
            on = (s > 0) & (s < f)
            e = d - rad                                                                              # sharp outside, burning inside
            lick = noise(th * 26 + 5, d / 6 + 9 * t)
            over(im, on & (e < 3 * body + 1) & (e > -(8 + 13 * lick) * body), (*FIRE_G[0], 255))
            over(im, on & (e < 2.4 * body) & (e > -(6 + 9 * lick) * body), (*FIRE_G[2], 255))
            over(im, on & (e < 2.0 * body) & (e > -(4.5 + 4 * lick) * body), (*FIRE_G[3], 255))
            over(im, on & (e < 1.6 * body + 0.2) & (e > -3.4 * body), (*WHITE, 255))
        for a, far, z in coals:
            if u < z:
                p = np.array(C) + (10 + far * v) * np.array((math.cos(a), 0.8 * math.sin(a))) + np.array((0, 20 * u * u))
                q = p - 5 * (1 - u) * np.array((math.cos(a), math.sin(a)))
                line(im, *q, *p, (*FIRE_G[2], 255))
                line(im, *p, *p, (*FIRE_G[5], 255))
        star(im, *C, 60 * (0.5 + 0.5 * f) * (1 - u) ** 1.3, (255, 226, 150), clamp(1.5 * (1 - u)), diag=0.45, core=3 if i < 7 else 1)
        fr.append(im)
    return fr, C


def floor(n=108):
    W, H, c, T0 = 124, 92, (62, 76), 0.3
    end = loc(1.62, T0)
    rg = np.random.default_rng(3)
    motes = [(rg.uniform(-32, 32), rg.uniform(0, 1), rg.uniform(26, 62), j % 3 == 0) for j in range(20)]
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        g, k = ease(t / 0.25), 1 - ease((t - end - 0.05) / 0.3)
        if k > 0:
            circle(im, *c, 36 * max(g, 0.05), 9 * max(g, 0.05), 50 * t, VIO, k)
        for x, ph, up, gold in motes:
            q = (t * 1.3 + ph) % 1
            if t > 0.1 and k > 0:
                y = c[1] - up * q
                line(im, c[0] + x, y, c[0] + x, y + 2 * (1 - q), (*(FIRE_G if gold else FIRE_V)[4 - int(q * 3)], 255 * k))
        u = (t - end) / 0.4
        if 0 <= u < 1:
            v = 1 - (1 - u) ** 2
            band(im, *c, 12 + 46 * v, 3 + 11 * v, 3 * (1 - u) + 0.5, (255, 226, 150, 255 * (1 - u)), 1)
            spray(im, c, u, 18, 12, 54, 8, col=(246, 206, 112), asp=0.35)
        fr.append(im)
    return fr, c


if __name__ == "__main__":
    out = sys.argv[1]
    for name, f in (("wane_moon", moon), ("wane_shard", shards), ("wane_pillar", pillar), ("wane_blade", blade), ("wane_cut", cut), ("wane_floor", floor)):
        fr, pv = f()
        edge = [i for i, a in enumerate(fr) if max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max()) > 40]
        size = write(f"{out}/{name}", fr, 1000 / 60, {"image": "sheet.png", "loop": False, "pivot": list(pv)})
        print(name, len(fr), "%.1f MB" % (size / 1e6), "TOUCHES THE EDGE %s" % edge if edge else "clear")
