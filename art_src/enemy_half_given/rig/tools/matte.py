"""His hide and iron made matte (the owner, 2026-12-26: "giảm độ bóng"), after the Sunpiercer's. Soft round lights on thighs, belly and shoulders and near white edges on the sword read as polished.
The wide light is pressed down, the rest falls into a few flat tones of dead, cold hide with a grain between them; the drawing (edges, folds, claws) is kept. What burns (horns, eyes, cut, studs) stays as it was.
LEVEL 0 = as painted, 1 light, 2 dead hide, 3 charcoal; env MATTE overrides it for a demo."""
import os

import numpy as np
from scipy import ndimage as nd

LEVEL = 2
#        what is left of the wide light, how sharp the drawing is, most a detail may stand out, grain
SET = {1: (0.62, 1.05, 34, 3.0), 2: (0.38, 1.15, 26, 6.0), 3: (0.20, 1.00, 18, 8.0)}
HIDE = {1: [(17, 13, 19), (27, 23, 32), (38, 34, 45), (50, 46, 58), (63, 58, 70), (78, 73, 85), (94, 89, 100)],
        2: [(17, 13, 19), (27, 23, 31), (38, 33, 42), (50, 45, 54), (63, 58, 66), (78, 72, 79)],
        3: [(16, 12, 18), (26, 22, 29), (36, 32, 39), (48, 43, 50), (59, 54, 60)]}
STEEL = {1: [(116, 110, 122), (142, 136, 148)], 2: [(94, 88, 95), (112, 105, 110)], 3: [(72, 66, 72), (86, 79, 84)]}      # the sword's edge keeps two tones more: it must be read as a blade


def burning(a: np.ndarray) -> np.ndarray: r, g, b = (a[..., i].astype(int) for i in range(3)); return (a[..., 3] > 0) & (r - b > 22) & (r > 52) & (r > g * 1.12)


def grade(art: np.ndarray, blade: np.ndarray, level: int | None = None) -> np.ndarray:
    """`art` the whole picture, `blade` the mask of the sword."""
    level = int(os.environ.get("MATTE", LEVEL)) if level is None else level
    if level == 0: return art
    keep, sharp, most, grain = SET[level]; hide = (art[..., 3] > 0) & ~burning(art); weigh = np.array((0.35, 0.45, 0.2)); L = art[..., :3].astype(float) @ weigh; w = (hide & ~blade).astype(float); o = art.copy()
    wide = nd.gaussian_filter(np.where(w > 0, L, 0), 3.0) / np.maximum(nd.gaussian_filter(w, 3.0), 1e-3); n = np.random.default_rng(7).random(L.shape) - 0.5; mid = 30.0
    v = mid + (wide - mid) * np.where(wide > mid, keep, 0.9) + np.clip(L - wide, -40, most) * sharp + n * grain * np.clip((L - 16) / 20, 0, 1)
    for m, ramp in ((hide & ~blade, HIDE[level]), (hide & blade, HIDE[level] + STEEL[level])):
        t = np.array(ramp, float); z = t @ weigh; u = np.where(blade, np.where(L > 50, 50 + (L - 50) * (z[-1] - 50) / 150.0, L), v); k = np.abs(u[..., None] - z).argmin(-1); k[L < 17] = 0; o[m, :3] = t[k[m]]
    return o
