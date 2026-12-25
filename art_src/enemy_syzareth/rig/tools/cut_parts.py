"""Cut Syzareth into rig parts, the same cut for both of its pictures (source/total.png all black, source/twin.png half gold half silver; pixelize.py made them).
Every pixel goes to the first polygon of CUT that holds its centre; then a part is continued under the parts that lie over it (a disc at each
joint, and UNDER), painted from its own darker pixels, so no hole opens when a joint turns and the rest pose stays the owner's picture.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <form>_<part>.png on the 256 canvas, _labels.png, _layers_<form>.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

K = 1          # polygons, joints and pictures are all on the 128 grid (his first pictures, source/v1_256, had 256)
W = H = 128 * K
FORMS = ("total", "twin")
DISC = (61.0, 24.0, 11.0)     # the corona behind his skull: the middle and the radius of its black
CUT = [
    ("core", [(53, 48.9), (59, 48.9), (60.1, 50), (60.1, 56), (59, 57.1), (53, 57.1), (51.9, 56), (51.9, 50)]),
    ("jaw", [(52, 40), (60, 40), (60, 45), (52, 45)]),
    ("horn_l", [(47.5, 23), (52, 23), (52, 28), (53, 28), (52, 32), (48, 32)]),
    ("head", [(54, 24), (58, 24), (60, 28), (61, 29), (61, 35), (62, 36), (62, 38), (59, 40), (50, 40), (50, 32), (52, 30)]),
    ("corona", [(46, 7), (71, 7), (73, 8), (73, 11), (70.9, 13), (70.9, 20), (73, 20), (73, 23), (74, 25), (74, 29), (71, 33), (66, 37), (62.9, 37), (62, 35), (50, 35), (47, 24)]),
    ("flame_arm_l", [(32, 62), (37.9, 62), (37.9, 70), (36, 71), (36, 72), (32, 72)]),
    ("flame_arm_r", [(84.1, 56), (90, 56), (90, 65), (86, 67), (84.1, 66)]),
    ("hand_l", [(34, 78), (44, 78), (44, 91), (34, 91)]),
    ("forearm_l", [(38, 60), (42, 60), (42, 62), (47.9, 62), (47, 68), (45, 71), (42, 76), (42, 78), (35, 78), (35, 71)]),
    ("arm_l", [(44, 45.9), (48.9, 45.9), (48.9, 50), (48, 52), (48, 62), (42, 62), (41.9, 52), (44, 51)]),
    ("hand_r", [(73.9, 80.9), (74.9, 78), (84, 78), (84, 89), (77, 89), (75, 86.9), (74.9, 83), (73.9, 83)]),
    ("forearm_r", [(74.9, 62), (80, 62), (81, 60), (82, 56), (84.1, 56), (85.5, 71), (83, 76), (82, 78), (75, 78)]),
    ("arm_r", [(68, 44.9), (74.9, 44.9), (76, 49), (79, 53), (80, 60), (80, 62), (74, 62.5), (71, 59), (70.9, 54), (68, 51)]),
    ("wing_l_tip", [(8, 9), (39, 9), (39, 14), (41, 18), (43, 21), (38, 25), (30, 26), (24, 28), (20, 30), (20, 33), (15, 36), (12, 41), (8, 41)]),
    ("wing_l_mid", [(43, 21), (38, 25), (30, 26), (24, 28), (20, 30), (20, 33), (17, 35), (17, 59), (36, 59), (42, 52), (44, 51), (44, 46), (41, 43), (40.9, 24)]),
    ("wing_l_arm", [(39, 11), (47, 11), (47, 30), (53, 39), (53.5, 45), (46, 46), (44, 46), (41, 43), (40.9, 24), (43, 21), (41, 18), (39, 14)]),
    ("wing_r_tip", [(77, 3), (120, 3), (120, 40), (115, 38), (110, 34), (105, 31.5), (100, 27.5), (95, 25), (85, 23), (77.5, 20.5), (76, 17), (76, 12)]),
    ("wing_r_mid", [(77.5, 20.5), (85, 23), (95, 25), (100, 27.5), (105, 31.5), (110, 34), (112, 36), (112, 60), (90, 60), (80, 53), (77, 50), (81.5, 45), (82.5, 36), (81, 29)]),
    ("wing_r_arm", [(71, 8), (77, 8), (76, 12), (76, 17), (77.5, 20.5), (81, 29), (82.5, 36), (81.5, 45), (77, 50), (75, 45), (69, 45), (69, 40.5), (74, 38), (74, 30), (71, 24)]),
    ("tail_c", [(90, 78), (99, 78), (99, 91), (93, 99), (90, 99)]),
    ("tail_b", [(80, 89), (90, 89), (90, 100), (80, 100)]),
    ("foot_l", [(37, 117), (46, 114), (57, 114), (57, 124), (37, 124)]),
    ("shin_l", [(46, 97), (57, 97), (57, 106), (55, 114), (47, 114), (48, 106)]),
    ("thigh_l", [(44, 79), (47, 74), (54, 76), (57, 83), (57, 90), (56, 97), (45, 97)]),
    ("foot_r", [(69, 113), (78, 113), (83, 127), (69, 127)]),
    ("shin_r", [(64, 98), (77, 98), (77, 113), (69, 113), (65, 106)]),
    ("thigh_r", [(58.9, 85), (60, 78), (63, 74), (69, 74), (71, 80), (71, 92), (75, 98), (64, 98), (61, 92)]),
    ("tail_a", [(71, 76), (74, 77), (77, 87), (80, 89), (80, 100), (75, 98), (71, 92)]),
    ("pelvis", [(46, 69.9), (72, 69.9), (73, 78), (71, 84), (60, 88), (56, 88), (47, 80)]),
    ("belly", [(47, 60.9), (71, 60.9), (71, 70), (47, 70)]),
    ("torso", [(46, 38), (76, 34), (78, 40), (76, 61), (46, 61)]),
    ("flame_tail", [(89, 67), (104, 67), (104, 91), (89, 91)]),
]
NAMES = [c[0] for c in CUT]
Z = ["flame_tail", "tail_c", "tail_b", "tail_a", "wing_r_mid", "wing_r_tip", "wing_r_arm", "wing_l_mid", "wing_l_tip", "wing_l_arm", "corona",
     "arm_l_in", "arm_r_in", "foot_r", "shin_r", "foot_l", "shin_l", "pelvis", "thigh_r", "thigh_l", "belly", "torso", "core", "jaw", "horn_l", "head",
     "arm_r", "hand_r", "forearm_r", "flame_arm_r", "arm_l", "hand_l", "forearm_l", "flame_arm_l"]   # back to front
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "pelvis": ("", (59.0, 76.0), 0), "belly": ("pelvis", (59.0, 70.0), 6), "torso": ("belly", (59.0, 61.0), 7), "core": ("torso", (56.0, 53.0), 6),
    "head": ("torso", (59.0, 41.0), 3), "jaw": ("head", (59.0, 40.5), 2),
    "horn_l": ("head", (52.0, 31.0), 2), "corona": ("head", (61.0, 24.0), 0),
    "arm_l": ("torso", (46.5, 48.5), 4), "forearm_l": ("arm_l", (44.5, 62.0), 3), "hand_l": ("forearm_l", (38.5, 78.0), 2.5), "flame_arm_l": ("forearm_l", (37.0, 72.0), 0),
    "arm_r": ("torso", (72.0, 48.5), 5), "forearm_r": ("arm_r", (77.5, 62.0), 3), "hand_r": ("forearm_r", (79.0, 78.0), 3), "flame_arm_r": ("forearm_r", (84.0, 66.0), 0),
    "arm_l_in": ("arm_l", (46.5, 48.5), 0), "arm_r_in": ("arm_r", (72.0, 48.5), 0),
    "wing_l_arm": ("torso", (49.0, 43.5), 3), "wing_l_tip": ("wing_l_arm", (42.0, 20.0), 3), "wing_l_mid": ("wing_l_arm", (41.5, 22.0), 3),
    "wing_r_arm": ("torso", (73.0, 43.5), 3), "wing_r_tip": ("wing_r_arm", (77.0, 19.0), 3), "wing_r_mid": ("wing_r_arm", (78.0, 21.5), 3),
    "thigh_l": ("pelvis", (51.5, 79.0), 5), "shin_l": ("thigh_l", (51.0, 97.0), 4), "foot_l": ("shin_l", (51.5, 115.0), 3),
    "thigh_r": ("pelvis", (65.5, 79.0), 5), "shin_r": ("thigh_r", (69.5, 98.0), 4), "foot_r": ("shin_r", (73.0, 113.5), 3),
    "tail_a": ("pelvis", (71.0, 84.0), 4), "tail_b": ("tail_a", (80.0, 94.0), 3), "tail_c": ("tail_b", (90.0, 95.0), 2.5), "flame_tail": ("tail_c", (96.5, 88.0), 2),
}
UNDER = {
    "torso": [[(46, 46), (52, 44), (52, 61), (48, 61), (47, 56)], [(66, 44), (74, 44), (74, 51), (72, 57), (68, 60)], [(54, 37), (63, 37), (64, 45), (54, 45)]],
    "belly": [[(49, 57.5), (69, 57.5), (69, 62), (49, 62)]],
    "pelvis": [[(49, 63), (68, 63), (70, 78), (69, 85), (64, 88), (58, 86), (51, 86), (48, 78)]],
    "wing_l_mid": [[(42, 21), (45, 26), (44, 36), (46, 46), (40, 48), (38, 38)], [(26, 24), (32, 21), (42, 18), (42, 24), (28, 29)]],
    "wing_r_mid": [[(76, 19), (80, 21), (84, 30), (85, 44), (80, 51), (77, 48), (79, 38), (77, 28)], [(79, 18), (97, 20), (107, 27), (107, 32), (96, 27), (80, 23)]],
    "wing_l_arm": [[(45, 41), (54, 41), (54, 48), (49, 51), (44, 50)]],
    "wing_r_arm": [[(68, 42), (78, 42), (79, 50), (73, 52), (68, 48)]],
    "tail_a": [[(64, 78), (74, 78), (75, 90), (68, 89)]],
}
# The body hides the inner side of each upper arm; lifted away from it, the arm would end in the straight line of the cut. So that side is painted
# here as a part of its own that turns with the arm but lies under the body: (its outline, +1 if it lies to the right of the arm).
INNER = {"arm_l_in": ("arm_l", [(47, 45), (50, 46), (51.4, 49), (51.6, 53), (51, 58), (50, 63), (47, 63)], 1),
         "arm_r_in": ("arm_r", [(70, 45), (67, 46), (65.6, 49), (66, 53), (68, 58), (72, 63), (75, 63)], -1)}
SLIDE = {("belly", "torso"), ("pelvis", "belly"), ("belly", "core")}
MIST = {}


TOTAL = None   # the black picture: colours are judged on it for both forms


def mask(poly: list) -> np.ndarray:
    s = 10
    im = Image.new("1", (W * s, H * s))
    ImageDraw.Draw(im).polygon([(x * s * K, y * s * K) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return (xx - c[0] * K) ** 2 + (yy - c[1] * K) ** 2 <= (r * K) ** 2


def load(src: Path, form: str) -> np.ndarray:
    global TOTAL
    a = np.asarray(Image.open(src / f"{form}.png").convert("RGBA")).copy()
    if form == "total": TOTAL = a.copy()
    other = np.asarray(Image.open(src / "total.png").convert("RGBA"))[..., 3] > 0
    for x0, y0, x1, y1 in MIST.get(form, []):
        box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
        a[box & ~other] = 0
    return a


def cut(a: np.ndarray) -> tuple:
    """load() the black form first."""
    solid = a[..., 3] > 0
    lab = np.full((H, W), -1)
    for i, (_, poly) in enumerate(CUT): lab[mask(poly) & solid & (lab < 0)] = i
    ref = np.asarray(TOTAL)[..., :3].astype(int); warm = ref[..., 0] - ref[..., 2]; light = ref.sum(2); at = {n: i for i, n in enumerate(NAMES)}
    horn = solid & (lab == at["corona"]) & (warm < 40) & (light > 150) & disc((61, 24), 10); horn[:20] = False; horn[:, :57] = False                 # the right horn lies across the black disc
    h = np.pad(horn, 1); rim = (h[:-2, 1:-1] | h[2:, 1:-1] | h[1:-1, :-2] | h[1:-1, 2:]) & (lab == at["corona"]) & (warm < 40)
    lab[horn | rim] = at["head"]
    lab[(lab == at["head"]) & (warm > 40) & (np.mgrid[0:H, 0:W][1] > 61)] = at["corona"]
    lab[(lab == at["tail_c"]) & (warm > 45)] = at["flame_tail"]                                                                                      # fire climbs over the tail's end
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
    parts["corona"] = whole_disc(parts["corona"], a, solid & (zof[np.maximum(lab, 0)] >= Z.index("corona")))
    for n, (arm, poly, side) in INNER.items(): parts[n] = inner(parts[arm], poly, side, solid)
    return lab, parts, left


def whole_disc(p: np.ndarray, a: np.ndarray, solid: np.ndarray) -> np.ndarray:
    """The part of the corona behind his skull and shoulders: black, a dark ring, then the rim's own fire carried round."""
    o = p.copy(); cx, cy, r0 = DISC; yy, xx = np.mgrid[0:H, 0:W] + .5; r = np.hypot(xx - cx, yy - cy); th = np.arctan2(yy - cy, xx - cx)
    own = p[..., 3] > 0; ink = p[own & (r < 7)][:, :3]; ink = ink[ink.astype(int).sum(1).argsort()[len(ink) // 3]]
    ring = np.argwhere(own & (r > r0 - 1.2) & (r < r0 + 2.5) & (p[..., :3].astype(int).max(-1) > 90))
    for y, x in np.argwhere(~own & solid & (r < r0 + 1.6)):
        if r[y, x] < r0 - .8: o[y, x] = (*ink, 255); continue
        d = np.abs(np.angle(np.exp(1j * (th[ring[:, 0], ring[:, 1]] - th[y, x])))) * r0 + 2 * np.abs(r[ring[:, 0], ring[:, 1]] - r[y, x]); q = ring[d.argmin()]
        o[y, x] = p[q[0], q[1]]
    return o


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
        Image.fromarray(v).resize((W * 8, H * 8), 0).save(out / f"_labels_{f}.png")
        x = y = 8; row = 0; s = Image.new("RGB", (1900, 1900), (96, 100, 116)); d = ImageDraw.Draw(s)
        for n in Z[::-1]:
            ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 7, im.height * 7), 0)
            if x + max(im.width, 90) > 1890: x, y, row = 8, y + row + 24, 0
            s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 90) + 14; row = max(row, im.height)
        s.crop((0, 0, 1900, min(1900, y + row + 24))).save(out / f"_layers_{f}.png")


if __name__ == "__main__":
    main()
