"""The living parts: each is a strip of FRAMES pictures side by side (rig.json "flicker", RigFlicker.gd shows them in turn).
A flame licks: every row slides by whole pixels, more the farther it is from its root, in a wave that climbs. The ring of the eclipse breathes
outward: light runs from its rim to the ends of the rays. A part with no fire in a form gets the same picture in every frame."""
import math

import numpy as np

FRAMES = 12
FPS = 12
ROOT = {"flame_tail": (199, 172), "flame_arm_l": (79, 144), "flame_arm_r": (174, 126), "horn_l": (110, 56)}   # canvas px where the fire is held
REACH = {"flame_tail": (3.4, 40.0), "flame_arm_l": (2.6, 28.0), "flame_arm_r": (2.0, 16.0), "horn_l": (2.4, 28.0)}   # (most px, at this height)
STILL = {("total", "horn_l")}
CORE = (116.0, 101.0)
PARTS = list(ROOT) + ["core"]


def lick(a: np.ndarray, n: str, k: int) -> np.ndarray:
    o, (_, ry), (amp, h) = np.zeros_like(a), ROOT[n], REACH[n]
    for y in range(a.shape[0]):
        if not a[y, :, 3].any(): continue
        u = min(1.0, max(0.0, (ry - y) / h))
        dx = round(amp * u ** 1.2 * (math.sin(math.tau * (k / FRAMES - (ry - y) / 26.0)) + 0.35 * math.sin(math.tau * (2 * k / FRAMES - (ry - y) / 11.0))))
        o[y] = np.roll(a[y], dx, axis=0)
    heat = 1.0 + 0.10 * math.sin(math.tau * k / FRAMES)
    m = o[..., 3] > 0
    o[m, :3] = np.clip(o[m, :3].astype(float) * heat, 0, 255).astype(np.uint8)
    return o


def ring(a: np.ndarray, k: int) -> np.ndarray:
    o = a.copy()
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
    r = np.hypot(xx - CORE[0], yy - CORE[1])
    m = (a[..., 3] > 0) & (r > 5.5)
    g = 1.0 + 0.22 * np.sin(math.tau * (k / FRAMES - (r - 6.0) / 14.0))
    o[m, :3] = np.clip(np.round(a[m][:, :3].astype(float) * (np.round(g[m] * 12) / 12)[:, None]), 0, 255).astype(np.uint8)
    return o


def frames(a: np.ndarray, form: str, n: str) -> list:
    if (form, n) in STILL: return [a] * FRAMES
    return [ring(a, k) if n == "core" else lick(a, n, k) for k in range(FRAMES)]
