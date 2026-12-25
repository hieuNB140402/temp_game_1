"""A Missed Beat: python -I miss.py <rig dir> <out dir> [names]. shell: what is left of him at home, a figure of coal that breaks; pass: the tear he went through; thread: where the blade was;
open: the thread opens; rip: the scythe dragged home; gash_1, gash_2 on the hero; back: he stands at home again. Pivots: the hero's feet, or his chest (gashes). Clock: 0 = the blow."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from blade import Blade, ember, figure  # noqa: E402
from char import at, char, chip, smoke, surf, SOFT  # noqa: E402
import azkarn_miss as mv  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, save  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); HOME = 561.6 / 4.96
clamp = lambda u: max(0.0, min(1.0, u)); out3 = lambda u: 1 - (1 - clamp(u)) ** 3
A, B = np.array([37.0, -74.0]), np.array([-37.0, -5.0])      # the thread, from above in front of the hero to the stones behind him


def rim_of(mask: np.ndarray, depth: int = 7) -> np.ndarray:
    v = np.full(mask.shape, np.nan); m = mask.copy()
    for i in range(depth): e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]; v[m & ~e] = i / depth; m = e
    v[m] = 1.0; return v


def shell() -> None:
    a, g = figure(RIG, "atk_miss_1", mv.GONE + 1.59); mask = a[..., 3] > 127; H, W = mask.shape; V = rim_of(mask); o = (g[0] - HOME, g[1]); r = np.random.default_rng(2); fr = []; ys, xs = np.nonzero(mask); pick = r.choice(len(xs), 46, replace=False)
    ch = [(xs[i], ys[i], r.uniform(-34, 26), r.uniform(-46, 4), r.uniform(1.2, 3.4), r.uniform(0, 6), r.uniform(-9, 9), 0.04 + 0.30 * (1 - ys[i] / H) + r.uniform(0, .08)) for i in pick]
    for k in range(48):
        t = k / 60; f = Frame(W, H); wear = 0.55 * (1 - f.y / H) * min(1, t / .2) + 0.10 * np.sin(f.x * .4)
        if t < .035: f.put(mask, LIGHT); f.put(mask & (V > .2), INK)
        else: char(f, V * 0.62, 0.05 + 1.15 * (t / .58) ** 1.3, heat=1.3 - 2 * t, rim=0.7, wear=wear)
        for x, y, vx, vy, s, an, w, t0 in ch:
            u = t - t0
            if 0 < u < .5: chip(f, x + vx * u, min(g[1] + 1, y + vy * u + 190 * u * u), an + w * u, s * (1 - u), 1 - u * 2.6)
        fr.append(f)
    save(OUT, "miss_shell", fr, o)




def passed() -> None:
    """From home, through the hero, to behind him: the air is torn open where he went, and closes."""
    W, H = 176, 74; o = (44.0, 66.0); r = np.random.default_rng(8); fr = []; L = [(r.uniform(-58, -8), r.uniform(0, .5), r.uniform(.3, .75), r.uniform(.06, .2)) for _ in range(9)]
    def P(u, v): x = HOME - 8 - (HOME + 34) * u; w = 13 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .55 * (1 + .10 * np.sin(u * 17)); return x + o[0], -36 + 7 * np.sin(u * 3.0) - w + 2 * w * v * (.8 + .2 * np.sin(u * 31)) + o[1]
    for k in range(26):
        t = k / 60; f = Frame(W, H); U, V = surf(f, lambda u, v: P(u * out3((t + .02) / .05), v), 420, 60); char(f, V, .06 + 1.0 * (t / .36), heat=1.2, rim=.9, wear=np.nan_to_num(.28 * (1 - U)))
        for y, a, l, d in L:
            u = (t - .01) / d
            if 0 < u < 1: x = HOME - (HOME + 40) * (a + (1 - a) * out3(u * 1.4)); f.line(x + o[0], y + o[1], x + l * 70 * (1 - u) + o[0], y + o[1], 1.4, .5, (LIGHT, GOLD, FIRE, RED, WINE)[min(4, int(u * 5))])
        fr.append(f)
    save(OUT, "miss_pass", fr, o)


def thread() -> None:
    """A red hair hung across the hero; it shivers, light runs along it, it swells just before it opens."""
    W, H = 104, 92; o = (52.0, 84.0); fr = []; n = 60; d = (B - A) / np.linalg.norm(B - A); q = np.array([-d[1], d[0]])
    for k in range(36):
        t = -.52 + k / 60; f = Frame(W, H); grow = out3((t + .52) / .07); near = clamp((t + .16) / .16); am = .35 + 1.5 * near
        pt = lambda u: A + (B - A) * u + q * am * math.sin(u * 24 + t * 95) * math.sin(math.pi * u) + o
        for tone, w in ((WINE, 1.6 + 2.6 * near), (RED, 1.1 + 1.6 * near)):
            for i in range(int(n * grow)): p, s = pt(i / n), pt((i + 1) / n); z = math.sin(math.pi * (i + .5) / n) ** .5; f.line(*p, *s, w * z + .3, w * z + .3, tone)
        for i in range(int(n * grow)):
            u = i / n; glint = max(0, 1 - abs((u - (t + .5) * 3.1 % 1.25)) * 9) + near * .8 + (t < -.44)
            p, s = pt(u), pt((i + 1) / n)
            if glint > .22: f.line(*p, *s, 1.0, 1.0, LIGHT if glint > .75 else GOLD if glint > .45 else FIRE)
        fr.append(f)
    save(OUT, "miss_thread", fr, o)


def opened() -> None:
    """The thread opens: a long leaf of black coal between two burning lips, chips thrown to both sides, then it wears away."""
    W, H = 168, 132; o = (84.0, 110.0); r = np.random.default_rng(12); fr = []; M = (A + B) / 2; d = (B - A) / np.linalg.norm(B - A); q = np.array([-d[1], d[0]]); L = 66
    ch = [(r.uniform(-.8, .8), r.choice([-1, 1]), r.uniform(40, 150), r.uniform(-30, 30), r.uniform(1.0, 3.8), r.uniform(0, 6), r.uniform(-12, 12), r.uniform(.3, .6)) for _ in range(44)]
    sm = [(r.uniform(-.7, .7), r.choice([-1, 1]) * r.uniform(4, 16), r.uniform(5, 10), r.uniform(.05, .14), i) for i in range(9)]
    for k in range(40):
        t = k / 60; f = Frame(W, H); w = 10.5 * (out3((t + .008) / .05) * (1 - .55 * clamp((t - .08) / .3))); ln = L * (1 + .25 * out3(t / .12))
        for u, y, s, t0, i in sm:
            z = (t - t0) / .42
            if 0 < z < 1: c = M + d * u * L + q * y * (1 + z * .7) + (0, -10 * z); smoke(f, *(c + o), s * (.6 + z * .6), z, i)
        if t < .10:
            for s in (-1, 1): p, e = M + d * s * ln * .8, M + d * s * (ln + 62 * (1 - t / .1)); f.line(*(p + o), *(e + o), 2.2, .4, LIGHT if t < .05 else GOLD)
        for s in (-1, 1):
            def P(u, v): c = -1 + 2 * u; e = w * np.power(np.clip(1 - c * c, 0, 1), .8) * (1 + .05 * np.sin(u * 23 + s) + .05 * np.sin(u * 71)); y = s * e * (1 - v); return M[0] + d[0] * c * ln + q[0] * y + o[0], M[1] + d[1] * c * ln + q[1] * y + o[1]
            U, V = surf(f, P, 520, 40); char(f, V * .55 if t < .1 else V * .7, 1.05 * clamp((t - .05) / .46), heat=1.5 - 2.4 * t, rim=2.6 if t < .035 else 1.0, wear=np.nan_to_num(.55 * np.abs(U - .5) * clamp(t / .25)))
        for u, s, vq, vd, z, an, sp, life in ch:
            e = t / life
            if e < 1: c = M + d * (u * L + vd * t) + q * s * (4 + vq * t * (1 - .4 * e)) + (0, 150 * t * t); chip(f, *(c + o), an + sp * t, z * (1 - .6 * e), 1.1 - e * 1.7)
        fr.append(f)
    save(OUT, "miss_open", fr, o)


def rip() -> None:
    """The scythe goes home through him: behind the whole length of the blade the dark is torn along, over his head and down to the stones."""
    b = Blade(RIG, "atk_miss_2", mv.PATH2); W, H = 190, 132; o = (118.0, 116.0); T0, T1, KEEP = -.06, .185, .18; r = np.random.default_rng(4); fr = []; ts = np.linspace(T0, T1, 90); I, J = (np.array([b.at(float(t), n) for t in ts]) for n in ("spear", "blade_in"))
    E = np.array([b.at(float(t), "blade_tip") for t in ts]); em = []
    for i in range(52):
        t0 = r.uniform(-.02, .20); k = int((t0 - T0) / (T1 - T0) * 89); k = min(89, k); v = (I[min(89, k + 3)] - I[max(0, k - 3)]) * r.uniform(1.0, 3.4); em.append((t0, *(I[k] + (E[k] - I[k]) * r.uniform(0, .8)), v[0] + r.uniform(-25, 25), v[1] + r.uniform(-30, 30), r.uniform(1.0, 3.6), r.uniform(0, 6), r.uniform(.28, .6)))
    for k in range(48):
        t = -.07 + k / 60; f = Frame(W, H); now = min(t, T1); s0 = max(T0, t - KEEP)
        if now > s0:
            def P(u, v):
                s = now - (now - s0) * u; w = (1.0 - .62 * u ** 1.4) * np.clip((s - T0) / .085, 0, 1); g = lambda X: np.stack([np.interp(s, ts, X[:, j]) for j in (0, 1)]); a, c = g(I), g(J) * .45 + g(E) * .55; m = (a + c) / 2; k = np.clip((s - T0) / .085, 0, 1); a = m + (a - m) * k; p = a + (c - a) * v * w * 1.15; return p[0] + o[0], p[1] + o[1]
            U, V = surf(f, P, 420, 90); a = np.nan_to_num((t - now + (now - s0) * U) / KEEP); char(f, V * .62, .02, heat=1.4, rim=1.15, wear=1.05 * a ** 1.5)
            head = ~np.isnan(U) & (U < .018); f.put(head, LIGHT); f.put(~np.isnan(U) & (U >= .018) & (U < .034), FIRE)
        for t0, x, y, vx, vy, z, an, life in em:
            u = t - t0
            if 0 < u < life: chip(f, x + vx * u + o[0], min(o[1] + 1, y + vy * u + 170 * u * u + o[1]), an + 8 * u, z * (1 - .5 * u / life), 1.15 - 1.6 * u / life)
        fr.append(f)
    save(OUT, "miss_rip", fr, o)


def gash(name: str, a, c, wide: float, seed: int, pull) -> None:
    """On the hero: the flesh of the light is gone, black coal between hot lips; it pulls towards `pull` and closes."""
    W, H = 120, 104; o = np.array([60.0, 52.0]); r = np.random.default_rng(seed); fr = []; a, c = np.array(a, float), np.array(c, float); d = (c - a) / np.linalg.norm(c - a); q = np.array([-d[1], d[0]]); L = np.linalg.norm(c - a)
    ch = [(r.uniform(.1, .9), pull[0] * r.uniform(.3, 1.4) + r.uniform(-30, 30), pull[1] * r.uniform(.3, 1.4) + r.uniform(-40, 40), r.uniform(.9, 3.2), r.uniform(0, 6), r.uniform(.25, .6)) for _ in range(30)]
    st = [(r.uniform(.15, .85), r.uniform(.5, 1.0), r.uniform(-8, 8), r.uniform(0, .05)) for _ in range(7)]
    for k in range(38):
        t = (k + .5) / 60; f = Frame(W, H); w = wide * out3(t / .045) * (1 - clamp((t - .14) / .42) ** 1.3); run = out3(t / .05)
        for u, l, b, t0 in st:      # light torn out of him, long and straight, that goes out from its root
            z = (t - t0) / .30
            if 0 < z < 1:
                p = a + d * L * u; e = np.array(pull, float) / np.hypot(*pull) * 52 * l; s, m = z ** 1.6, min(1, z * 3.2)
                for tone, v in ((WINE, 3.0), (FIRE, 1.9), (LIGHT, .9)): f.line(*(p + e * s + (0, b * s) + o), *(p + e * m + (0, b * m) + o), .4, v * (1 - z) + .4, tone)
        for s in (-1, 1):
            def P(u, v): e = w * np.power(np.sin(np.pi * np.clip(u, 0, 1)), .75) * (1 + .06 * np.sin(u * 13 + seed + s) + .06 * np.sin(u * 47)); y = s * e * (1 - v) + 2.0 * np.sin(u * 3 + seed); return a[0] + d[0] * L * u * run + q[0] * y + o[0], a[1] + d[1] * L * u * run + q[1] * y + o[1]
            U, V = surf(f, P, 260, 30); char(f, V * .6, .9 * clamp((t - .16) / .5), heat=1.6 - 1.5 * t, rim=2.4 if t < .04 else 1.1)
        for u, vx, vy, z, an, life in ch:
            e = t / life
            if e < 1: p = a + d * L * u + (vx * t, vy * t + 150 * t * t) + o; chip(f, *p, an + 9 * t, z * (1 - .5 * e), 1.1 - 1.6 * e)
        fr.append(f)
    save(OUT, name, fr, tuple(o))


def coal_man(name: str, clipt: float, x0: float, gather: bool) -> None:
    """His figure in coal: it falls apart where he leaves, and where he comes back it runs together first, then drops off him."""
    a, g = figure(RIG, "atk_miss_2", clipt, "halo"); mask = a[..., 3] > 127; H, W = mask.shape; V = rim_of(mask); o = (g[0] - x0, g[1]); r = np.random.default_rng(3 if gather else 6); fr = []; ys, xs = np.nonzero(mask); pick = r.choice(len(xs), 40, replace=False); IN = .22 if gather else 0.0
    ch = [(xs[i], ys[i], r.uniform(-40, 40), r.uniform(-50, 6), r.uniform(1.2, 3.2), r.uniform(0, 6), r.uniform(-9, 9), r.uniform(0, .16)) for i in pick]
    for k in range(round((IN + .52) * 60)):
        t = k / 60 - IN; f = Frame(W, H)
        if t < 0: char(f, V * .62, .05 + .85 * (-t / IN), heat=1.3, rim=.7, wear=.3 * (f.y / H - .5)); d = -t
        else: char(f, V * .62, .05 + 1.15 * (t / .42) ** 1.1, heat=1.3 - 2 * t, rim=.7, wear=.4 * (1 - f.y / H) * min(1, t / .15)); d = t
        for x, y, vx, vy, s, an, w, t0 in ch:
            u = d - t0 * (0 if t < 0 else 1)
            if t < 0: q = -t / IN; chip(f, x + vx * 1.1 * q, y + vy * .7 * q, an + w * q, s * (1 - .5 * q), 1.0 - q)
            elif 0 < u < .4: chip(f, x + vx * u, min(g[1] + 1, y + vy * u + 190 * u * u), an + w * u, s * (1 - u), 1 - u * 2.8)
        fr.append(f)
    save(OUT, name, fr, o)


def back() -> None: coal_man("miss_leave", .62 + mv.LEFT - .001, (mv.BACK - 34) / 4.96, False); coal_man("miss_home", .62 + mv.BACKIN + .02, HOME, True)
def gash_1() -> None: gash("miss_gash_1", (24, -26), (-23, 24), 7.0, 3, (90, -90))
def gash_2() -> None: gash("miss_gash_2", (29, 4), (-31, -11), 8.5, 9, (-170, -40))


if __name__ == "__main__":
    for n in sys.argv[3:] or ["shell", "passed", "thread", "opened", "rip", "gash_1", "gash_2", "back"]: globals()[n]()
