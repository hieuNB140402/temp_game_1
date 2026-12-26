"""Old iron under ash: takes the shine off his plate and his sword (the owner, 2026-12-26: "bớt độ bóng"). What made him shine were near white spots with a smooth run of greys round them.
Here a lone bright spot is drawn back to what lies round it, everything over KNEE is pressed under CAP, and the greys left are gathered into a few flat steps with a breath of warm ash in them.
Not touched: whatever glows (the fire in the cracks, the ember, the ring of the dead sun) and all that is darker than KNEE, so the shapes and the drawing stay. The picture of the sun itself never comes here."""
import warnings

import numpy as np

KNEE, CAP, SPOT, STEPS = 40.0, 98.0, 0.6, 7   # SPOT: how much of a lone bright spot is taken away
ASH = np.array([1.05, 0.99, 0.96])
LUM = np.array([0.2126, 0.7152, 0.0722])


def glows(c: np.ndarray) -> np.ndarray:
    """Fire: much more red than anything else."""
    return (c[..., 0] - np.maximum(c[..., 1], c[..., 2]) > 38) & (c[..., 0] > c[..., 1] * 1.6)


def matte(p: np.ndarray) -> np.ndarray:
    c = p[..., :3].astype(float); iron = (p[..., 3] > 0) & ~glows(c); l = c @ LUM; h, w = l.shape
    near = np.full((9, h + 2, w + 2), np.nan); base = np.where(iron, l, np.nan)
    for i in range(9): near[i, i // 3:i // 3 + h, i % 3:i % 3 + w] = base
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); mid = np.nanmedian(near, 0)[1:-1, 1:-1]
    q = np.where(l > KNEE, l - np.clip(l - np.where(np.isnan(mid), l, mid), 0, None) * SPOT, l); hi = q > KNEE; room = CAP - KNEE; size = room / STEPS
    z = np.where(hi, KNEE + (np.floor(room * (1 - np.exp(-(q - KNEE) / room)) / size) + 0.5) * size, q)
    grey = c + (l[..., None] - c) * np.where(hi, 0.45, 0.0)[..., None]   # old iron has little colour of its own
    out = grey * (z / np.maximum(l, 1.0))[..., None] * np.where(hi[..., None], ASH, 1.0); o = p.copy(); m = iron & (l > KNEE)
    o[m, :3] = np.clip(np.round(out[m]), 0, 255).astype(np.uint8); return o
