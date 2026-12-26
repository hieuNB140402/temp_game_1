"""He falls out of the sky. Usage: python -I enter.py <vfx dir> <rig dir> [names]   fall_back / fall_front: the ball of fire he comes down in, behind and over him   left: what goes on burning round the hole
drink: he takes it back. The hole itself is crash_back / crash_front of the leap."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
from kit import FINE, FIRE, GOLD, LIGHT, RED, WINE, Fire, Frame, save, sparks  # noqa: E402
from pyre_enter import DRINK, LAND, height  # noqa: E402
import breath  # noqa: E402

W, H, PX, PY = 150, 124, 75, 110


def fall(o: Path, front: bool) -> None:
    """Sheet from 0.0. He is a burning body: the fire is torn off him upwards, longest behind him; over him only thin tongues, so that he is seen in it."""
    r = np.random.default_rng(101 + front); w, h, px, py = 130, 262, 60, 250; F = Fire(101 + front); L = []; n = 40; slant = 64.0 / 4.96
    for i in range(90 if front else 300):
        b = r.uniform(0, 1) * LAND; y = py - height(b) / 4.96; x = px + slant * (1 - b / LAND)
        if front: F.add(b, r.uniform(0.05, 0.11), x + r.uniform(-15, 14), y - r.uniform(4, 60), r.uniform(-20, 20), height(b) * 0 + 300, r.uniform(2.0, 4.0), 1.0, 0, 3)
        else: F.add(b, r.uniform(0.10, 0.26), x + r.normal(0, 12), y - r.uniform(8, 74), r.uniform(-26, 40), 330, r.uniform(6.0, 11.0), 2.5, 0, 4)
    sp = [(b, r.uniform(0.15, 0.4), px + slant * (1 - b / LAND) + r.uniform(-22, 24), py - height(b) / 4.96 - r.uniform(20, 90), r.uniform(-40, 60), 120) for b in r.uniform(0, LAND, 14 if front else 44)]
    for k in range(n): t = k / 60; f = Frame(w, h); F.paint(f, t, tear=0.8, climb=-120, smoke=False); sparks(f, t, sp, 0); L.append(f)
    save(o, "fall_front" if front else "fall_back", L, (px, py))


def left(o: Path) -> None:
    """Sheet from LAND: flames that stand round the hole; from DRINK on they are pulled low towards him and are gone."""
    r = np.random.default_rng(103); F = Fire(103); n = 46; L = []; end = DRINK[0] - LAND + 0.10
    for x, y, s in ((-46, 1, 0.8), (-38, 3, 1.15), (-28, 7, 0.8), (-18, 6, 0.7), (17, 6, 0.7), (26, 1, 0.9), (32, 4, 1.15), (42, 2, 0.85)):
        for i in range(24): b = 0.05 + (end - 0.05) * i / 24 + r.uniform(0, 0.02); low = 1 - 0.6 * max(0.0, (b - end + 0.14) / 0.14); F.add(b, r.uniform(0.20, 0.34) * low, PX + x + r.uniform(-3, 3), PY - y, r.uniform(-8, 8) - (1 - low) * x * 2, -r.uniform(50, 110) * s * low, 5.6 * s * low, 1.6, 40, 2.5)
    sp = [(r.uniform(0.05, end), 0.5, PX + r.uniform(-46, 44), PY - 8, r.uniform(-14, 14), -r.uniform(40, 90)) for _ in range(20)]
    for k in range(n): t = k / 60; f = Frame(W, H); F.paint(f, t, tear=0.75, climb=110, smoke=False); sparks(f, t, sp, -10); L.append(f)
    save(o, "left", L, (PX, PY))


def drink(o: Path, at) -> None:
    """Sheet from DRINK[0]: the fire leaves the stones in long tongues that bend up into his open jaws; three of the dead are drawn in with it, their arms still out."""
    from states import body
    r = np.random.default_rng(97); n = 32; L = []; m0 = at("enter", 0.80); mx, my = m0[0] - breath.PX + PX - 1.0, m0[1] - breath.PY + PY + 2.6
    TONGUES = [(-38, 3, -9, 0.00, 6.6), (32, 4, 12, 0.02, 6.2), (-18, 6, -15, 0.05, 6.2), (17, 6, 17, 0.08, 6.4), (-46, 1, -6, 0.10, 7.0), (42, 2, 8, 0.12, 6.8), (-28, 8, -18, 0.15, 6.4), (26, 0, 22, 0.17, 6.4), (-8, 3, -20, 0.19, 5.8)]
    men = [(0.03, -32, 4, 1.05, 0.0), (0.09, 28, 4, 1.1, 2.0), (0.15, -20, 6, 0.95, 4.0)]; RUN, STAY = 0.13, 0.09
    for k in range(n):
        t = k / 60; f = Frame(W, H)
        for col, thin, lo in ((WINE, 1.0, 0.0), (RED, 0.80, 0.0), (FIRE, 0.60, 0.05), (GOLD, 0.36, 0.22), (LIGHT, 0.18, 0.5)):
            for j, (x, y, side, b, w) in enumerate(TONGUES):               # the head runs up its bent road to the jaws, stays there while the fire pours in, then the tail follows
                a = t - b; h = min(1.0, a / RUN); q0 = max(0.0, (a - STAY) / RUN)
                if a <= 0 or q0 >= 1: continue
                def way(u): e = u * u * (1.6 - 0.6 * u); z = math.sin(math.pi * u); v = math.sin(u * 9 - t * 34 + j) * 1.5 * z; return PX + x + (mx - PX - x) * e + side * z + v, PY - y + (my - PY + y) * u - 3 * z + v * 0.4
                m = 26
                for i in range(m):
                    u0, u1 = q0 + (h - q0) * i / m, q0 + (h - q0) * (i + 1.2) / m
                    if (i + 0.5) / m < lo: continue
                    p, q = way(min(h, u0)), way(min(h, u1)); s = i / m; fat = math.sin(math.pi * min(1.0, s * 1.25 + 0.06)) ** 0.7 if s < 0.76 else 0.62; lick = 0.7 + 0.75 * FINE[int(i * 5 + j * 23 - t * 150) % 128, (j * 11) % 128]; th = w * 1.7 * fat * lick * (1 - 0.45 * u1) * thin; th > 0.7 and f.line(*p, *q, max(1.0, th), max(1.0, th), col)
        for b, x, y, s, ph in men:
            q = (t - b) / 0.24
            if 0 <= q < 1: e = q ** 1.7; body(f, PX + x + (mx - PX - x) * e, PY - y - 8 + (my - PY + y + 8) * e, s * (1.15 - 0.75 * e), t, ph, 1.0 - 0.25 * q)
        q = max(0.0, 1 - abs(t - 0.28) / 0.26); q > 0.1 and [f.disc(mx, my, c * q, col, 0.9) for c, col in ((4.4, FIRE), (3.0, GOLD), (1.7, LIGHT))]; L.append(f)
    save(o, "drink", L, (PX, PY))


if __name__ == "__main__":
    O, names = Path(sys.argv[1]), sys.argv[3:] or ("fall_back", "fall_front", "left", "drink")
    for q in names: fall(O, q == "fall_front") if q.startswith("fall") else left(O) if q == "left" else drink(O, breath.mouths(Path(sys.argv[2])))
