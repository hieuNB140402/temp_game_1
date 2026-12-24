"""Vanguard Cuts: python -I atk_vanguard.py <out dir> [rig dir]   (cells of 4.96 pt, but drag_sparks: 1 art px, a rig loop)
  cut_fall / cut_rise  the two trails     fall_bite  the first cut's gash across the hero     rip_fire  the second tears the stones open and the fire in them stands up
  drag_sparks  the point in the stones     step_dust  a sabaton comes down"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, F, Rig, trail  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
E = EMBER; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def fall_bite() -> None:
    """A gash from high right to low left, a hard bright line that opens, bleeds fire along its length and closes from the ends."""
    W, H, px, py, n = 56, 56, 28, 28, 24; rng = np.random.default_rng(2); fr = []; em = [(rng.uniform(-1, 1), rng.uniform(20, 90), rng.uniform(-.9, .5), rng.uniform(.12, .38)) for _ in range(26)]; jag = rng.uniform(-.8, .8, 80)
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8); grow = min(1.0, (t + .017) / 0.05); die = max(0.0, (t - 0.1) / 0.28)
        for k in range(-160, 161):
            u = k / 160
            if u > -1 + 2 * grow or abs(u) > 1 - die: continue
            x, y = px - 20 * u + 4 * (1 - u * u), py + 23 * u - 3 * (1 - u * u); w = 2.1 * (1 - u * u) ** .7 * (1 - die) + 0.2
            for q in np.arange(-w, w + .1, .5):
                r = abs(q) / max(.5, w); put(a, x + q * .7 + (jag[(k // 4) % 80] if r > .6 else 0), y + q * .7, E[5] if r < .35 and t < .1 else E[4] if r < .55 and t < .17 else E[3] if r < .8 and t < .24 else E[2])
        for u, v, an, life in em:
            if t > life: continue
            x, y = px - 21 * u, py + 19 * u; g = math.pi * .76 + an; put(a, x + v * t * math.cos(g), y + v * t * math.sin(g) + 60 * t * t, E[5 - min(3, int(4 * t / life))])
        fr.append(F(a))
    fk.save(OUT, "fall_bite", fr, 60, (px, py))


def rip_fire() -> None:
    """The stones split towards the hero, and a wall of narrow flames stands up out of the crack behind the blade, then falls back into it."""
    W, H, px, py, n = 76, 78, 34, 70, 46; rng = np.random.default_rng(11); fr = []; crack = np.cumsum(rng.uniform(-.7, .7, 76)); crack -= np.linspace(crack[0], crack[-1], 76)
    fl = [(x + rng.uniform(-1, 1), 13 + 44 * math.exp(-((x - 36) / 13) ** 2) * rng.uniform(.65, 1.08), abs(x - 60) / 60 * 0.07, rng.uniform(0, 6), rng.uniform(2.6, 4.6)) for x in range(9, 68, 5)] + [(rng.uniform(10, 66), rng.uniform(6, 15), rng.uniform(0, .1), rng.uniform(0, 6), rng.uniform(1.4, 2.2)) for _ in range(10)]
    slab = [(rng.uniform(16, 60), rng.uniform(-42, 42), rng.uniform(70, 175), rng.integers(1, 4), rng.uniform(.4, .75)) for _ in range(8)]; em = [(rng.uniform(14, 62), rng.uniform(-16, 16), rng.uniform(30, 110), rng.uniform(.35, .75)) for _ in range(34)]
    for i in range(n):
        t = i / 60; v = np.full((H, W), -1.0); a = np.zeros((H, W, 4), np.uint8)
        for x0, h0, late, seed, wd in fl:
            q = (t - late) / (0.6 - late)
            if not 0 < q < 1: continue
            h = h0 * (min(1.0, q / 0.17) ** .6) * (1 - max(0.0, (q - .3) / .7) ** 1.6); foot = h * max(0.0, (q - .55) / .45) * .8
            for s in np.arange(foot, h, .5):
                f = s / max(1.0, h); x = x0 + 2.4 * f * math.sin(s * .22 - 17 * t + seed) + 5 * f * f; w = wd * (1 - f) ** 1.15 * (1 + .25 * math.sin(s * .5 - 24 * t + seed)) + .35
                for d in np.arange(-w, w + .1, .5):
                    xx, yy = int(x + d), int(py - s)
                    if 0 <= xx < W and 0 <= yy < H: v[yy, xx] = max(v[yy, xx], (1 - f * .72) * (1 - .62 * (abs(d) / w) ** 1.5) * (1 - .6 * max(0, q - .25)))
        for c, lo in zip(E[1:], (0.0, .2, .4, .6, .82)): a[v > lo] = (*c, 255)
        for x in range(6, 70):
            if abs(x - 60) > 60 * min(1, t / .06): continue
            g = 1 - max(0, (t - .45) / .3); k = abs(x - 38) / 32
            if k > g: continue
            put(a, x, py + 2 + crack[x] * .5, STONE[0]); put(a, x, py + 1 + crack[x] * .5, E[max(1, int(5 - 6 * t - 2 * k))])
        for x0, vx, vy, sz, life in slab:
            if not .02 < t < life: continue
            x, y = x0 + vx * t, py - vy * t + 230 * t * t
            for k in range(sz): put(a, x + k, y, STONE[1]); put(a, x + k, y + 1, STONE[0]); put(a, x, y, STONE[2])
        for x0, vx, vy, life in em:
            q = (t - .05) / life
            if 0 < q < 1: put(a, x0 + vx * t + 1.6 * math.sin(9 * t + x0), py - vy * t * (1 - .35 * q), E[5 - min(3, int(4 * q))])
        fr.append(F(a))
    fk.save(OUT, "rip_fire", fr, 60, (px, py))


def drag_sparks() -> None:
    W, H, px, py, n = 44, 30, 22, 25, 18; rng = np.random.default_rng(4); fr = []; sp = [(rng.uniform(0, 1), rng.uniform(-60, 20), rng.uniform(40, 120)) for _ in range(22)]
    for i in range(n):
        a = np.zeros((H, W, 4), np.uint8)
        for ph, vx, vy in sp:
            q = (i / n + ph) % 1; t = q * .3; x, y = px + vx * t, py - vy * t + 260 * t * t
            if y < py + 2: put(a, x, y, E[5 - min(3, int(4 * q))]); put(a, x - vx * .012, y + 1, E[3 if q < .5 else 2])
        for k in range(-3, 4): put(a, px + k, py + 1, E[4 if (k + i) % 3 else 5])
        fr.append(F(a))
    fk.save(OUT, "drag_sparks", fr, 60, (px, py), True)


def step_dust() -> None:
    W, H, px, py, n = 40, 14, 20, 11, 22; rng = np.random.default_rng(6); fr = []; pf = [(s * rng.uniform(3, 15), rng.uniform(1, 5), rng.uniform(1.4, 2.8), rng.uniform(.22, .36)) for s in (-1, 1) for _ in range(6)]; yy, xx = np.mgrid[0:H, 0:W]; noise = rng.random((H, W))
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8)
        for dx, dy, r, life in pf:
            q = t / life
            if q >= 1: continue
            e = 1 - (1 - q) ** 2; m = (((xx + .5 - px - dx * e) / 1.4) ** 2 + (yy + .5 - py + dy * e) ** 2 < (r * (.6 + .5 * e)) ** 2) & (noise >= q * q) & (yy <= py); a[m] = (*STONE[1], 255); a[m & (yy + .5 < py - dy * e)] = (*STONE[2], 255)
        fr.append(F(a))
    fk.save(OUT, "step_dust", fr, 60, (px, py))


trail(RIG, OUT, "cut_fall", "atk_vanguard_1", [("sword_tip", 1.03, 0.5)], -0.075, 0.075, 0.08, 0.26, (104, 150), (76, 138), 5, climb=7)
trail(RIG, OUT, "cut_rise", "atk_vanguard_2", [("sword_tip", 1.03, 0.45)], -0.06, 0.1, 0.07, 0.3, (104, 122), (76, 110), 8, climb=10, sparks=34)
for f in (fall_bite, rip_fire, drag_sparks, step_dust): f()
