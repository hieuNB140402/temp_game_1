"""The blood that comes in before the armour (rig clip "enter", rig/tools/bm_enter.py): python -I enter.py <vfx dir>   (cells of 4.96 pt, pivot = the floor under him; drawn BEHIND the rig, so every
plate that shuts covers its part of it)
  enter_blood  it runs in from the right along the joints of the stones, gathers, and stands up as a man, feet first; the plates press it in, and when the helm is on nothing of it is seen"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
import iron as I  # noqa: E402
from bm_enter import SHUTS  # noqa: E402
from fxkit import save  # noqa: E402


class Fr:
    def __init__(self, a): self.a = a


ROAD = [(60, 7), (47, 7), (44, 3), (33, 3), (29, 6), (17, 6), (14, 2), (7, 2), (4, 0.5), (0, 0.5)]              # the joints between the stones
TWIG = [((33, 3), (30, 0), (24, 0)), ((17, 6), (13, 9), (6, 9)), ((4, 0.5), (0, 3), (-8, 3), (-10, 5))]              # where it feels along other joints and gives up
B = lambda x, y: (x - 33.0, y - 61.0)
# the man: bone (from, to, thickness, thickness, when it starts, how long it takes to grow, the plate that covers it)
MAN = [(B(26.0, 60), B(26.3, 50), 3.2, 2.4, .20, .08, "shin_far"), (B(40.4, 60), B(38.8, 50), 3.2, 2.4, .22, .08, "shin_near"), (B(26.3, 50), B(29.0, 40), 2.4, 2.8, .27, .07, "thigh_far"), (B(38.8, 50), B(36.0, 40), 2.4, 2.8, .29, .07, "thigh_near"),
       (B(32.4, 41), B(32.4, 32), 3.6, 2.6, .33, .07, "hips"), (B(32.4, 33), B(32.0, 25), 2.8, 5.2, .38, .08, "torso"), (B(31, 24), B(25, 25), 3.0, 2.0, .43, .05, "far_upper"), (B(33, 24), B(40, 26), 3.0, 2.0, .43, .05, "near_upper"),
       (B(25, 25), B(22.6, 33), 2.0, 1.6, .47, .07, "far_upper"), (B(40, 26), B(44, 32), 2.0, 1.6, .47, .07, "near_upper"), (B(22.6, 33), B(19, 39), 1.6, 1.0, .53, .06, "far_upper"), (B(44, 32), B(44, 38), 1.6, 1.0, .53, .06, "near_upper"), (B(32, 23), B(31.6, 18), 2.2, 2.0, .45, .04, "head"), (B(31.8, 16.5), B(30.8, 13.5), 3.4, 3.9, .48, .06, "head")]


def upto(pts: list, d0: float, d1: float) -> list:
    """the stretch of a line between two lengths along it"""
    out = []; s = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); u0, u1 = max(0.0, (d0 - s) / L), min(1.0, (d1 - s) / L)
        if u1 > u0: out.append(((a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0), (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)))
        s += L
    return out


def main() -> None:
    sh = I.Sheet(104, 84, 38, 66); n = 58; fr = []; total = sum(math.dist(a, b) for a, b in zip(ROAD, ROAD[1:]))
    for i in range(n):
        t = i / 60; a = sh.new(); head = total * min(1.0, t / 0.20) ** 0.85; tail = total * max(0.0, min(1.0, (t - 0.24) / 0.30)) ** 1.3; m = np.zeros((sh.h, sh.w), bool); tip = None
        flat = lambda p, q, r: ((np.abs(sh.Y - p[1] - (q[1] - p[1]) * np.clip((sh.X - p[0]) / ((q[0] - p[0]) or 1e-6), 0, 1)) < r) & (sh.X > min(p[0], q[0]) - .6) & (sh.X < max(p[0], q[0]) + .6))
        for p, q in upto(ROAD, tail, head): m |= flat(p, q, 1.6); tip = q
        for k, tw in enumerate(TWIG):
            s = 0.0
            for u, v in zip(ROAD, ROAD[1:]):
                if u == tw[0]: break
                s += math.dist(u, v)
            L = sum(math.dist(u, v) for u, v in zip(tw, tw[1:])); g = min(L, max(0.0, head - s) * 0.8); back = max(0.0, min(1.0, (t - 0.26 - 0.03 * k) / 0.14))
            if k == 2: g = L * max(0.0, min(1.0, (t - 0.17) / 0.07))
            for p, q in upto(list(tw), 0, g * (1 - back)): m |= flat(p, q, 1.1)
        pool = max(0.0, min(1.0, (t - 0.16) / 0.10)) * (1 - max(0.0, min(1.0, (t - 0.42) / 0.36)))
        if pool > 0.02: m |= ((sh.X - 0.5) / (15.0 * pool)) ** 2 + ((sh.Y - 1.0) / (3.4 * pool + .4)) ** 2 < 1
        I.skin(a, m, 1.0 if t < 0.5 else 0.5)
        if tip and t < 0.21: a[(np.abs(sh.X - tip[0]) < 2.6) & (np.abs(sh.Y - tip[1]) < 1.2) & m] = (*I.GLOW, 255)
        body = np.zeros((sh.h, sh.w), bool); lit = np.zeros_like(body)
        for p, q, r0, r1, st, dur, plate in MAN:
            g = (t - st) / dur; shut = SHUTS[plate]
            if g <= 0 or t > shut + 0.02: continue
            g = 1 - (1 - min(1.0, g)) ** 2; w = 0.5 * math.sin(t * 60 + q[1]) * (1 if g < 1 else 0.4); e = (p[0] + (q[0] - p[0]) * g + w, p[1] + (q[1] - p[1]) * g)
            c = I.capsule(sh, p, e, r0, r0 + (r1 - r0) * g); body |= c
            if g < 1: lit |= np.hypot(sh.X - e[0], sh.Y - e[1]) < 1.7
        if body.any(): I.skin(a, body, 1.0, lit)
        fr.append(Fr(a))
    save(Path(sys.argv[1]), "enter_blood", fr, 60, (sh.x0, sh.y0))


if __name__ == "__main__": main()
