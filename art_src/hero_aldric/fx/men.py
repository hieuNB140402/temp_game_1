"""Stills of the hero himself on his own pixel grid, for the host of Battlefield Warcry (host.py): cheering, then running. Reads the built rig.
Usage: python -I men.py <rig folder with rig.json>   -> men.npz, and unarmed.npz (no sword, no shield: guard, kneel, lift, haul, for hands that hold something else) beside this file (im: n x h x w x 4, his feet at (OX, GY))"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

R = Path(sys.argv[1]); r = json.loads((R / "rig.json").read_text()); P = {p["name"]: p for p in r["parts"]}; TEX = {n: Image.open(R / p["texture"]).convert("RGBA") for n, p in P.items()}
CLIP, POSES, ART = "skill_warcry", [0.24, 0.30, 0.36, 0.42, 0.53] + [0.60 + 0.02 * k for k in range(14)], 6.0
OX, GY, W, H = 58, 98, 116, 102                                                 # high enough for a lifted sword


def samp(keys, t):
    if t <= keys[0][0]: return keys[0][1:6]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: u = (t - a[0]) / max(1e-9, b[0] - a[0]); return [a[i] + (b[i] - a[i]) * u for i in range(1, 6)]
    return keys[-1][1:6]


def still(an, t, drop=()):
    tr = {q["part"]: samp(q["keys"], t) for q in an["tracks"]}; M = {}; K = r["scale"]

    def mat(n):
        if n not in M:
            p = P[n]; dx, dy, ro, sx, sy = tr.get(n, (0, 0, 0, 1, 1)); c, s = math.cos(math.radians(ro)), math.sin(math.radians(ro)); pp = P[p["parent"]]["pivot"] if p["parent"] else (0, 0)
            if n in r["hidden"] and n not in tr: sx = sy = 0
            M[n] = (mat(p["parent"]) if p["parent"] else np.eye(3)) @ np.array([[c * sx, -s * sy, p["pivot"][0] - pp[0] + dx], [s * sx, c * sy, p["pivot"][1] - pp[1] + dy], [0, 0, 1]])
        return M[n]
    hide = set(); z = {n: P[n]["z"] for n in P}
    for slot, al in r.get("swaps", {}).items():
        sh = slot
        for a, b in an.get("swap", {}).get(slot, []): sh = b if t + 1e-4 >= a else sh
        hide |= set(al) - {sh}
    for n, v in an.get("zt", {}).items():
        for a, b, q in v: z[n] = q if a <= t < b else z[n]
    gx, gy = (v / K for v in r["ground"]); out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); view = np.array([[ART, 0, gx - OX * ART], [0, ART, gy - GY * ART], [0, 0, 1.0]])                 # art px -> rig px
    for n in sorted((p["name"] for p in r["parts"]), key=lambda n: z[n]):
        if n in hide or n.startswith(drop) and drop: continue
        A = np.diag([K, K, 1]) @ mat(n)
        if abs(np.linalg.det(A)) < 1e-6: continue
        p = P[n]; I = np.linalg.inv(A @ np.array([[1, 0, p["origin"][0] - p["pivot"][0]], [0, 1, p["origin"][1] - p["pivot"][1]], [0, 0, 1]])) @ np.diag([K, K, 1]) @ view @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]])
        im = np.array(TEX[n].transform((W, H), Image.AFFINE, tuple(I[:2].ravel()), Image.NEAREST)); im[..., 3] = np.where(im[..., 3] > 127, 255, 0); out.alpha_composite(Image.fromarray(im))
    return np.array(out)


if __name__ == "__main__":
    S = np.stack([still(r["anims"][CLIP], t) for t in POSES]); np.savez_compressed(Path(__file__).resolve().parent / "men.npz", im=S, foot=(OX, GY), cheer=4, stoop=4, run=5)
    print("men", S.shape)
    BARE = dict(guard=("skill_ironwall", (1.05, 1.15, 1.25, 1.35)), kneel=("skill_quake", (0.56, 0.60)), lift=("skill_warcry", (0.24, 0.30, 0.36)), haul=("skill_collapse", (0.98, 1.10, 1.18, 1.22, 1.26, 1.34)))
    U = {k: np.stack([still(r["anims"][c], t, ("blade", "shield")) for t in ts]) for k, (c, ts) in BARE.items()}; np.savez_compressed(Path(__file__).resolve().parent / "unarmed.npz", foot=(OX, GY), **U)
