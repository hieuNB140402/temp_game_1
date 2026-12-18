"""Compose the sheet parts at their layout transforms (work/layout.json, else fit.json) in full.png space and save a side-by-side check:
left = assembled parts, middle = full.png, right = assembled over a faded full.png. Usage: assemble.py <work> <full.png> <out.png> [only,parts]"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W = Path(sys.argv[1])
full = Image.open(sys.argv[2]).convert("RGBA")
out = sys.argv[3]
only = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] else None

Z = ["cape", "tail_tip", "tail_mid", "tail_base", "foot_r", "shin_r", "thigh_r", "claw_r", "fore_r", "pauldron_r", "spine_0", "spine_1", "spine_2",
     "spine_3", "spine_4", "torso", "pelvis", "loincloth", "thigh_l", "shin_l", "foot_l", "jaw", "head", "cleaver", "arm_l", "fore_l", "claw_l"]


def place(canvas: Image.Image, name: str, t: dict, scale: float) -> None:
    src = W / ("cleaver.png" if name == "cleaver" else f"sheet_{name}.png")
    p = Image.open(src).convert("RGBA")
    s = t.get("scale", scale) if name != "cleaver" else 1.0
    p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
    if t.get("flip"):
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    p = p.rotate(t["angle"], resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(p, (round(t["cx"] - p.width / 2), round(t["cy"] - p.height / 2)))


lay_path = W / "layout.json"
lay = json.loads((lay_path if lay_path.exists() else W / "fit.json").read_text())
scale = float(lay.get("_scale", 1.6))
canvas = Image.new("RGBA", full.size, (0, 0, 0, 0))
order = [n for n in Z if n in lay and (only is None or n in only)]
for n in order:
    place(canvas, n, lay[n], scale)
bg = (60, 60, 70, 255)
a = Image.new("RGBA", full.size, bg); a.alpha_composite(canvas)
b = Image.new("RGBA", full.size, bg); b.alpha_composite(full)
c = Image.new("RGBA", full.size, bg)
faded = full.copy(); faded.putalpha(full.getchannel("A").point(lambda v: v * 0.35))
c.alpha_composite(faded)
ov = canvas.copy(); ov.putalpha(canvas.getchannel("A").point(lambda v: v * 0.75)); c.alpha_composite(ov)
sheet = Image.new("RGB", (full.width * 3 // 2, full.height // 2))
for i, im in enumerate((a, b, c)):
    sheet.paste(im.convert("RGB").resize((full.width // 2, full.height // 2), Image.LANCZOS), (i * full.width // 2, 0))
d = ImageDraw.Draw(sheet)
for n in order:
    t = lay[n]
    x, y = t["cx"] / 2 + 2 * full.width // 2, t["cy"] / 2
    d.text((x - 10, y - 5), n, fill=(255, 255, 0))
sheet.save(out)
