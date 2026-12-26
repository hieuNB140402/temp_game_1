"""Her head and hair made smaller than the owner's picture draws them (he found the head too large for the body): whole rows and columns of cells are taken out,
so every cell that stays is his. What is left closes up toward the neck. Every part of the group and its joint go through the same map, so they still meet."""
import os

import numpy as np

from cells64 import OX, OY

GROUP = ("head", "hair_back", "hair_tips", "hair_a", "hair_b", "hair_c", "hair_d")
SIZES = {"15": ((), ()), "13": ((8, 16), (23, 28)), "12": ((6, 9, 16), (21, 23, 28))}   # rows, columns taken out (picture cells)
ROWS, COLS = SIZES[os.environ.get("VAL_HEAD", "13")]


def at(x, y):
    """Where a point of the picture lies now."""
    return x + sum(1 for c in COLS if x < c + 0.5), y + sum(1 for r in ROWS if y < r + 0.5)


def shrink(g, crown=False, line=(26, 18, 27)):
    out = np.zeros_like(g)
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            px, py = x - OX, y - OY
            if g[y, x, 3] and px not in COLS and py not in ROWS:
                nx, ny = at(px, py); out[ny + OY, nx + OX] = g[y, x]
    if crown and ROWS:   # her outline over the crown, where a column of it was taken out
        for y in range(OY, 11 + OY):
            row = np.nonzero(out[y, :, 3])[0]
            if len(row): out[y, [row[0], row[-1]], :3] = line
    return out


def member(name): return name in GROUP or name.startswith("head_")
