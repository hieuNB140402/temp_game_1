"""The stomp, 60 fps, one cell = 4 rig px: python -I quake.py <out dir>
  stomp_quake  the paving buckles under his foot: a flat shock ring races out over the floor, cracks run after it with a red glow, slabs jump, dust rolls away
               (0.95 s; pivot = the foot, on the ground)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import INK, Frame, save  # noqa: E402
from ground import D2, DARKRED, EMBER, GOLD, HOT, RED, dust, slab  # noqa: E402

OUT = Path(sys.argv[1])
FPS = 60.0


def stomp_quake():
    r = np.random.default_rng(44)
    W, H, cx, gy = 210, 96, 105.0, 78.0
    F = 0.17                                                      # how flat the floor lies
    cracks = []
    for a in (8, 40, 78, 112, 150, 184, 215, 262, 300, 338):
        x, y, pts, q = 0.0, 0.0, [(0.0, 0.0)], math.radians(a + r.uniform(-6, 6))
        for _ in range(int(r.integers(4, 7))):
            q += r.uniform(-0.5, 0.5)
            L = r.uniform(8, 15)
            x, y = x + L * math.cos(q), y + L * math.sin(q)
            pts.append((x, y))
        cracks.append(pts)
    slabs = [(sg * r.uniform(6, 62), r.uniform(70, 165), sg * r.uniform(5, 60), r.uniform(2.4, 6.0), r.uniform(-9, 9), i) for i, sg in enumerate([-1, 1] * 9)]
    puffs = [(sg, r.uniform(20, 84), r.uniform(3.0, 8.0), r.uniform(0.02, 0.16), r.uniform(4, 16)) for sg in (-1, 1) for _ in range(15)]
    emb = [(r.uniform(-50, 50), r.uniform(-30, 30), r.uniform(60, 190), r.uniform(0.25, 0.6)) for _ in range(30)]
    noise = r.uniform(0, 1, (H, W))
    fr = []
    for k in range(57):
        f, t = Frame(W, H), k / FPS
        dx, dy = f.x - cx, (f.y - gy) / F
        dist = np.hypot(dx, dy)
        grow = min(1.0, t / 0.1)
        cool = t / 0.75
        for pts in cracks:                                        # the cracks, glowing and cooling
            n = grow * (len(pts) - 1)
            for i in range(len(pts) - 1):
                if i >= n or cool > 1: break
                u = min(1.0, n - i)
                (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                w = (3.0 - 0.35 * i) * (1.0 if cool < 0.6 else 1 - (cool - 0.6) / 0.4 * 0.7)
                a = (cx + x0, gy + y0 * F, cx + x1, gy + y1 * F)
                f.line(*a, w + 1.6, w + 1.2, INK)
                f.line(*a, w, w * 0.8, HOT if cool < 0.12 else GOLD if cool < 0.25 else EMBER if cool < 0.45 else RED if cool < 0.7 else DARKRED)
        for t0, R1, col, th in ((0.0, 98, D2, 10), (0.0, 98, HOT, 5), (0.05, 70, EMBER, 6)):   # the rings
            u = (t - t0) / 0.26
            if 0 <= u < 1:
                R = R1 * (1 - (1 - u) ** 2.2)
                f.put((np.abs(dist - R) < th * (1 - u)) & (noise > 0.75 * u), col)
        if t < 0.07: f.disc(cx, gy - 1, 17 - 150 * t, HOT, 0.42)
        dust(f, puffs, t, cx, gy + 2, noise, 0.62, 0.62)
        for x0, vy, vx, R, spin, i in slabs:
            y = vy * t - 330 * t * t
            if y > -3 and t < 0.85: slab(f, cx + x0 + vx * t, gy - max(0.0, y) - R * 0.5, R * (1 if t < 0.65 else 1 - (t - 0.65) / 0.25), spin * t, i)
        for x0, vx, vy, life in emb:
            if t > life: continue
            y = vy * t - 260 * t * t
            f.put((np.abs(f.x - cx - x0 - vx * t) < 1.0) & (np.abs(f.y - gy + y) < 1.0), HOT if t < 0.1 else GOLD if t < 0.5 * life else EMBER)
        f.put(f.y > gy + 17, (0, 0, 0), 0)
        fr.append(f)
    save(OUT, "stomp_quake", fr, FPS, (cx, gy))


if __name__ == "__main__":
    if "--old" not in sys.argv: sys.exit("replaced by molten.py (Task 20.182); --old draws the old sheets anyway")
    stomp_quake()
