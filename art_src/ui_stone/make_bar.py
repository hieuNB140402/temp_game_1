"""The progress bars' frame and molten fill, from the owner's picture (2026-12-23; source/bar_grid.png is it on its own pixel grid, 112 x 23).
   python -I make_bar.py <source dir> <stone_kit.png>
Writes the patches into the lower part of the stone kit's sheet (run it after make_stone.py) and prints their StoneSkin.PATCH rows.
The long rails, the trough and the blend from bronze to steel are redrawn in the picture's colours (its own are covered by the fire);
the corner plates and the middle studs are its own pixels, one inner row and column left out so the frame stays slim."""
import sys
import numpy as np
from PIL import Image
G = np.array(Image.open(sys.argv[1] + '/bar_grid.png').convert('RGBA'))
Y0 = 606
INK, SHADE = (23, 22, 22, 255), (20, 17, 19, 255)
FLOOR, LINE = (19, 21, 23, 255), (35, 39, 42, 255)
BRONZE = [(96, 69, 53), (102, 76, 57), (90, 67, 52), (130, 98, 75), (138, 106, 80), (122, 92, 70)]     # outer rail x3, inner rail x3
STEEL = [(71, 64, 68), (76, 68, 73), (66, 61, 65), (78, 79, 84), (84, 84, 88), (72, 72, 78)]


def rails(w, body, blend):
    """`body` rows of frame over a trough of 3 rows over the same frame; `blend` 0 bronze .. 1 steel per column."""
    rng = np.random.default_rng(5); n = len(body); h = 2 * n + 3; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        k = body[y] if y < n else (body[h - 1 - y] if y >= n + 3 else None)
        for x in range(w):
            if k is None: a[y, x] = LINE if y in (n, n + 2) else FLOOR
            elif k in ('i', 's'): a[y, x] = INK if k == 'i' else SHADE
            else:
                j = (0 if k == 'o' else 3) + (0 if (x // 5 + y) % 3 else 1 + (x // 5) % 2)
                c = np.array(BRONZE[j]) * (1 - blend[x]) + np.array(STEEL[j]) * blend[x]
                if (x + 3 * y) % 16 == 7: c = c * .62                       # the seams between the plates
                if y > n: c = c * .82
                a[y, x] = tuple(c.astype(int)) + (255,)
    return a


def frame():
    wl, wm = 16, 28; w = 8 + wl + wm + wl + 8; blend = np.concatenate([np.zeros(8 + wl), np.linspace(0, 1, wm), np.ones(wl + 8)])
    mid = rails(w, 'ioins', blend); h = mid.shape[0]; a = np.zeros((h + 4, w, 4), np.uint8); a[2:2 + h] = mid
    keep_r = [0, 1, 2, 3, 4, 6, 7]; keep_c = [0, 1, 2, 3, 5, 6, 7]                 # the picture's rows and columns of a corner
    top = G[keep_r]; low = G[[16, 17, 18, 19, 20, 21, 22]]
    H = a.shape[0]
    a[2:H - 2, 0] = 0; a[2:H - 2, -1] = 0
    for side in (0, 1):
        cols = keep_c if not side else [111 - c for c in keep_c]
        for i, c in enumerate(cols):
            x = i if not side else w - 1 - i
            a[:7, x] = top[:, c]; a[H - 7:, x] = low[:, c]
            a[7:H - 7, x] = G[11, c] if i < 6 else FLOOR
    cx = w // 2
    for i in range(6):                                                    # the studs
        x = cx - 3 + i
        for y in range(4):
            if G[y, 53 + i, 3] > 128: a[y, x] = G[y, 53 + i]
            if G[22 - y, 53 + i, 3] > 128: a[H - 1 - y, x] = G[22 - y, 53 + i]
    a[a[..., 3] < 128] = 0; a[a[..., 3] >= 128, 3] = 255
    return a, [(8, 8 + wl), (w - 8 - wl, w - 8)], [(8, 9)]


def thin():
    wl, wm = 16, 20; w = 4 + wl + wm + wl + 4; blend = np.concatenate([np.zeros(4 + wl), np.linspace(0, 1, wm), np.ones(wl + 4)])
    mid = rails(w, 'in', blend); h = mid.shape[0]; a = np.zeros((h + 2, w, 4), np.uint8); a[1:1 + h] = mid; H = h + 2
    a[:, 0] = 0; a[:, -1] = 0
    for x0, s, c in ((0, 1, BRONZE), (w - 1, -1, STEEL)):
        a[1:-1, x0 + s] = INK; a[2:-2, x0 + 2 * s] = c[3] + (255,)
        for y0, t in ((0, 1), (H - 1, -1)):                              # a small corner plate, one texel proud of the frame
            for i in range(4):
                for j in range(3):
                    if i < 3 or j < 1: a[y0 + t * j, x0 + s * i] = INK
            for i, j in ((1, 1), (2, 1), (1, 2)): a[y0 + t * j, x0 + s * i] = c[4] + (255,)
    return a, [(4, 4 + wl), (w - 4 - wl, w - 4)], [(4, 5)]


def molten():
    """The crust and the cracks of the fill, repeating along x: black patches (the cooled crust) under white ones (cracks, embers), each
    with an alpha. StoneBar tints the white with the bar's colour."""
    rng = np.random.default_rng(31); w, h = 96, 20; crust = np.zeros((h, w)); hot = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(15):                                                  # crust: flat, uneven patches
        cx, cy, rx, ry = rng.integers(0, w), rng.integers(2, h - 2), rng.integers(4, 11), rng.integers(1, 4)
        dx = np.abs((xx - cx + w // 2) % w - w // 2); m = (dx / rx) ** 2 + ((yy - cy) / ry) ** 2 + rng.random((h, w)) * .5 < 1
        crust[m] = np.maximum(crust[m], rng.choice([.22, .32, .42]))
    for _ in range(12):                                                  # cracks: two texels thick, stepping up and down
        x, y, s = rng.integers(0, w), rng.integers(1, h - 3), rng.choice([.55, .75, 1.])
        for k in range(rng.integers(3, 7)):
            n = rng.integers(1, 4)
            for q in range(n):
                hot[y, (x + q) % w] = max(hot[y, (x + q) % w], s); hot[y + 1, (x + q) % w] = max(hot[y + 1, (x + q) % w], s * .55)
            x += n; y = int(np.clip(y + rng.choice([-1, 1]), 1, h - 3))
    for _ in range(9):                                                   # embers
        x, y = rng.integers(0, w - 1), rng.integers(1, h - 2); hot[y:y + 2, x:x + 2] = np.maximum(hot[y:y + 2, x:x + 2], rng.choice([.6, .9]))
    def tile(a, v): t = np.full((h, w, 4), v, np.uint8); t[..., 3] = (a * 255).astype(np.uint8); return t
    return tile(crust, 0), tile(hot, 255)


fr, gx, gy = frame(); th, tx, ty = thin(); (cr, mo) = molten()
def flip(g, w): return [(w - b, w - a) for a, b in reversed(g)]
P = [('bar', fr, gx, gy, (3, 4, 3, 4)), ('bar_r', fr[:, ::-1], flip(gx, fr.shape[1]), gy, (3, 4, 3, 4)), ('thin', th, tx, ty, (2, 2, 2, 2)), ('thin_r', th[:, ::-1], flip(tx, th.shape[1]), ty, (2, 2, 2, 2))]
sheet = np.array(Image.open(sys.argv[2]).convert('RGBA'))[:Y0]; W = sheet.shape[1]
sheet = np.vstack([sheet, np.zeros((Y0 - sheet.shape[0], W, 4), np.uint8)]); low = np.zeros((90, W, 4), np.uint8); x = 0; y = 0; row = 0
for n, a, g, v, o in P + [('cracks', mo, None, None, None), ('crust', cr, None, None, None), ('white', np.full((4, 4, 4), 255, np.uint8), None, None, None)]:
    h, w = a.shape[:2]
    if x + w > W: x = 0; y += row + 2; row = 0
    low[y:y + h, x:x + w] = a; row = max(row, h)
    if g: print('\t"%s": [Rect2i(%d, %d, %d, %d), %s, %s, Vector4(%g, %g, %g, %g), 0],' % ((n, x, Y0 + y, w, h, [list(i) for i in g], [list(i) for i in v]) + o))
    else: print(n, x, Y0 + y, w, h)
    x += w + 2
Image.fromarray(np.vstack([sheet, low[:y + row]])).save(sys.argv[2], optimize=True); print('sheet', W, Y0 + y + row)
