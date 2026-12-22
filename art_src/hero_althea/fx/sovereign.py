"""Sovereign Crescent's effect, drawn new for the owner (2026-12-22, "Vẽ lại đồng bộ"), 60 steps a second, native pixels; the flames, thorns and gems of the
other skills (smooth.py). Times are seconds; the layer's start in data/karma_fx.json is in brackets.
  sov_moon    (0.35, behind her) the great crescent grows out of a spark, its back on fire; sov_full (0.65 .. 1.0) the same, hanging; sov_ring its circle and embers
  sov_fly     (1.0) the moon on its way through the enemy, a sheaf of flame behind it
  sov_field   (0.417, on the enemy) the charms rain down, the crimson pyre answers (0.65), the thorned cross ends it (0.93)
  sov_hex     (0.917, Hexburn) the curse goes off: a crown of crimson fire
  sov_mark    (1.0, Moonmark) the mark breaks: a circle and a star of golden spikes
  sov_cut     (1.15) the crescent's cut: a bent stroke of light with thorns on its back, violet fire bursting out, shards
Usage: python -I sovereign.py <folder of the 12 fps sheets> <out folder>"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from smooth import (CUTS, FIRE_R, FIRE_V, GOLD, VIO, WHITE, PADTOP, band, circle, clamp, crown, ease, ell, flame_tail, keep, line, noise, over, parts,  # noqa: E402
                    paste, pyre, read, spike, spray, star, thorn_paint, trail, write)

BODY = [(74, 20, 128), (133, 32, 224), (178, 76, 246), (222, 150, 255), (250, 222, 255), (255, 252, 250)]


def crescent(im, cx, cy, R, t, k=1.0, burn=9.0, turn=0.0, body=BODY, fire=FIRE_V):
    """A crescent moon bulging to the right: white inner edge, violet back, flames standing off the back."""
    ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    px, py = xs + 0.5 - cx, ys + 0.5 - cy
    c, s = math.cos(turn), math.sin(turn)
    px, py = px * c + py * s, -px * s + py * c
    d, th = np.hypot(px, py), np.arctan2(py, px)
    hol = np.hypot(px + 0.36 * R, py * 0.97)                                       # the bite
    wide = np.clip(np.cos(th * 0.62), 0, 1) ** 1.5                                 # flames longest at the back, none at the horns
    u = (d - R + 1) / np.maximum(burn * wide, 0.2)
    n = 0.62 * noise(th * 5.2 + 40, d / 6.5 - 2.4 * t) + 0.38 * noise(th * 10.5 + 60, d / 3.6 - 3.6 * t)
    v = np.where((d >= R - 1) & (wide > 0.12), 0.95 - np.maximum(u, 0) * (1.8 - 1.5 * n), -1)
    for col, cut in zip(fire, CUTS):
        over(im, v > cut, (*col, 255 * k))
    m = (d < R) & (hol > 0.94 * R)
    g = (hol - 0.94 * R) / (0.42 * R)                                              # 0 at the inner edge, 1 at the back
    lum = 1.02 - 1.05 * g + 0.16 * (noise(px / 5 + 7, py / 5 + 11) - 0.5)
    for j, col in enumerate(body):
        over(im, m & (lum > j / 6 - (0.2 if j == 0 else 0)), (*col, 255 * k))
    edge = m & (g < 0.075)
    over(im, edge, (*WHITE, 255 * k))
    over(im, m & (g > 0.075) & (g < 0.14), (246, 205, 120, 255 * k))                # a gold thread


MOON = (134, 134, (60, 68))


def moon(n=18):
    """It grows out of a spark."""
    W, H, c = MOON
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        R = 44 * (0.12 + 0.88 * (1 - (1 - t / 0.3) ** 2.4))
        crescent(im, c[0], c[1], R, t * 7.5, burn=4 + 9 * ease(t / 0.3))
        star(im, c[0] + R * 0.8, c[1], 30 * (1 - t / 0.3), (230, 142, 255), 1, diag=0.4, core=3)
        fr.append(im)
    return fr, c


def full(n=40):
    """It hangs there: a loop, taken away when it sets off (a loop's life runs through the hit-stops, so the two never show together)."""
    W, H, c = MOON
    fr = []
    for i in range(n):
        t = 0.3 + i / 60
        im = np.zeros((H, W, 4), np.uint8)
        crescent(im, c[0], c[1], 44, t * 7.5, burn=13)
        fr.append(im)
    return fr, c


def ring(n=78):
    """The circle behind her and the embers off the moon; they stay when it has gone."""
    W, H, c = MOON
    rg = np.random.default_rng(4)
    emb = [(rg.uniform(-1.2, 1.2), rg.uniform(0, 1), rg.uniform(10, 26)) for _ in range(20)]
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        g = 0.4 + 0.6 * ease(t / 0.3)
        gone = clamp((t - 0.65) / 0.55)
        circle(im, *c, 31 * g, 31 * g, 190 * t, VIO | dict(ring=(170, 104, 196)), clamp(4 * t) * (1 - gone))
        for a, ph, ln in emb:
            q = (t * 1.1 + ph) % 1
            if t > 0.2:
                r = 46 + ln * q
                x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a) - 8 * q
                line(im, x, y, x, y, (*FIRE_V[5 - int(q * 4)], 255 * (1 - gone)))
        fr.append(im)
    return fr, c


def fly(n=22):
    W, H, c = 164, 122, (100, 61)
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        k = clamp((n - i) / 5)
        L = 84 * ease(t / 0.08)
        for a, ln, w in ((-1.12, 0.5, 13), (1.12, 0.5, 13), (-0.8, 0.72, 20), (0.8, 0.72, 20), (-0.42, 0.9, 27), (0.42, 0.9, 27), (0.0, 1.0, 32)):
            x, y = c[0] + 27 * math.cos(a), c[1] + 36 * math.sin(a)
            flame_tail(im, (x, y), (x - L * ln, y * 0.9 + c[1] * 0.1), w, FIRE_V, t * 18, k, seed=int(a * 10) + 20, embers=4, sway=0.05)
        crescent(im, c[0], c[1], 44, t * 8, k, burn=5)
        fr.append(im)
    return fr, c


def cross(im, C, half, f, live, out, barbs):
    """The thorned cross of Rift Execution."""
    for s in (1, -1):
        a, b = np.array((C[0] - half * s, C[1] - half)), np.array((C[0] + half * s, C[1] + half))
        d = (b - a) / np.hypot(*(b - a))
        r = np.array((-d[1], d[0]))
        q = Image.new("L", (im.shape[1], im.shape[0]), 0)
        g = ImageDraw.Draw(q)
        e = a + (b - a) * f
        mid = (a + e) / 2
        w = 3.6 * live
        g.polygon([tuple(a), tuple(mid + r * w), tuple(e), tuple(mid - r * w)], fill=1)
        for u, side, ln in barbs:
            if u < f and ln * out > 1.2:
                p = a + (b - a) * u
                spike(g, p, p + r * side * ln * out * 0.8 + d * (-1 if u < 0.5 else 1) * ln * out * 0.75, 4.0)
        thorn_paint(im, np.asarray(q) > 0)
        if live > 0.3:
            trail(im, a, e, 2.8 * live, (252, 137, 185), 1.0)
            trail(im, a, e, 1.4, WHITE, 1.0)


def field(src, n=58):
    up = 30
    W, H, C = 113, 117 + up, (56.5, 66.5 + up)
    K = read(f"{src}/sovereign_rain")[0]
    gem = max((p for p in parts(keep(K[2], K[2][..., 3] > 245)) if p.n > 25), key=lambda p: p.n).sp
    gh, gw = gem.shape[:2]
    rg = np.random.default_rng(12)
    B = C[1] + 38
    drops = [(0.0 + 0.036 * k, 14 + 85 * ((k * 0.618 + 0.13) % 1), B - 5 + 9 * ((k * 0.382) % 1)) for k in range(14)]        # when it sets off, where it lands
    barbs = [(u, side, rg.uniform(5, 10)) for u in np.arange(0.1, 0.95, 0.085) for side in (-1, 1)]
    GOLDS = [(120, 74, 20), (178, 118, 36), (226, 171, 68), (250, 214, 120), (255, 246, 200), (255, 255, 250)]
    fr = []
    for i in range(n):
        t = i / 60
        im = np.zeros((H, W, 4), np.uint8)
        if 0.2 < t < 0.68:                                                          # the pyre
            q = [0.2, 0.3, 0.42, 0.52, 0.6, 0.68]
            leap = sum(math.exp(-14 * (t - b)) for b in (0.416, 0.5) if t > b)
            pyre(im, C[0], B, np.interp(t, q, (4, 42, 76, 90, 60, 4)) * (1 + 0.1 * leap), np.interp(t, q, (14, 40, 50, 52, 30, 4)), t * 12, ((FIRE_V, 1), (FIRE_R, clamp((t - 0.24) / 0.1))))
        for j, (t0, x, y) in enumerate(drops):                                      # the charms
            u = (t - t0) / 0.17
            if 0 <= u < 1:
                w = u ** 1.25
                px, py = x - 34 * (1 - w), y - 128 * (1 - w)
                L = min(38, 128 * w)
                flame_tail(im, (px, py - 1), (px - L * 0.257, py - L * 0.966), 5.5, FIRE_V if j % 2 else GOLDS, t * 14, 1, seed=j, embers=3, sway=0.12)
                paste(im, gem, int(px - gw / 2), int(py - gh / 2), 1)
            v = (t - t0 - 0.17) / 0.2
            if 0 <= v < 1:
                band(im, x, y + 2, 3 + 9 * v, 1.2 + 3.2 * v, 1.4, (230, 160, 255, 255 * (1 - v)), 1)
                star(im, x, y, 9 * (1 - v), (197, 79, 255) if j % 2 else GOLD, 1 - v * 0.5, diag=0.4, core=1)
                spray(im, (x, y), v, 5, 2, 13, j, col=(197, 79, 255) if j % 2 else (226, 171, 68), asp=0.7, ln=3)
        if t >= 0.51:                                                               # the cross
            f, live = ease((t - 0.51) / 0.03), 1 - ease((t - 0.68) / 0.26)
            cross(im, C, 37, f, live, ease((t - 0.53) / 0.05) * live, barbs)
            star(im, *C, 30 * f * (0.4 + 0.6 * live), (255, 205, 222), clamp(live * 1.6), diag=0, core=2 if t < 0.62 else 1)
        fr.append(im)
    return fr, C


def hexed(n=22):
    W, c = 117, (58.5, 58.5)
    fr = []
    for i in range(n):
        u = i / n
        v = 1 - (1 - u) ** 2.4
        im = np.zeros((W, W, 4), np.uint8)
        crown(im, *c, 5 + 28 * v, 21 * (1 - u) ** 1.1, i / 5, FIRE_R if i > 3 else [FIRE_R[3], FIRE_R[4], FIRE_R[4], FIRE_R[5], WHITE, WHITE])
        spray(im, c, u, 14, 14, 54, 5, col=(245, 84, 147))
        fr.append(im)
    return fr, c


def spikes(im, C, r1, r0, ln, N, big, ang, fill, rim, k=1.0):
    q = Image.new("L", (im.shape[1], im.shape[0]), 0)
    g = ImageDraw.Draw(q)
    P = []
    for a, b in zip(ang, big):
        P += [(C[0] + (r1 + ln * b) * math.cos(a), C[1] + (r1 + ln * b) * math.sin(a)), (C[0] + r1 * math.cos(a + math.pi / N), C[1] + r1 * math.sin(a + math.pi / N))]
    g.polygon(P, fill=1)
    g.ellipse((C[0] - r0, C[1] - r0, C[0] + r0, C[1] + r0), fill=0)
    m = np.asarray(q) > 0
    p = np.pad(m, 1)
    over(im, (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m, (*rim, 255 * k))
    over(im, m, (*fill, 255 * k))


def marked(n=22):
    W, c = 117, (58.5, 58.5)
    N = 16
    ang = np.arange(N) * math.tau / N
    big = np.where(np.arange(N) % 4 == 0, 1.0, np.where(np.arange(N) % 2 == 0, 0.7, 0.42))
    fr = []
    for i in range(n):
        u = i / n
        v = 1 - (1 - u) ** 2.4
        im = np.zeros((W, W, 4), np.uint8)
        circle(im, *c, 16 + 18 * v, 16 + 18 * v, 60 * u, VIO | dict(a=240), clamp((1 - u) * 2))
        r1 = 6 + 22 * v
        spikes(im, c, r1, r1 - 5 + 9 * u, 26 * (1 - u) ** 0.8, N, big, ang + 0.3 * u, PADGOLD if i > 3 else WHITE, (120, 60, 160) if i > 3 else (246, 205, 120), 1)
        star(im, *c, 26 * (1 - u), GOLD, 1, diag=0.5, core=2)
        fr.append(im)
    return fr, c


PADGOLD = (250, 214, 120)


def cut(n=42):
    W, H, C = 169, 135, (84.5, 70.5)
    ys, xs = np.mgrid[0:H, 0:W]
    rg = np.random.default_rng(33)
    # the stroke: an arc of a great circle, from low left to high right, bulging down to the right
    R = 92.0
    O = (C[0] - 52, C[1] - 76)
    d = np.hypot(xs + 0.5 - O[0], ys + 0.5 - O[1])
    th = np.arctan2(ys + 0.5 - O[1], xs + 0.5 - O[0])
    a0, a1 = 1.72, 0.22                                                              # it runs from a0 to a1
    s = (a0 - th) / (a0 - a1)
    th_barb = [(rg.uniform(0.1, 0.92), rg.uniform(6, 13)) for _ in range(15)]
    coals = [(math.tau * (q + rg.uniform(-0.4, 0.4)) / 24, rg.uniform(24, 58), rg.uniform(0.6, 1)) for q in range(24)]
    fr = []
    for i in range(n):
        t = i / 60
        u = i / n
        v = 1 - (1 - u) ** 2.6
        im = np.zeros((H, W, 4), np.uint8)
        if u < 0.85:                                                                 # the violet burst
            crown(im, *C, 7 + 36 * v, 22 * (1 - u / 0.85) ** 1.1, t * 12, FIRE_V if i > 4 else [FIRE_V[3], FIRE_V[4], FIRE_V[4], FIRE_V[5], WHITE, WHITE], turn=0.2 * t)
            band(im, C[0], C[1] + 38, 14 + 62 * v, 4 + 14 * v, 2.6 * (1 - u) + 0.6, (197, 120, 240, 240 * (1 - u / 0.85)), 1)
        f = ease(t / 0.05)
        live = 1 - ease((t - 0.2) / 0.3)
        gap = 7 * ease((t - 0.14) / 0.3)                                             # the two lips of the cut part
        if live > 0.02:
            q = Image.new("L", (W, H), 0)
            g = ImageDraw.Draw(q)
            for w, ln in th_barb:
                if w < f:
                    a = a0 - (a0 - a1) * w
                    p = np.array((O[0] + (R + 1) * math.cos(a), O[1] + (R + 1) * math.sin(a)))
                    l2 = ln * live * ease((t - 0.03) / 0.06)
                    if l2 > 1.5:
                        spike(g, p, p + l2 * np.array((math.cos(a - 0.5), math.sin(a - 0.5))), 5)
            body = np.clip(np.sin(np.pi * np.clip(s, 0, 1)), 0, 1) ** 0.7
            on = (s > 0) & (s < f)
            m = on & (d - R > -2 - 5.5 * body * live) & (d - R < 1.5 + 2.5 * body * live)
            thorn_paint(im, (np.asarray(q) > 0) | m)
            e = np.abs(d - R + 1.5 * body * live)
            over(im, on & (e < 3.0 * body * live), (197, 79, 255, 255))
            over(im, on & (e < 2.0 * body * live), (252, 219, 255, 255))
            over(im, on & (e < 1.1 * body * live + 0.2), (*WHITE, 255 * clamp(live * 2)))
            if gap > 1:
                over(im, on & (np.abs(e) < gap * 0.12 * body) & (live < 0.75), (24, 9, 40, 255))
        for a, far, z in coals:
            if u < z:
                p = np.array(C) + (8 + far * v) * np.array((math.cos(a), 0.85 * math.sin(a))) + np.array((0, 18 * u * u))
                q = p - 4 * (1 - u) * np.array((math.cos(a), math.sin(a)))
                line(im, *q, *p, (*FIRE_V[3], 255))
                line(im, *p, *p, (*FIRE_V[5], 255))
        star(im, *C, 48 * (0.5 + 0.5 * f) * (1 - u), (230, 142, 255), clamp(1.4 * (1 - u)), diag=0.45, core=3 if i < 6 else 1)
        fr.append(im)
    return fr, C


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    for name, f in (("sov_moon", moon), ("sov_full", full), ("sov_ring", ring), ("sov_fly", fly), ("sov_field", lambda: field(src)), ("sov_hex", hexed), ("sov_mark", marked), ("sov_cut", cut)):
        fr, pv = f()
        edge = [i for i, a in enumerate(fr) if max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max()) > 40]
        write(f"{out}/{name}", fr, 1000 / 60, {"image": "sheet.png", "loop": name == "sov_full", "pivot": list(pv)})
        print(name, len(fr), "TOUCHES THE EDGE %s" % edge if edge else "clear")
