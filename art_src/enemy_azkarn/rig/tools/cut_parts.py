"""Cut Azkarn into rig parts from the owner's picture (source/azkarn.png: its own 128 x 128 grid, one drawn pixel was 16 px of the file).
First the ring of fire and the scythe are lifted out and made whole (the ring from its own symmetry, the shaft along its line), then every pixel of the
body goes to the first polygon of CUT that holds its centre; a part goes on under what lies over it, so no hole opens when a joint turns.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 128 canvas, _labels.png, _layers.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W = H = 128
CUT = [
    ("head", [(51, 22), (77, 22), (77, 35), (73, 37.5), (68, 39.5), (67, 41), (66, 45), (60, 45), (59, 40), (56, 37.5), (51, 34)]),
    ("core", [(61, 47.9), (64, 46.9), (68, 46.9), (71, 49), (71, 52), (68, 55), (63, 55), (61, 52)]),
    ("hand_l", [(31, 57.9), (37, 57.9), (39, 61.9), (41, 61.9), (42.9, 65), (42.9, 69), (31, 69)]),
    ("forearm_l", [(40, 55), (46, 53.9), (49, 56), (51.9, 56.9), (51.9, 62), (47, 65), (42.9, 66), (41, 61.9)]),
    ("pad_l", [(40, 34), (55, 34), (57, 39), (58, 40), (58, 46.9), (57, 48), (52, 48.9), (49, 47), (44, 46)]),
    ("arm_l", [(43, 46), (49, 47), (52, 48.9), (56, 48), (56, 55), (54, 57.9), (49, 57.9), (46, 54.9), (43, 50)]),
    ("hand_r", [(81, 67.9), (86.9, 66.9), (89, 77), (82, 77), (80, 72)]),
    ("forearm_r", [(77, 57), (82, 55), (85, 60), (86, 68), (81, 70), (76, 61)]),
    ("pad_r", [(72, 38.9), (75, 36), (85, 36), (85, 42), (80, 47.9), (75, 47), (72, 47)]),
    ("arm_r", [(73, 46.9), (80, 47), (83, 50), (80, 56), (78, 60), (74, 60), (72, 55)]),
    ("leg_near", [(56.9, 77.9), (62.9, 77.9), (62.9, 95), (55, 95), (55, 92)]),
    ("shin_near", [(55, 95), (62.9, 95), (64, 104), (64, 123), (56, 123), (57, 104)]),
    ("leg_far", [(63.9, 98.9), (66, 99), (70, 103), (70, 118), (62, 118)]),
    ("robe_m", [(63, 73), (72, 73), (73, 84), (74, 92), (76, 99), (76, 110), (71, 110), (68, 102), (64, 99), (63, 92)]),
    ("robe_l", [(49, 81), (57, 78), (57, 104), (52, 106), (49, 116), (36, 116), (36, 92)]),
    ("robe_r", [(72, 73), (79, 81), (90, 97), (90, 112), (78, 112), (75, 98), (73, 88)]),
    ("hips", [(54, 60.9), (77, 60.9), (80, 81), (74, 84), (62, 80), (49, 82), (51, 70)]),
    ("torso", [(55, 38), (74, 38), (74, 62), (55, 62)]),
]
NAMES = [c[0] for c in CUT]
Z = ["halo", "scythe", "robe_r", "robe_l", "leg_far", "shin_near", "leg_near", "robe_m", "arm_r", "arm_l", "torso", "core", "hips", "head", "forearm_r", "hand_r", "pad_r", "forearm_l", "hand_l", "pad_l"]   # back to front
JOINTS = {   # part: (parent, joint in art px, radius of the disc painted under the neighbour)
    "hips": ("", (65.0, 66.0), 0), "torso": ("hips", (65.0, 62.0), 6), "core": ("torso", (66.0, 51.5), 4), "head": ("torso", (64.0, 43.0), 4),
    "halo": ("torso", (64.0, 47.5), 0),
    "arm_l": ("torso", (54.0, 48.0), 4), "forearm_l": ("arm_l", (49.0, 57.0), 3), "hand_l": ("forearm_l", (41.0, 64.0), 2), "pad_l": ("torso", (55.0, 45.0), 3),
    "arm_r": ("torso", (75.5, 48.0), 4), "forearm_r": ("arm_r", (78.0, 58.0), 3), "hand_r": ("forearm_r", (84.0, 69.0), 2.5), "pad_r": ("torso", (75.0, 45.0), 3),
    "scythe": ("hand_r", (85.0, 73.5), 0),
    "leg_near": ("hips", (60.0, 77.0), 4), "shin_near": ("leg_near", (60.0, 95.0), 3), "leg_far": ("hips", (66.0, 80.0), 0), "robe_m": ("hips", (67.0, 74.0), 3), "robe_l": ("hips", (55.0, 79.0), 4), "robe_r": ("hips", (75.0, 79.0), 4),
}
UNDER = {
    "leg_near": [[(56, 72), (66, 72), (66, 99), (57, 99)]], "leg_far": [[(62, 72), (72, 72), (70, 104), (63, 104)]],
    "torso": [[(56, 39), (73, 39), (75, 48), (73, 62), (56, 62), (54, 48)]], "robe_m": [[(62, 68), (73, 68), (73, 76), (62, 76)]],
    "arm_l": [[(49, 41), (57, 41), (57, 52), (49, 52)]], "arm_r": [[(73, 41), (80, 42), (80, 52), (73, 52)]],
    "robe_l": [[(51, 70), (62, 70), (62, 100), (50, 98)]], "robe_r": [[(67, 68), (78, 68), (79, 92), (70, 97)]],
}
SLIDE = {("torso", "core"), ("hips", "torso"), ("torso", "hips")}
C = (64, 47.5)          # the middle of the ring: x -> 128 - x and y -> 95 - y leave it as it is


def mask(poly: list) -> np.ndarray:
    s = 10
    im = Image.new("1", (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def disc(c: tuple, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r


def lift(a: np.ndarray) -> tuple:
    """-> (the ring whole, the scythe whole, the body alone)"""
    solid = a[..., 3] > 0; r, g, b = [a[..., i].astype(int) for i in range(3)]
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx + 0.5 - 64.5, yy + 0.5 - 48)
    blade = mask([(77, 111), (90, 106), (98, 95), (97, 84), (104, 82), (110, 72), (122, 72), (122, 116), (77, 116)])
    fire = solid & (r > 130) & (r - b > 90) & (d > 27.5) & ~blade & ~mask([(33, 60.9), (37, 60.9), (40, 63), (42, 65), (42, 67), (33, 69)]) & (yy < 79) & ~mask([(51.9, 68), (57, 68), (57, 74), (52, 73)]) & ~mask([(72, 66), (77, 66), (77, 73), (72, 73)]) & ~mask([(79, 56), (84, 56), (84, 68), (79, 68)])
    fire |= solid & (r > 90) & (r - b > 50) & (mask([(90, 31), (93, 31), (93, 34), (90, 34)]) | mask([(37, 69.5), (40, 69.5), (40, 72), (37, 72)]))
    halo = np.zeros_like(a); halo[fire] = a[fire]
    for flip in ("x", "y", "xy", "t", "tx"):      # what the body hides is the same ring seen from its other side; t: a quarter turn
        q = np.zeros_like(a)
        for y, x in np.argwhere(fire):
            u, v = x - 64, y - 47.5
            if flip == "x": u = -u
            elif flip == "y": v = -v
            elif flip == "xy": u, v = -u, -v
            elif flip == "t": u, v = v, u
            else: u, v = -v, u
            X, Y = int(np.floor(u + 64 + 0.01)), int(np.floor(v + 47.5 + 0.01))
            if 0 <= X < W and 0 <= Y < H: q[Y, X] = a[y, x]
        if flip in ("t", "tx"): q[~((np.abs(xx - 64) < 14) & (yy > 70))] = 0
        hid = (halo[..., 3] == 0) & (q[..., 3] > 0) & solid
        halo[hid] = q[hid]
    # --- the scythe: head and lower shaft as they are, the upper shaft, and what the body hides, along one line
    low = mask([(86.9, 74), (91, 76), (105, 88), (122, 72), (122, 116), (77, 116), (77, 111), (98, 100), (96, 88), (86.9, 78)]) | blade
    up = mask([(34, 28), (40, 28), (52, 40), (50, 42), (44, 39), (34, 31)])
    dark = solid & (r + g + b < 260)
    away = np.abs((xx + 0.5 - 42.0) * -0.67 + (yy + 0.5 - 35.2) * 0.7425)
    sc = np.zeros_like(a); low &= ~((r + g + b < 200) & (xx < 86) & (yy < 111)); up = up & (away < 2.6); m = ((low & solid) | (up & dark)) & ~fire; m &= ~((r > 90) & (xx < 60)); sc[m] = a[m]
    mid = (away < 2.1) & mask([(72, 60), (75, 60), (83.5, 69), (83, 73), (79, 72), (72, 64)]) & solid & ~fire; sc[mid] = a[mid]
    p0, p1 = np.array([42.0, 35.2]), np.array([91.0, 79.4]); u = (p1 - p0) / np.hypot(*(p1 - p0))
    for y, x in np.argwhere(sc[..., 3] == 0):      # the hidden shaft: three pixels thick, bound like the part that shows
        q = np.array([x + 0.5, y + 0.5]) - p0; t = q @ u; off = q[0] * -u[1] + q[1] * u[0]
        if (x < 60 or x > 86) and not solid[y, x]: continue      # the end that shows stays the owner's picture
        if 0 <= t <= np.hypot(*(p1 - p0)) and -(3.6 if 71 <= x <= 81 else 1.75) < off < 1.75:
            sc[y, x] = ((24, 21, 40) if off > 0.7 else (66, 62, 104) if off < -0.5 and int(t) % 6 < 4 else (42, 38, 70)) + (255,)
    body = a.copy(); body[fire | m | mid] = 0
    return halo, sc, body


def cut(a: np.ndarray) -> tuple:
    halo, sc, body = lift(a); parts = {"halo": halo, "scythe": sc}
    solid = body[..., 3] > 0; lab = np.full((H, W), -1)
    for i, (_, poly) in enumerate(CUT): lab[mask(poly) & solid & (lab < 0)] = i
    own, left = np.argwhere(lab >= 0), []
    for y, x in np.argwhere(solid & (lab < 0)):
        k = own[np.abs(own - (y, x)).sum(1).argmin()]; left.append((int(x), int(y), NAMES[lab[k[0], k[1]]])); lab[y, x] = lab[k[0], k[1]]
    lum = body[..., :3].astype(int).sum(2); zof = np.array([Z.index(n) for n in NAMES])
    for i, n in enumerate(NAMES):
        p, m = np.zeros_like(a), lab == i; p[m] = body[m]; want = np.zeros((H, W), bool)
        for q in UNDER.get(n, []): want |= mask(q)
        for c, (par, j, r) in JOINTS.items():
            if r and n in (c, par): want |= disc(j, r)
        over = solid & (zof[np.maximum(lab, 0)] > Z.index(n)); pts = np.argwhere(m); dim = pts[lum[m] <= np.percentile(lum[m], 60)]
        for y, x in np.argwhere(want & over):
            if (n, NAMES[lab[y, x]]) in SLIDE: p[y, x] = body[y, x]; continue
            q = pts[np.abs(pts - (y, x)).sum(1).argmin()]; r = 2 * q - (y, x)
            if not (0 <= r[0] < H and 0 <= r[1] < W and m[r[0], r[1]] and lum[r[0], r[1]] <= np.percentile(lum[m], 75)):
                r = dim[(np.abs(dim - (y, x)).sum(1) + (x * 7 + y * 13) % 3).argmin()]
            p[y, x] = body[r[0], r[1]]
        parts[n] = p
    return lab, parts, left


def rest(parts: dict) -> np.ndarray:
    o = np.zeros((H, W, 4), np.uint8)
    for n in Z: o[parts[n][..., 3] > 0] = parts[n][parts[n][..., 3] > 0]
    return o


def load(src: Path) -> np.ndarray: return np.asarray(Image.open(src / "azkarn.png").convert("RGBA")).copy()


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); a = load(src); lab, parts, left = cut(a)
    off = np.abs(rest(parts).astype(int) - a).max(-1) > 0
    print("strays", len(left), left[:12], "| rest off", int(off.sum()), "px", [(int(x), int(y)) for y, x in np.argwhere(off)][:20])
    for n, p in parts.items(): Image.fromarray(p).save(out / f"{n}.png")
    hue = [(255, 90, 90), (90, 255, 90), (90, 140, 255), (255, 230, 80), (255, 90, 255), (80, 240, 240), (255, 160, 60), (170, 110, 255), (160, 255, 160), (255, 170, 200), (120, 200, 120), (200, 200, 90), (110, 170, 200), (230, 120, 120), (120, 120, 230), (200, 140, 90), (180, 180, 180), (250, 250, 250)]
    v = np.full((H, W, 3), 30.0); v[lab >= 0] = np.array(hue)[lab[lab >= 0]] * 0.55; v = np.where((a[..., 3:] > 0), v + a[..., :3] * 0.6, v).clip(0, 255).astype(np.uint8)
    Image.fromarray(v[20:124, 28:92]).resize((64 * 12, 104 * 12), 0).save(out / "_labels.png")
    x = y = 8; row = 0; s = Image.new("RGB", (1700, 1900), (96, 100, 116)); d = ImageDraw.Draw(s)
    for n in Z:
        ys, xs = np.nonzero(parts[n][..., 3]); im = Image.fromarray(parts[n][ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 7, im.height * 7), 0)
        if x + max(im.width, 80) > 1690: x, y, row = 8, y + row + 24, 0
        s.paste(im, (x, y + 14), im); d.text((x, y), n, fill="white"); x += max(im.width, 80) + 14; row = max(row, im.height)
    s.crop((0, 0, 1700, min(1900, y + row + 24))).save(out / "_layers.png")


if __name__ == "__main__":
    main()
