"""A Sip in well water (Task 20.183): gulp_skim (coming in, his hand draws a furrow of water over the stones), gulp_rise (the scoop: a sheet of it torn up after the hand), gulp_hit (it goes over the hero and runs down
him), gulp_draw (it is called back into the palm), gulp_back / gulp_front (the palm drives it through him).   python -I gulp.py <rig.json> <vfx dir> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import murk as mk  # noqa: E402
import wt_attacks as wa  # noqa: E402
from rigpath import RigPath  # noqa: E402

K = 3.31 / 4.96


def hand(rp, clip, t, reach) -> tuple: x, y = rp.point(clip, "palm", t); return x * K + reach / 4.96, y * K      # his palm off the hero's ground point


def base(t) -> float:
    way = wa.WAY_1; a = way[0]
    for b in way[1:]:
        if t <= b[0]: u = max(0, (t - a[0]) / (b[0] - a[0])); return 561.6 + (wa.REACH_1 - 561.6) * (a[1] + (b[1] - a[1]) * u)
        a = b
    return wa.REACH_1


def wet(F, fire, a, ink, t, much=.4, dry=.35, tall=1.0, more=None, life=.42, out=.30) -> None:
    """`life`: how long a string stays water; `out`: when the fire on it is dead"""
    ink.clear(); [f.draw(ink, t, dry, life) for f in F]; more and more(ink); ink.paint(a); fire.draw(a, ink.m, t, much * min(1.0, max(0.0, (out - t) / .12)), tall)


def skim(rp, o) -> None:
    q = np.random.default_rng(17); w, h = 130, 44; src = lambda t: (base(-.42 + t) / 4.96 + rp.point("atk_sip_1", "palm", wa.START_1 - .42 + t)[0] * K, -1.0); F = mk.stream(q, src, .09, .38, 9, 130, (.8, 1.9), (.05, .40), (0, -56), (2, 0), 24); fire = mk.Burn(h, w)
    mk.film(o, "gulp_skim", 46, w, h, 12, 38, F.step, lambda a, ink, t, k: wet([F], fire, a, ink, t, .4, .15, 1, None, .25, .55))


def rise(rp, o) -> None:
    q = np.random.default_rng(7); w, h = 128, 128; src = lambda t: hand(rp, "atk_sip_1", wa.START_1 - .1 + t, wa.REACH_1); F = [mk.stream(q, src, 0, .20, 13, 130, (.9, 2.3), (.06, .40), (-46, -36), 8.5, 12), mk.stream(q, src, .02, .18, 5, 90, (.6, 1.2), (.3, .6), (-30, -10), 11.0, 26)]; fire = mk.Burn(h, w)
    mk.film(o, "gulp_rise", 44, w, h, 56, 118, lambda t, dt: [f.step(t, dt) for f in F], lambda a, ink, t, k: wet(F, fire, a, ink, t, .42, .2, 1.0, None, .30, .30))


def splash(rp, o) -> None:
    """Up his front, over his shoulder and away behind; what stays runs down him."""
    q = np.random.default_rng(13); w, h = 136, 112; y = -38; F = [mk.Fling(q, 6, -2, y, math.radians(-112), .42, (150, 330), r=(1.6, 3.6), beads=11, spread=.07), mk.Fling(q, 5, -4, y, math.radians(-158), .35, (120, 260), r=(1.2, 2.8), beads=9), mk.Fling(q, 2, 5, y, math.radians(-55), .4, (70, 160), r=(1, 2.2), beads=7)]; fire = mk.Burn(h, w)
    R = [(q.uniform(-9, 8), y - q.uniform(-4, 8), q.uniform(14, 34), q.uniform(.04, .14), q.uniform(.7, 1.3)) for _ in range(7)]

    def runs(ink, t):                                                  # down his breastplate
        for x, y0, v, b, r in R:
            u = t - b; z = max(0, 1 - max(0, u - .32) / .2)
            if u > 0 and z > 0: ink.cap((x, y0 + v * max(0, u - .10)), (x + .6 * math.sin(y0), y0 + v * u * 1.5), r * .55 * z, r * z)
    mk.film(o, "gulp_hit", 44, w, h, 84, 100, lambda t, dt: [f.step(t, dt) for f in F], lambda a, ink, t, k: wet(F, fire, a, ink, t, .3, .2, 1, lambda i: runs(i, t), .30, .16))


def draw_in(rp, o) -> None:
    q = np.random.default_rng(2); w = h = 72; T = [(q.uniform(0, math.tau), q.uniform(15, 33), q.uniform(0, .13), q.uniform(.6, 1.7), q.uniform(.7, 1.7)) for _ in range(20)]; fire = mk.Burn(h, w)

    def more(ink, t):
        for g, r, b, turn, th in T:
            u = (t - b) / .22
            if not 0 < u < 1.25: continue
            f = lambda v: (lambda e: (r * (1 - e) * math.cos(g + turn * e), r * (1 - e) * .85 * math.sin(g + turn * e)))(np.clip(v, 0, 1) ** 2.1)
            for i in range(5): ink.cap(f(u - i * .07), f(u - (i + 1) * .07), th * (1 - i * .17), th * (1 - (i + 1) * .17))
        ball = 5.6 * min(1, t / .26) ** 1.5; ink.dot((.5 * math.sin(t * 60), .5 * math.cos(t * 47)), ball * (.93 + .07 * math.sin(t * 50)))
    mk.film(o, "gulp_draw", 22, w, h, 36, 36, lambda t, dt: None, lambda a, ink, t, k: wet([], fire, a, ink, t, .5, .3, 1.1, lambda i: more(i, t)))


def drive(rp, o) -> None:
    """One heavy jet: it is pressed flat in the palm, goes through him, stretches out behind him, necks and falls; the pool burns a moment."""
    x, y = hand(rp, "atk_sip_2", wa.LEAD_1 + .02, wa.REACH_1); w, h = 184, 124; cx, cy = 140, 108
    for name, seed, share in (("gulp_back", 23, 1.0), ("gulp_front", 24, .3)):
        q = np.random.default_rng(seed); back = share == 1; N = lambda n: max(1, int(n * share)); F = [mk.Fling(q, N(13), x, y, math.pi, .16, (260, 480), r=(2.2, 4.8) if back else (1, 2), beads=13, spread=.10, drag=1.9), mk.Fling(q, N(8), x, y, math.pi - .5, .3, (160, 330), r=(1.4, 3.2) if back else (.9, 1.8), beads=10, spread=.07), mk.Fling(q, N(8), x, y, math.pi + .5, .3, (130, 300), r=(1.4, 3.0) if back else (.9, 1.8), beads=10, spread=.07), mk.Fling(q, 5, x + 3, y, math.radians(-60), .9, (60, 140), r=(.8, 1.7), beads=6)]; fire = mk.Burn(h, w)

        def core(ink, t):
            u = t / .13
            if back and u < 1: L = 62 * min(1, u * 2.2); [ink.cap((x - L * i / 8, y + 1.5 * math.sin(i * 1.7 - t * 60)), (x - L * (i + 1) / 8, y + 1.5 * math.sin((i + 1) * 1.7 - t * 60)), (6.5 - i * .45) * (1 - u ** 3), (6.5 - (i + 1) * .45) * (1 - u ** 3)) for i in range(8)]
        mk.film(o, name, 60, w, h, cx, cy, lambda t, dt: [f.step(t, dt) for f in F], lambda a, ink, t, k: wet(F, fire, a, ink, t, .36 if back else .2, .3, 1.2, lambda i: core(i, t), .36, .30))


ALL = {"skim": skim, "rise": rise, "hit": splash, "draw": draw_in, "drive": drive}
if __name__ == "__main__":
    R_ = RigPath(sys.argv[1])
    for n_ in sys.argv[3:] or ALL: ALL[n_](R_, Path(sys.argv[2]))
