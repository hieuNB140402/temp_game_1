"""The enemy's Break: a golden mirror stands behind it, cracks from the blow and flies apart (the owner, 2026-12-22: "hiệu ứng gương vỡ màu vàng phía sau
kẻ địch"). One sheet for every enemy and hero, 60 steps a second, native pixels, hard edges.
  0.00-0.10  the whole pane, a star where the blow lands, the cracks running out to the rim, the reflections sliding
  0.10-0.92  the shards tumble out and fall, each flashing as it turns to the light, and go out as they thin
Usage: python -I make_break_fx.py <out folder>   (out: assets/sprites/vfx/enemy_break)"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).absolute().parents[2] / "hero_aldric" / "fx"))
import smooth  # noqa: E402  (the sheet writer)

W, H, C = 220, 226, (110, 84)
N, HOLD = 56, 6
GOLD = [(84, 44, 12), (138, 80, 20), (190, 122, 30), (226, 164, 48), (247, 203, 84), (255, 231, 146), (255, 250, 222)]
GLASS = 205      # the panes let a little of the arena through, the edges and cracks do not
R = random.Random(41)


def rim(a):
    """The pane: a tall oval mirror, its edge a little ragged."""
    return 1 / math.sqrt((math.cos(a) / 40) ** 2 + (math.sin(a) / 47) ** 2)


def web():
    """Cells between jittered spokes and rings: small by the blow, long towards the rim."""
    n = 15
    sp = [math.tau * (i + R.uniform(-0.3, 0.3)) / n for i in range(n)]
    ring = [0.0, 0.17, 0.4, 0.68, 1.0]
    pt = [[None] * 5 for _ in range(n)]
    for i in range(n):
        for j, k in enumerate(ring):
            r = rim(sp[i]) * (k + (R.uniform(-0.06, 0.06) if 0 < j < 4 else R.uniform(-0.05, 0.03) if j else 0))
            a = sp[i] + (R.uniform(-0.05, 0.05) if 0 < j < 4 else 0)
            pt[i][j] = (r * math.cos(a), r * math.sin(a))
    cells = []
    for i in range(n):
        k = (i + 1) % n
        for j in range(4):
            q = [pt[i][j], pt[i][j + 1], pt[k][j + 1], pt[k][j]] if j else [pt[i][0], pt[i][1], pt[k][1]]
            if j >= 2 and R.random() < 0.6:          # long cells crack across once more
                cells += [([q[0], q[1], q[2]], j), ([q[0], q[2], q[3]], j)]
            else:
                cells.append((q, j))
    return cells


def glass(x, y):
    """The pane's own tone at a place: flat gold with slanting bands of reflected light."""
    b = (x + 0.55 * y + 200) % 38
    return 5 if b < 7 else 4 if b < 11 or 15 < b < 18 else 3 if y < 10 else 2


CELLS = []
for poly, j in web():
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    d = math.hypot(cx, cy) + 0.01
    sp = R.uniform(26, 62) + 24 * (d / 47)
    CELLS.append(dict(poly=[(p[0] - cx, p[1] - cy) for p in poly], c=(cx, cy), ring=j, v=(cx / d * sp + R.uniform(-8, 8), cy / d * sp * 0.8 - R.uniform(6, 34)), tone=glass(cx, cy) + R.choice((-1, 0, 0, 0, 1)),
                      spin=R.uniform(-4.5, 4.5), flip=R.uniform(5, 13), ph=R.uniform(-0.35, 0.35), ax=R.uniform(0, math.pi), life=R.uniform(0.5, 0.82), lag=0.03 * (d / 47) + R.uniform(0, 0.025)))


def shade(im, pts, tone, edge, light):
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=GOLD[max(0, min(6, tone))] + (GLASS,))
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    for i in range(n):                                # the sides that face the light (up, left) are bright, the others dark
        a, b = pts[i], pts[(i + 1) % n]
        nx, ny = (b[1] - a[1], a[0] - b[0]) if area > 0 else (a[1] - b[1], b[0] - a[0])
        d.line([a, b], fill=(GOLD[light] if nx * 0.5 + ny < 0 else GOLD[edge]) + (255,))


def frame(i):
    t = i / 60
    im = Image.new("RGBA", (W, H))
    if i < HOLD:                                      # the pane, whole: the first picture is held by the blow's hit-stop
        a = np.zeros((H, W, 4), np.uint8)
        m = Image.new("L", (W, H))
        for c in CELLS:
            ImageDraw.Draw(m).polygon([(C[0] + c["c"][0] + p[0], C[1] + c["c"][1] + p[1]) for p in c["poly"]], fill=255)
        ys, xs = np.nonzero(np.asarray(m))
        for y, x in zip(ys, xs):
            tn = glass(x - C[0] - 5 * i, y - C[1]) + (1 if i == 0 else 0)
            a[y, x] = GOLD[min(6, tn)] + (GLASS,)
        im = Image.fromarray(a, "RGBA")
        d = ImageDraw.Draw(im)
        for c in CELLS:                               # the cracks: bright, with their dark side a pixel under
            pts = [(C[0] + c["c"][0] + p[0], C[1] + c["c"][1] + p[1]) for p in c["poly"]]
            if c["ring"] <= 1 + i:                    # they run out to the rim
                d.line([(x + 1, y + 1) for x, y in pts + pts[:1]], fill=GOLD[0] + (255,))
        for c in CELLS:
            pts = [(C[0] + c["c"][0] + p[0], C[1] + c["c"][1] + p[1]) for p in c["poly"]]
            if c["ring"] <= 1 + i:
                d.line(pts + pts[:1], fill=GOLD[6] + (255,))
        s = (26, 20, 13, 7, 0, 0)[i]                  # the blow: a white star in the middle
        if s:
            for k in range(-2, 3):
                l = s * (1 - abs(k) / 3)
                d.line([(C[0] - l * 1.4, C[1] + k), (C[0] + l * 1.4, C[1] + k)], fill=GOLD[6] + (255,))
                d.line([(C[0] + k, C[1] - l * 1.7), (C[0] + k, C[1] + l * 1.7)], fill=GOLD[6] + (255,))
        return np.asarray(im).copy()
    order = sorted(CELLS, key=lambda c: c["ring"], reverse=True)
    for c in order:
        u = (i - HOLD) / 60 - c["lag"]
        if u > c["life"]:
            continue
        u = max(0.0, u)
        k = u / c["life"]
        e = (1 - math.exp(-3.2 * u)) / 3.2            # thrown hard, the air takes it; then it falls
        x, y = C[0] + c["c"][0] + c["v"][0] * 2.1 * e, C[1] + c["c"][1] + c["v"][1] * 2.1 * e + 105 * u * u
        f = math.cos(c["ph"] * min(1, u * 20) + c["flip"] * u)
        s = 1 - 0.72 * k ** 1.7
        ca, sa = math.cos(c["ax"]), math.sin(c["ax"])
        co, si = math.cos(c["spin"] * u), math.sin(c["spin"] * u)
        w = f if abs(f) > 0.14 else 0.14
        pts = []
        for px, py in c["poly"]:
            a, b = (px * ca + py * sa) * w, -px * sa + py * ca        # it turns about its own axis
            qx, qy = (a * ca - b * sa) * s, (a * sa + b * ca) * s
            pts.append((x + qx * co - qy * si, y + qx * si + qy * co))
        glint = abs(f) > 0.985 and u > 0.05
        tone = 6 if glint else c["tone"] + (1 if f > 0.6 else -1 if abs(f) < 0.4 else 0) - (1 if k > 0.75 else 0)
        shade(im, pts, tone, 0 if k < 0.8 else 1, 6 if k < 0.7 else 4)
    a = np.asarray(im).copy()
    rng = random.Random(7)                            # gold dust
    for _ in range(46):
        an, sp, life, l = rng.uniform(0, math.tau), rng.uniform(30, 92), rng.uniform(0.35, 0.8), rng.uniform(0, 0.06)
        u = (i - HOLD) / 60 - l
        if 0 < u < life:
            e = (1 - math.exp(-4 * u)) / 4
            x, y = int(C[0] + math.cos(an) * (8 + sp * 3.4 * e)), int(C[1] + math.sin(an) * (8 + sp * 3.2 * e) + 60 * u * u)
            if 0 <= x < W and 0 <= y < H:
                a[y, x] = GOLD[min(6, 2 + int(5 * (1 - u / life)))] + (255,)
    return a


if __name__ == "__main__":
    fr = [frame(i) for i in range(N)]
    smooth.write(Path(sys.argv[1]), "mirror", fr, C)
    print(len(fr), "frames, the last one", "not empty" if fr[-1][..., 3].any() else "empty")
