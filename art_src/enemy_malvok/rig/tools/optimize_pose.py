"""Fit the rest pose's world angles (and the root) to landmarks read off full.png, so the skeleton stands like the reference. Prints the angles."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).parent))
import skeleton as sk  # noqa: E402

W = Path(sys.argv[1])
cl = sk.load_cleaver(W)
# landmark: (part, local point or "pos" or "tip", target full px, weight)
LM = [
    ("head", (270, 5), (990, 180), 1.0), ("head", (120, 250), (760, 572), 2.0),
    ("cleaver", "pos", (642, 1282), 2.0), ("cleaver", "tip", (64, 1584), 1.0),
    ("foot_l", (40, 150), (760, 1880), 2.0), ("shin_l", (40, 40), (815, 1407), 0.6),
    ("foot_r", (70, 158), (1530, 1880), 2.0), ("shin_r", (60, 44), (1507, 1478), 0.6),
    ("tail_mid", (24, 40), (1640, 1470), 0.5), ("tail_tip", (16, 126), (1769, 1550), 0.6), ("tail_tip", (230, 130), (1800, 1760), 1.0),
    ("claw_r", (60, 150), (1300, 1300), 1.0), ("cape", (430, 440), (1880, 1060), 0.6), ("cape", (40, 440), (1500, 1200), 0.3),
]
FREE = ["torso", "head", "pauldron_r", "fore_r", "claw_r", "arm_l", "fore_l", "claw_l", "cleaver", "thigh_l", "shin_l", "thigh_r", "shin_r",
        "tail_base", "tail_mid", "tail_tip", "cape"]
base = {k: list(v) for k, v in sk.PARTS.items()}
x0 = np.array([base[n][3] for n in FREE] + list(sk.ROOT_POS), float)


def parts_from(x):
    p = {k: tuple(v) for k, v in base.items()}
    for i, n in enumerate(FREE):
        v = list(p[n]); v[3] = float(x[i]); p[n] = tuple(v)
    return p, (float(x[-2]), float(x[-1]))


def cost(x):
    parts, root = parts_from(x)
    tr = sk.solve(W, parts, root)
    e = 0.0
    for name, loc, tgt, w in LM:
        if loc == "pos":
            p = tr[name]["pos"]
        elif loc == "tip":
            p = sk.world_point(tr, name, cl["tip"])
        else:
            p = sk.world_point(tr, name, loc)
        e += w * ((p[0] - tgt[0]) ** 2 + (p[1] - tgt[1]) ** 2)
    # stay near the hand-set angles; the cleaver keeps its full.png angle; the feet stay flat (fixed in PARTS)
    reg = sum((x[i] - x0[i]) ** 2 for i in range(len(FREE))) * 6.0 + (x[FREE.index("cleaver")] ** 2) * 400.0
    return e + reg


r = minimize(cost, x0, method="Powell", options={"maxiter": 20000, "xtol": 0.05, "ftol": 1e-3})
parts, root = parts_from(r.x)
print("cost", round(cost(x0)), "->", round(r.fun))
print("ROOT_POS =", tuple(round(v) for v in root))
for n in FREE:
    print(f"  {n}: {round(parts[n][3], 1)}")
