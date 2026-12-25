"""Vanguard Cut and Pierce: python -I atk_vanguard.py <out dir> [rig dir]   (cells of 4.96 pt)
  cut_fall  the first trail     fall_bite  its gash across the hero     slam_stones  the point goes into the floor
  claw_drive  the air behind the thrusting claw     claw_pierce  the talons come out of the hero's back     step_dust  a sabaton comes down"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit as fk  # noqa: E402
from rigtrail import EMBER, F, UMBRA, Rig, trail, umbra  # noqa: E402

OUT = Path(sys.argv[1]); HERE = Path(__file__).resolve(); RIG = Rig(next(p for p in HERE.parents if (p / "project.godot").exists()) / "assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
E = EMBER; STONE = [(30, 32, 38), (64, 68, 74), (112, 118, 124)]


def put(a, x, y, c) -> None:
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)


def fall_bite() -> None:
    """A gash from high right to low left: a slit of black that opens in one frame, its lips burning; threads of light are drawn into it; it shuts from the ends and spits its embers out."""
    W, H, px, py, n = 72, 72, 36, 36, 26; rng = np.random.default_rng(2); fr = []; em = [(rng.uniform(-1, 1), rng.uniform(30, 130), rng.uniform(-1.0, .6), rng.uniform(.12, .36)) for _ in range(30)]; yy, xx = np.mgrid[0:H, 0:W]; an = math.radians(128)
    X, Y = xx + .5 - px, yy + .5 - py; u, w = X * math.cos(an) + Y * math.sin(an), -X * math.sin(an) + Y * math.cos(an); jag = .8 * np.sin(u * .9) + .6 * np.sin(u * .41 + 2); thr = [(rng.uniform(-22, 22), rng.choice((-1, 1)) * rng.uniform(16, 27), rng.uniform(5, 10)) for _ in range(12)]
    for i in range(n):
        t = i / 60; g = min(1., (t + .017) / .04); die = max(0., (t - .09) / .25); L = 33 * g * (1 - .45 * die); prof = np.clip(1 - np.abs(u / L), 0, 1) ** .9; wd = 4.6 * g * (1 - die) * prof; d = np.abs(w - 3 * (1 - (u / 33) ** 2) - jag * prof); v = np.zeros((H, W))
        m = d < wd + .5 + .9 * prof; m &= np.abs(u) < L; v[m] = .5; a = umbra(v, vein=False) if m.any() else np.zeros((H, W, 4), np.uint8); rim = m & (d > wd - .55); a[rim] = (*E[5 if t < .06 else 4 if t < .13 else 3], 255); a[rim & (prof < .35)] = (*E[3 if t < .13 else 2], 255)
        if t < .16:
            q = t / .16
            for u0, s0, ln in thr:
                for k in np.arange(0, ln, .6):
                    z = s0 * (1 - q ** 1.4) + math.copysign(k + 2, s0); x, y = px + u0 * (1 - .3 * q) * math.cos(an) - z * math.sin(an), py + u0 * (1 - .3 * q) * math.sin(an) + z * math.cos(an); put(a, x, y, E[max(1, int(4 - 3 * k / ln))])
        for u0, sp, da, life in em:
            q = (t - .03) / life
            if not 0 < q < 1: continue
            tt = t - .03; g0 = an + da; x, y = px + 27 * u0 * math.cos(an) + sp * tt * math.cos(g0), py + 27 * u0 * math.sin(an) + sp * tt * math.sin(g0) + 70 * tt * tt; c = E[5 - min(3, int(4 * q))]; put(a, x, y, c); q < .4 and put(a, x - math.cos(g0), y - math.sin(g0), c)
        fr.append(F(a))
    fk.save(OUT, "fall_bite", fr, 60, (px, py))


def slam_stones() -> None:
    """The point goes on into the floor: black cracks run out flat with fire in them, slabs jump, splinters fly ahead of the cut (to the left)."""
    W, H, px, py, n = 92, 52, 50, 44, 40; rng = np.random.default_rng(31); fr = []; arms = []
    for a0, L in ((-3.05, 40), (-.1, 30), (2.8, 26), (.4, 18), (-2.5, 14), (1.9, 8)):
        x, y, pts = 0., 0., []
        for k in range(L): h = a0 + rng.choice((-.9, -.3, .3, .9)); x += math.cos(h); y += .34 * math.sin(h); pts.append((x, y))
        arms.append(pts)
    st = [(rng.uniform(-150, 60), rng.uniform(60, 190), int(rng.integers(2, 5)), rng.uniform(.35, .62)) for _ in range(12)]; em = [(rng.uniform(-120, 60), rng.uniform(50, 190), rng.uniform(.2, .6)) for _ in range(22)]; teeth = [(-19, 8, -.8), (-11, 12, -.55), (-4, 7, -.2), (6, 9, .35), (13, 6, .6)]
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8); g = min(1., (t + .02) / .07); die = max(0., (t - .32) / .33)
        for pts in arms:
            for k, (x, y) in enumerate(pts[:max(1, int(len(pts) * g))]):
                z = k / len(pts)
                if z > 1.2 - 1.3 * die: continue
                h = 5.6 - 7 * t - 2.6 * z; put(a, px + x, py + y, UMBRA); put(a, px + x, py + y + 1, UMBRA); h > .6 and put(a, px + x, py + y - 1, E[min(5, int(h))])
        if t < .34:
            for x0, h0, lean in teeth:
                h = h0 * min(1, (t + .02) / .05) * (1 if t < .14 else 1 - (t - .14) / .2)
                for q in range(int(h)):
                    wd = 2.4 * (1 - q / h0)
                    for k in np.arange(-wd, wd + .1): put(a, px + x0 + lean * q + k, py - q, STONE[2] if k < -wd + 1 else STONE[1] if k < 0 else STONE[0])
        for vx, vy, sz, life in st:
            if t < life:
                x, y = px + vx * t, py - 3 - vy * t + 330 * t * t
                for k in range(sz): put(a, x + k, y + (k + i // 4) % 2, STONE[2 if k == 0 else 1]); put(a, x + k, y + 1 + (k + i // 4) % 2, STONE[0])
        for vx, vy, life in em:
            if t < life: put(a, px + vx * t * (1 - .5 * t), py - 2 - vy * t + 200 * t * t, E[5 - min(4, int(5 * t / life))])
        fr.append(F(a))
    fk.save(OUT, "slam_stones", fr, 60, (px, py))


DEVIL = [(20, 9, 26), (66, 22, 80), (126, 36, 112), (212, 46, 62), (255, 124, 74), (255, 220, 180)]   # the claw: violet flesh, red veins


def claw_drive() -> None:
    """The air the claw goes through: a few thin threads torn out behind the hand. Pivot = the claw at the hit."""
    W, H, px, py, n = 104, 40, 12, 20, 15; fr = []; th = [(-9, 6, 30, 0), (-5, 16, 52, .012), (0, 10, 64, 0), (4, 22, 44, .02), (8, 8, 34, .008)]
    for i in range(n):
        t = i / 60 - .05; a = np.zeros((H, W, 4), np.uint8); head = 60 * max(0., -t / .05) ** 1.3
        for y0, x0, L, dl in th:
            q = max(0., (t - dl) / .15)
            if q >= 1: continue
            for k in np.arange(0, L * min(1., (t + .066) / .05) * (1 - q), 1):
                x, y = px + head + x0 + k + 26 * q, py + y0 + 1.6 * math.sin(k * .09 + y0); put(a, x, y, DEVIL[max(1, int(4.6 - 3.6 * k / L - 1.6 * q))]); put(a, x, y + 1, UMBRA) if k < L * .55 else None
        fr.append(F(a))
    fk.save(OUT, "claw_drive", fr, 60, (px, py))


def claw_pierce() -> None:
    """Out of the hero's back: five long black talons of the claw's own dark, apart from each other, hooked, a red vein down each, their rims burning; light runs in along them. They stand a moment, turn with
    the wrist and are torn back. The breast shows a small torn star. Pivot = the middle of his chest."""
    W, H, px, py, n = 132, 100, 88, 50, 26; rng = np.random.default_rng(23); fr = []; yy, xx = np.mgrid[0:H, 0:W]; X, Y = xx + .5 - px, yy + .5 - py
    sp = [(-.60, 44, 2.5, .012, -9), (-.29, 62, 3.1, .004, -5), (.0, 72, 3.6, .0, 0), (.29, 60, 3.1, .006, 5), (.62, 40, 2.4, .014, 9)]; thr = [(rng.uniform(0, 6.28), rng.uniform(30, 46), rng.uniform(6, 13)) for _ in range(13)]; em = [(rng.uniform(-.7, .7), rng.uniform(90, 280), rng.uniform(.14, .38)) for _ in range(34)]
    for i in range(n):
        t = i / 60; v = np.zeros((H, W)); vein = np.zeros((H, W), bool); back = max(0., (t - .13) / .15)
        if back < 1:
            for an, L, w0, dl, y0 in sp:
                g = min(1., max(0., (t - dl + .02) / .035)); g = 1 - (1 - g) ** 2; ln = L * g * (1 - back ** 1.5); a0 = an + .2 * max(0., min(1., (t - .06) / .09)); ux, uy = -math.cos(a0), math.sin(a0); u, w = X * ux + (Y - y0 * .5) * uy, -X * uy + (Y - y0 * .5) * ux
                f = np.clip(u / max(1., ln), 0, 1); hook = -6.0 * f ** 2.2 * (1 if an >= 0 else -1); wd = w0 * (1 - f) ** .62 * (1 + .14 * np.sin(u * .5 + an * 20)); m = (u > 9) & (u < ln) & (np.abs(w - hook) < wd + .35); v[m] = np.maximum(v[m], np.clip(.60 - .40 * f - .4 * back, .03, 1)[m]); vein |= m & (np.abs(w - hook) < .5) & (f < .8) & (np.sin(u * .35 - 30 * t) > -.5)
        a = umbra(v, DEVIL, vein=False); a[vein & (a[..., 0] < 20)] = (*DEVIL[3 if t < .1 else 2], 255)
        if t < .13:
            r = np.hypot(X, Y); th = np.arctan2(Y, X); R = (11 * min(1, (t + .03) / .04)) * (1 - t / .14) * (1 + .5 * np.sin(5 * th + 1) + .28 * np.sin(11 * th)); m = r < R; a[m] = (*DEVIL[5 if t < .035 else 4], 255); a[r < R * .6] = (*UMBRA, 255)
        if t < .17:
            q = t / .17
            for a1, r0, ln in thr:
                for k in np.arange(0, ln, .6): rr = r0 * (1 - q ** 1.5) + k + 3; put(a, px + rr * math.cos(a1 + .8 * q), py + .8 * rr * math.sin(a1 + .8 * q), DEVIL[max(1, int(4.4 - 3.4 * k / ln))])
        for a1, vel, life in em:
            q = t / life
            if q < 1: x, y = px - 26 - vel * t * (1 - .4 * t) * math.cos(a1), py + vel * t * math.sin(a1) + 90 * t * t; c = DEVIL[5 - min(3, int(4 * q))]; put(a, x, y, c); put(a, x + 1, y, c) if q < .5 else None
        fr.append(F(a))
    fk.save(OUT, "claw_pierce", fr, 60, (px, py))


def step_dust() -> None:
    W, H, px, py, n = 40, 14, 20, 11, 22; rng = np.random.default_rng(6); fr = []; pf = [(s * rng.uniform(3, 15), rng.uniform(1, 5), rng.uniform(1.4, 2.8), rng.uniform(.22, .36)) for s in (-1, 1) for _ in range(6)]; yy, xx = np.mgrid[0:H, 0:W]; noise = rng.random((H, W))
    for i in range(n):
        t = i / 60; a = np.zeros((H, W, 4), np.uint8)
        for dx, dy, r, life in pf:
            q = t / life
            if q >= 1: continue
            e = 1 - (1 - q) ** 2; m = (((xx + .5 - px - dx * e) / 1.4) ** 2 + (yy + .5 - py + dy * e) ** 2 < (r * (.6 + .5 * e)) ** 2) & (noise >= q * q) & (yy <= py); a[m] = (*STONE[1], 255); a[m & (yy + .5 < py - dy * e)] = (*STONE[2], 255)
        fr.append(F(a))
    fk.save(OUT, "step_dust", fr, 60, (px, py))


trail(RIG, OUT, "cut_fall", "atk_vanguard_1", [("sword_tip", 1.04, 0.42)], -0.1, 0.06, 0.1, 0.24, (124, 164), (88, 150), 5, climb=5, dark=True, sparks=34)
for f in (fall_bite, slam_stones, claw_drive, claw_pierce, step_dust): f()
