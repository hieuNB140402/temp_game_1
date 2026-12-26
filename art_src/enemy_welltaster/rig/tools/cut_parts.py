"""Cut the Welltaster into rig parts from the owner's picture on its real pixels (native.py: 128 x 128 cells). far = the limbs on the left of the picture, near = those on the right.
A wing is a fan of three pieces round its wrist (a the outer, b the middle, c the arm with the inner skin), the tail a chain of 15. What the picture hides at the joints goes on in his own dark hide (UNDER).
Usage: python -I cut_parts.py <native.png> <out dir>   -> _all.png, s.png and what is off"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = 128
PATH = [(80, 83), (87, 88), (92, 93), (92.5, 99), (88, 103), (82, 105), (75, 105), (68, 104), (61, 101.5), (54, 99), (47.5, 98), (41, 99), (36, 102.5), (35, 107), (39, 112), (48, 113)]      # the middle of the tail
WIDE = [5, 5.2, 5, 4.8, 4.4, 4, 3.8, 3.4, 3.2, 2.9, 2.6, 2.4, 2.2, 2, 1.8, 1]
TAIL = [f"tail_{i:02d}" for i in range(len(PATH) - 1)]
Z = ["wa_far", "wb_far", "wc_far", "wa_near", "wb_near", "wc_near"] + TAIL[::-1] + ["foot_far", "shin_far", "thigh_far", "foot_near", "shin_near", "thigh_near", "hips", "torso", "upper_far", "hand_far", "fore_far", "head", "upper_near", "hand_near", "fore_near", "pad_near"]
WRIST = {"far": (37.0, 17.0), "near": (84.0, 13.0)}
CUTS = {"far": ((17, 61), (28.5, 54)), "near": ((112, 59), (102, 51))}                                        # the troughs of the hem where the fan is cut: a | b | c
POLY = [("head", [(42, 20), (66, 20), (66, 32), (60, 38), (58, 43), (55, 48), (54, 53), (51, 62), (49, 62), (47, 58), (43, 55), (40.5, 50.5), (40.5, 46.5), (42, 46)]),
        ("pad_near", [(69, 45), (73, 45), (77.6, 49), (77.6, 54), (74, 56.6), (69, 55.6), (68, 51)]),
        ("hand_near", [(79.6, 74.5), (84, 73.5), (89, 74.5), (92.2, 75), (92.2, 86), (89, 86), (88.5, 89.2), (86.5, 89.2), (87, 85), (85, 87.5), (83, 87.5), (82.5, 85), (85, 83), (85, 77.5), (81, 77.5), (80.5, 81.2), (78.8, 81.2), (78.8, 77)]),
        ("fore_near", [(84, 60), (88, 59), (88, 52), (92, 52), (94.5, 60), (95, 70), (92.4, 74), (92.4, 76), (89, 75), (84, 74), (83.6, 70), (81, 64), (82, 62)]),
        ("upper_near", [(77.4, 50), (84, 50), (85.4, 56), (89, 59), (86, 62.6), (80, 64), (76, 61.4), (75.6, 56)]),
        ("upper_far", [(42.5, 52), (52, 56), (53, 66), (49, 69), (47, 66), (42.8, 59.6)]), ("fore_far", [(38, 59), (43, 59.6), (47, 66), (50, 69), (45, 74.4), (38.5, 74.6), (34.6, 72), (36, 66)]),
        ("foot_far", [(51.5, 98), (60, 98), (59, 103), (57, 110), (47.4, 110), (47.4, 101.1), (51, 101)]), ("shin_far", [(43, 88.5), (57, 87), (62.6, 87), (62.6, 94), (60, 99), (52, 99), (54, 95), (47, 92.6), (43, 91)]),
        ("thigh_far", [(41, 90), (44, 80), (47, 75), (54, 73), (57.5, 73), (62, 80), (61, 85), (62.6, 88), (57, 88), (43, 90)]),
        ("foot_near", [(62, 106), (72.6, 106), (75, 121), (62, 121)]), ("shin_near", [(67, 93), (77.4, 93), (77.4, 97.6), (74, 101), (72.6, 107), (65, 107), (66, 102), (67.4, 98)]), ("thigh_near", [(69, 79), (76, 77), (79.2, 79), (79.2, 88.4), (77.4, 94), (66, 94), (66.6, 85)]),
        ("hips", [(55, 69), (59, 66.5), (76, 66), (78, 69), (83, 71.6), (83, 74), (79.2, 79), (76, 79), (70, 80), (68, 86), (59, 86), (58, 82), (54, 76)])]
# part, the hidden area it goes on in, and where its colour comes from (a box of its own cells)
UNDER = [("wb_far", None), ("wa_far", None), ("wb_near", None), ("wa_near", None), ("wc_far", [(38, 34), (56, 36), (56, 52), (36, 50)]), ("wc_near", [(66, 36), (80, 36), (82, 52), (66, 52)]),
         ("upper_far", [(43, 48), (54, 48), (54, 60), (43, 60)]), ("upper_far", [(38, 60), (49, 60), (49, 71), (39, 70)]), ("fore_far", [(30, 68), (40, 68), (41, 78), (31, 78)]), ("upper_near", [(69, 45), (80, 46), (80, 58), (69, 58)]), ("upper_near", [(79, 56), (89, 56), (89, 66), (80, 66)]),
         ("hand_near", [(84, 69), (92, 69), (92, 77), (84, 77)]), ("torso", [(46, 40), (68, 32), (68, 56), (47, 62)]), ("torso", [(66, 44), (79, 44), (79, 60), (66, 62)]), ("hips", [(57, 58), (76, 58), (76, 70), (57, 70)]),
         ("thigh_far", [(52, 70), (66, 70), (66, 86), (54, 86)]), ("shin_far", [(42, 84), (56, 82), (57, 90), (43, 91)]), ("foot_far", [(51, 95), (60, 94), (59, 101), (51, 101)]), ("thigh_near", [(66, 70), (79, 70), (79, 80), (66, 82)]), ("shin_near", [(67, 88), (77, 88), (77, 95), (67, 95)]), ("foot_near", [(65, 101), (73, 101), (72, 108), (65, 108)]), ("tail_00", [(74, 76), (86, 76), (88, 88), (76, 90)])]


def inside(p: list, x: float, y: float) -> bool:
    r = False
    for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: r = not r
    return r


def fan(side: str, x: int, y: int) -> str:
    wx, wy = WRIST[side]; s = -1 if side == "far" else 1; a = lambda px, py: math.atan2(s * (px - wx), py - wy); t = a(x + .5, y + .5); u, v = (a(*q) for q in CUTS[side])
    return ("wa_" if t > u else "wb_" if t > v else "wc_") + side if math.dist((x, y), (wx, wy)) > 7 else "wc_" + side


def seg(x: float, y: float) -> int:
    def d(i):
        (ax, ay), (bx, by) = PATH[i], PATH[i + 1]; l = (bx - ax) ** 2 + (by - ay) ** 2; t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l)); return math.dist((x, y), (ax + t * (bx - ax), ay + t * (by - ay)))
    return min(range(len(TAIL)), key=d)


def label(x: int, y: int) -> str:
    if y <= 16: return "wc_far" if x <= 50 and x >= 38 else "wc_near" if 60 <= x <= 78 else fan("far" if x < 60 else "near", x, y)
    if y > 56 and 104 <= x <= 112: return "wb_near"
    if y > 62 and (x <= 14 or x >= 113): return "wa_far" if x < 60 else "wa_near"
    if (y <= 52 and x <= 41 and not (x == 41 and y >= 46)) or (x <= 23 and y <= 71) or (x <= 34 and y <= 61) or (x <= 14 and y <= 90): return fan("far", x, y)
    for n, p in POLY:
        if inside(p, x + .5, y + .5): return n
    if (y <= 50 and x >= 77) or (y <= 62 and x >= 95) or x >= 106 or (x >= 74 and y <= 37): return fan("near", x, y)
    if x <= 43 and 61 <= y <= 84: return "hand_far"
    if y >= 79 or x >= 79: return TAIL[seg(x + .5, y + .5)] if y >= 79 else "upper_near"
    return "torso"


def mask(poly: list) -> np.ndarray:
    im = Image.new("1", (N * 8, N * 8)); ImageDraw.Draw(im).polygon([(x * 8, y * 8) for x, y in poly], fill=1); return np.asarray(im)[4::8, 4::8]


def fel(p) -> bool: return int(p[1]) - max(int(p[0]), int(p[2])) > 26


def sparks(A: np.ndarray) -> np.ndarray:
    """The bright ring of fire round his hand: an effect draws it, the hand keeps its own cells."""
    m = np.zeros((N, N), bool)
    for y, x in np.argwhere(A[..., 3] > 0):
        if 23 <= x <= 44 and 61 <= y <= 81 and fel(A[y, x]) and (y <= 68 and x <= 35 or x >= 38 and y >= 73 or x <= 26 and y <= 72): m[y, x] = True
    return m


def cut(src: Path) -> tuple:
    A = np.asarray(Image.open(src).convert("RGBA")).copy(); fire = sparks(A); A[fire] = 0; parts = {n: np.zeros((N, N, 4), np.uint8) for n in Z}
    for y, x in np.argwhere(A[..., 3] > 0): parts[label(x, y)][y, x] = A[y, x]
    for x, y in ((24, 66), (39, 76), (39, 77), (39, 78), (39, 79)): parts["hand_far"][y, x] = 0
    own0 = {n: p[..., 3] > 0 for n, p in parts.items()}; yy, xx = np.mgrid[0:N, 0:N]
    def fill(n, m):
        p = parts[n]; front = np.zeros((N, N), bool)
        for q in Z[Z.index(n) + 1:]: front |= own0[q]
        own = np.array([q for q in np.argwhere(own0[n]) if not fel(p[q[0], q[1]]) and p[q[0], q[1], :3].astype(int).sum() < 210])
        if not len(own): return
        for y, x in np.argwhere(m & (p[..., 3] == 0) & front):
            near = own[np.abs(own - (y // 2 * 2, x // 2 * 2)).sum(1).argsort(kind="stable")[:12]]; q = near[(x // 2 * 7 + y // 2 * 13 + (x // 2) * (y // 2)) % len(near)]; p[y, x] = p[q[0], q[1]]
    for n, poly in UNDER:
        if poly: fill(n, mask(poly)); continue
        side = n.split("_")[1]; wx, wy = WRIST[side]; s = -1 if side == "far" else 1; u, v = (math.atan2(s * (q[0] - wx), q[1] - wy) for q in CUTS[side]); e = v if n[1] == "b" else u      # a fold of skin goes on behind the next piece
        t = np.arctan2(s * (xx + .5 - wx), yy + .5 - wy); fill(n, (t <= e) & (t > e - math.radians(15)) & (np.hypot(xx - wx, yy - wy) < 46) & (yy < 56))
    ref = np.array([A[y, x, :3] for y, x in np.argwhere(A[..., 3] > 0) if label(x, y) in TAIL and A[y, x, :3].sum() < 190])
    ref = ref[np.argsort(ref.sum(1))]
    for i, n in enumerate(TAIL):                                                          # a tail that has a middle everywhere: round at the joints, whole behind the legs
        p = parts[n]; (ax, ay), (bx, by) = PATH[i], PATH[i + 1]; l = (bx - ax) ** 2 + (by - ay) ** 2; seen = own0[n].sum() > 18
        t = np.clip(((xx + .5 - ax) * (bx - ax) + (yy + .5 - ay) * (by - ay)) / l, 0, 1); d = np.hypot(xx + .5 - ax - t * (bx - ax), yy + .5 - ay - t * (by - ay)); r = WIDE[i] + (WIDE[i + 1] - WIDE[i]) * t
        up = ((yy + .5 - ay) * (bx - ax) - (xx + .5 - ax) * (by - ay)) / math.sqrt(l)
        under = np.zeros((N, N), bool)
        for q in TAIL[i + 1:]: under |= own0[q]                                           # it goes on under the piece before it, never over the one after it
        for y, x in np.argwhere((d < r - (0.4 if seen else 0)) & (p[..., 3] == 0) & ~under):
            k = up[y, x] / r[y, x]; q = 0.12 if d[y, x] > r[y, x] - 1.1 else 0.85 if -0.1 < k < 0.45 else 0.45; p[y, x] = (*ref[int(q * (len(ref) - 1))], 255)
    return A, parts


def lit(p: np.ndarray, k: int) -> np.ndarray:
    """The well in his veins: 1 flared, 2 gone dark."""
    o = p.copy()
    for y, x in np.argwhere(p[..., 3] > 0):
        r, g, b = (int(v) for v in p[y, x, :3]); d = g - max(r, b)
        if d > 9 and (r < g * .72 or k == 2): o[y, x, :3] = (min(255, int(r * 1.12 + d * .3)), min(255, int(g * 1.45 + 14)), min(255, int(b * 1.15 + d * .15))) if k == 1 else (int(r * .55 + 9), int(max(r, b) * .55 + d * .16 + 8), int(b * .55 + 12))
    return o


def stack(parts: dict) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in Z: m = parts[n][..., 3] > 0; o[m] = parts[n][m]
    return o


if __name__ == "__main__":
    A, parts = cut(Path(sys.argv[1])); out = Path(sys.argv[2]); s = stack(parts); Image.fromarray(s).save(out / "_all.png"); d = np.abs(s.astype(int) - A.astype(int)).max(-1) > 0
    print(len(Z), "parts; cells off:", int(d.sum()), [tuple(int(v) for v in q[::-1]) for q in np.argwhere(d)][:40])
    W = Image.new("RGBA", (6 * 256, 7 * 256), (120, 96, 140, 255)); dr = ImageDraw.Draw(W); L = [(n, p) for n, p in parts.items() if n not in TAIL] + [("tail", stack({n: parts[n] if n in TAIL else np.zeros((N, N, 4), np.uint8) for n in Z})), ("tail 1/2", stack({n: parts[n] if n in TAIL[::2] else np.zeros((N, N, 4), np.uint8) for n in Z})), ("all", s)]
    for i, (n, p) in enumerate(L):
        q = p.astype(float); q[..., :3] = 255 * (q[..., :3] / 255) ** .6; W.alpha_composite(Image.fromarray(q.astype(np.uint8)).resize((256, 256), 0), (i % 6 * 256, i // 6 * 256)); dr.text((i % 6 * 256 + 4, i // 6 * 256 + 2), n, fill=(255, 255, 0)); dr.rectangle((i % 6 * 256, i // 6 * 256, i % 6 * 256 + 255, i // 6 * 256 + 255), outline=(90, 70, 110))
    W.convert("RGB").save(out / "s.png")
