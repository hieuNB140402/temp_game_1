"""His hide, plate and bone made matte (the owner, 2026-12-26: "bớt bóng hơn"), after the Eclipsed Knight, the Sunpiercer and the Half-Given. What shone: near white spots on shoulder, bracer and thigh
plates, soft round lights on thighs, chest and arms, and the white edge of the scythe. Lone spots are drawn back to what lies round them, the wide light is pressed down, and each stuff (hide, old
bronze, bone, blade) falls into a few flat tones of its own with a little grain. The drawing and every shape stay. What burns (eyes, gem, the pink of the blade, its mist) is not touched.
LEVEL 0 = as painted, 1 light, 2 dead bronze, 3 burnt; env MATTE overrides it for a demo. fix(cells) changes {part: 128 x 128 RGBA} in place, after veyrath_clean."""
import os
import warnings

import numpy as np
from scipy import ndimage as nd

LEVEL = 1
LUM = np.array([0.2126, 0.7152, 0.0722])
KNEE = {"hide": 30.0, "plate": 34.0, "bone": 60.0, "blade": 44.0}
#          the lightest a stuff may be, how much of a lone spot goes, what is left of the wide light, how much colour stays, grain
CAP = {1: {"hide": 66, "plate": 100, "bone": 160, "blade": 132}, 2: {"hide": 54, "plate": 76, "bone": 134, "blade": 104}, 3: {"hide": 45, "plate": 58, "bone": 106, "blade": 82}}
SPOT, WIDE, HUE, GRAIN = {1: 0.4, 2: 0.65, 3: 0.75}, {1: 0.75, 2: 0.5, 3: 0.35}, {1: 0.95, 2: 0.85, 3: 0.7}, {1: 2.0, 2: 4.0, 3: 5.0}
STEP = {"hide": 6.5, "plate": 8.5, "bone": 14.0, "blade": 11.0}


def stuff(a: np.ndarray, part: str) -> dict:
    r, g, b = (a[..., i].astype(int) for i in range(3)); on = a[..., 3] > 0; l = a[..., :3] @ LUM
    burns = on & (((r - g > 34) & (b - g > 4)) | ((b - g > 40) & (r - g > 14)) | ((r - g > 70) & (b > 40)))
    if part in ("head", "jaw"): burns |= on & (((b > r) & (b - g > 24)) | ((l > 190) & (b >= r - 6)))
    rest = on & ~burns; warm = r - b > 12; blade = rest & (part == "scythe") & ~warm
    horn = {"head": 78, "jaw": 78, "wing_front_outer": 60, "wing_front_inner": 60, "wing_back": 60, "leg_front_foot": 60, "leg_back_foot": 60, "hand_front": 60, "hand_back": 60}.get(part, 128)
    bone = rest & ~blade & (r - b > (26 if horn < 100 else 46)) & (l > horn); plate = rest & ~blade & ~bone & warm
    return {"blade": blade, "bone": bone, "plate": plate, "hide": rest & ~blade & ~bone & ~plate}


def matte(a: np.ndarray, part: str, level: int) -> np.ndarray:
    c = a[..., :3].astype(float); l = c @ LUM; o = a.copy(); n = np.random.default_rng(len(part) * 31).random(l.shape) - 0.5
    for kind, m in stuff(a, part).items():
        if not m.any(): continue
        knee, cap = KNEE[kind], CAP[level][kind]; near = np.where(m, l, np.nan)
        with warnings.catch_warnings(): warnings.simplefilter("ignore"); mid = nd.generic_filter(near, np.nanmedian, size=3, mode="constant", cval=np.nan)
        q = l - np.clip(l - np.where(np.isnan(mid), l, mid), 0, None) * SPOT[level]
        w = m.astype(float); wide = nd.gaussian_filter(np.where(m, q, 0), 2.6) / np.maximum(nd.gaussian_filter(w, 2.6), 1e-3)
        q = q - np.clip(wide - knee, 0, None) * (1 - WIDE[level]) * (0.6 if kind == "bone" else 1.0)
        room = cap - knee; z = np.where(q > knee, knee + room * (1 - np.exp(-np.clip(q - knee, 0, None) / room)), q) + n * GRAIN[level] * np.clip((q - 22) / 20, 0, 1)
        k = np.where(z > 20, np.round(z / STEP[kind]), -1).astype(int)
        for s in np.unique(k[m & (k >= 0)]):
            i = m & (k == s); tone = np.median(c[i], 0); tone = tone * (s * STEP[kind]) / max(tone @ LUM, 1.0)
            own = c[i] * (s * STEP[kind] / np.maximum(l[i], 1.0))[:, None]; v = tone * 0.7 + own * 0.3; grey = (v @ LUM)[:, None]
            o[i, :3] = np.clip(np.round((grey + (v - grey) * HUE[level]) / 3) * 3, 0, 255).astype(np.uint8)
    return o


def fix(cells: dict) -> None:
    level = int(os.environ.get("MATTE", LEVEL))
    if level == 0: return
    for part in cells:
        if part != "scythe_fx": cells[part] = matte(cells[part], part, level)
