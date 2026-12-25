"""The Lamps: python -I lamps.py <rig dir> <out dir> [names]. give: four lights leave his chest and are caged; lamp_1..4: a lamp hangs (loop); out_1..4: it gutters, goes out, smokes; melt: he goes into
the dark; reach_1..3: he comes out of the dark where a lamp was, only as much of him as the blade lights; loom: he is there, bent low, before the last blow; reap: the blow upwards and the lights
that get away; gash_1..4 on the hero. Pivots: the hero's feet, a lamp's flame, or his chest. Clock: 0 = the blow."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade, figure  # noqa: E402
from char import FACET, FINE, PITCH, PLATE, SMOKE, SOFT, at, chip, smoke  # noqa: E402
from cuts import Trail, clamp, out3, wound  # noqa: E402
import azkarn_frost as fz  # noqa: E402
import azkarn_lamps as mv  # noqa: E402
import azkarn_wind as wi  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, flame, save  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); HOME = 561.6 / 4.96; SPOT = {1: (42, -20), 2: (-33, -64), 3: (37, -80), 4: (1, -86)}; GUT = .30


def lamp(f: Frame, x: float, y: float, t: float, power: float, seed: int, cage: float = 1.0, chain: int = 9) -> None:
    """x, y: the middle of its flame. power 0..1: how well it burns; cage 0..1: how much of the iron has closed round it."""
    x, y = round(x) + .5, round(y) + .5; g = power * (1 + .13 * math.sin(t * 23 + seed) + .09 * math.sin(t * 41 + seed * 3))
    if power > .05:      # the air round it glows in single grains, thinning outwards
        d = np.hypot(f.x - x, (f.y - y) * .92); n = at(FINE, f, seed * 13, int(t * 9) * 5); s = at(SOFT, f, seed * 7, int(t * 9) * 3)
        f.put((d < 16 * g) & (n + s * .2 > .74 + d / 38), WINE); f.put((d < 11 * g) & (n + s * .2 > .70 + d / 30), RED); f.put((d < 6.5 * g) & (n > .78), FIRE)
    if cage > 0:
        for i in range(int(chain * cage)): f.line(x, y - 11 - i * 3, x, y - 12.6 - i * 3, 1, 1, PLATE if i < chain * .55 else INK); f.line(x, y - 12.6 - i * 3, x, y - 14 - i * 3, 2, 2, INK) if i % 2 else None
        f.poly([(x - 1, y - 11), (x + 1, y - 11), (x + 4.5, y - 7), (x - 4.5, y - 7)], INK); f.line(x - 3, y - 8, x + 3, y - 8, 1, 1, FACET)
    if power > .05: flame(f, x, y + 5.5, -math.pi / 2, 12.5 * g, 7.0 * (.55 + .45 * power), (RED, FIRE, GOLD, LIGHT), .7 * math.sin(t * 17 + seed))
    else: f.line(x, y + 5, x, y + 3, 1, 1, RED if power > -.4 else WINE)
    if cage > 0:
        h = 14 * cage
        for dx in (-4, 4): f.line(x + dx, y + 7, x + dx, y + 7 - h, 1.2, 1.2, INK); f.line(x + dx * .75, y + 6, x + dx * .75, y + 6 - h * .8, .9, .9, GOLD if power > .4 else PLATE)
        f.line(x, y + 7, x, y + 7 - h * .35, 1, 1, INK); f.line(x - 5.5, y + 7, x + 5.5, y + 7, 2.2, 2.2, INK); f.line(x - 4, y + 6.4, x + 4, y + 6.4, 1, 1, FIRE if power > .4 else PLATE); f.line(x, y + 8, x, y + 11, 1.6, .6, INK)


def hung(k: int) -> None:
    fr = []
    for i in range(24): f = Frame(44, 64); lamp(f, 22, 42, i / 20, 1.0, k); fr.append(f)
    save(OUT, "lamps_lamp_%d" % k, fr, (22.0, 42.0), loop=True, fps=20)


def out(k: int) -> None:
    fr = []; r = np.random.default_rng(k)
    for i in range(66):
        t = i / 60 - GUT; f = Frame(56, 92); u = clamp((t + GUT) / GUT); p = 1 - .5 * u + .32 * math.sin(i * 1.9 + k) * u if t < 0 else 0.0 if t < .18 else -1
        if -.045 < t < 0: p = 1.35 if t < -.02 else .3
        if t > .02:
            for j in range(5): z = (t - .02 - j * .05) / .55; smoke(f, 28 + 5 * math.sin(z * 5 + j + k) * z, 66 - 34 * z - j * 2, 3.2 + 3.4 * z, .25 + .75 * z, j + k) if 0 < z < 1 else None
        if t < .30: lamp(f, 28, 70, t, p, k)
        else:      # the iron falls to coal
            for j in range(12): q = (t - .30) / .45; a = r.uniform(0, 6); chip(f, 28 + (j % 4 - 1.5) * 3 + 5 * q * math.cos(j), 62 + (j // 4) * 5 + 60 * q * q, j + 6 * q, 2.4 * (1 - .7 * q), -1) if q < 1 else None
        fr.append(f)
    save(OUT, "lamps_out_%d" % k, fr, (28.0, 70.0))


def give() -> None:
    """From his chest, one after another, on wide ways to where they will hang; the iron closes round each as it stops."""
    W, H, O = 196, 134, (56.0, 124.0); fr = []; src = np.array([HOME - 3, -40.0])
    for i in range(66):
        t = i / 60; f = Frame(W, H)
        for k, p in SPOT.items():
            t0 = .02 + .07 * (k - 1); e = np.array(p, float); c = (src + e) / 2 + ((0, -38) if k > 1 else (0, 26)); way = lambda u: src * (1 - u) ** 2 + c * 2 * u * (1 - u) + e * u * u; u = clamp((t - t0) / .55); u = u * u * (3 - 2 * u)
            if t < t0: continue
            if u < .995:
                for m, col, w in ((.16, WINE, 3.4), (.11, RED, 2.8), (.06, FIRE, 2.0)): a, b = way(max(0, u - m)), way(u); f.line(a[0] + O[0], a[1] + O[1], b[0] + O[0], b[1] + O[1], .4, w, col)
            q = way(u); cg = clamp((t - t0 - .50) / .16); lamp(f, q[0] + O[0], q[1] + O[1], t, .55 + .45 * u + (.35 * (1 - abs(cg - .5) * 2) if 0 < cg < 1 else 0), k, cg)
        fr.append(f)
    save(OUT, "lamps_give", fr, O)


HOTLIKE = lambda a: (a[..., 0].astype(int) > 150) & (a[..., 0].astype(int) - a[..., 2] > 60)


def shade(f: Frame, a: np.ndarray, ox: float, oy: float, c, R: float, edge: float, flip: bool = False) -> None:
    """His picture out of the dark: only within R cells of c, torn at its border; black, with a red edge towards the light, and what burns on him burning."""
    if flip: a = a[:, ::-1]
    h, w = f.x.shape; X, Y = np.floor(f.x - ox).astype(int), np.floor(f.y - oy).astype(int); ok = (X >= 0) & (Y >= 0) & (X < a.shape[1]) & (Y < a.shape[0]); X, Y = np.clip(X, 0, a.shape[1] - 1), np.clip(Y, 0, a.shape[0] - 1)
    p = a[Y, X]; m = ok & (p[..., 3] > 127); d = np.hypot(f.x - c[0], f.y - c[1]) + (at(SOFT, f) - .5) * 26 + (at(FINE, f) - .5) * 9; m &= d < R; g = m.copy(); g[1:] &= m[:-1]; g[:-1] &= m[1:]; g[:, 1:] &= m[:, :-1]; g[:, :-1] &= m[:, 1:]; lum = p[..., :3].sum(-1); hot = HOTLIKE(p)
    f.put(m, PITCH); f.put(m & (lum > 90), INK); f.put(m & (lum > 170), PLATE); f.put(m & (lum > 260), FACET); f.put(m & ~g, WINE); f.put(m & ~g & (d < R * .55 * edge), RED); f.a[m & hot] = p[m & hot]


class Reach(Blade):
    """A blow of another clip, moved, and turned round if need be."""
    def __init__(self, clip: str, path: list, t0: float, dx: float, dy: float, flip: bool): super().__init__(RIG, clip, path); self.t0, self.dx, self.dy, self.flip = t0, dx, dy, flip
    def at(self, t: float, point: str) -> tuple: x, y = super().at(t + self.t0, point); return (-x if self.flip else x) + self.dx, y + self.dy


WAY = {1: ("atk_frost_1", fz.PATH1, fz.LAY[0] + .015, 6, 6, False), 2: ("atk_wind_1", wi.PATH1, -.01, 5, -2, True), 3: ("atk_frost_1", fz.PATH1, fz.LAY[2] + .03, 2, -14, False)}


def eyes(f: Frame, x: float, y: float, p: float, s: int = 1) -> None:
    if p > .1:
        for dx in (-3, 2): f.line(x + dx * s, y + abs(dx) * .3, x + (dx + 2.2) * s, y - .6, 2.6 * p, 2.0 * p, RED); f.line(x + dx * s, y + abs(dx) * .3, x + (dx + 2) * s, y - .6, 1.3 * p, 1.0 * p, GOLD if p < .8 else LIGHT)


def reach(k: int) -> None:
    clip, path, t0, dx, dy, flip = WAY[k]; b = Reach(clip, path, t0, dx, dy, flip); W, H, O = 216, 172, (84.0, 160.0); tr = Trail(b, -.10, .055, .15, 20 + k, n=34, floor=k != 3); fr = []; s = -1 if flip else 1; lx, ly = SPOT[k]
    for i in range(66):
        t = -.48 + i / 60; f = Frame(W, H); tc = b.a["hit"] + t0 + max(-.13, min(t, .16)); q = .5 * clamp((t - .12) / .3)
        if t > -.16:
            R = 74 * out3((t + .15) / .13) * (1 - clamp((t - .10) / .30) ** 1.2)
            if R > 1:
                a, g = figure(RIG, clip, tc, "none"); x = b.x(max(-.13, min(t, .16)) + t0) / 4.96; x = (-x if flip else x) + dx; ox = O[0] + x - (a.shape[1] - g[0] if flip else g[0]); e = b.at(max(-.13, min(t, .16)), "blade_eye"); shade(f, a, ox, O[1] + dy - g[1], (e[0] + O[0], e[1] + O[1]), R, 1.0, flip)
        tr.draw(f, O, t)
        if t < -.10: p = clamp((t + .34) / .10) * (1 if i % 23 > 1 else .2); m = clamp((t + .16) / .06); eyes(f, lx + O[0] + 3 * s * m, ly + O[1] - 3, p * (1 - m), s)
        fr.append(f)
    save(OUT, "lamps_reach_%d" % k, fr, O)


def melt() -> None:
    """He goes into the dark from the edges in; his eyes last."""
    a, g = figure(RIG, "atk_lamps_1", mv.GONE + 2.6 - .002, "none"); W, H = 190, 150; fr = []; hx, hy = g[0] - 5, g[1] - 58
    for i in range(34):
        t = i / 60; f = Frame(W, H); R = 105 * (1 - out3(t / .36)); shade(f, a, 0, 0, (hx, hy), R, .5) if R > 2 else None
        if t > .12: eyes(f, hx, hy, 1 - clamp((t - .36) / .18))
        fr.append(f)
    save(OUT, "lamps_melt", fr, (g[0] - HOME, g[1]))


def loom() -> None:
    """Quite dark; then two eyes, close and large, and he is there round them."""
    n = .40; clipt = -mv.HERE; a, g = figure(RIG, "atk_lamps_4", .62 + mv.HERE + .002, "halo_3" if False else "halo"); W, H = 190, 150; x0 = (mv.NEAR + 28) / 4.96; fr = []; hx, hy = g[0] + 5, g[1] - 53
    for i in range(round((n + .03) * 60)):
        t = i / 60 - n; f = Frame(W, H); u = clamp((t + .26) / .26); R = 112 * u ** 1.5; shade(f, a, 0, 0, (hx, hy), R, .8) if R > 2 else None
        if t < -.05: eyes(f, hx, hy, 1.25 * out3((t + n) / .1))
        fr.append(f)
    save(OUT, "lamps_loom", fr, (g[0] - x0, g[1]))


def reap() -> None:
    """The dark is torn from the stones up through him and over; out of the tear the four lights go up, and take their time only once they are free."""
    b = Blade(RIG, "atk_lamps_4", mv.PATH4); W, H, O = 216, 176, (84.0, 164.0); tr = Trail(b, -.06, .13, .20, 31, n=60, deep=1.2); r = np.random.default_rng(8); fr = []
    li = [(k, np.array(p), (-38, 34, -8, 62)[j], (-1, 1, .7, -.8)[j], .02 + .05 * j) for j, (k, p) in enumerate(((1, (4, -30)), (2, (10, -44)), (3, (-4, -54)), (4, (16, -62))))]
    st = [(r.uniform(-12, 34), r.uniform(-90, 60), r.uniform(-190, -60), r.uniform(1.4, 4.2), r.uniform(0, 6), r.uniform(.35, .65)) for _ in range(26)]
    for i in range(84):
        t = -.06 + i / 60; f = Frame(W, H); tr.draw(f, O, t)
        if 0 < t < .5:
            for x, l, dy in ((-34, 1, 4), (-14, .7, 7), (40, .9, 5)): g = out3(t / .07); z = 1 - clamp((t - .26) / .24); f.line(12 + O[0], O[1] - 1, 12 + O[0] + x * l * g, O[1] + dy * g, 4.4 * z, .8, INK); f.line(12 + O[0], O[1] - 2, 12 + O[0] + x * l * g, O[1] + dy * g - 1, 1.8 * z, .4, FIRE if t < .16 else RED)
        for x, vx, vy, z, a, life in st:
            e = t / life
            if 0 < e < 1: chip(f, x + vx * t + O[0], min(0, vy * t + 230 * t * t) + O[1], a + 9 * t, z * (1 - .5 * e), 1.0 - 1.4 * e)
        for k, p, vx, w, t0 in li:
            u = (t - t0) / (1.15 - t0)
            if 0 < u < 1:
                P = lambda s: p + (vx * s + 4 * w * math.sin(s * 9), -112 * out3(s * .9)) + O; q = P(u)
                for m, col, wd in ((.12, WINE, 3.2), (.08, RED, 2.6), (.045, FIRE, 1.8)): c = P(max(0, u - m)); f.line(*c, *q, .4, wd * (1 - u * .6), col)
                lamp(f, q[0], q[1], t, (1.0 - .75 * u ** 2), k, 0)
        fr.append(f)
    save(OUT, "lamps_reap", fr, O)


def gash(k: int) -> None:
    a, c, w, pull = {1: ((22, 20), (-20, -14), 7.0, (-120, -90)), 2: ((-16, -26), (12, 24), 7.0, (120, 90)), 3: ((26, -20), (-25, 4), 7.5, (-140, 50)), 4: ((12, 34), (-8, -36), 12.5, (0, -210))}[k]; wound(OUT, "lamps_gash_%d" % k, a, c, w, 50 + k, pull, (120, 104) if k < 4 else (140, 130), .14 if k < 4 else .22)


if __name__ == "__main__":
    for n in sys.argv[3:]: globals()[n[:-2]](int(n[-1])) if n[-2] == "_" else globals()[n]()
