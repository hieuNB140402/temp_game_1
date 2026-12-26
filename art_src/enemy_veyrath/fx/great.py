"""Torn-Wing Nightfall: his own wings grown to 2.6 times their size and the colour of the night (python -I great.py <rig dir> <out dir>).
Every picture of a wing is doubled (Scale2x, twice the pixels, so that one of them is the hero's 4.96 pt), then coloured by its light: the hide nearly black with a breath of violet, the worn
hem in wine, claws and horn as they are. VeyrathWings.gd draws them with the joints of the rig, so they beat as his own do.
The souls he has swallowed look out of the holes of the violet wings; their eyes are written as (255, 0, phase) and lit by the shader, which lets them blink.
  great_<part>.png   the violet picture on the left half, his own colours on the right half (the shader goes from one to the other)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HIDE = [(8, 6, 12), (14, 10, 19), (24, 17, 31), (36, 26, 45), (52, 38, 63), (72, 54, 85), (98, 78, 111)]
WORN = [(14, 8, 17), (27, 13, 25), (43, 19, 33), (61, 27, 41), (82, 38, 51), (106, 56, 66), (134, 84, 90)]
GRID = 4
VOID, RIM = (9, 6, 13), (76, 44, 96)
FACE = (".sssss.", "sSSSSSs", "sS.S.Ss", "s.eSe.s", "sSS.SSs", ".s.s.s.", ".s.s.s.", "..sss..")                                    # a skull in the dark, dim: only its eyes are bright
SOULS = {"wing_front_outer": [(31, 47, 6.5, 6.5, 1), (53, 38, 6, 6.5, 1), (41, 20, 5, 3.4, 0), (15, 51, 3.4, 5, 0)],               # x, y, half width, half height, a face or only eyes
         "wing_front_inner": [(36, 25, 5.6, 7, 1), (43, 56, 4.6, 4.4, 0), (35, 44, 3.6, 3.4, 0)], "wing_back": [(38, 25, 6, 6.5, 1), (32, 46, 3.2, 5, 0)]}


def twice(a):
    """Scale2x on RGBA."""
    h, w = a.shape[:2]; p = np.pad(a, ((1, 1), (1, 1), (0, 0))); c = p[1:-1, 1:-1]; up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
    eq = lambda x, y: (np.abs(x.astype(int) - y).sum(-1) < 26)
    out = np.zeros((h * 2, w * 2, 4), np.uint8); ok = ~eq(up, dn) & ~eq(lf, rt)
    for (dy, dx, v, s) in ((0, 0, up, lf), (0, 1, up, rt), (1, 0, dn, lf), (1, 1, dn, rt)): out[dy::2, dx::2] = np.where((ok & eq(v, s))[..., None], s, c)
    return out


def dye(a, far=False):
    """far: the wing behind him is a tone darker."""
    r, g, b = (a[..., i].astype(float) for i in range(3)); L = 0.35 * r + 0.45 * g + 0.2 * b; on = a[..., 3] > 0
    horn = (r - b > 34) & (g - b > 12) & (L > 62); worn = (r - g > 17) & (r - b > 12) & ~horn
    q = np.clip(np.interp(L, (12, 24, 32, 40, 50, 62, 78), range(7)) + (-0.3 if far else 0.5), 0, 6).astype(int); out = a.copy()
    out[..., :3] = np.where(worn[..., None], np.array(WORN, np.uint8)[np.maximum(q - 1, 0)], np.array(HIDE, np.uint8)[q]); out[horn] = a[horn]; out[~on] = 0
    return out


def haunt(a, part):
    """Tears the holes wider and puts the dead into them."""
    r = np.random.default_rng(941 + len(part)); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; solid = a[..., 3] > 0
    for n, (x, y, rx, ry, face) in enumerate(SOULS[part]):
        th = np.arctan2((Y - y) / ry, (X - x) / rx); d = np.hypot((X - x) / rx, (Y - y) / ry) * np.interp((th + np.pi) / (2 * np.pi) * 12, range(13), np.append(j := r.uniform(0.72, 1.45, 12), j[0]))
        near = solid | (np.hypot(X - x, Y - y) < 5); a[near & (d < 1 + 0.9 / min(rx, ry))] = (*RIM, 255); a[near & (d < 1)] = (*VOID, 255); ph = int(20 + 47 * n + 13 * len(part)) % 230 + 10
        if face:
            for i, row in enumerate(FACE):
                for j_, ch in enumerate(row):
                    if ch != ".": a[y - 4 + i, x - 3 + j_] = {"s": (78, 60, 66, 255), "S": (140, 120, 112, 255), "e": (255, 0, ph, 255)}[ch]
        else:
            for dx in (-1, 1): a[y, x + dx] = (255, 0, ph, 255)
    return a


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for n in ("wing_back", "wing_front_inner", "wing_front_outer"):
        a = np.array(Image.open(src / (n + ".png")).convert("RGBA"))[GRID // 2::GRID, GRID // 2::GRID]; a[a[..., 3] < 128] = 0; a[..., 3] = (a[..., 3] > 0) * 255
        b = twice(a); Image.fromarray(np.concatenate([haunt(dye(b, n == "wing_back"), n), b], 1)).save(out / ("great_%s.png" % n)); print(n, a.shape, "->", b.shape)
