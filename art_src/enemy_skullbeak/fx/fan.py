"""Feather Fan's effects: python -I fan.py <rig dir> <out dir> [names]
  fan1_wake, fan2_wake            the air behind the wings, a few long threads on the wings' own path (from the hero's chest), a little down shed
  fan1_front, fan2_front          the feather, long and stiff as a nail: thrown off the near wing high in the air, straight down at his chest (from the release on, 0.45 s; cut when he answers)
  fan1_hit, fan2_hit              it stands in him up to the half, its quill shivers, black down bursts out (only when it lands)
  fan1_out, fan2_out              the same feather's point, come out of his back (behind him, only when it lands)
  fan1_parry, fan2_parry          struck out of the air, cut in two
  fan1_miss, fan2_miss            it flies on, straight, through the place he left"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path[:0] = [str(HERE), str(HERE.parent / "rig" / "tools"), str(HERE.parent / "rig" / "tools" / "wip")]
import feather_fan as ff  # noqa: E402
import flight as fl  # noqa: E402
from flight import FLOOR, FPS, PX, Body  # noqa: E402
from nail import Down, nail, threads  # noqa: E402
from plume import COAL, DUST, INK, NIGHT, SHEEN, SLATE, Pic, save, smoke_tex  # noqa: E402

class World(Body):
    """Points of the flying bird in pixels from the hero's chest; n is the hit, t its clip's time."""

    def at(self, n: int, t: float, name: str) -> tuple:
        x, y = self.point("atk_fan_%d" % n, t, name); return (ff.cross(ff.START[n - 1] + t) + 20 * 0.8271) / PX + x, FLOOR + y          # `floor` stands 20 rig px right of the picture's middle


BODY, OUT = World(sys.argv[1]), Path(sys.argv[2])
W, H, OX, OY = 210, 158, 40, 104     # the flight's canvas: the hero's chest at (OX, OY)
REL = {1: (ff.RELEASE_1, ff.HIT_1), 2: (ff.RELEASE_2, ff.HIT_2)}


def wakes(n: int) -> None:
    """From 0.07 s before the release."""
    rel, imp = REL[n]; t0 = rel - 0.07; since, until = t0, rel + 0.10; dn = Down(20 + n, 7, (20, 160), (10, 60), (3.5, 7.0), (0.4, 0.75), (0.05, 0.14), 6); fr = []
    for k in range(int(0.7 * FPS)):
        p, t = Pic(236, 176), t0 + k / FPS
        for a, b, q, w, L in (("wing_r_wrist", "wing_r_tip", 1.0, 2.4, 0.15), ("wing_r_wrist", "wing_r_tip", 0.62, 1.6, 0.11), ("wing_l_wrist", "wing_l_tip", 1.0, 2.6, 0.16), ("wing_l_wrist", "wing_l_tip", 0.62, 1.6, 0.11)):
            e = min(t - 0.012, until); b0 = max(since, t - L + max(0.0, t - until) * 0.4)
            if e - b0 < 0.02: continue
            pts = []
            for m in range(16): z = b0 + (e - b0) * m / 15; (ax, ay), (bx, by) = BODY.at(n, z, a), BODY.at(n, z, b); pts.append((50 + ax + (bx - ax) * q, 134 + ay + (by - ay) * q))
            threads(p, [(pts, w)])
        (ax, ay), (bx, by) = BODY.at(n, since + 0.1, "wing_l_wrist"), BODY.at(n, since + 0.1, "wing_l_tip"); dn.draw(p, 50 + (ax + bx) / 2, 134 + (ay + by) / 2, k / FPS); fr.append(p)
    save(OUT, "fan%d_wake" % n, fr, FPS, (50, 134))


LAND = {1: ((1, -1, 0.03),), 2: ((0, 4, 0.03),)}     # where the feather strikes him, and when (s after the impact)
SIZE = {1: 32, 2: 36}
IN = {1: 0.40, 2: 0.46}                              # how much of its length has gone through him


def way(n: int) -> list:
    """The flight: (from, to, leaves at, lands at), a straight line; s from the release."""
    rel, imp = REL[n]; (mx, my), (tx, ty) = BODY.at(n, rel, "wing_l_wrist"), BODY.at(n, rel, "wing_l_tip"); return [((mx + (tx - mx) * 0.15, my + (ty - my) * 0.15), LAND[n][0][:2], 0.0, imp - rel + LAND[n][0][2])]


def dart(p: Pic, x: float, y: float, a: float, L: float, t: float, i: int, run: float) -> None:
    """The nail point first, (x, y) its point; two thin lines of wind as long as it has flown."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); bx, by = x - c * L * 0.8, y - s * L * 0.8
    for off, w, ln, col in ((0, 3.0, 40, INK), (0, 1.6, 34, NIGHT), (-3.2, 1.0, 50, SLATE), (3.6, 1.0, 36, SLATE)):
        ln = min(ln, max(0.0, run - L * 0.5))
        if ln > 3: p.stroke([(bx - c * ln * k / 8 - s * off * (1 - 0.6 * k / 8), by - s * ln * k / 8 + c * off * (1 - 0.6 * k / 8), w * (1 - k / 8.6)) for k in range(9)], col)
    nail(p, x, y, a, L, i % 2, i)


def line(n: int) -> tuple:
    (p0, p1, t0, t1) = way(n)[0]; return p0, p1, t0, t1, math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


def deep(n: int, t: float) -> float: return IN[n] * (1 - math.exp(-t / 0.018))


def shiver(n: int, t: float) -> float: return (7 + 3 * n) * math.exp(-8 * t) * math.sin(52 * t)


def flight(n: int) -> None:
    """Cut the moment he answers (`until: defence`); a feather that has struck stands in him until then."""
    p0, p1, t0, t1, a = line(n); L, fr = SIZE[n], []; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); tx, ty = p0[0] + c * L / 2, p0[1] + s * L / 2; far = math.dist((tx, ty), p1); print("feather %d: %.0f px (%.0f pt) in %.2f s, %.0f deg" % (n, far, far * PX, t1, 180 - a if a > 90 else a))
    for k in range(int((t1 + 0.18) * FPS)):
        p, t = Pic(W, H), k / FPS; u = t / t1
        if u < 1: v = u ** 1.12; dart(p, OX + tx + (p1[0] + 5 - tx) * v, OY + ty + (p1[1] - ty) * v, a, L, t, 1, v * far + L * 0.5)
        else: d = deep(n, t - t1) * L; nail(p, OX + p1[0] + c * d, OY + p1[1] + s * d, a + shiver(n, t - t1), L, 1, n, (deep(n, t - t1), 1.0))
        fr.append(p)
    save(OUT, "fan%d_front" % n, fr, FPS, (OX, OY))


STAY = {1: 0.62, 2: 0.50}


def hit(n: int) -> None:
    """In front of him: the half that has not gone in, down bursting back towards the bird, a little dark blood. It wears away where it stands."""
    p0, p1, t0, t1, a = line(n); L, fr = SIZE[n], []; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); dn = Down(30 + n, 9 + 5 * n, (-75, 60), (60, 190 + 60 * n), (3.0, 7.0), (0.35, 0.8)); r = np.random.default_rng(5)
    for k in range(int(0.95 * FPS)):
        p, t = Pic(124, 124), k / FPS; cx, cy = 50, 56; g = 0.03; w = max(0.0, (t - STAY[n]) / 0.24)
        if w < 1: d = IN[n] * L; nail(p, cx + p1[0] + c * d, cy + p1[1] + s * d, a + shiver(n, t + g), L, 1, n, (IN[n], 1.0), w)
        if t < 0.05: p.stroke([(cx + p1[0] + 6 * math.cos(q), cy + p1[1] + 6 * math.sin(q), 1.8) for q in np.linspace(0, 6.3, 12)], INK)
        fl.spray(p, 80 + n, 6 + 3 * n, (cx + p1[0], cy + p1[1]), t, (-60, 50), (50, 130 + 30 * n), size=(1.4, 2.8), floor=cy + FLOOR); dn.draw(p, cx + p1[0] + 2, cy + p1[1], t, cy + FLOOR); fr.append(p)
    save(OUT, "fan%d_hit" % n, fr, FPS, (50, 56))


def out(n: int) -> None:
    """Behind him: the point has come out of his back, wet, and the down and the blood go with it."""
    p0, p1, t0, t1, a = line(n); L, fr = SIZE[n], []; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); dn = Down(40 + n, 12 + 6 * n, (135, 225), (110, 330 + 60 * n), (3.0, 8.0), (0.4, 0.95)); B = 21.0          # his body is this deep
    for k in range(int(0.95 * FPS)):
        p, t = Pic(124, 124), k / FPS; cx, cy = 84, 56; w = max(0.0, (t - STAY[n]) / 0.24); reach = (B + L * 0.62) * (1 - math.exp(-(t + 0.012) / 0.02))
        x, y = cx + p1[0] + c * reach, cy + p1[1] + s * reach; q = a + shiver(n, t) * 0.5
        if t < 0.07: p.stroke([(cx + p1[0] + c * (B + e * (46 + 8 * n) * min(1, t / 0.03 + 0.3)), cy + p1[1] + s * (B + e * 46), (3.2 - 1.5 * n / 2) * (1 - e) * (1 - t / 0.09)) for e in np.linspace(0, 1, 9)], SLATE)
        if w < 1: nail(p, x, y, q, L, 1, n, (0.0, 1.0), w); p.dot(x - c * L * 0.35, y - s * L * 0.35, 2.0, (150, 18, 32) if w == 0 else INK)
        fl.spray(p, 90 + n, 9 + 5 * n, (cx + p1[0] + c * B, cy + p1[1] + s * B), t, (140, 220), (90, 230 + 30 * n), size=(1.4, 3.0), floor=cy + FLOOR); dn.draw(p, cx + p1[0] + c * B, cy + p1[1] + s * B, t, cy + FLOOR); fr.append(p)
    save(OUT, "fan%d_out" % n, fr, FPS, (84, 56))


def parry(n: int) -> None:
    """The nail snaps in two on the guard; its halves spin off, down comes out of the break."""
    p0, p1, t0, t1, a = line(n); L, fr = SIZE[n], []; dn = Down(50 + n, 10 + 3 * n, (-120, 50), (60, 230), (3.0, 6.5), (0.3, 0.6))
    for k in range(int(0.62 * FPS)):
        p, t = Pic(150, 124), k / FPS; cx, cy = 44, 64
        for (b, v, sp, cu, lf) in ((-58, 230, -900, (0.0, 0.46), 0.52), (-22, 190, 620, (0.46, 1.0), 0.58)):
            if t > lf: continue
            d = v * (1 - math.exp(-4.6 * t)) / 4.6; x, y = cx + 12 + d * math.cos(math.radians(b)), cy + p1[1] + d * math.sin(math.radians(b)) + 170 * t * t; q = a + sp * (1 - math.exp(-3 * t)) / 3; m = sum(cu) / 2; nail(p, x + math.cos(math.radians(q)) * L * m, y + math.sin(math.radians(q)) * L * m, q, L, 1, n, cu, max(0.0, (t - lf + 0.14) / 0.14))
        dn.draw(p, cx + 12, cy + p1[1], t); fr.append(p)
    save(OUT, "fan%d_parry" % n, fr, FPS, (44, 64))


def miss(n: int) -> None:
    """It holds its line through the place he left and out of the picture."""
    f, fr, L = way(n), [], SIZE[n]
    for k in range(int(0.3 * FPS)):
        p, t = Pic(150, 110), k / FPS
        for i, (p0, p1, _, _) in enumerate(f):
            a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            d = -7 * i + 560 * t
            if d < 105: dart(p, 105 + p1[0] + d * math.cos(a), 60 + p1[1] + d * math.sin(a), math.degrees(a), L, t, i, 60)
        fr.append(p)
    save(OUT, "fan%d_miss" % n, fr, FPS, (105, 60))


if __name__ == "__main__":
    jobs = {"wake": wakes, "front": flight, "hit": hit, "out": out, "parry": parry, "miss": miss}
    for name, fn in jobs.items():
        for n in (1, 2):
            if len(sys.argv) < 4 or "%s%d" % (name, n) in sys.argv[3:]: fn(n)
