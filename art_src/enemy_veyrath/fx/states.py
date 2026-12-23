"""Veyrath's state effects, 60 fps, one cell = 4 rig px: python -I states.py <out dir>   (out: assets/sprites/vfx/enemy_veyrath)
  bone_chips   a blow under his ribs: a violet flash, splinters of bone plate and black ichor thrown back (0.6 s)
  knee_ash     his weight comes down: a low roll of grave ash both ways with violet motes (0.8 s)
  hook_crack   the point of the scythe bites a stone: a violet crack, chips jumping (0.9 s)
  soul_skulls  four small soul skulls with violet tails circling the horns while he is stunned (1.2 s loop)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
WHITE, PALE, PINK, MAG, VIO, DEEP = (255, 240, 255), (248, 196, 255), (240, 110, 220), (190, 48, 170), (118, 34, 138), (54, 16, 74)
BONE_L, BONE, BONE_D = (232, 212, 170), (178, 148, 104), (96, 72, 54)
ICHOR, ICHOR_L = (34, 18, 40), (92, 40, 98)
ASH_D, ASH, ASH_L = (52, 44, 62), (90, 78, 102), (136, 120, 146)


def bone_chips():
    r = np.random.default_rng(31)
    cx, cy = 56.0, 60.0
    bits = [(r.uniform(-74, 38), r.uniform(130, 300), r.uniform(3.0, 6.4), r.uniform(0, 6), r.uniform(-13, 13)) for _ in range(13)]
    drops = [(r.uniform(-70, 44), r.uniform(120, 320), r.uniform(1.2, 2.6), r.uniform(0.22, 0.52)) for _ in range(20)]
    fr = []
    for k in range(36):
        f, t = Frame(170, 130), (k + 1) / FPS
        for i, (a, v, z, life) in enumerate(drops):
            if t > life: continue
            q, u = math.radians(a), t / life
            def at(tt):
                d = v * tt * (1 - 0.55 * tt)
                return cx + d * math.cos(q), cy + d * math.sin(q) + 320 * tt * tt
            x1, y1 = at(t); x0, y0 = at(max(0.0, t - 0.035)); w = z * (1 - 0.55 * u)
            f.line(x1, y1, x0, y0, w + 0.7, 0.5, ICHOR)
            f.line(x1, y1, x0, y0, w * 0.55, 0.3, ICHOR_L if i % 3 else MAG)
        for a, v, z, a0, w in bits:
            if t > 0.46 and k % 2: continue
            q = math.radians(a); d = 5 + v * t * (1 - 0.5 * t)
            x, y, g = cx + d * math.cos(q), cy + d * math.sin(q) + 330 * t * t, a0 + w * t
            c, s = math.cos(g), math.sin(g)
            for grow, col in ((0.9, INK), (0.0, BONE_D), (-0.8, BONE), (-1.7, BONE_L)):    # a curved splinter, thick at the root
                m = z + grow
                if m <= 0.3: continue
                f.line(x - c * z, y - s * z, x, y + 0.6 * z * 0.4, m * 0.62, m * 0.55, col); f.line(x, y + 0.24 * z, x + c * z * 1.3, y + s * z * 1.3, m * 0.5, 0.2, col)
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.68, 0.5, 0.35, 0.22, 0.12][k]
            for i, ang in enumerate((-30, 24, 82, 146, 204, 268, 318)):
                L, q = 30 * g * (1.0 if i % 2 == 0 else 0.62), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 4.6 * g, 0.4, MAG)
                f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 2.2 * g, 0.3, PALE)
            f.disc(cx, cy, 3.6 * g, WHITE)
        fr.append(f)
    save(OUT, "bone_chips", fr, FPS, (cx, cy))


def knee_ash():
    r = np.random.default_rng(6)
    puffs = [(sg, r.uniform(6, 82), r.uniform(3.0, 8.5), r.uniform(0.0, 0.15), r.uniform(4, 18)) for sg in (-1, 1) for _ in range(16)]
    motes = [(r.uniform(-1, 1), r.uniform(30, 130), r.uniform(20, 70), r.uniform(0.35, 0.8), r.uniform(0, 6)) for _ in range(22)]
    noise = r.uniform(0, 1, (64, 220))
    fr = []
    for k in range(48):
        f, t = Frame(220, 64), k / FPS
        cx, gy = 110.0, 58.0
        for col, grow, up in ((ASH_D, 0.0, 0.0), (ASH, -1.6, 1.2), (ASH_L, -4.0, 2.4)):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.62
                if u <= 0 or u >= 1: continue
                rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if rad < 0.6: continue
                x, y = cx + sg * (12 + d * (1 - (1 - u) ** 2.4)), gy - rad * 0.4 - rise * u - up
                f.put(((f.x - x) ** 2 + ((f.y - y) / 0.66) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)
        for sx, vx, vy, life, ph in motes:
            if 0.045 + 0.004 * ph < t < life:      # not before they have spread: all together they were a bar on the floor
                x, y = cx + sx * (12 + vx * t * (1 - 0.4 * t)) + 2 * math.sin(t * 9 + ph), gy - 3 - vy * t
                f.put((np.abs(f.x - x) < 1.0) & (np.abs(f.y - y) < 1.0), PALE if t < life * 0.35 else PINK if t < life * 0.7 else VIO)
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "knee_ash", fr, FPS, (110, 58))


def hook_crack():
    r = np.random.default_rng(22)
    W, H, cx, gy = 150, 70, 75.0, 58.0
    arms = []
    for a0, L in ((176, 46), (8, 40), (150, 24), (28, 26), (200, 20)):
        pts, x, y, a = [(cx, gy)], cx, gy, math.radians(a0)
        for i in range(6):
            a2 = a + r.uniform(-0.55, 0.55)
            x += L / 6 * math.cos(a2); y = min(H - 2, max(gy - 5, y + L / 6 * math.sin(a2) * 0.34)); pts.append((x, y))
        arms.append(pts)
    bits = [(r.uniform(-1, 1), r.uniform(50, 190), r.uniform(120, 270), r.uniform(1.2, 2.8)) for _ in range(12)]
    emb = [(r.uniform(-30, 30), r.uniform(-20, 20), r.uniform(60, 190), r.uniform(0.25, 0.6)) for _ in range(20)]
    fr = []
    for k in range(54):
        f, t = Frame(W, H), k / FPS
        grow, cool = min(1.0, t / 0.09), t / 0.9
        for w, col, till in ((2.3, INK, 1.0), (1.6, DEEP, 0.94), (1.1, VIO, 0.8), (0.7, PINK, 0.55), (0.45, WHITE, 0.28)):
            if cool > till: continue
            for pts in arms:
                m = max(1, int(round(grow * (len(pts) - 1))))
                for (x0, y0), (x1, y1), i in zip(pts, pts[1:m + 1], range(9)):
                    f.line(x0, y0, x1, y1, w * (1 - 0.1 * i), w * (0.9 - 0.1 * i), col)
        for sx, vx, vy, z in bits:
            y = vy * t - 430 * t * t
            if y > 0 or t < 0.03:
                X, Y = cx + sx * (4 + vx * t), gy - max(0, y)
                w = int(round(z)); f.put((np.abs(f.x - X) < w * 0.5 + 1) & (np.abs(f.y - Y) < w * 0.5 + 1), INK); f.put((np.abs(f.x - X) < w * 0.5 + 0.1) & (np.abs(f.y - Y) < w * 0.5 + 0.1), ASH_L if z < 1.8 else ASH)
        for x, vx, vy, life in emb:
            if t < life: f.put((np.abs(f.x - cx - x - vx * t) < 1.0) & (np.abs(f.y - gy + vy * t * (1 - 0.5 * t)) < 1.0), WHITE if t < 0.12 else PINK if t < life * 0.6 else VIO)
        fr.append(f)
    save(OUT, "hook_crack", fr, FPS, (cx, gy))


SKULL = ("...#####...",
         "..#LLLll#..",
         ".#LLLllld#.",
         "#LLLllllld#",
         "#leelleeld#",
         "#eeeleeeld#",
         "#leelleedd#",
         ".#lleelld#.",
         "..#llldd#..",
         "..#l#l#d#..",
         "...#.#.#...")


def soul_skulls():
    fr, N = [], 72
    cols = {"#": INK, "L": WHITE, "l": PALE, "d": PINK, "e": DEEP, "x": VIO, "b": PALE}
    dim = {"#": INK, "L": PINK, "l": MAG, "d": VIO, "e": DEEP, "x": DEEP, "b": MAG}
    for k in range(N):
        f = Frame(110, 56); cx, cy = 55.0, 30.0
        st = []
        for i in range(4):
            q = 2 * math.pi * (k / N + i / 4)
            st.append((math.sin(q), i, q))
        for dep, i, q in sorted(st):
            at = lambda b: (cx + 35 * math.cos(q - b), cy + 9 * math.sin(q - b) + 1.6 * math.sin(2 * math.pi * 2 * k / N + i * 1.6 - b * 3))
            far = dep < -0.25
            for grow, col in ((1.0, INK), (0.0, DEEP if far else VIO), (-1.2, VIO if far else MAG), (-2.3, MAG if far else PINK)):    # the tail it drags along its way
                for j in range(12):
                    u = j / 11
                    x, y = at(0.10 + 0.85 * u); rad = 4.4 * (1 - u) ** 0.8 + grow
                    if rad > 0.25: f.disc(x, y - 1.5 * u, rad, col)
            x, y = at(0.0); X, Y = int(round(x)) - 5, int(round(y)) - 6
            for yy, row in enumerate(SKULL):
                for xx, ch in enumerate(row):
                    if ch != ".": f.put((np.floor(f.x) == X + xx) & (np.floor(f.y) == Y + yy), (dim if far else cols)[ch])
        fr.append(f)
    save(OUT, "soul_skulls", fr, FPS, (55, 30))


if __name__ == "__main__":
    bone_chips(); knee_ash(); hook_crack(); soul_skulls()
