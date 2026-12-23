"""The oni head of Undying Flame Body: the owner's own pixels (source/owner/demon2_64x64_cut22.png, drawn on the samurai's 64 x 64 canvas), cut to the
place of his head, 23 x 20 art px at 6 rig px. Only the skin, the horns and the ear are the head; the flames of the picture are the mould of the burning
mane (fx/make_oni_fx.py). Usage: python -I oni_head.py <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OWNER = Path(__file__).resolve().parents[2] / "source" / "owner" / "demon2_64x64_cut22.png"
BOX = (25, 2, 48, 22)          # his head on the canvas (rig.json: origin 390, 252)
OUTLINE = [(22, 8), (19, 12), (19, 18), (20, 21), (17, 24), (15, 22), (11, 20), (12, 24), (14, 28), (16, 33), (16, 43), (33, 43), (34, 38), (36, 33), (37, 28), (38, 22),
           (41, 18), (41, 13), (39, 9), (38, 9), (38, 14), (36, 17), (33, 19), (30, 21), (26, 19), (24, 15)]     # round the skin, on the large picture's 43 x 45 cells


def split():
    """(the head, the flames), both 23 x 20 RGBA."""
    a = np.asarray(Image.open(OWNER).convert("RGBA"))
    m = Image.new("L", (512, 512))
    ImageDraw.Draw(m).polygon([((x * 22 / 43 + 25) * 8, (y * 23 / 45 + 2) * 8) for x, y in OUTLINE], fill=255)
    skin = np.asarray(m.resize((64, 64), Image.BOX)) > 110
    x0, y0, x1, y1 = BOX
    a, skin = a[y0:y1, x0:x1].copy(), skin[y0:y1, x0:x1].copy()
    edge = ~(np.pad(skin, 1)[2:, 1:-1] & np.pad(skin, 1)[:-2, 1:-1] & np.pad(skin, 1)[1:-1, 2:] & np.pad(skin, 1)[1:-1, :-2])
    skin &= ~(edge & (a[..., 1] > 95) & (np.arange(20)[:, None] > 9))          # orange pixels on the rim below the horns belong to the fire
    head, fire = a.copy(), a.copy()
    head[~skin] = 0
    fire[skin] = 0
    return head, fire


def tone(rgb):
    """The owner's colours brought down to the reds of his armour (5c1f25 .. a6393a) and the old gold of his helmet: less glare, a little towards crimson.
    The eyes and the teeth (the yellows) keep more of their light, so the face still reads."""
    c = rgb.astype(float)
    grey = c @ np.array([0.30, 0.59, 0.11])
    light = np.clip((c[..., 1] - 110) / 90, 0, 1)[..., None]                    # 0 the skin, 1 the yellow of the eyes
    out = grey[..., None] + (c - grey[..., None]) * (0.74 - 0.10 * light)
    out = out * (0.80 + 0.10 * light) + np.array([2, 2, 9]) * (1 - light)
    return np.clip(0.5 * (c + out), 0, 255).astype(np.uint8)                    # half way: the owner found the full step too dull


def picture():
    a = split()[0]
    a[..., :3] = tone(a[..., :3])
    return Image.fromarray(a)


if __name__ == "__main__":
    picture().resize((138, 120), Image.NEAREST).save(sys.argv[1])
