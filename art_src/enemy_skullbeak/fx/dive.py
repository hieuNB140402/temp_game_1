"""Skyfall Dive's effects: python -I dive.py <rig dir> <out dir> [names]. Every sheet's origin is the hero's chest; the bird is where
skyfall_dive.cross() has carried it, so a streak lies on the claw's real way.
  dive1_wake, dive2_wake     the air torn by the claws as they come through
  dive1_hit, dive2_hit       three tears and dark blood (only when it lands); dive1_parry, dive2_parry: feathers beaten out of it
  dive_fall                  three long threads of air behind the stab
  dive_crack, dive_stones    the stones split where the beak goes in; slabs jump
  dive3_hit, dive3_parry"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent / "rig" / "tools"), str(HERE.parent / "rig" / "tools" / "wip")]
import flight as fl  # noqa: E402
import skullbeak_pose as vp  # noqa: E402
import skyfall_dive as sd  # noqa: E402
from flight import FLOOR, FPS, PX, Body  # noqa: E402
from plume import COAL, DUST, INK, NIGHT, SHEEN, SLATE, Pic, save, smoke_tex  # noqa: E402

OUT = Path(sys.argv[2])
K = 0.8271 / PX


class World(Body):
    """Points of the flying bird in pixels from the hero's chest; the time is the attack's own (s from the wind-up)."""

    def at(self, k: int, g: float, part: str, local: tuple) -> tuple:
        a = self.data["anims"]["atk_dive_%d" % (k + 1)]
        x, y = self.rig.point(vp.sample(a, max(0.0, min(g - sd.START[k], a["duration"] - 1e-4))), part, local)
        return sd.cross(g) / PX + (x - 480.0) * K, FLOOR + (y - 886.0) * K

    def point(self, clip: str, g: float, name: str) -> tuple:
        k = int(clip)
        part, x, y = {"l0": ("foot_l", -52, 26), "l1": ("foot_l", -30, -14), "r0": ("foot_r", -52, 26), "r1": ("foot_r", -30, -14)}[name]
        return self.at(k, g, part, (x, y))


BIRD = World(sys.argv[1])


def wake(k: int) -> None:
    hit, fr = sd.IMPACT[k], []
    for i in range(int(0.36 * FPS)):
        p, t = Pic(130, 110), hit - 0.10 + i / FPS
        for n, (a, b) in enumerate((("l0", "l1"),) if k == 0 else (("l0", "l1"), ("r0", "r1"))):
            fl.wake(p, BIRD, str(k), t, a, b, (50, 60), tail=0.10, seed=5 + 2 * n + k, lo=-0.5, since=hit - 0.10, until=hit + 0.14)
        fr.append(p)
    save(OUT, "dive%d_wake" % (k + 1), fr, FPS, (50, 60))


def hit(k: int) -> None:
    big = k == 2
    cuts = {0: [(11, -17, -8, 4), (15, -8, -5, 14), (17, 2, 0, 21)], 1: [(-6, -19, 10, 5), (-11, -9, 7, 15), (-14, 2, 2, 22)], 2: [(10, -30, -6, 26)]}[k]
    fr = []
    for i in range(int(0.6 * FPS)):
        p, t = Pic(110, 120), i / FPS
        cx, cy = 56, 58
        for n, c in enumerate(cuts):
            v = (t - 0.022 * n) / (0.36 if big else 0.28)
            if 0 < v < 1: fl.rip(p, cx + c[0], cy + c[1], cx + c[2], cy + c[3], 5.2 if big else 2.7, v)
        fl.spray(p, 40 + k, 30 if big else 14 + 4 * k, (cx - 2, cy + 2), t, (100, 250) if not big else (170, 330), (60, 240 if big else 190), life=0.5 if big else 0.42, size=(1.4, 3.6 if big else 2.9), floor=cy + FLOOR)
        fr.append(p)
    save(OUT, "dive%d_hit" % (k + 1), fr, FPS, (56, 58))


def parry(k: int) -> None:
    r = np.random.default_rng(60 + k)
    f = [(r.uniform(-120, 10), r.uniform(120, 260), r.uniform(8, 13), r.uniform(0, 360), r.uniform(-700, 700), i) for i in range((4, 5, 8)[k])]
    fr = []
    for i in range(int(0.6 * FPS)):
        p, t = Pic(130, 120), i / FPS
        for a, v, L, a0, sp, n in f:
            life = 0.42 + 0.03 * (n % 5)
            if t > life: continue
            d = v * (1 - math.exp(-5 * t)) / 5
            s = min(1.0, (life - t) / 0.12)
            p.feather(48 + d * math.cos(math.radians(a)), 66 + d * math.sin(math.radians(a)) + 90 * t * t, a0 + sp * t * math.exp(-2 * t), L, max(1.8, L * 0.38 * s), 1.5 * math.sin(8 * t + n), math.cos(9 * t + n), n % 2, seed=n)
        fr.append(p)
    save(OUT, "dive%d_parry" % (k + 1), fr, FPS, (48, 66))


TRAIL = (("tail", (93.0, 80.0), 2.3, 0.16, SLATE), ("wing_r_tips", (11.0, 144.0), 1.7, 0.14, NIGHT), ("torso", None, 1.2, 0.11, NIGHT))


def fall() -> None:
    """The stab's wake: three long threads of torn air, each let go by a real point of the bird (the tail, the wing tip, the back) and lying on
    the very way that point has come; thick at the bird, thinning to nothing towards the corner it left. Once it has struck they run in after it."""
    t0, go, end, fr = 2.93, 2.925, 3.085, []
    for i in range(int(0.34 * FPS)):
        p, g = Pic(190, 150), t0 + i / FPS
        for part, local, w, L, tone in TRAIL:
            b = min(g - 0.012, end)
            a = max(go, g - L + max(0.0, g - end) * 0.9)
            if b - a < 0.012: continue
            pts = []
            for j in range(15):
                u = j / 14
                x, y = BIRD.at(2, a + (b - a) * u, part, local or (0.0, 0.0))
                if local is None: x, y = x + 9.0, y - 15.0
                pts.append((50 + x, 115 + y, w * u ** 0.8 * min(1.0, (1.0 - u) * 9 + 0.35)))
            p.stroke([(x, y, q + 1.0 * min(1.0, 2 * q)) for x, y, q in pts], INK)
            p.stroke(pts, tone)
            if part == "tail": p.stroke([(x, y - 0.6, 0.7) for x, y, q in pts[7:13]], SHEEN)
        fr.append(p)
    save(OUT, "dive_fall", fr, FPS, (50, 115))


def slab(p: Pic, x: float, y: float, w: float, turn: float, seed: int) -> None:
    """A chip of flagstone: four or five corners, a dark rim, the upper half lit."""
    r = np.random.default_rng(seed)
    n = 4 + seed % 2
    c = [(math.cos(turn + math.tau * k / n + r.uniform(-0.3, 0.3)) * w * r.uniform(0.8, 1.35), math.sin(turn + math.tau * k / n) * w * r.uniform(0.5, 0.9)) for k in range(n)]
    h, wd = p.a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:wd]
    def inside(grow: float):
        m = np.ones((h, wd), bool)
        for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
            ex, ey = bx - ax, by - ay
            m &= ((ex * (yy - y - ay) - ey * (xx - x - ax)) / (math.hypot(ex, ey) + 1e-6)) > -grow
        return m
    p.put(inside(0.9), INK)
    m = inside(0.0)
    p.put(m, DUST[1])
    p.put(m & (yy - y < -0.12 * w + 0.35 * (xx - x)), DUST[2])


def crack() -> None:
    """The split stones (flat, under the fighters): it runs out in 0.07 s, gapes, and closes from the ends."""
    r = np.random.default_rng(12)
    arms = []
    for a in (8, 38, 152, 176, 205, 236, 318, 345):
        L, x, y, pts = r.uniform(18, 40), 0.0, 0.0, [(0.0, 0.0)]
        for j in range(6):
            b = math.radians(a + r.uniform(-34, 34))
            x += L / 6 * math.cos(b); y += L / 6 * math.sin(b) * 0.30
            pts.append((x, y))
        arms.append(pts)
    fr = []
    for i in range(int(1.0 * FPS)):
        p, t = Pic(110, 40), i / FPS
        out, shut = min(1.0, t / 0.07), max(0.0, (t - 0.55) / 0.45)
        for n, pts in enumerate(arms):
            m = 1 + (len(pts) - 1) * out * (1 - shut)
            q = [(55 + x, 20 + y, 2.6 * (1 - j / 6.4) * (1 - 0.6 * shut)) for j, (x, y) in enumerate(pts) if j <= m]
            if len(q) > 1:
                p.stroke([(x, y - 1.0, w + 0.5) for x, y, w in q], DUST[1])
                p.stroke(q, INK)
        if shut < 0.9: p.stroke([(55 - 7 * (1 - shut), 20, 2.2), (55, 20.5, 4.4 * (1 - shut)), (55 + 7 * (1 - shut), 20, 2.2)], INK)
        fr.append(p)
    save(OUT, "dive_crack", fr, FPS, (55, 20))


def stones() -> None:
    """Slabs thrown up round the beak: faceted, three tones, they turn in the air and fall back; a low burst of dust."""
    r = np.random.default_rng(14)
    f = [(r.uniform(-150, -30) if n % 2 else r.uniform(-150, -30), r.uniform(110, 240), r.uniform(1.6, 4.4), r.uniform(0, 6.28), r.uniform(-9, 9), r.uniform(-10, 10)) for n in range(18)]
    tex = smoke_tex(96, 200, 9, 21)
    fr = []
    for i in range(int(0.7 * FPS)):
        p, t = Pic(130, 90), i / FPS
        cx, cy = 65, 76
        u = t / 0.42
        if u < 1: p.puff([(cx + s_ * (8 + 34 * math.sqrt(u)) + q, cy - 3 - 5 * u, 6.5 * (0.6 + 0.7 * u)) for s_ in (-1, 1) for q in (-7, 0, 7)], tex, (t * 60, 0), 0.2 + 0.75 * u, (DUST[0], DUST[1], DUST[2]))
        for a, v, w, ph, sp, x0 in f:
            x, y = cx + x0 + v * math.cos(math.radians(a)) * t * 0.8, cy + v * math.sin(math.radians(a)) * t + 330 * t * t
            if y > cy + 1 and t > 0.05: continue
            slab(p, x, y, w, ph + sp * t, int(v))
        fr.append(p)
    save(OUT, "dive_stones", fr, FPS, (65, 76))


if __name__ == "__main__":
    jobs = {"dive_fall": fall, "dive_crack": crack, "dive_stones": stones}
    for k in range(3):
        if k < 2: jobs["dive%d_wake" % (k + 1)] = lambda k=k: wake(k)
        jobs["dive%d_hit" % (k + 1)] = lambda k=k: hit(k)
        jobs["dive%d_parry" % (k + 1)] = lambda k=k: parry(k)
    for name in (sys.argv[3:] or jobs): jobs[name]()
