"""Builds review GIFs and key-frame strips from render_clips.py frames (system python with Pillow).

    python3 clip_sheet.py <frames dir> <project root> <out dir>

Each clip: the pixelized samurai (palette, outline) on the battle backdrop at the hero's place, x2, 30 fps GIF.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_sheet import pixelize  # noqa: E402

D, ROOT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
bg = Image.open(os.path.join(ROOT, "assets/sprites/backgrounds/bg_battle.png")).convert("RGBA")
FEET = (229, 955)
# the model origin's pixel in every frame: the camera is fixed, so measure it once on the first idle frame's feet
first = pixelize(sorted(glob.glob(os.path.join(D, "idle", "f_*.png")))[0])
pxl = first.load()
w, h = first.size
bottom = max(y for y in range(h) for x in range(w) if pxl[x, y][3] > 0)
xs = [x for y in range(bottom - 6, bottom + 1) for x in range(w) if pxl[x, y][3] > 0]
ANCHOR = ((min(xs) + max(xs)) // 2, bottom + 1)
CROP = (40, 560, 560, 1000)   # world points around the hero, then x2 (wide enough for lunges and overhead cuts)
strips = []
rows = []
for cdir in sorted(glob.glob(os.path.join(D, "*"))):
    name = os.path.basename(cdir)
    frames = []
    for fp in sorted(glob.glob(os.path.join(cdir, "f_*.png"))):
        spr = pixelize(fp)
        big = spr.resize((w * 4, h * 4), Image.NEAREST)
        scene = bg.copy()
        scene.alpha_composite(big, (FEET[0] - ANCHOR[0] * 4, FEET[1] - ANCHOR[1] * 4))
        fr = scene.crop(CROP).convert("RGB")
        fr = fr.resize((fr.width * 2 // 2, fr.height * 2 // 2), Image.NEAREST)
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, 12 + 7 * len(name), 18), fill=(20, 20, 24))
        d.text((5, 4), name, fill=(240, 230, 210))
        frames.append(fr)
    frames[0].save(os.path.join(OUT, "%s.gif" % name), save_all=True, append_images=frames[1:] + [frames[-1]] * 8, duration=33, loop=0)
    pick = [frames[int(i * (len(frames) - 1) / 7)] for i in range(8)] if len(frames) > 8 else frames
    strip = Image.new("RGB", (pick[0].width * 4, pick[0].height * ((len(pick) + 3) // 4)))
    for i, p in enumerate(pick):
        strip.paste(p, ((i % 4) * p.width, (i // 4) * p.height))
    strip.save(os.path.join(OUT, "%s_strip.png" % name))
    strips.append(strip)
    print("GIF", name, len(frames))
    over = [frames[int(i * (len(frames) - 1) / 5)] for i in range(6)]
    row = Image.new("RGB", (over[0].width // 2 * 6, over[0].height // 2))
    for i, p in enumerate(over):
        row.paste(p.resize((p.width // 2, p.height // 2), Image.NEAREST), (i * p.width // 2, 0))
    rows.append(row)
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(os.path.join(OUT, "overview.png"))
