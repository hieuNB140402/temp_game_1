"""The lunge's own effects, 60 fps, one cell = 4 rig px: python -I lunge.py <out dir>
  lunge_pierce  the levelled cleaver driven through: a long ragged streak running the way of its point, hot at the head, rust and blood behind, the air split above and
                below, a burst of steel splinters where it goes in (0.42 s; pivot = the point's place at the blow; the blow is 0.07 s in)
  rush_wake     the floor he tears over: dust thrown back off the clawed feet along his way (0.5 s; pivot = where he lands, on the ground)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
from ground import D2, dust  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0
RAMP = (((84, 18, 24), 9.0), ((176, 40, 36), 7.0), ((242, 118, 52), 4.6), ((255, 244, 214), 2.2))


def streak(f, x0, x1, cy, w, col, seed, k):
    """A needle pointing left from x1 (thin) to x0 (the point), its rear torn into strands."""
    u = np.clip((f.x - x0) / max(1.0, x1 - x0), 0, 1)
    hw = w / 2 * np.where(u < 0.12, (u / 0.12) ** 0.6, (1 - (u - 0.12) / 0.88) ** 0.7)
    rag = np.sin(f.y * 2.1 + seed) * 7 + np.sin(f.y * 4.7 + seed * 2) * 5
    f.put((f.x >= x0) & (f.x <= x1 - 9 + rag) & (np.abs(f.y - cy) <= hw), col)


def lunge_pierce():
    r = np.random.default_rng(31)
    cx, cy = 34.0, 30.5
    shards = [(r.uniform(140, 220), r.uniform(90, 250), r.uniform(3, 9)) for _ in range(16)] + [(r.uniform(-70, 70), r.uniform(50, 140), r.uniform(2, 5)) for _ in range(8)]
    fr = []
    for k in range(26):
        f, t = Frame(150, 61), (k - 4) / FPS
        go = min(1.0, (k + 1) / 5.0)
        front = cx + 84 * (1 - go) ** 1.3 - 14 * go
        back = cx + 104 - 112 * max(0.0, (k - 5) / 13.0) ** 1.3
        g = max(0.0, 1 - max(0, k - 5) / 13.0)
        if g > 0 and back > front + 4:
            for i, (col, w) in enumerate(RAMP):
                if i == 3 and k > 9: continue
                streak(f, front + i * 1.5, back - i * (8 + 1.5 * k), cy, w * (0.35 + 0.65 * g), col, 1.3, k)
            for dy, a, b, w in ((-8, 12, -20, 1.6), (8, 4, -34, 1.6), (-12, 30, -46, 1.2)):
                if k >= 2 and back + b > front + a + 4: streak(f, front + a, back + b, cy + dy * (1 + 0.025 * k), w * g + 0.8, RAMP[1][0], dy, k)
        if 0 <= t < 0.12:
            z = [12, 17, 13, 10, 7, 5, 3][min(6, int(t * FPS + 0.5))]
            f.cross(cx, cy, z, RAMP[2][0]); f.cross(cx, cy, z * 0.62, RAMP[3][0])
        for a, v, L in shards:
            if t < 0 or t > 0.32 or (t > 0.22 and k % 2): continue
            d, q = 6 + v * t * (1 - 1.1 * t), math.radians(a)
            x, y, l2 = cx + d * math.cos(q), cy + d * math.sin(q) + 60 * t * t, L * (1 - t / 0.36)
            f.line(x, y, x - l2 * math.cos(q), y - l2 * math.sin(q), 1.7, 0.8, RAMP[3][0] if t < 0.06 else RAMP[2][0] if L > 5 else RAMP[1][0])
        fr.append(f)
    save(OUT, "lunge_pierce", fr, FPS, (cx, cy))


def rush_wake():
    r = np.random.default_rng(14)
    gx, gy = 30.0, 33.0
    puffs = []
    for i in range(26):
        d = r.uniform(0, 100)
        puffs.append((1, d - 5, r.uniform(2.4, 6.0) * (0.7 + 0.3 * d / 100), 0.1 * (1 - d / 100) + r.uniform(0, 0.05), r.uniform(3, 11)))
    bits = [(r.uniform(0, 90), r.uniform(20, 90), r.uniform(60, 150)) for _ in range(18)]
    noise = r.uniform(0, 1, (38, 150))
    fr = []
    for k in range(32):
        f, t = Frame(150, 38), k / FPS
        dust(f, puffs, t, gx, gy, noise, 0.6, 0.4)
        for d, vx, vy in bits:
            tt = t - 0.1 * (1 - d / 90)
            y = vy * tt - 400 * tt * tt
            if tt > 0 and y > 0: f.put((np.abs(f.x - gx - d - vx * tt) < 1.0) & (np.abs(f.y - gy + y) < 1.0), D2)
        f.put(f.y > gy + 1, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "rush_wake", fr, FPS, (gx, gy))


if __name__ == "__main__":
    rush_wake()                           # lunge_pierce: molten.py since Task 20.182
