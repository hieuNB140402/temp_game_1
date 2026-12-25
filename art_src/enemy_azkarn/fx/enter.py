"""Azkarn comes into a fight (rig/tools/azkarn_enter.py): python -I enter.py <rig dir> <out dir> [names]. Pivot: his place on the floor; the hero's pixel, 30 a second.
lamps: five caged lamps burn behind the fighters and go out one by one; gather: the light of each runs to where his ring will be and lights one length of a circle there, until the last one shuts it
and it all goes out; dark: the hour strikes: he stands out of the dark, black with a red edge, coals and violet smoke thrown off the place;
cut: what the blade leaves in the air as it comes round."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade, figure  # noqa: E402
from char import FACET, PLATE, chip, smoke  # noqa: E402
import azkarn_enter as mv  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, save  # noqa: E402
from cuts import Trail  # noqa: E402
from lamps import clamp, lamp, out3, shade  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); FPS = 30
SPOT = ((-70, -34), (35, -92), (-38, -88), (41, -30), (-12, -99)); MID = (1.5, -60.0); R = 25.0      # MID, R: the ring of fire behind him
TEN = (WINE, RED, FIRE, GOLD, LIGHT)


def lamps() -> None:
    W, H, O = 150, 132, (90.0, 122.0); fr = []
    for i in range(round((mv.OUT[-1] + .72) * FPS)):
        t = (i + .5) / FPS; f = Frame(W, H)
        for k, ((x, y), t0) in enumerate(zip(SPOT, mv.OUT)):
            x, y = x + O[0], y + O[1]; e = t - t0; p = .8 + .3 * math.sin(9 * t + k) if e < -.10 else 1.35 if e < -.04 else .35
            if e < 0:
                x += round(1.2 * math.sin(2.6 * t + k * 2)); lamp(f, x, y, t, p * clamp(t / .12 + .3), k, 1.0, 7)
            else:
                for j in range(4): z = (e - .02 - j * .05) / .5; smoke(f, x + 5 * math.sin(z * 5 + j + k) * z, y - 4 - 30 * z - j * 2, 3 + 3 * z, .25 + .75 * z, j + k) if 0 < z < 1 else None
                if e < .16: lamp(f, x, y, t, 0 if e < .08 else -1, k, 1.0, 7)
                else:
                    for j in range(12):
                        q = (e - .16) / .42; a = j * 2.4 + k
                        if q < 1: chip(f, x + (j % 4 - 1.5) * 3 + 6 * q * math.cos(a), y - 8 + (j // 4) * 5 + 52 * q * q, j + 6 * q, 2.5 * (1 - .7 * q), .3 - q)
        fr.append(f)
    save(OUT, "enter_lamps", fr, O, fps=FPS)


def gather() -> None:
    W, H, O = 150, 132, (90.0, 122.0); fr = []; n = len(SPOT); r = np.random.default_rng(5); cx, cy = MID[0] + O[0], MID[1] + O[1]
    for i in range(round((mv.LAST + .16) * FPS)):
        t = (i + .5) / FPS; f = Frame(W, H); dead = clamp((t - mv.LAST) / .12); X, Y = f.x - cx, f.y - cy; d, th = np.hypot(X, Y), np.degrees(np.arctan2(Y, X)) % 360
        for k, ((x, y), t0) in enumerate(zip(SPOT, mv.OUT)):
            fly = mv.LAST - mv.OUT[-1]; u = clamp((t - t0) / fly); a = math.radians(-90 + 72 * k); e = (R * math.cos(a), R * math.sin(a)); src = (x - MID[0], y - MID[1])
            c = ((src[0] + e[0]) / 2 - .45 * (e[1] - src[1]), (src[1] + e[1]) / 2 + .45 * (e[0] - src[0])); way = lambda s: tuple(src[j] * (1 - s) ** 2 + c[j] * 2 * s * (1 - s) + e[j] * s * s for j in (0, 1))
            if 0 < u < 1:
                v = u ** 1.6
                for back, col, w in ((.50, WINE, 2.6), (.36, RED, 2.4), (.22, FIRE, 2.0), (.10, GOLD, 1.6), (.03, LIGHT, 1.4)):
                    s0 = max(0.0, v - back)
                    for j in range(6): p, q = way(s0 + (v - s0) * j / 6), way(s0 + (v - s0) * (j + 1) / 6); f.line(p[0] + cx, p[1] + cy, q[0] + cx, q[1] + cy, w * (.3 + .7 * j / 6), w * (.3 + .7 * (j + 1) / 6), col)
            age = t - t0 - fly
            if age > 0:      # its length of the circle runs shut from there, white hot, then a coal that breathes
                go = 72 * out3(age / .13); m = ((th + 90 - 72 * k) % 360 < go) & (np.abs(d - R) < 1.5); heat = 4.6 - 9 * age if age < .28 else 1.6 + .7 * math.sin(20 * t + k); heat = max(heat, 3.2 * clamp(1 - abs(t - mv.LAST) / .05)) * (1 - dead)
                f.put(m & (np.abs(d - R) < 1.5), INK); f.put(m & (np.abs(d - R) < 1.0), TEN[int(clamp(heat / 5) * 4.99)] if heat > .25 else PLATE)
                tick = ((th + 90 - 72 * k + 3) % 24 < 6) & ((th + 93 - 72 * k) % 360 < go) & (d > R - 4.5) & (d < R); f.put(tick, TEN[max(0, int(clamp(heat / 5) * 4.99) - 1)] if heat > .25 else PLATE)
        if dead > .5: f.a[np.random.default_rng(i).random(f.x.shape) < dead * .8] = 0
        fr.append(f)
    save(OUT, "enter_gather", fr, O, fps=FPS)


def dark() -> None:
    a, g = figure(RIG, "enter", mv.HERE + .02); W, H = 190, 150; r = np.random.default_rng(12); fr = []; hx, hy = g[0] + MID[0], g[1] + MID[1]
    st = [(r.uniform(0, math.tau), r.uniform(70, 190), r.uniform(1.6, 4.4), r.uniform(0, 6), r.uniform(.3, .62)) for _ in range(34)]; sm = [(r.uniform(-34, 34), r.uniform(0, .16), r.uniform(4, 8), r.uniform(10, 34)) for _ in range(20)]
    for i in range(round(.8 * FPS)):
        t = (i + .5) / FPS; f = Frame(W, H)
        if t < .17:
            q = 1 if t < .10 else 1 - (t - .10) / .07; shade(f, a, 0, 0, (hx, hy), 130 * q, 1.0)
            for col, w in ((WINE, 5.5), (RED, 4), (GOLD, 2.4), (LIGHT, 1.2)):                                   # the stroke of the hour, right across the ring
                z = 1 - t / .17
                if w * z > .5:
                    for an, l in ((-.42, 64), (math.pi - .42, 58)): f.line(hx, hy, hx + l * out3(t / .05) * math.cos(an), hy + l * out3(t / .05) * math.sin(an), w * z, .4, col)
        for an, v, z, spin, life in st:
            u = t / life
            if 0 < u < 1: s = R * .8 + v * (t - .55 * t * t); chip(f, hx + s * math.cos(an), min(g[1] + 3, hy + s * math.sin(an) + 150 * t * t), spin + 9 * t, z * (1 - .5 * u), 1.0 - 1.35 * u)
        for x, t0, rr, v in sm:
            u = (t - t0) / .6
            if 0 < u < 1: smoke(f, g[0] + x * (1 + .9 * out3(u)), g[1] - 1 - v * u, rr * (.6 + .6 * u), .15 + .85 * u, int(x) + 40)
        fr.append(f)
    save(OUT, "enter_dark", fr, g, fps=FPS)


class Way(Blade):
    """The clip's own seconds instead of a blow's clock."""
    def __init__(self): super().__init__(RIG, "enter", [[0.0, 0.0]]); self.a["hit"] = 0.0


def cut() -> None:
    W, H, O = 190, 150, (112.0, 136.0); tr = Trail(Way(), mv.CUT[0] + .02, mv.CUT[1] + .02, .16, 14, n=60); fr = []
    for i in range(round(.5 * FPS)): f = Frame(W, H); tr.draw(f, O, mv.CUT[0] + (i + .5) / FPS); fr.append(f)
    save(OUT, "enter_cut", fr, O, fps=FPS)


if __name__ == "__main__":
    for n in sys.argv[3:] or ("lamps", "gather", "dark", "cut"): globals()[n]()
