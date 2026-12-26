"""Shoot Down the Sun since Task 20.183: python -I sunfall.py <vfx dir> <source dir> <rig dir> [names]   4.96 pt a cell, pivot = the hero's stand unless said; T = 0 is the first blow (the others .45, 1.05, 2.2)
  deadsun_hang  behind the fighters: ash gathers high between them into a dead sun, fire runs round its rim, his three arrows tear across it (30 fps, from T = -1.60)
  deadsun_fall  its heart has been shot into the hero: it is dragged after it, comes down on the place where he stands and breaks (60 fps, from T = 2.01, the moment he lets go)
  deadsun_struck  in front of the hero when it lands on him     ember_heart  that last arrow, the ring of his chest on its point (pivot = the point)
  ember_fall    an arrow straight out of the sky: it flies for 0.27 s, stands in the stone, glows and crumbles (upright; pivot = the point)     ember_pinned  in front of the hero it went through"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "rig/tools")]
import cinder as cd  # noqa: E402
from cinder import ASH1, ASH2, COAL, DEEP, FIRE, GOLD, HOT, LONG, RED, SOOT, WHITE, Ash, Coals, Cracks, Pic, burst, field, grit, shaft, sparks, spray, ss, streak  # noqa: E402

HANG, R = (66., -92.), 30.; FALL_TO = (3., -31.); SPEED = 715.   # his arrows into the sky, cells a second
SHOTS = (-1.03, -.75, -.41); MUZ = ((101., -69.), (103., -69.), (106., -82.)); UP = (-.669, -.743); BLACK = (9, 6, 9)


def sun(f, cx, cy, r, t, fire=1.0, born=1.0, wind=(0., 0.), torn=0.0, ring=None, seed=0):
    """A sun that has died: a crust of black with glowing seams, and round it a corona that still burns. born 0..1: how much ash has come together; ring: how far (0..1) the fire has run round from below; wind: the way it moves."""
    X, Y = f.x - cx, f.y - cy; d = np.hypot(X, Y); ux, uy = X / np.maximum(d, .1), Y / np.maximum(d, .1); o = d - r; blow = np.clip(1 - (ux * wind[0] + uy * wind[1]), .35, 3.2)
    L = (4.5 + 11 * field(21 + seed, ux * 13 + 40, uy * 13 + t * 7, 3.1) ** 1.6) * fire * blow; n = field(22 + seed, ux * 27 + 50, uy * 27 + (o - 46 * t) * .8, 3.6); v = 1 - o / np.maximum(L, .1) + (n - .5) * 1.0
    lit = np.ones_like(d, bool) if ring is None else (np.abs(np.arctan2(ux, uy)) / math.pi < ring)
    for lim, c in ((.12, DEEP), (.30, RED), (.52, FIRE), (.80, GOLD), (1.08, WHITE)): f.put((o > -1) & (v > lim) & lit & (fire > .02), c)
    disc = (d < r) & (field(5, X, Y + 9 * t, 5.) * .75 + grit(X + 90, Y + 90) * .25 < born * 1.1 - .05); f.put(disc, BLACK); s = np.abs(field(7 + seed, X, Y, 8.5) - .5); s2 = np.abs(field(9 + seed, X, Y, 4.4) - .5); w = .016 + .05 * torn
    f.put(disc & (field(11, X, Y, 6.) > .60), COAL); f.put(disc & (s < w) & (d > r * .25 * (1 - torn)), DEEP); f.put(disc & (s < w * .55) & (d > r * .5 * (1 - torn)), RED)
    if torn > .15: f.put(disc & (s2 < w * .6), RED); f.put(disc & (s < w * .4 * torn), GOLD); f.put(disc & (s2 < w * .25 * torn), FIRE)
    rim = disc & (d > r - 1.7) & lit & (fire > .02); f.put(rim, GOLD); f.put(rim & (d > r - .9), WHITE); f.put(rim & (field(13, ux * 20 + 30, uy * 20 + t * 9, 3.) > .62), HOT)


def gash(f, cx, cy, k, age, r=R):
    """Where his arrow went across it: a cut that burns, and bleeds coals."""
    if age < 0: return
    mx, my = MUZ[k]; c = (HANG[0] - mx) * UP[0] + (HANG[1] - my) * UP[1]; p = (mx + UP[0] * c - HANG[0], my + UP[1] * c - HANG[1]); half = math.sqrt(max(0, r * r - p[0] ** 2 - p[1] ** 2)); X, Y = f.x - cx - p[0], f.y - cy - p[1]; u = X * UP[0] + Y * UP[1]; v = -X * UP[1] + Y * UP[0]; run = -half + SPEED * age
    j = (field(31 + k, u, u * 0, 3.) - .5) * 3.2; w = (2.3 * np.clip(1 - (u / half) ** 2, 0, 1) ** .5 + .3) * (.55 + .45 * math.exp(-age * 5)); on = (np.abs(u) < half) & (u < run) & (np.hypot(f.x - cx, f.y - cy) < r); h = math.exp(-age * 1.1); f.put(on & (np.abs(v - j) < w), RED); f.put(on & (np.abs(v - j) < w * .66), FIRE if h > .3 else RED); f.put(on & (np.abs(v - j) < w * .36), GOLD if h > .25 else FIRE); f.put(on & (np.abs(v - j) < w * .2) & (h > .55), HOT)


def meet(k): c = (HANG[0] - MUZ[k][0]) * UP[0] + (HANG[1] - MUZ[k][1]) * UP[1]; p = math.hypot(MUZ[k][0] + UP[0] * c - HANG[0], MUZ[k][1] + UP[1] * c - HANG[1]); return SHOTS[k] + (c - math.sqrt(max(0, R * R - p * p))) / SPEED
def shake(t, a): return a * math.sin(t * 71), a * .7 * math.sin(t * 93 + 1)


def hang():
    W, H, px, py = 140, 164, 6, 160; fr = []; rng = np.random.default_rng(17); drips = []; sp = []
    for k in range(3):
        t0 = meet(k); mx, my = MUZ[k]; c = (HANG[0] - mx) * UP[0] + (HANG[1] - my) * UP[1]; hx, hy = mx + UP[0] * c, my + UP[1] * c; drips.append((t0, Coals(rng, 7, hx, hy + 6, 1.6, .5, (10, 60), 10, (1, 3), life=(.5, .9), g=260.))); sp.append((t0, spray(rng, 12, hx + 18, hy + 20, -.8, .7, (60, 260), (.12, .36)) + spray(rng, 14, hx - 16, hy - 18, 3.9, .5, (90, 300), (.12, .4), .05)))
    dust = [(rng.uniform(0, 6.283), rng.uniform(44, 74), rng.uniform(0, .35), int(rng.integers(0, 3))) for _ in range(150)]
    for i in range(int(4.3 * 30)):
        T = i / 30 - 1.60; f = Pic(W, H, px, py); born = ss(T, -1.60, -1.12); ring = ss(T, -1.30, -.98); tear = ss(T, 1.25, 2.0); jx, jy = shake(T, .8 * tear) if T > 1.2 else (0, 0); cx, cy = HANG[0] + jx, HANG[1] + jy + 1.2 * math.sin(T * 1.6)
        for a, r0, late, c in dust:   # ash drawn together out of the air
            q = (T + 1.60 - late) / .42
            if 0 < q < 1: rr = r0 * (1 - q ** 1.7) + 12 * q; aa = a + 1.7 * q; f.dot(cx + math.cos(aa) * rr, cy + math.sin(aa) * rr * .9, (SOOT, ASH1, SOOT)[c]); f.dot(cx + math.cos(aa - .05) * rr, cy + math.sin(aa - .05) * rr * .9, SOOT)
        sun(f, cx, cy, R, T + 3, (.35 + .65 * ss(T, -1.05, -.5) + .5 * tear) * ss(ring, 0, .2), born, (0, 0), .75 * tear, None if ring >= 1 else ring)
        for k in range(3): gash(f, cx, cy, k, T - meet(k)); drips[k][1].draw(f, T - drips[k][0]); sparks(f, sp[k][1], T - sp[k][0], 200)
        fr.append(f)
    cd.out("deadsun_hang", fr, fps=30)


class Plates:
    """Pieces of the crust: black slabs with one burning edge, turning over, falling, breaking on the stone."""
    def __init__(self, rng, n, x, y, v, up=.0):
        self.P = []
        for k in range(n):
            a = rng.uniform(0, 6.283); r = rng.uniform(0, 20); m = int(rng.integers(4, 7)); z = rng.uniform(2.6, 7.5); an = np.sort(rng.uniform(0, 6.283, m)); sp = rng.uniform(*v) * (1.25 - z / 12); self.P.append((x + math.cos(a) * r, y + math.sin(a) * r, math.cos(a) * sp, math.sin(a) * sp * .8 - up * rng.uniform(.4, 1.2), an, z * rng.uniform(.65, 1.1, m), rng.uniform(-9, 9), rng.uniform(.6, 1.15), int(rng.integers(0, m))))

    def draw(self, f, t, floor=1., g=560.):
        for x, y, vx, vy, an, rr, w, life, e in self.P:
            if not 0 <= t < life: continue
            X, Y = x + vx * t * (1 - .3 * t), y + vy * t + .5 * g * t * t; land = Y > floor - 2; Y = min(Y, floor - 2); a = an + w * (t if not land else min(t, .5)); pts = [(X + math.cos(q) * r + f.px, Y + math.sin(q) * r * (1 if not land else .6) + f.py) for q, r in zip(a, rr * (1 - .5 * max(0, t / life - .6)))]
            m = Image.new("L", (f.w, f.h)); d = ImageDraw.Draw(m); d.polygon(pts, fill=1); M = np.asarray(m) > 0; f.put(M, COAL); f.put(M & (grit(f.x - X + 60, f.y - Y + 60) > .8), SOOT); k = t / life; c = (WHITE, GOLD, FIRE, RED, DEEP)[min(4, int(k * 6))]; n = len(pts)
            for q in range(2): (x0, y0), (x1, y1) = pts[(e + q) % n], pts[(e + q + 1) % n]; f.line(x0 - f.px, y0 - f.py, x1 - f.px, y1 - f.py, (c,))


def fall():
    W, H, px, py = 226, 166, 104, 160; fr = []; rng = np.random.default_rng(29); LAND = .255; pl = Plates(rng, 34, FALL_TO[0], FALL_TO[1], (70, 330), 120); co = [Coals(rng, 40, FALL_TO[0], FALL_TO[1], -1.57, 1.2, (80, 360), 0, (1, 4), LAND, (.5, 1.0))]; S = spray(rng, 60, FALL_TO[0], FALL_TO[1] + 8, -1.57, 1.3, (160, 620), (.15, .55), LAND)
    ash = [Ash(rng, 150, FALL_TO[0], -26, 18, (0, -60), LAND + .02, (.5, 1.15), -14), Ash(rng, 60, -40, -6, 10, (-120, -20), LAND + .05, (.4, .9)), Ash(rng, 60, 46, -6, 10, (120, -20), LAND + .05, (.4, .9))]; cr = Cracks(rng, 11, 46, FALL_TO[0], 1, .09); waves = [(s * (22 + 17 * k), .025 + .03 * k, 10 - 1.1 * k, 60 + 3 * k + (s > 0)) for s in (-1, 1) for k in range(5)]
    for i in range(92):
        t = i / 60; f = Pic(W, H, px, py); q = np.clip((t - .07) / (LAND - .07), 0, 1); u = q * q * (.6 + .4 * q); jx, jy = shake(t + 2, 1.4 * (1 - q)); cx, cy = HANG[0] + (FALL_TO[0] - HANG[0]) * u + jx, HANG[1] + (FALL_TO[1] - HANG[1]) * u + jy; s = t - LAND
        if s < 0:
            v = 2 * q; wind = (-.62 * v, .60 * v); sun(f, cx, cy, R, t + 6.6, 1.5 + .6 * q, 1., wind, .75 + .25 * q); [gash(f, cx, cy, k, 1.2 + t) for k in range(3)]
            tip = 88 - (88 - 18) * min(1, t / .19); ax, ay = tip + 40, -46 + 8 * (88 - tip) / 70   # the cord of fire between its heart, on the arrow, and the hole it was torn out of
            if t < .17: n = int(math.hypot(ax - cx, ay - cy) * 1.4); [f.dot(ax + (cx - ax) * j / n, ay + (cy - ay) * j / n + d, c) for j in range(n) for d, c in ((1, RED), (0, HOT if (j + i * 9) % 17 < 5 else GOLD)) if math.hypot(ax + (cx - ax) * j / n - cx, ay + (cy - ay) * j / n - cy) > 3]
        else:
            if s < .5: cr.draw(f, min(1, s / .07) * 1.4, 1.0 * (1 - ss(s, .12, .5)) + .05)
            for a in ash: a.draw(f, t)
            for x, late, r, sd in waves: burst(f, x, -4, r, s - late, sd, .40, (np.sign(x) * 12, -3), 1.7)
            burst(f, FALL_TO[0], FALL_TO[1] + 4, 37, s, 41, .62, (0, -12), 1.12)
            if s < .034: X, Y = f.x - FALL_TO[0], f.y - FALL_TO[1]; d = np.hypot(X, Y) + (field(41, f.x + 90, f.y + 150, 6.) - .5) * 26; k = s >= .016; f.put(d < R + 6, FIRE); f.put(d < R + 1, GOLD); f.put(d < R - 5, WHITE if k else HOT)   # it splits: the light inside comes out through the torn crust
            pl.draw(f, s); sparks(f, S, t); [c.draw(f, t) for c in co]
        f.a[py + 2:] = 0; fr.append(f)
    cd.out("deadsun_fall", fr)


def struck():
    rng = np.random.default_rng(51); fr = []; cr = Cracks(rng, 10, 20, 0, 0, 1.3); S = spray(rng, 34, 0, 0, -1.57, 1.7, (120, 460), (.14, .5)); co = Coals(rng, 16, 0, 0, -1.57, 1.0, (60, 240), size=(1, 4)); ash = Ash(rng, 40, 0, 4, 9, (0, -20), .05, (.4, 1.), -8)
    for i in range(66):
        t = i / 60; f = Pic(140, 110, 70, 66); ash.draw(f, t)
        if t < .6: cr.draw(f, min(1, t / .06) * 1.4, 1.1 * (1 - ss(t, .1, .6)))
        burst(f, 0, 14, 13, t - .02, 9, .34, (0, 4), 1.5); sparks(f, S, t); co.draw(f, t); fr.append(f)
    cd.out("deadsun_struck", fr)


def heart():
    fr = []
    for i in range(24):
        f = Pic(160, 30, 9, 15); far = 50 + 6.2 * i
        if far > 54: streak(f, 0, 0, math.pi, 40, min(far, 146), i, 2.)
        shaft(f, 0, 0, math.pi, LONG, .7 + .06 * math.sin(i * 1.57)); d = np.hypot(f.x - 2, f.y) + (field(3, f.x + 40, f.y + 40 + i * 3, 2.6) - .5) * 2.6; f.put(d < 8.2, RED); f.put(d < 7, FIRE); f.put(d < 5.9, GOLD); f.put(d < 4.9, HOT); f.put(np.hypot(f.x - 2, f.y) < 3.7, BLACK); fr.append(f)
    cd.out("ember_heart", fr)


def drop():
    rng = np.random.default_rng(61); fr = []; LAND = 16; S = spray(rng, 12, 0, -2, -1.57, .8, (70, 260), (.1, .3), LAND / 60); chips = Coals(rng, 5, 0, -2, -1.57, .7, (60, 150), 0, (1, 2), LAND / 60, (.25, .5)); B = LAND / 60 + .25; co = Coals(rng, 13, 0, -22, -1.57, 1.5, (15, 90), 0, (1, 3), B, (.35, .6)); co2 = Coals(rng, 8, 0, -40, -1.57, 1.5, (15, 80), 0, (1, 3), B, (.4, .65)); ash = Ash(rng, 40, 0, -26, 5, (10, -20), B, (.35, .7), 4); ash.P = [(b, x, y - rng.uniform(-14, 18), *r) for b, x, y, *r in ash.P]
    for i in range(68):
        t = i / 60; s = t - LAND / 60; f = Pic(64, 178, 32, 170); ash.draw(f, t)
        if s < 0: streak(f, 0, 0, math.pi / 2, 40, 164, i, 1.7); shaft(f, 0, 0, math.pi / 2, LONG, .34 + .06 * math.sin(i * 1.57))
        elif t < B:
            tail = 164 - 36 * (i - LAND)
            if tail > 54: streak(f, 0, 0, math.pi / 2, 40, tail, i, 1.7)
            shaft(f, .4, 3, math.pi / 2 + .05 * math.exp(-s * 11) * math.sin(s * 100), LONG, .34 + .9 * ss(s, .03, .25), None, 0, (.07, 1))
        if t >= B: burst(f, 0, -24, 7, t - B, 12, .30, (0, 4), .8); burst(f, 0, -38, 5, t - B - .02, 14, .28, (2, 4), .8)
        sparks(f, S, t); chips.draw(f, t); co.draw(f, t); co2.draw(f, t); f.a[172:] = 0; fr.append(f)
    cd.out("ember_fall", fr)


def pinned():
    rng = np.random.default_rng(71); fr = []; cr = Cracks(rng, 6, 12, 0, -4, 1.5); S = spray(rng, 12, 0, -22, -1.57, .6, (110, 330), (.1, .3)) + spray(rng, 10, 0, 30, -1.57, 1.2, (70, 240), (.1, .3), .01); co = Coals(rng, 7, 0, 0, -1.57, 1.1, (50, 190), size=(1, 3)); ash = Ash(rng, 18, 0, -12, 4, (0, -30), .0, (.3, .6))
    for i in range(42):
        t = i / 60; f = Pic(90, 104, 45, 60); ash.draw(f, t)
        if t < .4: cr.draw(f, min(1, t / .06) * 1.4, .95 * (1 - ss(t, .1, .4)))
        burst(f, 0, -20, 6, t, 5, .28, (0, -6), .9); sparks(f, S, t); co.draw(f, t); fr.append(f)
    cd.out("ember_pinned", fr)


ALL = {"deadsun_hang": hang, "deadsun_fall": fall, "deadsun_struck": struck, "ember_heart": heart, "ember_fall": drop, "ember_pinned": pinned}
if __name__ == "__main__":
    cd.OUT = Path(sys.argv[1])
    for k in [z for z in sys.argv[4:] if z in ALL] or ALL: ALL[k]()
