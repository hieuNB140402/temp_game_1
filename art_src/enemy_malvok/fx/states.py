"""Malvok's state effects, 60 fps, one cell = 4 rig px: python -I states.py <out dir>   (out: assets/sprites/vfx/enemy_malvok)
  blood_chips  a blow opens the hide between the plates: a hot flash, dark blood thrown away from the hero, rusty plate chips (0.55 s)
  knee_dust    his weight comes down on the stones: a low dust roll both ways, grit hopping (0.8 s)
  stun_star    four dull gold stars circling the horns (1.0 s loop)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
BLOOD, BLOOD_D, BLOOD_L = (126, 22, 30), (72, 12, 22), (188, 44, 44)
RUST, STEEL, STEEL_D = (150, 88, 58), (150, 140, 134), (84, 74, 74)
HOT, EMBER, DUST, DUST_D = (255, 238, 204), (244, 132, 62), (140, 126, 112), (84, 76, 74)


def chip(f, x, y, r, a, mid, lit):
    c, s = math.cos(a), math.sin(a)
    u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c
    f.put((np.abs(u) < r + 0.9) & (np.abs(v) < r * 0.6 + 0.9), INK)
    m = (np.abs(u) < r) & (np.abs(v) < r * 0.6)
    f.put(m, mid)
    f.put(m & ((f.x - x) + (f.y - y) < -0.3), lit)


def blood_chips():
    r = np.random.default_rng(31)
    cx, cy = 60.0, 62.0
    drops = [(r.uniform(-62, 34), r.uniform(120, 330), r.uniform(1.2, 3.0), r.uniform(0.26, 0.55)) for _ in range(26)]
    chips = [(r.uniform(-80, 30), r.uniform(130, 280), r.uniform(1.6, 3.0), r.uniform(0, 6), r.uniform(-14, 14), i % 2) for i in range(7)]
    fr = []
    for k in range(33):
        f, t = Frame(170, 130), (k + 1) / FPS   # never 0: a streak of no length would fill the frame
        for a, v, z, life in drops:
            if t > life: continue
            q, u = math.radians(a), t / life
            def at(tt):
                d = v * tt * (1 - 0.55 * tt)
                return cx + d * math.cos(q), cy + d * math.sin(q) + 330 * tt * tt
            x1, y1 = at(t); x0, y0 = at(max(0.0, t - 0.035))
            w = z * (1 - 0.6 * u)
            f.line(x1, y1, x0, y0, w + 1.0, 0.8, BLOOD_D)
            f.line(x1, y1, x0, y0, w, 0.4, BLOOD)
            if w > 1.3: f.disc(x1 - 0.5, y1 - 0.5, 0.8, BLOOD_L)
        for a, v, z, a0, w, steel in chips:
            if t > 0.42 and k % 2: continue
            q = math.radians(a); d = 4 + v * t * (1 - 0.5 * t)
            chip(f, cx + d * math.cos(q), cy + d * math.sin(q) + 330 * t * t, z * (1 - 0.3 * t), a0 + w * t, STEEL_D if steel else RUST, STEEL if steel else EMBER)
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.68, 0.5, 0.35, 0.22, 0.12][k]
            for i, ang in enumerate((-24, 34, 88, 150, 208, 282)):
                L, q = 27 * g * (1.0 if i % 2 else 0.68), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 4.4 * g, 0.4, EMBER)
                f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 2.2 * g, 0.3, HOT)
            f.disc(cx, cy, 6.0 * g, HOT)
        fr.append(f)
    save(OUT, "blood_chips", fr, FPS, (cx, cy))


def knee_dust():
    r = np.random.default_rng(8)
    puffs = [(sg, r.uniform(6, 72), r.uniform(3.0, 8.0), r.uniform(0.0, 0.15), r.uniform(4, 18)) for sg in (-1, 1) for _ in range(15)]
    bits = [(r.uniform(-1, 1), r.uniform(40, 150), r.uniform(80, 180)) for _ in range(22)]
    noise = r.uniform(0, 1, (64, 210))
    fr = []
    for k in range(48):
        f, t = Frame(210, 64), k / FPS
        cx, gy = 105.0, 58.0
        for col, grow, up in ((DUST_D, 0.0, 0.0), (DUST, -1.6, 1.2), ((174, 160, 142), -4.0, 2.4)):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.62
                if u <= 0 or u >= 1: continue
                rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if rad < 0.6: continue
                x, y = cx + sg * (14 + d * (1 - (1 - u) ** 2.4)), gy - rad * 0.4 - rise * u - up
                f.put(((f.x - x) ** 2 + ((f.y - y) / 0.66) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)
        for sx, vx, vy in bits:
            y = vy * t - 420 * t * t
            if y > 0: f.put((np.abs(f.x - cx - sx * (14 + vx * t)) < 1.0) & (np.abs(f.y - gy + y) < 1.0), (188, 172, 150))
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "knee_dust", fr, FPS, (105, 58))


def stun_star():
    fr = []
    for k in range(60):
        f = Frame(76, 34); cx, cy = 38.0, 17.0
        st = []
        for i in range(4):
            q = 2 * math.pi * (k / 60 + i / 4)
            st.append((math.sin(q), cx + 28 * math.cos(q), cy + 8 * math.sin(q)))
        for dep, x, y in sorted(st):
            z = 4.6 + 1.5 * dep
            c = (255, 214, 110) if dep > -0.2 else (170, 122, 58)
            for w, col in ((1.2, INK), (0.0, c)):
                dx, dy = np.abs(f.x - x), np.abs(f.y - y)
                f.put((dx / (z + w) + dy / (0.34 * z + w) < 1) | (dy / (z + w) + dx / (0.34 * z + w) < 1), col)
            f.disc(x, y, 0.9, (255, 246, 210))
        fr.append(f)
    save(OUT, "stun_star", fr, FPS, (38, 17))


if __name__ == "__main__":
    blood_chips(); knee_dust(); stun_star()
