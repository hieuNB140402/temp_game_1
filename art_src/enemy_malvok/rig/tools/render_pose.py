"""Render the skeleton's rest pose in full space next to full.png (and over a faded copy), with pivots marked. Usage: render_pose.py <work> <full.png> <out.png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk  # noqa: E402

W = Path(sys.argv[1]) if __name__ == "__main__" else Path(__file__).parent.parent / "work"


def part_image(name: str) -> Image.Image:
    return Image.open(W / ("cleaver.png" if name == "cleaver" else f"sheet_{name}.png")).convert("RGBA")


def compose(tr: dict, size) -> Image.Image:
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    for name in sorted(tr, key=lambda n: tr[n]["z"]):
        t = tr[name]
        im = part_image(name)
        s = t["scale"]
        if s != 1.0:
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        px, py = t["pivot"][0] * s, t["pivot"][1] * s
        # rotate about the pivot: pad so the pivot is the image centre, then rotate (PIL is counter-clockwise)
        r = int(max(px, im.width - px, py, im.height - py)) + 2
        pad = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
        pad.alpha_composite(im, (int(r - px), int(r - py)))
        rot = pad.rotate(-t["angle"], resample=Image.BICUBIC)
        canvas.alpha_composite(rot, (int(t["pos"][0] - r), int(t["pos"][1] - r)))
    return canvas


if __name__ == "__main__":
    full = Image.open(sys.argv[2]).convert("RGBA")
    out = sys.argv[3]
    tr = sk.solve(W)
    canvas = compose(tr, full.size)
    bg = (60, 60, 70, 255)
    a = Image.new("RGBA", full.size, bg); a.alpha_composite(canvas)
    d = ImageDraw.Draw(a)
    for n, t in tr.items():
        x, y = t["pos"]
        d.rectangle([x - 6, y - 6, x + 6, y + 6], outline=(0, 255, 120, 255), width=3)
    d.line([(0, sk.GROUND_Y), (full.width, sk.GROUND_Y)], fill=(0, 200, 255, 255), width=3)
    b = Image.new("RGBA", full.size, bg); b.alpha_composite(full)
    c = Image.new("RGBA", full.size, bg)
    faded = full.copy(); faded.putalpha(full.getchannel("A").point(lambda v: int(v * 0.35))); c.alpha_composite(faded)
    ov = canvas.copy(); ov.putalpha(canvas.getchannel("A").point(lambda v: int(v * 0.7))); c.alpha_composite(ov)
    sheet = Image.new("RGB", (full.width * 3 // 2, full.height // 2))
    for i, im in enumerate((a, b, c)):
        sheet.paste(im.convert("RGB").resize((full.width // 2, full.height // 2), Image.LANCZOS), (i * full.width // 2, 0))
    sheet.save(out)
