"""His plate made matte (the owner: "bớt độ bóng"): used by cut_parts.cut on every part, so the rig, the portrait and the sheets drawn from his body all get it.
The soft round lights on thighs, hood and pauldrons and the near white edges of bow and knees read as polished metal. Those lights are pressed down, the plate falls into a few flat tones
of dry ash and charcoal, and a grain breaks the edges between them. What burns (ring, eyes, seams, arrow, string) stays as it was.
LEVEL 0 = as painted, 1 light, 2 ash, 3 charcoal; env MATTE overrides it for a demo."""
import os

import numpy as np
from scipy import ndimage as nd

LEVEL = 2
#        cap of the round light, of the detail, grain, highest tone
SET = {1: (0.62, 1.05, 0.020), 2: (0.40, 1.15, 0.045), 3: (0.22, 0.95, 0.060)}
RAMP = {1: [(15, 10, 14), (24, 17, 22), (35, 26, 31), (47, 36, 40), (61, 48, 50), (76, 61, 61), (92, 75, 73), (110, 91, 86)],
        2: [(15, 10, 14), (26, 19, 24), (39, 30, 35), (53, 42, 46), (69, 56, 58), (86, 71, 71)],
        3: [(14, 10, 13), (26, 20, 24), (38, 30, 34), (51, 41, 44), (65, 53, 55)]}


def burning(a: np.ndarray) -> np.ndarray:
    r, g, b = (a[..., i].astype(int) for i in range(3)); return (a[..., 3] > 0) & (((r - b > 34) & (r > 72) & (r > g * 1.55)) | ((r - b > 80) & (r > 150) & ((g < r * 0.8) | (r - b > 120))))


def lum(a: np.ndarray) -> np.ndarray: return a[..., :3].astype(float) @ (0.35, 0.45, 0.2)


def grade(part: np.ndarray, art: np.ndarray, level: int | None = None) -> np.ndarray:
    """`art` is the whole picture the part was cut from: the wide light is read there, so that a joint shows no step."""
    level = int(os.environ.get("MATTE", LEVEL)) if level is None else level
    if level == 0: return part
    cap, sharp, grain = SET[level]; plate = (art[..., 3] > 0) & ~burning(art); L = lum(art); w = plate.astype(float)
    f = lambda s: nd.gaussian_filter(np.where(plate, L, 0), s) / np.maximum(nd.gaussian_filter(w, s), 1e-3)
    wide, close = f(3.0), f(1.0); u = lum(part); n = np.random.default_rng(7).random(L.shape); n = n - n.mean()
    mid = 27.0; v = mid + 2 + (wide - mid) * np.where(wide > mid, cap, 0.9) + np.clip(u - wide, -40, 30 if level == 1 else 22 if level == 2 else 15) * sharp * np.where(u > wide, 0.75, 0.9) + n * grain * 255 * np.clip((u - 14) / 20, 0, 1)
    ramp = np.array(RAMP[level], float); t = ramp @ (0.35, 0.45, 0.2); k = np.abs(v[..., None] - t).argmin(-1); k[u < 15] = 0; m = (part[..., 3] > 0) & ~burning(part)
    o = part.copy(); o[m, :3] = ramp[k[m]]; return o
