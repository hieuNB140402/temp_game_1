"""Cut the Half-Given into rig parts from the owner's picture (given.png: its own 128 x 128 grid; source/native.py made it from owner.png).
Every pixel goes to the first polygon of CUT that holds its centre; a part goes on under what lies over it, so no hole opens when a joint turns.
_l is the side at the left of the screen (his far side, the sword arm), _r the near one.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 128 canvas, _labels.png, _layers.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W = H = 128
CUT = [
    ("sword", [[(3, 12), (9, 12), (17, 23), (31, 53), (31, 60), (33, 57), (37.9, 57), (37.9, 63.9), (35, 65.9), (34, 69), (25.9, 69), (25, 75), (16, 75), (16, 64), (20, 63)], [(32.9, 79), (37, 78.5), (42, 83), (42, 90), (34, 90)]]),
    ("hand_l", [(25.5, 69), (36, 69), (37, 74), (36, 80), (26, 80)]),
    ("forearm_l", [(35, 64), (38, 60.9), (43, 60.9), (43, 64), (46, 64), (51, 63), (51, 72), (42, 77), (35, 77)]),
    ("arm_l", [(41.9, 57), (44, 54.9), (50, 54.9), (50.5, 64), (43, 64), (42, 60)]),
    ("pad_l", [(39, 35), (45, 35), (50, 41), (50, 55), (44, 55), (43, 58), (39, 58)]),
    ("head", [(42, 9), (73, 9), (73, 28), (68, 30), (62, 34), (62, 41.9), (59, 45), (54, 45), (50, 40), (48.9, 32), (42, 30)]),
    ("hand_r", [(76, 76), (81, 74), (83, 75), (91.9, 75), (93, 90), (79, 90), (76, 84)]),
    ("forearm_r", [(80, 62), (85, 60), (87, 57), (95, 56), (95, 75), (82, 75)]),
    ("arm_r", [(74.9, 55), (88, 55), (87.5, 58), (85, 61), (80, 62), (75, 60)]),
    ("hair_b", [(80.9, 31), (95, 31), (95, 46.5), (86, 46.5), (86, 44), (85, 41), (85, 35), (81.5, 34.9)]),
    ("pad_r", [(68, 46), (72, 40), (76, 36), (80, 34.9), (85, 35), (85, 41), (86, 44), (88, 47), (88, 55), (76, 55), (70, 52), (68.9, 48)]),
    ("hair_a", [(62, 28), (81, 28), (81, 35), (76, 36.5), (72, 40), (68, 46), (64, 43), (62, 42)]),
    ("foot_l", [(37, 111), (45, 109.9), (56, 109.9), (56, 120), (37, 120)]),
    ("shin_l", [(38, 88), (44, 88), (44, 91), (50, 92.5), (54, 94), (57, 95), (57, 110), (45, 110)]),
    ("thigh_l", [(43, 84), (50, 74.9), (55, 74.9), (59, 79), (61, 86), (54, 94), (50, 92.5), (44, 91)]),
    ("foot_r", [(74, 111.9), (86, 109.9), (88, 122), (75, 122)]),
    ("shin_r", [(69, 95), (72, 91), (79, 92), (85, 95), (85, 101), (86, 110), (84, 111.9), (74, 111.9)]),
    ("thigh_r", [(62, 80), (66, 75), (74, 74), (79, 84), (79, 92), (72, 91), (69, 98), (62, 86)]),
    ("hips", [(51, 70), (74, 70), (75, 75), (66, 75), (62, 80), (62, 86), (59, 79), (55, 75), (50, 75)]),
    ("torso", [(49.9, 40), (62, 41), (69, 46), (70, 52), (76, 55), (77, 60), (73, 70), (51, 70), (50, 63)]),
]
CUT += [("knee_l", []), ("knee_r", [])]                                                         # painted (KNEE), not cut
Z = ["hair_b", "hair_a", "sword", "hand_l", "arm_l", "forearm_l", "pad_l", "shin_l", "toe_l", "foot_l", "shin_r", "toe_r", "foot_r", "hips", "thigh_l", "knee_l", "thigh_r", "knee_r", "torso", "head", "arm_r", "forearm_r", "hand_r", "pad_r"]   # back to front
NAMES = [c[0] for c in CUT]
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "hips": ("hip", (61.0, 78.0), 0), "torso": ("hip", (61.5, 70.0), 6), "head": ("torso", (58.0, 44.0), 4), "hair_a": ("head", (64.0, 34.0), 4), "hair_b": ("hair_a", (81.0, 37.0), 3),
    "pad_l": ("torso", (49.0, 47.0), 4), "arm_l": ("torso", (47.0, 51.0), 4), "forearm_l": ("arm_l", (46.5, 65.0), 4), "hand_l": ("forearm_l", (34.0, 73.0), 3), "sword": ("hand_l", (32.0, 74.0), 0),
    "pad_r": ("torso", (77.0, 45.0), 5), "arm_r": ("torso", (79.0, 50.0), 5), "forearm_r": ("arm_r", (84.5, 61.0), 4), "hand_r": ("forearm_r", (87.0, 75.0), 3),
    "thigh_l": ("hip", (55.0, 79.0), 6), "shin_l": ("thigh_l", (49.5, 94.0), 4.6), "knee_l": ("thigh_l", (49.5, 94.0), 0), "foot_l": ("shin_l", (50.5, 110.0), 4.2), "toe_l": ("foot_l", (45.0, 117.0), 0),
    "thigh_r": ("hip", (68.5, 79.0), 6), "shin_r": ("thigh_r", (74.5, 95.0), 5), "knee_r": ("thigh_r", (74.5, 95.0), 0), "foot_r": ("shin_r", (80.0, 111.0), 4.2), "toe_r": ("foot_r", (74.0, 118.0), 0),
}
UNDER = {
    "sword": [[(28, 66), (33, 66), (38, 79), (35, 82), (31, 76)]],
    "torso": [[(50, 38), (66, 36), (80, 36), (84, 44), (84, 56), (76, 58), (62, 52)], [(45, 44), (54, 40), (54, 60), (47, 58)], [(52, 66), (72, 66), (72, 74), (52, 74)]],
    "hips": [[(52, 64), (72, 64), (75, 76), (72, 85), (52, 85), (50, 76)]],
    "shin_l": [[(44, 91), (53, 91), (53, 101), (44, 101)], [(45, 109), (55, 109), (55, 112), (46, 112)]], "shin_r": [[(68, 90), (82, 90), (82, 102), (69, 102)], [(75, 109), (84, 109), (84, 113), (76, 113)]],
    "thigh_l": [[(50, 74), (60, 74), (62, 84), (54, 92)], [(43, 84), (54, 86), (54, 98), (43, 98)]], "thigh_r": [[(63, 74), (74, 74), (76, 86), (66, 88)], [(66, 86), (81, 86), (81, 99), (69, 99)]],
    "arm_l": [[(43, 44), (51, 44), (51, 58), (43, 58)]], "arm_r": [[(74, 42), (86, 42), (87, 58), (75, 58)]],
    "hair_a": [[(60, 26), (68, 24), (78, 36), (76, 54), (62, 54)], [(70, 36), (82, 36), (82, 42), (72, 44)]], "hair_b": [[(76, 34), (86, 35), (87, 44), (78, 44)]],
    "head": [[(53, 42), (61, 42), (61, 49), (54, 49)]], "hand_l": [[(33, 68), (39, 69), (39, 77), (33, 78)]],
}
# The knee plates, drawn anew (the owner, 2026-12-26): in his picture they are cut by the thigh and their thorns are loose pixels. Each is a part of its own that lies over thigh and shin and turns half as far as the knee bends.
TONE = {"o": (22, 18, 27), "d": (34, 30, 42), "m": (50, 46, 60), "l": (67, 62, 77), "h": (90, 86, 100), "s": (124, 118, 132), "r": (74, 24, 38), "R": (150, 30, 46), "F": (176, 78, 56)}
KNEE = {"knee_l": (40, 88, """
oo..........
ohoo........
ohlooooo....
.ohsllllmoo.
.oohsllllmdo
ohhllllllmdo
.oollllmmmdo
...olmmrrmdo
...odmrFRrdo
....odrRrdo.
.....odddo..
......ooo...""".split()), "knee_r": (69, 88, """
....oo......
....oho.....
...oslo.....
..ooshloo...
.ohsllllmoo.
ohslllllmmdo
ollllllmmmdo
olllmmmmdrdo
omlmmmmdrFro
.orRrmmdddro
.orFRrddddo.
..orrrdddo..
...oooooo...""".split())}


def plates(a: np.ndarray) -> dict:
    """Paints them into the picture; -> {part: mask}"""
    out = {}
    for n, (x0, y0, rows) in KNEE.items():
        m = np.zeros((H, W), bool)
        if n == "knee_l": k = np.zeros((H, W), bool); k[87:99, 38:44] = k[97:104, 54:56] = True; a[k] = 0
        if n == "knee_l": a[91:98, 53] = a[92:97, 54] = (*TONE["o"], 255)                     # the hollow of the knee
        else: a[96:99, 81] = (*TONE["o"], 255)                                              # the notch behind the thorn of the calf
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != ".": a[y0 + j, x0 + i] = (*TONE[c], 255); m[y0 + j, x0 + i] = True
        out[n] = m
    return out


SLIDE = {("torso", "hips"), ("hips", "torso")}
HOT = ["torso", "head", "knee_l", "knee_r", "arm_r"]                                            # the parts with something that glows
FRONT = ["sword", "hand_l", "arm_l", "forearm_l", "pad_l"]                                      # the sword arm, also drawn in front of him (spec `front`)


def mask(poly: list) -> np.ndarray:
    s = 10; im = Image.new("1", (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1); return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray: yy, xx = np.mgrid[0:H, 0:W] + 0.5; return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def fire(a: np.ndarray) -> np.ndarray:
    """The burning pixels: more red than blue and bright (the brand, the scars, the eyes, the horns, the studs)."""
    r, g, b = [a[..., i].astype(int) for i in range(3)]; return (a[..., 3] > 0) & (r - b > 34) & (r > 78) & (r > g * 1.12)


def lit(a: np.ndarray, k: int, n: str = "") -> np.ndarray:
    """1 awake: brighter by a step; 2 open: red-white, and the skin beside it catches the light; 3 gone out: dull red coal."""
    o = a.copy(); f = fire(a); p = np.pad(f, 1); near = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~f & (a[..., 3] > 0); c = a[..., :3].astype(float); y = np.mgrid[0:H, 0:W][0]
    if n == "head": near &= y > 30
    if k == 1: c[f] = c[f] * 1.14 + (22, 4, 4)
    elif k == 2: c[f] = c[f] * 1.1 + (60, 26, 22); c[near] = c[near] * 1.1 + (62, 2, 12)
    else: c[f] = c[f] * (0.42, 0.3, 0.34) + (18, 8, 10)
    o[..., :3] = np.clip(c, 0, 255); return o


HEAT = [[(18, 13, 21), (32, 20, 31), (98, 16, 32), (214, 40, 50)], [(26, 10, 20), (62, 12, 27), (188, 26, 42), (255, 122, 108)], [(64, 10, 25), (152, 20, 38), (255, 112, 102), (255, 232, 224)]]


def hot_blade(a: np.ndarray, k: int) -> np.ndarray:
    """The blade with his blood on it: 1 black with a red edge, 2 the red awake in it, 3 white at the edge. The steel's own four tones are kept, only their colours change; the outline, the guard and the grip stay black iron."""
    o = a.copy(); yy, xx = np.mgrid[0:H, 0:W] + 0.5; along = (xx - 29.0) * -0.415 + (yy - 66.0) * -0.91; lum = a[..., :3].astype(int).sum(2) / 3; m = (a[..., 3] > 0) & (along > 5.0) & (lum > 49)
    q = np.digitize(lum, [72, 96, 140]); o[m, :3] = np.array(HEAT[k - 1], np.uint8)[q[m]]; e = (a[..., 3] > 0) & (along > 5.0) & ~m; o[e, :3] = [(15, 11, 18), (40, 9, 20), (110, 14, 32)][k - 1]; return o



LONG = 27.0; IN_HIM = [(5, 0.0)] + [(6 + i, v) for i, v in enumerate((34.0, 27.0, 20.0, 13.0, 7.0))]


def in_him(a: np.ndarray, long: float) -> np.ndarray:
    """The sword turned on himself. long 0: seen from its end on, so that it looks LONG cells long, point and all; else what is still out of him when the rest has gone in."""
    yy, xx = np.mgrid[0:H, 0:W] + 0.5; ux, uy = -0.4155, -0.9096; al = (xx - 29.0) * ux + (yy - 66.0) * uy; ov = -(xx - 29.0) * uy + (yy - 66.0) * ux; o = a.copy()
    if long: o = hot_blade(a, 2); o[al > long] = 0; return o
    k = np.where(al > 5, 5 + (al - 5) * 50.0 / (LONG - 5), al); sx = np.floor(29.0 + k * ux - ov * uy).astype(int); sy = np.floor(66.0 + k * uy + ov * ux).astype(int); ok = (sx >= 0) & (sy >= 0) & (sx < W) & (sy < H); o[:] = 0; o[ok] = a[sy[ok], sx[ok]]; return o


def feet(parts: dict) -> None:
    """The near foot is painted from the front: turned with a leg stretched behind him it stood on one corner of its sole, the toes backwards. He gets the picture's other foot there, seen from the side, and on both the toes are a part
    of their own, so that a heel can rise while they hold the stone (the owner, 2026-12-26)."""
    f = parts["foot_l"]; n = np.zeros_like(f); n[1:, 29:] = f[:-1, :-29]; parts["foot_r"] = n
    for k, (x, y) in (("l", JOINTS["toe_l"][1]), ("r", JOINTS["toe_r"][1])):
        whole = parts["foot_" + k]; xx = np.mgrid[0:H, 0:W][1] + 0.5; ball = disc((x, y), 2.4); toe, foot = whole.copy(), whole.copy(); toe[~((xx < x) | ball)] = 0; foot[~((xx >= x) | ball)] = 0; parts["toe_" + k] = toe; parts["foot_" + k] = foot


def cut(a: np.ndarray) -> tuple:
    parts = {}; solid = a[..., 3] > 0; lab = np.full((H, W), -1)
    for n, m in plates(a.copy()).items(): lab[m] = NAMES.index(n)
    for i, (_, poly) in enumerate(CUT):
        for q in ([] if not poly else poly if isinstance(poly[0], list) else [poly]): lab[mask(q) & solid & (lab < 0)] = i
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
    feet(parts); return lab, parts, left


def rest(parts: dict) -> np.ndarray:
    o = np.zeros((H, W, 4), np.uint8)
    for n in Z: o[parts[n][..., 3] > 0] = parts[n][parts[n][..., 3] > 0]
    return o


def load(src: Path) -> np.ndarray: a = np.asarray(Image.open(src / "given.png").convert("RGBA")).copy(); plates(a); return a


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); a = load(src); lab, parts, left = cut(a)
    off = np.abs(rest(parts).astype(int) - a).max(-1) > 0
    print("strays", len(left), left[:20], "| rest off", int(off.sum()), "px", [(int(x), int(y)) for y, x in np.argwhere(off)][:20])
    rng = np.random.default_rng(4); hue = rng.integers(60, 256, (len(NAMES), 3)); v = np.full((H, W, 3), 30.0); v[lab >= 0] = hue[lab[lab >= 0]] * 0.55; v = np.where(a[..., 3:] > 0, v + a[..., :3] * 0.9, v).clip(0, 255).astype(np.uint8)
    Image.fromarray(v[8:123, 2:98]).resize((96 * 9, 115 * 9), 0).save(out / "_labels.png")
    x = y = 8; row = 0; s = Image.new("RGB", (1500, 1900), (110, 150, 130)); d = ImageDraw.Draw(s)
    for n in Z:
        ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 6, im.height * 6), 0)
        if x + max(im.width, 60) > 1490: x, y, row = 8, y + row + 22, 0
        s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 60) + 12; row = max(row, im.height)
    s.crop((0, 0, 1500, min(1900, y + row + 22))).save(out / "_layers.png")


if __name__ == "__main__": main()
