"""What Vaelor does to the stones, 60 fps, one cell = 4 rig px: python -I ground.py <out dir>
  lava_drag  the greatsword's point drawn over the floor as he walks: a cut that glows and cools behind it, drops of lava (0.4 s loop; pivot = the point)
  iron_step  an armoured foot slammed down: ash rolling both ways, grit and a few embers (0.5 s; pivot on the ground)
  lava_rip   the blade tears out of the floor under the hero: slabs thrown up, the split runs along the stones and spits lava upward (1.0 s; pivot = the split)
  lava_pierce  the thrust: a spear of lava driven through the hero to the left, a violet shock ring round it (0.5 s; pivot = the hero's chest)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
WHITE, HOT, GOLD, EMBER, LAVA, BLOOD = (255, 246, 220), (255, 222, 150), (255, 176, 72), (246, 106, 40), (200, 42, 26), (104, 16, 22)
ASH = ((58, 50, 58), (98, 88, 92), (142, 128, 126))
S0, S1, S2 = (44, 40, 52), (80, 76, 90), (138, 130, 142)


def roll(f, puffs, t, cx, gy, noise, dur):
    for col, grow, up in zip(ASH, (0.0, -1.5, -3.6), (0.0, 1.2, 2.2)):
        for sg, d, R, t0, rise in puffs:
            u = (t - t0) / dur
            if u <= 0 or u >= 1: continue
            rad = R * (0.4 + 0.6 * min(1.0, u * 4)) + grow
            if rad < 0.6: continue
            x, y = cx + sg * (5 + d * (1 - (1 - u) ** 2.4)), gy - rad * 0.4 - rise * u - up
            f.put(((f.x - x) ** 2 + ((f.y - y) / 0.64) ** 2 <= rad * rad) & (noise > u * 1.25 - 0.3), col)


def lava_drag():
    r = np.random.default_rng(3)
    N = 24
    sp = [(r.integers(0, N), r.uniform(10, 74), r.uniform(70, 250), r.uniform(0.1, 0.32)) for _ in range(34)]
    wob = [0.7 * math.sin(i * 1.9) + 0.6 * math.sin(i * 0.7) for i in range(40)]
    fr = []
    for k in range(N):
        f = Frame(112, 46); cx, gy = 10.0, 40.0
        for w, col, L in ((3.4, INK, 92), (2.4, BLOOD, 88), (1.9, LAVA, 66), (1.4, EMBER, 44), (1.0, GOLD, 25), (0.8, WHITE, 11)):
            L += 3 * math.sin(2 * math.pi * k / N + w)
            for i in range(int(L / 4)):
                j = i + (0 if col in (INK, BLOOD) else 0)
                f.line(cx + i * 4, gy + wob[j], cx + i * 4 + 4.4, gy + wob[j + 1], w * (1 - 0.6 * i * 4 / L), w * (1 - 0.6 * (i + 1) * 4 / L), col)
        for k0, a, v, life in sp:
            t = ((k - k0) % N) / FPS + 0.004
            if t > life: continue
            q = math.radians(a)
            p = lambda tt: (cx + v * tt * math.cos(q), gy - v * tt * math.sin(q) + 420 * tt * tt)
            (x1, y1), (x0, y0) = p(t), p(max(0.0, t - 0.028))
            u = t / life
            f.line(x1, y1, x0, y0, 1.8 * (1 - 0.4 * u), 0.7, WHITE if u < 0.2 else GOLD if u < 0.55 else EMBER)
        f.disc(cx, gy, 2.4 if k % 4 < 2 else 1.7, WHITE)
        f.put(f.y > gy + 3, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "lava_drag", fr, FPS, (10, 40), True)


def iron_step():
    r = np.random.default_rng(15)
    puffs = [(sg, r.uniform(4, 38), r.uniform(2.4, 6.0), r.uniform(0, 0.07), r.uniform(2, 10)) for sg in (-1, 1) for _ in range(11)]
    bits = [(r.uniform(-1, 1), r.uniform(20, 95), r.uniform(60, 145), i % 3) for i in range(17)]
    noise = r.uniform(0, 1, (40, 120))
    fr = []
    for k in range(30):
        f, t = Frame(120, 40), k / FPS
        roll(f, puffs, t, 60.0, 35.0, noise, 0.42)
        for sx, vx, vy, c in bits:
            y = vy * t - 380 * t * t
            if y > 0: f.put((np.abs(f.x - 60 - sx * (10 + vx * t)) < 1.0) & (np.abs(f.y - 35 + y) < 1.0), (ASH[2], S2, EMBER)[c])
        f.put(f.y > 36, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "iron_step", fr, FPS, (60, 35))


def slab(f, x, y, r, a, k, hot):
    n = 5
    pts = [(x + r * (0.75 + 0.35 * ((i * 37 + k * 13) % 10) / 10) * math.cos(a + 2 * math.pi * i / n), y + 0.8 * r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]

    def inside(grow):
        m = np.ones(f.x.shape, bool)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            m &= ((f.x - x0) * (y1 - y0) - (f.y - y0) * (x1 - x0)) / math.hypot(x1 - x0, y1 - y0) <= grow
        return m
    f.put(inside(1.0), INK)
    m = inside(0.0)
    f.put(m, S0); f.put(m & (f.y - y < 0.25 * r), S1); f.put(m & (f.y - y + 0.4 * (f.x - x) < -0.35 * r), S2)
    f.put(m & (f.y - y > 0.45 * r), hot)       # the broken underside still glows


def lava_rip():
    r = np.random.default_rng(27)
    W, H, cx, gy = 190, 136, 95.0, 124.0
    puffs = [(sg, r.uniform(6, 66), r.uniform(3.5, 9.0), r.uniform(0.03, 0.18), r.uniform(5, 24)) for sg in (-1, 1) for _ in range(17)]
    stones = [(r.uniform(-140, -40), r.uniform(170, 390), r.uniform(2.6, 6.4), r.uniform(0, 6), r.uniform(-11, 11)) for _ in range(14)]
    drops = [(r.uniform(-128, -52), r.uniform(190, 470), r.uniform(1.0, 2.5), r.uniform(0.3, 0.75), r.uniform(0, 0.07)) for _ in range(46)]
    noise = r.uniform(0, 1, (H, W))
    xs = [-64, -53, -42, -30, -19, -8, 4, 15, 27, 38, 50, 60]
    crack = [(x, r.uniform(-2.0, 2.0)) for x in xs]
    jets = [(x, r.uniform(0.6, 1.0) * (1 - abs(x) / 90), r.uniform(0, 0.05)) for x in (-44, -27, -12, 0, 12, 26, 41)]
    fr = []
    for k in range(60):
        f, t = Frame(W, H), (k + 1) / FPS
        run, cool = min(1.0, t / 0.05), t / 1.0
        for (x0, y0), (x1, y1) in zip(crack, crack[1:]):    # the split runs from him (right) to the left
            if x1 < 62 - 128 * run: continue
            w = 5.6 * (1 - abs(x0) / 84)
            for col, m, till in ((INK, 1.45, 1.0), (BLOOD, 1.0, 0.95), (LAVA, 0.8, 0.82), (EMBER, 0.6, 0.62), (GOLD, 0.42, 0.42), (WHITE, 0.25, 0.22)):
                if cool < till: f.line(cx + x0, gy + y0, cx + x1, gy + y1, w * m, w * m, col)
        for i, (x, g, t0) in enumerate(jets):             # tongues of lava standing up out of it
            u = (t - t0) / 0.34
            if u <= 0 or u >= 1: continue
            h = 92 * g * math.sin(math.pi * min(1.0, u ** 0.55)) 
            for col, w, m in ((BLOOD, 10.0, 1.0), (LAVA, 8.2, 0.92), (EMBER, 6.0, 0.78), (GOLD, 3.8, 0.6), (WHITE, 1.8, 0.4)):
                n = 6
                for q in range(n):
                    a, b = q / n, (q + 1) / n
                    X = lambda v: cx + x * (1 + 0.25 * v) + 2.2 * math.sin(v * 6 + i + t * 30) * v
                    f.line(X(a * m), gy - h * m * a, X(b * m), gy - h * m * b, w * (1 - 0.35 * u) * (1 - a) ** 0.7 + 0.3, w * (1 - 0.35 * u) * (1 - b) ** 0.7 + 0.3, col)
        roll(f, puffs, t, cx, gy, noise, 0.78)
        for i, (a, v, z, a0, w) in enumerate(stones):
            q = math.radians(a)
            x, y = cx + v * t * math.cos(q) * 0.9, gy + v * t * math.sin(q) + 540 * t * t
            if y < gy: slab(f, x, y, z, a0 + w * t, i, GOLD if t < 0.16 else EMBER if t < 0.34 else LAVA)
        for a, v, z, life, t0 in drops:
            tt = t - t0
            if tt <= 0 or tt > life: continue
            q = math.radians(a)
            p = lambda s: (cx + v * s * (1 - 0.5 * s) * math.cos(q) * 1.3, gy + v * s * (1 - 0.5 * s) * math.sin(q) + 330 * s * s)
            (x1, y1), (x0, y0) = p(tt), p(max(0.0, tt - 0.03))
            if y1 < gy: f.line(x1, y1, x0, y0, z * (1 - 0.5 * tt / life) + 0.5, 0.5, WHITE if tt < 0.06 else GOLD if tt < life * 0.45 else EMBER)
        f.put(f.y > gy + 5, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "lava_rip", fr, FPS, (cx, gy))


def lava_pierce():
    r = np.random.default_rng(8)
    W, H, cx, cy = 176, 84, 104.0, 42.0
    drops = [(r.uniform(150, 210), r.uniform(120, 430), r.uniform(1.0, 2.4), r.uniform(0.14, 0.42)) for _ in range(30)]
    noise = np.repeat(r.uniform(0, 1, (H, W // 4)), 4, 1)
    fr = []
    for k in range(30):
        f, t = Frame(W, H), (k + 1) / FPS
        out, fade = 1 - (1 - min(1.0, t / 0.05)) ** 2, max(0.0, (t - 0.07) / 0.3)
        u = t / 0.3                                          # the ring opens where the point goes in
        if u < 1:
            R = 6 + 27 * (1 - (1 - u) ** 2.2)
            e = np.sqrt(((f.x - cx + 16 * u) / 0.36) ** 2 + (f.y - cy) ** 2)
            for col, w in (((44, 14, 70), 3.4), ((122, 44, 182), 2.2), ((206, 128, 246), 1.0)):
                f.put((np.abs(e - R) < w * (1 - u) + 0.35) & (noise > u * 0.9 - 0.25), col)
        x0, x1 = cx + 34 - 58 * fade, cx - 96 * out          # the spear: thick at the blade, a needle at the far end
        if x0 - x1 > 6 and fade < 1:
            v = np.clip((f.x - x1) / (x0 - x1), 0, 1)
            half = 9.5 * (1 - 0.75 * fade) * v ** 0.62 * np.clip((1 - v) * 7, 0, 1) ** 0.5
            wave = 0.9 * np.sin(f.x * 0.32 + t * 60)
            for col, m in ((BLOOD, 1.0), (LAVA, 0.8), (EMBER, 0.58), (GOLD, 0.36), (WHITE, 0.17)):
                f.put((np.abs(f.y - cy + wave * fade) < half * m) & (f.x > x1) & (f.x < x0) & (noise > fade * 1.1 - 0.2), col)
        for a, v, z, life in drops:
            if t > life: continue
            q = math.radians(a)
            p = lambda s: (cx + v * s * (1 - 0.6 * s) * math.cos(q), cy + v * s * (1 - 0.6 * s) * math.sin(q) + 160 * s * s)
            (a1, b1), (a0, b0) = p(t), p(max(0.0, t - 0.03))
            f.line(a1, b1, a0, b0, z * (1 - 0.5 * t / life) + 0.4, 0.5, WHITE if t < 0.06 else GOLD if t < life * 0.5 else EMBER)
        fr.append(f)
    save(OUT, "lava_pierce", fr, FPS, (cx, cy))


if __name__ == "__main__":
    iron_step()                           # lava_drag: pull.py since Task 20.182; lava_rip and lava_pierce are gone
