"""Veyrath's tail at full length (Death Claw and Tail Spike). The kit's tail is two short pieces that cannot reach the hero while he faces him, and he is never
turned; so for these blows one long drawn tail takes its place: the same dark hide, one unbroken piece whatever its curve, thinning to a bone blade. It is
made of short overlapping lengths with no ink between them, so no joint shows (the owner, 2026-12-23: one continuous tail, few spikes). A spec's "whip" =
five points (x, y) of the rig after the tail's root; the lengths share out the curve. Look at them: python -I veyrath_tail.py <out.png>"""
import math
import sys

import numpy as np
from PIL import Image

N = 30                                   # lengths, root to tip; then the blade
INK, D, M, L, H_ = (17, 15, 20), (36, 28, 36), (52, 41, 48), (70, 58, 64), (92, 78, 82)
B0, B1, B2 = (92, 66, 50), (160, 128, 92), (222, 200, 154)
VEIN, HOT = (132, 34, 120), (232, 96, 206)
NAMES = ["whip_%02d" % i for i in range(N)] + ["whip_spike"]
TAIL = ("tail_base", "tail_tip")
FOLD = (420, 495, 468, 516, 512, 510, 540, 508, 566, 520)      # the tail at rest


def thick(v: float) -> float:
    """Half the tail's thickness (cells) at v (0 root .. 1 blade)."""
    return 5.4 - 3.3 * v ** 0.85


def plate(i: int) -> tuple:
    """Length i: cells and its centre. It points along +x. Ink only along the two sides; the ends are bare, the next length runs over them."""
    w, H = 20, 15
    a = np.zeros((H, w, 4), np.uint8)
    yy, xx = np.mgrid[0:H, 0:w]
    x, y = xx + 0.5 - 7.0, yy + 0.5 - 7.5
    put = lambda m, c: a.__setitem__(m, (*c, 255))
    h = thick((i + np.clip(x, -6, 12) / 9.0) / N)
    ends = (x > -2.6 + (y / 6.0) ** 2 * 1.6) & (x < 7.6 - (y / 6.0) ** 2 * 1.6)
    put(ends & (np.abs(y) < h + 1), INK)
    body = ends & (np.abs(y) < h)
    put(body, M)
    put(body & (y > 0.36 * h), D); put(body & (y < -0.28 * h), L); put(body & (y < -0.62 * h) & (y > -h + 0.4), H_)
    put(body & (y > 0.62 * h) & ((xx + i) % 5 < 3), B0)                       # the brown belly of the kit's tail
    if i % 3 == 1 and i < 24: put((np.abs(x) < 1.1) & (y < -h + 0.2) & (y > -h - 1.6), INK); put((np.abs(x) < 0.6) & (y < -h + 0.2) & (y > -h - 0.9), L)      # a low scute now and then
    return a, (7.0, 7.5)


def spike() -> tuple:
    """The blade the tail ends in: a slim leaf that grows out of the hide, bone along its edges."""
    w, H = 30, 13
    a = np.zeros((H, w, 4), np.uint8)
    yy, xx = np.mgrid[0:H, 0:w]
    x, y = xx + 0.5 - 6.0, yy + 0.5 - 6.5
    put = lambda m, c: a.__setitem__(m, (*c, 255))
    h = np.interp(x, [-5, 0, 3, 7, 12, 19], [2.2, 2.1, 2.5, 3.5, 2.5, 0.35])
    put((x > -1.6) & (x < 20.4) & (np.abs(y) < h + 1), INK)
    body = (x > -1.6) & (x < 19) & (np.abs(y) < h)
    put(body, M); put(body & (y < -0.28 * h), L); put(body & (y > 0.36 * h), D)
    u = np.clip((x - 2) / 5, 0, 1)
    put(body & (np.abs(y) > h - 1.1 * u) & (x > 2.5), B1); put(body & (y < -h + 1.1 * u) & (x > 4), B2); put(body & (x > 13), B2); put(body & (x > 11) & (y > 0.4), B1)
    put(body & (np.abs(y) < 0.6) & (x > 1) & (x < 12), VEIN); put(body & (np.abs(y) < 0.6) & (x > 4) & (x < 10), HOT)
    return a, (6.0, 6.5)


def add(out_dir, parts: list, g: int, ground: tuple) -> list:
    for old in out_dir.glob("whip_*.png"): old.unlink()
    new = []
    for i, name in enumerate(NAMES):
        tex = name + ".png"
        a, (cx, cy) = plate(i) if name != "whip_spike" else spike()
        Image.fromarray(a, "RGBA").resize((a.shape[1] * g, a.shape[0] * g), 0).save(out_dir / tex)
        new.append({"name": name, "texture": tex, "z": 1, "parent": "", "pivot": list(ground), "origin": [ground[0] - cx * g, ground[1] - cy * g]})
    return new


def lay(root: tuple, pts: tuple, ground: tuple) -> dict:
    """The lengths' poses along a smooth curve from the tail's root through the five points."""
    P = [(root[0] - 34, root[1] - 14), root] + [      # it begins inside the hips, so its cut end never shows
        (pts[i], pts[i + 1]) for i in range(0, len(pts), 2)]
    Q = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1])] + P + [(2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]
    c = []
    for i in range(1, len(Q) - 2):
        a, b, d, e = (np.array(q, float) for q in Q[i - 1:i + 3])
        c += [0.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3) for u in np.linspace(0, 1, 40, endpoint=False)]
    c = np.array(c + [np.array(P[-1], float)])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    L_ = s[-1]
    tip = min(74.0, L_ * 0.3)           # the spike ends on the last point
    at = lambda v: (float(np.interp(v, s, c[:, 0])), float(np.interp(v, s, c[:, 1])))
    out = {}
    for i, n in enumerate(NAMES):
        v = (L_ - tip) * i / N
        (x, y), (x1, y1) = at(v), at(min(L_, v + (tip if n == "whip_spike" else 22.0)))      # aimed along its own chord, so a tight bend stays smooth
        out[n] = (x - ground[0], y - ground[1], math.degrees(math.atan2(y1 - y, x1 - x)))
    return out


def hide(anims: dict) -> None:
    for a in anims.values():
        have = {t["part"] for t in a["tracks"]}
        for h in NAMES:
            if h not in have: a["tracks"].append({"part": h, "keys": [[0.0, 0, 0, 0, 0, 0, "l"]]})


if __name__ == "__main__":
    s = Image.new("RGB", (1500, 480), (90, 96, 104)); x = 10
    for a, _ in [plate(k) for k in range(0, 30, 5)] + [spike()]:
        b = Image.fromarray(a, "RGBA").resize((a.shape[1] * 10, a.shape[0] * 10), 0); s.paste(b, (x, 10), b); x += b.width + 8
    s.save(sys.argv[1])
