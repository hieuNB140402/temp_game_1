"""What her arms hide in the guard, taken from the owner's pictures with the sword raised (source/raised_*.png), brought onto the guard's cells."""
from pathlib import Path

import numpy as np
from PIL import Image

# cell size in px, the row and column of the picture that lie on the guard's (0, 0), and how far the waist leans: columns to add at the belt
VIEW = {False: (17.5, -3, 19, 2), True: (25.6, 1, 0, 0)}


def view(folder, dark, palette):
    """The raised picture as an 80 x 80 cell grid in the guard's place, in the guard's own shades."""
    p, r0, c0, lean = VIEW[dark]; a = np.asarray(Image.open(Path(folder) / ("raised_%s.png" % ("corrupted" if dark else "mortal"))).convert("RGBA")).astype(int)
    foot = np.nonzero((a[:, :1700, 3] > 128).sum(1) > 30)[0].max() + 1; y0 = 0.0 if dark else foot - 78 * p
    o = np.zeros((80, 80, 4), np.uint8)
    for r in range(80):
        k = max(0, min(lean, round((r - 24) / 7))) if lean else 0
        for c in range(80):
            y, x = y0 + (r + r0) * p, (c + c0 + k) * p
            q = a[max(0, int(y + p * .25)):max(0, int(y + p * .75)), max(0, int(x + p * .25)):max(0, int(x + p * .75))].reshape(-1, 4)
            if not len(q) or (q[:, 3] > 128).mean() < 0.5: continue
            m = np.median(q[q[:, 3] > 128][:, :3], 0); o[r, c] = (*palette[((palette - m) ** 2).sum(1).argmin()], 255)
    return o


# the waist, cell by cell: guard row: first and last column (the outline); it flares into the hip plates
WAIST = {29: (35, 45), 30: (35, 45), 31: (35, 44), 32: (35, 44), 33: (34, 44), 34: (33, 44), 35: (32, 45), 36: (32, 45), 37: (32, 45)}


def _view(guard, folder, dark):
    v = view(folder, dark, np.unique(guard[guard[..., 3] > 0][:, :3].astype(int), axis=0))
    if dark: v = np.concatenate([v[:35], v[34:-1]])   # the corrupted waist is one row shorter in that picture
    return v


def waist(picture, guard, folder, dark, line, rows):
    """The belly painted into the torso; guard = the whole guard, whose shades it takes."""
    v = _view(guard, folder, dark); out = picture.copy()
    for r in range(rows[0], rows[1] + 1):
        a, b = WAIST[r]; out[r] = 0
        for c in range(a, b + 1): out[r, c] = (*line, 255) if c in (a, b) and r < 35 else v[r, c] if v[r, c, 3] else v[r, 37 if c < 40 else 42]
    return out


def hips(picture, guard, folder, dark, rows):
    """The hip plates on both sides of the belt, behind the parts the guard shows: they close the hips when she turns or leans."""
    v = _view(guard, folder, dark); out = picture.copy()
    for r in range(rows[0], rows[1] + 1):
        for c in range(30, 48):
            if v[r, c, 3] and not out[r, c, 3]: out[r, c] = v[r, c]
    return out


# the body under the raised arms, row by row: chest into the armpits, the waist drawn in, then out into the hips, on under the hip plates
BODY = {20: (37, 43), 21: (36, 45), 22: (36, 45), 23: (36, 45), 24: (36, 45), 25: (36, 45), 26: (36, 45), 27: (36, 46), 28: (35, 46), 29: (35, 45), 30: (35, 44), 31: (35, 43), 32: (35, 43), 33: (35, 43), 34: (34, 43),
        35: (33, 44), 36: (32, 45), 37: (31, 46), 38: (31, 46), 39: (31, 46)}


def body(guard, folder, dark, line):
    """Chest and waist as they are with both arms up: the owner's cells, a line down both sides from the armpits on."""
    v = _view(guard, folder, dark); out = np.zeros_like(guard)
    for r, (a, b) in BODY.items():
        for c in range(a, b + 1):
            q = v[r, c]
            if not q[3] or (r >= 34 and (c < 36 or c > 42)): q = v[r, 37 if c < 40 else 41]
            out[r, c] = (*line, 255) if (c in (a, b) and r > 25) or not q[3] else q
    return out
