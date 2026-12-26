"""Vaelor's state effects, 60 fps, one cell = 4 rig px: python -I states.py <out dir>   (out: assets/sprites/vfx/enemy_vaelor)
  armor_chips  a blow on his breastplate: a hot flash, splinters of black steel with glowing edges and lava drops thrown back (0.6 s)
  knee_dust    his weight comes down: a low roll of ash both ways with embers in it (0.8 s)
  stab_crack   the point of the greatsword splits a stone: a short lava crack, chips jumping (0.9 s)
  soul_flames  four violet soul flames circling the horns while he is stunned (1.2 s loop)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
WHITE, HOT, GOLD, EMBER, LAVA, BLOOD = (255, 246, 220), (255, 222, 150), (255, 176, 72), (246, 106, 40), (200, 42, 26), (104, 16, 22)
STEEL, STEEL_D, STEEL_L = (62, 52, 60), (38, 30, 40), (120, 104, 108)
ASH_D, ASH, ASH_L = (58, 50, 58), (98, 88, 92), (142, 128, 126)
V_D, V, V_L, V_H = (58, 20, 86), (122, 50, 178), (188, 112, 240), (244, 220, 255)


def shard(f, x, y, r, a, rim):
    c, s = math.cos(a), math.sin(a)
    u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c
    tri = lambda k: (np.abs(v) < (r * 0.62 + k) * (1 - (u + r) / (2 * r + 0.01) * 0.75)) & (u > -r - k) & (u < r + k)
    f.put(tri(0.9), INK); f.put(tri(0.0), STEEL)
    f.put(tri(0.0) & (v < -0.1 * r), STEEL_L)
    f.put(tri(0.0) & (u < -r * 0.45), rim)


def armor_chips():
    r = np.random.default_rng(12)
    cx, cy = 56.0, 60.0
    bits = [(r.uniform(-74, 38), r.uniform(130, 300), r.uniform(2.0, 4.2), r.uniform(0, 6), r.uniform(-16, 16)) for _ in range(11)]
    drops = [(r.uniform(-70, 40), r.uniform(120, 340), r.uniform(1.0, 2.2), r.uniform(0.2, 0.5)) for _ in range(22)]
    fr = []
    for k in range(36):
        f, t = Frame(170, 130), (k + 1) / FPS
        for a, v, z, life in drops:
            if t > life: continue
            q, u = math.radians(a), t / life
            def at(tt):
                d = v * tt * (1 - 0.55 * tt)
                return cx + d * math.cos(q), cy + d * math.sin(q) + 300 * tt * tt
            x1, y1 = at(t); x0, y0 = at(max(0.0, t - 0.03)); w = z * (1 - 0.6 * u)
            f.line(x1, y1, x0, y0, w + 0.6, 0.5, LAVA)
            f.line(x1, y1, x0, y0, w * 0.7, 0.3, GOLD if u < 0.45 else EMBER)
        for a, v, z, a0, w in bits:
            if t > 0.46 and k % 2: continue
            q = math.radians(a); d = 5 + v * t * (1 - 0.5 * t)
            shard(f, cx + d * math.cos(q), cy + d * math.sin(q) + 320 * t * t, z * (1 - 0.25 * t), a0 + w * t, HOT if t < 0.1 else EMBER if t < 0.3 else LAVA)
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.68, 0.5, 0.35, 0.22, 0.12][k]
            for i, ang in enumerate((-30, 24, 82, 146, 204, 268, 318)):
                L, q = 30 * g * (1.0 if i % 2 == 0 else 0.62), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 4.6 * g, 0.4, EMBER)
                f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 2.2 * g, 0.3, HOT)
            f.disc(cx, cy, 3.6 * g, WHITE)
        fr.append(f)
    save(OUT, "armor_chips", fr, FPS, (cx, cy))


def knee_dust():
    r = np.random.default_rng(5)
    puffs = [(sg, r.uniform(6, 78), r.uniform(3.0, 8.5), r.uniform(0.0, 0.15), r.uniform(4, 18)) for sg in (-1, 1) for _ in range(16)]
    bits = [(r.uniform(-1, 1), r.uniform(40, 160), r.uniform(80, 190), i % 3) for i in range(24)]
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
        for sx, vx, vy, c in bits:
            y = vy * t - 420 * t * t
            if y > 0: f.put((np.abs(f.x - cx - sx * (14 + vx * t)) < 1.0) & (np.abs(f.y - gy + y) < 1.0), (ASH_L, GOLD, EMBER)[c])
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "knee_dust", fr, FPS, (110, 58))


def stab_crack():
    r = np.random.default_rng(21)
    W, H, cx, gy = 150, 70, 75.0, 58.0
    arms = []
    for a0, L in ((176, 46), (8, 40), (150, 24), (28, 26), (200, 20)):
        pts, x, y, a = [(cx, gy)], cx, gy, math.radians(a0)
        for i in range(6):
            a2 = a + r.uniform(-0.55, 0.55)
            x += L / 6 * math.cos(a2); y = min(H - 2, max(gy - 5, y + L / 6 * math.sin(a2) * 0.34)); pts.append((x, y))
        arms.append(pts)
    bits = [(r.uniform(-1, 1), r.uniform(50, 190), r.uniform(120, 270), r.uniform(1.2, 2.8), r.uniform(0, 6)) for _ in range(12)]
    emb = [(r.uniform(-30, 30), r.uniform(-20, 20), r.uniform(60, 190), r.uniform(0.25, 0.6)) for _ in range(20)]
    fr = []
    for k in range(54):
        f, t = Frame(W, H), k / FPS
        grow, cool = min(1.0, t / 0.09), t / 0.9
        for w, col, till in ((2.3, INK, 1.0), (1.6, BLOOD, 0.94), (1.1, LAVA, 0.8), (0.7, EMBER, 0.55), (0.45, HOT, 0.28)):
            if cool > till: continue
            for pts in arms:
                m = max(1, int(round(grow * (len(pts) - 1))))
                for (x0, y0), (x1, y1), i in zip(pts, pts[1:m + 1], range(9)):
                    f.line(x0, y0, x1, y1, w * (1 - 0.1 * i), w * (0.9 - 0.1 * i), col)
        for sx, vx, vy, z, a in bits:
            y = vy * t - 430 * t * t
            if y > 0 or t < 0.03: f.poly([(cx + sx * (4 + vx * t) + z * 1.3 * math.cos(a + t * 14 + q), gy - max(0, y) + z * math.sin(a + t * 14 + q)) for q in (0, 2.1, 4.0)], STEEL_L if z < 1.8 else ASH_D) if hasattr(f, "poly") else f.disc(cx + sx * (4 + vx * t), gy - max(0, y), z * 0.7, STEEL_L if z < 1.8 else ASH_D)
        for x, vx, vy, life in emb:
            if t < life: f.put((np.abs(f.x - cx - x - vx * t) < 1.0) & (np.abs(f.y - gy + vy * t * (1 - 0.5 * t)) < 1.0), HOT if t < 0.12 else GOLD if t < life * 0.6 else EMBER)
        fr.append(f)
    save(OUT, "stab_crack", fr, FPS, (cx, gy))


def soul_flames():
    fr, N = [], 72
    for k in range(N):
        f = Frame(90, 52); cx, cy = 45.0, 32.0
        st = []
        for i in range(4):
            q = 2 * math.pi * (k / N + i / 4)
            st.append((math.sin(q), cx + 33 * math.cos(q), cy + 9 * math.sin(q), i, q))
        for dep, x, y, i, q in sorted(st):
            z = 1.0 + 0.22 * dep
            wob = math.sin(2 * math.pi * (3 * k / N) + i * 1.7)
            tail = 1.0 if math.sin(q) > 0 else -1.0       # the tongue trails behind its way round
            for grow, col in ((1.2, INK), (0.0, V_D if dep < -0.3 else V), (-1.3, V if dep < -0.3 else V_L), (-2.5, V_H)):
                for j in range(9):
                    u = j / 8
                    rad = (4.2 * (1 - u) ** 0.8 + 0.3) * z + grow
                    if rad > 0.3: f.disc(x + tail * 5.5 * u * u + wob * 1.6 * u, y - 13 * z * u, rad, col)
        fr.append(f)
    save(OUT, "soul_flames", fr, FPS, (45, 32))


if __name__ == "__main__":
    armor_chips(); knee_dust(); soul_flames()      # stab_crack: pull.py since Task 20.182
