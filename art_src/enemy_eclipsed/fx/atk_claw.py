"""Lightswallow Claw: python -I atk_claw.py <out dir>   (cells of 4.96 pt)
  light_in  pale light torn out of the air into a hole in his palm     claw_fall  the talons' own trails, night edged with blood     rend  the four rents on the hero, and the light leaving through them
  rake_stone  the talons in the floor     stab_fire  the fire that goes on through the hero ahead of the point"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, F, Rig, trail  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
NIGHT = [(12, 8, 18), (40, 16, 48), (86, 26, 76), (150, 34, 72), (226, 70, 74), (255, 206, 176)]; PALE = [(120, 96, 110), (196, 168, 160), (255, 244, 220)]; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def light_in() -> None:
    """Once, 0.28 s: threads of light bend round and are gone into a hole that grows in the palm, then the hole shuts with a last spark."""
    W, n = 74, 20; c = W / 2; rng = np.random.default_rng(3); fr = []; st = [(rng.uniform(-.25, .6), rng.uniform(0, 6.283), rng.uniform(20, 36), rng.uniform(.7, 1.3), rng.integers(9, 18)) for _ in range(40)]; yy, xx = np.mgrid[0:W, 0:W]
    for i in range(n):
        t = i / (n - 1); a = np.zeros((W, W, 4), np.uint8)
        for s0, an, r0, tw, ln in st:
            for k in range(ln * 2):
                u = (t - s0) / .42 - k * .011
                if not 0 < u < 1: continue
                r = r0 * (1 - u ** 2); g = an + tw * u * u; col = PALE[2] if k < ln * .6 else PALE[1] if k < ln * 1.2 else PALE[0]; put(a, c + r * math.cos(g), c + r * math.sin(g) * .92, col)
                if k < ln * .8: put(a, c + r * math.cos(g), c + r * math.sin(g) * .92 + 1, col)
        w = 5.6 * min(1, t / .3) * (1 if t < .7 else (1 - t) / .3); r = np.hypot(xx + .5 - c, yy + .5 - c) + .45 * np.sin(np.arctan2(yy - c, xx - c) * 3 + t * 9)
        if w > .4: a[r < w + 1] = (*NIGHT[4], 255); a[r < w] = (6, 4, 10, 255)
        fr.append(F(a))
    fk.save(OUT, "light_in", fr, 72, (c, c))


def rend() -> None:
    """Four thin rents fall one after another from high right to low left: a white edge, then black gaps with blood on one lip, and the last light of the wound pulled out of them."""
    W, H, px, py, n = 66, 62, 33, 31, 26; fr = []; rng = np.random.default_rng(8); cuts = [(-13, -3, .78, 0), (-4, -1, 1.0, .01), (5, 1, 1.0, .02), (13, 4, .72, .03)]; out = [(rng.integers(0, 4), rng.uniform(-.7, .7), rng.uniform(.03, .12), rng.uniform(.14, .26), rng.uniform(-10, 10)) for _ in range(26)]
    path = lambda j, u: (px + cuts[j][0] - 11 * u * cuts[j][2] + 3.5 * (1 - u * u), py + cuts[j][1] + 26 * u * cuts[j][2])
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8)
        for j, (_, _, ln, late) in enumerate(cuts):
            q = t - late; grow = min(1.0, (q + .017) / .04); top = -1 + 2 * max(0.0, (q - .13) / .2) ** 1.3
            if q < -.017: continue
            for k in range(-170, 171):
                u = k / 170
                if u > -1 + 2 * grow or u < top: continue
                x, y = path(j, u); w = 1.7 * (1 - abs(u) ** 2.2) * (1 - max(0, q - .1) * 2.4)
                put(a, x + w + .6, y, NIGHT[4] if q < .1 else NIGHT[3] if q < .2 else NIGHT[2])
                for d in np.arange(-w, w + .1, .5): put(a, x + d, y, NIGHT[5] if q < .04 else (8, 5, 12))
        for j, u, s0, life, dy in out:
            q = (t - s0) / life
            if not 0 < q < 1: continue
            x, y = path(j, u)
            for k in range(6): v = max(0, q - k * .035); put(a, x + 30 * v ** 1.8, y + dy * v - 8 * v * v, PALE[2] if k < 2 else PALE[1] if k < 4 else PALE[0])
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


def stab_fire() -> None:
    """The fire of the blade does not stop where the point does: it runs off it in one torn spearhead, splits and curls away."""
    W, H, px, py, n = 78, 44, 60, 22, 28; rng = np.random.default_rng(21); fr = []; to = [(rng.uniform(-10, 26), s * rng.uniform(.15, .55), rng.uniform(9, 22), rng.uniform(0, 6)) for s in (-1, 1) for _ in range(8)]; em = [(rng.uniform(100, 280), rng.uniform(-.55, .55), rng.uniform(.14, .36)) for _ in range(24)]; rag = rng.random(200)
    for i in range(n):
        t = i / 60; v = np.full((H, W), -1.0); a = np.zeros((H, W, 4), np.uint8); L = -14 + 58 * min(1, (t + .017) / .05) ** .8; tail = -14 + 52 * max(0, (t - .05) / .17); heat = 1 - max(0, t - .04) * 3.4
        for s in np.arange(tail, L, .5):
            f = (s + 14) / 58; w = 4.2 * (1 - f) ** .75 * min(1, (s - tail) / 9 + .12) * (.7 + .5 * rag[int(s * 2 + 40 - i * 3) % 200])
            for d in np.arange(-w, w + .1, .5):
                x, y = int(px - s), int(py + d + .9 * math.sin(s * .28 - 26 * t))
                if 0 <= x < W and 0 <= y < H: v[y, x] = max(v[y, x], heat * (1 - .8 * (abs(d) / max(.5, w)) ** 1.2) * (1 - .35 * f))
        for s0, an, ln, ph in to:
            q = (t - .012 - max(0, s0) / 1300) / .3
            if not 0 < q < 1: continue
            l = ln * min(1, q / .25) * (1 - max(0, (q - .4) / .6) ** 1.5); foot = l * max(0, (q - .35) / .65)
            for s in np.arange(foot, l, .5):
                f = s / ln; wd = 1.7 * (1 - f) ** .8 + .25; x, y = px - s0 - 14 * q - s * math.cos(an), py + s * math.sin(an) * (1 + f) - 6 * q * f + 1.3 * math.sin(s * .45 + ph - 14 * t)
                for d in np.arange(-wd, wd + .1, .5):
                    xx, yy = int(x), int(y + d)
                    if 0 <= xx < W and 0 <= yy < H: v[yy, xx] = max(v[yy, xx], (.9 - f * .7) * (1 - .8 * q))
        for c, lo in zip(EMBER[1:], (0.0, .22, .42, .6, .8)): a[v > lo] = (*c, 255)
        for sp, an, life in em:
            q = t / life
            if q < 1 and i: put(a, px - 14 - sp * t * (1 - .5 * q) * math.cos(an), py + sp * t * math.sin(an) + 50 * t * t, EMBER[5 - min(3, int(4 * q))])
        fr.append(F(a))
    fk.save(OUT, "stab_fire", fr, 60, (px, py))


trail(RIG, OUT, "claw_fall", "atk_claw_1", [("talon_2", 1.92, 1.3), ("talon_2", 1.4, .8), ("talon_2", .9, .36), ("talon_2", .42, -.02)], -.06, .07, .07, .28, (104, 130), (78, 116), 9, NIGHT, climb=5, sparks=20, belly=True)
for f in (light_in, rend, rake_stone, stab_fire): f()
