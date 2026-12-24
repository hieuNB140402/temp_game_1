"""Feather Fan's effects: python -I fan.py <rig dir> <out dir> [names]
  fan1_wake, fan2_wake            the air torn by the wings, on the wings' own path (at the bird's `floor` point)
  fan1_front, fan2_front          the feather, thrown straight (at his chest, from the release on; cut when he answers)
  fan1_hit, fan2_hit              it stands in him, a torn cut, dark blood (only when it lands)
  fan1_parry, fan2_parry          struck out of the air, cut in two
  fan1_miss, fan2_miss            it flies on, straight, through the place he left"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import flight as fl  # noqa: E402
from flight import BIRD_X, FLOOR, FPS, Body, Shaft  # noqa: E402
from plume import COAL, DUST, INK, NIGHT, SHEEN, SLATE, Pic, save, smoke_tex  # noqa: E402

BODY, OUT = Body(sys.argv[1]), Path(sys.argv[2])
W, H, OX, OY = 196, 116, 38, 66     # the flight's canvas: the hero's chest at (OX, OY)


def wakes(n: int) -> None:
    both = (("wing_r_wrist", "wing_r_tip"), ("wing_l_wrist", "wing_l_tip"))
    clip, t0, t1, wings = (("atk_fan_1", 0.62, 0.94, both), ("atk_fan_2", 0.26, 0.58, both))[n - 1]
    fr = []
    for k in range(int((t1 - t0) * FPS)):
        p = Pic(176, 176)
        for i, (a, b) in enumerate(wings): fl.wake(p, BODY, clip, t0 + k / FPS, a, b, (100, 166), seed=3 + i, lo=0.3, since=0.61 if n == 1 else 0.25, until=0.82 if n == 1 else 0.48)
        fr.append(p)
    save(OUT, "fan%d_wake" % n, fr, FPS, (100, 166))


LAND = {1: ((1, -1, 0.03),), 2: ((0, 4, 0.03),)}     # where the feather strikes him, and when (s after the impact)
SIZE = {1: 14, 2: 15}


def way(n: int) -> list:
    """The flight: (from, to, leaves at, lands at), straight lines; s after the release, 0.22 / 0.20 s before the impact."""
    clip, rel, w, lead = (("atk_fan_1", 0.70, "wing_l", 0.22), ("atk_fan_2", 0.36, "wing_l", 0.20))[n - 1]
    out = []
    for i, (x, y, t) in enumerate(LAND[n]):
        t0 = 0.025 * i
        (mx, my), (tx, ty) = BODY.point(clip, rel - 0.005, w + "_mid"), BODY.point(clip, rel - 0.005, w + "_tip")
        out.append(((BIRD_X + mx + (tx - mx) * 0.7 - 4, FLOOR + my + (ty - my) * 0.7 + y * 0.85), (x, y), t0, lead + t))     # side by side, never crossing
    return out


def dart(p: Pic, x: float, y: float, a: float, L: float, t: float, i: int, run: float) -> None:
    """One big feather point first, a black wake and thin wind behind it as long as it has flown."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    bx, by = x - c * L * 0.42, y - s * L * 0.42
    for off, w, ln, col in ((0, 2.6, 24, INK), (0, 1.4, 19, NIGHT), (-2.0, 0.9, 27, SLATE), (2.2, 0.9, 20, SLATE)):
        ln = min(ln, max(0.0, run - L * 0.4))
        if ln < 3: continue
        p.stroke([(bx - c * ln * k / 8 - s * off * (1 - 0.6 * k / 8), by - s * ln * k / 8 + c * off * (1 - 0.6 * k / 8), w * (1 - k / 8.6)) for k in range(9)], col)
    p.feather(x, y, a, L, L * 0.36, 0.0, 0.86 + 0.14 * math.cos(30 * t + i), i % 2, seed=i + 3)


def flight(n: int) -> None:
    """Cut the moment he answers (`until: defence`); a feather that has struck stands in him until then."""
    f, fr, L = way(n), [], SIZE[n]
    for k in range(int(0.44 * FPS)):
        p, t = Pic(W, H), k / FPS
        for i, (p0, p1, t0, t1) in enumerate(f):
            u = (t - t0) / (t1 - t0)
            if u <= 0: continue
            a = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            if u < 1:
                x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u     # its middle is at the wing when it leaves; the point touches him at u = 1
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                dart(p, OX + x - c * L * 0.5 * u, OY + y - s * L * 0.5 * u, a, L, t, i, u * math.dist(p0, p1))
            else: fl.stuck(p, OX + p1[0], OY + p1[1], a, L, t - t1, i + 3, i % 2)
        fr.append(p)
    save(OUT, "fan%d_front" % n, fr, FPS, (OX, OY))


def hit(n: int) -> None:
    r = np.random.default_rng(70 + n)
    pins = [(p1[0], p1[1], math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])), SIZE[n], 0.40 + 0.06 * i, i + 3) for i, (p0, p1, _, _) in enumerate(way(n))]
    cuts = [(9, -9, -9, 5)] if n == 1 else [(12, -7, -12, 11)]     # one tear, where it went in
    tex = smoke_tex(128, 128, 9, 5)
    fr = []
    for k in range(int(0.72 * FPS)):
        p, t = Pic(112, 104), k / FPS
        cx, cy = 58, 50
        u = t / 0.34
        if u < 1: p.puff([(cx - 26 * u * math.cos(q) - 8 * u, cy + (12 + 3 * n) * math.sin(q) * (0.5 + 0.6 * u), (3.4 + 0.8 * n) * (0.6 + 0.6 * u)) for q in np.linspace(1.9, 4.4, 5)], tex, (t * 200, 0), 0.3 + 0.7 * u, (INK, COAL, NIGHT))
        for i, c in enumerate(cuts):
            v = (t - 0.035 * i) / 0.3
            if 0 < v < 1: fl.rip(p, cx + c[0], cy + c[1], cx + c[2], cy + c[3], 2.4 + 0.5 * n, v)
        fl.spray(p, 80 + n, 9 + 5 * n, (cx - 2, cy + 1), t, (120, 235), (60, 190 + 30 * n), size=(1.4, 3.2))
        for x, y, a, L, out, i in pins:
            if t < out: fl.stuck(p, cx + x, cy + y, a, L, t, i, (i - 3) % 2)
            elif t < out + 0.24:   # they drop off
                q = t - out
                p.feather(cx + x + 10 + 16 * q, cy + y + 150 * q * q + 10 * q, a + 260 * q, L, max(2.0, L * 0.38 * (1 - 3.4 * q)), 1.5, math.cos(12 * q), (i - 3) % 2, seed=i)
        fr.append(p)
    save(OUT, "fan%d_hit" % n, fr, FPS, (58, 50))


def parry(n: int) -> None:
    """The feather is cut in two in the air; barbs fly."""
    r = np.random.default_rng(90 + n)
    f = [(-34, 280, -760, 0.44)]     # cut in two
    bits = [(r.uniform(-110, 40), r.uniform(90, 260), r.uniform(4, 7), r.uniform(-700, 700), r.uniform(0, 360)) for _ in range(7)]
    L, fr = SIZE[n], []
    for k in range(int(0.5 * FPS)):
        p, t = Pic(150, 124), k / FPS
        cx, cy = 44, 64
        def at(a, v): d = v * (1 - math.exp(-4.6 * t)) / 4.6; return cx + 12 + d * math.cos(math.radians(a)), cy + d * math.sin(math.radians(a)) + 130 * t * t
        for a, v, sz, sp, a0 in bits:
            if t < 0.3: p.feather(*at(a, v), a0 + sp * t, sz, max(1.6, sz * 0.4 * (1 - 3 * t)), 0, 0.8, 1, seed=1)
        for i, (a, v, sp, life) in enumerate(f):
            if t > life: continue
            (x, y), dy = at(a, v), LAND[n][i][1]
            y += dy
            s = min(1.0, (life - t) / 0.12)
            if i == 0:
                for e in (-1, 1): p.feather(x + e * (5 + 34 * t), y + e * 20 * t, 180 + e * 700 * t, L * 0.52, max(2.0, L * 0.36 * s), 0, math.cos(12 * t), 1, seed=4)
            else: p.feather(x, y, 180 + sp * t * math.exp(-1.6 * t), L * (0.7 + 0.3 * s), max(2.0, L * 0.36 * s), 1.4 * math.sin(9 * t), math.cos(11 * t + i), i % 2, seed=i + 3)
        fr.append(p)
    save(OUT, "fan%d_parry" % n, fr, FPS, (44, 64))


def miss(n: int) -> None:
    """It holds its line through the place he left and out of the picture."""
    f, fr, L = way(n), [], SIZE[n]
    for k in range(int(0.3 * FPS)):
        p, t = Pic(150, 110), k / FPS
        for i, (p0, p1, _, _) in enumerate(f):
            a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            d = -L * 0.5 - 7 * i + 560 * t
            if d < 105: dart(p, 105 + p1[0] + d * math.cos(a), 60 + p1[1] + d * math.sin(a), math.degrees(a), L, t, i, 60)
        fr.append(p)
    save(OUT, "fan%d_miss" % n, fr, FPS, (105, 60))


if __name__ == "__main__":
    jobs = {"wake": wakes, "flight": flight, "hit": hit, "parry": parry, "miss": miss}
    for name, fn in jobs.items():
        for n in (1, 2):
            if len(sys.argv) < 4 or "%s%d" % (name, n) in sys.argv[3:]: fn(n)
