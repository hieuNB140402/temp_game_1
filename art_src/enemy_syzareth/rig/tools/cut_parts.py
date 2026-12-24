"""Cut Syzareth into rig parts, the same cut for both of its pictures (source/total.png all black, source/twin.png half gold half silver; pixelize.py made them).
Every pixel goes to the first polygon of CUT that holds its centre; then a part is continued under the parts that lie over it (a disc at each
joint, and UNDER), painted from its own darker pixels, so no hole opens when a joint turns and the rest pose stays the owner's picture.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <form>_<part>.png on the 256 canvas, _labels.png, _layers_<form>.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

K = 2          # the polygons and joints below are in halves of the grid (128); the pictures are 256 x 256
W = H = 128 * K
FORMS = ("total", "twin")
CUT = [
    ("core", [(54, 45.9), (61, 45.9), (63, 48), (63, 53), (61, 55), (54, 55), (52.9, 53), (52.9, 48)]),
    ("jaw", [(54, 38), (61, 38), (61, 41), (59, 41), (54, 41)]),
    ("horn_l", [(47, 13), (57.4, 13), (57.4, 21), (56, 24.4), (54.6, 27), (53, 29.4), (49, 29.4)]),   # a burning horn in the twin form
    ("head", [(47, 14), (70, 14), (70, 26), (67, 31.9), (65, 35), (62.5, 38), (54.9, 38), (52.6, 34.6), (49, 29)]),
    ("flame_arm_l", [(34, 55), (40.6, 55), (40.6, 59), (39.9, 64), (39.9, 69), (39.9, 72), (39, 74), (38, 72), (34, 70)]),
    ("flame_arm_r", [(87, 54), (92, 54), (92, 64), (87, 64), (86.9, 61)]),
    ("hand_l", [(35, 77), (45, 77), (46, 90), (35, 90)]),
    ("forearm_l", [(38, 57), (45, 57), (45, 59.9), (50, 59.9), (50, 66), (46, 72), (44, 77), (36, 77), (36, 72), (39, 66)]),
    ("arm_l", [(45.4, 43), (48.4, 41.9), (51.2, 41.9), (52.1, 43.4), (51.6, 45.5), (50.6, 47), (50.6, 60), (44, 60), (45, 52), (45.4, 48)]),
    ("hand_r", [(74, 79), (77, 76.9), (85, 76.9), (86, 90), (80, 90), (77, 86), (74, 80)]),
    ("forearm_r", [(77, 60.9), (80, 60.9), (82, 58), (84, 55), (86, 55), (88, 61), (89, 66), (86, 71), (85, 77), (76, 77), (78.9, 72)]),
    ("arm_r", [(70, 42.9), (77, 42), (80, 44), (81, 50), (81, 56), (82, 58), (80, 61), (77, 61), (74, 57), (72, 51), (70, 48)]),
    ("wing_l_tip", [(8, 5), (39.9, 5), (39.9, 14), (43, 17), (43, 19.9), (38, 22), (32, 24), (26, 27), (21, 30), (17, 33), (13, 42), (8, 42)]),
    ("wing_l_mid", [(8, 42), (13, 42), (17, 33), (21, 30), (26, 27), (32, 24), (38, 22), (43, 19.9), (42, 24), (39, 32), (37, 40), (36.9, 48), (37, 57), (18, 57)]),
    ("wing_l_arm", [(39.9, 9), (47.5, 9), (47.5, 30), (54.9, 34), (54.9, 39.6), (49, 42), (46, 43), (46, 50), (36.9, 50), (37, 40), (39, 32), (42, 24), (43, 19.9), (43, 17), (39.9, 14)]),
    ("wing_r_tip", [(79, 5), (123, 5), (123, 44), (119, 44), (115, 33.5), (109, 29), (103, 25), (97, 22.9), (90, 21), (80, 20.9), (78.9, 18), (79, 16)]),
    ("wing_r_mid", [(78.9, 20.9), (90, 21), (97, 22.9), (103, 25), (109, 29), (115, 33.5), (119, 44), (114, 60), (92, 58), (92, 48), (89, 38), (85, 29)]),
    ("wing_r_arm", [(72, 8), (80, 8), (79, 16), (78.9, 20.9), (85, 29), (89, 38), (92, 48), (92, 50), (80, 50), (80, 43), (76, 42), (70, 41), (70, 38.9), (74, 38), (72, 22)]),
    ("flame_tail", [(92, 65), (107, 65), (107, 80), (103, 90), (100, 90), (101, 84), (100, 79.9), (98, 79.9), (97.9, 84), (92, 84)]),
    ("tail_c", [(92, 90), (97, 86), (97, 79), (101, 79), (102, 90), (96, 97), (92, 97)]),
    ("tail_b", [(82, 88), (92, 88), (92, 98), (82, 98)]),
    ("foot_l", [(38, 113), (49, 113), (50, 111), (57, 111), (59, 122), (38, 122)]),
    ("shin_l", [(48, 94.9), (60, 94.9), (60, 104), (57, 111), (50, 111)]),
    ("thigh_l", [(47, 78), (50, 74), (54, 74), (57, 80), (58, 84), (58, 90), (56, 95), (48, 95), (47, 88)]),
    ("foot_r", [(72, 110), (80, 110), (85, 126), (72, 126)]),
    ("shin_r", [(68, 95), (73, 95), (76, 94), (80, 98), (80, 110), (72, 110), (68, 103)]),
    ("thigh_r", [(60, 83), (62, 78), (65, 73), (69, 73), (73, 80), (74, 88), (75, 95), (67, 95), (64, 90)]),
    ("tail_a", [(73, 79), (77, 79), (83, 88), (82, 98), (73, 90)]),
    ("pelvis", [(49, 69), (71, 69), (76, 76), (76, 81), (60, 86), (50, 80)]),
    ("belly", [(51, 58.9), (72, 58.9), (72, 70), (51, 70)]),
    ("torso", [(49, 38), (72, 34), (80, 40), (76, 60), (49, 60)]),
]
NAMES = [c[0] for c in CUT]
Z = ["flame_tail", "tail_c", "tail_b", "tail_a", "wing_r_mid", "wing_r_tip", "wing_r_arm", "wing_l_mid", "wing_l_tip", "wing_l_arm",
     "arm_l_in", "arm_r_in", "foot_r", "shin_r", "foot_l", "shin_l", "pelvis", "thigh_r", "thigh_l", "belly", "torso", "core", "jaw", "horn_l", "head",
     "arm_r", "hand_r", "forearm_r", "flame_arm_r", "arm_l", "hand_l", "forearm_l", "flame_arm_l"]   # back to front
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "pelvis": ("", (61.0, 74.0), 0), "belly": ("pelvis", (61.0, 69.0), 6), "torso": ("belly", (61.0, 59.0), 7), "core": ("torso", (58.0, 50.5), 6),
    "head": ("torso", (62.0, 38.0), 4), "jaw": ("head", (60.5, 37.5), 2),
    "horn_l": ("head", (54.5, 27.0), 2),
    "arm_l": ("torso", (49.0, 45.0), 4), "forearm_l": ("arm_l", (47.0, 60.0), 3), "hand_l": ("forearm_l", (41.0, 77.0), 2.5), "flame_arm_l": ("forearm_l", (39.5, 71.0), 2),
    "arm_r": ("torso", (75.0, 46.0), 5), "forearm_r": ("arm_r", (80.0, 60.0), 3), "hand_r": ("forearm_r", (81.5, 77.0), 3), "flame_arm_r": ("forearm_r", (87.0, 62.0), 1.5),
    "arm_l_in": ("arm_l", (49.0, 45.0), 0), "arm_r_in": ("arm_r", (75.0, 46.0), 0),
    "wing_l_arm": ("torso", (51.0, 41.0), 3), "wing_l_tip": ("wing_l_arm", (43.0, 19.0), 3), "wing_l_mid": ("wing_l_arm", (42.5, 21.0), 3),
    "wing_r_arm": ("torso", (73.0, 41.0), 3), "wing_r_tip": ("wing_r_arm", (77.5, 19.0), 3), "wing_r_mid": ("wing_r_arm", (78.0, 21.0), 3),
    "thigh_l": ("pelvis", (54.0, 77.0), 5), "shin_l": ("thigh_l", (53.0, 95.0), 4), "foot_l": ("shin_l", (53.5, 112.0), 3),
    "thigh_r": ("pelvis", (67.0, 77.0), 5), "shin_r": ("thigh_r", (72.0, 95.0), 4), "foot_r": ("shin_r", (76.5, 110.0), 3),
    "tail_a": ("pelvis", (72.0, 80.0), 4), "tail_b": ("tail_a", (82.0, 92.0), 3), "tail_c": ("tail_b", (92.0, 93.0), 2.5), "flame_tail": ("tail_c", (99.5, 82.0), 2),
}
UNDER = {
    "torso": [[(48.6, 43.6), (54, 42), (54, 60), (50.6, 60), (49.2, 57), (48.2, 53), (47.8, 48.5)], [(68, 42), (76, 42), (76, 50), (75, 56), (70, 58)], [(56, 36), (66, 36), (66, 42), (56, 42)]],
    "belly": [[(51, 52), (72, 52), (72, 60), (51, 60)]],
    "pelvis": [[(51, 62), (70, 62), (72, 76), (71, 84), (66, 86), (60, 84), (52, 84), (50, 76)]],
    "wing_l_mid": [[(43, 19), (45, 24), (43, 34), (42, 47), (37, 48), (37, 36)], [(27, 22), (32, 19), (43, 16), (43, 22), (28, 27)]],
    "wing_r_mid": [[(76, 18), (80, 20), (86, 28), (92, 40), (94, 50), (84, 49), (81, 38), (77, 28)], [(79, 17), (97, 18), (105, 23), (105, 26), (96, 24), (80, 22)]],
    "wing_l_arm": [[(46, 38), (55, 39), (55, 45), (50, 50), (46, 49)]],
    "wing_r_arm": [[(68, 39), (80, 40), (81, 49), (75, 50), (69, 45)]],
    "tail_a": [[(66, 76), (76, 77), (77, 88), (70, 86)]],
}
# The body hides the inner side of each upper arm; lifted away from it, the arm would end in the straight line of the cut. So that side is painted
# here as a part of its own that turns with the arm but lies under the body: (its outline, +1 if it lies to the right of the arm).
INNER = {"arm_l_in": ("arm_l", [(50, 42.4), (52.4, 43.2), (53.6, 46), (53.8, 50), (53.2, 54), (52, 58), (51, 61.4), (49, 61.4)], 1),
         "arm_r_in": ("arm_r", [(72, 42.6), (69.4, 43.6), (67.8, 46.4), (68.2, 50), (70, 54), (72.6, 58), (76, 61.6), (78, 61.6)], -1)}
SLIDE = {("belly", "torso"), ("pelvis", "belly"), ("belly", "core")}
MIST = {"twin": [(130, 66, 152, 80), (166, 142, 178, 153)]}   # soft smoke behind the shoulder and the wrist: it cannot move with a limb


def mask(poly: list) -> np.ndarray:
    s = 10
    im = Image.new("1", (W * s, H * s))
    ImageDraw.Draw(im).polygon([(x * s * K, y * s * K) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return (xx - c[0] * K) ** 2 + (yy - c[1] * K) ** 2 <= (r * K) ** 2


def load(src: Path, form: str) -> np.ndarray:
    a = np.asarray(Image.open(src / f"{form}.png").convert("RGBA")).copy()
    other = np.asarray(Image.open(src / "total.png").convert("RGBA"))[..., 3] > 0
    for x0, y0, x1, y1 in MIST.get(form, []):
        box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
        a[box & ~other] = 0
    return a


def cut(a: np.ndarray) -> tuple:
    solid = a[..., 3] > 0
    lab = np.full((H, W), -1)
    for i, (_, poly) in enumerate(CUT): lab[mask(poly) & solid & (lab < 0)] = i
    own, left = np.argwhere(lab >= 0), []
    for y, x in np.argwhere(solid & (lab < 0)):
        k = own[np.abs(own - (y, x)).sum(1).argmin()]
        left.append((int(x), int(y), NAMES[lab[k[0], k[1]]])); lab[y, x] = lab[k[0], k[1]]
    lum, parts = a[..., :3].astype(int).sum(2), {}
    zof = np.array([Z.index(n) for n in NAMES])   # (the INNER parts are painted afterwards)
    for i, n in enumerate(NAMES):
        p, m = np.zeros_like(a), lab == i
        p[m] = a[m]
        want = np.zeros((H, W), bool)
        for q in UNDER.get(n, []): want |= mask(q)
        for c, (par, j, r) in JOINTS.items():
            if r and n in (c, par): want |= disc(j, r)
        over = solid & (lab >= 0) & (zof[np.maximum(lab, 0)] > Z.index(n))
        pts = np.argwhere(m)
        dim = pts[lum[m] <= np.percentile(lum[m], 60)]
        for y, x in np.argwhere(want & over):
            if (n, NAMES[lab[y, x]]) in SLIDE:   # these slide a pixel over one another with every breath: the same picture goes on underneath, so no line shows
                p[y, x] = a[y, x]
                continue
            q = pts[np.abs(pts - (y, x)).sum(1).argmin()]
            r = 2 * q - (y, x)
            if not (0 <= r[0] < H and 0 <= r[1] < W and m[r[0], r[1]] and lum[r[0], r[1]] <= np.percentile(lum[m], 75)):
                r = dim[(np.abs(dim - (y, x)).sum(1) + (x * 7 + y * 13) % 3).argmin()]
            p[y, x] = a[r[0], r[1]]
        parts[n] = p
    for n, (arm, poly, side) in INNER.items(): parts[n] = inner(parts[arm], poly, side, solid)
    return lab, parts, left


def inner(arm: np.ndarray, poly: list, side: int, solid: np.ndarray) -> np.ndarray:
    """The hidden side of an upper arm: the arm's own pixels mirrored over its inner edge, darker as they turn away, inside a dark line."""
    o, own, shape = np.zeros_like(arm), arm[..., 3] > 0, mask(poly)
    lum = arm[..., :3].astype(int).sum(2)
    line = arm[own][lum[own] <= np.percentile(lum[own], 6)][:, :3].mean(0)
    rows = np.nonzero(own.any(1))[0]
    for y, x in np.argwhere(shape & solid & ~own):
        yy = rows[np.abs(rows - y).argmin()]
        xs = np.nonzero(own[yy])[0]
        edge = xs.max() if side > 0 else xs.min()
        d = (x - edge) * side
        if d <= 0: continue
        src = int(np.clip(edge - side * (d + 1), xs.min(), xs.max()))
        rim = not (shape[y, x + side] and shape[min(y + 1, H - 1), x])
        o[y, x, :3] = line if rim else np.maximum(line, arm[yy, src, :3] * max(0.45, 0.92 - 0.07 * d))
        o[y, x, 3] = 255
    return o


def rest(parts: dict) -> np.ndarray:
    o = np.zeros((H, W, 4), np.uint8)
    for n in Z: o[parts[n][..., 3] > 0] = parts[n][parts[n][..., 3] > 0]
    return o


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(5)
    pal = np.array([np.array(c) for c in rng.permutation([(int(127 + 120 * np.cos(t)), int(127 + 120 * np.cos(t + 2.1)), int(127 + 120 * np.cos(t + 4.2))) for t in np.linspace(0, 6.28, len(CUT), endpoint=False)])])
    for f in FORMS:
        a = load(src, f)
        lab, parts, left = cut(a)
        print(f, "strays", len(left), "| rest off", int((np.abs(rest(parts).astype(int) - a).max(-1) > 0).sum()), "px")
        for n, p in parts.items(): Image.fromarray(p).save(out / f"{f}_{n}.png")
        v = np.full((H, W, 3), 30.0); v[lab >= 0] = pal[lab[lab >= 0]] * 0.6
        v = np.where(a[..., 3:] > 0, v + a[..., :3] * 0.5, v).clip(0, 255).astype(np.uint8)
        Image.fromarray(v).resize((W * 4, H * 4), 0).save(out / f"_labels_{f}.png")
        x = y = 8; row = 0; s = Image.new("RGB", (1900, 1900), (96, 100, 116)); d = ImageDraw.Draw(s)
        for n in Z[::-1]:
            ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 4, im.height * 4), 0)
            if x + max(im.width, 90) > 1890: x, y, row = 8, y + row + 24, 0
            s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 90) + 14; row = max(row, im.height)
        s.crop((0, 0, 1900, min(1900, y + row + 24))).save(out / f"_layers_{f}.png")


if __name__ == "__main__":
    main()
