"""Shared bits of the samurai's pixel effects: the blood-fire ramp, steel, a canvas, a 1 px rim, and the FxFlip sheet writer
(assets/sprites/vfx/karma/<id>/sheet.png + sheet.json, frames side by side, meta.pivot in frame px)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

PX = 6 * 0.8271   # screen pt per art px: the samurai's x1.5 grid
RAMP = [(26, 4, 10), (64, 8, 18), (122, 14, 22), (196, 30, 26), (246, 98, 38), (255, 178, 74), (255, 240, 196)]   # black-red -> white-hot
STEEL = [(24, 26, 32), (62, 69, 82), (110, 118, 132), (168, 176, 188), (222, 228, 236)]
GOLD = [(90, 56, 12), (176, 120, 30), (236, 190, 80)]


def canvas(w, h):
    return np.zeros((h, w, 4), np.uint8)


def put(img, x, y, col):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
        img[y, x] = (*col, 255)


def rim(img, col=RAMP[0]):
    a = img[..., 3] > 0
    ring = ~a & (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1))
    img[ring] = (*col, 255)


def sheet(game, fid, frames, pivot, loop=False):
    d = Path(game) / "assets/sprites/vfx/karma" / fid
    d.mkdir(parents=True, exist_ok=True)
    h, w = frames[0][0].shape[:2]
    big = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    meta = []
    for i, (im, ms) in enumerate(frames):
        big.paste(Image.fromarray(im), (i * w, 0))
        meta.append({"filename": f"{fid} {i}", "frame": {"x": i * w, "y": 0, "w": w, "h": h}, "duration": ms})
    big.save(d / "sheet.png")
    (d / "sheet.json").write_text(json.dumps({"frames": meta, "meta": {"app": "art_src/hero_samurai64/fx", "image": "sheet.png",
                                                                       "size": {"w": big.width, "h": h}, "pivot": list(pivot), "loop": loop}}, indent=1))
    return big
