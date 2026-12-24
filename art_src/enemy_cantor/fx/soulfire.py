"""Shared by the Lantern Warlock's effects: the lantern's blue fire, black demon flesh with red eyes, noise that loops. One cell = one art px (4.96 pt), hard edges."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402,F401

FPS = 60.0
INK = (6, 6, 14)
FIRE = [(12, 42, 104), (10, 100, 196), (28, 160, 238), (96, 216, 252), (240, 254, 255)]
FLESH_D, FLESH, FLESH_L = (18, 15, 28), (38, 32, 54), (72, 66, 100)
RED_D, RED, RED_H = (110, 10, 24), (226, 26, 40), (255, 150, 130)
ASH_D, ASH, ASH_L = (30, 34, 50), (56, 64, 86), (96, 108, 134)


class Noise:
    def __init__(self, seed: int, nx: int, ny: int):
        r = np.random.default_rng(seed); self.g = [r.uniform(0, 1, (ny * k, nx * k)) for k in (1, 2)]

    def at(self, x, y):
        out = 0
        for k, w in ((1, 0.62), (2, 0.38)):
            g = self.g[k - 1]; h, wd = g.shape; u, v = x * k, y * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); q = lambda jj, ii: g[jj % h, ii % wd]
            out = out + w * ((q(j, i) * (1 - a) + q(j, i + 1) * a) * (1 - b) + (q(j + 1, i) * (1 - a) + q(j + 1, i + 1) * a) * b)
        return out


def heat(f, h, levels=(0.12, 0.3, 0.48, 0.68, 0.88)) -> None:
    for lv, col in zip(levels, FIRE): f.put(h > lv, col)


def ease(u: float, p: float = 2.4) -> float: return 1 - (1 - max(0.0, min(1.0, u))) ** p


def stroke(f, pts: list, w0: float, w1: float, col: tuple, grow: float = 0.0) -> None:
    """A tapering bent limb through pts."""
    n = len(pts) - 1
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        a, b = w0 + (w1 - w0) * i / n + grow * 2, w0 + (w1 - w0) * (i + 1) / n + grow * 2
        f.line(x0, y0, x1, y1, a, b, col); f.disc(x1, y1, max(0.5, b / 2), col)


def claw(f, x: float, y: float, h: float, bend: float, grip: float, s: float, side: int = 1, hot: float = 0.0) -> None:
    """A demon's arm out of the ground at (x, y), h high, its top bent sideways by `bend`, five talons closing with grip 0..1. side: which way the thumb is."""
    if h < 1.5: return
    wx, wy = x + bend, y - h; arm = [(x, y + 1), (x - bend * 0.15, y - h * 0.4), (x + bend * 0.5, y - h * 0.75), (wx, wy)]; a0 = math.degrees(math.atan2(-h * 0.25, bend * 0.5 + 0.01)); fingers = []
    for i, off in enumerate((-62, -26, 6, 38)):
        a = math.radians(a0 + off * (1 - 0.45 * grip)); L = (7.5, 9.5, 9.5, 7.5)[i] * s; k = (wx + 3.2 * s * math.cos(a), wy + 3.2 * s * math.sin(a)); turn = math.radians(side * (20 + 75 * grip))
        m = (k[0] + L * 0.5 * math.cos(a), k[1] + L * 0.5 * math.sin(a)); fingers.append([k, m, (m[0] + L * 0.6 * math.cos(a + turn), m[1] + L * 0.6 * math.sin(a + turn))])
    for col, g in ((INK, 1.0), (FLESH_D, 0.0)):
        stroke(f, arm, 6.0 * s, 4.2 * s, col, g); f.disc(wx, wy - 0.6 * s, 3.9 * s + g, col)
        for p in fingers: stroke(f, p, 2.6 * s, 0.9 * s, col, g)
    lit = [(p[0] - side * 1.1 * s, p[1]) for p in arm]; stroke(f, lit, 2.6 * s, 1.8 * s, FLESH); stroke(f, [(p[0] - side * 0.8 * s, p[1]) for p in lit], 0.9, 0.9, FLESH_L)
    f.disc(wx - side * 0.8 * s, wy - 1.2 * s, 2.1 * s, FLESH)
    for p in fingers: stroke(f, p[:2], 1.3 * s, 0.9 * s, FLESH); f.line(*p[1], *p[2], 1.1, 1.0, FLESH_L)
    if hot > 0: f.line(arm[1][0], arm[1][1], arm[2][0] + 0.8, arm[2][1], 1.0, 1.0, RED if hot > 0.5 else RED_D); f.disc(wx, wy, 0.9 * s, RED)


def limb(f, pts, w0, w1, lit=True):
    """A thick outlined demon limb: black flesh, a violet light down its left side."""
    for col, g in ((INK, 1.0), (FLESH_D, 0.0)): stroke(f, pts, w0, w1, col, g)
    if lit: a = [(x - w0 * 0.12, y - w0 * 0.16) for x, y in pts]; stroke(f, a, w0 * 0.52, w1 * 0.5, FLESH); b = [(x - w0 * 0.06, y - w0 * 0.12) for x, y in a]; stroke(f, b[:-1] if len(b) > 2 else b, 1.1, 1.0, FLESH_L)


HORN_D, HORN, HORN_L = (84, 88, 112), (152, 160, 186), (232, 240, 248)


def finger(f, pts, w, curl, L, red=False, fat=1.0):
    """A gaunt demon finger: bones thinner than their joints, then a long talon that bends by `curl` degrees on its way (+ = clockwise on the screen)."""
    n = len(pts) - 1; (ax, ay), (bx, by) = pts[-2:]; a = math.degrees(math.atan2(by - ay, bx - ax)); tal = [(bx, by)]
    for i in range(5): q = math.radians(a + curl * (i + 0.4) / 5); tal.append((tal[-1][0] + L / 5 * math.cos(q), tal[-1][1] + L / 5 * math.sin(q)))
    bone = lambda i: w * (0.56 - 0.07 * i); knob = lambda i: w * (0.50 - 0.05 * i) * fat
    stroke(f, tal, w * 0.62, 0.6, INK, 1.0)
    for g, col in ((1.0, INK), (0.0, FLESH_D)):
        for i in range(n): f.line(*pts[i], *pts[i + 1], bone(i) + 2 * g, bone(i) * 0.85 + 2 * g, col)
        for i in range(n + 1): f.disc(*pts[i], knob(i) + g, col)
    stroke(f, tal, w * 0.62, 0.7, HORN_D); stroke(f, [(x - 0.4, y - 0.5) for x, y in tal[:-1]], w * 0.36, 0.7, HORN); stroke(f, [(x - 0.5, y - 0.9) for x, y in tal[1:4]], 0.9, 0.8, HORN_L)
    f.disc(bx, by, knob(n) * 0.9, FLESH_D)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; f.line(x0 + (x1 - x0) * 0.22 - 0.4, y0 + (y1 - y0) * 0.22 - 0.7, x0 + (x1 - x0) * 0.8 - 0.4, y0 + (y1 - y0) * 0.8 - 0.7, bone(i) * 0.5, bone(i) * 0.4, FLESH)
        if red and i == 1: f.line(x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.3 + 0.6, x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.72 + 0.6, 0.9, 0.9, RED)
    for i in range(n + 1): k = knob(i); f.disc(pts[i][0] - 0.3, pts[i][1] - 0.6, k * 0.66, FLESH); f.disc(pts[i][0] - 0.6, pts[i][1] - 1.1, max(0.6, k * 0.32), FLESH_L)


def way(x0, y0, dirs, lens):
    p = [(x0, y0)]
    for a, L in zip(dirs, lens): p.append((p[-1][0] + L * math.cos(math.radians(a)), p[-1][1] + L * math.sin(math.radians(a))))
    return p
