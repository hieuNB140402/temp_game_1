"""His entrance. Usage: python -I enter.py <vfx dir> <rig dir> [names]      his pixels, from his place
scratch: what stands there before him   gate_back, gate_front: the door from the first frame, and what holds him   loosed: the threads cut, the dust as he comes down"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
import finish  # noqa: E402
from given_enter import CUT, DOOR, DOWN, OPEN, TAUT, WAY  # noqa: E402
from kit import FINE, FIRE, INK, LIGHT, RED, TILE, Fire, Frame, Gore, save  # noqa: E402
from states import slit  # noqa: E402
from world import dust, fade, stage  # noqa: E402

W, H, PX, PY = 180, 150, 92, 134; X, Y, TALL = PX + DOOR / 3.1, PY - 53, 55; cl = lambda q: min(1.0, max(0.0, q)); ez = lambda q: cl(q) ** 2 * (3 - 2 * cl(q)); SHUT = CUT + 0.05


def body(c, t) -> float:
    for (a, x, _), (b, y, _) in zip(WAY, WAY[1:]):
        if a <= t <= b: return (x + (y - x) * (t - a) / max(1e-6, b - a)) / 4.96
    return 0.0


def gate(o: Path, at, names) -> None:
    L, M = [], []; ends = [(-30, 0), (-17, -5), (-6, 3), (7, -4), (19, 4), (31, 0)]
    for k in range(int((SHUT + 0.26) * 60)):
        t = k / 60; f, q = Frame(W, H), Frame(W, H); op = ez((t - 0.03) / 0.10); sh = cl((t - SHUT) / 0.13) ** 2; out = cl((t - SHUT - 0.13) / 0.10); w = 0.6 + 24 * op * (1 - sh) * (1 - 0.22 * ez((t - 0.2) / 0.2)); h = TALL * (1 - out)
        if t < 0.03: finish.cut_open(f, X, Y, TALL, 1, t, 0.6)
        elif h > 1:
            slit(f, X, Y, h, w, t, 1.0)
            if t < OPEN + 0.045:                                           # he is in there: the dark lies over him until he comes out of it
                g = Frame(W, H); slit(g, X, Y, h, w, t, 1.0); m = g.a[..., 3] > 0; z = cl((t - OPEN) / 0.045); m &= FINE[np.floor(g.y * 3).astype(int) % TILE, np.floor(g.x * 3).astype(int) % TILE] > z; q.a[m] = g.a[m]
        if OPEN < t < CUT + 0.16:                                          # they run to his wound; slack while he flies, straight when they are at their end
            (bx, by) = (v * 4.96 / 3.1 for v in at("enter", min(t, CUT), "brand")); go = cl((t - CUT) / 0.16) ** 2; tight = ez((t - TAUT + 0.08) / 0.08)
            for i, (ey, bend) in enumerate(ends):
                x1, y1 = PX + bx, PY + by; x0, y0 = X, Y + ey; ln = 1 - go; P = []
                for u in np.linspace(0, ln, 13): s = math.sin(math.pi * u); P.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + bend * 2.6 * s * (1 - tight) + (0.9 * math.sin(t * 95 + i * 2) * s if tight > 0.5 and t < CUT else 0) + 14 * go * s * (i % 3 - 1)))
                for wd, col in ((3.0, RED), (1.7, INK)):
                    for a, b in zip(P, P[1:]): f.line(*a, *b, wd, wd * 0.95, col)
        L.append(f); M.append(q)
    if "gate_back" in names: save(o, "gate_back", L, (PX, PY))
    if "gate_front" in names: save(o, "gate_front", M[:int((OPEN + 0.06) * 60)], (PX, PY))


def loosed(o: Path, at) -> None:
    """From CUT - 0.05: the edge goes through them all at once; what was in them falls; then he lands."""
    T0 = CUT - 0.05; r = np.random.default_rng(97); g = Gore(PY + 2, 460.0); D = Fire(97); D.floor = PY + 3; L = []; bx, by = (v * 4.96 / 3.1 for v in at("enter", CUT, "brand")); cx, cy = PX + bx + 0.42 * (X - PX - bx), PY + by
    for _ in range(18): a = math.radians(r.uniform(-75, 75)); v = r.uniform(40, 170); g.add(0.05 + r.uniform(0, 0.03), r.uniform(0.35, 0.6), cx + r.uniform(-3, 3), cy + r.uniform(-14, 14), v * math.cos(a), v * math.sin(a), r.uniform(0.9, 2.4))
    for _ in range(34): s = r.choice([-1, 1]); D.add(DOWN - T0 + r.uniform(0, 0.04), r.uniform(0.2, 0.36), PX + r.uniform(-26, 18), PY, s * r.uniform(30, 150), -r.uniform(4, 36), 2.8, r.uniform(3.4, 6.0), 4, 5)
    for k in range(36):
        t = k / 60; f = Frame(W, H); u = t - 0.03; u > 0 and t > DOWN - T0 and dust(f, D, t)
        if 0 <= u < 0.12:
            z = u / 0.12; A = [(cx + 13 * math.sin(math.pi * v) - 5 + 6 * z, cy - 40 + 78 * v) for v in np.linspace(0, 1, 15)]
            for wd, col in ((5.0, INK), (3.2, RED), (1.6, LIGHT if z < 0.5 else FIRE)):
                for i in range(14): w = wd * math.sin(math.pi * (i + 0.5) / 14) * (1 - z); w > 0.5 and f.line(*A[i], *A[i + 1], w, w, col)
        g.draw(f, t, 0.55); fade(f, max(0, (t - 0.46) / 0.14)); L.append(f)
    save(o, "loosed", L, (PX, PY))


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["scratch", "gate_back", "gate_front", "loosed"]; at = stage(rig, body)
    if "scratch" in names: f = Frame(W, H); finish.cut_open(f, X, Y, TALL, 1, 0.0, 0.6); save(o, "scratch", [f], (PX, PY), True, 1.0)
    if set(names) & {"gate_back", "gate_front"}: gate(o, at, names)
    if "loosed" in names: loosed(o, at)
