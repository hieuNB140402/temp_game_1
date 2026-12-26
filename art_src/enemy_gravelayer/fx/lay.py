"""Lay to Rest in earth and stone (Task 20.183): lay_push and lay_land (it leaps and comes down; Tamp the Earth uses them too), lay_fall (what its fists drag down with them), lay_back / lay_front (a grave opens
under the hero: the paving sinks, slabs tip up round it, hang, and fall flat; earth slides in over his feet), lay_hit (its fists on him).   python -I lay.py <rig.json> <vfx dir> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import earth as e  # noqa: E402
import stone as st  # noqa: E402
from rigpath import RigPath  # noqa: E402

HIT, FALL = 1.6, 0.16


def low(q, n, x0, x1, push, t0=0.0, r=(3.5, 7.0), life=(0.4, 0.75), y=0.0, up=(2, 9)) -> list:
    """Dust pressed out flat along the floor from x0..x1."""
    return [(t0 + q.uniform(0, 0.05), (x0 + x1) / 2 + u * (x1 - x0) / 2, y - q.uniform(0, 2), u * push * q.uniform(0.7, 1.2), q.uniform(*up), q.uniform(*r), q.uniform(*life)) for u in np.linspace(-1, 1, n) + q.uniform(-0.06, 0.06, n)]


def push(o, r) -> None:
    """It shoves itself off: earth kicked back from under both feet."""
    q = np.random.default_rng(3); cx, cy = 80, 56; g = e.Grains(q, 90, (-20, 20), (-6, 8), (-60, 130), (30, 170), t0=(0, 0.05), end=(0.35, 0.6)); D = low(q, 13, -24, 24, 26)
    s = e.film(42, 170, 66, (cx, cy), g.step, lambda s, k, t: (e.puffs(s, k, cx, cy, t, D), g.draw(s, k, cx, cy, t))); st.save(o, "lay_push", s, (cx, cy))


def land(o, r) -> None:
    """It comes down: the paving gives under both feet, crumbs hop, the dust runs out to the sides."""
    q = np.random.default_rng(7); cx, cy = 115, 60; g = e.Grains(q, 150, (-24, 24), (-8, 10), (-150, 150), (40, 210), t0=(0, 0.03), end=(0.45, 0.8), moss=0.1); D = low(q, 19, -26, 26, 48, r=(4, 8)); B = [(0, (x, -1, z), (x * 4, -q.uniform(110, 190), 0), q.uniform(1.0, 2.3, 3)) for x, z in ((-22, 4), (-14, -4), (15, 5), (24, -2), (20, 7), (-27, 0))]; F = e.Fall(q, B, 0.6)
    C = [[(-12, 0), (-20, 2), (-29, 1), (-36, 3)], [(-10, 1), (-8, 5), (-14, 8)], [(12, 1), (21, 3), (31, 2)], [(13, 1), (17, 6), (26, 8)]]

    def draw(s, k, t):
        for i, c in enumerate(C):
            if t < 0.6 + i * 0.04: st.crack(s, k, [(cx + x, cy + y) for x, y in c], min(1.0, t / 0.05), 0.0)
        e.puffs(s, k, cx, cy, t, D); F.draw(s, k, cx, cy, t); g.draw(s, k, cx, cy, t)
    s = e.film(54, 230, 76, (cx, cy), lambda t, dt: (g.step(t, dt), F.step(t, dt)), draw); st.save(o, "lay_land", s, (cx, cy))


def shed(q, path, t0, t1, n, pull=0.35, spread=3.0, size=0.22, end=(0.3, 0.5)):
    """Earth and moss that a fist sheds along its way: it keeps part of the fist's speed and falls after it."""
    T = np.sort(t0 + (t1 - t0) * q.random(n) ** 0.55); g = e.Grains(q, n, (0, 1), (0, 1), (0, 1), (0, 1), end=(9, 10), big=size, moss=0.16)
    for i, t in enumerate(T):
        (x, y), (x2, y2) = path(t), path(t - 0.02); vx, vy = (x - x2) / 0.02, (y - y2) / 0.02; g.p[i] = (x + q.normal(0, spread), y / e.CS + q.normal(0, spread), 0); g.v[i] = (vx * pull * q.uniform(0.5, 1.9) + q.normal(0, 18), vy * pull * q.uniform(0.6, 2.0) + q.normal(0, 18), 0); g.t[i] = t - t0; g.end[i] = t - t0 + q.uniform(*end)
    return g


def trail(q, path, t0, t1, n, r=(3.0, 5.5), life=(0.12, 0.26)) -> list:
    """Thin dust left hanging on the way, pulled after it."""
    L = []
    for t in t0 + (t1 - t0) * np.linspace(0, 1, n) ** 0.7: (x, y), (x2, y2) = path(t), path(t - 0.02); L.append((t - t0, x2 + q.normal(0, 1.5), y2 + q.normal(0, 1.5), (x - x2) * 2.6, -(y - y2) * 2.6, q.uniform(*r), q.uniform(*life)))
    return L


def fall(o, r) -> None:
    q = np.random.default_rng(11); cx, cy = 95, 138; P = [lambda t, n=n: r.point("atk_rest_1", n, t) for n in ("fist_near", "fist_far")]; G = [shed(q, p, HIT - FALL, HIT + 0.03, 95) for p in P]; D = [d for p in P for d in trail(q, p, HIT - FALL, HIT + 0.02, 12)]
    s = e.film(34, 150, 150, (cx, cy), lambda t, dt: [g.step(t, dt) for g in G], lambda s, k, t: (e.puffs(s, k, cx, cy, t, D, thin=0.22), [g.draw(s, k, cx, cy, t) for g in G])); st.save(o, "lay_fall", s, (cx, cy))


#        x, z of the hinge, half size, the way it tips (deg about z, about x), born
SLABS = [(-29, -7, (15, 2.2, 7), -62, 14, 0.0), (-11, -13, (10, 2.4, 17), -12, 74, 0.01), (9, -13, (9.5, 2.3, 14), 9, 76, 0.0), (29, -7, (13, 2.2, 7), 60, 16, 0.015), (-36, 9, (7, 1.8, 5), -44, -14, 0.02), (36, 10, (7, 1.8, 5), 42, -16, 0.03)]
DOWN = 0.60                     # they strike the floor again: with the row's second shake


def tip(t: float, b: float) -> float:
    a = t - b
    if a < 0: return 0.0
    if a < 0.09: return 1.12 * (1 - (1 - a / 0.09) ** 2)
    if a < 0.15: return 1.12 - 0.12 * (a - 0.09) / 0.06
    u = (a - 0.15) / (DOWN - 0.15); return 1 - u ** 5 if u < 1 else 0.0


def ground(o, r) -> None:
    n = 80; cx, cy = 115, 84
    for side in ("back", "front"):
        q = np.random.default_rng(21); back = side == "back"; S = [e.Solid(q, h, 3, i in (1, 4), st.RUNES[2] if i == 2 else None) for i, (_, _, h, *_) in enumerate(SLABS)]
        g = e.Grains(q, 230, (-34, 34), (-12, 14), (-95, 95), (60, 250), t0=(0, 0.04), end=(0.55, 0.95), moss=0.08); g2 = e.Grains(q, 90, (-44, 44), (-12, 12), (-60, 60), (10, 70), t0=(DOWN, DOWN + 0.03), end=(0.9, 1.2)); F = e.Fall(q, [(0, (x, -2, z), (x * 3.2, -v, 0), h) for x, z, v, h in ((-20, -6, 180, (3.2, 2.2, 2.4)), (17, -8, 195, (2.8, 2.4, 2.0)), (-26, 6, 160, (2.4, 1.8, 2.0)), (24, 8, 175, (3.0, 2.0, 2.2)), (3, -10, 205, (1.8, 1.6, 1.4)))], 0.95)
        D = low(q, 13, -30, 30, 44, r=(4, 8), up=(4, 14)) if not back else low(q, 9, -26, 26, 20, r=(5, 9), up=(8, 20), y=-3); D += low(q, 15, -46, 46, 22, DOWN, (3, 6), (0.35, 0.6), y=1 if not back else -4); E = [(q.uniform(0, 0.03), x, 0, x * 0.5, q.uniform(14, 30), q.uniform(4, 7), q.uniform(0.16, 0.3)) for x in np.linspace(-26, 26, 9)]

        def draw(s, k, t):
            shut = 1 - np.clip((t - 1.0) / 0.2, 0, 1)
            if back: e.pit(s, k, cx, cy, -27, 27, -9.5, 10.5, 5.5 * min(1.0, t / 0.05) * shut); e.puffs(s, k, cx, cy, t, E, e.SOIL[1:], 0.1)
            for S_, (x, z, h, az, ax, b) in sorted(zip(S, SLABS), key=lambda i: i[1][1]):
                if (z < 0) != back or t < b: continue
                u = tip(t, b); keep = 1 - max(0, t - 1.0) / 0.2; M = e.rot((0, 0, 1), math.radians(az * u)) @ e.rot((1, 0, 0), math.radians(ax * u)); p = M @ np.array((math.copysign(h[0], x) if abs(az) > 30 else 0, 0, -h[2] if abs(ax) > 40 else 0.0)); rise = h[0] * abs(math.sin(math.radians(az * u))) if abs(az) > 30 else h[2] * abs(math.sin(math.radians(ax * u)))
                if keep > 0: S_.draw(s, k, cx, cy, (x, -rise - h[1] * 0.6, z), M, keep, max(0.0, 0.9 - t / 0.5))
            F.draw(s, k, cx, cy, t, not back); e.puffs(s, k, cx, cy, t, D); g.draw(s, k, cx, cy, t, not back); g2.draw(s, k, cx, cy, t, not back)
            if not back: up = min(1.0, max(0.0, t - 0.04) / 0.12) * shut; e.heap(s, k, cx, cy + 2, -31, 24, 9.5 * up, 3, (1 - shut) * 9); e.heap(s, k, cx, cy + 3, 4, 40, 5.5 * up, 40, (1 - shut) * 9)
        s = e.film(n, 230, 110, (cx, cy), lambda t, dt: (g.step(t, dt), g2.step(t, dt), F.step(t, dt)), draw); st.save(o, "lay_" + side, s, (cx, cy))


def struck(o, r) -> None:
    """Two fists of stone on him: chips and earth squeezed out to both sides, a low cloud pressed down past him. Nothing shines."""
    q = np.random.default_rng(12); cx, cy = 75, 40; f = 38 / e.CS; B = [(0, (x, -f + y, 4), (vx, -vy, 0), h) for x, y, vx, vy, h in ((-9, -4, -150, 90, (2.6, 2.0, 2.0)), (8, -5, 120, 110, (2.2, 1.8, 1.8)), (-5, -8, -80, 160, (1.7, 1.4, 1.4)), (10, 2, 160, 30, (1.6, 1.3, 1.2)), (-12, 3, -190, 20, (1.5, 1.2, 1.2)))]; F = e.Fall(q, B, 0.42)
    a = q.uniform(-1, 1, 110); g = e.Grains(q, 110, (0, 1), (0, 6), (0, 1), (0, 1), end=(0.25, 0.5), big=0.4, moss=0.12); g.p[:, 0] = a * 11; g.p[:, 1] = -f + q.uniform(-7, 5, 110); g.v[:, 0] = np.sign(a) * q.uniform(60, 260, 110); g.v[:, 1] = q.uniform(-130, 60, 110)
    D = [(0.0, u * 9, q.uniform(-4, 4), u * 34, -q.uniform(2, 12), q.uniform(4.5, 7), q.uniform(0.18, 0.32)) for u in (-1.2, -1, -0.8, -0.5, 0.5, 0.8, 1, 1.2)]
    s = e.film(34, 150, 96, (cx, cy), lambda t, dt: (g.step(t, dt), F.step(t, dt)), lambda s, k, t: (e.puffs(s, k, cx, cy, t, D), F.draw(s, k, cx, cy + 38, t), g.draw(s, k, cx, cy + 38, t))); st.save(o, "lay_hit", s, (cx, cy))


ALL = {"push": push, "land": land, "fall": fall, "ground": ground, "hit": struck}
if __name__ == "__main__":
    R = RigPath(sys.argv[1])
    for n_ in sys.argv[3:] or ALL: ALL[n_](Path(sys.argv[2]), R)
