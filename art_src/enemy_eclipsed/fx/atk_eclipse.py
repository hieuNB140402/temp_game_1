"""The sword wearing the eclipse: python -I atk_eclipse.py <out dir>   (1 art px a cell, a rig loop on the sword). The rest of Eclipse Fall is drawn by umbral.py since 2026-12-27 (Task 20.183)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from flames import F as G, tongue  # noqa: E402, F401
from rigtrail import EMBER as E, UMBRA, F, Rig, trail, umbra  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
BLACK = (7, 4, 9); PALE = [(120, 96, 110), (196, 168, 160), (255, 244, 220)]; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]; NIGHT = [(34, 8, 18), (12, 6, 12), (8, 4, 9), (150, 16, 26), (255, 112, 44), (255, 222, 164)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def fire(v: np.ndarray, ramp=E[1:]) -> np.ndarray:
    a = np.zeros((*v.shape, 4), np.uint8)
    for c, lo in zip(ramp, (0.0, 1.0, 2.0, 3.0, 4.0)): a[v > lo] = (*c, 255)
    return a


def nova() -> None:
    """The sword wearing the eclipse: the night runs out of the guard and past the steel as one long blade, thin fire on both edges, strands of it streaming off the point."""
    n = 20; W, H, ox, oy = 128, 116, -72, 60; fr = []; a0, b0 = np.array([34.5, 86.5]), np.array([-5.2, 121.2]); u = (b0 - a0) / np.linalg.norm(b0 - a0); s = np.array([-u[1], u[0]]); L = 88.0; yy, xx = np.mgrid[0:H, 0:W]; d = np.stack([xx + .5 + ox - a0[0], yy + .5 + oy - a0[1]], -1); al, ac = d @ u, d @ s
    rng = np.random.default_rng(9); lk = [(rng.uniform(.1, .8), k, rng.uniform(13, 26), rng.uniform(0, 1), rng.uniform(0, 6)) for k in (-1, 1) for _ in range(8)]
    for i in range(n):
        T = 2 * math.pi * i / n; v = np.zeros((H, W)); half = 8.0 * np.clip((L - al) / L, 0, 1) ** .62 * np.clip((al + 1) / 11, .34, 1) + .5 * np.sin(al * .55 - 2 * T); bend = 1.8 * np.sin(al * .045) * (al / L)
        for f, k, ln, ph, sd in lk:
            z = (i / n + ph) % 1; q = f * L + 12 * z; p = a0 + u * q + s * k * (7.8 * max(0, 1 - q / L) ** .62 + .6); g = math.sin(math.pi * z) ** .6; an = math.atan2(*(u * .96 + s * k * .22)[::-1]); tongue(v, p[0] - ox, p[1] - oy, an, ln * g, 1.5, 2 * T, sd, 2.4, .25, max(0, z - .6), .7)
        a = np.zeros((H, W, 4), np.uint8); a[v > 0] = (*E[1], 255); a[v > 1.4] = (*E[2], 255); a[v > 2.8] = (*E[3], 255); body = (al > 0) & (al < L) & (np.abs(ac - bend) < half); a[body] = (*E[4], 255); a[body & (np.abs(ac - bend) > half - .5) & (np.sin(al * .35 - 2 * T) > .1)] = (*E[5], 255); a[body & (np.abs(ac - bend) < half - 1.0)] = (*UMBRA, 255); a[body & (np.abs(ac - bend) < .5) & (al < L * .72) & (np.sin(al * .28 - 3 * T) > .1)] = (*E[2], 255)
        fr.append(F(a))
    fk.save(OUT, "nova", fr, 24, (38.0 - ox, 84.0 - oy), True)


if __name__ == "__main__": nova()
