"""The icon of each Relic, from the owner's pictures in relics/ (1024 x 1024; branding_iron is 64 x 64).
Usage: python -I make_relics.py <project>/assets/sprites/ui/relics
What is drawn is fitted into the middle of a 176 x 176 file (mipmaps on in the .import), named rl_<relic>.png like the Relic's id. The
darkest ones are lifted a little so that they do not sink into the dark stone."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

SRC = Path(__file__).resolve().parent / "relics"
SIDE, FIT = 176, 168
LIFT = {"cursed_crown": 1.5, "flaying_hook": 1.25, "ashen_heart": 1.25, "soul_mirror": 1.2, "oathkeeper_guard": 1.15, "crimson_chalice": 1.15}

for f in sorted(SRC.glob("*.png")):
    im = Image.open(f).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 60 else 0).getbbox())
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb = a[..., :3] ** (1.0 / LIFT.get(f.stem, 1.0))
    pre = Image.fromarray((np.dstack([rgb * a[..., 3:], a[..., 3]]) * 255.0 + 0.5).astype(np.uint8), "RGBA")   # premultiplied: no dark fringe
    if max(im.size) <= 64:   # whole pixels
        k = -(-FIT // max(im.size))
        pre = pre.resize((im.width * k, im.height * k), Image.NEAREST)
    k = FIT / max(pre.size)
    if k < 1.0:
        pre = pre.resize((round(pre.width * k), round(pre.height * k)), Image.LANCZOS)
    p = np.asarray(pre).astype(np.float32)
    out = np.dstack([np.clip(p[..., :3] / np.maximum(p[..., 3:], 1.0) * 255.0, 0, 255), p[..., 3]])
    cell = Image.new("RGBA", (SIDE, SIDE))
    cell.paste(Image.fromarray(out.astype(np.uint8), "RGBA"), ((SIDE - pre.width) // 2, (SIDE - pre.height) // 2))
    cell.save(Path(sys.argv[1]) / f"rl_{f.stem}.png", optimize=True)
    print(f.stem, pre.size)
