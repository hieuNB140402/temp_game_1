"""Cut the Sunpiercer into rig parts. Two pictures, two sets of parts on one rig: "s_" from the standing one, "d_" from the one at full draw. Every pixel goes to the first polygon that holds its centre; then each
part is carried on round its joints (JOIN), under or over its neighbours, so that no hole opens when a joint turns and the rest pose is still the owner's picture.
String and arrow are taken off and what they covered is painted in; the string comes back as one picture per step of the pull (d_str_0 .. 8), so it stays a crisp line one pixel wide.
Usage: python -I cut_parts.py <source dir> <out dir>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import matte  # noqa: E402

N = 128
POLY = {
    "s": [
        ("s_bow", [(16, 15), (33, 15), (33, 45), (39, 54), (39, 60), (35, 60.5), (35, 70), (16, 70)]),
        ("s_bow", [(37, 71), (50, 71), (50, 76), (52, 79), (52, 83), (50, 86.5), (50, 91), (37, 91)]),
        ("s_bow", [(60.9, 81.5), (65, 81.5), (67, 86), (68, 88.5), (71, 92), (71.9, 96.5), (70, 96.5), (66, 92), (60, 91), (60, 88.9)]),
        ("s_hand_l", [(35, 60), (41, 61.5), (46, 67), (44, 72), (35, 72)]),
        ("s_paul_l", [(49, 31), (55, 31), (57.1, 35), (56, 41), (48, 43)]),
        ("s_fore_l", [(41, 61.5), (39, 59), (45, 51), (48, 49.5), (50, 51), (55, 53), (55, 60), (50, 64), (46, 67)]),
        ("s_upper_l", [(48, 41), (56, 41), (55.6, 53), (50, 53), (48, 48)]),
        ("s_head", [(55, 12), (72, 12), (76, 25), (76, 28), (74, 30), (72.9, 31), (71, 33), (66, 35), (58, 35), (55.5, 31), (55.9, 26)]),
        ("s_paul_r", [(71, 41), (71, 34), (73, 30), (75, 28.5), (76, 26), (79, 26), (86, 31), (87, 46), (79, 46), (77, 43), (75, 41)]),
        ("s_hand_r", [(77, 68), (80, 67), (80, 69), (86.5, 69), (85, 76), (80, 80.5), (78, 80.5), (78, 77.5), (79, 76), (78.5, 73), (77, 71)]),
        ("s_fore_r", [(78, 55), (80, 53), (84, 50.5), (87, 47), (90, 52), (88, 61), (86, 69), (80, 69), (79.5, 60)]),
        ("s_upper_r", [(76, 42), (79, 46), (85, 46), (86, 49), (80, 60), (77, 57), (78, 50.5), (75.5, 47)]),
        ("s_foot_l", [(40, 111), (62, 111), (62, 126), (40, 126)]),
        ("s_shin_l", [(49, 88), (53, 86.5), (57, 90), (61, 91), (64, 97), (62, 111), (49, 111)]),
        ("s_flap_l", [(49, 77), (51, 69), (53, 62), (58, 62), (57, 68), (54.5, 72), (52, 77)]),
        ("s_flap_c", [(62, 66.5), (68.9, 66.5), (69, 77.2), (67.5, 77.2)]),
        ("s_flap_r", [(69, 69), (76, 65), (78, 68), (78.6, 77.4), (75, 77), (70, 72.5)]),
        ("s_thigh_l", [(50.5, 76), (54, 71), (62, 71), (63.5, 80), (61, 91), (57, 90), (53, 86.5), (50, 88)]),
        ("s_foot_r", [(77, 111), (92, 111), (92, 127), (77, 127)]),
        ("s_shin_r", [(71.5, 92.5), (74, 88), (76, 86.5), (79, 88.9), (82, 86), (85, 95), (85, 111), (77, 111), (71.5, 98)]),
        ("s_thigh_r", [(64.5, 77), (69, 77), (70, 73), (78, 77), (79.5, 88.9), (76, 86.5), (74, 88), (71, 93)]),
        ("s_pelvis", [(52, 60), (77, 60), (78, 68), (76, 74), (70, 78), (54, 78)]),
        ("s_torso", [(54, 28), (77, 28), (79, 61), (54, 61)]),
    ],
    "d": [
        ("d_hand_b", [(26, 37.5), (29, 36), (34.5, 36.5), (36, 39), (36, 48), (33, 49.5), (26, 49.5)]),
        ("d_bow", [(18, -1), (50, -1), (46, 11), (37, 22), (38, 34), (34.5, 36.5), (29, 36), (26, 37.5), (26, 44.5), (18, 44.5)]),
        ("d_bow", [(20, 44.4), (26, 44.4), (26, 49.5), (33, 49.5), (37, 50), (38.5, 59), (43, 65), (49, 85), (40, 85), (20, 70)]),
        ("d_fore_b", [(34.9, 39), (46, 41), (48, 45), (47, 51), (36, 49)]),
        ("d_hand_s", [(64.9, 38), (72, 37.5), (75, 39), (75, 44.4), (66, 45)]),
        ("d_head", [(52, 38.6), (55, 29), (60, 21), (72, 21), (79, 36), (76, 38), (72, 37.5), (66, 38.6)]),
        ("d_fore_s", [(75, 38), (79, 34), (83, 36), (92, 36), (98, 43), (92, 48.5), (81, 48.5), (81, 45), (75, 44.4)]),
        ("d_upper_b", [(46, 41), (52, 41.5), (55, 38.6), (62, 38.6), (64.5, 41), (62, 45.5), (60, 49.4), (47, 51), (48, 45)]),
        ("d_foot_l", [(34, 111), (57, 111), (57, 126), (34, 126)]),
        ("d_shin_l", [(43, 94), (48, 87), (50, 86.5), (51, 90), (54, 91), (60, 94), (59, 104), (56, 111), (43, 111)]),
        ("d_flap_l", [(53, 79), (56, 73), (61, 69), (68, 69), (66, 72), (59, 76)]),
        ("d_flap_c", [(74, 74), (76, 73.5), (80, 73.5), (80, 83.4), (78, 83.4)]),
        ("d_flap_r", [(80, 71), (86, 71), (94, 78), (94, 82), (86, 79.2), (80, 79.5)]),
        ("d_thigh_l", [(49.5, 88), (52, 79), (60, 73), (69, 70), (70, 84), (62, 89), (54, 93.5), (51, 90)]),
        ("d_foot_r", [(100, 115.5), (105, 111), (109, 107), (122, 118), (122, 127), (101, 127)]),
        ("d_shin_r", [(88, 95.5), (90, 88.5), (95, 87), (98, 90), (99, 97), (110, 109), (105, 111), (100, 115.5), (88, 103)]),
        ("d_thigh_r", [(70, 74), (80, 74), (86, 78), (95, 90), (90, 88.5), (88, 97), (70, 85)]),
        ("d_pelvis", [(59, 64.6), (72, 66), (80, 61), (84, 66), (86, 74), (80, 80), (62, 80)]),
        ("d_torso", [(57, 38), (84, 40), (81, 62), (72, 66), (60, 66)]),
    ],
}
# joint -> the two parts that meet there and how far (px) each is carried on round it
JOIN = [
    ((51, 43.5), {"s_upper_l": 4, "s_torso": 5}), ((51.5, 53), {"s_upper_l": 4, "s_fore_l": 4}), ((43, 64), {"s_fore_l": 3.4, "s_hand_l": 3.4}), ((79, 45), {"s_upper_r": 5, "s_torso": 5}), ((82, 54.5), {"s_upper_r": 4, "s_fore_r": 4}), ((83, 68.5), {"s_fore_r": 3, "s_hand_r": 3}),
    ((64, 33.5), {"s_head": 4, "s_torso": 6}), ((65, 60), {"s_torso": 8, "s_pelvis": 8}), ((57.5, 73), {"s_pelvis": 6, "s_thigh_l": 6}), ((72, 75), {"s_pelvis": 6, "s_thigh_r": 7}), ((55.5, 90.5), {"s_thigh_l": 5.2, "s_shin_l": 4.6}), ((76.5, 91), {"s_thigh_r": 5.2, "s_shin_r": 4.6}),
    ((55, 111), {"s_shin_l": 3.6, "s_foot_l": 3.6}), ((82, 111), {"s_shin_r": 3.6, "s_foot_r": 3.6}), ((55, 65), {"s_flap_l": 3}), ((66, 67), {"s_flap_c": 3}), ((73, 68), {"s_flap_r": 4}), ((52, 37), {"s_paul_l": 4}), ((76, 37), {"s_paul_r": 5}),
    ((58, 44.5), {"d_upper_b": 5, "d_torso": 5}), ((47, 46), {"d_upper_b": 4, "d_fore_b": 4}), ((35.5, 44), {"d_fore_b": 3.6, "d_hand_b": 3.6}), ((78, 44), {"d_torso": 5}), ((92, 42), {"d_fore_s": 3}), ((74.5, 41.5), {"d_fore_s": 3, "d_hand_s": 3}),
    ((67, 39), {"d_head": 7, "d_torso": 7}), ((71, 65), {"d_torso": 8, "d_pelvis": 8}), ((66, 76), {"d_pelvis": 7, "d_thigh_l": 6.5}), ((76, 77), {"d_pelvis": 7, "d_thigh_r": 7}), ((51.5, 91), {"d_thigh_l": 5.2, "d_shin_l": 4.6}), ((91, 92.5), {"d_thigh_r": 5.4, "d_shin_r": 4.8}),
    ((50, 111), {"d_shin_l": 3.6, "d_foot_l": 3.6}), ((105, 111.5), {"d_shin_r": 4, "d_foot_r": 4}), ((65, 70), {"d_flap_l": 3}), ((78, 74), {"d_flap_c": 3}), ((82, 74), {"d_flap_r": 3}),
]
TIPS = ((44.5, 9.0), (43.5, 70.0)); NOCK = (64.5, 40.5); REST_X, PULLS = 44.5, 9   # the string: its two ends, where it is at full draw, where it hangs at rest
ORDER_S = ["s_bow", "s_string_b", "s_thigh_r", "s_shin_r", "s_knee_r", "s_foot_r", "s_thigh_l", "s_shin_l", "s_knee_l", "s_foot_l", "s_pelvis", "s_flap_r", "s_flap_l", "s_flap_c", "s_torso", "s_head", "s_upper_r", "s_fore_r", "s_hand_r", "s_paul_r", "s_upper_l", "s_fore_l", "s_paul_l", "s_hand_l", "s_string_a"]
ORDER_D = ["d_thigh_r", "d_shin_r", "d_knee_r", "d_foot_r", "d_thigh_l", "d_shin_l", "d_knee_l", "d_foot_l", "d_pelvis", "d_flap_r", "d_flap_l", "d_flap_c", "d_torso", "d_head", "d_upper_b", "d_fore_b", "d_bow", "d_hand_b"] + ["d_str_%d" % i for i in range(PULLS)] + ["d_arrow", "d_upper_s", "d_paul_s", "d_fore_s", "d_hand_s"]


def mask(poly: list) -> np.ndarray:
    s = 10; im = Image.new("1", (N * s, N * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1); return np.asarray(im)[s // 2::s, s // 2::s]


yy, xx = np.mgrid[0:N, 0:N]


def near(a: tuple, b: tuple, r: float) -> np.ndarray:
    d = np.array(b) - a; L = np.hypot(*d); u = d / L; px, py = xx + 0.5 - a[0], yy + 0.5 - a[1]; s = px * u[0] + py * u[1]; return (np.abs(px * -u[1] + py * u[0]) <= r) & (s > -0.6) & (s < L + 0.6)


def hot(a: np.ndarray) -> np.ndarray: r, g, b = (a[..., i].astype(int) for i in range(3)); return (a[..., 3] > 0) & (r > 140) & (r - b > 70) & (g < r * 0.8)


def dim(a: np.ndarray) -> np.ndarray: return (a[..., 3] > 0) & (a[..., :3].max(-1) < 66)   # plain dark armour: all that may be carried on under a neighbour


def paint(a: np.ndarray, holes: np.ndarray, use: np.ndarray, dark: float = 1.0) -> None:
    """holes take the nearest pixel out of `use`."""
    i = ndimage.distance_transform_edt(~use, return_distances=False, return_indices=True); q = a[i[0], i[1]].astype(float); q[..., :3] *= dark; a[holes] = q[holes].astype(np.uint8)


def split(a: np.ndarray, k: str) -> tuple:
    """String and arrow off; what they covered of the body is painted in."""
    a = a.copy(); out = {}; on = a[..., 3] > 0
    if k == "s": line = near((31.0, 28.0), (53.0, 67.0), 1.25) & hot(a) & (yy >= 28); a1 = line; body = mask([(44, 50), (56, 50), (56, 62), (44, 62)])
    else:
        line = (near(TIPS[0], (65, 40), 1.35) | near((65, 41), TIPS[1], 1.35)) & hot(a) & (yy >= 10) & (yy < 70); shaft = (yy == 40) & (xx >= 17) & (xx <= 65) & on & ~((xx >= 20) & (xx < 27)); head = on & (xx < 19); knock = hot(a) & (xx >= 60) & (xx <= 66) & (yy >= 37) & (yy <= 43)
        arrow = np.zeros_like(a); arrow[head | shaft | knock] = a[head | shaft | knock]
        for x in range(17, 62): arrow[40, x] = a[40, x] if not 20 <= x < 27 else (178, 52, 36, 255)
        out["d_arrow"] = arrow; a1 = line | shaft | head | knock; body = mask([(26, 36), (62, 38), (58, 28), (67, 28), (68, 52), (56, 52), (26, 50)])
    s = np.zeros_like(a); s[line] = a[line]; out[k + "_string"] = s; a[a1] = 0; h = a1 & body & ~((k == 'd') & (yy == 40) & (xx >= 36) & (xx < 55)); use = dim(a); paint(a, h, use); return a, out


def label(a: np.ndarray, k: str) -> dict:
    left = a[..., 3] > 0; out: dict = {}
    for n, p in POLY[k]: m = mask(p) & left; left = left & ~m; out[n] = out.get(n, np.zeros((N, N), bool)) | m
    own = {n: np.argwhere(m) for n, m in out.items()}; lost = 0
    for y, x in np.argwhere(left): n = min(own, key=lambda q: np.abs(own[q] - (y, x)).sum(1).min()); out[n][y, x] = True; lost += 1
    print(k, "pixels outside every polygon", lost); return out


def bulk(pics: dict, art: np.ndarray) -> None:
    """The owner asked for more pixels at the shoulders: one yoke across the chest under both shoulder plates, so that no light falls between neck, chest and arm. The bow arm keeps its slim drawn outline and is only filled in at the armpit (he refused a thicker biceps)."""
    t = pics["s_torso"]; m = mask([(50, 35), (56, 30), (74, 29), (84, 33), (85, 47), (76, 51), (54, 51), (50, 47)]) & (t[..., 3] == 0) & (art[..., 3] > 0); paint(t, m, dim(t), 0.9)
    q = pics["s_upper_l"]; m = mask([(53, 40), (57.6, 38), (58, 46), (57.4, 51), (55.6, 54), (53, 54)]) & (q[..., 3] == 0); paint(q, m, dim(q), 0.9)
    f = pics["s_fore_l"]; m = mask([(50, 50), (55.6, 50), (55.6, 55), (53, 59), (50, 59)]) & (f[..., 3] == 0); paint(f, m, dim(f), 1.0)
    r = pics["s_upper_r"]; m = mask([(73, 38), (84, 36), (86, 44), (85, 50), (78, 50), (74, 46)]) & (r[..., 3] == 0) & (art[..., 3] > 0) & (pics["s_paul_r"][..., 3] > 0); paint(r, m, dim(r), 0.9)
    for n, poly in (("s_paul_l", [(50, 34), (57, 33), (58, 42), (50, 43)]), ("s_paul_r", [(71, 34), (83, 33), (85, 46), (78, 46), (72, 41)])): p = pics[n]; m = mask(poly) & (p[..., 3] == 0); paint(p, m, dim(p) | ((p[..., 3] > 0) & (p[..., 0] < 90)), 0.8)


# the knee plates: parts of their own that turn half as far as the shin, so that the plate stays on the point of the bent knee
KNEES = {"s_knee_l": ((55.5, 90.5), 6.2), "s_knee_r": ((76.5, 91.0), 6.2), "d_knee_l": ((51.5, 91.0), 6.4), "d_knee_r": ((91.0, 92.5), 6.4)}


def knee(pics: dict, n: str, c: tuple, r: float) -> None:
    """The plate comes off the shin; where it was the shin is plain and round."""
    sh = pics[n.replace("knee", "shin")]; d = np.hypot(xx + 0.5 - c[0], yy + 0.5 - c[1]); on = sh[..., 3] > 0; k, m = ndimage.label(on & (d < r) & (sh[..., 0] > 74) & (yy < c[1] + 4)), None; size = ndimage.sum(k[0] > 0, k[0], range(k[1] + 1)); m = k[0] == int(np.argmax(size)); m = ndimage.binary_dilation(m, np.ones((3, 3))) & on & (d < r + 1)
    q = np.zeros_like(sh); q[m] = sh[m]; pics[n] = q; paint(sh, m, dim(sh) & ~m, 1.0); sh[m & (d > 4.9)] = 0


def upper_arm() -> np.ndarray:
    """The upper arm that draws the string, from (79, 44) to (92, 42): the owner's picture hides it behind the forearm, so it is drawn here, round at both ends, three lames over the shoulder, light from above like the rest of him."""
    q = np.zeros((N, N, 4), np.uint8); A, B = np.array((79.0, 44.0)), np.array((92.0, 42.0)); L = np.hypot(*(B - A)); u = (B - A) / L; px, py = xx + 0.5 - A[0], yy + 0.5 - A[1]; t = px * u[0] + py * u[1]; w = -px * u[1] + py * u[0]; k = np.clip(t / L, 0, 1); R = 5.1 - 1.3 * k - 0.35 * np.sin(np.pi * k); d = np.hypot(t - np.clip(t, 0, L), w); m = d < R; v = w / R
    for lim, c in ((9, (31, 25, 29)), (0.62, (42, 34, 39)), (0.2, (56, 46, 51)), (-0.18, (74, 61, 66)), (-0.5, (92, 77, 80)), (-0.78, (58, 47, 52))): q[m & (v < lim)] = (*c, 255)
    q[m & (d > R - 0.95)] = (27, 21, 25, 255)
    b = t + 0.07 * w * w; q[m & (np.abs(b - 7.2) < 0.5) & (v < 0.3) & (d < R - 0.9)] = (84, 69, 72, 255); q[m & (np.abs(b - 8.2) < 0.5) & (d < R - 0.9)] = (34, 27, 31, 255)   # where the sleeve of plate ends
    for x, y, c in ((85, 43, (168, 42, 20)), (86, 43, (214, 84, 34)), (87, 42, (150, 36, 22))): q[y, x] = (*c, 255)
    return q


def shoulder() -> np.ndarray:
    """The shoulder plate of that arm: a dome over the joint in two lames, a hot crack in it; it hides where the arm leaves the chest."""
    q = np.zeros((N, N, 4), np.uint8); px, py = xx + 0.5 - 78.6, yy + 0.5 - 43.4; r = np.hypot(px / np.where(px > 0, 7.4, 6.0), py / 5.6); m = (r < 1) & (py < 4.6 + 0.12 * px); l = -0.45 * px / 6.6 - 0.9 * py / 5.6
    for lim, c in ((-9, (30, 23, 27)), (-0.15, (40, 32, 36)), (0.22, (52, 41, 46)), (0.52, (68, 54, 58)), (0.78, (96, 78, 78))): q[m & (l > lim)] = (*c, 255)
    e = py - 0.05 * px * px + 0.2; q[m & (np.abs(e) < 0.5)] = (78, 62, 65, 255); q[m & (np.abs(e - 1) < 0.5)] = (27, 20, 24, 255); q[m & ((r > 0.86) | (py > 3.6 + 0.12 * px))] = (25, 19, 23, 255)
    for x, y, c in ((77, 41, (150, 36, 22)), (78, 42, (214, 84, 34)), (79, 42, (168, 42, 20))): q[y, x] = (*c, 255)
    return q


def cut(src: Path) -> tuple:
    art, pics = {}, {}
    for k, f, order in (("s", "stand", ORDER_S), ("d", "draw", ORDER_D)):
        raw = np.asarray(Image.open(src / f"grid_{f}.png").convert("RGBA")).copy(); art[k] = raw; a, extra = split(raw, k); lab = label(a, k); rank = {n: i for i, n in enumerate(order)}
        for n, m in lab.items():
            p = np.zeros_like(a); p[m] = a[m]; grow = np.zeros((N, N), bool)
            for c, who in JOIN:
                if n in who: grow |= np.hypot(xx + 0.5 - c[0], yy + 0.5 - c[1]) <= who[n]
            grow &= ~m & (a[..., 3] > 0); under = np.zeros((N, N), bool)
            for o, q in lab.items():
                if rank[o] < rank[n]: under |= q
            fill = grow & ~under; paint(p, fill, m & dim(a), 0.85); p[grow & under] = a[grow & under]; pics[n] = p   # over a lower neighbour: that very pixel, so nothing changes at rest
        pics.update(extra)
    del pics["d_string"]
    # the standing bow behind the leg: the piece the thigh hides is lent by the other picture's bow, turned to lie on it
    b = pics["s_bow"]; d = pics["d_bow"]; A, B = (np.array((44.5, 9.0)), np.array((43.5, 70.0))), (np.array((31.0, 28.0)), np.array((62.5, 83.0))); u, v = A[1] - A[0], B[1] - B[0]; k = np.hypot(*v) / np.hypot(*u); t = np.arctan2(v[1], v[0]) - np.arctan2(u[1], u[0]); c, s = np.cos(-t) / k, np.sin(-t) / k
    px, py = xx + 0.5 - B[0][0], yy + 0.5 - B[0][1]; sx, sy = np.floor(A[0][0] + px * c - py * s).astype(int), np.floor(A[0][1] + px * s + py * c).astype(int); ok = (sx >= 0) & (sx < N) & (sy >= 0) & (sy < N); m = ok & (b[..., 3] == 0) & (art["s"][..., 3] > 0) & (yy > 62) & (yy < 94)
    q = np.zeros_like(b); q[ok] = d[sy[ok], sx[ok]]; m &= q[..., 3] > 0; b[m] = q[m]
    # and its string goes on down to the lower tip
    st = pics["s_string"]; m = near((52.0, 65.5), (62.5, 83.0), 0.62); st[m & (st[..., 3] == 0)] = (205, 78, 30, 255)
    pics["s_string_a"], pics["s_string_b"] = (np.where((k & (st[..., 3] > 0))[..., None], st, 0).astype(np.uint8) for k in (yy < 66, yy >= 66)); del pics["s_string"]   # over the forearm; behind the thigh
    bulk(pics, art['s'])
    m = (pics['s_fore_l'][..., 3] > 0) & (xx >= 54) & (yy >= 57); pics['s_torso'][m] = art['s'][m]; pics['s_fore_l'][m] = 0   # these belong to the waist
    for n in ('s_fore_l', 's_torso', 'd_fore_b'):   # no crumbs that would float beside a moving limb
        k_, c_ = ndimage.label(pics[n][..., 3] > 0, np.ones((3, 3))); size = ndimage.sum(pics[n][..., 3] > 0, k_, range(c_ + 1)); pics[n][size[k_] < 6] = 0
    # the string at each step of the pull
    for i in range(PULLS):
        nx = REST_X + (NOCK[0] - REST_X) * i / (PULLS - 1); im = Image.new("RGBA", (N, N)); dr = ImageDraw.Draw(im)
        for tip in TIPS: dr.line([(int(tip[0]), int(tip[1])), (int(nx), 40)], fill=(236, 118, 44, 255))
        p = np.asarray(im).copy(); m = p[..., 3] > 0; p[m & ((yy * 3 + xx) % 7 < 3)] = (252, 152, 74, 255); p[m & ((yy * 5 + xx) % 11 < 2)] = (206, 74, 34, 255); pics["d_str_%d" % i] = p
    pics["d_upper_s"] = upper_arm(); pics["d_paul_s"] = shoulder()
    h = pics["d_hand_s"]; ys, xs = np.nonzero(h[..., 3]); h[[ys.min(), ys.max()], xs.min()] = 0   # a fist, not a box
    for n, (c, r) in KNEES.items(): knee(pics, n, c, r)
    for n in pics: pics[n] = matte.grade(pics[n], art[n[0]]) if n != "d_arrow" and "_str" not in n else pics[n]
    return art, pics


def stack(pics: dict, order: list, pull: int = 8) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in order:
        if n.startswith("d_str_") and n != "d_str_%d" % pull: continue
        p = pics[n]; m = p[..., 3] > 0; o[m] = p[m]
    return o


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); art, pics = cut(src)
    for n, p in pics.items(): Image.fromarray(p).save(out / f"{n}.png")
    for k, order in (("s", ORDER_S), ("d", ORDER_D)):
        o = stack(pics, order); Image.fromarray(o).save(out / f"_stack_{k}.png"); m = np.abs(o.astype(int) - art[k]).max(-1) > 22; print("stack", k, "differs in", int(m.sum()), "px")
        Image.fromarray(np.where(m[..., None], np.array([255, 255, 0, 255], np.uint8), o // 2 + np.array([0, 0, 0, 128], np.uint8)).astype(np.uint8)).resize((1024, 1024), 0).save(out / f"_diff_{k}.png")
        names = [n for n in order if not n.startswith("d_str_") or n == "d_str_0"]; cell = 300; W = Image.new("RGB", (cell * 7, cell * -(-len(names) // 7)), (84, 96, 112)); d = ImageDraw.Draw(W)
        for i, n in enumerate(names):
            a = pics[n].astype(float); a[..., :3] = 255 * (a[..., :3] / 255) ** 0.65; im = Image.fromarray(a.astype(np.uint8)); bb = im.getbbox(); c = im.crop(bb); z = max(1, min(8, (cell - 40) // max(c.size))); c = c.resize((c.width * z, c.height * z), 0); x, y = (i % 7) * cell, (i // 7) * cell; W.paste(c, (x + (cell - c.width) // 2, y + 30 + (cell - 30 - c.height) // 2), c); d.text((x + 6, y + 6), n, fill=(255, 255, 160))
        W.save(out / f"_parts_{k}.png")


if __name__ == "__main__": main()
