"""Cuts the owner's stone pieces (source/ui_N.png) into the patches the game stretches, on one sheet.
   python -I make_stone.py <source dir> <out png>
Each patch is drawn at one art pixel per texel. A patch with a face has a second layer right of it: the face alone in grey, neutral
at 0.62, which StoneSkin multiplies with the role or rank colour. The table printed at the end goes into scenes/ui/StoneSkin.gd."""
import sys
import numpy as np
from PIL import Image
S = {n: np.array(Image.open('%s/ui_%d.png' % (sys.argv[1], n)).convert('RGBA')) for n in (1, 2, 3, 4, 7, 8)}
INK = (14, 12, 14, 255)

def octo(h, w, box, cut):
    y, x = np.mgrid[0:h, 0:w]; x0, y0, x1, y1 = box
    a, b, c, d = x - x0, x1 - 1 - x, y - y0, y1 - 1 - y
    return (np.minimum(a, b) >= 0) & (np.minimum(c, d) >= 0) & (np.minimum(a, b) + np.minimum(c, d) >= cut)

def rim(mask):
    """The line just inside a face, two texels: the colour of a rank or of a picked card. It follows the corner plates."""
    def shrink(m): return m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    i1 = shrink(mask); i2 = shrink(i1); out = np.zeros(mask.shape + (4,), np.uint8)
    out[mask & ~i1] = (255, 255, 255, 255); out[i1 & ~i2] = (150, 150, 150, 255); return out

def face(art, mask):
    lum = art[..., :3] @ np.array([.299, .587, .114]); base = np.median(lum[mask]); f = lum / max(base, 1)
    g = np.where(f <= 1, .62 * f, .62 + (f - 1) * .22).clip(.12, 1) * 255
    out = np.zeros_like(art); out[..., 0] = out[..., 1] = out[..., 2] = g.astype(np.uint8); out[..., 3] = mask * 255
    return out

def button():
    a = S[4][:, 8:120].copy()                       # without the side diamonds
    for x in range(0, 5):                           # where they sat on the frame: the row above them
        a[13:29, x] = a[12, x] if x < 4 else a[13, x]; a[13:29, 111 - x] = a[12, 111 - x] if x < 4 else a[13, 111 - x]
    m = octo(41, 112, (9, 9, 102, 30), 6)
    return a, m

def small():
    a = S[4][6:36, 14:114].copy(); h, w = a.shape[:2]
    keep = octo(h, w, (0, 0, w, h), 7); a[~keep] = 0
    edge = keep & ~octo(h, w, (1, 1, w - 1, h - 1), 7); a[edge] = INK
    return a, octo(h, w, (3, 3, w - 3, h - 6), 5)

def slot():
    s = S[7]; a = s.copy()
    for i in range(52, 76): a[i, :] = s[33 + (i - 52) % 19]          # no crosses: the clean rows and columns again
    b = a.copy()
    for i in range(52, 76): b[:, i] = a[:, 33 + (i - 52) % 19]
    a = b; h, w = a.shape[:2]; fac = s[30:98, 30:99]
    m = octo(h, w, (17, 17, w - 18, h - 17), 0)
    for cy in (0, 1):                                                 # the corner plates stay on top
        for cx in (0, 1):
            y0, x0 = (4, 4) if not cy else (h - 24, 4); x0 = x0 if not cx else w - 24
            m[y0:y0 + 20, x0:x0 + 20] = False
    yy, xx = np.nonzero(m); a[yy, xx] = np.array([38, 39, 42, 255])
    ty = 12 + (yy * 7 + xx * 3) % 5; a[yy, xx] = np.array([39, 40, 43, 255])
    for (cy, cx, sy, sx) in ((52, 53, 40, 40), (56, 60, 62, 62)): a[cy:cy + 14, cx:cx + 14] = fac[sy - 8:sy + 6, sx - 8:sx + 6]   # a few cracks, only in the middle that never repeats
    a = a[4:h - 5, 4:w - 4]; m = m[4:h - 5, 4:w - 4]
    ring = m & ~np.roll(m, 1, 0) | m & ~np.roll(m, 1, 1) | m & ~np.roll(m, -1, 0) | m & ~np.roll(m, -1, 1)
    a[ring] = INK
    return a, m & ~ring

def card(dark):
    s = S[3]; W = H = 100; a = np.zeros((H, W, 4), np.uint8); a[..., :] = (36, 40, 43, 255)
    inner = S[1][30:116, 34:222]
    a[8:H - 8, 8:W - 8] = inner[:H - 16, 40:40 + W - 16]
    for x in range(W): sx = 14 + (x - 14) % 86 if 14 <= x < W - 14 else (x if x < 14 else 128 - (W - x)); a[:7, x] = s[:7, sx]; a[H - 7:, x] = s[26:33, sx]
    side = s[14:18]
    for y in range(12, H - 12): a[y, :8] = side[(y - 12) % 4, :8]; a[y, W - 8:] = side[(y - 12) % 4, 120:]
    a[:12, :8] = s[:12, :8]; a[:12, W - 8:] = s[:12, 120:]; a[H - 12:, :8] = s[21:33, :8]; a[H - 12:, W - 8:] = s[21:33, 120:]
    m = np.zeros((H, W), bool); m[7:H - 7, 8:W - 8] = True
    ring = m.copy(); ring[8:H - 8, 9:W - 9] = False; a[ring] = INK
    lit = np.zeros_like(m); lit[8, 9:W - 9] = True; a[lit] = (74, 76, 78, 255)
    return a, m & ~ring

def bar():
    a = S[8][3:23].copy(); h, w = a.shape[:2]                          # the tips of the ornaments go: it has to sit close to its neighbours
    a[5:14, 17:112] = (23, 20, 27, 255); a[5, 17:112] = (10, 9, 12, 255)
    return a, None

def hollow():
    a, m = card(0); a = a.copy(); a[m] = 0; return a, m

P = [  # name, art + mask, growing columns, growing rows, what lies outside the control's rect (left, top, right, bottom)
    ('panel', (S[1], None), [(66, 190)], [(62, 83)], (0, 0, 0, 0)),
    ('ribbon', (S[2], None), [(64, 84), (171, 191)], [(26, 27)], (31, 11, 31, 15)),
    ('button', button(), [(22, 90)], [(17, 18), (22, 23)], (0, 0, 0, 0)),
    ('small', small(), [(16, 84)], [(12, 13)], (0, 0, 0, 0)),
    ('slot', slot(), [(29, 48), (72, 91)], [(29, 48), (71, 90)], (0, 0, 0, 0)),
    ('card', card(0), [(16, 84)], [(16, 84)], (0, 0, 0, 0)),
    ('frame', hollow(), [(16, 84)], [(16, 84)], (0, 0, 0, 0)),
    ('bar', bar(), [(20, 32), (41, 54), (75, 88), (97, 108)], [(9, 10)], (14, 2, 14, 2)),
]
W = 380; y = 0; x = 0; row = 0; place = {}
for n, (a, m), *_ in P:
    w = a.shape[1] * (3 if m is not None else 1) + (4 if m is not None else 0)
    if x + w > W: x = 0; y += row + 2; row = 0
    place[n] = (x, y); x += w + 2; row = max(row, a.shape[0])
H = y + row; out = np.zeros((H, W, 4), np.uint8)
for n, (a, m), gx, gy, o in P:
    x, y = place[n]; h, w = a.shape[:2]; a = a.copy(); a[a[..., 3] == 0] = 0; out[y:y + h, x:x + w] = a
    if m is not None: out[y:y + h, x + w + 2:x + 2 * w + 2] = face(a, m); out[y:y + h, x + 2 * w + 4:x + 3 * w + 4] = rim(m)
    print('\t"%s": [Rect2i(%d, %d, %d, %d), %s, %s, Vector4(%d, %d, %d, %d), %d],' % ((n, x, y, w, h, [list(g) for g in gx], [list(g) for g in gy]) + o + (w + 2 if m is not None else 0,)))
Image.fromarray(out).save(sys.argv[2]); print('sheet', W, H)
