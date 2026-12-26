"""Cut the Pyre Eater into rig parts from the owner's picture (source/pyre.png: its own 128 x 128 grid; source/native.py made it from owner.png).
Every pixel goes to the first polygon of CUT that holds its centre; a part goes on under what lies over it, so no hole opens when a joint turns.
_l is the side at the left of the screen (his far side), _r the near one. The maw is ours: what is seen when the jaw drops.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 128 canvas, _labels.png, _layers.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W = H = 128
CUT = [
    ("jaw", [(47, 44), (55, 44), (56, 45), (58, 44.9), (59, 43), (61, 43), (60, 47), (58, 50.9), (54, 52.5), (50, 50.9), (48, 47.9)]),
    ("head", [(38, 5), (79, 5), (79, 23), (74, 27), (66, 27.9), (64, 31), (62, 36), (62, 40), (61, 45), (47, 45), (45, 37), (41, 34), (38, 26)]),
    ("pad_l", [(28, 31), (38, 31), (42, 35), (45, 39), (44.9, 46), (42, 52), (39, 54.9), (32, 54.9), (28, 50)]),
    ("arm_l", [(28, 54), (32, 54.9), (39, 54.9), (42, 51), (45, 52), (45, 63), (42, 67), (38, 69), (33, 67), (31, 63), (28.9, 60.9)]),
    ("forearm_l", [(22, 56), (27, 56), (28.9, 60.9), (31, 63), (33, 67), (38, 69), (42, 68), (38, 76), (31, 79.9), (17, 79.9), (20, 64)]),
    ("hand_l", [(14, 78), (33, 78), (33, 101), (14, 101)]),
    ("pad_r", [(79, 40), (84, 36), (89, 26), (97, 26), (97, 38), (101, 36), (101, 48), (102, 51), (97, 53.5), (90, 52), (82, 49.9), (78, 46)]),
    ("hand_r", [(90, 81), (96, 81), (112, 80.5), (114, 90), (112, 98), (106, 102), (101, 102), (99, 99.9), (94, 99.9), (94, 96), (90, 95)]),
    ("forearm_r", [(104, 57), (106, 52), (110, 52), (110, 60), (114, 62), (114, 70), (112, 80.9), (96, 82), (96, 76), (91, 70), (96, 66), (98, 61)]),
    ("arm_r", [(85, 50), (90, 52), (97, 53.5), (102, 51), (106, 54), (104, 58), (98, 61), (96, 66), (92, 70), (86, 64), (83, 58)]),
    ("foot_l", [(28, 112.5), (42, 111.9), (47, 110), (54, 111), (53, 125), (28, 125)]),
    ("shin_l", [(35, 99.5), (41, 101), (47, 99.9), (51, 97.5), (55, 100), (58, 103), (56, 111), (47, 112), (40, 114)]),
    ("thigh_l", [(34, 100), (34, 92), (38, 83), (45, 77), (51, 77), (54, 82), (56, 88), (57, 95), (54, 97.5), (47, 99.9), (41, 101)]),
    ("foot_r", [(77, 111.5), (92, 111.5), (99, 116), (99, 126), (77, 126)]),
    ("shin_r", [(76, 99), (82, 101), (89, 98), (92, 101), (91, 111.9), (80, 111.9)]),
    ("thigh_r", [(71, 82), (75, 78), (84, 77), (88, 84), (89, 96), (89, 98), (82, 101.5), (76, 100), (72, 94)]),
    ("tail_c", [(105, 95), (118, 95), (118, 115), (105, 115)]),
    ("tail_b", [(89, 98), (105, 98), (105, 115), (89, 115)]),
    ("tail_a", [(59, 95.9), (66, 95.5), (73, 98), (82, 101), (89, 101), (89, 113), (76, 113), (62, 99.5)]),
    ("hips", [(48, 71), (60, 72.9), (72, 73), (84, 71), (86, 84), (76, 100), (56, 100), (48, 84)]),
    ("torso", [(42, 26), (92, 26), (92, 71), (84, 73), (72, 73), (60, 72.9), (48, 72), (42, 60)]),
]
NAMES = [c[0] for c in CUT]
Z = ["tail_c", "tail_b", "tail_a", "shin_l", "foot_l", "shin_r", "foot_r", "hips", "thigh_l", "thigh_r", "torso", "maw", "jaw", "head", "arm_l", "forearm_l", "hand_l", "pad_l", "arm_r", "forearm_r", "hand_r", "pad_r"]   # back to front
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "hips": ("hip", (66.0, 84.0), 0), "torso": ("hip", (64.0, 74.0), 7), "head": ("torso", (62.0, 40.0), 6), "maw": ("head", (58.0, 43.0), 0), "jaw": ("head", (59.5, 43.0), 2),
    "arm_l": ("torso", (39.0, 50.0), 5), "forearm_l": ("arm_l", (34.0, 66.0), 4), "hand_l": ("forearm_l", (24.0, 79.5), 3), "pad_l": ("torso", (40.0, 47.0), 4),
    "arm_r": ("torso", (90.0, 50.0), 6), "forearm_r": ("arm_r", (98.0, 65.0), 4), "hand_r": ("forearm_r", (104.5, 81.0), 4), "pad_r": ("torso", (88.0, 46.0), 5),
    "thigh_l": ("hip", (54.0, 85.0), 6), "shin_l": ("thigh_l", (44.0, 99.0), 5), "foot_l": ("shin_l", (48.0, 112.5), 3),
    "thigh_r": ("hip", (79.0, 85.0), 6), "shin_r": ("thigh_r", (83.5, 100.0), 5), "foot_r": ("shin_r", (86.0, 112.5), 3),
    "tail_a": ("hip", (68.0, 93.0), 5), "tail_b": ("tail_a", (90.0, 107.0), 5), "tail_c": ("tail_b", (105.5, 109.0), 4),
}
UNDER = {
    "torso": [[(46, 30), (66, 26), (74, 40), (66, 56), (50, 58), (45, 46)], [(70, 32), (90, 32), (94, 56), (84, 62), (72, 58)], [(38, 40), (48, 40), (48, 62), (41, 60)], [(50, 66), (84, 66), (82, 79), (54, 79)]],
    "hips": [[(50, 66), (84, 66), (88, 84), (84, 94), (50, 94), (47, 82)]],
    "tail_a": [[(62, 86), (82, 90), (92, 101), (92, 113.9), (79, 112), (64, 100)]],
    "thigh_l": [[(46, 77), (58, 77), (60, 92), (54, 98)]], "thigh_r": [[(72, 76), (88, 76), (90, 90), (72, 94)]],
    "arm_l": [[(33, 42), (45, 42), (46, 58), (32, 58)], [(28, 58), (40, 64), (40, 73), (29, 69)]], "arm_r": [[(84, 40), (100, 40), (102, 56), (84, 58)], [(91, 62), (100, 56), (108, 56), (107, 68), (95, 74)]],
    "forearm_r": [[(96, 78), (112, 78), (111, 86), (97, 86)]], "forearm_l": [[(17, 76), (33, 76), (32, 84), (18, 84)]],
    "shin_l": [[(38, 93), (55, 91), (55, 102), (39, 104)]], "shin_r": [[(75, 92), (89, 91), (91, 104), (76, 104)]],
    "head": [[(50, 40), (60, 38), (62, 46), (52, 46)]],
}
SLIDE = {("torso", "hips"), ("hips", "torso"), ("torso", "head")}
HOT = ["torso", "pad_l", "pad_r", "arm_l", "arm_r", "forearm_l", "forearm_r", "hand_l", "maw", "jaw", "head", "hips"]      # the parts with cracks of fire


def mask(poly: list) -> np.ndarray:
    s = 10; im = Image.new("1", (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1); return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray: yy, xx = np.mgrid[0:H, 0:W] + 0.5; return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def fire(a: np.ndarray) -> np.ndarray:
    """The burning pixels: far more red than blue."""
    r, g, b = [a[..., i].astype(int) for i in range(3)]; return (a[..., 3] > 0) & (r - b > 58) & (r > 92) & (r > g * 1.35)


def lit(a: np.ndarray, k: int, n: str = "") -> np.ndarray:
    """1 awake: the cracks brighter by a step; 2 burning: white-yellow, and the skin beside them catches the light; 3 gone out: dull red coal."""
    o = a.copy(); f = fire(a); f[:31] &= n != "head"; p = np.pad(f, 1); near = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~f & (a[..., 3] > 0); c = a[..., :3].astype(float)
    if n == "maw":
        v = {1: 1.25, 2: 1.75, 3: 0.55}[k]; o[..., :3] = np.clip(c * v + (np.array([30, 26, 6]) if k == 2 else 0), 0, 255); return o
    if k == 1: c[f] = c[f] * 1.22 + (14, 10, 0)
    elif k == 2: c[f] = c[f] * 1.2 + (46, 52, 16); c[near] = c[near] * 1.1 + (52, 18, 0)
    else: c[f] = c[f] * 0.42 + (16, 6, 8)
    o[..., :3] = np.clip(c, 0, 255); return o


def maw() -> np.ndarray:
    """The throat: black at its rim, coals further down."""
    o = np.zeros((H, W, 4), np.uint8); m = mask([(49, 41), (59, 40), (61, 44), (60, 54), (57, 58), (51, 56.5), (48, 50)]); yy, xx = np.mgrid[0:H, 0:W] + 0.5
    d = np.hypot((xx - 56.0) / 5.2, (yy - 48.5) / 8.0); ramp = [(255, 176, 58), (236, 104, 30), (158, 48, 22), (86, 24, 20), (40, 16, 18)]
    for y, x in np.argwhere(m): q = d[y, x] * 4.4 + ((x * 7 + y * 5) % 3) * 0.22; o[y, x] = (*ramp[min(4, int(q))], 255)
    return o


def cut(a: np.ndarray) -> tuple:
    parts = {}; solid = a[..., 3] > 0; lab = np.full((H, W), -1)
    for i, (_, poly) in enumerate(CUT): lab[mask(poly) & solid & (lab < 0)] = i
    own, left = np.argwhere(lab >= 0), []
    for y, x in np.argwhere(solid & (lab < 0)):
        k = own[np.abs(own - (y, x)).sum(1).argmin()]; left.append((int(x), int(y), NAMES[lab[k[0], k[1]]])); lab[y, x] = lab[k[0], k[1]]
    lum = a[..., :3].astype(int).sum(2); zof = np.array([Z.index(n) for n in NAMES]); hot = fire(a)
    for i, n in enumerate(NAMES):
        p, m = np.zeros_like(a), lab == i; p[m] = a[m]; want = np.zeros((H, W), bool)
        for q in UNDER.get(n, []): want |= mask(q)
        for c, (par, j, r) in JOINTS.items():
            if r and n in (c, par): want |= disc(j, r)
        over = solid & (zof[np.maximum(lab, 0)] > Z.index(n)); pts = np.argwhere(m & ~hot); lm = lum[m & ~hot]; dim = pts[lm <= np.percentile(lm, 60)]
        for y, x in np.argwhere(want & over):
            if (n, NAMES[lab[y, x]]) in SLIDE and not hot[y, x] and n != "torso": p[y, x] = a[y, x]; continue
            q = pts[np.abs(pts - (y, x)).sum(1).argmin()]; r = 2 * q - (y, x)
            if not (0 <= r[0] < H and 0 <= r[1] < W and m[r[0], r[1]] and not hot[r[0], r[1]] and lum[r[0], r[1]] <= np.percentile(lm, 75)): r = dim[(np.abs(dim - (y, x)).sum(1) + (x * 7 + y * 13) % 3).argmin()]
            p[y, x] = a[r[0], r[1]]
        parts[n] = p
    m = maw(); m[~np.isin(lab, [NAMES.index("head"), NAMES.index("jaw")])] = 0; parts["maw"] = m; return lab, parts, left


def rest(parts: dict) -> np.ndarray:
    o = np.zeros((H, W, 4), np.uint8)
    for n in Z: o[parts[n][..., 3] > 0] = parts[n][parts[n][..., 3] > 0]
    return o


def load(src: Path) -> np.ndarray: return np.asarray(Image.open(src / "pyre.png").convert("RGBA")).copy()


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); a = load(src); lab, parts, left = cut(a)
    off = np.abs(rest(parts).astype(int) - a).max(-1) > 0
    print("strays", len(left), left[:20], "| rest off", int(off.sum()), "px", [(int(x), int(y)) for y, x in np.argwhere(off)][:20])
    rng = np.random.default_rng(4); hue = rng.integers(60, 256, (len(NAMES), 3)); v = np.full((H, W, 3), 30.0); v[lab >= 0] = hue[lab[lab >= 0]] * 0.55; v = np.where(a[..., 3:] > 0, v + a[..., :3] * 0.9, v).clip(0, 255).astype(np.uint8)
    Image.fromarray(v[4:127, 12:118]).resize((106 * 9, 123 * 9), 0).save(out / "_labels.png")
    x = y = 8; row = 0; s = Image.new("RGB", (1500, 1900), (110, 150, 130)); d = ImageDraw.Draw(s)
    for n in Z:
        ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 6, im.height * 6), 0)
        if x + max(im.width, 60) > 1490: x, y, row = 8, y + row + 22, 0
        s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 60) + 12; row = max(row, im.height)
    s.crop((0, 0, 1500, min(1900, y + row + 22))).save(out / "_layers.png")


if __name__ == "__main__": main()
