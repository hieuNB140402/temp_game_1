#!/usr/bin/env python3
"""3D -> pixel post step: snap every opaque pixel to the samurai palette, add a 1-pixel dark outline, upscale x4 onto the
512x512 cell (feet already registered by the fixed camera) and build the sheet + a comparison with the hand-coded 2D clip.
Run: python3 post_process.py <raw_dir> <out_dir> [<2d_atlas.png>]"""
import sys
from pathlib import Path
from PIL import Image

PALETTE = ["#0f1117", "#1b191c", "#343136", "#58545a", "#78707a", "#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096",
           "#7a5414", "#c88c1e", "#ffc83c", "#ffeb96", "#464c5c", "#788094", "#b4bccc", "#462c1e", "#704628", "#a06e3c", "#201d23", "#3f3b42", "#6a656d",
           "#15131a", "#2a272d", "#4c484f"]
OUTLINE = (15, 17, 23, 255)
SCALE = 4


def hex_rgb(h: str):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


PAL = [hex_rgb(h) for h in PALETTE]


def snap(px):
    r, g, b = px[:3]
    best = min(PAL, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2)
    return (*best, 255)


def process(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    w, h = img.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src = img.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] > 127:
                dst[x, y] = snap(src[x, y])
    # outline: transparent pixels 4-adjacent to the sprite
    for y in range(h):
        for x in range(w):
            if dst[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 127:
                        dst[x, y] = OUTLINE
                        break
    return out.resize((w * SCALE, h * SCALE), Image.NEAREST)


def main() -> None:
    raw, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = [process(Image.open(raw / f"f{i:02d}.png")) for i in range(12)]
    for i, f in enumerate(frames):
        f.save(out_dir / f"f{i:02d}.png")
    cell = frames[0].size[0]
    sheet = Image.new("RGBA", (4 * cell, 3 * cell), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, ((i % 4) * cell, (i // 4) * cell))
    sheet.save(out_dir / "sheet.png")
    if len(sys.argv) > 3:   # side by side with the hand-coded 2D clip (same 4x3 layout)
        old = Image.open(sys.argv[3]).convert("RGBA")
        crop = (20, 60, 500, 500)
        tile = (crop[2] - crop[0], crop[3] - crop[1])
        cmp = Image.new("RGBA", (tile[0] * 6, tile[1] * 4), (60, 60, 72, 255))
        for i in range(12):
            for k, im in enumerate((old.crop(((i % 4) * 512, (i // 4) * 512, (i % 4) * 512 + 512, (i // 4) * 512 + 512)), frames[i])):
                c = im.crop(crop)
                cmp.alpha_composite(c, (((i % 3) * 2 + k) * tile[0], (i // 3) * tile[1]))
        cmp.convert("RGB").resize((cmp.width // 2, cmp.height // 2), Image.NEAREST).save(out_dir / "compare_2d_vs_3d.png")
    print("ok", len(frames))


if __name__ == "__main__":
    main()
