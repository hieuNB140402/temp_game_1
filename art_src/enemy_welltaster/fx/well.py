"""The curb of his well as enter.py draws it, on his own pixel. The attack's well is deep.py's (Task 20.183)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "rig/tools")]
import fel  # noqa: E402

FPS = 30
ROCK = ((22, 24, 26), (44, 48, 46), (70, 76, 70), (100, 106, 94), (134, 138, 118))


def vein(s, H, k: int): return H * (0.45 + 1.1 * fel.noise(s.x * 0.21 + 0.5 * k, s.y * 0.3 + 11))


def stone(s, k: int, x: float, y: float, w: float, h: float, seed: int, up: float, dark: int, lit: float) -> None:
    """One cut stone of the curb: its foot at y, `up` of it (0..1) out of the ground: a worn top, a broken corner, a joint of moss."""
    q = np.random.default_rng(seed); X, Y = s.x - x, s.y - (y - h * up); tilt = q.uniform(-0.12, 0.12); top = tilt * X + 0.8 * np.sin(X * 1.3 + seed); on = (np.abs(X) < w / 2 + 0.3 * np.sin(Y * 1.1 + seed)) & (Y > top) & (s.y < y + 0.6); chip = q.uniform(1, 3.4); on &= ~((X * (1 if seed % 2 else -1) > w / 2 - chip) & (Y < top + chip * 0.8)); g = fel.noise(s.x * 0.55 + seed * 3.7, s.y * 0.6 + seed)
    tone = np.where(Y < top + 1.7, 3, np.where(X < -w / 2 + 1.4, 3, np.where(X > w / 2 - 1.5, 1, 2))) - (g > 0.66) - dark; tone = np.clip(tone, 0, 4)
    for i in range(5): s.put(k, on & (tone == i), ROCK[i])
    s.put(k, on & (g < 0.2) & (Y > top + 1.5), ROCK[0]); s.put(k, on & (fel.noise(s.x * 0.8 + 40, s.y * 0.8 + seed) > 0.8), (42, 62, 34))
    if lit > 0: s.put(k, on & (Y < top + 1.0) & (g > 0.72 - 0.45 * lit), fel.MID if lit < 0.7 else fel.LIGHT)
