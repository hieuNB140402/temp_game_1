"""Tamp the Earth in earth and stone (Task 20.183): ram_fall_1 / _2 (what each fist drags down with it), ram_1_back / _front (the near half of a grave is driven into the floor and earth is squeezed out of its edges),
ram_2_back / _front (the whole grave, and every paving stone round it hops and claps down), ram_hit (driven into him).   python -I ram.py <rig.json> <vfx dir> [names]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import earth as e  # noqa: E402
import gl_attacks as ga  # noqa: E402
import lay  # noqa: E402
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

HIT_1, HIT_2, FALL = 1.42, ga.LEAD_2, 0.14


def fall(o, r) -> None:
    for i, (clip, name, hit, n) in enumerate((("atk_tamp_1", "fist_near", HIT_1, 80), ("atk_tamp_2", "fist_far", HIT_2, 130)), 1):
        q = np.random.default_rng(30 + i); cx, cy = 105, 138; path = lambda t, c=clip, m=name: r.point(c, m, t); g = lay.shed(q, path, hit - FALL, hit + 0.03, n); D = lay.trail(q, path, hit - FALL, hit + 0.02, 11 + 3 * i, (3, 5 + i))
        s = e.film(32, 160, 150, (cx, cy), g.step, lambda s, k, t: (e.puffs(s, k, cx, cy, t, D, thin=0.22), g.draw(s, k, cx, cy, t))); st.save(o, f"ram_fall_{i}", s, (cx, cy))


def jets(q, n, x0, x1, vy, end, t0=0.0):
    """Earth squeezed out along the edges of what has been pressed down: a low wall of it, highest at the ends."""
    g = e.Grains(q, n, (x0, x1), (-11, 12), (-30, 30), vy, t0=(t0, t0 + 0.05), end=end, big=0.36, moss=0.07); mid = (x0 + x1) / 2; u = (g.p[:, 0] - mid) / (x1 - x0) * 2; side = q.random(n) < 0.5; g.p[side, 0] = np.where(u[side] < 0, x0, x1) + q.normal(0, 2, side.sum()); g.v[side, 0] = np.where(u[side] < 0, -1, 1) * q.uniform(30, 130, side.sum()); g.v[~side, 0] = u[~side] * 60; return g


def ground(o, r) -> None:
    for b in (1, 2):
        n = 48 if b == 1 else 84; cx, cy = 125, 84; x0, x1 = (-2, 31) if b == 1 else (-29, 32); end = 9.0 if b == 1 else 1.05
        for side in ("back", "front"):
            q = np.random.default_rng(40 + b); back = side == "back"; g = jets(q, 150 if b == 1 else 300, x0, x1, (40, 150) if b == 1 else (60, 215), (0.4, 0.75) if b == 1 else (0.55, 1.0)); D = lay.low(q, 9 if b == 1 else 15, x0 - 2, x1 + 2, 26 if b == 1 else 52, r=(3.5, 6.5) if b == 1 else (4, 8), y=-4 if back else 1)
            T = []                                                     # the paving round it: (stone, x, z, born, speed up)
            if b == 2:
                for x in range(-62, 70, 13):
                    for z in (-17, 17) if -34 < x < 36 else (-8, 8): j = q.uniform(-2, 2); far = abs(x - 2) / 62; T.append((e.Solid(q, (5.8, 1.5, 4.6), 2, q.random() < 0.2), x + j, z, 0.01 + 0.07 * far, q.uniform(75, 185) * (1.1 - 0.6 * far), e.rot((q.uniform(-1, 1), 0, 1), 1), q.uniform(-1.5, 1.5)))
            F = e.Fall(q, [(0, (x, -2, z), (vx, -v, 0), h) for x, z, vx, v, h in (((30, 4, 70, 110, (2.0, 1.6, 1.6)), (-3, -6, -60, 120, (1.7, 1.4, 1.4)), (14, 9, 20, 90, (1.5, 1.2, 1.2))) if b == 1 else ((-28, 5, -100, 150, (3.0, 2.2, 2.2)), (33, -4, 95, 165, (2.6, 2.0, 2.0)), (26, 9, 60, 120, (1.9, 1.5, 1.5)), (-20, -9, -40, 185, (2.2, 1.7, 1.7)), (-34, -2, -130, 90, (1.5, 1.2, 1.2))))], 0.6 if b == 1 else 0.9)
            C = [[(x0 - 2, 0), (x0 - 11, 2), (x0 - 19, 0)], [(x1 + 1, 4), (x1 + 9, 7), (x1 + 18, 6)]]

            def draw(s, k, t):
                shut = 1 - np.clip((t - end) / 0.2, 0, 1); d = min(1.0, t / 0.05)
                if back:
                    if b == 2: e.pit(s, k, cx, cy, -2, 31, -9, 10, (3.6 + 3.4 * d) * shut); e.pit(s, k, cx, cy, x0, x1, -9, 10, 7.0 * d * shut)
                    else: e.pit(s, k, cx, cy, x0, x1, -9, 10, 3.6 * d)
                    if t < end:
                        for c in C: st.crack(s, k, [(cx + x, cy + y) for x, y in c], d, 0.0)
                for S, x, z, t0, v, R, w in T:
                    a = t - t0; air = 2 * v / e.G; keep = 1 - max(0.0, a - air - 0.05) / 0.16
                    if a < 0 or keep <= 0 or (z < 0) != back: continue
                    y = -max(0.0, v * a - e.G / 2 * a * a); u = min(1.0, a / air); S.draw(s, k, cx, cy, (x, y - 1.2, z), e.rot((w, 0, 1), w * 0.35 * np.sin(np.pi * u)), keep)
                e.puffs(s, k, cx, cy, t, D); F.draw(s, k, cx, cy, t, not back); g.draw(s, k, cx, cy, t, not back)
                if not back:                                           # the rim the earth leaves
                    up = min(1.0, max(0.0, t - 0.05) / 0.12) * shut; h = 3.4 if b == 1 else 5.4
                    for a_, b_, sd in ((x0 - 9, x0 + 7, 11), (x1 - 7, x1 + 9, 60)): e.heap(s, k, cx, cy + 3, a_, b_, h * up, sd, (1 - shut) * 8)
            s = e.film(n, 250, 110, (cx, cy), lambda t, dt: (g.step(t, dt), F.step(t, dt)), draw); st.save(o, f"ram_{b}_{side}", s, (cx, cy))


def struck(o, r) -> None:
    """One fist driven into him from the right: what breaks goes out past him to the left, low and thick."""
    q = np.random.default_rng(5); cx, cy = 88, 42; f = 38 / e.CS; F = e.Fall(q, [(0, (x, -f + y, 3), (vx, -v, 0), h) for x, y, vx, v, h in ((-8, -2, -190, 70, (2.6, 2.0, 1.9)), (-6, -6, -140, 130, (1.9, 1.6, 1.5)), (-9, 4, -230, 10, (1.6, 1.3, 1.3)), (5, -5, 60, 120, (1.4, 1.2, 1.2)))], 0.42); n = 90
    g = e.Grains(q, n, (-11, -2), (0, 6), (-300, -40), (-60, 130), end=(0.2, 0.46), big=0.42, moss=0.12); g.p[:, 1] = -f + q.uniform(-7, 6, n); D = [(0.0, -4 - i * 2, q.uniform(-5, 5), -26 - 9 * i, q.uniform(0, 10), q.uniform(4, 6.5), q.uniform(0.16, 0.3)) for i in range(5)]
    s = e.film(32, 150, 98, (cx, cy), lambda t, dt: (g.step(t, dt), F.step(t, dt)), lambda s, k, t: (e.puffs(s, k, cx, cy, t, D), F.draw(s, k, cx, cy + 38, t), g.draw(s, k, cx, cy + 38, t))); st.save(o, "ram_hit", s, (cx, cy))


ALL = {"fall": fall, "ground": ground, "hit": struck}
if __name__ == "__main__":
    R = RigPath(sys.argv[1])
    for n_ in sys.argv[3:] or ALL: ALL[n_](Path(sys.argv[2]), R)
