"""His arrows since Task 20.183: a splinter of live coal with a white-hot point. It flies as a thin straight streak, goes in, the red cracks run out from it, and then it breaks into coals and ash.
Here are the pieces (Pic, shaft, Coals, Ash, sparks, cracks) and the sheets of Emberstring Shot. 60 fps, one cell = 4.96 pt, x to the left is towards the hero.  python -I cinder.py <vfx dir> [names]
  ember_fly   the shot, its streak growing out of the bow   ember_past  the same arrow in full flight (a loop)
  ember_lodge the same arrow going on into him, behind him   ember_wound  the cracks and the breaking, in front   ember_split  parried: it splits down its length on the shield"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); import fxkit  # noqa: E402

COAL, SOOT, ASH1, ASH2, ASH3 = (18, 11, 14), (44, 34, 38), (78, 68, 70), (116, 104, 102), (158, 146, 138)
DEEP, RED, FIRE, GOLD, WHITE, HOT = (92, 20, 14), (168, 42, 20), (232, 92, 28), (255, 164, 52), (255, 226, 132), (255, 248, 222)
HEAT = (SOOT, DEEP, RED, FIRE, GOLD, WHITE, HOT)


def ss(x, a, b): q = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def tone(h): return HEAT[int(np.clip(h * 7, 0, 6))]


class Pic:
    def __init__(self, w, h, px, py): self.a = np.zeros((h, w, 4), np.uint8); yy, xx = np.mgrid[0:h, 0:w]; self.x, self.y = xx + .5 - px, yy + .5 - py; self.w, self.h, self.px, self.py = w, h, px, py

    def put(self, m, c): self.a[m] = (*c, 255)

    def dot(self, x, y, c):
        i, j = int(math.floor(x + self.px)), int(math.floor(y + self.py))
        if 0 <= i < self.w and 0 <= j < self.h: self.a[j, i] = (*c, 255)

    def line(self, x0, y0, x1, y1, cols):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1): u = k / max(1, n); self.dot(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, cols[min(len(cols) - 1, int(u * len(cols)))])


GR = np.random.default_rng(5).random((64, 256)); GR = (GR + np.roll(GR, 1, 1) + np.roll(GR, 1, 0)) / 3; GR = (GR.ravel().argsort().argsort() / GR.size).reshape(GR.shape)
def grit(a, b): return GR[np.mod(np.floor(b), 64).astype(int), np.mod(np.floor(a), 256).astype(int)]


LONG = 48


def shaft(f, x, y, ang, L=LONG, heat=.35, hide=None, seed=0, part=(0, 1), side=0):
    """The arrow with its point at (x, y), flying along `ang`. heat: how far the glow has got from the point to the feathers; hide (a, b): that stretch of it is inside somebody; side -1 / 1: only that half of it."""
    c, s = math.cos(ang), math.sin(ang); u = -((f.x - x) * c + (f.y - y) * s); v = -(f.x - x) * s + (f.y - y) * c; ok = (u >= part[0] * L) & (u < part[1] * L)
    if hide: ok &= (u < hide[0]) | (u > hide[1])
    if side: ok &= v * side > -.35
    g = grit(u + seed * 31, np.floor(v) + 40 + seed); glow = 1 - ss(u / L, heat - .30, heat + .30)
    fl = ok & (u > L - 13); half = np.clip((u - L + 13) * .55, 0, 3.4) * (.55 + .8 * grit(u * .8 + 9 + seed, np.sign(v) + 4)); m = fl & (np.abs(v) < half); f.put(m, ASH1); f.put(m & (np.abs(v) > half - 1.1), SOOT); f.put(m & (g < glow * .55 + .06), RED)   # feathers of ash
    m = ok & (u > 6) & (np.abs(v) < 1.35); f.put(m, COAL); f.put(m & (v < -.3) & (g > .72), SOOT); f.put(m & (g < .12 + .5 * glow), RED); f.put(m & (g < .02 + .42 * glow), FIRE); f.put(m & (g < .55 * glow - .16), GOLD); f.put(m & (g < .5 * glow - .30), WHITE)   # charcoal, cracked
    e = np.where(u < 7, u * .44, np.maximum(0, 3.1 - (u - 7) * 1.1)); m = ok & (u < 10) & (np.abs(v) < e + .3); f.put(m, FIRE if heat > .1 else RED); f.put(m & (np.abs(v) < e - .5), GOLD); f.put(m & (np.abs(v) < e - 1.2) | (m & (u < 3)), WHITE); f.put(m & (np.abs(v) < .6) & (u < 6), HOT)   # the point


def streak(f, x, y, ang, a, b, i, wide=1.5, seed=0):
    """What the eye keeps of its flight: from a to b cells behind the point; a thin line that breaks up and goes out from the far end."""
    c, s = math.cos(ang), math.sin(ang); u = -((f.x - x) * c + (f.y - y) * s); v = -(f.x - x) * s + (f.y - y) * c; q = (u - a) / max(1, b - a); on = (q > 0) & (q < 1); g = grit((u + 9 * i) / 5 + seed * 17, 9 + seed); w = wide * np.clip(1 - q, 0, 1) ** .7
    m = on & (np.abs(v) < w) & (g > q * .9 - .05)
    for k, col in ((1.0, RED), (.66, FIRE), (.36, GOLD), (.13, WHITE)): f.put(m & (q < k), col)
    for j, (vo, a1, b1) in enumerate(((-3.2, .10, .55), (2.7, .22, .80), (-5.1, .34, .62))): m = on & (np.floor(v - vo) == 0) & (q > a1) & (q < b1) & (grit((u + 13 * i) / 7 + j * 40, 20 + j) > .5); f.put(m, RED if j else FIRE)


class Coals:
    """Broken charcoal: faceted lumps with a burning side; they fall, knock on the floor, cool, and crumble."""
    def __init__(self, rng, n, x, y, ang, spread, v, floor=38, size=(1, 4), born=0., life=(.5, .95), g=620.):
        self.P = [(born + rng.uniform(0, .03), x + rng.normal(0, 1.5), y + rng.normal(0, 1.5), ang + rng.normal(0, spread), rng.uniform(*v), int(rng.integers(size[0], size[1] + 1)), rng.uniform(*life), rng.uniform(.75, 1.15), int(rng.integers(0, 4))) for _ in range(n)]; self.floor, self.g = floor, g

    def draw(self, f, t):
        for b, x, y, a, v, z, life, hot, k in self.P:
            q = t - b
            if q < 0 or q > life: continue
            vx, vy = math.cos(a) * v, math.sin(a) * v; X, Y, T = x, y, q
            for _ in range(3):   # up to three knocks on the stone
                d = self.floor - z * .5 - Y; tt = (-vy + math.sqrt(max(0, vy * vy + 2 * self.g * d))) / self.g if d > 0 else 0
                if tt >= T: X += vx * T; Y += vy * T + .5 * self.g * T * T; break
                X += vx * tt; Y = self.floor - z * .5; vy = -(vy + self.g * tt) * .34; vx *= .45; T -= tt
            else: Y = self.floor - z * .5
            h = hot * (1 - q / life) ** .8; spin = int(q * 14 + k) % 4; bx, by = ((-1, 0), (0, -1), (1, 0), (0, 1))[spin]
            for dy in range(z):
                for dx in range(z):
                    if z > 2 and (dx, dy) in ((0, 0), (z - 1, z - 1)) and (spin % 2) or z > 2 and (dx, dy) in ((z - 1, 0), (0, z - 1)) and not (spin % 2): continue
                    face = (dx - (z - 1) / 2) * bx + (dy - (z - 1) / 2) * by; f.dot(X - z / 2 + dx, Y - z / 2 + dy, tone(h * .95) if face > .2 or z == 1 else tone(h * .5) if face > -.2 and h > .4 else COAL if q < life * .8 else ASH1)


class Ash:
    """What is left of it: flakes that hang, turn and sink, dark to pale; `blow` is the push they start with."""
    def __init__(self, rng, n, x, y, r, blow=(0, 0), born=0., life=(.5, 1.0), rise=-10): self.P = [(born + rng.uniform(0, .08), x + rng.normal(0, r), y + rng.normal(0, r), blow[0] * rng.uniform(.2, 1.3) + rng.normal(0, 26), blow[1] * rng.uniform(.2, 1.3) + rng.normal(0, 22), rng.uniform(*life), rng.uniform(0, 6.3), int(rng.integers(0, 3)), rise * rng.uniform(.4, 1.6)) for _ in range(n)]

    def draw(self, f, t):
        for b, x, y, vx, vy, life, ph, c, up in self.P:
            q = t - b
            if 0 <= q < life:
                e = (1 - math.exp(-5 * q)) / 5; X = x + vx * e + 2.2 * math.sin(ph + q * 7) * q * 2; Y = y + vy * e + up * q; k = q / life
                if k > .75 and int(q * 30 + ph) % 2: continue
                col = (FIRE, RED, DEEP)[c] if k < .16 else (ASH2, ASH1, SOOT)[c]; f.dot(X, Y, col)
                if c == 0 and k < .6: f.dot(X + (1 if math.sin(ph + q * 9) > 0 else 0), Y + (0 if math.sin(ph + q * 9) > 0 else 1), ASH1 if k > .16 else RED)


def sparks(f, S, t, g=420.):
    for b, x, y, a, v, life in S:
        q = t - b
        if 0 <= q < life: k = q / life; X, Y = x + math.cos(a) * v * q * (1 - .35 * k), y + math.sin(a) * v * q * (1 - .35 * k) + .5 * g * q * q; vx, vy = math.cos(a) * v, math.sin(a) * v + g * q; n = max(1e-3, math.hypot(vx, vy)); L = 7 * (1 - k) + 1; f.line(X, Y, X - vx / n * L, Y - vy / n * L, (HOT, WHITE, GOLD, FIRE) if k < .3 else (WHITE, GOLD, FIRE, RED) if k < .6 else (FIRE, RED, DEEP))


def spray(rng, n, x, y, ang, spread, v, life=(.12, .4), born=0.): return [(born + rng.uniform(0, .03), x, y, ang + rng.normal(0, spread), rng.uniform(*v), rng.uniform(*life)) for _ in range(n)]


class Cracks:
    """The heat runs out through what it struck: jagged red lines from (x, y), with side branches."""
    def __init__(self, rng, n, L, x=0, y=0, squash=1.):
        self.R = []
        for i in range(n):
            a = 6.283 * (i + rng.uniform(-.3, .3)) / n; X, Y, p, l = x, y, [(x, y)], L * rng.uniform(.6, 1.1)
            while l > 0:
                s = rng.uniform(1.6, 3.4); a2 = a + rng.normal(0, .55); X += math.cos(a2) * s; Y += math.sin(a2) * s * squash; p.append((X, Y)); l -= s
                if rng.random() < .28 and len(p) > 2: a3 = a + rng.choice((-1, 1)) * .9; self.R.append((len(p) / 9, [(X, Y), (X + math.cos(a3) * 3, Y + math.sin(a3) * 3 * squash)]))
            self.R.append((0, p))

    def draw(self, f, grow, hot):
        for late, p in self.R:
            n = (grow - late * .5) * (len(p) - 1)
            for k in range(len(p) - 1):
                if k < n: e = min(1, n - k); (x0, y0), (x1, y1) = p[k], p[k + 1]; f.line(x0, y0, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, (tone(hot * (1 - .55 * k / len(p))),))


def field(seed, x, y, s): a, b = x / s + seed * 13.7, y / s + seed * 7.1; i, j = np.floor(a), np.floor(b); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda p, q: GR[np.mod(q, 64).astype(int), np.mod(p, 256).astype(int)]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v


def burst(f, x, y, r, t, seed=0, life=.42, push=(0, -14), wide=1.35):
    """It breaks: a torn clot of live coal, white inside for a blink, that swells, goes dark from the outside and hangs as ash until it is eaten away."""
    if not 0 <= t < life: return
    k = t / life; g = 1 - math.exp(-t * 26); X, Y = (f.x - x - push[0] * k * 1.4) / wide, f.y - y - push[1] * k; d = np.hypot(X, Y) / (r * (.38 + .72 * g + .25 * k)); n = .62 * field(seed, f.x - x, f.y - y + 30 * t, 4.6) + .38 * field(seed + 3, f.x - x, f.y - y + 50 * t, 2.1); v = 1 - d + (n - .5) * 1.25; m = v > .08 + .95 * max(0, k - .16) ** .8; hot = 1.15 - t / .085
    f.put(m, SOOT); f.put(m & (n > .46), ASH1); f.put(m & (n > .60) & (Y < 0), ASH2)
    for lim, c in ((.10, DEEP), (.24, RED), (.42, FIRE), (.62, GOLD), (.84, WHITE), (1.02, HOT)): f.put(m & (v + (hot - 1) * 1.3 > lim), c)
    if hot < .6: f.put(m & (n < .30) & (n > .30 - .16 * (1 - k * 1.6)), RED if k < .4 else DEEP)   # last glow in the seams


def out(name, fr, loop=False, fps=60): fxkit.save(OUT, name, fr, fps, (fr[0].px, fr[0].py), loop)


def fly():
    for name, n in (("ember_fly", 26), ("ember_past", 8)):
        fr = []
        for i in range(n):
            f = Pic(156, 26, 7, 13); far = 50 + (GO * i if name == "ember_fly" else 88)
            if far > 54: streak(f, 0, 0, math.pi, 40, far, i)
            shaft(f, 0, 0, math.pi, LONG, .34 + .06 * math.sin(i * 1.57))
            for k in range(7): u = (46 + 13 * k + (i * 9.5 if name == "ember_past" else i * 7) + 5 * k * k) % 96 + 40; v = ((k * 37) % 11 - 5) * (u - 30) / 60; (f.dot(u, v, (FIRE, RED, ASH1)[min(2, int((u - 40) / 28))]) if u < far + 10 else None)
            fr.append(f)
        out(name, fr, name == "ember_past")


GO = 4.65          # cells a frame: the speed it flies at, before him, in him and past him
SLOPE = .105       # it comes down a little on its way (the engine turns the flying sheets; what is drawn level at the hero's place follows this)
SINK = (0, 4.65, 8.9, 12.0, 13.9, 14.8, 15.0)   # and how it is stopped in him
BREAK = .25        # s after the blow


def lodge():
    """Behind the hero, from the very place, speed and angle of the flight (`at` "cut"): the same arrow goes on into him, its point comes out of his back, it stops, trembles, glows through and breaks."""
    fr = []
    for i in range(int(BREAK * 60) + 1):
        t = i / 60; f = Pic(190, 34, 34, 17); x = -SINK[min(i, 6)]; tail = 136 - 22 * i
        if tail > 58: streak(f, x, 0, math.pi, 40, tail, 17 + i)
        shaft(f, x, 0, math.pi + .035 * math.exp(-t * 13) * math.sin(t * 95) * (i > 5), LONG, .34 + .06 * math.sin((17 + i) * 1.57) + .85 * ss(t, .06, BREAK)); fr.append(f)
    out("ember_lodge", fr)


def wound():
    """In front of him: where it went in and where it came out, the red cracks, and the breaking."""
    rng = np.random.default_rng(21); fr = []; cr = Cracks(rng, 7, 13, 0, 0, 1.1); S = spray(rng, 9, 13, -1, -.35, .55, (90, 300), (.1, .3)) + spray(rng, 13, -13, 1, math.pi - .1, .30, (140, 380), (.12, .34), .035); S2 = spray(rng, 22, 0, 0, -1.9, 1.4, (90, 380), (.15, .45), BREAK)
    co = [Coals(rng, 9, -14, 1, math.pi + .1, .5, (60, 230), born=BREAK), Coals(rng, 12, 12, -1, -1.2, .8, (50, 210), born=BREAK), Coals(rng, 5, 24, -2, -.7, .5, (40, 130), size=(2, 4), born=BREAK)]; ash = [Ash(rng, 46, 0, 0, 6, (-20, -30), BREAK, rise=6), Ash(rng, 26, 24, -2, 6, (20, -20), BREAK, rise=8), Ash(rng, 14, -18, 1, 3, (-70, -10), .04, (.3, .6))]
    for i in range(72):
        t = i / 60; f = Pic(132, 100, 74, 54); q = ss(t, .02, BREAK)
        for a in ash: a.draw(f, t)
        if t < BREAK: cr.draw(f, min(1, t / .11) * 1.4, .62 + .3 * q)
        elif t < BREAK + .14: cr.draw(f, 2, .75 * (1 - (t - BREAK) / .14))
        burst(f, 20, -2, 9, t - BREAK - .02, 5, .36, (8, 2)); burst(f, -17, 2, 9, t - BREAK - .02, 8, .36, (-14, 2)); burst(f, 0, 2, 13, t - BREAK, 3, .42, (0, 2))
        sparks(f, S + S2, t); [c.draw(f, t) for c in co]; fr.append(f)
    out("ember_wound", fr)


def split():
    for name, base in (("ember_split", math.pi), ("ember_split_v", math.pi / 2)):   # the second: one that fell out of the sky
        rng = np.random.default_rng(8); fr = []; up = base < 3; S = spray(rng, 30, 0, 0, -1.57 if up else -.5, 1.0, (120, 520), (.1, .38)); co = [Coals(rng, 9, 4, 0, -.9, .8, (90, 260), 40), Coals(rng, 5, 2, 2, .9 if not up else 2.6, .5, (60, 150), 40)]; ash = Ash(rng, 30, 4, 0, 5, (60, -40), .0, (.3, .7)); H0 = 78 if up else 64
        for i in range(52):
            t = i / 60; f = Pic(132, H0 + 46, 50 if not up else 66, H0); ash.draw(f, t)
            for sd, w, vx, vy in ((-1, -9.5, 95, -250), (1, 7.5, 70, -60)) if not up else ((-1, -8.5, -120, -150), (1, 9.0, 130, -170)):   # two halves, turning over
                if t < .55: x, y = vx * t, vy * t + 330 * t * t + (sd * .6 if not up else 0); (shaft(f, x, y, base + w * t, LONG, .5 * (1 - t / .5) + .05, None, sd + 2, (.0, .62) if sd < 0 else (.12, .9), sd) if y < 34 else None)
            burst(f, 3 if not up else 0, 0, 12, t, 4, .36, (10, -12) if not up else (0, -6), 1.); sparks(f, S, t); [c.draw(f, t) for c in co]; fr.append(f)
        out(name, fr)


ALL = {"ember_fly": fly, "ember_lodge": lodge, "ember_wound": wound, "ember_split": split}
if __name__ == "__main__":
    OUT = Path(sys.argv[1])
    for k in [z for z in sys.argv[2:] if z in ALL] or ALL: ALL[k]()
