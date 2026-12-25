"""Winding the Light: python -I wind.py <rig dir> <out dir> [names]. arc: the throw over his head; draw, spin, tug, load: the skein from the hero to the blade, clip after clip; tear: it breaks;
gash_1..3 on the hero. Pivots: the hero's feet, or his chest (gashes). Clock: 0 = the blow. Light is white at the hero, gold and red on the way, black coal by the blade."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade  # noqa: E402
from char import FACET, PLATE, SMOKE, chip  # noqa: E402
from cuts import Trail, clamp, out3, wound  # noqa: E402
import azkarn_wind as mv  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, save  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); A = np.array([1.0, -35.0]); W, H, O = 224, 126, (50.0, 118.0); N = 15
r = np.random.default_rng(77); FIB = [(-19 + 38 * (i + r.uniform(.1, .9)) / N, r.uniform(-1, 1), r.uniform(.5, 1.1), r.uniform(0, 6.28), 1.0 if i % 4 == 0 else .55) for i in range(N)]


def way(a, e, sag: float, wob: float, t: float, i: int, m: int = 30) -> np.ndarray:
    """One fibre from the hero (0) to the blade (1): it fans out in his chest, sags by its slack, and a shiver runs along it."""
    dy, bend, len_, ph, _ = FIB[i]; u = np.linspace(0, 1, m); a = np.array(a) + (6 * math.sin(i * 2.4), dy); d = np.array(e) - a; q = np.array([-d[1], d[0]]) / max(1.0, np.hypot(*d))
    off = (bend * 7 * (.35 + sag / 14) + wob * np.sin(u * 13 - t * 34 + ph)) * np.sin(np.pi * u); return a + d * u[:, None] + q * off[:, None] + np.stack([0 * u, sag * len_ * np.sin(np.pi * u)], 1)


def skein(f: Frame, o, t: float, e, sag: float, wob: float, full: float = 1.0, burn: float = .55, hot: float = 0.0) -> None:
    """full 0..1: how far it has come out; burn: from where on it is coal; hot: the whole of it glares."""
    ps = [way(A, e, sag, wob, t, i) + np.array(o) for i in range(N)]
    for lay in range(3):
        for i, p in enumerate(ps):
            w = FIB[i][4]; m = len(p) - 1
            for k in range(m):
                u = (k + .5) / m
                if u < 1 - full: continue
                b = clamp((u - burn) / (1 - burn)); pulse = max(0.0, 1 - abs(((u - t * 1.9 + FIB[i][3]) % .5) - .25) * 9)
                if lay == 0: f.line(*p[k], *p[k + 1], w * 1.9 + 2.6 * b, w * 1.9 + 2.6 * b, INK if b > .25 else WINE) if b > .05 or i % 3 == 0 else None
                elif lay == 1: f.line(*p[k], *p[k + 1], w * 1.25 + .5, w * 1.25 + .5, (FIRE if b < .15 else RED if b < .5 else WINE if b < .8 else PLATE))
                elif b < .22 or pulse > .45 or hot > b: f.line(*p[k], *p[k + 1], w * .8 + .25, w * .8 + .25, LIGHT if u < .30 + .5 * hot or pulse > .7 else GOLD if b < .5 else FIRE)
    for i, p in enumerate(ps):      # where each leaves him: a short bright tear, no ring
        if full > .9: l = 2.2 + 1.6 * math.sin(t * 30 + FIB[i][3]); f.line(p[0][0] - l, p[0][1] + l * .5, p[0][0] + 1.5, p[0][1], .4, 1.5, LIGHT)


def bobbin(f: Frame, o, b: Blade, t: float, turns: float) -> None:
    """The turns already on the shaft, from the blade down: coal over light."""
    e, k = np.array(b.at(t, "blade_eye")) + o, np.array(b.at(t, "butt")) + o; d = (k - e) / max(1.0, np.hypot(*(k - e))); q = np.array([-d[1], d[0]]); n = int(turns)
    for i in range(n):
        c = e + d * (.5 + i * 2.1); s = 3.4 * math.sin(math.pi * (i + 1.2) / (n + 1.6)) + 1.6; f.line(*(c - q * s + d * 2.2), *(c + q * s - d * 2.2), 2.8, 2.8, INK)
    for i in range(n):
        c = e + d * (.5 + i * 2.1); s = 2.9 * math.sin(math.pi * (i + 1.2) / (n + 1.6)) + 1.2; g = (i * 2 + int(t * 30)) % 5; f.line(*(c - q * s + d * 2.0), *(c + q * s - d * 2.0), 1.0, 1.0, (RED, FIRE, GOLD, FIRE, RED)[g])


def roll(name: str, clip: str, path, t0: float, t1: float, sag, wob, turns, full=lambda t: 1.0, burn=lambda t: .55, hot=lambda t: 0.0) -> None:
    b = Blade(RIG, clip, path); fr = []
    for k in range(round((t1 - t0) * 60)):
        t = t0 + k / 60; f = Frame(W, H); e = np.array(b.at(t, "blade_eye")); skein(f, O, t, e, sag(t), wob(t), full(t), burn(t), hot(t)); bobbin(f, O, b, t, turns(t)); fr.append(f)
    save(OUT, name, fr, O)


def draw() -> None: roll("wind_draw", "atk_wind_1", mv.PATH1, .05, .62, lambda t: 9 * (1 - out3((t - .1) / .4)) + 2, lambda t: 1.0 + 1.2 * clamp(1 - (t - .3) / .3), lambda t: 1, lambda t: 1.0, lambda t: .5)
def spin() -> None: roll("wind_spin", "atk_wind_2", mv.PATH2, -mv.PRE, 0.0, lambda t: 2 + 9 * math.sin(math.pi * clamp((t + .75) / .72)), lambda t: 1.6, lambda t: 1 + 10 * clamp((t + .7) / .7))
def tug() -> None: roll("wind_tug", "atk_wind_2", mv.PATH2, 0.0, .50, lambda t: 1.0 + 2.5 * clamp(t / .3), lambda t: 4.2 * (1 - clamp(t / .35)) + .8, lambda t: 11, hot=lambda t: 1 - clamp(t / .14))
def load() -> None: roll("wind_load", "atk_wind_3", mv.PATH3, -mv.PRE, .02, lambda t: 3.0 * clamp(1 - (t + .8) / .7), lambda t: .8 + 3.0 * clamp((t + .35) / .35) ** 2, lambda t: 11 + 2 * clamp((t + .6) / .5), burn=lambda t: .55 - .25 * clamp((t + .4) / .4), hot=lambda t: clamp((t + .12) / .12))


def arc() -> None: Trail(Blade(RIG, "atk_wind_1", mv.PATH1), -.17, .05, .16, 5, n=34).sheet(OUT, "wind_arc", 190, 132, (72.0, 126.0), -.17, 40)


def tear() -> None:
    """It breaks in the middle: one half lashes after the scythe and burns up, the other flies back into the hero; where he slams down the stones jump."""
    b = Blade(RIG, "atk_wind_3", mv.PATH3); q = np.random.default_rng(9); w, h, o = 240, 128, (50.0, 118.0); tr = Trail(b, -.03, .10, .17, 11, n=20)
    mid = np.array([74.0, -56.0]); ch = [(mid[0] + q.uniform(-30, 30), mid[1] + q.uniform(-10, 10), q.uniform(-90, 90), q.uniform(-90, 30), q.uniform(1, 3.6), q.uniform(0, 6), q.uniform(.3, .6)) for _ in range(40)]
    st = [(q.uniform(124, 160), q.uniform(-70, 70), q.uniform(-150, -50), q.uniform(1.6, 4.4), q.uniform(0, 6), q.uniform(.35, .6)) for _ in range(22)]; fr = []
    for k in range(42):
        t = k / 60; f = Frame(w, h); tr.draw(f, o, t); E = np.array(b.at(min(t, .5), "blade_eye")); u = t / .30
        if u < 1:
            for i in range(N):
                dy, bend, ln, ph, wd = FIB[i]; p = way(A, E, 4 * bend * u, 2.5 * (1 - u), t, i, 34); lo, hi = .5 - .5 * out3(u * 1.15), .5 + .5 * out3(u * 1.05)      # both halves run back to their ends
                for (s0, s1, tones) in ((0.0, lo, (RED, GOLD, LIGHT)), (hi, 1.0, (INK, INK if i % 2 else WINE, FIRE if i % 3 == 0 else INK))):
                    for tone, z in zip(tones, (2.8, 1.7, .8)):
                        for j in range(33):
                            v = (j + .5) / 33
                            if s0 <= v <= s1: lash = (9 if s0 == 0 else 3) * math.sin(v * 16 + ph + t * 50) * u * math.sin(math.pi * v); f.line(p[j][0] + o[0], p[j][1] + lash + o[1], p[j + 1][0] + o[0], p[j + 1][1] + lash + o[1], wd * z, wd * z, tone)
        if t < .07: c = mid + np.array(o); s = 1 - t / .07; [f.line(c[0], c[1], c[0] + math.cos(a) * 34 * s * l, c[1] + math.sin(a) * 34 * s * l, 4 * s, .4, LIGHT) for a, l in ((.2, 1), (1.4, .6), (2.6, .9), (3.5, 1.1), (4.6, .7), (5.6, .8))]; f.disc(*c, 5 * s, INK)
        for x, y, vx, vy, z, an, life in ch:
            e = t / life
            if e < 1: chip(f, x + vx * t + o[0], min(1, y + vy * t + 170 * t * t) + o[1], an + 9 * t, z * (1 - .5 * e), 1.15 - 1.6 * e)
        s = t - .06
        if s > 0:      # the scythe goes into the stones beside him
            for i, (dx, l) in enumerate(((-26, 1), (-14, .8), (13, .8), (27, 1), (4, .6))):
                g = out3(s / .06) * (1 - clamp((s - .2) / .3)); f.line(142 + o[0], o[1] + .5, 142 + dx * l * 1.4 * g + o[0], o[1] + 1.5 + abs(dx) * .12 * g, 3.4 * g, .6, INK); f.line(142 + o[0], o[1] - .5, 142 + dx * l * 1.4 * g + o[0], o[1] + .6 + abs(dx) * .12 * g, 1.5 * g, .4, FIRE if s < .12 else RED)
            for x, vx, vy, z, an, life in st:
                e = s / life
                if e < 1: chip(f, x + vx * s + o[0], min(1, vy * s + 260 * s * s) + o[1], an + 8 * s, z * (1 - .3 * e), .9 - 1.6 * e)
        fr.append(f)
    save(OUT, "wind_tear", fr, o)


def gash_1() -> None: wound(OUT, "wind_gash_1", (20, -27), (-22, 22), 7.5, 21, (120, -30))
def gash_2() -> None: wound(OUT, "wind_gash_2", (-27, -7), (27, 6), 6.5, 23, (190, -20))
def gash_3() -> None: wound(OUT, "wind_gash_3", (-6, -44), (7, 38), 11.5, 26, (210, -40), (150, 124), .20)


if __name__ == "__main__":
    for n in sys.argv[3:] or ["arc", "draw", "spin", "tug", "load", "tear", "gash_1", "gash_2", "gash_3"]: globals()[n]()
