"""Skyfall Dive's effects: python -I dive.py <rig dir> <out dir> [names]. Every sheet's origin is the hero's chest; the bird is where
skyfall_dive.cross() has carried it, so a streak lies on the claw's real way.
  dive1_wake, dive2_wake     long threads behind the claws, on their real way, as they come through
  dive1_hit, dive2_hit       ragged claw marks, down and dark blood (only when it lands); dive1_parry, dive2_parry: feathers beaten out of it
  dive_fall                  the stab's wake: threads of air, and a long band of black feathers it sheds on its way, which sinks slowly
  ring_back, ring_front      feathers driven into the stones round the hero like nails, behind him and before him; they shiver, stand, and fall to scraps
  dive_crack, dive_stones    the stones split where the beak goes in; slabs jump
  dive3_hit, dive3_out       the beak goes in: one deep tear; behind him down and blood burst out of his back; dive3_parry"""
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
from nail import Down, nail, tear, threads  # noqa: E402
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


TOES = ((-54, 27), (-44, 2), (-30, -15))


def wake(k: int) -> None:
    """Each talon draws its own thread, from the height it came from through him and out."""
    h, fr = sd.IMPACT[k], []; feet = ("foot_l",) if k == 0 else ("foot_l", "foot_r"); dn = Down(24 + k, 5 + 2 * k, (-60, 60), (10, 70), (3.5, 7.0), (0.4, 0.7), (0.02, 0.14), 8)
    for i in range(int(0.62 * FPS)):
        p, t = Pic(150, 130), h - 0.10 + i / FPS; e = min(t - 0.004, h + 0.10)
        for f, foot in enumerate(feet):
            for n, toe in enumerate(TOES):
                b = max(h - 0.17, t - 0.13 + 0.012 * n + max(0.0, t - h - 0.1) * 0.3)
                if e - b > 0.015: threads(p, [([(60 + x, 70 + y) for x, y in (BIRD.at(k, b + (e - b) * m / 15, foot, toe) for m in range(16))], (2.0, 1.6, 1.2)[n])])
        x, y = BIRD.at(k, h, "torso", (0.0, 0.0)); dn.draw(p, 60 + x, 70 + y, i / FPS, 70 + FLOOR); fr.append(p)
    save(OUT, "dive%d_wake" % (k + 1), fr, FPS, (60, 70))


MARKS = {0: (((13, -20), (4, -9), (-11, 1)), ((17, -10), (6, 2), (-9, 11)), ((18, 1), (8, 12), (-4, 19))), 1: (((-8, -21), (-2, -8), (11, 2)), ((-13, -10), (-4, 4), (9, 13)), ((-15, 3), (-6, 14), (5, 22))), 2: (((13, -30), (4, -8), (-7, 24)),)}


def hit(k: int) -> None:
    big = k == 2; dn = Down(60 + k, (9, 13, 18)[k], (120, 330) if big else (100, 250), (60, 300 if big else 230), (3.0, 8.0), (0.4, 0.95)); fr = []
    for i in range(int(0.95 * FPS)):
        p, t = Pic(124, 124), i / FPS; cx, cy = 62, 58
        for n, c in enumerate(MARKS[k]): tear(p, [(cx + x, cy + y) for x, y in c], 7.0 if big else (4.4, 5.2, 3.8)[n], t - 0.016 * n + 0.012, 0.055, 7 * k + n + 3, 0.30 if big else 0.2)
        fl.spray(p, 40 + k, 20 if big else 9 + 3 * k, (cx - 2, cy + 2), t, (100, 250) if not big else (170, 330), (60, 240 if big else 190), life=0.5 if big else 0.42, size=(1.4, 3.0), floor=cy + FLOOR); dn.draw(p, cx, cy, t, cy + FLOOR); fr.append(p)
    save(OUT, "dive%d_hit" % (k + 1), fr, FPS, (62, 58))


def out3() -> None:
    dn = Down(71, 26, (125, 215), (140, 460), (3.5, 9.0), (0.5, 1.05), (0.0, 0.04), 9); fr = []
    for i in range(int(1.1 * FPS)):
        p, t = Pic(140, 130), i / FPS; cx, cy = 100, 62
        for q, ln in ((158, 58), (171, 44), (147, 40), (184, 30)):
            u = t / 0.12
            if u < 1: c, s = math.cos(math.radians(q)), -math.sin(math.radians(q)) * -1; a, b = 8 + ln * max(0.0, u * 1.5 - 0.5), 8 + ln * min(1.0, u * 2.2 + 0.25); p.stroke([(cx + c * r, cy + s * r * 0.8, 3.0 * math.sin(math.pi * (m + 0.6) / 9)) for m, r in enumerate(np.linspace(a, b, 9))], INK if q != 158 else SLATE)
        fl.spray(p, 97, 16, (cx - 8, cy + 3), t, (135, 225), (110, 280), life=0.5, size=(1.4, 3.2), floor=cy + FLOOR); dn.draw(p, cx - 6, cy, t, cy + FLOOR); fr.append(p)
    save(OUT, "dive3_out", fr, FPS, (100, 62))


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
    """The stab's wake: three long threads, each let go by a real point of the bird; and the band: feathers torn off it all the way down, still
    flying after it for a moment, then stopped by the air, sinking and swinging."""
    t0, go, end, fr = 2.93, 2.925, 3.085, []; r = np.random.default_rng(31); band = []
    for n in range(19):
        g = go + (end - go) * (n + r.uniform(0.0, 0.9)) / 19; pt = ("tail", (93.0, 80.0)) if n % 3 else ("wing_r_tips", (11.0, 144.0)); x, y = BIRD.at(2, g, *pt); x1, y1 = BIRD.at(2, min(end, g + 0.01), *pt); x0, y0 = BIRD.at(2, max(go, g - 0.01), *pt); d = math.hypot(x1 - x0, y1 - y0) + 1e-6
        band.append((g, x + r.uniform(-4, 4), y + r.uniform(-6, 5), (x1 - x0) / d, (y1 - y0) / d, r.uniform(60, 170), r.uniform(8, 15), r.uniform(0.5, 0.85), r.uniform(0, 6.28), n))
    for i in range(int(1.05 * FPS)):
        p, g = Pic(236, 176), t0 + i / FPS
        for part, local, w, L, tone in TRAIL:
            b = min(g - 0.012, end); a = max(go, g - L + max(0.0, g - end) * 0.9)
            if b - a < 0.012: continue
            pts = []
            for m in range(16):
                x, y = BIRD.at(2, a + (b - a) * m / 15, part, local or (0.0, 0.0))
                if local is None: x, y = x + 9.0, y - 15.0
                pts.append((50 + x, 141 + y))
            threads(p, [(pts, w + 0.3)])
        for g0, x, y, c, s, v, z, lf, ph, n in band:
            q = g - g0 - 0.012
            if q < 0 or q > lf: continue
            d = v * (1 - math.exp(-6 * q)) / 6; k = min(1.0, (lf - q) / 0.22); sway = min(1.0, q / 0.25); a = math.degrees(math.atan2(s, c)) + 46 * sway * math.sin(5 * q + ph)
            X, Y = 50 + x + c * d + 3 * sway * math.sin(5 * q + ph), min(139 + FLOOR - 4, 141 + y + s * d + 26 * q * q + 4 * q)
            if q < 0.1 and n % 2: nail(p, X + c * z / 2, Y + s * z / 2, a, z, n % 4 == 1, n)
            else: p.feather(X, Y, a, max(3.0, z * (0.5 + 0.5 * k)), max(1.7, z * 0.34 * k), 1.6 * sway * math.sin(6 * q + ph), 0.35 + 0.65 * math.cos(5 * q + ph) if q > 0.12 else 0.9, n % 2, seed=n)
        fr.append(p)
    save(OUT, "dive_fall", fr, FPS, (50, 141))


def rings() -> None:
    """The last of the band comes down as nails: they strike the stones round him within 0.06 s, shiver, stand 0.55 s, and wear away."""
    r = np.random.default_rng(29); allof = []
    for a in (-172, -148, -122, -96, -66, -36, -10, 14, 42, 74, 108, 142, 168): allof.append((math.radians(a + r.uniform(-6, 6)), r.uniform(0.86, 1.14), r.uniform(26, 41), r.uniform(0.0, 0.07), r.uniform(-9, 9), int(r.integers(1, 90))))
    tex = smoke_tex(120, 200, 7, 23)
    for name, sel in (("ring_back", lambda a: math.sin(a) < 0), ("ring_front", lambda a: math.sin(a) >= 0)):
        fr, f = [], sorted((q for q in allof if sel(q[0])), key=lambda q: math.sin(q[0]))
        for i in range(int(1.05 * FPS)):
            p, t = Pic(140, 98), i / FPS; cx, cy = 70, 82
            for n, (a, R, L, t0, lean, seed) in enumerate(f):
                if name == "ring_front": L *= 0.56                                                             # the near ones are low: he stays in sight
                x, y, q = cx + 34 * R * math.cos(a), cy + 7.5 * R * math.sin(a), t - t0; ang = 90 + 24 * math.cos(a) + lean           # leaning outwards, quills up
                if q < 0: continue
                c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); u = min(1.0, q / 0.035); w = max(0.0, (q - 0.55 - 0.02 * (seed % 9)) / 0.24)
                if u < 1: p.stroke([(x - c * (L * 1.0 + 44 * (1 - u)) * e, y - s * (L * 1.0 + 44 * (1 - u)) * e, 1.8 * e) for e in (0.2, 0.5, 0.8, 1.0)], NIGHT); continue
                if w >= 1: continue
                qv = (q - 0.035); nail(p, x + c * L * 0.22, y + s * L * 0.22, ang + 9 * math.exp(-9 * qv) * math.sin(55 * qv + seed), L, seed % 2, seed, (0.22, 1.0), w); p.stroke([(x - 2.5, y, 1.2), (x, y + 0.5, 2.0), (x + 2.5, y, 1.2)], INK)
                if qv < 0.22: v = qv / 0.22; p.puff([(x + e * (3 + 6 * v), y - 2 - 4 * v, 3.2 * (0.7 + 0.5 * v)) for e in (-1, 1)], tex, (qv * 60, n * 9), 0.25 + 0.7 * v, (DUST[0], DUST[1], DUST[2]))
            fr.append(p)
        save(OUT, name, fr, FPS, (70, 82))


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
    jobs = {"dive_fall": fall, "rings": rings, "dive3_out": out3, "dive_crack": crack, "dive_stones": stones}
    for k in range(3):
        if k < 2: jobs["dive%d_wake" % (k + 1)] = lambda k=k: wake(k)
        jobs["dive%d_hit" % (k + 1)] = lambda k=k: hit(k)
        jobs["dive%d_parry" % (k + 1)] = lambda k=k: parry(k)
    for name in (sys.argv[3:] or jobs): jobs[name]()
