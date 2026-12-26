"""What the tail of The Well Rope does to the hero and the floor (Task 20.183): lash_trip (the hook is hauled through his calves), lash_back / lash_front (it comes down and the floor gives: slabs, dust, a wall of
well water to both sides), lash_hit (the cut over his shoulder).   python -I lash.py <vfx dir> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import murk as mk  # noqa: E402
from gulp import wet  # noqa: E402

LINE = (12, 15, 17)


def crack(a, ink, pts, u) -> None:
    """A dark break in the paving, grown to share u, with a lit lip."""
    n = len(pts) - 1
    for i in range(n):
        q = min(1.0, u * n - i)
        if q <= 0: break
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for v in np.linspace(0, q, int(abs(x1 - x0) + abs(y1 - y0)) + 2):
            X, Y = int(x0 + (x1 - x0) * v + ink.x0), int(y0 + (y1 - y0) * v + ink.y0)
            if 0 < Y < ink.h - 2 and 0 <= X < ink.w: a[Y:Y + 1 + (i < n / 2), X] = (*LINE, 255); a[Y + 1 + (i < n / 2), X] = (*mk.STONE[2], 255)


def trip(o) -> None:
    q = np.random.default_rng(31); w, h = 150, 86; F = [mk.Fling(q, 9, -8, -7, math.radians(-14), .30, (170, 360), r=(1.2, 3.0), beads=11, spread=.09), mk.Fling(q, 5, -6, -6, math.radians(-62), .4, (100, 220), r=(1, 2.2), beads=8)]; R = mk.Rubble(q, 16, 2, 15, (50, 150), 9); fire = mk.Burn(h, w)

    def draw(a, ink, t, k):
        if t < .55: crack(a, ink, [(-20, 0), (-9, 1), (3, 0), (16, 2), (27, 1)], min(1, t / .05))
        R.draw(a, ink, t); wet(F, fire, a, ink, t, .34, .2, 1, None, .32, .24); mk.flash(a, ink, 0, -8, math.radians(-4), 34, k, 2.4)
    mk.film(o, "lash_trip", 44, w, h, 58, 78, lambda t, dt: [f.step(t, dt) for f in F], draw)


def slam(o) -> None:
    w, h = 190, 120
    for name, seed, share in (("lash_back", 32, 1.0), ("lash_front", 33, .5)):
        q = np.random.default_rng(seed); back = share == 1; N = lambda n: max(1, int(n * share))
        F = [mk.Fling(q, N(11), -9, -2, math.radians(-128), .34, (170, 400), r=(1.8, 4.2) if back else (1.2, 2.4), beads=12, spread=.09), mk.Fling(q, N(11), 9, -2, math.radians(-52), .34, (170, 400), r=(1.8, 4.2) if back else (1.2, 2.4), beads=12, spread=.09), mk.Fling(q, N(6), 0, -2, math.radians(-90), .3, (120, 300), r=(1.4, 3.0) if back else (1, 1.8), beads=9), mk.Fling(q, N(5), -12, -2, math.radians(-168), .1, (160, 330), r=(1, 2.2), beads=8), mk.Fling(q, N(5), 12, -2, math.radians(-12), .1, (160, 330), r=(1, 2.2), beads=8)]
        R = mk.Rubble(q, 34 if back else 18, 0, 26, (90, 250), 14 if back else 8); fire = mk.Burn(h, w); C = [[(-4, 0), (-15, 2), (-27, 0), (-40, 3), (-52, 2)], [(5, 0), (17, 3), (30, 1), (44, 4)], [(-6, 1), (-14, 7), (-28, 9)], [(6, 2), (16, 8), (31, 9)]]

        def draw(a, ink, t, k):
            if back and t < .8: [crack(a, ink, c, min(1, t / .06)) for c in C]
            R.draw(a, ink, t); wet(F, fire, a, ink, t, .36 if back else .22, .3, 1.1, None, .42, .28)
        mk.film(o, name, 58, w, h, 95, 106, lambda t, dt: [f.step(t, dt) for f in F], draw)


def cut(o) -> None:
    """The lash itself, from his far shoulder down across him: a white line, and black water wiped off along it."""
    q = np.random.default_rng(35); w, h = 124, 104; A = math.radians(118); F = [mk.Fling(q, 2, 11 - 24 * u, -58 + 44 * u, math.radians(212 - 50 * u), .3, (70, 270), t0=.01 + .03 * u, r=(.9, 2.2), beads=9, spread=.06) for u in np.linspace(0, 1, 9)]; fire = mk.Burn(h, w)

    def draw(a, ink, t, k): wet(F, fire, a, ink, t, .3, .15, 1, None, .26, .16); mk.flash(a, ink, -1, -36, A, 40, k, 3.0)
    mk.film(o, "lash_hit", 34, w, h, 76, 92, lambda t, dt: [f.step(t, dt) for f in F], draw)


ALL = {"trip": trip, "slam": slam, "cut": cut}
if __name__ == "__main__":
    for n_ in sys.argv[2:] or ALL: ALL[n_](Path(sys.argv[1]))
