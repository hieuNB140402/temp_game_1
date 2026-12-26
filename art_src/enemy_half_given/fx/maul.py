"""Broken Loose since Task 20.183. Usage: python -I maul.py <vfx dir> <rig dir> [hew wrench hits]     anchor: the hero's feet
rend_hew_back / _front (from HIT - 0.10): the knife falls, a thin rag of the dark behind it, and the paving is cut like flesh   rend_out_back / _front (from HIT - 0.12): it is wrenched out of the stone and up through him
rend_down, rend_up: the cut in the hero, that will not close"""
import math
import sys
from pathlib import Path

import numpy as np

H0 = Path(__file__).resolve().parent; sys.path[:0] = [str(H0), str(H0.parent / "rig" / "tools"), str(H0.parents[1] / "enemy_welltaster" / "fx"), str(H0.parents[1] / "enemy_gravelayer" / "fx")]
import earth as ea  # noqa: E402
import gore as go  # noqa: E402
import murk  # noqa: E402
from gash import PAVING, Gash  # noqa: E402
from given_loose import HIT_1, HIT_2  # noqa: E402
from loose import body  # noqa: E402
from rag import Rag  # noqa: E402
from world import stage  # noqa: E402

W, H, X0, Y0 = 236, 180, 106, 158


def film(o, name, n, w, h, x0, y0, step, draw, fps=60) -> None: murk.Ink = go.Ink; murk.film(o, name, n, w, h, x0, y0, step, draw, fps=fps)


class Page:
    """earth.py draws into a sheet of frames; this is one frame as such a sheet."""
    def __init__(self, a, ink): self.f = [a]; self.h, self.w = a.shape[:2]; self.x, self.y = ink.X + ink.x0, ink.Y + ink.y0
    def put(self, k, m, c): self.f[0][m] = (*c, 255)
    def dot(self, k, x, y, c, w=1, h=1): x, y = int(math.floor(x)), int(math.floor(y)); self.f[0][max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*c, 255)


def wake(at, clip, t0, t1, width, life, seed, cut=0.42) -> Rag:
    T = np.linspace(t0, t1, 260); P = np.array([at(clip, t) for t in T]); M = np.array([at(clip, t, "eye") for t in T]); d = M - P; d /= np.hypot(*d.T)[:, None]; return Rag(P + (X0, Y0), d, T, width, life, seed, (H, W), thin=cut, climb=(0, 10), peak=0.7)


def hew(o, at) -> None:
    r = np.random.default_rng(71); R = wake(at, "atk_loose_1", HIT_1 - 0.066, HIT_1, 17, 0.17, 71); B = 0.10; bits = []
    for i in range(11): s = -1 if i % 5 < 2 else 1; big = i < 5; h = r.uniform(2.6, 4.4, 3) if big else r.uniform(1.0, 2.0, 3); bits.append((B, (r.uniform(-14, 10), -1, r.uniform(-9, 9)), (s * r.uniform(24, 95), -r.uniform(110, 210) * (0.8 if big else 1), r.uniform(-40, 40)), h))
    F = ea.Fall(r, bits, 0.62, moss=0.0); C = ea.Grains(r, 80, (-20, 16), (-8, 8), (-150, 150), (30, 210), t0=(B, B + 0.03), end=(0.45, 0.85), moss=0.0, tone=ea.ROCK[1:5]); floor = Gash(72, [(30, 1), (12, 2.5), (-10, 1.5), (-40, 4)], 5.4, [(0, 0), (B, 0.1), (B + 0.05, 1.1), (B + 0.1, 0.95), (0.62, 0.9), (0.95, 0)], (B - 0.01, B + 0.05), 5, PAVING, 2.4, (B + 0.10, B + 0.36), flat=0.42, peak=0.55)
    dust = [(B + r.uniform(0, 0.03), r.uniform(-26, 24), r.uniform(-3, 0), s * r.uniform(20, 85), r.uniform(4, 16), r.uniform(5, 9), r.uniform(0.35, 0.62)) for s in (-1, 1) for _ in range(6)]
    def step(t, dt): F.step(t, dt); C.step(t, dt)
    def back(a, ink, t, k): p = Page(a, ink); floor.draw(a, ink, t, dim=.7); ea.puffs(p, 0, X0, Y0, t, dust[::2]); F.draw(p, 0, X0, Y0, t, False); C.draw(p, 0, X0, Y0, t, False)
    film(o, "rend_hew_back", 60, W, H, X0, Y0, step, back)
    r = np.random.default_rng(71); [r.uniform(0, 1, 3) for _ in range(9)]; F = ea.Fall(r, bits, 0.62, moss=0.0); C = ea.Grains(np.random.default_rng(75), 70, (-20, 16), (-8, 8), (-150, 150), (30, 210), t0=(B, B + 0.03), end=(0.45, 0.85), moss=0.0, tone=ea.ROCK[1:5])
    def front(a, ink, t, k): p = Page(a, ink); ea.puffs(p, 0, X0, Y0, t, dust[1::2]); F.draw(p, 0, X0, Y0, t, True); C.draw(p, 0, X0, Y0, t, True); R.draw(a, HIT_1 - B + t)
    film(o, "rend_hew_front", 60, W, H, X0, Y0, step, front)


def out(o, at) -> None:
    B = 0.12; R = wake(at, "atk_loose_2", HIT_2 - 0.085, HIT_2 + 0.05, 15, 0.17, 81); r = np.random.default_rng(82); bits = [(0.03 + 0.01 * i, (r.uniform(-10, 12), -1, r.uniform(-5, 7)), (r.uniform(-60, 60), -r.uniform(120, 230), r.uniform(-20, 40)), r.uniform(1.0, 2.6, 3)) for i in range(8)]
    F = ea.Fall(r, bits, 0.55, moss=0.0); C = ea.Grains(r, 60, (-12, 14), (-4, 6), (-80, 90), (60, 260), t0=(0.03, 0.08), end=(0.4, 0.7), moss=0.0, tone=ea.ROCK[1:5]); D = go.Fling(r, 5, -9, -46, math.radians(-68), 0.32, (190, 330), t0=B + 0.01, r=(0.9, 2.1), beads=10, spread=0.06); dust = [(0.03, r.uniform(-14, 16), -1, r.uniform(-30, 30), r.uniform(8, 20), r.uniform(4, 7), r.uniform(0.3, 0.5)) for _ in range(6)]
    def step(t, dt): F.step(t, dt); C.step(t, dt); D.step(t, dt)
    def back(a, ink, t, k): p = Page(a, ink); ea.puffs(p, 0, X0, Y0, t, dust); F.draw(p, 0, X0, Y0, t); C.draw(p, 0, X0, Y0, t)
    def front(a, ink, t, k): R.draw(a, HIT_2 - B + t)
    film(o, "rend_out_back", 50, W, H, X0, Y0, step, back); film(o, "rend_out_front", 30, W, H, X0, Y0, lambda t, dt: None, front)


HOLD = [(0, 0.0), (0.02, 0.12), (0.075, 1.15), (0.12, 0.95), (0.21, 0.90), (0.28, 0.35), (0.32, 0.80), (0.37, 0.70), (0.50, 0.0)]     # opened, it strains to shut, is torn open once more, and gives in


def hits(o) -> None:
    for name, seed, pts, grow, ang, flash in (("rend_down", 91, [(12, -63), (8, -50), (-1, -41), (-1, -27), (-10, -14)], (0, 0.05), 200, (0, -37, math.radians(116), 40)), ("rend_up", 95, [(-10, -14), (-2, -23), (-3, -39), (7, -49), (10, -65)], (0, 0.055), -60, (1, -40, math.radians(-65), 40))):
        r = np.random.default_rng(seed); g = Gash(seed, pts, 5.6 if seed == 91 else 5.0, HOLD, grow, 5, snap=(0.10, 0.32), lip=2.0, peak=0.36, belly=0.95); D = go.Fling(r, 4, 0, -36, math.radians(ang), 0.5, (110, 230), t0=0.05, r=(0.8, 1.9), beads=8, spread=0.05)
        def draw(a, ink, t, k, g=g, D=D, flash=flash): ink.clear(); D.draw(ink, t, 0.12); ink.paint(a); g.draw(a, ink, t, hot=max(0, 1 - t / 0.065)); go.flash(a, ink, *flash, k)
        film(o, name, 42, 150, 108, 82, 88, lambda t, dt, D=D: D.step(t, dt), draw)


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["hew", "wrench", "hits"]; at = stage(rig, body)
    if "hew" in names: hew(o, at)
    if "wrench" in names: out(o, at)
    if "hits" in names: hits(o)
