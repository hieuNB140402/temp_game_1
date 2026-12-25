"""What several moves cut with, in black char: Trail (the dark torn along behind the blade, with coal thrown off it) and wound (the cut on the hero)."""
import math

import numpy as np

from blade import Blade
from char import char, chip, surf
from kit import FIRE, INK, LIGHT, WINE, Frame, save

clamp = lambda u: max(0.0, min(1.0, u)); out3 = lambda u: 1 - (1 - clamp(u)) ** 3


class Trail:
    def __init__(self, b: Blade, t0: float, t1: float, keep: float, seed: int, n: int = 44, deep: float = 1.15, thin: float = .62, grow: float = .085, floor: bool = True, off: float = .02):
        self.t0, self.t1, self.keep, self.deep, self.thin, self.grow, self.floor = t0, t1, keep, deep, thin, grow, floor; r = np.random.default_rng(seed); self.ts = np.linspace(t0, t1, 120)
        self.I, J, self.E = (np.array([b.at(float(t), n_) for t in self.ts]) for n_ in ("spear", "blade_in", "blade_tip")); self.In = J * .45 + self.E * .55; self.em = []
        for i in range(n):
            s = r.uniform(t0 + off, t1); k = min(119, int((s - t0) / (t1 - t0) * 119)); v = (self.I[min(119, k + 4)] - self.I[max(0, k - 4)]) * r.uniform(.8, 2.8)
            self.em.append((s, *(self.I[k] + (self.E[k] - self.I[k]) * r.uniform(0, .8)), v[0] + r.uniform(-25, 25), v[1] + r.uniform(-30, 30), r.uniform(1.0, 3.6), r.uniform(0, 6), r.uniform(.28, .6)))

    def draw(self, f: Frame, o: tuple, t: float) -> None:
        now = min(t, self.t1); s0 = max(self.t0, t - self.keep); g = lambda X, s: np.stack([np.interp(s, self.ts, X[:, j]) for j in (0, 1)])
        if now > s0:
            def P(u, v):
                s = now - (now - s0) * u; k = np.clip((s - self.t0) / self.grow, 0, 1); w = (1.0 - self.thin * u ** 1.4) * k; a, c = g(self.I, s), g(self.In, s); m = (a + c) / 2; a = m + (a - m) * k; p = a + (c - a) * v * w * self.deep; return p[0] + o[0], p[1] + o[1]
            U, V = surf(f, P, 460, 90); a = np.nan_to_num((t - now + (now - s0) * U) / self.keep); char(f, V * .62, .02, heat=1.4, rim=1.15, wear=1.05 * a ** 1.5); h = ~np.isnan(U) & (t <= self.t1); f.put(h & (U < .018), LIGHT); f.put(h & (U >= .018) & (U < .034), FIRE)
        for t0, x, y, vx, vy, z, an, life in self.em:
            u = t - t0
            if 0 < u < life: q = y + vy * u + 170 * u * u; chip(f, x + vx * u + o[0], (min(1.0, q) if self.floor else q) + o[1], an + 8 * u, z * (1 - .5 * u / life), 1.15 - 1.6 * u / life)

    def sheet(self, out, name: str, w: int, h: int, o: tuple, lead: float, n: int, extra=None) -> None:
        fr = []
        for k in range(n):
            f = Frame(w, h); t = lead + k / 60
            if extra: extra(f, o, t, False)
            self.draw(f, o, t)
            if extra: extra(f, o, t, True)
            fr.append(f)
        save(out, name, fr, o)


def wound(out, name: str, a, c, wide: float, seed: int, pull, size=(120, 104), hold: float = .14) -> None:
    """On the hero: black coal between hot lips; light is torn out of it towards `pull`, then it closes."""
    W, H = size; o = np.array([W / 2, H / 2]); r = np.random.default_rng(seed); fr = []; a, c = np.array(a, float), np.array(c, float); d = (c - a) / np.linalg.norm(c - a); q = np.array([-d[1], d[0]]); L = np.linalg.norm(c - a)
    ch = [(r.uniform(.1, .9), pull[0] * r.uniform(.3, 1.4) + r.uniform(-30, 30), pull[1] * r.uniform(.3, 1.4) + r.uniform(-40, 40), r.uniform(.9, 3.2), r.uniform(0, 6), r.uniform(.25, .6)) for _ in range(30)]
    st = [(r.uniform(.15, .85), r.uniform(.5, 1.0), r.uniform(-8, 8), r.uniform(0, .05)) for _ in range(7)]
    for k in range(38):
        t = (k + .5) / 60; f = Frame(W, H); w = wide * out3(t / .045) * (1 - clamp((t - hold) / .42) ** 1.3); run = out3(t / .05)
        for u, l, b, t0 in st:
            z = (t - t0) / .30
            if 0 < z < 1:
                p = a + d * L * u; e = np.array(pull, float) / np.hypot(*pull) * 52 * l; s, m = z ** 1.6, min(1, z * 3.2)
                for tone, v in ((WINE, 3.0), (FIRE, 1.9), (LIGHT, .9)): f.line(*(p + e * s + (0, b * s) + o), *(p + e * m + (0, b * m) + o), .4, v * (1 - z) + .4, tone)
        for s in (-1, 1):
            def P(u, v): e = w * np.power(np.sin(np.pi * np.clip(u, 0, 1)), .75) * (1 + .06 * np.sin(u * 13 + seed + s) + .06 * np.sin(u * 47)); y = s * e * (1 - v) + 2.0 * np.sin(u * 3 + seed); return a[0] + d[0] * L * u * run + q[0] * y + o[0], a[1] + d[1] * L * u * run + q[1] * y + o[1]
            U, V = surf(f, P, 260, 30); char(f, V * .6, .9 * clamp((t - hold - .02) / .5), heat=1.6 - 1.5 * t, rim=2.4 if t < .04 else 1.1)
        for u, vx, vy, z, an, life in ch:
            e = t / life
            if e < 1: p = a + d * L * u + (vx * t, vy * t + 150 * t * t) + o; chip(f, *p, an + 9 * t, z * (1 - .5 * e), 1.1 - 1.6 * e)
        fr.append(f)
    save(out, name, fr, tuple(o))
