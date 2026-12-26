"""Two Nights: the sun he bought, in gold, and the moon, in silver, where king_nights.place puts them: two bodies of liquid metal that lose a rope of it behind them. python -I nights.py <out dir>.
One run of time (0 = the first blow) cut into sheets nights_1..6, each a layer behind the hero (_b) and one before him (_f). The end of a sheet stands still and drips on for HOLD s: a parry may hold the next blow back
("until": "relay" in wire.py). The last blow shuts both on him: a shell of half gold, half silver, that sets, cracks and comes down. nights_bite: silver on him. Pivot: the hero's place on the floor; the hero's pixel."""
import copy
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import aurum as au  # noqa: E402
from aurum import Gold  # noqa: E402
from kit import save  # noqa: E402
import grasp  # noqa: E402
import king_nights as kn  # noqa: E402
import king_pose  # noqa: E402
from king_solve import solve  # noqa: E402

_RIG = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]})
W, H, CX, CY = 240, 135, 66, 124; HOLD = 0.45
G = kn.GAPS; LEAD = (1.60, 0.30, 0.22, 0.18, 0.30, 0.26); END = G[5] + 0.95; CUT = [G[k] - LEAD[k] for k in range(6)] + [END]
BLOWS = {"sun": (0, 2, 5), "moon": (1, 3, 4, 5)}
SIL = np.array([(12, 12, 20), (30, 32, 52), (60, 64, 96), (106, 114, 152), (160, 170, 204), (212, 220, 242), (250, 252, 255)], np.uint8)      # aurum.TONES in silver
smooth = grasp.smooth


def spot(who: str, t: float) -> tuple: x, y, z = kn.place(_RIG, solve, who, t); return CX + x, CY + y, z


def size(who: str, t: float) -> float:
    r = 8.4 * smooth(-1.55, -1.25, t) if who == "sun" else 7.6 * smooth(-1.12, -0.95, t)
    return 0.0 if t >= G[5] else r


def silver(a):
    """the same picture, poured in silver"""
    o = a.copy()
    for c, d in zip(au.PAL, SIL): o[(a[..., :3] == c[:3]).all(-1) & (a[..., 3] > 0), :3] = d
    return o


def burn(who: str) -> tuple:
    """-> frames, tails: [(picture, depth)]; tails[k] = the end of sheet k standing still"""
    sunny = who == "sun"; seed = 7 if sunny else 9; g = Gold(-CX, W - CX, H + 40, seed=seed, cool=1.5, g=620, soak=9); g.old = 0.0

    def tick(g, t, old, still=False):
        x, y, z = spot(who, t); R = size(who, t); vx, vy = ((x - old[0]) * 60, (y - old[1]) * 60) if old else (0.0, 0.0); fast = math.hypot(vx, vy); r = g.rng
        if R > 2 and t < G[5] - 0.005:
            if fast > 90 and not still:      # a rope of it, torn off behind
                n = max(1, int(fast / 60 / 2.2)); wd = 1.3 + 1.5 * min(1.0, fast / 900)
                for i in range(n): u = i / n; g.blob(old[0] + (x - old[0]) * u - CX + r.normal(0, 0.8), CY - (old[1] + (y - old[1]) * u) + r.normal(0, 0.8), wd, wd, (vx * 0.22 + r.normal(0, 16), -vy * 0.22 + r.normal(0, 16)), n=3)
            elif r.random() < 0.13: g.blob(x - CX + r.uniform(-0.5, 0.5) * R, CY - y - R * 0.95, 1.1, 1.7, (0, -12), n=5)      # at rest it drips
        if not still:
            for j in BLOWS[who]:
                if j < 5 and G[j] - 0.004 <= t < G[j] + 0.045:      # through him: what splashes goes on ahead, and round him
                    nx, ny, _ = spot(who, G[j] + 0.05); a0 = math.atan2(-(ny - (CY - 32)), nx - CX)
                    for i in range(5): an = a0 + r.normal(0, 0.75); sp = r.uniform(130, 380); g.blob(2 * math.cos(an), 32 + 2 * math.sin(an), 1.7, 1.7, (sp * math.cos(an), sp * math.sin(an)), n=4)
                if j == 5 and G[5] - 0.004 <= t < G[5] + 0.06:
                    sd = -1 if sunny else 1
                    for i in range(9): an = math.radians(r.uniform(-30, 58)); sp = r.uniform(110, 290); g.blob(sd * 14 * math.cos(an), 32 + 18 * math.sin(an), 2.0, 2.0, (sd * sp * math.cos(an), sp * math.sin(an)), n=4)
        for _ in range(2): g.step(1 / 120)
        a = au.flow(g, t, W, H, CX, CY, smooth(G[5] + 0.62, G[5] + 0.92, t))
        if R > 1.4: au.ball(a, x, y, R * 1.12, 0.80 if sunny else 0.62, t, (vx, vy) if fast < 1500 else (0.0, 0.0))
        if not sunny:
            a = silver(a)
            if R > 5:      # the old wounds of the moon
                for cx, cy, rr in ((-0.34, -0.18, 0.24), (0.32, -0.36, 0.17), (0.14, 0.34, 0.28)): d = np.hypot(X - x - cx * R, Y - y - cy * R); a[d < rr * R] = (*SIL[3], 255); a[(d < rr * R) & (X - x - cx * R + Y - y - cy * R > rr * R * 0.4)] = (*SIL[5], 255)
        return a, z, (x, y)

    Y, X = np.mgrid[0:H, 0:W] + 0.5; out, tails = [], []; old = None; n = round((END - CUT[0]) * 60); stops = [round((c - CUT[0]) * 60) for c in CUT[1:-1]]
    for k in range(n):
        if k in stops:
            q, o, L = copy.deepcopy(g), old, []; t = CUT[0] + (k - 1) / 60
            for _ in range(round(HOLD * 60)): a, z, o = tick(q, t, o, True); L.append((a, z))
            tails.append(L)
        a, z, old = tick(g, CUT[0] + k / 60, old); out.append((a, z))
    tails.append([]); return out, tails


SET = 0.46
def shell(X, Y, u: float) -> np.ndarray:
    """What the two make of him when they shut: a mass as large as he is, gold on the left, silver on the right, running into each other; it sets."""
    k = 1 - (1 - min(1.0, u / 0.05)) ** 3; dx, dy = X - CX, Y - (CY - 29); an = np.arctan2(dy / 1.3, dx); q = np.hypot(dx / (22.5 * k), dy / (30.0 * k)) / (1 + 0.09 * np.sin(an * 5 + 1.2) + 0.06 * np.sin(an * 9 + 0.5) + 0.03 * np.sin(an * 14)); m = (q < 1) & (Y < CY + 2)
    heat = float(np.interp(u, [0, 0.07, 0.26, SET], [1.0, 0.88, 0.50, 0.16])); lump = 1.5 * au.waves((H, W), 14, 3.4); a = au.metal(m, heat, min(u, 0.25), high=20 * np.sqrt(np.maximum(0, 1 - q * q)) + lump, ripple=0.12); b = silver(a); right = X > CX + 3.2 * np.sin(Y * 0.23 + 1) + 1.6 * np.sin(Y * 0.61); a[right] = b[right]
    if heat < 0.45: au.crust(a, m, 1.15 * (1 - (heat - 0.16) / 0.30), seed=31)
    return a


def shut(out: Path) -> None:
    """The last blow. nights_shut: they shut on him (until it is settled); nights_shell: it lands: the shell sets, cracks, comes down; nights_burst: he answered: they burst on each other and fly off to both sides"""
    Y, X = np.mgrid[0:H, 0:W] + 0.5; k = lambda f: [a[:, :CX * 2] for a in f]
    save(out, "nights_shut", k([shell(X, Y, max(0.004, i / 60)) for i in range(12)]), (CX, CY))
    save(out, "nights_shell", k([shell(X, Y, 0.1 + i / 60) if 0.1 + i / 60 < SET else au.fall_apart(shell(X, Y, SET), 0.1 + i / 60 - SET, 8, CY + 3, CX, 60, 58) for i in range(52)]), (CX, CY))
    sims = [Gold(-CX, CX, H + 40, seed=31 + i, cool=1.7, g=780, soak=9) for i in (0, 1)]; fr = []
    for i, g in enumerate(sims):
        sd = -1 if i == 0 else 1; r = g.rng
        for _ in range(22): an = math.radians(r.uniform(-25, 75)); sp = r.uniform(90, 420); g.blob(sd * 9 * math.cos(an), 32 + 14 * math.sin(an), 2.2, 2.2, (sd * sp * math.cos(an), sp * math.sin(an)), n=4)
    for i in range(44):
        for g in sims: g.step(1 / 120); g.step(1 / 120)
        a = au.flow(sims[0], i / 60, 2 * CX, H, CX, CY, smooth(0.42, 0.72, i / 60)); fr.append(au.over(a, silver(au.flow(sims[1], i / 60, 2 * CX, H, CX, CY, smooth(0.42, 0.72, i / 60)))))
    save(out, "nights_burst", fr, (CX, CY))


def main(out: Path) -> None:
    Path(out).mkdir(parents=True, exist_ok=True)
    with Pool(2) as p: (S, ST), (M, MT) = p.map(burn, ("sun", "moon"))
    Y, X = np.mgrid[0:H, 0:W] + 0.5; 

    def both(s, m, t) -> tuple:
        b, f = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
        for a, z in sorted((m, s), key=lambda e: e[1]): lay = f if z >= 0 else b; k = a[..., 3] > 0; lay[k] = a[k]
        return b, f

    for k in range(6):
        i0, i1 = round((CUT[k] - CUT[0]) * 60), round((CUT[k + 1] - CUT[0]) * 60); fr = [both(S[i], M[i], CUT[0] + i / 60) for i in range(i0, i1)] + [both(s, m, CUT[k + 1] - 0.02) for s, m in zip(ST[k], MT[k])]
        for n, q in (("b", 0), ("f", 1)):
            if any(e[q].any() for e in fr): save(out, "nights_%d_%s" % (k + 1, n), [e[q] for e in fr], (CX, CY))


def bites(out: Path) -> None: save(out, "nights_bite", [silver(a) for a in grasp.bite(40, 6.0, 9)], (50, 38))


if __name__ == "__main__": main(Path(sys.argv[1])); bites(Path(sys.argv[1])); shut(Path(sys.argv[1]))
