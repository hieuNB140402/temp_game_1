"""The Gargoyle's blade effects, 60 fps: python -I blade.py <out dir>   (out: assets/sprites/vfx/enemy_gargoyle)
  pierce     the thrust: a cold needle of light along the blade, through the point (the pivot) and out behind the hero; it splits and breaks up
             (0.4 s; the blade gets there on frame 2)
  claw_dust  a clawed foot pushes off or lands: a low kick of dust to the right (0.4 s; pivot on the ground)
  cut_hit, cut_hit_fire   the wound of each of Twin Cut's two cuts (0.33 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
DEEP, BLUE, ICE, WHITE = (34, 62, 132), (74, 138, 226), (164, 214, 255), (250, 253, 255)
DARK, MID, GRIT = (62, 58, 60), (112, 102, 96), (138, 128, 118)


def needle(f: Frame, x0: float, x1: float, y: float, w: float, col: tuple) -> None:
    """A spindle from x0 to x1 (sharp at both ends, fattest near the front x0)."""
    if x1 - x0 < 1 or w <= 0: return
    u = np.clip((f.x - x0) / (x1 - x0), 0, 1)
    h = w / 2 * np.where(u < 0.3, np.sqrt(u / 0.3), (1 - (u - 0.3) / 0.7) ** 0.8)
    f.put((f.x > x0) & (f.x < x1) & (np.abs(f.y - y) <= np.maximum(h, 0.01)), col)


def pierce() -> None:
    r = np.random.default_rng(8)
    cx, cy = 60.0, 30.5
    shards = [(r.uniform(150, 210), r.uniform(90, 240), r.uniform(3, 8)) for _ in range(12)] + [(r.uniform(-60, 60), r.uniform(60, 150), r.uniform(2, 4)) for _ in range(6)]
    fr = []
    for k in range(24):
        f, t = Frame(130, 61), (k - 2) / FPS      # t = 0: the point is in
        front = cx + 26 - 58 * min(1.0, ((k + 1) / 4.0)) ** 1.2
        back = cx + 40 - 66 * max(0.0, (k - 4) / 10.0) ** 1.4
        g = max(0.0, 1 - max(0, k - 4) / 10.0)
        if g > 0:
            for col, w in ((DEEP, 7.4), (BLUE, 5.4), (ICE, 3.4), (WHITE, 1.6)): needle(f, front, back, cy, w * g, col)
            for dy, a, b, w in ((-5, 8, -12, 1.4), (5, 2, -16, 1.5)):   # the air cut open beside it
                if k >= 2: needle(f, front + a, back + b, cy + dy * (1 + 0.03 * k), w * g + 0.6, BLUE)
        if 0 <= t < 0.16:      # the ring the point punches in the air, seen from the side
            q = t / 0.16
            R, th = 5 + 10 * (1 - (1 - q) ** 2), 3.0 * (1 - q)
            d = np.hypot((f.x - cx + 5 * q) / 0.36, f.y - cy)
            f.put(np.abs(d - R) < th / 2 + 0.4, BLUE)
            f.put(np.abs(d - R) < th / 2 - 0.6, ICE)
        if 0 <= t < 0.1:
            z = [10, 14, 11, 8, 5, 3][min(5, int(t * FPS + 0.5))]
            f.cross(cx, cy, z, ICE)
            f.cross(cx, cy, z * 0.62, WHITE)
        for a, v, L in shards:
            if t < 0 or t > 0.3 or (t > 0.2 and k % 2): continue
            d, q = 6 + v * t * (1 - 1.1 * t), math.radians(a)
            x, y, l2 = cx + d * math.cos(q), cy + d * math.sin(q) + 40 * t * t, L * (1 - t / 0.34)
            f.line(x, y, x - l2 * math.cos(q), y - l2 * math.sin(q), 1.5, 0.8, ICE if L > 5 else BLUE)
        fr.append(f)
    save(OUT, "pierce", fr, FPS, (cx, cy))


def claw_dust() -> None:
    r = np.random.default_rng(3)
    puffs = [(r.uniform(6, 40), r.uniform(1.6, 4.2), r.uniform(0, 0.08), r.uniform(3, 13)) for _ in range(11)]
    bits = [(r.uniform(40, 150), r.uniform(50, 130)) for _ in range(9)]
    noise = r.uniform(0, 1, (30, 70))
    fr = []
    for k in range(24):
        f, t = Frame(70, 30), k / FPS
        for col, grow, up in ((DARK, 0.0, 0.0), (MID, -0.9, 0.6), (GRIT, -2.0, 1.2)):
            for d, R, t0, rise in puffs:
                u = (t - t0) / 0.31
                if u <= 0 or u >= 1: continue
                rad = R * (0.5 + 0.5 * min(1.0, u * 4)) + grow
                if rad < 0.6: continue
                x, y = 12 + d * (1 - (1 - u) ** 2.2), 26 - rad * 0.4 - rise * u - up
                f.put(((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)
        for vx, vy in bits:
            y = vy * t - 300 * t * t
            if y > 0: f.put((np.abs(f.x - 12 - vx * t) < 0.7) & (np.abs(f.y - 26 + y) < 0.7), GRIT)
        f.put(f.y > 27, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "claw_dust", fr, FPS, (12, 26))


def cut_hit(name: str, ramp: tuple, seed: int) -> None:
    """The wound of a cut, drawn level (the game turns it along the cut): a thin split that opens and shuts, sparks thrown both ways."""
    r = np.random.default_rng(seed)
    deep, main, lit, white = ramp
    sp = [(r.choice([-1, 1]), r.uniform(60, 230), r.uniform(-60, 60), r.uniform(0.1, 0.26)) for _ in range(20)]
    fr = []
    for k in range(20):
        f, t = Frame(90, 50), k / FPS
        L = 34 * min(1.0, (k + 1) / 3.0) * (1 - max(0, k - 6) / 16.0)
        g = (1 - k / 14.0) if k < 14 else 0
        for col, w in ((deep, 6.4), (main, 4.4), (lit, 2.6), (white, 1.2)):
            if w * g > 0.4:
                f.line(45, 25, 45 - L, 25, w * g, 0.4, col)
                f.line(45, 25, 45 + L, 25, w * g, 0.4, col)
        if k < 5: f.cross(45, 25, [7, 10, 8, 5, 3][k], lit); f.cross(45, 25, [4, 6, 5, 3, 1][k], white)
        for sg, v, vy, life in sp:
            if t < life: f.put((np.abs(f.x - 45 - sg * (4 + v * t * (1 - t))) < 0.8) & (np.abs(f.y - 25 - vy * t) < 0.8), white if t < 0.06 else lit)
        fr.append(f)
    save(OUT, name, fr, FPS, (45, 25))


pierce()
claw_dust()
cut_hit("cut_hit", (DEEP, BLUE, ICE, WHITE), 6)
cut_hit("cut_hit_fire", ((120, 38, 20), (222, 98, 30), (255, 184, 84), (255, 248, 220)), 16)
