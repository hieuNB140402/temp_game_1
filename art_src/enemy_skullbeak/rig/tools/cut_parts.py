"""Cut the Skullbeak into rig parts. The owner's picture is one flat drawing (source/, brought to its own pixel grid by pixelize.py:
source/front_grid.png, 108 x 95 art px), so the parts are cut here: every pixel goes to the first part whose polygon holds its centre,
then each part is continued under its neighbours (UNDER) so no hole opens when a joint turns: a hidden pixel copies the art that is
there when it is dark plumage, else a mirrored pixel of the part itself.
Usage: python -I cut_parts.py <front_grid.png> <out dir>    -> <part>.png on the 108 x 95 canvas, _labels.png (the cut in colours)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H = 108, 95
# in order: the first polygon that holds a pixel owns it (points in art px)
CUT = [
    ("head", [(18, 50), (18, 41), (20, 38), (23, 33), (25, 29.9), (27, 27.9), (30, 26.9), (35, 26.9), (36, 27.9), (37, 30.9), (38, 30.9), (39, 32), (39, 34),
              (38, 35), (35, 35), (35, 37), (34, 37.9), (30, 38), (29, 40), (26, 40), (25, 42.9), (23, 43), (20, 46), (20, 50)]),
    ("jaw", [(22.9, 53), (22.9, 51), (24, 47), (25, 44.9), (26, 42.9), (27, 40), (30, 38), (36, 37), (36, 42), (34, 44.2), (33, 46), (31, 46), (31, 47), (30, 48), (28, 50.9), (25, 53)]),
    ("wing_l_tips", [(-1, 36), (6, 36), (12, 38), (17.9, 40), (17.9, 52), (17, 74), (-1, 74)]),
    ("wing_l_outer", [(0, 60), (0, 74), (17, 74), (17, 52), (18, 51), (18, 41), (19, 39), (19.9, 14), (22, 12.5), (30, 12.5), (30, 5), (0, 5)]),
    ("wing_l_inner", [(17, 52), (18, 41), (19, 14), (22, 12), (30.9, 12), (32, 16), (35, 18.9), (35, 23), (32, 23), (30, 25.1), (28, 28), (24, 33), (20, 40), (18, 52)]),
    ("wing_r_tips", [(84, 37), (90, 38), (98, 37), (108, 31), (108, 76), (95, 76), (95, 62), (88, 62), (84, 50)]),
    ("wing_r_outer", [(63, -1), (63, 9), (70, 9), (71, 9), (72, 10), (74, 15), (76, 17.1), (77, 20), (79, 20), (80, 25), (80, 34), (82, 37), (84, 40), (85, 50), (89, 62), (95, 62), (95, 76), (108, 76), (108, -1)]),
    ("wing_r_inner", [(65, 9), (72, 9), (77, 20), (80, 24), (81, 36), (86, 50), (78, 48), (66, 44), (64.9, 41), (64, 34), (60, 31), (55, 29), (54, 26), (54, 24.9), (57, 23), (64, 22), (64, 20)]),
    ("foot_l", [(27, 91), (27, 82.9), (40, 82), (40, 82.9), (46, 82), (52, 82), (52, 87), (41, 91)]),
    ("tarsus_l", [(39, 84), (39, 80), (42, 75), (45, 73.9), (50, 73), (50, 78), (46, 83), (45, 84)]),
    ("thigh_l", [(35, 72), (35, 66), (42, 58), (45, 56.9), (50, 55), (51, 58), (51, 70), (50, 74.9), (43, 75), (39, 73)]),
    ("foot_r", [(67, 95), (67, 86), (80, 86), (86, 87), (86, 95)]),
    ("tarsus_r", [(73, 87), (72.9, 77), (75, 73.9), (76, 73.9), (77, 77), (78, 80), (79, 87)]),
    ("thigh_r", [(60.9, 66), (62, 60), (64, 56), (70, 55), (74, 60), (75, 66), (75, 74), (73, 80), (70, 80), (64, 78)]),
    ("tail", [(74, 59.5), (79, 63), (97, 72), (97, 84), (70, 84), (74, 74)]),
    ("neck", [(30, 25), (32, 23), (35, 20), (37, 17.9), (40, 21), (42, 25), (44, 30), (44, 38), (42, 44), (40, 47), (36, 49), (33, 47), (33, 43), (30, 38)]),
    ("pelvis", [(49, 54.5), (71, 54.5), (76, 62), (76, 70), (50, 72)]),
    ("torso", [(33, 10), (66, 10), (75, 40), (75, 62), (33, 62)]),
]
DARK = 235   # r + g + b under this is plumage that may continue under a neighbour
Z = ["tail", "wing_l_tips", "wing_l_outer", "wing_l_inner", "foot_r", "tarsus_r", "pelvis", "thigh_r", "foot_l", "tarsus_l", "thigh_l", "torso", "neck", "jaw", "head",
     "wing_r_tips", "wing_r_outer", "wing_r_inner"]   # back to front
UNDER = {
    "wing_l_tips": [[(1, 28), (18, 32), (18, 41), (1, 38)]],
    "wing_r_tips": [[(83, 28), (103, 24), (107, 33), (98, 39), (84, 39)]],
    "wing_l_inner": [[(20, 13), (35, 18), (40, 24), (40, 32), (34, 36), (33, 43), (31, 38), (29, 47), (27, 41), (25, 50), (23, 44), (21, 52), (18, 50)],
                     [(22, 12), (17, 17), (13, 26), (14, 33), (15, 38), (16, 34), (17, 44), (18, 38), (20, 48), (22, 20)]],
    "wing_l_outer": [[(17, 12), (29, 12), (31, 18), (30, 26), (28, 34), (27, 28), (25, 42), (23, 35), (21, 48), (15, 50)]],
    "wing_r_outer": [[(68, 6), (76, 6), (80, 20), (80, 38), (76, 36), (72, 18)]],
    "wing_r_inner": [[(68, 5), (75, 7), (82, 20), (84, 36), (78, 40)], [(52, 24), (60, 24), (60, 33), (54, 31)]],
    "neck": [[(30, 27), (38, 27), (38, 43), (33, 43), (29, 36)], [(40, 19), (47, 22), (49, 34), (46, 44), (38, 46)]],
    "torso": [[(38, 20), (46, 18), (46, 48), (40, 47), (36, 40), (36, 26)], [(54, 24), (67, 22), (68, 44), (54, 44)], [(50, 53), (69, 53), (70, 59), (51, 59)]],
    "pelvis": [[(48, 57), (72, 55), (74, 66), (64, 68), (50, 66)]],
    "thigh_l": [[(46, 56), (56, 57), (56, 65), (48, 68)], [(43, 72), (50, 72), (49, 77), (44, 77)]],
    "thigh_r": [[(60, 58), (66, 53), (74, 58), (77, 66), (77, 76), (62, 66)]],
    "tail": [[(66, 58), (76, 60), (79, 72), (75, 77), (66, 70)]],
    "tarsus_l": [[(42, 71), (49, 71), (49, 76), (43, 76)], [(38, 83), (45, 83), (44, 86), (38, 86)]],
    "tarsus_r": [[(72, 72), (78, 72), (78, 78), (72, 78)], [(74, 85), (79, 85), (79, 88), (74, 88)]],
    "jaw": [[(29, 36), (36, 34), (37, 41), (30, 42)]],
}


def mask(poly: list) -> np.ndarray:
    s = 10
    im = Image.new("1", (W * s, H * s))
    ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def cut(src: Path) -> tuple:
    a = np.asarray(Image.open(src).convert("RGBA")).copy()
    solid = a[..., 3] > 0
    lab = np.full((H, W), -1)
    for i, (_, poly) in enumerate(CUT):
        lab[mask(poly) & solid & (lab < 0)] = i
    todo = np.argwhere(solid & (lab < 0))   # strays: the nearest owned pixel's part
    own = np.argwhere(lab >= 0)
    left = []
    for y, x in todo:
        d = np.abs(own - (y, x)).sum(1)
        k = own[d.argmin()]
        left.append((x, y, CUT[lab[k[0], k[1]]][0]))
        lab[y, x] = lab[k[0], k[1]]
    parts = {}
    lum = a[..., :3].astype(int).sum(2)
    rng = np.random.default_rng(7)
    for i, (n, _) in enumerate(CUT):
        p = np.zeros_like(a)
        m = lab == i
        p[m] = a[m]
        pts = np.argwhere(m)
        for poly in UNDER.get(n, []):
            for y, x in np.argwhere(mask(poly) & ~m & solid & (p[..., 3] == 0)):
                other = CUT[lab[y, x]][0] if lab[y, x] >= 0 else ""
                if solid[y, x] and lum[y, x] < DARK and other not in ("head", "jaw"):
                    p[y, x] = a[y, x]
                    continue
                if other and Z.index(other) < Z.index(n): continue   # it would show over the neighbour
                d = np.abs(pts - (y, x)).sum(1)
                q = pts[d.argmin()]
                r = 2 * q - (y, x)   # mirrored over the edge
                if not (0 <= r[0] < H and 0 <= r[1] < W and m[r[0], r[1]] and lum[r[0], r[1]] < DARK):
                    near = pts[(d < d.min() + 9) & (lum[pts[:, 0], pts[:, 1]] < DARK)]
                    if not len(near): near = pts[lum[pts[:, 0], pts[:, 1]] < DARK]
                    r = near[rng.integers(len(near))]
                p[y, x] = a[r[0], r[1]]
        parts[n] = p
    return a, lab, parts, left


def main() -> None:
    a, lab, parts, left = cut(Path(sys.argv[1]))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    print("strays", len(left), left[:60])
    for n, p in parts.items():
        Image.fromarray(p).save(out / f"{n}.png")
        print(n, int((lab == [c[0] for c in CUT].index(n)).sum()), "px")
    pal = [(230, 220, 170), (240, 120, 60), (20, 60, 140), (60, 120, 230), (90, 190, 240), (130, 20, 90), (220, 60, 160), (250, 150, 210), (250, 230, 60), (200, 170, 30), (240, 200, 110),
           (60, 230, 120), (30, 160, 70), (140, 240, 170), (170, 90, 230), (230, 60, 60), (160, 160, 160), (90, 90, 130)]
    v = np.zeros((H, W, 3), np.uint8) + 25
    for i, c in enumerate(pal):
        v[lab == i] = c
    v = np.where((a[..., 3:] > 0), (v * 0.7 + a[..., :3] ** 0.8 * 0.7).clip(0, 255), v).astype(np.uint8)
    Image.fromarray(v).resize((W * 12, H * 12), 0).save(out / "_labels.png")


if __name__ == "__main__":
    main()
