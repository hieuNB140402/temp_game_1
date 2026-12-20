"""Compose the fitted sheet parts in full.png space: [assembled | full.png | assembled over faded full | difference map] + IoU and colour match.
python -I assemble.py <work> <full.png> <out.png> [layout.json name]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

W, full, out = Path(sys.argv[1]), Image.open(sys.argv[2]).convert("RGBA"), sys.argv[3]
lay = json.loads((W / (sys.argv[4] if len(sys.argv) > 4 else "fit.json")).read_text())
Z = ["claws_r", "mount_r", "fist_r", "strap_r", "fore_r", "arm_r", "foot_r", "shin_r", "thigh_r", "loincloth", "pelvis", "belly", "torso",
     "thigh_l", "shin_l", "foot_l", "jaw", "head", "arm_l", "fore_l", "fist_l", "claws_l"]
Z = lay.get("_order", Z)
canvas = Image.new("RGBA", full.size, (0, 0, 0, 0))
for n in Z:
    if n not in lay:
        continue
    t = lay[n]
    p = Image.open(W / f"sheet_{n}.png").convert("RGBA")
    s = t["scale"]
    p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
    if t.get("flip"):
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    p = p.rotate(t["angle"], resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(p, (round(t["cx"] - p.width / 2), round(t["cy"] - p.height / 2)))
A = np.asarray(canvas).astype(np.float32); B = np.asarray(full).astype(np.float32)
ma, mb = A[:, :, 3] > 128, B[:, :, 3] > 128
iou = (ma & mb).sum() / max(1, (ma | mb).sum())
both = ma & mb
dc = np.abs(A[:, :, :3] - B[:, :, :3]).sum(2)
close = (dc[both] < 90).mean() if both.any() else 0
print(f"silhouette IoU {iou:.3f}  colour close (sum diff < 90) {close:.3f}  only-assembled {(ma & ~mb).sum()}  only-full {(mb & ~ma).sum()}")
bg = (60, 60, 70, 255)
a = Image.new("RGBA", full.size, bg); a.alpha_composite(canvas)
b = Image.new("RGBA", full.size, bg); b.alpha_composite(full)
c = Image.new("RGBA", full.size, bg)
fd = full.copy(); fd.putalpha(full.getchannel("A").point(lambda v: v * 0.35)); c.alpha_composite(fd)
ov = canvas.copy(); ov.putalpha(canvas.getchannel("A").point(lambda v: v * 0.75)); c.alpha_composite(ov)
dm = np.zeros(B.shape[:2] + (3,), np.uint8); dm[:] = (40, 40, 48)
dm[both] = np.clip(np.stack([dc[both] / 3] * 3, 1), 0, 255).astype(np.uint8)
dm[ma & ~mb] = (230, 60, 60); dm[mb & ~ma] = (60, 160, 255)
d = Image.fromarray(dm)
sheet = Image.new("RGB", (full.width * 2, full.height // 2))
for i, im in enumerate((a.convert("RGB"), b.convert("RGB"), c.convert("RGB"), d)):
    sheet.paste(im.resize((full.width // 2, full.height // 2), Image.LANCZOS), (i * full.width // 2, 0))
dr = ImageDraw.Draw(sheet)
for n in Z:
    if n in lay:
        dr.text((lay[n]["cx"] / 2 + full.width - 20, lay[n]["cy"] / 2 - 6), n, fill=(255, 255, 0))
sheet.save(out)
