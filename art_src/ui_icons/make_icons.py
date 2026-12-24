"""Writes the owner's icons (masters/, cut by cut_masters.py) into the game's icon atlas and the Hell Ember sheets.
Usage: <venv python> -I make_icons.py <masters folder> <project folder>
The atlas: 6 columns, 96 px cells, step 100, origin 2, in the order of UiKit.ICON_NAMES. Cells not listed here keep their picture
(art_src/icons_hd/build.py drew them); run this after that script."""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

MASTERS, GAME = sys.argv[1], sys.argv[2] + "/assets/sprites/"
CELL, STEP, ORIGIN, COLS = 96, 100, 2, 6
CELLS = {"coin": 0, "gem": 1, "key": 2, "chest": 8, "chest_gold": 24, "stone": 28, "key_gold": 32, "nav_home": 33, "nav_hero": 34, "nav_shop": 35,
         "nav_modes": 36, "nav_talents": 37, "story": 38, "daily": 39, "quests": 40, "skills_up": 41, "stats_up": 42}
COUNT = 43


def fit(im: Image.Image, side: int, room: int) -> Image.Image:
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255.0
    k = (side - 2 * room) / max(im.size)
    size = (max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k)))
    q = np.stack([np.asarray(Image.fromarray(a[..., c]).resize(size, Image.BOX)) for c in range(4)], -1)
    al = q[..., 3:].copy()
    q[..., :3] = np.where(al > 1, q[..., :3] * 255.0 / np.maximum(al, 1), 0)
    out = Image.new("RGBA", (side, side))
    out.paste(Image.fromarray(q.clip(0, 255).round().astype(np.uint8), "RGBA"), ((side - size[0]) // 2, (side - size[1]) // 2))
    return out


def rimmed(im: Image.Image, gain: float) -> Image.Image:
    """Brighter, with a dark outline: the thin keys must show on an orange or violet button at 44 px."""
    pad = 14
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    big.paste(im, (pad, pad))
    a = np.asarray(big).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * gain, 0, 255)
    solid = a[..., 3] > 90
    ink = Image.new("RGBA", big.size)
    ink.putalpha(Image.fromarray((ndimage.binary_dilation(solid, iterations=9) * 235).astype(np.uint8)))
    ink = Image.fromarray(np.concatenate([np.full(a.shape[:2] + (3,), (24, 16, 26), np.uint8), np.asarray(ink)[..., 3:]], -1), "RGBA")
    ink.alpha_composite(Image.fromarray(a.round().astype(np.uint8), "RGBA"))
    return ink


def tinted(im: Image.Image, dark: float, light: float, sat: float, gain: float) -> Image.Image:
    """Moves the violet of a tab picture (hue 215 to 312) to another colour, `dark` in the shadows to `light` in the
    bright parts (degrees); the reds, the gold, the skin and the steel keep theirs."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb = a[..., :3] / 255.0
    v, low = rgb.max(-1), rgb.min(-1)
    c = v - low
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = np.maximum(c, 1e-6)
    hue = np.where(v == r, ((g - b) / d) % 6.0, np.where(v == g, (b - r) / d + 2.0, (r - g) / d + 4.0)) * 60.0
    violet = (hue > 215) & (hue < 312) & (c > 0.02)
    s = np.clip(c / np.maximum(v, 1e-6) * sat, 0, 1)
    s = np.where((s < 0.4) & (v > 0.4), s * 0.35, s)   # steel and white hair stay grey
    h = (dark + (light - dark) * v) % 360.0
    v2 = np.clip(v * gain, 0, 1)
    k = (np.array([5.0, 3.0, 1.0])[None, None, :] + h[..., None] / 60.0) % 6.0
    new = v2[..., None] * (1 - s[..., None] * np.clip(np.minimum(k, 4 - k), 0, 1))
    a[..., :3] = np.where(violet[..., None], new, rgb) * 255.0
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


TINT = {"nav_home": (12, 46, 1.05, 1.1)}


def hexs(*h: str) -> np.ndarray:
    return np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in h], np.float32)


IRON = hexs("0e0d11", "2c2b31", "625e62", "a8a19a", "e6dcc8")
EMBER = hexs("16080a", "5a180c", "b84414", "f08a34", "ffdc92")
FORGED = ["nav_shop", "nav_hero", "nav_modes", "nav_talents"]


def ramp(y: np.ndarray, r: np.ndarray) -> np.ndarray:
    return np.stack([np.interp(y, np.linspace(0, 1, len(r)), r[:, c]) for c in range(3)], -1)


def forged(im: Image.Image) -> Image.Image:
    """The four screens' pictures in iron and embers (the owner's choice of three palettes, 2026-12-24): the light and shade of the picture
    on an iron ramp, and its glowing colours on an ember one, like PLAY and the fires of the dais."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb = a[..., :3] / 255.0
    y = rgb @ np.array([0.36, 0.50, 0.14], np.float32)
    lo, hi = np.percentile(y[a[..., 3] > 128], [3, 98.5])
    y = np.clip((y - lo) / (hi - lo), 0, 1) ** 0.85
    k = np.clip((rgb.max(-1) - rgb.min(-1) - 0.38) / 0.22, 0, 1)[..., None]
    a[..., :3] = ramp(y, IRON) * (1 - k) + ramp(np.clip(y * 1.15, 0, 1), EMBER) * k
    return Image.fromarray(a.clip(0, 255).round().astype(np.uint8), "RGBA")


def graded(im: Image.Image, sat: float, cap: float, gain: float, warm: float) -> Image.Image:
    """The dark fantasy grade (owner, 2026-12-24: the Home icons looked like RGB lights): colours lose their neon (`sat`, and no pixel keeps
    more colour than about `cap`), shadows sink towards ink, lights turn to candle light on old brass and bone (`warm`)."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb = a[..., :3] / 255.0
    y = (rgb @ np.array([0.30, 0.55, 0.15], np.float32))[..., None]
    c = (rgb - y) * sat
    top = np.abs(c).max(-1, keepdims=True)
    c *= cap * np.tanh(top / cap) / np.maximum(top, 1e-6)
    y = np.clip(y * gain, 0, 1)
    y = y * (0.72 + 0.28 * np.clip(y / 0.45, 0, 1))
    tone = np.array([0.90, 0.95, 1.14]) * (1 - y) + np.array([1.13, 1.0, 0.78]) * y
    out = y * (1 - warm) + y * tone * warm + c
    a[..., :3] = np.clip(out, 0, 1) * 255.0
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


# The other pictures of the Home screen (Gold, Gems and the "+" keep their colours, the owner's choice): saturation, colour cap, brightness, warmth.
GRADE = {"skills_up": (0.32, 0.10, 0.88, 1.5), "daily": (0.62, 0.21, 0.84, 1.0), "quests": (0.64, 0.23, 0.80, 1.0), "chest": (0.70, 0.22, 0.92, 1.0)}


def master(name: str) -> Image.Image:
    art = Image.open("%s/%s.png" % (MASTERS, name)).convert("RGBA")
    if name in FORGED:
        return forged(art)
    if name in TINT:
        art = tinted(art, *TINT[name])
    return graded(art, *GRADE[name]) if name in GRADE else art


RIM = {"key": 1.5, "key_gold": 1.15}

old = Image.open(GAME + "ui/home_icons.png").convert("RGBA")
atlas = Image.new("RGBA", (COLS * STEP + ORIGIN, -(-COUNT // COLS) * STEP + ORIGIN))
atlas.paste(old.crop((0, 0, atlas.width, min(old.height, atlas.height))), (0, 0))
for name, i in CELLS.items():
    art = master(name)
    if name in RIM:
        art = rimmed(art, RIM[name])
    atlas.paste(fit(art, CELL, 1), (ORIGIN + i % COLS * STEP, ORIGIN + i // COLS * STEP))
atlas.save(GAME + "ui/home_icons.png", optimize=True)

# The few icons a screen shows at 100 px or more (UiKit.big_icon).
os.makedirs(GAME + "ui/big", exist_ok=True)
for name in ["chest", "chest_gold", "coin", "gem", "nav_home", "nav_hero", "nav_shop", "nav_modes", "nav_talents", "daily", "quests", "skills_up"]:
    fit(master(name), 176, 2).save(GAME + "ui/big/%s.png" % name, optimize=True)

# Hell Ember: a still, and 4 frames where the fire glows up and down (EmberIcon plays them back and forth).
ember = np.asarray(Image.open(MASTERS + "/ember.png").convert("RGBA")).astype(np.float32)
fire = (ember[..., 0] > 150) & (ember[..., 0] > ember[..., 2] * 1.6)
sheet = Image.new("RGBA", (2 + 4 * 68, 68))
for i, gain in enumerate([0.94, 1.0, 1.1, 1.22]):
    f = ember.copy()
    f[..., :3][fire] = np.clip(ember[..., :3][fire] * gain + (gain - 1.0) * 60.0, 0, 255)
    im = fit(Image.fromarray(f.round().astype(np.uint8), "RGBA"), 64, 1)
    sheet.paste(im, (2 + i * 68, 2))
    if i == 1:
        im.save(GAME + "items/icon_hell_ember.png", optimize=True)
sheet.save(GAME + "items/icon_hell_ember_idle.png", optimize=True)
print("atlas", atlas.size)
