"""The energy (AP) icon from the owner's picture: <venv python> -I make_energy.py source/energy.png <out dir>   (needs numpy and Pillow)
energy.png  the whole picture, 60 px high (the skill screen's Energy Cost)
orb.png     the swirl without its sparks, one art pixel = one pixel (the AP row, the cost chips, the hold card)
point.png   the swirl 61 px high (a point of the AP row)
small.png   the swirl 28 px high (inside a line of text)
badge.png   the swirl in a 48 px square (the effect rows and the badges, beside the status icons)"""
import sys
import numpy as np
from PIL import Image

X, Y, PX, PY = 455.5, 442.4, 10.03, 9.96        # the picture's own pixel grid
COLS, ROWS = 38, 41
BODY = (455, 442, 776, 852)                      # the swirl; the sparks around it are left out by their shapes below
src = Image.open(sys.argv[1]).convert("RGBA")
a = np.array(src).astype(float)
a[a[..., 3] < 128] = 0


def swirl():
    """The connected swirl alone (flood fill from its middle)."""
    m = a[..., 3] >= 128
    seen = np.zeros_like(m); seen[690, 650] = True
    while True:
        g = seen.copy()
        g[1:] |= seen[:-1]; g[:-1] |= seen[1:]; g[:, 1:] |= seen[:, :-1]; g[:, :-1] |= seen[:, 1:]
        g &= m
        if (g == seen).all(): break
        seen = g
    out = a.copy(); out[~seen] = 0
    return out


def cells(img, cols):
    out = np.zeros((ROWS, cols, 4), np.uint8)
    for r in range(ROWS):
        for c in range(cols):
            y, x = int(Y + r * PY), int(X + c * PX)
            b = img[y + 3:y + 7, x + 3:x + 7].reshape(-1, 4)
            b = b[b[:, 3] > 0]
            if len(b) >= 8: out[r, c, :3] = np.median(b[:, :3], 0); out[r, c, 3] = 255
    return Image.fromarray(out)


def smooth(img, box, h):
    p = img.copy(); p[..., :3] *= p[..., 3:] / 255.0
    im = Image.fromarray(p.astype(np.uint8)).crop(box)
    s = np.array(im.resize((round(im.width * h / im.height), h), Image.BOX)).astype(float)
    s[..., :3] = np.where(s[..., 3:] > 0, s[..., :3] * 255.0 / np.maximum(s[..., 3:], 1), 0)
    return Image.fromarray(s.clip(0, 255).astype(np.uint8))


body = swirl()
sq = Image.new("RGBA", (48, 48)); s46 = smooth(body, BODY, 46); sq.paste(s46, ((48 - s46.width) // 2, 1))
for name, im in (("energy", smooth(a, (452, 440, 839, 854), 60)), ("orb", cells(body, 32)), ("point", smooth(body, BODY, 61)), ("small", smooth(body, BODY, 28)), ("badge", sq)):
    im.save(f"{sys.argv[2]}/{name}.png"); print(name, im.size)
