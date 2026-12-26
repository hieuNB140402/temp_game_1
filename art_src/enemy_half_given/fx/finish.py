"""The scratch he comes out of (enter.py). The attack Finish It is unshut.py since Task 20.183."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
from kit import FINE, FIRE, LIGHT, TILE, WINE, Frame  # noqa: E402
from states import slit  # noqa: E402


def cut_open(f: Frame, cx, cy, h, w, t, light, flat: bool = False) -> None:
    """states.slit, standing or lying"""
    if h < 1: return
    if light < 1:                                                           # not open yet: a scratch in the air, thick in the middle and gone at both ends, that will not hold still
        P = [(3.2 * (FINE[(i * 5 + int(t * 15) * 7) % TILE, 33] - 0.5), -h + 2 * h * i / 16) for i in range(17)]; P = [(cy + a, cx + b)[::-1] if flat else (cx + a, cy + b) for a, b in P]
        for m, col in ((3.0, WINE), (1.9, FIRE), (0.9, LIGHT)):
            for i in range(16): z = m * math.sin(math.pi * (i + 0.5) / 16) ** 0.8; z > 0.55 and f.line(*P[i], *P[i + 1], z, z, col)
        return
    if not flat: slit(f, cx, cy, h, w, t, light); return
    g = Frame(f.a.shape[0], f.a.shape[1]); slit(g, cy, cx, h, w, t, light); a = g.a.transpose(1, 0, 2); m = a[..., 3] > 0; f.a[m] = a[m]
