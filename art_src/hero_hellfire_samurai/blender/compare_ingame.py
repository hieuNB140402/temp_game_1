"""In-game comparison and turntable GIF for the model review (system python with Pillow).

    python3 compare_ingame.py <render dir> <project root>

ingame.png: the battle backdrop at 1:1 game points with today's samurai, the new one at today's height and a larger
new one, all standing where the hero stands (feet at 260, 955), plus a x2 crop. turntable.gif from gif/g_*.png.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_sheet import pixelize, on_bg  # noqa: E402  (review_sheet runs its sheets on import, so guard below)

D, ROOT = sys.argv[1], sys.argv[2]
bg = Image.open(os.path.join(ROOT, "assets/sprites/backgrounds/bg_battle.png")).convert("RGBA")
old = Image.open(os.path.join(ROOT, "assets/sprites/units/hero_hellfire_samurai/idle.png")).convert("RGBA")
FEET = (229, 955)   # rig ground point in world points
CROP = (0, 450, 1080, 1010)


def stand(sprite, feet_xy):
    """Paste a 4x pixel sprite so the middle of its lowest rows sits on feet_xy."""
    px = sprite.load()
    w, h = sprite.size
    bottom = max(y for y in range(h) for x in range(w) if px[x, y][3] > 0)
    xs = [x for y in range(bottom - 6, bottom + 1) for x in range(w) if px[x, y][3] > 0]
    cx = (min(xs) + max(xs)) // 2
    big = sprite.resize((w * 4, h * 4), Image.NEAREST)
    return big, (feet_xy[0] - cx * 4, feet_xy[1] - (bottom + 1) * 4)


panels = []
VIEWS = (("TODAY (2D rig)", None), ("NEW: 85 px, TURNED 45 DEG", "n"))
TITLES = [v[0] for v in VIEWS]
for title, kind in VIEWS:
    scene = bg.copy()
    if kind is None:
        scene.alpha_composite(old, (FEET[0] - 225, FEET[1] - 488))
    else:
        big, at = stand(pixelize(*[os.path.join(D, "ingame_%s_%s.png" % (k, kind)) for k in ("px", "id", "depth")]), FEET)
        scene.alpha_composite(big, at)
    crop = scene.crop((0, CROP[1], 540, CROP[3])).convert("RGB")
    d = ImageDraw.Draw(crop)
    d.rectangle((0, 0, 9 + 7 * len(title), 18), fill=(20, 20, 24))
    d.text((5, 4), title, fill=(240, 230, 210))
    panels.append(crop)
w, h = panels[0].size
sheet = Image.new("RGB", (w * len(VIEWS) + 10 * (len(VIEWS) - 1), h), (24, 24, 28))
for i, p in enumerate(panels):
    sheet.paste(p, (i * (w + 10), 0))
sheet.save(os.path.join(D, "ingame.png"))
zoom = Image.new("RGB", (600 * len(VIEWS) + 10 * (len(VIEWS) - 1), 1000), (24, 24, 28))
for i, p in enumerate(panels):
    zoom.paste(p.crop((80, 40, 380, 540)).resize((600, 1000), Image.NEAREST), (i * 610, 0))
zd = ImageDraw.Draw(zoom)
for i, t in enumerate(TITLES):
    zd.rectangle((i * 610, 0, i * 610 + 10 + 7 * len(t), 20), fill=(20, 20, 24))
    zd.text((i * 610 + 5, 5), t, fill=(240, 230, 210))
zoom.save(os.path.join(D, "ingame_x2.png"))
frames = [on_bg(Image.open(f)) for f in sorted(glob.glob(os.path.join(D, "gif", "g_*.png")))]
if frames:
    frames[0].save(os.path.join(D, "turntable.gif"), save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
print("ok", D)
