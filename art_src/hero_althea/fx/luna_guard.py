"""luna_guard: Althea's parry (Task 20.177), on the rig's own art pixels (part fx_shield: solid cells, the moon seen almost edge on).
Two halves, gold and violet, snap shut into a full silver moon by 0.08 s; at 0.085 s the blow lands and rings over its face, splinters of moon fly at the enemy;
from 0.25 s it wanes to the crescent that luna_gather turns into the counter's blade.
usage: <venv python> -I luna_guard.py <out>, then few.py <out> luna_guard, then art_src/enemy_veyrath/fx/pack.py on a folder with only that sheet"""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import moonlit as M
from moonlit import FIRE_G, FIRE_V, LUNAR, TAU, WHITE, ease, line, noise, over, splinter, star, write

W, H, C = 92, 128, (36, 64)
RX, RY = 11.5, 31.0
INK = (26, 17, 39)
YS, XS = np.mgrid[0:H, 0:W]


def field(sx=1.0, sy=1.0, dx=0.0, bend=0.0):
    """px, py in units of the oval; bend: the face gives way where it is struck."""
    y = (YS + 0.5 - C[1]) / (RY * sy)
    x = (XS + 0.5 - C[0] - dx + bend * np.clip(1 - y * y * 3, 0, 1)) / (RX * sx)
    return x, y, np.hypot(x, y)


def edge(e, k=1.0): return (e - 1) * 14 * k


def seas(x, y, d):
    lum = 0.92 - 0.42 * d * d + 0.2 * x
    for a, b, r in ((-0.35, -0.42, 0.24), (0.35, -0.02, 0.3), (-0.2, 0.42, 0.22), (0.4, 0.58, 0.16), (0.3, -0.66, 0.13)):
        lum = np.where(np.hypot(x - a, (y - b) * 1.6) < r, lum - 0.36, lum)
    return lum


def rimmed(im, e, live, gold, hot=None):
    q = edge(e)
    over(im, live & (np.abs(q - 1.2) < 1.9), (*FIRE_V[1], 255))
    over(im, live & (np.abs(q - 0.4) < 1.0), (*gold[2], 255))
    over(im, live & (np.abs(q - 0.2) < 0.6), (*gold[3], 255))
    if hot is not None: over(im, live & (np.abs(q - 0.4) < 1.0) & hot, (*gold[5], 255))


def flames(im, e, x, y, t, long, live=True):
    """Violet fire off the rim, streaming up and back from the blow."""
    a = np.arctan2(y, x) / TAU * 32 + 16
    n = 0.6 * noise(a * 1.0, e * 6 - 7 * t) + 0.4 * noise(a * 2, e * 9 - 11 * t + 4)
    w = 0.45 + 0.55 * np.clip(-y, 0, 1)
    v = 1 - np.maximum(edge(e), 0) / np.maximum(long * w * (0.35 + 1.3 * n), 0.4)
    for j, col in enumerate(FIRE_V[1:4]):
        over(im, live & (e > 0.97) & (v > 0.12 + 0.26 * j), (*col, 255))


def dust(im, t, n, seed, r0, r1, life, pal=(FIRE_G, FIRE_V), cone=None, rise=6):
    rg = np.random.default_rng(seed)
    for j in range(n):
        a = rg.uniform(0, TAU) if cone is None else rg.uniform(*cone)
        z, f = rg.uniform(.5, 1) * life, rg.uniform(.5, 1); u = t / z
        if 0 <= u < 1:
            r = r0 + (r1 - r0) * f * (1 - (1 - u) ** 2.2)
            x, y = C[0] + 8 * math.cos(a) + r * math.cos(a), C[1] + r * math.sin(a) * 1.25 - rise * u * u
            line(im, x, y, x, y, (*pal[j % 2][5 - int(u * 4)], 255))


HIT = 5


def luna_guard(n=31):
    fr = []
    rg = np.random.default_rng(77)
    shards = [(rg.uniform(-1.15, 1.15), rg.uniform(17, 34), rg.uniform(5, 9), rg.uniform(.22, .38)) for _ in range(9)]
    for i in range(n):
        t = i / 60; im = M.ground(W, H); k = i - HIT
        shut = ease((i + 1) / 5)
        ring = math.exp(-max(k, 0) / 5) if k >= 0 else 0
        sx = (0.55 + 0.45 * shut) * (1 + 0.10 * ring)
        x, y, e = field(sx, 0.8 + 0.2 * shut, -2.6 * ring, 0.8 * ring)
        wane = ease((i - 15) / 10)
        gone = ease((i - 25) / 5)
        # the shadow comes from her side: what is left lit is the crescent on the enemy's side
        bite = np.hypot(x + 2.45 - 2.0 * wane, y * (1.0 - 0.12 * wane)) if wane > 0 else np.full_like(x, 9)
        lit = (bite > 1.02) & (np.abs(y) < 1.9 - 1.35 * gone)
        meet = np.abs(y) > (1 - shut) * 0.9                       # the two crescents close on the middle
        live = lit & meet
        if i > 1: flames(im, e, x, y, t, (4 + 9 * ring) * (1 - gone) * (1 if i > 3 else .5), live)
        rimmed(im, e, live, FIRE_G, np.cos(np.arctan2(y, x) - 9 * t - 1) > 0.9)
        body = live & (e < 0.97)
        lum = seas(x, y, e) - .1 + (0.45 * ring if k >= 0 else 0)
        low = y > 0
        for j, col in enumerate(LUNAR): over(im, body & (lum > j / 6 - (9 if j == 0 else 0)), (*col, 255))
        if i < HIT:                                               # still two halves: gold above, violet below
            for j in range(3): over(im, body & ~low & (e > .35 + .22 * j), (*FIRE_G[4 - j], 255)); over(im, body & low & (e > .35 + .22 * j), (*FIRE_V[4 - j], 255))
            over(im, live & (e < .97) & (np.abs(np.abs(y) - (1 - shut) * .9) < .05), (*WHITE, 255))
        if wane > 0: over(im, live & (np.abs(bite - 1.06) < .05) & (e < 1), (*FIRE_V[4], 255))
        if k >= 0:
            if k < 3: over(im, body & (np.hypot((x - .35) * .8, y) < (.9, .62, .36)[k]), (*WHITE, 255))
            for r0, late in ((0, 0), (0, 4), (0, 8)):                    # the blow rings over the face
                q = k - late
                if 0 <= q < 13:
                    r = 0.12 + 0.105 * q
                    d = np.hypot((x - .35) * .8, y)
                    over(im, body & (np.abs(d - r) < 0.055 * (1 - q / 15)), (*(WHITE if q < 7 else FIRE_V[4]), 255))
                    over(im, body & (np.abs(d - r + .08) < 0.03), (*LUNAR[1], 255))
            for a, far, ln, z in shards:
                u = t - HIT / 60; u /= z
                if 0 < u < 1:
                    r = 6 + far * (1 - (1 - u) ** 2.4)
                    splinter(im, C[0] + 7 + r * math.cos(a), C[1] + r * math.sin(a) * 1.3 + 7 * u * u, a, ln * (1 - .5 * u), 2.2 * (1 - u) + .3)
            dust(im, t - HIT / 60, 26, 5, 6, 36, .42, cone=(-1.4, 1.4))
            if k < 9: star(im, C[0] + 9, C[1], 25 * (1 - k / 9) ** .8, (226, 214, 255), 1, diag=.5, core=3 if k < 3 else 1)
        dust(im, t - 18 / 60, 22, 9, 2, 20, .32, rise=10)
        im[..., 3] = np.where(im[..., 3] > 110, 255, 0); fr.append(im)
    return fr, C


if __name__ == "__main__":
    frames, pivot = luna_guard()
    write(f"{sys.argv[1]}/luna_guard", frames, 1000 / 60, {"image": "sheet.png", "loop": False, "pivot": list(pivot)})
    print("luna_guard", len(frames))
