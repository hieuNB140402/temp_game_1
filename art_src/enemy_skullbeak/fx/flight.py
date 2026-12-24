"""What the attack effects share: the rig's own path (the wake of a wing or a claw), plumes on curved flights, plumes stuck in a body.
One pixel here is the hero's (4.96 pt = 6 rig px). World places come from the battle: the hero's chest is the origin (0, 0), the stones are
at +FLOOR, the bird's `floor` point stands BIRD_X to the right."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "rig" / "tools"))
import skullbeak_pose as vp  # noqa: E402
from plume import BLOOD, COAL, GORE, INK, NIGHT, RED, SHEEN, SLATE, Pic, save, smoke_tex  # noqa: E402,F401

FPS = 60.0
PX = 4.96
CELL = 6.0                      # rig px to one pixel here
FLOOR = 190.0 / PX              # from the hero's chest down to the stones
BIRD_X = (837.34 - 259.2) / PX  # from the hero's chest to the bird's `floor` point
FLOOR_AT = (500.0, 886.0)       # that point in the rig


class Body:
    """The built rig, posed by a finished clip."""

    def __init__(self, rig_dir: str):
        self.data = json.loads((Path(rig_dir) / "rig.json").read_text())
        self.rig = vp.Rig({p["name"]: p for p in self.data["parts"]})

    def point(self, clip: str, t: float, name: str) -> tuple:
        """A named point at t s of the clip, in pixels from the bird's `floor` point."""
        a = self.data["anims"][clip]
        part, local = self.data["fx_points"][name]
        x, y = self.rig.point(vp.sample(a, max(0.0, min(t, a["duration"] - 1e-4))), part, tuple(local))
        return (x - FLOOR_AT[0]) / CELL, (y - FLOOR_AT[1]) / CELL


_TORN = smoke_tex(96, 256, 9, 77)


def wake(p: Pic, body: Body, clip: str, t: float, a: str, b: str, org: tuple, tail: float = 0.12, seed: int = 1, lo: float = 0.1, pull: float = 1.0, since: float = 0.0, until: float = 9.0) -> None:
    """The air torn by a wing: the sheet the line a..b (its middle, its tip) has just swept, black and streaked along the way it went; it
    frays from the tail and from both edges and is gone `tail` s after the wing passed. Slow air shows nothing."""
    N, M = 30, 60
    way = []
    for k in range(N + 1):
        s = t - tail * k / N
        if s < since: break
        way.append((body.point(clip, s, a), body.point(clip, s, b)))
    if len(way) < 3: return
    speed = [math.dist(u[1], v[1]) / (tail / N) for u, v in zip(way, way[1:])]
    dots = ([], [], [], [])
    for k in range(len(way) - 1):
        gate = min(1.0, max(0.0, (speed[k] - 190.0) / 260.0))
        if gate <= 0: continue
        age = k / N
        n = max(1, int(math.dist(way[k][1], way[k + 1][1]) / 1.3))
        for h in range(n):
            f = h / n
            (ax, ay), (bx, by) = [tuple(u + (v - u) * f for u, v in zip(way[k][e], way[k + 1][e])) for e in (0, 1)]
            for m in range(M):
                q = lo + (1.08 - lo) * m / (M - 1)
                at = t - tail * age                                     # the noise lies along the way: long strands, not scales
                g = 0.72 * _TORN[0][(m * 7 + seed * 31) % 96, int(at * 110) % 256] + 0.28 * _TORN[1][(m * 9 + seed * 17) % 96, int(at * 300) % 256]
                if k + f < 5.0 * _TORN[1][(m * 13 + seed) % 96, 7] + 0.6 or at > until: continue      # a ragged front
                rim = min(1.0, 2.6 * min(q - lo, 1.08 - q) / (1.08 - lo) + 0.3)
                v = g * rim * gate - 0.37 - 0.42 * ((k + f) / N) ** 0.8
                if v <= 0: continue
                x, y = org[0] + ax + (bx - ax) * q * pull, org[1] + ay + (by - ay) * q * pull
                dots[0].append((x, y))
                if v > 0.05: dots[1].append((x, y))
                if v > 0.17: dots[2].append((x, y))
                if v > 0.30: dots[3].append((x, y))
    for d, w, col in zip(dots, (2.0, 1.6, 1.0, 1.0), (INK, NIGHT, SLATE, SHEEN)):
        for x, y in d: p.dot(x, y, w, col)


class Shaft:
    """One plume in flight along a bowed path."""

    def __init__(self, r, p0, p1, bow, t0, dur, L, i):
        self.p0, self.p1, self.t0, self.dur, self.L, self.i = p0, p1, t0, dur, L, i
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        self.c = (mx + r.uniform(-8, 8), my + bow)
        self.ph, self.roll, self.bend, self.tone = r.uniform(0, 6.28), r.uniform(9, 16), r.uniform(-1.6, 1.6), int(r.random() < 0.45)

    def pos(self, u: float) -> tuple:
        v = 1 - u
        return tuple(v * v * a + 2 * v * u * b + u * u * c for a, b, c in zip(self.p0, self.c, self.p1))

    def draw(self, p: Pic, t: float, org: tuple, smoke: list = None) -> None:
        u = (t - self.t0) / self.dur
        if u <= 0 or u >= 1: return
        u = u ** 1.12
        x, y = self.pos(u)
        x0, y0 = self.pos(max(0.0, u - 0.03))
        a = math.degrees(math.atan2(y - y0, x - x0))
        back = [self.pos(max(0.0, u - k * 0.035)) for k in range(6)]
        p.stroke([(org[0] + bx, org[1] + by, 1.5 - 0.22 * k) for k, (bx, by) in enumerate(back)][2:], NIGHT)
        if smoke is not None and self.i % 2 == 0: smoke.append((org[0] + back[4][0], org[1] + back[4][1], 5.5))
        p.feather(org[0] + x, org[1] + y, a, self.L, self.L * 0.40, self.bend, math.cos(self.roll * t + self.ph) * 0.8 + 0.2, self.tone, seed=self.i)


def stuck(p: Pic, x, y, ang, L, t, seed, tone=0, wet=0.3) -> None:
    """A plume driven in up to a third, its quill end shivering."""
    a = ang + 9 * math.exp(-7 * t) * math.sin(46 * t + seed)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    p.feather(x - c * L * 0.3, y - s * L * 0.3, a, L, L * 0.38, 0.8, 0.85, tone, seed=seed)
    for k in range(2): p.dot(x + c * (L * 0.17 - k), y + s * (L * 0.17 - k), 2.4, GORE if k else BLOOD)


def spray(p: Pic, r_seed: int, n: int, org: tuple, t: float, ang: tuple, speed: tuple, g: float = 330.0, life: float = 0.42, size=(1.4, 3.4), floor: float = 1e9) -> None:
    r = np.random.default_rng(r_seed)
    for _ in range(n):
        a, v, w, dy = math.radians(r.uniform(*ang)), r.uniform(*speed), r.uniform(*size), r.uniform(-7, 7)
        lf = life * r.uniform(0.6, 1.0)
        if t >= lf: continue
        k = (1 - math.exp(-3.2 * t)) / 3.2
        x, y = org[0] + v * math.cos(a) * k, org[1] + dy + v * math.sin(a) * k + g * t * t * 0.5
        if y < floor: p.drop(x, y, v * math.cos(a) * math.exp(-3.2 * t), v * math.sin(a) * math.exp(-3.2 * t) + g * t, w * (1 - 0.5 * t / lf))


def rip(p: Pic, x0, y0, x1, y1, w, u) -> None:
    """A torn cut, dark blood with a live edge: opens along its length while u goes 0..0.35, then closes from both ends."""
    a, b = (0.0, min(1.0, u / 0.3)) if u < 0.35 else ((u - 0.35) / 0.65 * 0.5, 1 - (u - 0.35) / 0.65 * 0.5)
    if b - a < 0.03: return
    pts = []
    for k in range(13):
        q = a + (b - a) * k / 12
        jag = 0.8 * math.sin(k * 2.7 + x0)
        pts.append((x0 + (x1 - x0) * q + jag, y0 + (y1 - y0) * q + 3.0 * math.sin(math.pi * q), w * math.sin(math.pi * (k + 0.5) / 13) ** 0.8 * (1 - 0.5 * u) * (0.75 + 0.35 * (k * 7 % 3 - 1))))
    for grow, col in ((1.6, INK), (0.5, GORE), (-0.5, BLOOD), (-1.5, RED)):
        p.stroke([(x, y, v + grow) for x, y, v in pts if v + grow > 0.4], col)
