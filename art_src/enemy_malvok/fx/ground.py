"""What Malvok does to the stones, 60 fps, one cell = 4 rig px: python -I ground.py <out dir>
  drag_sparks   the cleaver's tip ploughing the floor as he walks: sparks fanned out behind it, a glowing scratch, grit (0.4 s loop; pivot = the tip)
  heavy_step    a foot slammed down: a low ring of dust, pebbles hopping (0.45 s; pivot on the ground)
  cleave_burst  the blade bites in: the floor splits along the cut with a hot core, slabs heave up, blood-red embers, a dust wave (0.95 s; pivot = the bite)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
HOT, GOLD, EMBER, RED, DARKRED = (255, 244, 214), (255, 198, 104), (242, 118, 52), (176, 40, 36), (84, 18, 24)
D0, D1, D2 = (72, 66, 68), (118, 108, 102), (164, 152, 138)
S0, S1, S2 = (46, 46, 56), (86, 88, 98), (142, 146, 152)


def dust(f, puffs, t, cx, gy, noise, flat=0.66, dur=0.6, cols=(D0, D1, D2)):
    for col, grow, up in zip(cols, (0.0, -1.5, -3.6), (0.0, 1.2, 2.2)):
        for sg, d, R, t0, rise in puffs:
            u = (t - t0) / dur
            if u <= 0 or u >= 1: continue
            rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
            if rad < 0.6: continue
            x, y = cx + sg * (5 + d * (1 - (1 - u) ** 2.4)), gy - rad * 0.4 - rise * u - up
            f.put(((f.x - x) ** 2 + ((f.y - y) / flat) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)


def drag_sparks():
    r = np.random.default_rng(12)
    N = 24
    sp = [(r.integers(0, N), r.uniform(8, 62), r.uniform(90, 300), r.uniform(0.1, 0.3)) for _ in range(46)]
    fr = []
    for k in range(N):
        f = Frame(90, 50); cx, gy = 12.0, 44.0
        f.line(cx, gy, cx + 38 + 4 * (k % 3), gy, 2.4, 0.5, DARKRED)
        f.line(cx, gy, cx + 20 + 3 * (k % 2), gy, 1.8, 0.5, EMBER)
        for k0, a, v, life in sp:
            t = ((k - k0) % N) / FPS + 0.004
            if t > life: continue
            q = math.radians(a)
            def p(tt): return cx + v * tt * math.cos(q), gy - v * tt * math.sin(q) + 420 * tt * tt
            (x1, y1), (x0, y0) = p(t), p(max(0.0, t - 0.028))
            u = t / life
            f.line(x1, y1, x0, y0, 1.7 * (1 - 0.4 * u), 0.7, HOT if u < 0.3 else GOLD if u < 0.65 else EMBER)
        f.disc(cx, gy - 0.5, 2.6 if k % 4 < 2 else 1.8, HOT)
        f.put(f.y > gy + 2, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "drag_sparks", fr, FPS, (12, 44), True)


def heavy_step():
    r = np.random.default_rng(5)
    puffs = [(sg, r.uniform(4, 34), r.uniform(2.2, 5.4), r.uniform(0, 0.07), r.uniform(2, 9)) for sg in (-1, 1) for _ in range(10)]
    bits = [(r.uniform(-1, 1), r.uniform(20, 90), r.uniform(50, 130)) for _ in range(14)]
    noise = r.uniform(0, 1, (36, 110))
    fr = []
    for k in range(28):
        f, t = Frame(110, 36), k / FPS
        dust(f, puffs, t, 55.0, 31.0, noise, 0.6, 0.38)
        for sx, vx, vy in bits:
            y = vy * t - 380 * t * t
            if y > 0: f.put((np.abs(f.x - 55 - sx * (10 + vx * t)) < 1.0) & (np.abs(f.y - 31 + y) < 1.0), D2)
        f.put(f.y > 32, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "heavy_step", fr, FPS, (55, 31))


def slab(f, x, y, r, a, k):
    """A broken paving stone: ink edge, two tones, a lit top."""
    n = 5
    pts = [(x + r * (0.75 + 0.35 * ((i * 37 + k * 13) % 10) / 10) * math.cos(a + 2 * math.pi * i / n), y + 0.8 * r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]
    def inside(grow):
        m = np.ones(f.x.shape, bool)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            L = math.hypot(x1 - x0, y1 - y0)
            m &= ((f.x - x0) * (y1 - y0) - (f.y - y0) * (x1 - x0)) / L <= grow
        return m
    f.put(inside(1.0), INK)
    m = inside(0.0)
    f.put(m, S0); f.put(m & (f.y - y < 0.25 * r), S1); f.put(m & (f.y - y + 0.4 * (f.x - x) < -0.35 * r), S2)


def cleave_burst():
    r = np.random.default_rng(21)
    cx, gy = 90.0, 96.0
    puffs = [(sg, r.uniform(6, 66), r.uniform(3.5, 9.5), r.uniform(0.02, 0.16), r.uniform(5, 26)) for sg in (-1, 1) for _ in range(18)]
    stones = [(r.uniform(-150, -30), r.uniform(150, 330), r.uniform(2.4, 6.0), r.uniform(0, 6), r.uniform(-11, 11)) for _ in range(13)]
    embers = [(r.uniform(-165, -15), r.uniform(120, 380), r.uniform(0.2, 0.6)) for _ in range(34)]
    noise = r.uniform(0, 1, (106, 190))
    xs = [0, 9, 17, 27, 35, 46, 56]
    crack = [(x, r.uniform(-2.2, 2.2) if i else 0.0) for i, x in enumerate(xs)]
    fr = []
    for k in range(57):
        f, t = Frame(190, 106), (k + 1) / FPS
        run = min(1.0, t / 0.07); die = max(0.0, 1 - max(0.0, t - 0.3) / 0.6)
        for sg, ln in ((-1, 1.0), (1, 0.6)):            # the split floor, both ways along the cut
            for (x0, y0), (x1, y1) in zip(crack, crack[1:]):
                a, b = x0 * ln, x1 * ln
                if a > 56 * ln * run: break
                w = 5.0 * (1 - x0 / 66)
                f.line(cx + sg * a, gy + y0 * 0.6, cx + sg * b, gy + y1 * 0.6, w + 1.4, w * 0.8 + 1.2, INK)
                if die > 0.05: f.line(cx + sg * a, gy + y0 * 0.6, cx + sg * b, gy + y1 * 0.6, w * die, w * 0.7 * die, EMBER if die > 0.5 else RED)
                if die > 0.7: f.line(cx + sg * a, gy + y0 * 0.6, cx + sg * b, gy + y1 * 0.6, w * 0.45, w * 0.3, HOT)
        if t < 0.2:                                       # fire spat out of the cut, short tongues
            g = min(1.0, t / 0.034) * (1 - t / 0.2)
            for i, ang in enumerate((-158, -132, -112, -90, -68, -44, -20)):
                L, q = (50 if i % 2 else 34) * g, math.radians(ang)
                for col, w, m in ((RED, 8.0, 1.0), (EMBER, 5.4, 0.86), (GOLD, 3.2, 0.68), (HOT, 1.6, 0.5)):
                    f.line(cx, gy, cx + L * m * math.cos(q), gy + L * m * math.sin(q), w * g + 0.4, 0.3, col)
        dust(f, puffs, t, cx, gy, noise, 0.68, 0.72)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a)
            x, y = cx + v * t * math.cos(q) * 0.8, gy + v * t * math.sin(q) + 520 * t * t
            if y > gy: continue
            slab(f, x, y, z, a0 + w * t, i)
        for a, v, life in embers:
            if t > life: continue
            q = math.radians(a)
            x, y = cx + v * t * (1 - 0.6 * t) * math.cos(q), gy + v * t * (1 - 0.6 * t) * math.sin(q) + 240 * t * t
            if y < gy: f.put((np.abs(f.x - x) < 1.1 - 0.5 * t / life) & (np.abs(f.y - y) < 1.1 - 0.5 * t / life), HOT if t < 0.08 else GOLD if t < 0.55 * life else EMBER)
        f.put(f.y > gy + 5, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "cleave_burst", fr, FPS, (cx, gy))


if __name__ == "__main__":
    drag_sparks(); heavy_step()          # cleave_burst: molten.py since Task 20.182
