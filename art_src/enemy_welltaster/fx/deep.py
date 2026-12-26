"""The Bottom of the Well in well water (Task 20.183): squall_1 / squall_2 (what a stroke of the wings throws: hard air full of black drops), squall_hit (it parts round him), deep_pour (he turns his hand over), and the
well: deep_back / deep_front (real blocks pushed up out of the floor in a ring, the water climbing in it, then a column as thick as the shaft), deep_over (the water before him: only when it takes him).
python -I deep.py <vfx dir> [names]   (the blocks are the Gravelayer's: ../../enemy_gravelayer/fx/earth.py)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools"), str(Path(__file__).resolve().parents[2] / "enemy_gravelayer/fx")]
import earth as e  # noqa: E402
import murk as mk  # noqa: E402
import wt_attacks as wa  # noqa: E402
from gulp import wet  # noqa: E402

AIR = ((58, 76, 82), (104, 126, 128), (164, 184, 178))


def thread(a, ink, P, c) -> None:
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for v in np.linspace(0, 1, int(max(abs(x1 - x0), abs(y1 - y0))) + 2):
            X, Y = int(x0 + (x1 - x0) * v + ink.x0), int(y0 + (y1 - y0) * v + ink.y0)
            if 0 <= X < ink.w and 0 <= Y < ink.h: a[Y, X] = (*c, 255)


def squall(o) -> None:
    """It flies to the left; its front bellies out, the air behind it is combed into long curves; the drops in it are drawn out by the speed."""
    w, h = 150, 116
    for j, (name, seed) in enumerate((("squall_1", 3), ("squall_2", 9)), 1):
        q = np.random.default_rng(seed); tilt = -.28 if j == 1 else .30; bow = lambda v: 16 * v * v - 10; T = [(q.uniform(-1, 1), q.uniform(18, 62), q.uniform(0, 14), int(q.integers(0, 3)), q.uniform(-1, 1), q.uniform(0, .06)) for _ in range(30)]; W = [(q.uniform(-1, 1), abs(q.normal(0, 11)), q.uniform(.7, 2.3), q.uniform(4, 13), q.uniform(-.5, .5)) for _ in range(46 if j == 1 else 62)]; L = [(v, abs(q.normal(0, 10)) + 2, q.uniform(9, 20), q.uniform(1.6, 3.1), q.uniform(-.7, .7), q.uniform(0, 6)) for v in np.linspace(-.85, .85, 9) + q.normal(0, .06, 9)]; Z = [(q.uniform(-.9, .9), q.uniform(4, 30), q.uniform(4, 9), q.choice((-1, 1)), int(q.integers(0, 3))) for _ in range(7)]; fire = mk.Burn(h, w)

        def draw(a, ink, t, k, T=T, W=W, tilt=tilt):
            g = min(1, (t + .03) / .12); S = 44 * (.55 + .45 * g); at = lambda v, b: (bow(v) + b, v * S + (b + 10) * tilt * .35)
            for v, l, lag, c, cur, t0 in T:
                if t < t0: continue
                l = l * g; x0, y0 = at(v, lag); thread(a, ink, [(x0 + l * u, y0 + 7 * cur * u * u + v * 5 * u) for u in np.linspace(0, 1, 7)], AIR[c])
            for v, b, r, s_, c in Z:                                      # where the air rolls over itself
                x, y = at(v, b); G_ = np.linspace(0, 1, 16); thread(a, ink, [(x + r * (1 - .75 * u) * math.cos(s_ * (u * 7 + t * 24)) + 3 * u, y + r * .7 * (1 - .75 * u) * math.sin(s_ * (u * 7 + t * 24))) for u in G_], AIR[c])
            ink.clear()
            for v, b, r, l, d in W: x, y = at(v, b); y += 2.2 * math.sin(t * 40 + v * 9); ink.cap((x, y), (x + l * g, y + d * l * .3 + v * 1.5), r, r * .35)
            for v, b, l, r, cur, ph in L:                             # torn rags of water that tumble in it, no blade in front
                x, y = at(v, b); P_ = [(x + l * u * g, y + 3.2 * math.sin(u * 3.4 + ph + t * 26) * u + cur * 6 * u) for u in np.linspace(0, 1, 8)]; [ink.cap(P_[i], P_[i + 1], r * (1 - .8 * i / 7) * (.75 + .25 * math.sin(i * 2 + ph)), r * (1 - .8 * (i + 1) / 7) * (.75 + .25 * math.sin(i * 2 + 2 + ph))) for i in range(7)]
            ink.paint(a); fire.draw(a, ink.m, t, .30)
        mk.film(o, name, 18, w, h, 50, 58, lambda t, dt: None, draw)


def struck(o) -> None:
    """It breaks on him: the water goes over his head and under his arm, the air closes again behind him."""
    q = np.random.default_rng(51); w, h = 160, 116; y = -38; F = [mk.Fling(q, 8, 7, y - 6, math.radians(-152), .24, (170, 380), r=(1.1, 2.8), beads=11, spread=.08), mk.Fling(q, 8, 7, y + 6, math.radians(160), .24, (170, 380), r=(1.1, 2.8), beads=11, spread=.08), mk.Fling(q, 5, 8, y, math.radians(-90), 1.0, (60, 170), r=(.8, 1.8), beads=6)]; fire = mk.Burn(h, w); T = [(q.uniform(.2, 1) * s, q.uniform(0, .07), int(q.integers(0, 3)), q.uniform(30, 60)) for s in (-1, 1) for _ in range(9)]

    def draw(a, ink, t, k):
        for v, t0, c, l in T:
            u = (t - t0) / .20
            if 0 < u < 1: P = [(18 - 100 * s, y + v * (12 + 20 * math.sin(math.pi * np.clip(s * 1.3, 0, 1)))) for s in np.linspace(max(0, u * 1.35 - l / 100), min(1, u * 1.35), 9)]; thread(a, ink, P, AIR[c])
        wet(F, fire, a, ink, t, .3, .15, 1, None, .28, .18)
    mk.film(o, "squall_hit", 38, w, h, 112, 100, lambda t, dt: [f.step(t, dt) for f in F], draw)


def pour(o) -> None:
    q = np.random.default_rng(61); w, h = 44, 92; H = 74; src = lambda t: (1.2 * math.sin(t * 17), -H); F = mk.stream(q, src, 0, .42, 4, 90, (1.0, 2.2), (0, 0), (0, 40), (1.3, 0), 4); fire = mk.Burn(h, w)
    mk.film(o, "deep_pour", 54, w, h, 22, 82, F.step, lambda a, ink, t, k: wet([F], fire, a, ink, t, .3, .15, 1, None, .55, .8), pivot=(22, 82 - H))


class Pane:                                                            # earth.py paints on a sheet; this is one picture of murk's
    def __init__(self, a, ink): self.f, self.w, self.h, self.x, self.y = [a], ink.w, ink.h, ink.X + ink.x0, ink.Y + ink.y0
    put = e.st.Sheet.put
    dot = e.st.Sheet.dot


MOSSY = [(14, 18, 19), (34, 41, 41), (58, 67, 63), (88, 99, 90), (124, 136, 120), (166, 178, 156)]
RX, RZ = 31.0, 21.0


def trunk(ink, t, u, P, rise, hold, fall) -> None:
    """The column: several spouts pressed together in the shaft, each with its own height, lumps running up it, its head torn; they come apart as they lose their force."""
    z = max(0.0, 1 - max(0, u - hold) / fall)
    for j, (x0, H, r) in enumerate(P):
        H = H * min(1, u / rise) ** .6; m = 15; Y = np.linspace(-5, -H, m); X_ = x0 * (1 - .25 * np.linspace(0, 1, m)) * (1 + .5 * max(0, u - hold) / fall) + 2.2 * np.sin(Y * .13 + t * 31 + j * 2); W_ = r * (.72 + .38 * np.sin(Y * .24 + t * 46 + j * 1.7)) * (1 - .55 * np.linspace(0, 1, m) ** 2) * z ** .7
        for i in range(m - 1):
            if z > .55 or math.sin(i * 2.3 + j * 5) > -.9 + 1.7 * (.55 - z): ink.cap((X_[i], Y[i]), (X_[i + 1], Y[i + 1]), W_[i], W_[i + 1])


def well(o) -> None:
    T0 = wa.OPEN_3; n = int((1.02 - T0) * 60); w, h = 200, 196; cx, cy = 100, 168; q = np.random.default_rng(8); M = 15; B = []
    for c in range(3):
        for i in range(M):
            g = math.tau * (i + .5 * (c % 2)) / M; far = math.sin(g) < -.12
            if c == 2 and (not far or i % 4 == 1) or c == 1 and not far and i in (3, 8): continue                             # an old wall: its top course is broken, lower in front of him
            B.append((c, g, e.Solid(q, (6.6 + q.uniform(-.5, .4), 3.5, 3.4), 4, q.random() < .3, None, MOSSY), .10 + .12 * c + q.uniform(0, .13), q.uniform(-.10, .10), q.uniform(-.06, .06)))
    K = -T0; up = {}

    def lift(t, b) -> float:
        u = (t - b) / .15
        if u <= 0: return 0.0
        return 1 + .10 * math.sin(min(1, (u - 1) / .8) * math.pi) if u > 1 else 1 - (1 - u) ** 3
    for name, seed in (("deep_back", 71), ("deep_front", 72)):
        r = np.random.default_rng(seed); back = name == "deep_back"; share = 1.0 if back else .28; N = lambda m: max(1, int(m * share))
        F = [mk.Fling(r, N(22), 0, -10, math.radians(-90), .16, (260, 470), t0=K, r=(2.6, 5.6) if back else (1.2, 2.4), beads=15, spread=.16, drag=.8), mk.Fling(r, N(9), -13, -14, math.radians(-112), .26, (150, 330), t0=K + .03, r=(1.4, 3.2) if back else (1, 2), beads=11), mk.Fling(r, N(9), 13, -14, math.radians(-68), .26, (150, 330), t0=K + .03, r=(1.4, 3.2) if back else (1, 2), beads=11)]
        for f in F[0].f: f["p"][:, 0] += r.uniform(-11, 11)
        G = e.Grains(r, 170, (-38, 38), (-26, 26), (-60, 60), (30, 150), t0=(.08, .42), end=(.6, .95), moss=.2); D = [(.10 + .3 * r.random(), RX * 1.1 * math.cos(g), RZ * 1.1 * math.sin(g) * e.SN, 12 * math.cos(g), r.uniform(3, 10), r.uniform(3.5, 6.5), r.uniform(.3, .55)) for g in r.uniform(0, math.tau, 22) if (math.sin(g) < 0) == back]; fire = mk.Burn(h, w)

        def core(ink, t):
            u = t - K
            if back and 0 <= u < .42:
                trunk(ink, t, u, ((-17, 66, 6.0), (-9, 100, 7.0), (0, 118, 7.6), (9, 92, 7.0), (17, 74, 6.0)), .10, .15, .24)

        def draw(a, ink, t, k):
            s = Pane(a, ink); sink = min(1, max(0, (t - K - .62) / .34)); X, Z = ink.X, ink.Y / e.SN; R = np.hypot(X / RX, Z / RZ); open_ = min(1, t / .24)
            if back:
                m = R < .92 * open_ * (1 - sink); a[m] = (*mk.PIT, 255); lev = min(1, max(0, (t - .30) / (K - .30))); n_ = mk._N[(ink.Y * 5 + t * 60).astype(int) % 256, (X * 2 + 6 * np.sin(t * 9)).astype(int) % 256]; wat = m & (R < .55 + .35 * lev) & (t > .3)
                a[wat] = (*mk.DEEP, 255); a[wat & (np.abs(np.sin(R * 13 - t * 15)) > .90) & (n_ > .45)] = (*mk.WET, 255); a[wat & (n_ > .965 - .06 * lev)] = (*mk.THIN, 255); a[wat & (R > .5 + .35 * lev) & (n_ > 1 - .5 * lev)] = (*mk.FIRE[1], 255)
            shake = lev_ = max(0, min(1, (t - .55) / (K - .55))) * (t < K + .12)
            wet(F, fire, a, ink, t, .34 if back else .2, .25, 1.25, lambda i: core(i, t), .75, K + .42)                       # the water stands in the shaft: the near wall is before it
            for c, g, S, b, yaw, roll in sorted(B, key=lambda i: math.sin(i[1]) * 100 + i[0]):
                far = math.sin(g) < -.12
                if far != back: continue
                y = -7.0 * c - 3.5 + 25 * (1 - lift(t, b)) + 26 * sink ** 2; j = .55 * lev_ * math.sin(t * 190 + b * 90)
                if y > 5: continue
                M_ = e.rot((0, 1, 0), -g + math.pi / 2 + yaw) @ e.rot((0, 0, 1), roll + .02 * j); S.draw(s, 0, cx, cy, (RX * math.cos(g) + j, y, RZ * math.sin(g)), M_, buried=True)
            e.puffs(s, 0, cx, cy, t, D); G.draw(s, 0, cx, cy, t, not back)
        mk.film(o, name, n, w, h, cx, cy, lambda t, dt: ([f.step(t, dt) for f in F], G.step(t, dt)), draw)
    r = np.random.default_rng(73); F2 = [mk.Fling(r, 9, 0, -10, math.radians(-90), .22, (200, 400), r=(1.8, 3.8), beads=12, spread=.12, drag=.8), mk.Fling(r, 6, 0, -30, math.radians(-90), 1.1, (90, 230), r=(1.2, 2.6), beads=8)]; fire2 = mk.Burn(h, w)

    def swallow(ink, t):
        if t < .24: trunk(ink, t, t + .02, ((-12, 50, 5.4), (-4, 72, 6.2), (5, 60, 6.0), (13, 44, 5.2)), .07, .09, .15)
    mk.film(o, "deep_over", 46, w, h, cx, cy, lambda t, dt: [f.step(t, dt) for f in F2], lambda a, ink, t, k: wet(F2, fire2, a, ink, t, .34, .2, 1.2, lambda i: swallow(i, t), .34, .32))


ALL = {"squall": squall, "struck": struck, "pour": pour, "well": well}
if __name__ == "__main__":
    for n_ in sys.argv[2:] or ALL: ALL[n_](Path(sys.argv[1]))
