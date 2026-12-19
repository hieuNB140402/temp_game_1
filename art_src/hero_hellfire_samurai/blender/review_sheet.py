"""Turns the raw renders of render_review.py into review sheets (system python with Pillow).

    python3 review_sheet.py <render dir>

- pixel.png: the game-size render snapped to one palette, binary alpha, a 1 px dark outline, scaled x4 (4 screen points per pixel)
- turn_sheet.png: the 8 turntable views; battle.png: HD battle angle | close-up | pixel version
"""
import os
import sys

from PIL import Image, ImageDraw

D = sys.argv[1] if __name__ == "__main__" else ""
BG = (58, 56, 66)
PALETTE = ["#0d0b10", "#0e0d12", "#1d1c23", "#3f3b47", "#1a0608", "#3a0b0f", "#5a1218", "#ff6a1c", "#0f0e13", "#24222b", "#4a4655", "#2a0608", "#7a1418", "#b8282c", "#1d0709", "#4a0d12", "#8f1b28",
           "#0d0507", "#22090c", "#3d1114", "#140405", "#3a0b0e", "#6a1517", "#6e4a14", "#c4943a", "#f3d27c", "#6e1b0b", "#a8341a",
           "#6c6470", "#a99f90", "#f1e7cf", "#22232b", "#4f515e", "#a5a3b3", "#c9481a", "#e8662a", "#ff7a2a", "#ff9d45", "#ffd27c"]
PAL = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in PALETTE]
OUTLINE = PAL[0]


def snap(c):
    return min(PAL, key=lambda p: (p[0] - c[0]) ** 2 * 0.3 + (p[1] - c[1]) ** 2 * 0.59 + (p[2] - c[2]) ** 2 * 0.11)


def pixelize(path, id_path=None, depth_path=None):
    """Palette snap, binary alpha, a dark outline round the figure and, given the id and depth passes, a dark line
    where a nearer body part covers a farther one (drawn on the farther side, so the near part keeps its shape)."""
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    src = im.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    o = out.load()
    solid = [[src[x, y][3] >= 128 for y in range(h)] for x in range(w)]
    ids = Image.open(id_path).convert("RGBA").load() if id_path else None
    dep = Image.open(depth_path).convert("RGBA").load() if depth_path else None

    def inner_edge(x, y):
        if ids is None:
            return False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            qx, qy = x + dx, y + dy
            if 0 <= qx < w and 0 <= qy < h and solid[qx][qy] and abs(ids[x, y][0] - ids[qx, qy][0]) > 8 and dep[x, y][0] > dep[qx, qy][0] + 3:
                return True
        return False
    for x in range(w):
        for y in range(h):
            if solid[x][y]:
                c = src[x, y][:3]
                glow = max(c) > 200 and c[0] > c[2] + 60
                o[x, y] = (OUTLINE if (not glow and inner_edge(x, y)) else snap(c)) + (255,)
            elif any(0 <= x + dx < w and 0 <= y + dy < h and solid[x + dx][y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = OUTLINE + (255,)
    return out


def on_bg(im, col=BG):
    b = Image.new("RGBA", im.size, col + (255,))
    b.alpha_composite(im.convert("RGBA"))
    return b.convert("RGB")


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 8 + 7 * len(text), 18), fill=(20, 20, 24))
    d.text((4, 3), text, fill=(240, 230, 210))
    return im


def main():
    px = pixelize(os.path.join(D, "battle_px_raw.png"))
    px4 = px.resize((px.width * 4, px.height * 4), Image.NEAREST)
    px4.save(os.path.join(D, "pixel.png"))
    tiles = []
    for a in range(0, 360, 45):
        p = os.path.join(D, "turn_%d.png" % a)
        if os.path.exists(p):
            tiles.append(label(on_bg(Image.open(p)), "%d deg" % a))
    if tiles:
        w, h = tiles[0].size
        sheet = Image.new("RGB", (w * 4, h * 2))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 4) * w, (i // 4) * h))
        sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(os.path.join(D, "turn_sheet.png"))
    hd = label(on_bg(Image.open(os.path.join(D, "battle_hd.png"))), "battle angle (HD)")
    cu = label(on_bg(Image.open(os.path.join(D, "closeup.png"))).resize((512, 512), Image.LANCZOS), "close-up")
    pxs = label(on_bg(px4).resize((512, 512), Image.NEAREST), "in game: 4 pt per pixel")
    s = Image.new("RGB", (512 * 3 + 20, 640), (24, 24, 28))
    s.paste(hd, (0, 0))
    s.paste(cu, (522, 64))
    s.paste(pxs, (1044, 64))
    s.save(os.path.join(D, "battle.png"))
    print("sheets in", D)


if __name__ == "__main__":
    main()
