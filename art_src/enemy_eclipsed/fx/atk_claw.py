"""Lightswallow Claw: python -I atk_claw.py <out dir>   (cells of 4.96 pt)
  light_in  the light of the place goes into a hole in his claw     claw_fall  the talons' own trails     rend  the four gashes on the hero     rake_stone  the talons in the floor
  stab_drive  the air behind the point     stab_out  the blade's dark and a ring of fire come out of the hero's back"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, UMBRA, F, Rig, trail, umbra  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
DEVIL = [(20, 9, 26), (66, 22, 80), (126, 36, 112), (212, 46, 62), (255, 124, 74), (255, 220, 180)]   # the claw: violet flesh, red veins
NIGHT = [(12, 8, 18), (40, 16, 48), (86, 26, 76), (150, 34, 72), (226, 70, 74), (255, 206, 176)]; PALE = [(120, 96, 110), (196, 168, 160), (255, 244, 220)]; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def light_in() -> None:
    """0.34 s: the light of the whole place is drawn over the claw in long tapering ribbons and goes into a black hole that swells between the fingers, a thin crown of fire on its rim; at the end the fist
    shuts on it: it is crushed to a line and gone. Pivot = the palm."""
    W, H, px, py, n = 150, 124, 75, 74, 22; rng = np.random.default_rng(5); fr = []; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - px, yy + .5 - py; th = np.arctan2(Y, X)
    st = [(rng.uniform(-.12, .42), g + rng.uniform(-.16, .16), rng.uniform(52, 84), rng.uniform(.75, 1.25), rng.uniform(.24, .4)) for g in np.linspace(0, 6.283, 17)[:-1]]
    for i in range(n):
        t = i / (n - 1); a = np.zeros((H, W, 4), np.uint8); shut = min(1., max(0., (t - .82) / .18)); R = 11.5 * min(1., t / .62) ** .7 * (1 - shut) ** .5
        for s0, an, r0, tw, ln in st:
            h = (t - s0) / .44
            for k in range(150):
                u = h - k / 150 * ln
                if not 0 < u < 1: continue
                rr = R + (r0 - R) * (1 - u ** 1.8); g = an + tw * u ** 1.6; f = k / 150; wd = 2.1 * (1 - f) ** .8 * (.4 + .6 * u) + .2; c = PALE[2] if f < .3 else PALE[1] if f < .62 else PALE[0]
                for d in np.arange(-wd / 2, wd / 2 + .1, .5): put(a, px + rr * math.cos(g) - d * math.sin(g), py + rr * math.sin(g) * .9 + d * math.cos(g), c)
        if R > .8:
            sq = 1 + 2.2 * shut; r = np.hypot(X / sq, Y * sq); lick = R + 1.3 + np.maximum(0, 3.4 * np.sin(5 * th + 11 * t) * np.sin(3 * th - 7 * t)) * (1 - shut); a[r < lick] = (*DEVIL[3], 255); a[r < R + 1.2] = (*DEVIL[4], 255); a[r < R + .3] = (*UMBRA, 255); a[(np.abs(r - R * .62) < .5) & (np.sin(th * 2 - 16 * t) > .72)] = (*DEVIL[2], 255)
        fr.append(F(a))
    fk.save(OUT, "light_in", fr, 64, (px, py))


def rend() -> None:
    """Four long black gashes, one a hair after another, from high right to low left: a white edge, then holes in the light with burning lips; the light round the hero runs into them, and they close from the top."""
    W, H, px, py, n = 96, 88, 50, 44, 30; fr = []; rng = np.random.default_rng(8); yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - px, yy + .5 - py; cuts = [(-16, -4, .78, 0), (-5, -1, 1.0, .008), (6, 1, .96, .016), (16, 5, .68, .026)]; thr = [(rng.integers(0, 4), rng.uniform(-.7, .7), rng.choice([-1, 1]), rng.uniform(12, 24), rng.uniform(.02, .12), rng.uniform(5, 10)) for _ in range(22)]; em = [(rng.integers(0, 4), rng.uniform(-150, 40), rng.uniform(20, 190), rng.uniform(.16, .42)) for _ in range(30)]
    cx = lambda j, u: cuts[j][0] - 15 * u * cuts[j][2] + 6.5 * (1 - u * u)
    for i in range(n):
        t = i / 60; v = np.zeros((H, W)); wh = np.zeros((H, W), bool)
        for j, (_, oy, ln, late) in enumerate(cuts):
            q = t - late; u = (Y - oy) / (38 * ln); bot = -1 + 2 * min(1., (q + .017) / .04); top = -1 + 2 * max(0., (q - .2) / .24) ** 1.4; w = 4.3 * np.clip(1 - np.abs(u) ** 2.3, 0, 1) * (1 - max(0., q - .08) * 1.7) * (1 + .15 * np.sin(Y * .9 + j * 2)); d = np.abs(X - cx(j, u)); m = (u >= -1) & (u < bot) & (u > top) & (d < w * .5 + .35); v[m] = np.maximum(v[m], .62 - 1.0 * max(0., q)); wh |= m & (q < .035)
        a = umbra(v, DEVIL); a[wh] = (*DEVIL[5], 255)
        for j, u0, sd, L, s0, ln in thr:
            q = (t - s0) / .2
            if not 0 < q < 1: continue
            tx = px + cx(j, u0); ty = py + cuts[j][1] + 38 * cuts[j][2] * u0
            for k in np.arange(0, ln, .6): d = L * (1 - q ** 1.5) + k; put(a, tx + sd * d, ty - .35 * d, PALE[2] if k < ln * .3 else PALE[1] if k < ln * .6 else PALE[0])
        for j, vx, vy, life in em:
            q = t / life
            if q < 1 and i: put(a, px + cx(j, .5) + vx * t, py + 14 + vy * t + 120 * t * t, DEVIL[5 - min(3, int(4 * q))])
        fr.append(F(a))
    fk.save(OUT, "rend", fr, 60, (px, py))


def rake_stone() -> None:
    W, H, px, py, n = 56, 34, 28, 28, 32; rng = np.random.default_rng(12); fr = []; sl = [(rng.uniform(-8, 6), rng.uniform(-60, 26), rng.uniform(40, 115), rng.integers(1, 4)) for _ in range(12)]; wi = [(x, rng.uniform(7, 15), rng.uniform(0, 6)) for x in (-14, -8, -2, 5)]
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8); g = min(1, t / .06); fade = max(0, (t - .28) / .24)
        for j, (x, h, s) in enumerate(wi):
            for k in range(int(12 * g * (1 - fade))): put(a, px + x + 6 - k, py + j - 1 + k * .1, (8, 5, 12) if k % 5 else NIGHT[3]); put(a, px + x + 6 - k, py + j + k * .1, NIGHT[3 if t < .16 else 2])
            q = min(1, t / .12) * (1 - max(0, (t - .12) / .3))
            for k in np.arange(0, h * q, .5): f = k / max(1, h); put(a, px + x + 1.8 * f * math.sin(k * .4 - 14 * t + s), py - k, NIGHT[4] if f < .2 else NIGHT[3] if f < .5 else NIGHT[1])
        for x, vx, vy, sz in sl:
            y = py - vy * t + 260 * t * t
            if y > py or t < .017: continue
            for k in range(sz): put(a, px + x + vx * t + k, y, STONE[2]); put(a, px + x + vx * t + k, y + 1, STONE[1])
        fr.append(F(a))
    fk.save(OUT, "rake_stone", fr, 60, (px, py))


def stab_drive() -> None:
    """The air the sword goes through: thin threads of ember run back along it. Pivot = the point at the hit."""
    W, H, px, py, n = 130, 34, 10, 17, 16; fr = []; th = [(-8, 26, 40, 0), (-4, 8, 74, .006), (0, 0, 88, 0), (4, 14, 62, .012), (8, 34, 36, .004)]
    for i in range(n):
        t = i / 60 - .05; a = np.zeros((H, W, 4), np.uint8); head = 80 * max(0., -t / .05) ** 1.3
        for y0, x0, L, dl in th:
            q = max(0., (t - dl) / .16)
            if q >= 1: continue
            for k in np.arange(0, L * min(1., (t + .066) / .05) * (1 - q), 1):
                x, y = px + head + x0 + k + 28 * q, py + y0 + .9 * math.sin(k * .07 + y0); put(a, x, y, EMBER[max(1, int(4.8 - 3.8 * k / L - 1.6 * q))]); put(a, x, y + 1, UMBRA) if k < L * .6 else None
        fr.append(F(a))
    fk.save(OUT, "stab_drive", fr, 60, (px, py))


def stab_out() -> None:
    """Out of the hero's back: one black lance of the blade's dark, a ring of fire snapping open round it like the sun's rim at an eclipse, seen from the side; the light runs in through the ring, it shuts, and the
    lance is dragged back. Pivot = where the point went in."""
    W, H, px, py, n = 126, 100, 92, 50, 30; rng = np.random.default_rng(31); fr = []; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - px, yy + .5 - py; thr = [(rng.uniform(0, 6.28), rng.uniform(26, 44), rng.uniform(7, 14), rng.uniform(0, .05)) for _ in range(20)]; em = [(rng.uniform(-.4, .4), rng.uniform(110, 330), rng.uniform(.14, .4)) for _ in range(34)]; RX = -20
    for i in range(n):
        t = i / 60; v = np.zeros((H, W)); back = max(0., (t - .15) / .15); g = 1 - (1 - min(1., (t + .02) / .045)) ** 2; ln = 84 * g * (1 - min(1., back) ** 1.5); f = np.clip(-X / max(1., ln), 0, 1)
        if back < 1: rg = np.repeat(np.random.default_rng(4).random(W // 3 + 2), 3)[:W][None, :]; wd = 6.4 * (1 - f) ** .8 * np.clip(.25 + f * 5, 0, 1) * (.72 + .45 * rg) * (1 - .4 * back); m = (X < 6) & (-X < ln) & (np.abs(Y - .06 * X) < wd); v[m] = np.clip(.64 - .42 * f - .4 * back, .03, 1)[m]
        a = umbra(v, EMBER, vein=False); vn = (v > 0) & (np.abs(Y - 1.4 * np.sin(X * .3)) < .6) & (np.sin(X * .22 + 26 * t) > -.2) & (f < .7); a[vn] = (*EMBER[3 if t < .1 else 2], 255); q = min(1., (t + .012) / .07); shut = max(0., (t - .16) / .15); ry = 25 * (1 - (1 - q) ** 2.4) * (1 - min(1., shut) ** 1.6)
        if ry > 2 and shut < 1:
            e = np.hypot((X - RX) / .36, Y); ang = np.arctan2(Y, (X - RX) / .36); th = (3.4 * (1 - .6 * q) + 1.1) * np.clip(.25 + 1.1 * np.abs(np.sin(ang * 1.5 + 5 * t)) - .5 * q * np.abs(np.sin(ang * 4 - 6 * t)), 0, 1); near = X < RX; e = e + 1.5 * np.sin(9 * ang + 12 * t); ring = (np.abs(e - ry) < th) & (near | (v <= 0)); a[ring] = (*EMBER[3], 255); a[(np.abs(e - ry + .4) < th * .55) & (near | (v <= 0))] = (*EMBER[4], 255); a[(np.abs(e - ry + .4) < th * .28) & (near | (v <= 0)) & (t < .1)] = (*EMBER[5], 255)
            fl = (e > ry) & (e < ry + 10 * np.maximum(0, np.sin(7 * ang + 9 * t) * np.sin(4 * ang - 13 * t))) & (v <= 0); a[fl] = (*EMBER[2], 255)
        for an, r0, l, s0 in thr:
            u = (t - s0) / .17
            if not 0 < u < 1: continue
            for k in np.arange(0, l, .6): rr = r0 * (1 - u ** 1.6) + k; put(a, px + RX + .5 * rr * math.cos(an + .5 * u), py + rr * math.sin(an + .5 * u), PALE[2] if k < l * .3 else PALE[1] if k < l * .65 else PALE[0])
        for an, vel, life in em:
            u = t / life
            if u < 1 and i: x, y = px - 24 - vel * t * (1 - .4 * t) * math.cos(an), py + vel * t * math.sin(an) + 80 * t * t; c = EMBER[5 - min(3, int(4 * u))]; put(a, x, y, c); put(a, x + 1, y, c) if u < .5 else None
        fr.append(F(a))
    fk.save(OUT, "stab_out", fr, 60, (px, py))


trail(RIG, OUT, "claw_fall", "atk_claw_1", [("talon_2", 2.08, 1.3), ("talon_2", 1.46, .72), ("talon_2", .88, .2), ("talon_2", .34, -.24)], -.06, .07, .07, .28, (110, 140), (84, 126), 9, DEVIL, climb=5, sparks=26, belly=True, dark=True)
for f in (light_in, rend, rake_stone, stab_drive, stab_out): f()
