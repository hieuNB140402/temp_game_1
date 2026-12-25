"""The gate the Gargoyle Spearman guards, 60 fps: python -I gate.py <out dir>   (the clip "enter" in rig/tools/wip/attacks.py walks him out of it)
  gate_waits   the gate with its bars up and the dark in it: it stands there while the hero comes in (one picture)
  gate         the bars fall behind him and strike the threshold, dust; then the dark in the gate rises over the stones and takes them (behind him)
  gate_dark    the dark he comes out of: over him, only inside the opening, thinning as he steps clear
Pivot = the ground in the middle of the gate."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[2] / "enemy_gargoyle" / "fx"))
from fxkit import Frame, save  # noqa: E402

OUT = Path(sys.argv[1])
W, H, PX, PY = 104, 104, 52.0, 96.0
HALF, TOP, WALL = 23, 62, 10          # the opening: half its width, its height to the crown of the arch; the pillars
SLAM, GO, SECS = 0.70, 0.98, 1.5
S = [(30, 32, 38), (52, 56, 62), (78, 82, 86), (108, 110, 110)]       # stone, dark to lit
IRON = [(26, 24, 28), (62, 58, 60), (104, 98, 94)]
VOID = [(8, 8, 12), (18, 18, 26), (30, 31, 42)]
DUST = [(74, 72, 76), (110, 106, 106), (150, 144, 140)]
r = np.random.default_rng(8)
yy, xx = np.mgrid[0:H, 0:W]
X, Y = xx + 0.5 - PX, PY - yy - 0.5        # right of the middle, up from the ground
NOISE = r.uniform(0, 1, (H, W))
SPRING = TOP - 20                          # the arch begins here


def inside(grow: float = 0.0) -> np.ndarray:
    """The pointed opening, wider by grow."""
    h = HALF + grow
    R = (h * h + (TOP + grow - SPRING) ** 2) / (2 * h)
    c = h - R
    arch = (Y >= SPRING) & ((np.abs(X) - c) ** 2 + (Y - SPRING) ** 2 <= R * R)
    return ((Y >= 0) & (Y < SPRING) & (np.abs(X) < h)) | arch


HOLE = inside()
FRAME = inside(WALL) & ~HOLE


def stones() -> np.ndarray:
    a = np.zeros((H, W, 4), np.uint8)
    ragged = FRAME & ~((Y > TOP + 2) & (X > 9) & (Y > TOP + 12 - (X - 9) * 0.9)) # a broken shoulder
    course = np.where(Y < SPRING, np.floor(Y / 8), 50 + np.floor((np.arctan2(Y - SPRING + 6, X) * 24 + 90) / 7)).astype(int)
    seam = np.zeros((H, W), bool)
    seam[1:, :] |= course[1:, :] != course[:-1, :]
    seam[:, 1:] |= course[:, 1:] != course[:, :-1]
    tone = np.array([[1, 2, 2, 1, 2][(c * 7 + int(x > 0) * 3) % 5] for c, x in zip(course.ravel(), X.ravel())]).reshape(H, W)
    for i in range(4): a[ragged & (tone == i)] = (*S[i], 255)
    up = np.zeros((H, W), bool); up[1:, :] = seam[:-1, :] & ragged[:-1, :]
    a[ragged & up & (NOISE > 0.25)] = (*S[3], 255)
    a[ragged & seam] = (*S[0], 255)
    a[ragged & (NOISE < 0.05)] = (*S[1], 255)
    out = np.zeros((H, W), bool)
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): out |= np.roll(ragged, d, ax)
    left = ragged & ~np.roll(ragged, 1, 1)
    a[left] = (*S[3], 255)                                              # the light comes from the left
    a[out & ~ragged & ~HOLE & (Y > -1)] = (12, 11, 18, 255)
    a[HOLE & ~np.roll(HOLE, 1, 1)] = (*S[0], 255)
    sill = (Y < 0) & (Y > -3) & (np.abs(X) < HALF + WALL + 3)
    a[sill] = (*S[2], 255); a[sill & (Y > -1)] = (*S[3], 255); a[sill & (Y < -2)] = (*S[0], 255)
    return a


def bars(low: float) -> np.ndarray:
    """The portcullis with its points `low` cells above the threshold."""
    a = np.zeros((H, W, 4), np.uint8)
    v = Y - low
    col = np.floor((X + HALF + 1) / 7.0)
    d = np.abs((X + HALF + 1) - (col * 7 + 3.5))
    post = (d < 1.5) & (v >= 3) | (d < 1.5 * np.clip(v / 3.0, 0, 1)) & (v >= 0) & (v < 3)
    beam = (np.abs(((v - 9) % 13)) < 2) & (v > 7)
    a[(post | beam) & HOLE] = (*IRON[1], 255)
    a[post & HOLE & ((X + HALF + 1) - (col * 7 + 3.5) < -0.5)] = (*IRON[2], 255)
    a[beam & HOLE & (((v - 9) % 13) >= 1)] = (*IRON[2], 255)
    a[beam & post & HOLE & (d < 0.8)] = (*IRON[0], 255)
    return a


STONES = stones()


def paste(f: Frame, a: np.ndarray, m=None) -> None:
    k = a[..., 3] > 0
    if m is not None: k &= m
    f.a[k] = a[k]


def void(f: Frame, t: float) -> None:
    f.put(HOLE, VOID[0])
    f.put(HOLE & (Y < 9 + 2 * np.sin(X * 0.4 + t * 3)) & (NOISE > 0.45), VOID[1])


UP = TOP - 8.0                              # raised, only the points show under the arch
BLOW = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(2.0, 4.6), r.uniform(0, 0.06), r.uniform(0.28, 0.46)) for _ in range(24)]
CHIPS = [(r.uniform(-1, 1) * HALF, r.uniform(-60, 60), r.uniform(50, 120)) for _ in range(12)]


def waits() -> Frame:
    f = Frame(W, H)
    void(f, 0.0); paste(f, bars(UP)); paste(f, STONES)
    return f


def gate() -> list:
    fr = []
    for k in range(int(SECS * 60)):
        t = k / 60
        f = Frame(W, H)
        void(f, t)
        fall = SLAM - 0.17
        low = UP if t < fall else max(0.0, UP * (1 - ((t - fall) / 0.17) ** 2)) if t < SLAM else [2.0, 2.6, 1.6, 0.6][min(3, int((t - SLAM) * 40))] if t < SLAM + 0.09 else 0.0
        paste(f, bars(low)); paste(f, STONES)
        q = t - SLAM
        if q >= 0:
            for n, c in enumerate(DUST):
                for sx, up, R, t0, life in BLOW:
                    u = (q - t0) / life
                    if not 0 < u < 1: continue
                    rad = R * (0.5 + 0.6 * min(1.0, u * 4)) - n * 1.3
                    if rad < 0.6: continue
                    e = 1 - (1 - u) ** 2.4
                    x, y = PX + sx * (10 + 30 * e), PY - 1.5 - up * 8 * (0.4 + e) - n * 0.7
                    f.put(((f.x - x) ** 2 + ((f.y - y) / 0.7) ** 2 <= rad * rad) & (NOISE > u * 1.25 - 0.3), c)
            for x, vx, vy in CHIPS:
                y = vy * q - 260 * q * q
                if y > 0 and q < 0.5: f.put((np.abs(X - x - vx * q) < 0.8) & (np.abs(Y - y) < 0.8), S[3])
        if t > GO:      # the dark rises out of the threshold and the stones go down into it
            u = (t - GO) / (SECS - GO)
            edge = -6 + (TOP + WALL + 14) * u * u * (3 - 2 * u) + 3 * np.sin(X * 0.33 + 2) + 2 * np.sin(X * 0.9 + t * 6)
            on = f.a[..., 3] > 0
            f.put(on & (Y < edge + 7), VOID[0])
            f.put(on & (Y < edge + 7) & (Y > edge + 4) & (NOISE > 0.4), VOID[2])
            f.put(Y < edge - 5 * NOISE, (0, 0, 0), 0)
        fr.append(f)
    return fr


def dark() -> list:
    """It draws back from the side he steps to, in lumps, never in single specks; the raised points of the bars stay in sight."""
    lump = np.zeros((H, W))
    for _ in range(90): lump = np.maximum(lump, 1 - np.hypot(X - r.uniform(-HALF, HALF), (Y - r.uniform(0, TOP)) * 0.8) / r.uniform(4, 9))
    reach = (X + HALF) / (2 * HALF) * 0.62 + (1 - Y / TOP) * 0.14 + lump * 0.24
    teeth = bars(UP)[..., 3] > 0
    fr = []
    for k in range(24):
        f = Frame(W, H)
        u = max(0.0, (k / 60 - 0.09) / 0.27) * 1.08
        m = HOLE & ~teeth & (reach > u)
        f.put(m, VOID[0])
        if u > 0: f.put(m & (reach < u + 0.045), VOID[1])
        fr.append(f)
    return fr


save(OUT, "gate_waits", [waits()], 10.0, (PX, PY), True)
save(OUT, "gate", gate(), 60.0, (PX, PY))
save(OUT, "gate_dark", dark(), 60.0, (PX, PY))
