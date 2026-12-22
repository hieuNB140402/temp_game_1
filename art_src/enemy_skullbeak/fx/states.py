"""The Skullbeak's state effects: python -I states.py <out dir>   (out: assets/sprites/vfx/enemy_skullbeak)
  feather_puff  a hit knocks plumes loose: a red spark at the chest, seven feathers burst away and sink (0.6 s)
  stun_stars    three blood-red sparks circling over the skull (0.8 s loop)
  feather_fall  the death: plumes float down around the body, swinging (1.6 s)
  dust_puff     dust and grit off the stones as the body drops (0.45 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import (BLOOD, BONE, EMBER, HOT, INK, MIST, PALE, SLATE, STEEL, Frame, save)  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 30.0


def feather_puff() -> None:
    r = np.random.default_rng(5)
    fl = [(r.uniform(-75, 35), r.uniform(70, 130), r.uniform(0, 360), r.choice([-1, 1]) * r.uniform(160, 420), r.uniform(11, 16)) for _ in range(8)]
    fr = []
    for k in range(18):
        f, t = Frame(84, 76), k / FPS
        for a, v, a0, w, L in fl:
            d = v * (1 - math.exp(-5.0 * t)) / 5.0 * 2.3
            if t > 0.38 + (L - 11) * 0.03 and k % 2: continue   # they flicker out
            f.feather(36 + d * math.cos(math.radians(a)) + 4, 38 + d * math.sin(math.radians(a)) + 40 * t * t, a0 + w * t * math.exp(-1.5 * t), L, 5.2)
        if k < 5:
            R = [6, 13, 17, 13, 7][k]
            for q in range(6):
                a = math.radians(q * 60 + 14)
                f.line(36 + R * 0.35 * math.cos(a), 38 + R * 0.35 * math.sin(a), 36 + R * math.cos(a), 38 + R * math.sin(a), 2.6, 0.8, EMBER if k < 3 else BLOOD)
            if k < 3: f.disc(36, 38, 4 - k, HOT)
        fr.append(f)
    save(OUT, "feather_puff", fr, FPS, (36, 38))


def stun_stars() -> None:
    n, fr = 24, []
    for k in range(n):
        f = Frame(60, 28)
        it = sorted(((math.sin(math.tau * (k / n + q / 3)), math.cos(math.tau * (k / n + q / 3))) for q in range(3)))
        for s, c in it:
            x, y, big = 30 + 21 * c, 14 + 5.5 * s, s > -0.3
            f.cross(x, y, 8.6 if big else 5.6, INK)
            f.cross(x, y, 6.6 if big else 3.8, EMBER if big else BLOOD)
            f.cross(x, y, 2.4 if big else 1.2, PALE if big else EMBER)
        fr.append(f)
    save(OUT, "stun_stars", fr, FPS, (30, 14), True)


def feather_fall() -> None:
    r = np.random.default_rng(11)
    fl = [(r.uniform(10, 118), r.uniform(4, 40), r.uniform(20, 34), r.uniform(0, 6.28), r.uniform(11, 17), r.uniform(0, 0.45)) for _ in range(13)]
    fr = []
    for k in range(48):
        f, t = Frame(128, 84), k / FPS
        for x, y, v, ph, L, t0 in fl:
            u = t - t0
            if u < 0 or u > 1.12 or (u > 0.85 and k % 2): continue
            s = math.sin(5.2 * u + ph)
            f.feather(x + 7 * s, min(80, y + v * u + 3 * abs(s)), 90 + 65 * math.cos(5.2 * u + ph), L, 5.2)
        fr.append(f)
    save(OUT, "feather_fall", fr, FPS, (64, 80))


def dust_puff() -> None:
    r = np.random.default_rng(3)
    pf = [(sg, r.uniform(10, 46), r.uniform(1, 9), r.uniform(2.6, 5.2)) for sg in (-1, 1) for _ in range(8)]
    gr = [(r.uniform(-70, 70), r.uniform(40, 85), r.choice([1, 2])) for _ in range(12)]
    fr = []
    for k in range(14):
        f, t, u = Frame(120, 34), k / FPS, k / 13
        for col, sh in ((INK, 1.0), ((70, 72, 86), 0.0), ((112, 114, 128), -1.4)):
            for sg, d, h, R in pf:
                rr = R * (0.6 + 0.9 * u) * (1 - u ** 2.2) + sh
                if rr > 0.7: f.disc(60 + sg * (8 + d * (1 - (1 - u) ** 2)) - (0.8 if sh < 0 else 0), 30 - h * u + (sh if sh < 0 else 0), rr, col, 0.72)
        for vx, vy, s in gr:
            x, y = 60 + vx * t, 30 - vy * t + 170 * t * t
            if y < 31: f.put((np.abs(f.x - x) < s / 2 + .1) & (np.abs(f.y - y) < s / 2 + .1), STEEL)
        fr.append(f)
    save(OUT, "dust_puff", fr, FPS, (60, 31))


for fn in (feather_puff, stun_stars, feather_fall, dust_puff): fn()
