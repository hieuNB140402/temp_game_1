"""Cut King Auremont into rig parts from the owner's picture (source/auremont.png: native 128 x 128 grid, not a pixel redrawn).
Every pixel goes to the first polygon of CUT that holds its centre; a part goes on under what lies over it, so no hole opens when a joint turns.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 128 canvas, _labels.png, _layers.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W = H = 128
CUT = [
    ("head", [(51, 12), (69, 12), (69, 25), (67, 25), (67, 30), (64, 30), (62, 31), (61, 32), (56, 32), (55, 29), (54, 26), (51, 24)]),
    ("core", [(54, 41), (61, 41), (61, 48), (54, 48)]),
    ("pad_l", [(36, 18), (47, 18), (49, 26), (50, 30), (50, 38), (49, 41), (46, 43), (45, 46), (38, 46), (36, 36)]),
    ("pad_r", [(70, 30), (72, 27), (76, 24), (80, 15), (86, 17), (92, 25), (92, 32), (87, 39), (91, 42), (91, 45), (86, 45), (85, 46), (79, 45), (78, 41), (72, 40), (70, 38)]),
    ("hand_l", [(34, 70), (44, 70), (44, 85), (34, 85)]),
    ("forearm_l", [(35, 50), (39, 50), (41, 54), (44, 54), (49.9, 55), (49.9, 60), (47, 65), (44, 70), (34, 70), (34, 64)]),
    ("arm_l", [(41, 41), (50, 38), (50, 56), (40, 56), (40, 46)]),
    ("hand_r", [(81, 72), (90, 72), (90, 80), (86, 85), (79, 86), (79.9, 80.9), (80, 79), (78, 77), (78, 74)]),
    ("forearm_r", [(77, 55), (84, 53), (88, 48), (93, 50), (93, 60), (90, 72), (80, 72), (81, 66), (77, 62)]),
    ("arm_r", [(77, 41), (87, 44), (88, 50), (87, 54), (77, 57), (75, 51), (75, 43)]),
    ("foot_l", [(40, 122.5), (40, 119), (45, 114), (49, 113), (58, 113), (58, 123)]),
    ("foot_r", [(74, 113), (83, 113), (86, 119), (86, 127), (74, 127)]),
    ("skirt_l", [(44, 66), (50, 66), (50, 76), (47, 81), (43, 81)]),
    ("skirt_r", [(64, 66), (78, 66), (80, 76), (80, 81), (74, 79), (69, 76), (65, 72)]),
    ("hips", [(50, 62), (74, 62), (76, 67), (68, 74), (62, 76), (60, 80), (57, 79), (55, 76), (50, 76)]),
    ("shin_l", [(46, 93.9), (60, 93.9), (60, 114), (46, 114)]),
    ("shin_r", [(66, 94.9), (83, 94.9), (83, 114), (68, 114)]),
    ("thigh_l", [(46, 74), (61, 74), (61, 94), (46, 94)]),
    ("thigh_r", [(60, 72), (82, 72), (82, 95), (64, 95)]),
    ("belly", [(49, 53), (74, 53), (76, 63), (49, 63)]),
    ("torso", [(49, 24), (79, 24), (79, 54), (49, 54)]),
]
NAMES = [c[0] for c in CUT]
Z = ["thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l", "hips", "skirt_r", "skirt_l", "arm_r", "belly", "torso", "core", "arm_l", "forearm_r", "hand_r", "pad_r", "head", "forearm_l", "hand_l", "pad_l"]   # back to front
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "hips": ("", (61.0, 68.0), 0), "belly": ("hips", (61.0, 63.0), 6), "torso": ("belly", (60.0, 54.0), 7), "core": ("torso", (57.5, 44.5), 0), "head": ("torso", (61.5, 31.0), 4.5),
    "arm_l": ("torso", (46.5, 39.0), 4.5), "forearm_l": ("arm_l", (45.5, 55.5), 3.6), "hand_l": ("forearm_l", (39.0, 70.0), 3), "pad_l": ("torso", (48.0, 36.0), 4),
    "arm_r": ("torso", (80.0, 40.0), 4.5), "forearm_r": ("arm_r", (83.0, 55.0), 4), "hand_r": ("forearm_r", (84.5, 72.0), 3), "pad_r": ("torso", (76.0, 36.0), 4),
    "thigh_l": ("hips", (54.0, 75.0), 5), "shin_l": ("thigh_l", (53.0, 92.5), 4.5), "foot_l": ("shin_l", (53.0, 113.5), 3),
    "thigh_r": ("hips", (69.0, 75.0), 5.5), "shin_r": ("thigh_r", (74.0, 93.5), 5), "foot_r": ("shin_r", (78.5, 113.5), 3),
    "skirt_l": ("hips", (49.0, 67.0), 3), "skirt_r": ("hips", (71.0, 67.0), 4),
}
UNDER = {
    "torso": [[(50, 27), (76, 27), (77, 40), (75, 54), (50, 54)]], "belly": [[(51, 50), (73, 50), (74, 66), (50, 66)]], "hips": [[(50, 60), (74, 60), (76, 72), (62, 78), (50, 76)]],
    "thigh_l": [[(48, 68), (61, 68), (61, 80), (48, 80)]], "thigh_r": [[(62, 68), (76, 68), (77, 82), (64, 82)]],
    "arm_l": [[(42, 34), (50, 34), (50, 48), (42, 48)]], "arm_r": [[(76, 35), (85, 35), (86, 48), (76, 48)]],
}


def mask(poly: list) -> np.ndarray:
    s = 10
    im = Image.new("1", (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def cut(a: np.ndarray) -> tuple:
    solid = a[..., 3] > 0; lab = np.full((H, W), -1); parts = {}
    for i, (_, poly) in enumerate(CUT): lab[mask(poly) & solid & (lab < 0)] = i
    core = NAMES.index("core"); r, b = a[..., 0].astype(int), a[..., 2].astype(int); lab[(lab == core) & ~((r > 120) & (r - b > 60))] = NAMES.index("torso")      # of the core only what burns
    own, left = np.argwhere(lab >= 0), []
    for y, x in np.argwhere(solid & (lab < 0)):
        k = own[np.abs(own - (y, x)).sum(1).argmin()]; left.append((int(x), int(y), NAMES[lab[k[0], k[1]]])); lab[y, x] = lab[k[0], k[1]]
    lum = a[..., :3].astype(int).sum(2); zof = np.array([Z.index(n) for n in NAMES])
    for i, n in enumerate(NAMES):
        p, m = np.zeros_like(a), lab == i; p[m] = a[m]; want = np.zeros((H, W), bool)
        for q in UNDER.get(n, []): want |= mask(q)
        if n == "torso": want |= lab == core
        for c, (par, j, rad) in JOINTS.items():
            if rad and n in (c, par): want |= disc(j, rad)
        over = solid & (zof[np.maximum(lab, 0)] > Z.index(n)); pts = np.argwhere(m); dim = pts[lum[m] <= np.percentile(lum[m], 60)]
        for y, x in np.argwhere(want & over):
            q = pts[np.abs(pts - (y, x)).sum(1).argmin()]; v = 2 * q - (y, x)
            if not (0 <= v[0] < H and 0 <= v[1] < W and m[v[0], v[1]] and lum[v[0], v[1]] <= np.percentile(lum[m], 75)):
                v = dim[(np.abs(dim - (y, x)).sum(1) + (x * 7 + y * 13) % 3).argmin()]
            p[y, x] = a[v[0], v[1]]
        parts[n] = p
    return lab, parts, left


ELBOW = {"elbow_l": ("forearm_l", "arm_l", 4.6), "elbow_r": ("forearm_r", "arm_r", 5.2), "wrist_l": ("hand_l", "forearm_l", 3.2), "wrist_r": ("hand_r", "forearm_r", 3.6)}      # joint of, hangs on, radius


def plates(a: np.ndarray) -> dict:
    """The round plate over each joint of the arms: cut from the picture, whole (what the picture leaves open inside the disc is closed), so no corner opens however the arm bends."""
    out = {}
    for n, (j, _, rad) in ELBOW.items():
        c = JOINTS[j][1]; m = disc(c, rad) & (a[..., 3] > 0); p = np.zeros_like(a); p[m] = a[m]; out[n] = p
    return out


def rest(parts: dict) -> np.ndarray:
    o = np.zeros((H, W, 4), np.uint8)
    for n in Z: o[parts[n][..., 3] > 0] = parts[n][parts[n][..., 3] > 0]
    return o


def load(src: Path) -> np.ndarray: return np.asarray(Image.open(src / "auremont.png").convert("RGBA")).copy()


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); a = load(src); lab, parts, left = cut(a)
    off = np.abs(rest(parts).astype(int) - a).max(-1) > 0
    print("strays", len(left), left[:20], "| rest off", int(off.sum()), "px", [(int(x), int(y)) for y, x in np.argwhere(off)][:20])
    for n, p in parts.items(): Image.fromarray(p).save(out / f"{n}.png")
    hue = [(255, 90, 90), (90, 255, 90), (90, 140, 255), (255, 230, 80), (255, 90, 255), (80, 240, 240), (255, 160, 60), (170, 110, 255), (160, 255, 160), (255, 170, 200), (120, 200, 120), (200, 200, 90), (110, 170, 200), (230, 120, 120), (120, 120, 230), (200, 140, 90), (180, 180, 180), (250, 250, 250), (90, 200, 160), (255, 120, 40), (60, 120, 255)]
    v = np.full((H, W, 3), 30.0); v[lab >= 0] = np.array(hue)[lab[lab >= 0]] * 0.5; v = np.where((a[..., 3:] > 0), v + a[..., :3] * 1.0, v).clip(0, 255).astype(np.uint8)
    Image.fromarray(v[10:128, 32:94]).resize((62 * 11, 118 * 11), 0).save(out / "_labels.png")
    x = y = 8; row = 0; s = Image.new("RGB", (1300, 1900), (96, 100, 116)); d = ImageDraw.Draw(s)
    for n in Z:
        ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 7, im.height * 7), 0)
        if x + max(im.width, 80) > 1290: x, y, row = 8, y + row + 24, 0
        s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 80) + 14; row = max(row, im.height)
    s.crop((0, 0, 1300, min(1900, y + row + 24))).save(out / "_layers.png")


if __name__ == "__main__":
    main()
