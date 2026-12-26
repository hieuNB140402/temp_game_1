"""Cut the Gravelayer into rig parts from the owner's picture brought back to its real pixels (native.py: 85 x 85 cells, he is 75 x 72). far = the arm and leg on the left of the
picture, near = those on the right. Colours are gathered to a small set so that every part is clean pixels. What the picture hides at the joints goes on in his own dark stone (UNDER).
Usage: python -I cut_parts.py <native.png> <out dir>   -> _all.png, _sheet.png and what is off"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = 85
Z = ["upper_far", "fore_far", "fist_far", "pad_far", "thigh_far", "shin_far", "foot_far", "thigh_near", "shin_near", "foot_near", "hips", "torso", "head", "upper_near", "fore_near", "fist_near", "pad_near"]
HALO = [(30, 17), (31, 48), (55, 47), (36, 73), (24, 58), (24, 59), (24, 60), (26, 57), (65, 20), (66, 20), (77, 64)]      # the soft grey ring round the picture
RUNE = ("pad_far", "fore_far", "torso", "head", "pad_near", "fore_near")


def label(x: int, y: int) -> str:
    if y <= 30 and 30 <= x <= 44 and not (y >= 20 and x == 30): return "head"
    if y <= 34 and (x <= 24 or (y <= 19 and x <= 29)): return "pad_far"
    if y <= 33 and x >= 54: return "pad_near"
    if x <= 25 and 35 <= y <= 53:
        if y <= 37 or (y <= 40 and x >= 16) or (y <= 43 and x >= 18): return "upper_far"
        return "fore_far" if y <= 52 else "fist_far"
    if x <= 20 and y <= 68: return "fist_far"
    if x >= 59 and y <= 55 and (y <= 37 or (y <= 42 and x <= 67) or (y <= 39 and x <= 72)): return "upper_near"
    if x >= 61 and y <= 53 or (x >= 73 and y <= 55): return "fore_near"
    if x >= 61 and y <= 68 and not (y >= 65 and x <= 62): return "fist_near"
    if y <= 43 or (y <= 47 and (x <= 33 or x >= 46)): return "torso"
    if y <= 53 or (35 <= x <= 46 and y <= 59) or (37 <= x <= 44 and y <= 61): return "hips"
    if x <= 40: return "foot_far" if y >= 75 else "shin_far" if y >= 67 or (y >= 62 and x <= 28) else "thigh_far"
    return "foot_near" if y >= 76 else "shin_near" if y >= 68 or (y >= 63 and x >= 52) else "thigh_near"


UNDER = [("upper_far", [(17, 24), (25, 24), (26, 37), (16, 37)]), ("upper_far", [(13, 38), (24, 38), (24, 46), (14, 46)]), ("fore_far", [(9, 51), (20, 51), (19, 58), (9, 58)]), ("pad_far", [(22, 20), (30, 20), (30, 34), (22, 34)]),
         ("upper_near", [(57, 24), (69, 24), (71, 36), (57, 36)]), ("upper_near", [(61, 38), (73, 38), (73, 47), (62, 47)]), ("fore_near", [(64, 52), (78, 52), (77, 58), (64, 58)]),
         ("torso", [(29, 16), (47, 16), (47, 33), (29, 33)]), ("torso", [(52, 19), (60, 19), (60, 36), (52, 36)]), ("hips", [(32, 36), (55, 36), (55, 48), (32, 48)]),
         ("thigh_far", [(30, 48), (40, 48), (39, 62), (30, 62)]), ("thigh_far", [(23, 60), (32, 60), (32, 69), (24, 69)]), ("thigh_near", [(45, 49), (57, 49), (57, 60), (45, 60)]), ("thigh_near", [(51, 61), (60, 61), (60, 70), (51, 70)]),
         ("shin_far", [(24, 73), (36, 73), (35, 79), (24, 79)]), ("shin_near", [(52, 74), (62, 74), (62, 80), (53, 80)])]


def mask(poly: list) -> np.ndarray:
    im = Image.new("1", (N * 10, N * 10)); ImageDraw.Draw(im).polygon([(x * 10, y * 10) for x, y in poly], fill=1); return np.asarray(im)[5::10, 5::10]


def cyan(p) -> bool: return int(p[2]) - int(p[0]) > 40 and int(p[1]) - int(p[0]) > 25


def gather(A: np.ndarray, k: int = 34) -> np.ndarray:
    """The nearest of k colours (k-means, a fixed start), the runes in five of their own."""
    o = A.copy()
    for glow, kk in ((False, k), (True, 5)):
        ix = np.array([q for q in np.argwhere(A[..., 3] > 0) if cyan(A[q[0], q[1]]) == glow]); v = A[ix[:, 0], ix[:, 1], :3].astype(float); s = v[np.argsort(v.sum(1))]; c = s[np.linspace(0, len(s) - 1, kk).astype(int)]
        for _ in range(40): w = ((v[:, None] - c) ** 2).sum(2).argmin(1); c = np.array([v[w == i].mean(0) if (w == i).any() else c[i] for i in range(kk)])
        o[ix[:, 0], ix[:, 1], :3] = np.round(c[w]).astype(np.uint8)
    return o


def cut(src: Path) -> tuple:
    A = np.asarray(Image.open(src).convert("RGBA")).copy()
    for x, y in HALO: A[y, x] = 0
    for y, x in np.argwhere(A[..., 3] > 0):                                # the cold dark cells at his back read as holes against the backdrops: the same dark, in his own stone
        q = A[y, x, :3].astype(int)
        if not cyan(q) and q[2] - q[0] > 3: v = q.sum() / 3 * 0.86; A[y, x, :3] = (v * 1.08, v * 1.0, v * 0.92)
    A = gather(A); parts = {n: np.zeros((N, N, 4), np.uint8) for n in Z}
    for y, x in np.argwhere(A[..., 3] > 0): parts[label(x, y)][y, x] = A[y, x]
    own0 = {n: p[..., 3] > 0 for n, p in parts.items()}
    for n, poly in UNDER:
        p = parts[n]; m = p[..., 3] > 0; own = np.array([q for q in np.argwhere(own0[n]) if not cyan(p[q[0], q[1]]) and 95 < p[q[0], q[1], :3].astype(int).sum() < 300]); front = np.zeros((N, N), bool)
        for q in Z[Z.index(n) + 1:]: front |= own0[q]
        for y, x in np.argwhere(mask(poly) & ~m & front):
            near = own[np.abs(own - (y // 2 * 2, x // 2 * 2)).sum(1).argsort(kind="stable")[:14]]; q = near[(x // 2 * 7 + y // 2 * 13 + (x // 2) * (y // 2)) % len(near)]; p[y, x] = p[q[0], q[1]]   # stones of two cells, in his own dark tones
    return A, parts


def lit(p: np.ndarray, k: int) -> np.ndarray:
    """The names cut into him: 1 awake, 2 at full light, 3 gone dark."""
    o = p.copy(); ramp = {1: ((56, 200, 236), (120, 232, 250), (200, 250, 255)), 2: ((110, 230, 250), (200, 250, 255), (255, 255, 255)), 3: ((34, 52, 60), (44, 68, 78), (58, 86, 96))}[k]
    for y, x in np.argwhere(p[..., 3] > 0):
        if cyan(p[y, x]): s = int(p[y, x, :3].astype(int).sum()); o[y, x, :3] = ramp[0 if s < 400 else 1 if s < 560 else 2]
    return o


def stack(parts: dict) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in Z: m = parts[n][..., 3] > 0; o[m] = parts[n][m]
    return o


if __name__ == "__main__":
    A, parts = cut(Path(sys.argv[1])); out = Path(sys.argv[2]); s = stack(parts); Image.fromarray(s).save(out / "_all.png"); d = np.abs(s.astype(int) - A.astype(int)).max(-1) > 0
    print(len(Z), "parts; cells off:", int(d.sum()), [tuple(int(v) for v in q[::-1]) for q in np.argwhere(d)][:60])
    S = 4; W = Image.new("RGBA", (6 * N * S, 4 * N * S), (110, 80, 130, 255)); dr = ImageDraw.Draw(W)
    ex = {"all": s, "full": stack({n: lit(p, 2) for n, p in parts.items()}), "dark": stack({n: lit(p, 3) for n, p in parts.items()})}
    for i, (n, p) in enumerate(list(parts.items()) + list(ex.items())):
        W.alpha_composite(Image.fromarray(p).resize((N * S, N * S), 0), (i % 6 * N * S, i // 6 * N * S)); dr.text((i % 6 * N * S + 4, i // 6 * N * S + 2), n, fill=(255, 255, 0))
    W.convert("RGB").save(out / "s.png")
