"""Cut the Black Tide Caller into rig parts from the owner's two pictures (2048 px, an exact 64 x 64 grid of 32 px cells). They are the same drawing but for the front robe and
the free arm: source/legs.png has no robe (so it shows the trousers, the boots and the lining of the cape) and the arm hangs; source/robe.png has the robe and the arm is
held out. Each picture gives what the other hides; only what neither shows (the cape behind the body, the ends inside the joints) is continued by hand (UNDER, _cape).
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 64 x 64 canvas, _down.png and _out.png (the parts stacked again), and what is off
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = 64
# back to front. free_*: the arm that hangs (legs.png); cast_*: the arm held out (robe.png); one of the two sets shows at a time
Z = ["cape_l", "cape_r", "thigh_l", "thigh_r", "shin_l", "shin_r", "foot_l", "foot_r", "robe_r", "robe_l", "robe_m", "free_hand", "free_fore", "free_upper", "cast_hand", "cast_fore", "cast_upper", "hips",
     "torso", "staff", "orb", "arm_upper", "arm_fore", "arm_hand", "pad_l", "pad_r", "head"]
FREE = ("free_hand", "free_fore", "free_upper"); CAST = ("cast_hand", "cast_fore", "cast_upper")
KEEP = [(9, 10), (10, 10), (13, 13), (10, 19)]            # the pink of the corona is as light as the paper
ROBE_R = {38: 41, 39: 42, 40: 43, 41: 43, 42: 43, 43: 43, 44: 43, 45: 44, 46: 44, 47: 44, 48: 45, 49: 45, 50: 46, 51: 46, 52: 46, 53: 47, 54: 48, 55: 46, 56: 45, 57: 44}   # its right edge, row by row
SPECKS = [(38, 7), (12, 41), (38, 9), (31, 9)]          # paper that stuck to the outline
LINING = ((25, 16, 31), (32, 20, 36), (49, 24, 45)); LINE = (13, 9, 17)   # the cape's inside: deep, plain, fold


def grid(f: Path) -> np.ndarray:
    a = np.asarray(Image.open(f).convert("RGB")).astype(float).reshape(N, 32, N, 32, 3)[:, 8:24, :, 8:24].transpose(0, 2, 1, 3, 4).reshape(N, N, -1, 3)
    m = np.median(a, axis=2); bg = np.median(m[:3].reshape(-1, 3), axis=0); far = np.abs(m - bg).max(-1); lum = m.sum(-1) / 3; sat = m.max(-1) - m.min(-1)
    on = (far > 25) & ~((lum > 82) & (sat < 14) & (lum < 160)) & ~((lum > 95) & (lum < 160) & (sat < 26))
    for x, y in KEEP: on[y, x] = True
    for x, y in SPECKS: on[y, x] = False
    on[57:, 57:] = False                                    # the mark of the image tool
    return np.dstack([m, on * 255.0]).round().astype(np.uint8)


def palette(pics: list, tol: float = 11.0) -> list:
    """Cells that were one colour before the picture was compressed get one colour again."""
    al = np.concatenate([p[p[..., 3] > 0][:, :3] for p in pics]).astype(float); u, c = np.unique(al, axis=0, return_counts=True); near = np.array([c[np.abs(u - q).max(1) <= tol / 2].sum() for q in u]); pal: list = []
    for i in np.argsort(-near):
        if not pal or np.sqrt(((np.array(pal) - u[i]) ** 2).sum(1)).min() > tol: pal.append(u[i])
    pal = np.array(pal); out = []
    for p in pics:
        q = p.copy(); m = p[..., 3] > 0; q[m, :3] = pal[((p[m][:, None, :3].astype(float) - pal[None]) ** 2).sum(2).argmin(1)].round(); q[~m] = 0; out.append(q)
    return out + [pal]


def wine(p) -> bool: r, g, b = (int(v) for v in p[:3]); return r - g > 9 and b - g > 6 and r + g + b < 260 and r > 24


def upper(x: int, y: int) -> str:
    """What both pictures share, above the belt and left of the free arm."""
    if y <= 18 and x <= 17: return "orb"
    if y == 19 and x in (5, 6, 7, 9, 10, 13, 14, 15) or (x, y) == (5, 20): return "orb"
    if 27 <= y <= 33 and 9 <= x <= 15 and not (y == 27 and x <= 11): return "arm_hand"
    if x <= 18 and (y >= 34 or y <= 27 and x <= 13): return "staff"
    if 27 <= y <= 32 and 16 <= x <= 20 and not (y == 27 and x > 20): return "arm_fore"
    if y <= 21 and 27 <= x <= 43 or 22 <= y <= 23 and 29 <= x <= 38 or y == 24 and 32 <= x <= 36: return "head"
    if x <= 28 and y <= 25 or y == 26 and 21 <= x <= 26 or y == 27 and 22 <= x <= 25: return "pad_l"
    if 26 <= y <= 32 and 20 <= x <= 27 and not (y == 32 and x >= 25) and not (y == 31 and x >= 26): return "arm_upper"
    if x >= 40 and y <= 25: return "pad_r"
    return ""


def own_robe(x: int, y: int, p) -> str:
    n = upper(x, y)
    if n: return n
    if y >= 26 and x >= 55 and y <= 34: return "cast_hand"
    if 49 <= x <= 54 and 27 <= y <= 32 or (x, y) == (49, 26): return "cast_fore"
    if x >= 41 and 26 <= y <= 32 and not (wine(p) and y >= 31) and x <= 48: return "cast_upper"
    if y >= 58 and x >= 19: return "boot"
    if 26 <= x and 39 <= y and x <= ROBE_R.get(y, 0) or x == 25 and 50 <= y <= 55:
        if hip(x, y): return "hips"
        return "robe_l" if x <= 29 + (y >= 52) else "robe_m" if x <= 36 else "robe_r"
    return "hips" if 28 <= x <= 41 and 35 <= y <= 38 else "torso" if 28 <= x <= 40 and y <= 34 else "cape_l" if x < 34 else "cape_r"


def hip(x: int, y: int) -> bool:
    """The two plates that hang from the belt."""
    return 39 <= y <= 43 and (x <= 29 and x >= 27 - (y >= 43) and x <= 30 - max(0, y - 40) or x >= {39: 37, 40: 37, 41: 38, 42: 38, 43: 40}[y] and x <= 43) or y == 44 and 41 <= x <= 43


def own_legs(x: int, y: int, p) -> str:
    n = upper(x, y)
    if n: return n
    if 43 <= x <= 49 and 26 <= y <= 31: return "free_upper"
    if 44 <= x <= 50 and 32 <= y <= 38 and not (y == 38 and x == 50) and not (x == 50 and y > 34) and not (y >= 35 and wine(p)): return "free_fore"
    if 45 <= x <= 49 and 39 <= y <= 44 and not wine(p): return "free_hand"
    if 28 <= x <= 41 and 35 <= y <= 38 or hip(x, y): return "hips"
    if 28 <= x <= 40 and y <= 34: return "torso"
    if y >= 39 and 26 <= x <= 44 and not wine(p):
        if 54 <= y <= (57 if x <= 32 else 58) and (x <= 32 or 40 <= x) and not (y <= 54 and x == 33): return "shin_l" if x <= 32 else "shin_r"
        if y <= 53 and (29 if y <= 42 else 28 if y == 43 else 27 if y <= 46 else 26) <= x <= (33 if y < 52 else 32): return "thigh_l"
        if y <= 53 and (34 if y <= 46 else 36 if y <= 49 else 37 if y <= 51 else 38) <= x <= (40 if y <= 43 else 43): return "thigh_r"
    if y >= 58 and 24 <= x <= 32 or y >= 59 and 40 <= x <= 45: return "foot_l" if x <= 32 else "foot_r"
    if y >= 55 and x >= 24: return ("shin_l" if x <= 32 else "shin_r") if x <= 32 or x >= 40 else "cape_r"
    return "cape_l" if x < 34 else "cape_r"


# (part, polygon in cells): continued there with the nearest cloth or metal of its own, only where something in front of it lies
UNDER = [("staff", [(10, 27), (13, 27), (15, 34), (12, 34)]), ("arm_hand", [(14, 28), (18, 28), (18, 32), (14, 32)]), ("arm_fore", [(18, 28), (24, 28), (24, 32), (18, 32)]), ("arm_upper", [(22, 23), (29, 23), (31, 26), (31, 31), (23, 31)]),
         ("torso", [(27, 21), (31, 18), (35, 16), (42, 16), (43, 21), (43, 30), (42, 36), (28, 36), (26, 30)]), ("torso", [(29, 34), (40, 34), (40, 38), (29, 38)]), ("hips", [(28, 34), (41, 34), (41, 40), (28, 40)]),
         ("head", [(30, 22), (39, 22), (37, 26), (32, 26)]), ("free_upper", [(42, 22), (48, 22), (49, 28), (43, 28)]), ("free_upper", [(44, 30), (49, 30), (49, 35), (45, 35)]), ("free_fore", [(45, 29), (49, 29), (50, 33), (45, 33)]),
         ("free_hand", [(45, 36), (49, 36), (49, 41), (45, 41)]), ("cast_upper", [(38, 23), (48, 23), (49, 28), (40, 32), (38, 30)]), ("cast_upper", [(47, 28), (52, 28), (52, 32), (47, 32)]), ("cast_fore", [(46, 28), (51, 28), (51, 32), (46, 32)]),
         ("cast_hand", [(52, 28), (56, 28), (56, 32), (52, 32)]), ("robe_l", [(27, 36), (33, 36), (33, 56), (27, 56)]), ("robe_m", [(29, 36), (38, 36), (39, 56), (29, 56)]), ("robe_r", [(35, 36), (42, 36), (43, 45), (43, 56), (35, 56)]),
         ("thigh_l", [(28, 37), (35, 37), (35, 45), (28, 45)]), ("thigh_r", [(33, 37), (41, 37), (41, 45), (34, 45)]), ("thigh_l", [(28, 51), (33, 51), (33, 56), (28, 56)]), ("thigh_r", [(40, 51), (45, 51), (45, 56), (40, 56)]),
         ("foot_l", [(28, 56), (33, 56), (33, 58), (28, 58)]), ("foot_r", [(40, 57), (45, 57), (45, 59), (40, 59)]),
         ("shin_l", [(28, 48), (33, 48), (33, 56), (28, 56)]), ("shin_r", [(40, 48), (45, 48), (45, 56), (40, 56)]), ("pad_l", [(24, 21), (30, 21), (30, 26), (25, 26)]), ("pad_r", [(38, 21), (44, 21), (44, 26), (39, 26)])]


# the staff arm's joints: a round end inside the next part, so that no background shows when it bends (row: first cell, tones; "#" outline, "d" leather)
CAPS = {"arm_upper": {27: (22, "d"), 28: (19, "##"), 29: (18, "#dd"), 30: (18, "#dd"), 31: (18, "#dd"), 32: (19, "##")},     # the elbow, and the cell the shoulder plate leaves bare
        "arm_fore": {28: (14, "##"), 29: (13, "#dd"), 30: (13, "#dd"), 31: (13, "#dd"), 32: (15, "#")}}                     # the wrist, up into the fist
CAP_TONES = {"#": (13, 10, 20), "d": (29, 21, 37)}


def mask(poly: list) -> np.ndarray:
    im = Image.new("1", (N * 10, N * 10)); ImageDraw.Draw(im).polygon([(x * 10, y * 10) for x, y in poly], fill=1)
    return np.asarray(im)[5::10, 5::10]


def _cape(p: np.ndarray, body: np.ndarray, left: bool) -> None:
    """The lining behind the body, up to the shoulders and in to the middle of the back: deep in the shadow of the torso, long folds that widen to the hem."""
    poly = [(29, 22), (37, 22), (38, 54), (26, 54), (25, 34)] if left else [(32, 22), (43, 22), (46, 30), (49, 40), (50, 54), (32, 54)]
    folds = ((27, 45), (30, 41), (33, 47), (36, 43)) if left else ((34, 46), (37, 42), (41, 45), (44, 38), (47, 44))
    for y, x in np.argwhere(mask(poly) & (p[..., 3] == 0) & body):
        lean = (y - 38) * (-0.12 if left else 0.12); c = LINING[0] if y < 34 else LINING[1]
        for fx, top in folds:
            if y >= top + (x % 2) and 0 <= x - fx - lean < 1 + (y > top + 5): c = LINING[2]
        p[y, x] = (*(LINE if y == 53 else c), 255)


def cut(src: Path) -> tuple:
    A, B, pal = palette([grid(src / "legs.png"), grid(src / "robe.png")]); la, lb = np.full((N, N), "", object), np.full((N, N), "", object)
    for y, x in np.argwhere(A[..., 3] > 0): la[y, x] = own_legs(x, y, A[y, x])
    for y, x in np.argwhere(B[..., 3] > 0): lb[y, x] = own_robe(x, y, B[y, x])
    parts = {n: np.zeros((N, N, 4), np.uint8) for n in Z}
    for n in Z:
        a_first = n in FREE or n.startswith(("thigh", "shin", "foot", "cape")) or n == "hips"
        for lab, pic in ((la, A), (lb, B)) if a_first else ((lb, B), (la, A)):
            m = (lab == n) & (parts[n][..., 3] == 0); parts[n][m] = pic[m]
            if not n.startswith("cape"): break
    on = (A[..., 3] > 0) & (B[..., 3] > 0)
    for n in ("cape_l", "cape_r"): _cape(parts[n], on, n == "cape_l")
    for n, poly in UNDER:
        p = parts[n]; m = p[..., 3] > 0; lum = p[..., :3].astype(int).sum(2); gold = p[..., 0].astype(int) > p[..., 2].astype(int) + 14; own = np.argwhere(m & (lum < 300) & (lum > 62) & ~gold); own = own if len(own) else np.argwhere(m); own = np.array([q for q in own if not wine(p[q[0], q[1]])] or own) if n.startswith(('thigh', 'shin', 'foot')) else own; wx = 3.0 if n.startswith(('robe', 'thigh', 'shin')) else 1.4; zi = Z.index(n)
        front = np.zeros((N, N), bool)
        for q in Z[zi + 1:]:
            if n in FREE + CAST and q in FREE + CAST and (q in FREE) != (n in FREE): continue
            front |= parts[q][..., 3] > 0
        if n.startswith(("thigh", "shin")): front |= on
        if n.startswith("foot"): front |= A[..., 3] > 0
        for y, x in np.argwhere(mask(poly) & ~m & front):
            q = own[(np.abs(own - (y, x)) * (1.0, wx)).sum(1).argmin()]; p[y, x] = p[q[0], q[1]]
    for n, rows in CAPS.items():
        for y, (x0, tones) in rows.items():
            for x, c in enumerate(tones, x0):
                if parts[n][y, x, 3] == 0: parts[n][y, x] = (*CAP_TONES[c], 255)
    return A, B, parts, pal


def stack(parts: dict, hide: tuple) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in Z:
        if n in hide: continue
        m = parts[n][..., 3] > 0; o[m] = parts[n][m]
    return o


if __name__ == "__main__":
    A, B, parts, pal = cut(Path(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); print(len(Z), "parts;", len(pal), "colours")
    for n, p in parts.items(): Image.fromarray(p).save(out / f"{n}.png")
    robe = ("robe_l", "robe_m", "robe_r")
    for t, pic, hide in (("legs", A, CAST + robe), ("robe", B, FREE), ("down", None, CAST)):
        s = stack(parts, hide); Image.fromarray(s).save(out / f"_{t}.png")
        if pic is not None:
            d = np.abs(s.astype(int) - pic.astype(int)).max(-1) > 30; print(t, "cells off when stacked:", int(d.sum()), [tuple(int(v) for v in q[::-1]) for q in np.argwhere(d)][:60])
