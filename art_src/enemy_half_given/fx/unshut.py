"""Finish It since Task 20.183. Usage: python -I unshut.py <vfx dir> <rig dir> [1 2 3 hits]     anchor: the hero's feet
unshut_1_back / _front: a scratch behind the hero is torn open and the knife comes through at his back   unshut_2: the same over his head   unshut_3: before him, as tall as he is, and the whole blade sweeps out of it
unshut_through, unshut_fallen, unshut_severed: the cuts in the hero. The knife is his own iron (the rig's sword.png, no glow) with his blood running along it."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

H0 = Path(__file__).resolve().parent; sys.path[:0] = [str(H0), str(H0.parent / "rig" / "tools"), str(H0.parents[1] / "enemy_welltaster" / "fx"), str(H0.parents[1] / "enemy_gravelayer" / "fx")]
import gore as go  # noqa: E402
from gash import FINE, LONG as GRAIN, RAW, Gash  # noqa: E402
from maul import HOLD, film  # noqa: E402
from rag import Rag  # noqa: E402

W, H, X0, Y0 = 236, 190, 106, 164; EYE = (24.0, 51.0); LONG = 54.8; cl = lambda q: min(1.0, max(0.0, q)); SWORD = None


def knife(a, ink, ex, ey, ang, keep, big=1.05, run=0.0) -> None:
    """The blade, its foot at (ex, ey), pointing to `ang` degrees (0 right, 90 down), where `keep`; blood on it, thicker at the foot, running to the point by `run`."""
    q = math.radians(ang); dx, dy = ink.X - ex, ink.Y - ey; al, ov = (dx * math.cos(q) + dy * math.sin(q)) / big, (dy * math.cos(q) - dx * math.sin(q)) / big; ux, uy = -0.4155, -0.9096; h, w = SWORD.shape[:2]
    sx, sy = np.floor(EYE[0] + al * ux - ov * uy).astype(int), np.floor(EYE[1] + al * uy + ov * ux).astype(int); m = keep & (al > 6.5) & (sx >= 0) & (sy >= 0) & (sx < w) & (sy < h); q = np.zeros(m.shape, bool); q[m] = SWORD[sy[m], sx[m], 3] > 0
    c = np.zeros((*m.shape, 3)); c[q] = SWORD[sy[q], sx[q], :3]; lum = c.mean(-1); red = q & (c[..., 0] > c[..., 1] * 1.6 + 12); c[red] = (58, 50, 62); a[q, :3] = np.clip(c[q] * 1.28 + 5, 0, 255).astype(np.uint8); a[q, 3] = 255
    g = GRAIN[(ov * 2.2 + 90).astype(int) % 256, ((al - run * 34) * 1.5).astype(int) % 256]; wet = q & (g > .64 + .34 * np.clip(al / LONG, 0, 1)) & (lum > 24); a[wet, :3] = RAW[0]; a[wet & (lum > 44), :3] = RAW[1]; a[wet & (lum > 78) & (g > .80), :3] = RAW[2]


def tear(hit, shut, end, early) -> list:
    """How the way opens: a scratch that trembles, thrown open as the knife comes, trying to close on it, torn again as it goes, shut."""
    return [(0, 0.0), (0.12, 0.10), (hit - early - .10, 0.15), (hit - early - .05, 0.09), (hit - early, 0.20), (hit - early + .055, 1.15), (hit + .06, .92), (shut, .72), (shut + .05, 1.0), (end - .16, .80), (end, 0.0)]


def drops(r, n, x, y, ang, fan, v, t0) -> go.Fling: return go.Fling(r, n, x, y, math.radians(ang), fan, v, t0=t0, r=(.9, 2.1), beads=8, spread=.05)


def poke(o, n) -> None:
    hit = (.46, .42)[n - 1]; X, Y = ((-33, -38), (0, -94))[n - 1]; r = np.random.default_rng(130 + n); stay, end = .17, hit + .52; way = (0, 90)[n - 1]
    pts = [(X + 3, Y - 27), (X - 2, Y - 11), (X + 2, Y + 9), (X - 3, Y + 26)] if n == 1 else [(X - 27, Y + 2), (X - 10, Y - 2), (X + 9, Y + 2), (X + 27, Y - 2)]
    G = Gash(131 + n, pts, 6.2, tear(hit, hit + stay, end, .07), (0, .14), 6, lip=3.0, snap=(hit - .05, hit + .30), peak=.5, belly=.8); D = drops(r, 5, X + 4 * (n == 1), Y + 4 * (n == 2), way, .5, (90, 220), hit - .045); E = drops(r, 3, X, Y, way, .7, (40, 110), hit + stay + .04)
    def step(t, dt): D.step(t, dt); E.step(t, dt)
    def gap(a, ink, t, k): G.draw(a, ink, t, hot=.55 * max(0, 1 - abs(t - hit + .05) / .04))
    def blade(a, ink, t, k):
        u = t - hit; ink.clear(); D.draw(ink, t, .15); E.draw(ink, t, .15); ink.paint(a)
        if u > -.055:
            come = 1 - (1 - cl((u + .055) / .055)) ** 2; go_ = cl((u - stay) / .16) ** 2; d = (LONG + 4) * (1 - come + go_) - 1.5 * math.sin(60 * cl(u / .1)) * (0 < u < .1); keep = ink.X > X + 1 if n == 1 else ink.Y > Y + 1
            knife(a, ink, X - d if n == 1 else X, Y if n == 1 else Y - d, way, keep, run=u)
            if 0 < u < stay + .1:                                                                       # it drips from the point and from the edge
                ink.clear()
                for j, (l, tt) in enumerate(((46, .02), (30, .07), (52, .11))): v = u - tt; s = 330 * v * v if v > 0 else 0; p = (X + l, Y + 5 + s) if n == 1 else (X + (-4, 4, 0)[j], Y + l + s); v > 0 and ink.cap(p, (p[0], p[1] - min(4, 1 + s * .3)), 1.1, .5)
                ink.paint(a)
    N = int((end + .30) * 60)
    if n == 1: film(o, "unshut_1_back", N, W, H, X0, Y0, step, gap); film(o, "unshut_1_front", N, W, H, X0, Y0, step, blade)
    else: film(o, "unshut_2", N, W, H, X0, Y0, step, lambda a, ink, t, k: (gap(a, ink, t, k), blade(a, ink, t, k)))


def sweep(o) -> None:
    hit = .50; X, Y = 45, -42; r = np.random.default_rng(140); end = hit + .52; R = LONG * 1.18; s = lambda v: -84 - 146 * (cl((v + .13) / .15) ** 1.5)
    G = Gash(141, [(X + 5, Y - 46), (X - 3, Y - 20), (X + 3, Y + 12), (X - 4, Y + 42)], 9.0, tear(hit, hit + .17, end, .15), (0, .16), 9, lip=3.6, snap=(hit - .13, hit + .32), peak=.5, belly=.75); T = np.linspace(hit - .13, hit + .02, 260); an = np.radians([s(t - hit) for t in T]); d = np.stack([np.cos(an), np.sin(an)], 1)
    K = Rag(np.array([X, Y]) + d * R * 1.02 + (X0, Y0), -d, T, 24, .19, 142, (H, W), thin=.42, climb=(0, 10), peak=.72); D = drops(r, 7, X - 40, Y + 14, 150, .7, (120, 280), hit - .02); E = drops(r, 4, X, Y, 170, .8, (50, 130), hit + .15)
    def step(t, dt): D.step(t, dt); E.step(t, dt)
    def draw(a, ink, t, k):
        u = t - hit; G.draw(a, ink, t, hot=.5 * max(0, 1 - abs(t - hit + .13) / .04)); K.draw(a, t); ink.clear(); D.draw(ink, t, .15); E.draw(ink, t, .15); ink.paint(a)
        if u > -.13:
            now = s(u); back = cl((u - .13) / .16) ** 2; q = math.radians(now)
            if back < 1: knife(a, ink, X - (LONG + 6) * 1.18 * back * math.cos(q), Y - (LONG + 6) * 1.18 * back * math.sin(q), now, ink.X < X - 1, 1.18, run=u)
    film(o, "unshut_3", int((end + .28) * 60), W, H, X0, Y0, step, draw)


def hits(o) -> None:
    for name, seed, pts, wd, ang, fl in (("unshut_through", 151, [(-19, -36), (-7, -40), (6, -36), (19, -39)], 4.6, 0, (0, -38, 0.0, 30)), ("unshut_fallen", 153, [(2, -64), (-2, -47), (2, -29), (-1, -12)], 5.0, 80, (0, -38, math.radians(90), 42)),
            ("unshut_severed", 155, [(20, -62), (8, -50), (-2, -33), (-19, -16)], 6.8, 160, (0, -39, math.radians(131), 48))):
        r = np.random.default_rng(seed); g = Gash(seed, pts, wd, HOLD, (0, .05), 5, snap=(.10, .32), lip=2.0, peak=.42, belly=.9); D = go.Fling(r, 4, 0, -38, math.radians(ang), .5, (110, 230), t0=.05, r=(.8, 1.9), beads=8, spread=.05)
        def draw(a, ink, t, k, g=g, D=D, fl=fl): ink.clear(); D.draw(ink, t, .12); ink.paint(a); g.draw(a, ink, t, hot=max(0, 1 - t / .065)); go.flash(a, ink, *fl, k)
        film(o, name, 38, 160, 108, 80, 88, lambda t, dt, D=D: D.step(t, dt), draw)


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["1", "2", "3", "hits"]; SWORD = np.asarray(Image.open(rig / "sword.png").convert("RGBA"))[2::4, 2::4].astype(float)
    for n in ("1", "2"): n in names and poke(o, int(n))
    if "3" in names: sweep(o)
    if "hits" in names: hits(o)
