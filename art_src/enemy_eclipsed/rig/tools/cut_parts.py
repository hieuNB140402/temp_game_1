"""Cut the Eclipsed Knight into rig parts. The owner drew him four times on one 128 x 128 grid (../../source, pixelize.py): grid_up (claw raised), grid_down
(claw hanging) and grid_back (the eclipse and the cape alone), so what one picture hides another one shows: the body comes from "up", the hanging arm
from "down", the whole sun and the whole cape from "back". Every body pixel goes to the first polygon that holds its centre; then each part is carried on
under its neighbours (UNDER). grid_walk (the stride) gives a second pair of legs, seen from the side, for whenever he moves: stride() below. Each part goes on
under its neighbours so that no hole opens when a joint turns. The flames of the sword and of the sun are taken off: they are looped sheets.
Usage: python -I cut_parts.py <source dir> <out dir>   -> <part>.png on the 128 canvas, _labels.png, _stack_a.png, _stack_b.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
from matte import matte  # noqa: E402

N = 128
SUN = (64.0, 24.0, 16.6)   # centre and radius (art px) of the disc with its ring
CUT_UP = [
    ("hand", [(34, 79), (42, 79), (42.9, 84), (42, 89), (37, 89), (35.9, 86.5), (34, 84)]),
    ("sword", [(0, 78), (28, 78), (33, 79), (34, 86), (36, 87.5), (42, 88.5), (41, 84), (42, 80), (45, 76.5), (50, 76.5), (50, 81), (43, 86), (41, 98), (0, 118)]),
    ("arm_fore", [(35, 61.5), (40, 61.5), (46, 63.5), (50.5, 65), (50.5, 72), (45, 80), (34, 80), (34, 72)]),
    ("pauldron_l", [(39, 18), (57, 18), (63, 24), (63, 33), (60, 36), (57, 40), (55, 44), (51, 48), (47.5, 48), (45, 44.5), (42, 36), (39, 36)]),
    ("arm_upper", [(35, 36), (42, 36), (45, 44.5), (47.5, 48), (47, 56), (46, 59), (50, 66), (46, 64), (38, 62)]),
    ("foot_l", [(35, 114), (43, 113), (46, 109.5), (56.5, 109.5), (56.5, 122), (35, 122)]),
    ("shin_l", [(40, 89), (45, 88), (49, 89.5), (52, 91), (57, 93), (57, 110), (40, 110)]),
    ("thigh_l", [(43, 90), (47, 80), (54, 73), (59.5, 71), (60, 78), (59.5, 92), (57, 93), (52, 91), (49, 89.5)]),
    ("foot_r", [(88, 111), (92, 111.5), (97, 110), (104, 118), (104, 126), (88, 126)]),
    ("shin_r", [(79, 91), (84, 89.5), (89, 90), (97, 100), (97, 110), (92, 111.5), (89, 117), (79, 103)]),
    ("tabard", [(59, 80), (60.5, 73.5), (69, 73.5), (70.5, 80), (70.5, 104), (59, 104)]),
    ("thigh_r", [(69, 74), (72, 70), (78, 69), (82, 73), (89, 90), (84, 89.5), (79, 91), (81, 101), (70, 95)]),
    ("hand_b", [(83, 0), (112, 0), (112, 24), (104, 27), (92, 26), (83, 25)]),
    ("arm_b", [(92, 26), (104, 27), (112, 24), (112, 64), (90, 64), (89, 57), (88, 52), (89, 44)]),
    ("upper_b", [(79.5, 43), (85, 43), (89, 45), (89, 57.6), (79, 57.6), (80, 51)]),
    ("shoulder_b", [(66, 41), (70, 38), (76, 28), (81, 28), (86, 34), (88, 43), (89, 45), (79.5, 43), (80, 51), (77, 53.5), (66, 50)]),
    ("pelvis", [(56, 68), (62, 69), (78, 68), (79, 71), (72, 70), (69, 74), (60, 74), (59, 73), (54, 74)]),
    ("torso", [(44, 33), (90, 33), (90, 71), (44, 74)]),
]
CUT_DOWN = [
    ("hand_a", [(60, 95.5), (72, 94), (83, 94), (86, 100), (86, 124), (60, 124)]),
    ("arm_a", [(73, 95), (74, 76), (76, 62), (87.5, 62), (98.5, 62), (98.5, 72), (96, 81), (92, 86), (83, 95)]),
    ("shoulder_a", [(66, 41), (70, 38), (76, 34), (90, 33), (90, 37), (85, 42), (88.5, 48), (88.5, 62), (76, 63), (77, 55), (74, 55), (70, 50), (66, 48)]),
]
# the dark flames that stream from the hanging shoulder
WISPS = {"wisp_1": [(84, 34.5), (100, 34.5), (100, 45), (84, 45)], "wisp_2": [(88, 45), (112, 45), (112, 55), (88, 55)], "wisp_3": [(88, 55), (121, 55), (121, 68), (104, 68), (104, 75), (98, 75), (98, 62), (88, 62)]}
# the cape in three: the top, the rags and the long talon; the last two reach some way under the top
CAPES = {"cape": [(74, 55), (104, 55), (112, 74), (109, 84), (100, 88), (86, 92), (74, 92)], "rags": [(80, 84), (100, 80), (110, 76), (110, 98), (112, 112), (80, 112)],
         "talon": [(100, 68), (126, 68), (126, 112), (112, 112), (111, 97), (107, 84), (102, 76)],
         "cape_l": [(48, 62), (59, 62), (59, 78), (48, 78)], "cape_in": [(64, 86), (82, 86), (82, 104), (64, 104)]}
# hidden parts carried on: the areas (art px) where a part goes on under what lies over it
UNDER = {
    "arm_upper": [[(41, 34), (52, 36), (52, 50), (46, 58), (42, 52)], [(40, 58), (47, 57), (48, 67), (41, 67)]],
    "arm_fore": [[(40, 57), (47, 57), (49, 66), (40, 66)], [(35, 77), (42, 77), (42, 83), (35, 83)]],
    "pauldron_l": [[(45, 40), (55, 40), (54, 49), (46, 49)]],
    "torso": [[(46, 40), (60, 34), (78, 38), (84, 44), (82, 60), (78, 70), (56, 73), (50, 68)]],
    "pelvis": [[(54, 63), (77, 63), (80, 72), (77, 79), (57, 79), (53, 72)]],
    "thigh_l": [[(53, 70), (64, 68), (64, 84), (54, 84)], [(45, 87), (55, 87), (54, 97), (45, 96)]],
    "thigh_r": [[(68, 68), (80, 66), (80, 84), (69, 84)], [(79, 87), (88, 87), (90, 96), (81, 97)]],
    "shin_l": [[(44, 85), (55, 86), (55, 94), (44, 92)], [(46, 107), (55, 107), (55, 114), (47, 114)]],
    "shin_r": [[(79, 87), (87, 86), (89, 93), (80, 94)], [(89, 108), (96, 107), (97, 115), (90, 115)]],
    "foot_l": [[(47, 105), (55, 105), (55, 112), (47, 112)]],
    "foot_r": [[(89, 106), (96, 106), (97, 113), (90, 113)]],
    "tabard": [[(60, 70), (70, 70), (70, 76), (60, 76)]],
    "shoulder_a": [[(66, 40), (76, 40), (76, 53), (66, 50)]],
    "shoulder_b": [[(76, 42), (84, 42), (84, 52), (76, 52)]],
    "arm_a": [[(77, 55), (87, 55), (88, 64), (77, 64)], [(73, 92), (82, 92), (82, 99), (73, 99)]],
    "hand_a": [[(73, 90), (82, 90), (82, 97), (73, 97)]],
    "upper_b": [[(75, 45), (82, 45), (82, 56), (75, 56)], [(87, 47), (94, 47), (94, 57), (87, 57)]],
    "arm_b": [[(86, 47), (92, 45), (92, 57), (86, 57)], [(93, 22), (103, 22), (103, 28), (93, 28)]],
    "hand_b": [[(93, 24), (102, 24), (102, 30), (93, 30)]],
}
DARKEN = {"torso": 0.55, "pelvis": 0.6}   # what lies under the shoulder plates is in their shadow
Z_BACK = ["cape_l", "cape_in", "rags", "talon", "cape", "wisp_3", "wisp_2", "wisp_1", "sun"]
Z_BODY = ["sword", "hand", "arm_fore", "arm_upper", "foot_f", "thigh_f", "shin_f", "thigh_r", "shin_r", "foot_r", "pelvis", "tab_w", "hip_w", "foot_n", "thigh_n", "shin_n", "thigh_l", "shin_l", "foot_l", "tabard", "tabard_k", "torso", "pauldron_l"]
WALK = ["foot_f", "thigh_f", "shin_f", "tab_w", "hip_w", "foot_n", "thigh_n", "shin_n"]   # _n the near leg, _f the far one
Z_ARM_A, Z_ARM_B = ["arm_a", "hand_a", "shoulder_a"], ["upper_b", "arm_b", "hand_b", "shoulder_b"]


def mask(poly: list) -> np.ndarray:
    s = 10; im = Image.new("1", (N * s, N * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in poly], fill=1)
    return np.asarray(im)[s // 2::s, s // 2::s]


def load(src: Path, n: str) -> np.ndarray: return np.asarray(Image.open(src / f"grid_{n}.png").convert("RGBA")).copy()


def far(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (np.abs(a[..., :3].astype(int) - b[..., :3]).max(-1) > 22) | (b[..., 3] == 0)


def label(body: np.ndarray, polys: list) -> dict:
    left = body.copy(); out = {}
    for n, p in polys: out[n] = mask(p) & left; left &= ~out[n]
    return out, left


def clean_blade(p: np.ndarray) -> np.ndarray:
    """The flames off the sword: along the blade (from the guard to the point) each row across it is a strip of the owner's own clean steel."""
    q = np.zeros_like(p); a, b = np.array([34.5, 86.5]), np.array([3.0, 114.0]); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); L = np.linalg.norm(b - a)
    rgb = p[..., :3].astype(int); hot = (rgb[..., 0] > 100) & (rgb[..., 1] < rgb[..., 0] * 0.8) & (rgb[..., 0] - rgb[..., 2] > 42)
    yy, xx = np.mgrid[0:N, 0:N]; d = np.stack([xx + 0.5 - a[0], yy + 0.5 - a[1]], -1); s, w = d @ u, d @ v
    ok = (p[..., 3] > 0) & ~hot & (s > 2) & (s < L) & (np.abs(w) < 5.5)
    ys, xs = np.nonzero(ok)
    for y, x in np.argwhere((s >= 0) & (s <= L)):
        t = s[y, x]; half = 4.3 if t < L - 11 else 4.3 * (L + 0.6 - t) / 11.6
        if abs(w[y, x]) > half: continue
        if p[y, x, 3] and not hot[y, x]: q[y, x] = p[y, x]; continue
        if abs(w[y, x]) < 0.75 and t < L - 13: q[y, x] = (214, 74, 34, 255) if int(t) % 5 else (150, 30, 24, 255); continue   # the glowing groove
        k = np.argmin(np.abs(s[ys, xs] - t) * 0.35 + np.abs(w[ys, xs] - w[y, x]) * 1.6 + (np.sign(w[ys, xs]) != np.sign(w[y, x])) * 3); q[y, x] = p[ys[k], xs[k]]
    keep = (s < 0) & (p[..., 3] > 0) & ~(hot & (xx < 33)); q[keep] = p[keep]
    return q


BLADE = (np.array([34.5, 86.5]), np.array([-5.2, 121.2]))   # the new greatsword, from the guard to the point (the picture's own point is at 3, 114)
OFF = {"sword": (24, 4)}   # a part that leaves the 128 canvas lies this far in on a larger one


def forge() -> np.ndarray:
    """The owner found the drawn blade short and blunt (42 px, one width to the end, under its fire), so the sword is forged anew, in the picture's own steel: a long straight greatsword that narrows
    evenly into a keen point; the upper bevel takes the light, the lower one is in shadow; a black fuller with a crack of fire; a hooked iron guard with an ember in it, a wrapped grip, a pommel."""
    ox, oy = OFF["sword"]; q = np.zeros((N + 24, N + 24, 4), np.uint8); a, b = BLADE; L = np.linalg.norm(b - a); u = (b - a) / L; v = np.array([-u[1], u[0]]); v = -v if v[1] > 0 else v   # v: towards the upper edge
    yy, xx = np.mgrid[0:N + 24, 0:N + 24]; d = np.stack([xx - ox + 0.5 - a[0], yy - oy + 0.5 - a[1]], -1); s, w = d @ u, d @ v
    half = np.where(s < L - 19, 4.3 - 0.9 * np.clip(s / (L - 19), 0, 1), 3.4 * np.clip((L - s) / 19, 0, 1) ** 0.92); cut = np.floor(s); low = half - 1.2 * np.isin(cut, (18, 19, 33)) - 0.6 * np.isin(cut, (17, 20, 32, 34))
    def put(k, c): q[k] = (*c, 255)
    m = (s >= 0) & (s <= L) & (w <= half) & (w >= -low); grain = np.sin(s * 1.9 + w) + np.sin(s * 0.7 + 1) > 0.7
    put(m & (w >= 0), (98, 80, 98)); put(m & (w >= 0) & grain, (118, 98, 114)); put(m & (w < 0), (50, 35, 48)); put(m & (w < 0) & grain, (64, 44, 58))
    up = m & (w > half - 1.0); put(up, (156, 136, 146)); put(up & (s > L - 20), (212, 192, 192)); put(up & (s > L - 9), (246, 226, 214)); put(m & (w < -low + 0.9), (92, 28, 36)); put(m & (w < -low + 0.9) & (s > L - 16), (150, 42, 38))
    full = m & (np.abs(w + 0.2) < 1.35 - 0.5 * s / L) & (s > 1) & (s < L - 15); put(full, (16, 9, 15)); glow = np.sin(s * 0.42 + 0.5); crack = full & (np.abs(w + 0.2) < 0.5) & (glow > -0.35); put(crack, (206, 54, 28)); put(crack & (glow > 0.45), (255, 132, 58))
    # the guard: a bar square to the blade whose ends hook towards the point
    g = (s > -3.0) & (s <= 0.2) & (np.abs(w) < 8.4); put(g, (42, 32, 40)); put(g & (s > -0.9) & (w > -2), (108, 94, 104)); put(g & (s < -2.0), (24, 16, 22))
    hook = (np.abs(w) >= 6.6) & (np.abs(w) < 8.9) & (s > -2.2) & (s < 3.4 - 1.2 * np.abs(np.abs(w) - 6.9)); put(hook, (58, 44, 54)); put(hook & (s > 1.4), (150, 132, 138)); put(hook & (w < 0) & (s <= 1.4), (30, 20, 28))
    gem = np.hypot(s + 1.3, w) < 1.5; put(gem, (214, 52, 30)); put(np.hypot(s + 1.5, w - 0.5) < 0.75, (255, 170, 96))
    grip = (s <= -3.0) & (s > -15.5) & (np.abs(w) < 1.35); put(grip, (52, 34, 34)); put(grip & (np.floor(s * 0.5 + w * 0.4) % 2 == 0), (30, 18, 22)); pom = np.hypot(s + 16.4, w) < 2.0; put(pom, (62, 50, 58)); put(pom & (w > 0.6), (128, 112, 118))
    return q


def _solid(m: np.ndarray, least: int) -> np.ndarray:
    k, n = ndimage.label(m, np.ones((3, 3))); size = ndimage.sum(m, k, range(n + 1)); return m & (size[k] >= least)


def _fill(p: np.ndarray, m: np.ndarray, dark: float) -> None:
    """Paints the empty cells of m with the nearest pixel of the part itself, in shadow."""
    m = m & (p[..., 3] == 0)
    if not m.any(): return
    i = ndimage.distance_transform_edt(p[..., 3] == 0, return_distances=False, return_indices=True); q = p[i[0], i[1]].astype(float); q[..., :3] *= dark; p[m] = q[m].astype(np.uint8)


def _close(p: np.ndarray, where: np.ndarray) -> None:
    """No slots or pinholes in a limb: they gape when its joint turns."""
    a = np.pad(p[..., 3] > 0, 4); _fill(p, ndimage.binary_fill_holes(ndimage.binary_closing(a, np.ones((3, 3)), iterations=2))[4:-4, 4:-4] & where, 0.8)


def _elbow(p: np.ndarray) -> None:
    """The hanging arm's elbow, that the picture leaves in the black of the cape: solid flesh from the shoulder plates to the forearm, the forearm's own muscle mirrored up."""
    m = mask([(75.5, 60), (88, 58), (90, 66), (91, 74), (90, 82), (76.5, 84), (75, 76), (74.5, 68)]) & (p[..., 3] == 0)
    for y, x in np.argwhere(m):
        yy = min(94, round(2 * 79.5 - y)); xx = round(x - (yy - 80) * 0.42); q = p[yy, xx] if 0 <= xx < N and p[yy, xx, 3] else None
        if q is not None: p[y, x] = (*(q[:3] * (0.62 if x < 78 or x > 87 else 0.8)).astype(np.uint8), 255)
    _fill(p, m, 0.7)


STRIDE = {"thigh_n": [(56, 88), (58, 84), (62, 81), (66, 79), (70, 79.5), (71, 85), (69, 91), (66, 93.5), (59, 94.5), (57.5, 91)],
          "shin_n": [(49, 92), (53, 88), (56.5, 87), (58, 91), (59.5, 94.5), (63, 95), (63, 99), (61.5, 105), (57, 110.5), (54.5, 113), (54.5, 118), (50, 118), (46.5, 114.5), (46.5, 111), (49, 106)],
          "foot_n": [(33, 114), (46.5, 113), (50, 118), (54.5, 117), (54.5, 125), (33, 125)]}
WHIP, WKNEE, WANKLE = (68.0, 81.0), (56.0, 92.5), (50.5, 114.5)


def stride(w: np.ndarray, back: np.ndarray) -> dict:
    """The legs of the stride. The near one is the owner's front leg, carried on round at its joints. The far one is that same leg in the colours of his dark rear leg: the drawn one is
    foreshortened (15 px of shin for 23) and could not reach the ground in the rest of a step. hip_w: the plates and cloth over the hips, whole behind the near thigh; tab_w: the rags between the legs."""
    yy, xx = np.mgrid[0:N, 0:N]; on = (w[..., 3] > 0) & far(w, back); disc = lambda c, r: np.hypot(xx + 0.5 - c[0], yy + 0.5 - c[1]) <= r; out = {}; legs = np.zeros((N, N), bool)
    for n, poly in STRIDE.items(): p = np.zeros_like(w); m = mask(poly) & on & ~legs; legs |= m; p[m] = w[m]; out[n] = p
    _fill(out["thigh_n"], disc(WHIP, 6.2) | disc(WKNEE, 5.2), 0.75); _fill(out["shin_n"], disc((56.5, 93), 4.4), 0.8); _fill(out["foot_n"], disc(WANKLE, 3.6), 0.7); _close(out["thigh_n"], xx >= 0); _close(out["shin_n"], xx >= 0)
    h = np.zeros_like(w); m = mask([(53, 71), (60, 69), (79, 69), (82, 78), (85, 89), (78, 91), (70, 93), (60, 93), (53, 87)]) & on & ~legs; h[m] = w[m]; _fill(h, mask([(56, 70), (78, 69), (82, 80), (82, 88), (70, 92), (62, 91), (57, 85)]), 0.5); out["hip_w"] = h
    t = np.zeros_like(w); m = mask([(61, 90), (73, 90), (73, 105), (61, 105)]) & on & ~legs; t[m] = w[m]; _fill(t, mask([(62, 82), (72, 82), (72, 96), (63, 96)]), 0.7); out["tab_w"] = t
    for n in ("thigh", "shin", "foot"): p = out[n + "_n"].copy(); lum = p[..., :3].astype(float); g = lum.mean(-1, keepdims=True); p[..., :3] = np.clip((lum * 0.55 + g * 0.45) * np.array([0.56, 0.51, 0.54]) + np.array([7, 6, 8]), 0, 255); p[p[..., 3] == 0] = 0; out[n + "_f"] = p
    return out


def cut(src: Path) -> tuple:
    up, down, back = (load(src, n) for n in ("up", "down", "back"))
    yy, xx = np.mgrid[0:N, 0:N]; pics = {}
    body = (up[..., 3] > 0) & far(up, back)
    lab, left = label(body, CUT_UP)
    bd = (down[..., 3] > 0) & far(down, back)
    labd, _ = label(bd, CUT_DOWN)
    moved = ndimage.binary_closing((np.abs(up.astype(int) - down).max(-1) > 14), iterations=1)   # the leg behind the hanging arm is the same in both
    for n in ("arm_a", "hand_a"): labd[n] = _solid(labd[n] & moved, 40)
    for n in ("arm_b", "hand_b"): lab[n] = _solid(lab[n], 12)   # without the sparks in the air
    strays = np.argwhere(left & (xx < 100))
    own = {n: np.argwhere(m) for n, m in lab.items() if m.any()}
    red = lambda y, x: up[y, x, 0] > 120 and up[y, x, 1] < 90
    lost = []
    for y, x in strays:   # sparks in the air go; the rest joins the nearest part
        n = min(own, key=lambda k: np.abs(own[k] - (y, x)).sum(1).min()); dist = np.abs(own[n] - (y, x)).sum(1).min()
        if dist > 2 or (x > 100 and red(y, x)): lost.append((int(x), int(y))); continue
        lab[n][y, x] = True
    for n, poly in WISPS.items(): labd[n] = mask(poly) & bd & ~labd["shoulder_a"] & ~labd["arm_a"]
    rank = {n: i for i, n in enumerate(ORDER_A[:-1] + Z_ARM_B + ["pauldron_l"])}
    def below(part: str, y: int, x: int, is_up: bool) -> bool: return any(m[y, x] and rank[n] < rank[part] for n, m in ({} if is_up else labd).items()) or any(m[y, x] and rank[n] < rank[part] for n, m in lab.items() if is_up or n not in Z_ARM_B)
    rng = np.random.default_rng(5)
    for part, m, art in [(n, m, up) for n, m in lab.items()] + [(n, m, down) for n, m in labd.items()]:
        p = np.zeros_like(up); p[m] = art[m]
        if part == "sword": pics[part] = clean_blade(p); continue
        pts = np.argwhere(m); lum = art[..., :3].astype(int).sum(2)
        for poly in UNDER.get(part, []):
            for y, x in np.argwhere(mask(poly) & (p[..., 3] == 0)):
                if below(part, y, x, art is up):   # it would hide a neighbour that shows here: carry that very pixel, so that the rest pose is the owner's picture
                    p[y, x] = art[y, x]; continue
                if art[y, x, 3] == 0: continue   # never outside the figure
                d = np.abs(pts - (y, x)).sum(1); q = pts[d.argmin()]; r = 2 * q - (y, x)
                if not (0 <= r[0] < N and 0 <= r[1] < N and m[r[0], r[1]] and lum[r[0], r[1]] < 330):
                    near = pts[(d < d.min() + 7) & (lum[pts[:, 0], pts[:, 1]] < 250)]
                    if not len(near): near = pts[(d < d.min() + 12)]
                    r = near[rng.integers(len(near))]
                c = art[r[0], r[1]].astype(float); c[:3] *= DARKEN.get(part, 0.82); p[y, x] = c.astype(np.uint8)
        pics[part] = p
    _elbow(pics["arm_a"])
    for n in ("arm_a", "shoulder_a", "arm_b", "upper_b", "thigh_l", "thigh_r", "shin_l", "shin_r", "arm_upper", "arm_fore", "pelvis", "foot_r"): _close(pics[n], {"arm_a": xx < 91, "arm_b": xx < 101, "arm_upper": yy > 50, "shoulder_a": yy > 50}.get(n, xx >= 0))   # not between the thorns
    t = pics["tabard"]; k = np.zeros_like(t); k[:86] = t[:86]; k[86:N - 11] = t[97:]; pics["tabard_k"] = k   # the loincloth when he kneels: gathered, so that it ends on the stones
    on = back[..., 3] > 0
    r = np.hypot(xx + 0.5 - SUN[0], yy + 0.5 - SUN[1]); sun = np.zeros_like(back); m = on & (r <= SUN[2]) & (yy < 45); sun[m] = back[m]; pics["sun"] = sun
    for n, poly in CAPES.items(): p = np.zeros_like(back); m = mask(poly) & on; p[m] = back[m]; pics[n] = p
    # behind the loincloth and the thighs the pictures show nothing: dark cloth hangs there, or the stones shine through beside the loincloth when the hips move
    c = pics["cape_in"]; hem = 93.5 + 2.6 * np.sin(xx * 1.9) + 1.4 * np.sin(xx * 0.8 + 1); m = mask([(53, 70), (82, 70), (86, 86), (84, 98), (74, 98), (60, 98), (55, 86)]) & (yy < hem) & (c[..., 3] == 0)
    c[m] = (26, 19, 26, 255); c[m & ((xx + (yy // 5)) % 6 < 2)] = (36, 25, 32, 255); c[m & ((xx + (yy // 7)) % 9 == 4)] = (52, 28, 32, 255)
    _fill(pics["cape"], mask([(80, 48), (92, 50), (99, 58), (101, 66), (88, 68), (78, 62)]), 0.7)   # and under the shoulder's dark flames
    pics.update(stride(load(src, "walk"), back))
    pics["sword"] = forge()
    pics = {n: p if n == "sun" else matte(p) for n, p in pics.items()}   # old iron, no shine
    return {"up": up, "down": down, "back": back}, lab, labd, pics, lost


def stack(pics: dict, order: list) -> np.ndarray:
    o = np.zeros((N, N, 4), np.uint8)
    for n in order:
        if n == "tabard_k" or n in WALK: continue
        p = pics[n]; ox, oy = OFF.get(n, (0, 0)); p = p[oy:oy + N, ox:ox + N]; m = p[..., 3] > 0; o[m] = p[m]
    return o


ORDER_A = Z_BACK + Z_BODY[:-2] + ["torso"] + Z_ARM_A + ["pauldron_l"]
ORDER_B = [z for z in Z_BACK if not z.startswith("wisp")] + Z_BODY[:-2] + ["torso"] + Z_ARM_B + ["pauldron_l"]


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    art, lab, labd, pics, lost = cut(src); print("sparks dropped", len(lost))
    for n, p in pics.items(): Image.fromarray(p).save(out / f"{n}.png"); print(n, int((p[..., 3] > 0).sum()), end=" | ")
    a, b = stack(pics, ORDER_A), stack(pics, ORDER_B); Image.fromarray(a).save(out / "_stack_a.png"); Image.fromarray(b).save(out / "_stack_b.png")
    for q, ref, n in ((a, art["down"], "a"), (b, art["up"], "b")):
        m = (np.abs(q.astype(int) - ref).max(-1) > 22); m[mask(CUT_UP[1][1])] = False; print("\nstack", n, "differs from the owner's picture in", int(m.sum()), "px")
        Image.fromarray(np.where(m[..., None], np.array([255, 255, 0, 255], np.uint8), q // 2 + np.array([0, 0, 0, 128], np.uint8)).astype(np.uint8)).resize((1024, 1024), 0).save(out / f"_diff_{n}.png")
    hue = np.random.default_rng(3).integers(60, 255, (40, 3)); v = np.zeros((N, 2 * N, 3), np.uint8) + 25
    for i, (n, m) in enumerate(lab.items()): v[:, :N][m] = (hue[i] * 0.6 + np.minimum(255, art["up"][m][:, :3] * 1.6) * 0.4)
    for i, (n, m) in enumerate(labd.items()): v[:, N:][m] = (hue[i + 20] * 0.6 + np.minimum(255, art["down"][m][:, :3] * 1.6) * 0.4)
    Image.fromarray(v).resize((2 * N * 8, N * 8), 0).save(out / "_labels.png")


if __name__ == "__main__": main()
