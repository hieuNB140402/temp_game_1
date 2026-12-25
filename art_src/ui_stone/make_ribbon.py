"""The title ribbon with its split ends tucked in behind the fold ("ribbon_s"), for titles that share their line with a button: python3 -I art_src/ui_stone/make_ribbon.py assets/sprites/ui/stone_kit.png
Run it after make_stone.py and make_bar.py; it adds the patch at the foot of the sheet (nothing else moves) and prints its line for StoneSkin.PATCH."""
import sys
import numpy as np
from PIL import Image
X, Y, W, H = 0, 148, 256, 57          # the owner's ribbon in the sheet
TUCK = 11                             # art pixels each end goes in
TOP = 650                             # where the patch goes: under the bars and their fill (the sheet of make_bar.py is 648 high)
a = np.array(Image.open(sys.argv[1]).convert('RGBA'))[:TOP]
r = a[Y:Y + H, X:X + W]


def over(dst, src, x):
    for i in range(src.shape[1]):
        m = src[:, i, 3] > 0
        if 0 <= x + i < dst.shape[1]: dst[m, x + i] = src[m, i]


half = np.zeros((H, W // 2 - TUCK, 4), np.uint8)
over(half, r[:, :31], 0)                                         # the split end, slid in
fold = r[:, 23:W // 2].copy(); fold[:42, :8] = 0                 # the fold under the board and the board itself stay where they are
over(half, fold, 23 - TUCK)
mirror = np.zeros((H, W // 2 - TUCK, 4), np.uint8)
over(mirror, r[:, ::-1][:, :31], 0); fold = r[:, ::-1][:, 23:W // 2].copy(); fold[:42, :8] = 0; over(mirror, fold, 23 - TUCK)
out = np.concatenate([half, mirror[:, ::-1]], 1); w = out.shape[1]
sheet = np.zeros((TOP + H, a.shape[1], 4), np.uint8); sheet[:len(a)] = a; sheet[TOP:, :w] = out
Image.fromarray(sheet).save(sys.argv[1])
g = 64 - TUCK, 84 - TUCK, 171 - TUCK, 191 - TUCK
print(f'\t"ribbon_s": [Rect2i(0, {TOP}, {w}, {H}), [[{g[0]}, {g[1]}], [{g[2]}, {g[3]}]], [[26, 27]], Vector4({31 - TUCK}, 11, {31 - TUCK}, 15), 0],')
