"""The Gargoyle's state effects, 60 fps: python -I stone.py <out dir> [pale]   (out: assets/sprites/vfx/enemy_gargoyle, or enemy_spearman with pale)
  stone_chips  a blow bites into his stone hide: a flint star, grey chips knocked off away from the hero (to the right), a puff of grit (0.5 s)
  stone_dust   his weight comes down: dust rolled out along the ground both ways, small bits hopping (0.7 s)
  stone_rubble the dead body cracks and falls apart into a heap of lumps, which wears away (1.1 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
LIT, MID, DARK = (168, 156, 142), (112, 102, 96), (62, 58, 60)      # his own greys
if len(sys.argv) > 2 and sys.argv[2] == "pale":      # the Spearman's paler stone
    LIT, MID, DARK = (208, 198, 180), (148, 140, 128), (84, 78, 80)
FLINT, SPARK, GRIT = (255, 246, 214), (255, 190, 96), (138, 128, 118)


def chip(f: Frame, x: float, y: float, r: float, a: float) -> None:
    """A square-cornered lump turned by a, lit from the upper left."""
    c, s = math.cos(a), math.sin(a)
    u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c
    f.put((np.abs(u) < r + 0.9) & (np.abs(v) < r * 0.75 + 0.9), INK)
    m = (np.abs(u) < r) & (np.abs(v) < r * 0.75)
    f.put(m, MID)
    f.put(m & ((f.x - x) + (f.y - y) < -0.4), LIT)
    f.put(m & ((f.x - x) + (f.y - y) > r * 0.8), DARK)


def stone_chips() -> None:
    r = np.random.default_rng(12)
    lumps = [(r.uniform(-75, 40), r.uniform(110, 260), r.uniform(0.9, 2.1), r.uniform(0, 6), r.uniform(-14, 14)) for _ in range(8)]
    grit = [(r.uniform(-180, 180), r.uniform(60, 190), r.uniform(0.12, 0.34)) for _ in range(26)]
    fr = []
    for k in range(30):
        f, t = Frame(110, 96), k / FPS
        cx, cy = 46.0, 44.0
        for a, v, life in grit:
            if t > life: continue
            d, q = v * t * (1 - 0.8 * t), math.radians(a)
            f.put((np.abs(f.x - cx - d * math.cos(q)) < 0.6) & (np.abs(f.y - cy - d * math.sin(q) - 130 * t * t) < 0.6), SPARK if t < 0.1 else GRIT)
        for a, v, z, a0, w in lumps:
            if t > 0.38 and k % 2: continue
            d, q = 4 + v * t * (1 - 0.5 * t), math.radians(a)
            chip(f, cx + d * math.cos(q), cy + d * math.sin(q) + 260 * t * t, z * (1 - 0.35 * t), a0 + w * t)
        if k < 9:
            g = [0.6, 1.0, 1.0, 0.85, 0.7, 0.5, 0.36, 0.24, 0.14][k]
            for i, ang in enumerate((-20, 38, 97, 155, 214, 285)):
                L, q = 17 * g * (1.0 if i % 2 else 0.7), math.radians(ang)
                f.line(cx, cy, cx + L * math.cos(q), cy + L * math.sin(q), 3.0 * g, 0.3, SPARK)
                f.line(cx, cy, cx + L * 0.7 * math.cos(q), cy + L * 0.7 * math.sin(q), 1.6 * g, 0.3, FLINT)
            f.disc(cx, cy, 4.5 * g, FLINT)
        fr.append(f)
    save(OUT, "stone_chips", fr, FPS, (46, 44))


def stone_dust() -> None:
    """Pivot on the ground line, under the middle of him. Loose dust: no outline, eaten away in a pixel pattern as it thins."""
    r = np.random.default_rng(5)
    puffs = [(sg, r.uniform(4, 44), r.uniform(2.0, 5.2), r.uniform(0.0, 0.14), r.uniform(3, 12)) for sg in (-1, 1) for _ in range(12)]
    bits = [(r.uniform(-1, 1), r.uniform(30, 95), r.uniform(50, 120)) for _ in range(16)]
    noise = r.uniform(0, 1, (44, 130))
    fr = []
    for k in range(42):
        f, t = Frame(130, 44), k / FPS
        cx, gy = 65.0, 40.0
        for col, grow, up in ((DARK, 0.0, 0.0), (MID, -1.0, 0.7), (GRIT, -2.4, 1.4)):
            for sg, d, R, t0, rise in puffs:
                u = (t - t0) / 0.54
                if u <= 0 or u >= 1: continue
                rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
                if rad < 0.6: continue
                x, y = cx + sg * (7 + d * (1 - (1 - u) ** 2.4)), gy - rad * 0.4 - rise * u - up
                m = ((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3)
                f.put(m, col)
        for sx, vx, vy in bits:
            y = vy * t - 260 * t * t
            if y > 0 and t < 0.5: f.put((np.abs(f.x - cx - sx * (8 + vx * t)) < 0.8) & (np.abs(f.y - gy + y) < 0.8), LIT)
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "stone_dust", fr, FPS, (65, 40))


def stone_rubble() -> None:
    """Pivot on the ground line, under the middle of the lying body: cracks of light run through it, it breaks into lumps that drop and roll,
    lie a moment as a heap and are eaten away."""
    r = np.random.default_rng(23)
    lumps = []
    for i in range(46):
        x0 = r.uniform(-32, 28)
        top = 24 * (1 - (abs(x0 + 2) / 36) ** 2) + 3
        y0 = r.uniform(1, top)
        z = r.uniform(1.3, 3.6)
        rest = max(0.0, r.uniform(0, 8) * (1 - abs(x0) / 34)) + z * 0.6
        lumps.append((x0, y0, z, rest, r.uniform(-16, 16), r.uniform(0, 6), r.uniform(-9, 9), 0.05 + 0.34 * (1 - y0 / 28) * r.uniform(0.5, 1.3)))
    lumps.sort(key=lambda q: -q[1])
    noise = r.uniform(0, 1, (70, 120))
    cr = [(-18, 9, 34), (-4, 16, -28), (9, 12, 52), (18, 6, -10), (-26, 5, -40)]
    fr = []
    for k in range(66):
        f, t = Frame(120, 70), k / FPS
        cx, gy = 60.0, 64.0
        for x0, y0, z, rest, vx, a0, w, t0 in lumps:
            u = t - t0
            if u < 0: continue
            y = y0 + 22 * u - 230 * u * u
            tl = (22 + math.sqrt(22 * 22 + 920 * max(0.1, y0 - rest))) / 460   # when it lands
            if u > tl: y = rest
            m = min(u, tl + 0.12 * (1 - math.exp(-6 * max(0, u - tl))))
            chip(f, cx + x0 + vx * m, gy - y, z, a0 + w * m)
        if 0 < t < 0.2:
            for x, y, a in cr:
                L, q = 9 * min(1.0, t * 14), math.radians(a)
                f.line(cx + x - L * math.cos(q), gy - y - L * math.sin(q), cx + x + L * math.cos(q), gy - y + L * math.sin(q), 0.9, 1.5, SPARK if t < 0.12 else GRIT)
        if t > 0.72: f.put(noise < (t - 0.72) / 0.36, (0, 0, 0), 0)
        f.put(f.y > gy + 2, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "stone_rubble", fr, FPS, (60, 64))


stone_chips()
stone_dust()
stone_rubble()
