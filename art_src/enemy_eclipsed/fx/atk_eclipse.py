"""Eclipse Fall: python -I atk_eclipse.py <out dir>   (cells of 4.96 pt, but nova: 1 art px, a rig loop on the sword)
  sun_drink   the light of the place drawn into his sun     sun_blade   a crescent of the sun's rim, black behind its burning edge, flies point first (left)     sun_burst  it breaks on the hero
  nova        the sword wearing the eclipse     night_fall  the trail of the great cut: a blazing edge with the night behind it
  black_dawn  behind the hero: the sun he poured into the sword goes off under his feet, rises half out of the stones, and falls in on itself     night_rift  in front: the split ground"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from flames import F as G, tongue  # noqa: E402, F401
from rigtrail import EMBER as E, UMBRA, F, Rig, trail, umbra  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
BLACK = (7, 4, 9); PALE = [(120, 96, 110), (196, 168, 160), (255, 244, 220)]; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]; NIGHT = [(34, 8, 18), (12, 6, 12), (8, 4, 9), (150, 16, 26), (255, 112, 44), (255, 222, 164)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def fire(v: np.ndarray, ramp=E[1:]) -> np.ndarray:
    a = np.zeros((*v.shape, 4), np.uint8)
    for c, lo in zip(ramp, (0.0, 1.0, 2.0, 3.0, 4.0)): a[v > lo] = (*c, 255)
    return a


def sun_blade() -> None:
    W, H, px, py, n = 50, 40, 13, 20, 16; fr = []; rng = np.random.default_rng(3); yy, xx = np.mgrid[0:H, 0:W]; lk = [(s * rng.uniform(.2, .95), rng.uniform(9, 20), rng.uniform(0, 1), rng.uniform(0, 6)) for s in (-1, 1) for _ in range(6)]
    for i in range(n):
        T = 2 * math.pi * i / n; v = np.zeros((H, W))
        for u, ln, ph, sd in lk:
            z = (i / n + ph) % 1; an = u * 1.25; x, y = px + 11 - 12 * math.cos(an) + 3, py + 14 * math.sin(an); tongue(v, x + 2, y, math.radians(-u * 14), ln * (.6 + .4 * math.sin(T + sd)), 1.5, 2 * T, sd, 2.6, .1, max(0, z - .6), .5)
        a = fire(v); r1, r2 = np.hypot((xx + .5 - px - 11) / 12, (yy + .5 - py) / 15.5), np.hypot((xx + .5 - px - 17.5) / 13, (yy + .5 - py) / 15.5); m = (r1 < 1) & (r2 > .93); a[m] = (*BLACK, 255)
        for lo, c in ((.80, E[3]), (.87, E[4]), (.94, E[5])): a[m & (r1 > lo) & (xx < px + 12)] = (*c, 255)
        a[m & (r2 < 1.0)] = (*E[2], 255); fr.append(F(a))
    fk.save(OUT, "sun_blade", fr, 60, (px + 6, py), True)


def sun_drink() -> None:
    """The light of the place drawn into the sun on his shoulders, in long ribbons bending round it; twice over while it swells. Pivot = the sun."""
    W, H, px, py, n = 170, 140, 85, 74, 54; rng = np.random.default_rng(15); fr = []; st = [(rng.uniform(-.06, .72), rng.uniform(0, 6.283), rng.uniform(56, 92), rng.uniform(.7, 1.2), rng.uniform(.26, .42)) for _ in range(34)]
    for i in range(n):
        t = i / (n - 1); a = np.zeros((H, W, 4), np.uint8); R = 12 + 5 * t
        for s0, an, r0, tw, ln in st:
            h = (t - s0) / .27
            for k in range(150):
                u = h - k / 150 * ln
                if not 0 < u < 1: continue
                rr = R + (r0 - R) * (1 - u ** 1.7); g = an + tw * u ** 1.6; f = k / 150; wd = 2.1 * (1 - f) ** .8 * (.35 + .65 * u) + .2; c = PALE[2] if f < .26 else PALE[1] if f < .6 else PALE[0]
                for d in np.arange(-wd / 2, wd / 2 + .1, .5): put(a, px + rr * math.cos(g) - d * math.sin(g), py + rr * math.sin(g) * .92 + d * math.cos(g), c)
        fr.append(F(a))
    fk.save(OUT, "sun_drink", fr, 60, (px, py))


def sun_burst() -> None:
    """The crescent breaks on him: a black splash with burning lips, long torn tongues of the dark thrown on past him, embers."""
    W, H, px, py, n = 84, 70, 46, 35, 26; fr = []; rng = np.random.default_rng(5); lk = [(math.pi + rng.uniform(-1.0, 1.0) if k < 13 else rng.uniform(0, 6.283), rng.uniform(18, 38) if k < 13 else rng.uniform(8, 17), rng.uniform(0, .04), rng.uniform(0, 6)) for k in range(24)]; em = [(math.pi + rng.uniform(-1.2, 1.2), rng.uniform(70, 240), rng.uniform(.16, .42)) for _ in range(38)]; yy, xx = np.mgrid[0:H, 0:W]
    for i in range(n):
        t = i / 60; v = np.zeros((H, W))
        for an, ln, late, sd in lk:
            q = (t + .02 - late) / .32
            if 0 < q < 1: g = min(1, q / .16); d = 4 + 26 * max(0, q - .2); tongue(v, px + d * math.cos(an), py + d * math.sin(an), an, ln * g * (1 - max(0, q - .5)), 2.9, 12 * t, sd, 4.6 * (1 - q * .8), .35, max(0, q - .35) * 1.4, .7)
        a = umbra(np.clip(v / 5.2, 0, .62), E, vein=False); a[(v > 3.6) & (t < .07)] = (*E[4], 255); th = np.arctan2(yy + .5 - py, xx + .5 - px); r = np.hypot(xx + .5 - px, yy + .5 - py); g = min(1, (t + .025) / .05) * (1 - max(0, t - .06) / .12)
        if g > .05: R = g * (6 + 2.2 * np.sin(3 * th + 1) + 2.0 * np.sin(7 * th + 2 + 9 * t)); a[r < R + 1.3] = (*E[5 if t < .05 else 4], 255); a[(r < R - .6) & (t > .02)] = (*UMBRA, 255)
        for an, sp, life in em:
            q = t / life
            if q < 1 and i: d = sp * t * (1 - .45 * q); put(a, px + d * math.cos(an), py + d * math.sin(an) + 60 * t * t, E[5 - min(3, int(4 * q))])
        fr.append(F(a))
    fk.save(OUT, "sun_burst", fr, 60, (px, py))


def nova() -> None:
    """The sword wearing the eclipse: the night runs out of the guard and past the steel as one long blade, thin fire on both edges, strands of it streaming off the point."""
    n = 20; W, H, ox, oy = 128, 116, -72, 60; fr = []; a0, b0 = np.array([34.5, 86.5]), np.array([-5.2, 121.2]); u = (b0 - a0) / np.linalg.norm(b0 - a0); s = np.array([-u[1], u[0]]); L = 88.0; yy, xx = np.mgrid[0:H, 0:W]; d = np.stack([xx + .5 + ox - a0[0], yy + .5 + oy - a0[1]], -1); al, ac = d @ u, d @ s
    rng = np.random.default_rng(9); lk = [(rng.uniform(.1, .8), k, rng.uniform(13, 26), rng.uniform(0, 1), rng.uniform(0, 6)) for k in (-1, 1) for _ in range(8)]
    for i in range(n):
        T = 2 * math.pi * i / n; v = np.zeros((H, W)); half = 8.0 * np.clip((L - al) / L, 0, 1) ** .62 * np.clip((al + 1) / 11, .34, 1) + .5 * np.sin(al * .55 - 2 * T); bend = 1.8 * np.sin(al * .045) * (al / L)
        for f, k, ln, ph, sd in lk:
            z = (i / n + ph) % 1; q = f * L + 12 * z; p = a0 + u * q + s * k * (7.8 * max(0, 1 - q / L) ** .62 + .6); g = math.sin(math.pi * z) ** .6; an = math.atan2(*(u * .96 + s * k * .22)[::-1]); tongue(v, p[0] - ox, p[1] - oy, an, ln * g, 1.5, 2 * T, sd, 2.4, .25, max(0, z - .6), .7)
        a = np.zeros((H, W, 4), np.uint8); a[v > 0] = (*E[1], 255); a[v > 1.4] = (*E[2], 255); a[v > 2.8] = (*E[3], 255); body = (al > 0) & (al < L) & (np.abs(ac - bend) < half); a[body] = (*E[4], 255); a[body & (np.abs(ac - bend) > half - .5) & (np.sin(al * .35 - 2 * T) > .1)] = (*E[5], 255); a[body & (np.abs(ac - bend) < half - 1.0)] = (*UMBRA, 255); a[body & (np.abs(ac - bend) < .5) & (al < L * .72) & (np.sin(al * .28 - 3 * T) > .1)] = (*E[2], 255)
        fr.append(F(a))
    fk.save(OUT, "nova", fr, 24, (38.0 - ox, 84.0 - oy), True)


def black_dawn() -> None:
    """Behind the hero the sun he poured into the sword comes up out of the stones, black, a thin white-hot rim and a tall crown of dark fire; it hangs while the light of the place runs into it, and falls in on itself."""
    W, H, px, py, n = 164, 150, 82, 138, 50; fr = []; rng = np.random.default_rng(14); lk = [(-math.pi + (j + .5 + rng.uniform(-.3, .3)) * math.pi / 25, rng.uniform(26, 46) if j % 3 == 0 else rng.uniform(10, 22), rng.uniform(0, .08), rng.uniform(0, 6)) for j in range(25)]; em = [(rng.uniform(-math.pi, 0), rng.uniform(90, 250), rng.uniform(.3, .7)) for _ in range(60)]; yy, xx = np.mgrid[0:H, 0:W]; th = np.arctan2(yy - py, xx - px)
    rb = [(rng.uniform(.16, .4), rng.uniform(-math.pi, 0), rng.uniform(66, 100), rng.uniform(-.8, .8), rng.uniform(.3, .45)) for _ in range(22)]
    for i in range(n):
        t = i / 60; up = min(1, (t + .03) / .075) ** .5; shut = max(0, (t - .36) / .2); R = 50 * up * (1 + .03 * min(1, t / .3)) * (1 - min(1, shut) ** 2.2); cy = py - 12; v = np.zeros((H, W))
        if R > 1:
            for an, ln, late, sd in lk:
                q = (t - late) / .58
                if 0 < q < 1: g = min(1, q / .22) * (1 - .6 * min(1, shut)); tongue(v, px + R * math.cos(an), cy + R * math.sin(an) * .98, an, ln * g, 3.4, 10 * t, sd, 4.8 - 1.6 * q, .5, max(0, q - .5) * 1.5, .8)
        a = umbra(np.clip(v / 6.5, 0, .5), E, vein=False); r = np.hypot(xx + .5 - px, yy + .5 - cy) + .7 * np.sin(7 * th + 20 * t) + .5 * np.sin(12 * th - 16 * t)
        if R > 1:
            for k, c in ((2.6, E[3]), (1.8, E[4]), (.9, E[5])): a[r < R + k] = (*c, 255)
            a[r < R] = (*UMBRA, 255)
        for s0, an, r0, tw, ln in rb:
            h = (t - s0) / .26
            for k in range(110):
                q = h - k / 110 * ln
                if not 0 < q < 1: continue
                rr = max(4., R) + (r0 - max(4., R)) * (1 - q ** 1.7); g = an + tw * q ** 1.5; f = k / 110
                for d in (0, .6) if f < .5 else (0,): put(a, px + rr * math.cos(g) - d * math.sin(g), cy + rr * math.sin(g) + d * math.cos(g), PALE[2] if f < .28 else PALE[1] if f < .62 else PALE[0])
        for an, sp, life in em:
            q = t / life
            if 0 < q < 1: k = sp * t * (1 - .6 * q) * (1 - min(1, shut)) + 8; put(a, px + k * math.cos(an), py + k * math.sin(an), E[5 - min(3, int(4 * q))])
        a[py + 2:] = 0; fr.append(F(a))
    fk.save(OUT, "black_dawn", fr, 60, (px, py))


def night_rift() -> None:
    W, H, px, py, n = 116, 64, 58, 54, 56; fr = []; rng = np.random.default_rng(23); cr = []
    for sx, ln in ((-1, 52), (1, 46), (-1, 30), (1, 26)):
        x, y, pts = 0.0, 0.0, []
        sl = rng.uniform(-.05, .16)
        for k in range(ln): x += sx; y += sl + rng.choice([-1, 0, 0, 0, 1]) * .8; y = min(7, max(-3, y)); pts.append((x, y))
        cr.append(pts)
    sl = [(rng.uniform(-26, 26), rng.uniform(-90, 90), rng.uniform(80, 210), rng.integers(1, 5), rng.uniform(.4, .8)) for _ in range(26)]; lk = [(rng.uniform(-44, 40), rng.uniform(7, 18), rng.uniform(0, .1), rng.uniform(0, 6)) for _ in range(18)]
    for i in range(n):
        t = i / 60; v = np.zeros((H, W))
        for x, ln, late, sd in lk:
            q = (t - late - abs(x) / 900) / .55
            if 0 < q < 1: tongue(v, px + x, py + 1, -math.pi / 2 + .2 * math.sin(sd), ln * min(1, q / .2), 1.9, 13 * t, sd, 3.6 - 2 * q, .3, max(0, q - .4) * 1.5, .7)
        a = fire(v); cool = max(0, (t - .55) / .35)
        for pts in cr:
            for k, (x, y) in enumerate(pts):
                f = k / len(pts)
                if f > min(1, (t + .017) / .07) or f > 1 - cool: continue
                w = 2.2 * (1 - f) + .4
                for d in np.arange(-w, w + .1, .5): put(a, px + x, py + y + d * .6, BLACK if abs(d) < w * .55 else E[max(1, int(5 - 5.5 * t - 2 * f))])
        for x, vx, vy, sz, life in sl:
            if not .017 < t < life: continue
            xx, yy = px + x + vx * t, py - vy * t + 270 * t * t
            if yy > py + 3: continue
            for k in range(sz):
                for j in range(1 + sz // 3): put(a, xx + k, yy + j, STONE[2 if j == 0 else 1])
                put(a, xx + k, yy + 1 + sz // 3, STONE[0])
        fr.append(F(a))
    fk.save(OUT, "night_rift", fr, 60, (px, py))


if __name__ == "__main__":
    trail(RIG, OUT, "night_fall", "atk_eclipse_3", [("sword_tip", 1.5, 0.3)], -0.07, 0.04, 0.07, 0.34, (150, 200), (112, 186), 5, climb=9, sparks=70, dark=True, smooth=22)
    for f in (sun_blade, sun_drink, sun_burst, nova, black_dawn, night_rift): f()
