"""The living parts: each is a strip of FRAMES pictures side by side (rig.json "flicker", RigFlicker.gd shows them in turn).
A flame licks: every row slides by whole pixels, more the farther it is from its root, in a wave that climbs. The ring of the eclipse breathes
outward: light runs from its rim to the ends of the rays. The corona behind his skull burns the same slow way."""
import math

import numpy as np

FRAMES = 12
FPS = 12
ROOT = {"flame_tail": (96, 90), "flame_arm_l": (37, 72), "flame_arm_r": (85, 66)}   # canvas px where the fire is held
REACH = {"flame_tail": (1.9, 22.0), "flame_arm_l": (1.4, 10.0), "flame_arm_r": (1.3, 10.0)}   # (most px, at this height)
CORE = (56.0, 53.0)
DISC = (61.0, 24.0, 11.0)
PARTS = list(ROOT) + ["core", "corona"]


def lick(a: np.ndarray, n: str, k: int) -> np.ndarray:
    o, (_, ry), (amp, h) = np.zeros_like(a), ROOT[n], REACH[n]
    for y in range(a.shape[0]):
        if not a[y, :, 3].any(): continue
        u = min(1.0, max(0.0, (ry - y) / h))
        dx = round(amp * u ** 1.2 * (math.sin(math.tau * (k / FRAMES - (ry - y) / 13.0)) + 0.35 * math.sin(math.tau * (2 * k / FRAMES - (ry - y) / 5.5))))
        o[y] = np.roll(a[y], dx, axis=0)
    heat = 1.0 + 0.10 * math.sin(math.tau * k / FRAMES)
    m = o[..., 3] > 0
    o[m, :3] = np.clip(o[m, :3].astype(float) * heat, 0, 255).astype(np.uint8)
    return o


def ring(a: np.ndarray, k: int) -> np.ndarray:
    o = a.copy()
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
    r = np.hypot(xx - CORE[0], yy - CORE[1])
    m = (a[..., 3] > 0) & (r > 3.2)
    g = 1.0 + 0.22 * np.sin(math.tau * (k / FRAMES - (r - 3.0) / 7.0))
    o[m, :3] = np.clip(np.round(a[m][:, :3].astype(float) * (np.round(g[m] * 12) / 12)[:, None]), 0, 255).astype(np.uint8)
    return o


def corona(a: np.ndarray, k: int) -> np.ndarray:
    """The ring behind his skull: its light walks slowly round, and the longest tongues shrink and grow by whole pixels. The black disc never changes."""
    o = a.copy(); cx, cy, r0 = DISC; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] + 0.5
    r, th = np.hypot(xx - cx, yy - cy), np.arctan2(yy - cy, xx - cx); on = a[..., 3] > 0
    beat = np.sin(math.tau * k / FRAMES + 3 * th) * 0.6 + np.sin(2 * math.tau * k / FRAMES - 5 * th) * 0.4
    m = on & (r > r0 - 0.8) & (a[..., :3].max(-1) > 90)
    o[m, :3] = np.clip(np.round(a[m][:, :3].astype(float) * (np.round((1.0 + 0.16 * beat[m]) * 12) / 12)[:, None]), 0, 255).astype(np.uint8)
    o[on & (r > r0 + 4.4 + 1.8 * beat)] = 0
    return o


def frames(a: np.ndarray, form: str, n: str) -> list:
    return [ring(a, k) if n == "core" else corona(a, k) if n == "corona" else lick(a, n, k) for k in range(FRAMES)]
