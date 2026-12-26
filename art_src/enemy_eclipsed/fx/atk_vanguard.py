"""What is left of the first Vanguard: python -I atk_vanguard.py <out dir>   (cells of 4.96 pt)
  slam_stones  the point goes into the floor     step_dust  a sabaton comes down. The rest is drawn by umbral.py since 2026-12-27 (Task 20.183)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, F, UMBRA, Rig, trail, umbra  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
E = EMBER; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def slam_stones() -> None:
    """The point goes on into the floor: black cracks run out flat with fire in them, slabs jump, splinters fly ahead of the cut (to the left)."""
    W, H, px, py, n = 92, 52, 50, 44, 40; rng = np.random.default_rng(31); fr = []; arms = []
    for a0, L in ((-3.05, 40), (-.1, 30), (2.8, 26), (.4, 18), (-2.5, 14), (1.9, 8)):
        x, y, pts = 0., 0., []
        for k in range(L): h = a0 + rng.choice((-.9, -.3, .3, .9)); x += math.cos(h); y += .34 * math.sin(h); pts.append((x, y))
        arms.append(pts)
    st = [(rng.uniform(-150, 60), rng.uniform(60, 190), int(rng.integers(2, 5)), rng.uniform(.35, .62)) for _ in range(12)]; em = [(rng.uniform(-120, 60), rng.uniform(50, 190), rng.uniform(.2, .6)) for _ in range(22)]; teeth = [(-19, 8, -.8), (-11, 12, -.55), (-4, 7, -.2), (6, 9, .35), (13, 6, .6)]
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8); g = min(1., (t + .02) / .07); die = max(0., (t - .32) / .33)
        for pts in arms:
            for k, (x, y) in enumerate(pts[:max(1, int(len(pts) * g))]):
                z = k / len(pts)
                if z > 1.2 - 1.3 * die: continue
                h = 5.6 - 7 * t - 2.6 * z; put(a, px + x, py + y, UMBRA); put(a, px + x, py + y + 1, UMBRA); h > .6 and put(a, px + x, py + y - 1, E[min(5, int(h))])
        if t < .34:
            for x0, h0, lean in teeth:
                h = h0 * min(1, (t + .02) / .05) * (1 if t < .14 else 1 - (t - .14) / .2)
                for q in range(int(h)):
                    wd = 2.4 * (1 - q / h0)
                    for k in np.arange(-wd, wd + .1): put(a, px + x0 + lean * q + k, py - q, STONE[2] if k < -wd + 1 else STONE[1] if k < 0 else STONE[0])
        for vx, vy, sz, life in st:
            if t < life:
                x, y = px + vx * t, py - 3 - vy * t + 330 * t * t
                for k in range(sz): put(a, x + k, y + (k + i // 4) % 2, STONE[2 if k == 0 else 1]); put(a, x + k, y + 1 + (k + i // 4) % 2, STONE[0])
        for vx, vy, life in em:
            if t < life: put(a, px + vx * t * (1 - .5 * t), py - 2 - vy * t + 200 * t * t, E[5 - min(4, int(5 * t / life))])
        fr.append(F(a))
    fk.save(OUT, "slam_stones", fr, 60, (px, py))


DEVIL = [(20, 9, 26), (66, 22, 80), (126, 36, 112), (212, 46, 62), (255, 124, 74), (255, 220, 180)]   # the claw: violet flesh, red veins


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


for f in (slam_stones, step_dust): f()
