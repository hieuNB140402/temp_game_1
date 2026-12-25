"""Cut Bloodmail into rig parts from the owner's sheet (192 x 192: six views, cells of 64 art px). The bottom left view is the one that fights (he faces left); the front view
gives what the glaive hides there (legs, tabard). What neither shows, the ends inside the joints, is continued by hand (UNDER). The red of the cracks is kept apart so that it
can burn: every part has a second picture with the cracks lit.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 64 x 64 canvas, _all.png (stacked again) and what is off"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = 64
# back to front. far = the arm and leg on the left of the picture (his right), near = the arm that holds the glaive
Z = ["far_upper", "far_fore", "pad_far", "thigh_far", "shin_far", "foot_far", "thigh_near", "shin_near", "foot_near", "tab", "hips", "torso", "head", "near_upper", "pad_near", "glaive", "near_fore", "near_hand", "far_hand"]
LINE = (13, 12, 22, 255)
GRIP = (43.0, 40.6)


def view(sheet: np.ndarray, cx: int, cy: int) -> np.ndarray: return sheet[cy * N:cy * N + N, cx * N:cx * N + N].copy()


# the glaive in the picture, row by row: x from, x to (both in). The hand hides it on rows 38 to 42 (GLAIVE_UNDER)
GLAIVE = {29: (59, 60), 30: (56, 60), 31: (55, 59), 32: (54, 59), 33: (52, 57), 34: (51, 56), 35: (48, 53), 36: (48, 52), 37: (46, 50), 38: (46, 49), 39: (46, 47), 41: (40, 41), 42: (39, 41), 43: (36, 40), 44: (35, 38), 45: (34, 37), 46: (30, 36),
          47: (29, 34), 48: (27, 35), 49: (25, 36), 50: (24, 37), 51: (23, 36), 52: (22, 31), 53: (21, 29), 54: (20, 26), 55: (19, 23), 56: (18, 22), 57: (17, 19), 58: (16, 19)}
RED, DEEP, INK, SOOT = (112, 40, 47, 255), (63, 21, 32, 255), (13, 12, 22, 255), (23, 22, 33, 255)


def label(x: int, y: int) -> str:
    if y in GLAIVE and GLAIVE[y][0] <= x <= GLAIVE[y][1]: return "glaive"
    if y <= 15: return "pad_far" if x <= 24 else "pad_near" if x >= 40 else "head"
    if y <= 26 and x <= (24 if y <= 17 else 25 if y <= 24 else 24): return "pad_far"
    if y <= 26 and x >= (37 if y <= 17 else 36): return "pad_near"
    if y <= 20: return "head"
    if x <= (26 if y <= 28 else 25 if y <= 31 else 23) and 27 <= y <= 31: return "far_upper"
    if x <= 23 and 32 <= y <= 37: return "far_fore"
    if x <= 23 and 38 <= y <= 42: return "far_hand"
    if y <= 30 and x >= (38 if y == 27 else 37 if y == 28 else 36): return "near_upper"
    if x >= 40 and 31 <= y <= 38: return "near_fore"
    if x >= 42 and 39 <= y <= 42: return "near_hand"
    if y <= 34: return "torso"
    if y >= 37 and (28 if y <= 41 else 28) <= x <= 32 and y <= 51: return "tab"
    if y <= 42 and not (x <= 27 and y >= 40): return "hips"
    if x <= 30: return "thigh_far" if y <= 49 else "shin_far" if y <= 55 else "foot_far"
    return "thigh_near" if y <= 49 else "shin_near" if y <= 56 else "foot_near"


# (part, polygon in cells, where nothing of its own is): the nearest cloth or metal of its own goes on there, under what lies in front of it
UNDER = [("far_upper", [(21, 21), (27, 21), (28, 28), (21, 28)]), ("far_upper", [(20, 30), (25, 30), (25, 34), (20, 34)]), ("far_fore", [(19, 36), (24, 36), (24, 40), (19, 40)]), 
         ("pad_far", [(22, 18), (28, 18), (28, 26), (22, 26)]), ("torso", [(27, 20), (37, 20), (38, 34), (25, 34)]), ("torso", [(35, 22), (40, 22), (40, 30), (35, 30)]), ("torso", [(25, 32), (37, 32), (37, 39), (25, 39)]), ("hips", [(25, 32), (37, 32), (39, 38), (39, 42), (25, 42)]),
         ("head", [(28, 18), (35, 18), (34, 24), (29, 24)]), ("near_upper", [(37, 20), (45, 20), (46, 29), (37, 29)]), ("near_upper", [(41, 29), (47, 29), (47, 34), (41, 34)]), ("near_fore", [(42, 37), (46, 37), (46, 41), (42, 41)]),
         ("thigh_far", [(24, 37), (31, 37), (31, 50), (24, 50)]), ("thigh_near", [(34, 37), (41, 37), (41, 50), (34, 50)]), ("thigh_far", [(24, 48), (29, 48), (29, 53), (24, 53)]), ("thigh_near", [(36, 48), (42, 48), (42, 53), (36, 53)]),
         ("shin_far", [(24, 50), (29, 50), (29, 58), (24, 58)]), ("shin_near", [(37, 55), (42, 55), (42, 59), (37, 59)]), ("tab", [(28, 34), (33, 34), (33, 47), (28, 47)])]


def mask(poly: list) -> np.ndarray:
    im = Image.new("1", (N * 10, N * 10)); ImageDraw.Draw(im).polygon([(x * 10, y * 10) for x, y in poly], fill=1)
    return np.asarray(im)[5::10, 5::10]


def redness(p) -> int: return int(p[0]) - max(int(p[1]), int(p[2]))


def cut(src: Path) -> tuple:
    sheet = np.asarray(Image.open(src / "sheet.png").convert("RGBA")); A = view(sheet, 0, 2); F = view(sheet, 1, 2); parts = {n: np.zeros((N, N, 4), np.uint8) for n in Z}
    for y, x in np.argwhere(A[..., 3] > 0): parts[label(x, y)][y, x] = A[y, x]
    for (x0, x1), y in (((29, 31), 42), ((29, 31), 43), ((29, 31), 44), ((29, 32), 45)):       # the barb of the head, in front of the tabard
        for x in range(x0, x1 + 1):
            if parts["tab"][y, x, 3] and redness(A[y, x]) < 22: parts["glaive"][y, x] = A[y, x]; parts["tab"][y, x] = 0
    # the shaft under the hand: one red line between two dark ones, as beside it
    g = parts["glaive"]
    for x in range(38, 50):
        c = 41.35 - (x - 41) * (41.35 - 37.2) / 7.5; y = int(round(c))
        for yy, col in ((y - 1, INK), (y, RED if x % 5 else DEEP), (y + 1, INK)):
            if g[yy, x, 3] == 0 and not (x >= 48 or x <= 38): g[yy, x] = col
    # legs and tabard behind the blade: the front view's, moved to where these legs stand
    def borrow(n, fx, fy, dx, dy, rows, flip=False):
        for y in rows:
            for x in range(*fx):
                sx = x - dx; sy = y - dy; p = F[sy, sx]
                if p[3] and parts[n][y, x, 3] == 0 and (A[y, x, 3] == 0 or Z.index(label(x, y)) > Z.index(n)): parts[n][y, x] = p
    borrow("tab", (28, 33), None, -1, 0, range(38, 50))
    borrow("thigh_far", (23, 29), None, 1, -1, range(41, 50)); borrow("shin_far", (23, 29), None, 1, -2, range(48, 56))
    borrow("thigh_near", (35, 41), None, 0, 0, range(42, 50))
    whole = A[..., 3] > 0
    for n, poly in UNDER:
        p = parts[n]; m = p[..., 3] > 0; own = np.array([q for q in np.argwhere(m) if (n == "tab" or redness(p[q[0], q[1]]) < 22) and p[q[0], q[1], :3].astype(int).sum() < 330]); front = np.zeros((N, N), bool)
        for q in Z[Z.index(n) + 1:]: front |= parts[q][..., 3] > 0
        if n in ("far_fore", "near_fore", "far_hand", "near_hand", "shin_far", "shin_near", "foot_far", "foot_near"): front |= whole
        for y, x in np.argwhere(mask(poly) & ~m & front):
            q = own[(np.abs(own - (y, x)) * (1.0, 1.5)).sum(1).argmin()]; p[y, x] = p[q[0], q[1]]
    t = parts["tab"]
    for x, y in ((28, 49), (28, 48), (32, 49), (32, 50), (28, 50), (30, 51), (31, 51)): t[y, x] = 0                     # the hem runs to a point
    return A, parts


COLD = ("tab", "thigh_far", "thigh_near", "far_upper", "near_upper", "foot_far", "foot_near", "far_hand", "near_hand")      # cloth, or nothing red


def lit(p: np.ndarray, k: int) -> np.ndarray:
    """The part with its cracks burning: k = 1 awake, 2 at full heat, 3 run dry. Only what is red already takes part."""
    o = p.copy(); ramp = {1: ((112, 40, 47), (200, 60, 62), (232, 104, 84)), 2: ((206, 40, 44), (255, 112, 72), (255, 214, 160)), 3: ((38, 24, 34), (56, 36, 46), (77, 58, 64))}[k]
    for y, x in np.argwhere(p[..., 3] > 0):
        r = redness(p[y, x])
        if r > 18 and p[y, x, 0] > 60: o[y, x, :3] = ramp[0 if r < 60 else 1 if r < 90 or k == 2 and r < 110 else 2]
    return o


def stack(parts: dict) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in Z: m = parts[n][..., 3] > 0; o[m] = parts[n][m]
    return o


if __name__ == "__main__":
    A, parts = cut(Path(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for n, p in parts.items(): Image.fromarray(p).save(out / f"{n}.png")
    s = stack(parts); Image.fromarray(s).save(out / "_all.png"); d = np.abs(s.astype(int) - A.astype(int)).max(-1) > 0; print(len(Z), "parts; cells off:", int(d.sum()), [tuple(int(v) for v in q[::-1]) for q in np.argwhere(d)][:40])
    S = 9; W = Image.new("RGBA", (7 * 64 * 5, 3 * 64 * 5), (96, 104, 120, 255)); dr = ImageDraw.Draw(W)
    for i, n in enumerate(Z + ["_all", "lit"]):
        im = Image.fromarray(s if n == "_all" else stack({k: v if k in COLD else lit(v, 2) for k, v in parts.items()}) if n == "lit" else parts[n]).resize((320, 320), 0); W.alpha_composite(im, (i % 7 * 320, i // 7 * 320)); dr.text((i % 7 * 320 + 4, i // 7 * 320 + 4), n, fill=(255, 255, 0, 255))
    W.save(out / "_sheet.png")
