"""Puts the owner's 70 small icons (source64/NN_<name>.png, 64 x 64) into the game: 1 to 25 the interface cells of the atlas, 26 to 66 the
statuses, 67 to 69 pause, chevron and dot, 70 the app icon.
Usage: <venv python> -I make_small.py <source64 folder> <project folder>      (run it after art_src/icons_hd/build.py and make_icons.py)"""
import glob
import os
import sys

import numpy as np
from PIL import Image

SRC, UI = sys.argv[1], sys.argv[2] + "/assets/sprites/ui/"
APP = sys.argv[2] + "/assets/sprites/"
NAMES = ["coin", "gem", "key", "gear", "gift", "scroll", "ad", "bag", "chest", "shop", "helmet", "torii", "swords", "star", "skull", "sword", "drop",
         "fog", "heart", "shield", "lock", "armor", "ring", "talisman", "chest_gold", "bolt", "close", "check", "stone", "music", "sound", "hourglass"]


# The darkest pictures sink into the game's stone: their dark tones are lifted (a gamma on the brightness, hue and drawing kept).
LIFT = {"gear": 0.5, "torii": 0.55, "ad": 0.55, "shop": 0.65, "armor": 0.68, "helmet": 0.68, "lock": 0.65, "icon_pause": 0.6, "icon_chevron": 0.65, "bind": 0.6, "sound": 0.75, "music": 0.75,
        "bag": 0.75, "shield": 0.75, "fog": 0.75, "crimson_mark": 0.7, "miasma": 0.75, "corrupted": 0.8, "realm": 0.8, "rust": 0.85}


def lifted(im: Image.Image, gamma: float) -> Image.Image:
    a = np.asarray(im).astype(np.float32)
    v = np.maximum(a[..., :3].max(-1, keepdims=True), 1.0) / 255.0
    a[..., :3] = np.clip(a[..., :3] * v ** (gamma - 1.0), 0, 255)
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


def grow(im: Image.Image, side: int) -> Image.Image:
    """64 px to `side`, each art pixel kept square: a whole multiple first, then a box average (alpha weighted)."""
    k = -(-side * 2 // 64)
    return im.resize((64 * k, 64 * k), Image.NEAREST).convert("RGBa").resize((side, side), Image.BOX).convert("RGBA")


atlas = Image.open(UI + "home_icons.png").convert("RGBA")
for path in sorted(glob.glob(SRC + "/*.png")):
    num, name = os.path.basename(path)[:-4].split("_", 1)
    n, im = int(num), Image.open(path).convert("RGBA")
    if name in LIFT and n != 34:   # 34 is the bright blue status shield
        im = lifted(im, LIFT[name])
    if n <= 25:
        i = NAMES.index(name)
        atlas.paste(grow(im, 96), (2 + i % 6 * 100, 2 + i // 6 * 100))
    elif n <= 66:
        assert os.path.exists(UI + "status/%s.png" % name), name
        im.save(UI + "status/%s.png" % name, optimize=True)
    elif n <= 69:
        im.save(UI + name + ".png", optimize=True)
    else:
        art = im.crop(im.getbbox())
        for side, file in ((512, "app_icon.png"), (192, "app_icon_192.png")):
            big = art.resize((art.width * 24, art.height * 24), Image.NEAREST).convert("RGBa").resize((side, side), Image.BOX).convert("RGBA")
            big.save(APP + file, optimize=True)
atlas.save(UI + "home_icons.png", optimize=True)
