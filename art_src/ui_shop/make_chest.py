#!/usr/bin/env python3
"""The two chests of the Shop taken apart for the opening (scenes/home/ChestShow.gd): the shut lid, the body, the lid half up and the lid open.
  <venv python> -I art_src/ui_shop/make_chest.py <pictures folder> <out png>     (numpy, Pillow; the pictures as the game shows them: assets/sprites/ui/big)
The owner's pictures are brought back to their own pixels (30 x 27 and 37 x 35), cut along the seam; only the insides are painted here, in the picture's colours.
Sheet: a row a chest (chest, chest_gold), six cells of 48 x 56: body, lid shut, lid half up, lid open, the light in the mouth, the fire round it. The body's foot stands on row 54, its middle on column 24."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CELL = (48, 56)
FOOT, MID = 54, 24
# `front`: the seam (first row of the body) at the left end and at the corner; `side`: its row at the right end; columns `left`, `corner`, `right`
KINDS = {
    "chest": {"grid": (30, 27), "left": 1, "corner": 20, "right": 28, "front": (13.0, 14.6), "side": 11.6, "flame": False,
              "rim": ((190, 176, 152), (132, 116, 110), (66, 64, 78), (24, 24, 34)), "cloth": ((112, 74, 48), (86, 54, 38), (60, 38, 32), (38, 26, 30))},
    "chest_gold": {"grid": (37, 35), "left": 3, "corner": 24, "right": 33, "front": (18.6, 21.4), "side": 17.4, "flame": True,
                   "rim": ((255, 214, 112), (224, 152, 56), (156, 74, 44), (52, 22, 42)), "cloth": ((158, 34, 72), (118, 28, 66), (82, 28, 66), (46, 20, 46))},
}


def native(im, grid):
    """One colour a pixel of the drawing: the median of the middle of its block."""
    a = np.asarray(im.convert("RGBA")).astype(float)
    h, w = a.shape[:2]
    out = np.zeros((grid[1], grid[0], 4), np.uint8)
    for y in range(grid[1]):
        for x in range(grid[0]):
            y0, y1, x0, x1 = (int(round(v)) for v in ((y + 0.3) * h / grid[1], (y + 0.7) * h / grid[1], (x + 0.3) * w / grid[0], (x + 0.7) * w / grid[0]))
            c = np.median(a[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)].reshape(-1, 4), axis=0)
            if c[3] > 127: out[y, x] = (*c[:3].round(), 255)
    return out


def flame_mask(g):
    """The violet fire round the gold chest: violet and light, and not enclosed by the body (the gems on it stay)."""
    r, gr, b, a = (g[..., i].astype(int) for i in range(4))
    v = (a > 0) & (b > 140) & (b > gr + 60) & (r < b + 40)
    keep = np.zeros_like(v)
    seen = [(y, x) for y in range(g.shape[0]) for x in range(g.shape[1]) if a[y, x] == 0 or y in (0, g.shape[0] - 1) or x in (0, g.shape[1] - 1)]
    done = set(seen)
    while seen:
        y, x = seen.pop()
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = (y + dy, x + dx)
            if 0 <= q[0] < g.shape[0] and 0 <= q[1] < g.shape[1] and q not in done and v[q]:
                keep[q] = True
                done.add(q); seen.append(q)
    edge = np.ones_like(v); edge[1:-1, 1:-1] = False
    return keep | (v & edge)


def mend(g, gone):
    """Where the fire lay over the body: the nearest pixel above in the same column, if there is body above and below."""
    for y, x in zip(*np.nonzero(gone)):
        up, down = np.nonzero(g[:y, x, 3])[0], np.nonzero(g[y + 1:, x, 3])[0]
        if len(up) and len(down) and x > 3: g[y, x] = g[up[-1], x]


def seam(k, x):
    if x <= k["corner"]: return k["front"][0] + (k["front"][1] - k["front"][0]) * (x - k["left"]) / (k["corner"] - k["left"])
    return k["front"][1] + (k["side"] - k["front"][1]) * (x - k["corner"]) / (k["right"] - k["corner"])


def inside(poly, x, y):
    s = [(b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) for a, b in zip(poly, poly[1:] + poly[:1])]
    return all(v >= -0.4 for v in s) or all(v <= 0.4 for v in s)


def cells(g, k):
    """body, lid shut, lid half up, lid open, the light in the mouth (white, tinted by the game)."""
    h, w = g.shape[:2]
    ox, oy = MID - w // 2, FOOT - h + 1
    out = [np.zeros((CELL[1], CELL[0], 4), np.uint8) for _ in range(5)]
    put = lambda o, x, y, c: o.__setitem__((y + oy, x + ox), (*c[:3], 255)) if 0 <= y + oy < CELL[1] and 0 <= x + ox < CELL[0] else None
    for y in range(h):
        for x in range(w):
            if g[y, x, 3]: put(out[0 if y >= seam(k, x) else 1], x, y, g[y, x])
    # the mouth: front left, corner, right, back
    A, C, R = (k["left"], k["front"][0]), (k["corner"], k["front"][1]), (k["right"], k["side"])
    B = (A[0] + R[0] - C[0], A[1] + R[1] - C[1])
    ring = [A, C, R, B]
    for y in range(h):
        for x in range(w):
            if not inside(ring, x, y) or y >= seam(k, x): continue
            deep = min(abs((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ring, ring[1:] + ring[:1]))
            if deep < 0.75: put(out[0], x, y, k["rim"][0 if x < k["corner"] else 1])
            else:
                put(out[0], x, y, k["cloth"][3])
                put(out[4], x, y, (255, 255, 255))
    # the lid stands on the back edge: its hollow side, a rim round a lined vault
    D = np.array([R[0] - B[0], R[1] - B[1]])
    for o, H in ((out[2], 0.52), (out[3], 1.0)):
        top = H * h * 0.56
        for y in range(-14, h):
            for x in range(w):
                u = (x + 0.5 - B[0] - (B[1] - y) * 0.02) / D[0]
                if not -0.06 <= u <= 1.06: continue
                v = B[1] + D[1] * u - y
                q = abs(2 * u - 1)
                arch = top * (1 - 0.34 * q ** 3.2)
                edge = min(v + 9, arch - v, (1.06 - q * 1.0) * D[0] * 0.5 + 0.0)
                if v < 0 or edge < 0: continue
                side = (1.06 - q) * D[0] * 0.5
                near = min(arch - v, side)
                if near < 1.0: c = k["rim"][3]
                elif near < 3.6:
                    lit = 0 if (arch - v < 2.0 and u < 0.62) or (u < 0.14 and near < 2.2) else 1
                    c = k["rim"][2 if near > 2.8 or u > 0.93 else lit]
                    if near <= 2.8 and int(u * 9) % 4 == 3 and arch - v < 2.4: c = k["rim"][2]   # rivets
                else:
                    t = (v / max(top, 1.0))
                    c = k["cloth"][min(3, int(t * 3.0) + (1 if int(u * D[0]) % 4 == 0 else 0) + (1 if near < 4.6 else 0))]
                put(o, x, y, c)
    return out


def laid(g):
    """The violet fire of the gold chest where it lies in a cell."""
    o = np.zeros((CELL[1], CELL[0], 4), np.uint8)
    h, w = g.shape[:2]
    o[FOOT - h + 1:FOOT + 1, MID - w // 2:MID - w // 2 + w] = g
    return o


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    W = Image.new("RGBA", (CELL[0] * 6, CELL[1] * 2))
    for i, (n, k) in enumerate(KINDS.items()):
        im = Image.open(src / f"{n}.png").convert("RGBA")
        g = native(im.crop(im.getbbox()), k["grid"])
        fire = np.zeros_like(g)
        if k["flame"]:
            gone = flame_mask(g)
            fire[gone] = g[gone]
            g[gone] = (0, 0, 0, 0)
            mend(g, gone)
        for j, c in enumerate(cells(g, k) + [laid(fire)]): W.paste(Image.fromarray(c), (j * CELL[0], i * CELL[1]))
    W.save(out, optimize=True)
    return 0


if __name__ == "__main__": sys.exit(main())
