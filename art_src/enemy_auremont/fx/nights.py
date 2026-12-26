"""Two Nights: the black sun and the dead moon, where king_nights.place puts them, each with a fire of its own that trails by itself. python -I nights.py <out dir>.
One run of time (0 = the first blow) cut into sheets nights_1..6, each a layer behind the hero (_b) and one before him (_f). The end of a sheet stands still and burns on for HOLD s: a parry may hold the next blow back
("until": "relay" in wire.py). nights_bite: silver on him. Pivot: the hero's place on the floor; the hero's pixel."""
import copy
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
from fluid import TONES, Fluid, drift  # noqa: E402
from kit import ASH, COAL, DUSK, FIRE, GOLD, INK, LIGHT, MOON, NIGHT, SILVER, VEIL, save  # noqa: E402
import grasp  # noqa: E402
import king_nights as kn  # noqa: E402
import king_pose  # noqa: E402
from king_solve import solve  # noqa: E402

_RIG = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]})
W, H, CX, CY = 240, 135, 66, 124; HOLD = 0.45
G = kn.GAPS; LEAD = (1.60, 0.30, 0.22, 0.18, 0.30, 0.26); END = G[5] + 0.95; CUT = [G[k] - LEAD[k] for k in range(6)] + [END]
BLOWS = {"sun": (0, 2, 5), "moon": (1, 3, 4, 5)}
COLD = tuple((lim, c) for (lim, _), c in zip(TONES, (NIGHT, DUSK, VEIL, SILVER, MOON)))
smooth = grasp.smooth


def spot(who: str, t: float) -> tuple: x, y, z = kn.place(_RIG, solve, who, t); return CX + x, CY + y, z


def size(who: str, t: float) -> float:
    r = 8.4 * smooth(-1.55, -1.25, t) if who == "sun" else 7.6 * smooth(-1.12, -0.95, t)
    return 0.0 if t >= G[5] else r


def moon(a, X, Y, x, y, R, t) -> None:
    """A dead moon: pale stone with old wounds; its light comes over it from the edge as he lifts it."""
    dx, dy = X - x, Y - y; on = dx * dx + dy * dy <= R * R; a[on] = (*SILVER, 255); q = np.hypot(dx, dy)
    a[on & (dx * 0.6 + dy * 0.8 > R * 0.32)] = (*VEIL, 255); a[on & (dx * 0.6 + dy * 0.8 > R * 0.70)] = (*DUSK, 255)
    for cx, cy, r in ((-0.30, -0.28, 0.24), (0.28, -0.42, 0.15), (0.12, 0.20, 0.27), (-0.48, 0.28, 0.14)):
        d = np.hypot(dx - cx * R, dy - cy * R); a[on & (d < r * R)] = (*VEIL, 255); a[on & (d < r * R) & (dx - cx * R + dy - cy * R > r * R * 0.35)] = (*MOON, 255)
    a[on & (q > R - 1.0) & (dx * 0.6 + dy * 0.8 < R * 0.2)] = (*MOON, 255); lit = smooth(-0.95, -0.45, t)
    if lit < 1: k = R * (1 - 2 * lit); half = np.sqrt(np.maximum(0, R * R - dy * dy)); a[on & (dx > -half * (k / R) * 1.0) & (q < R - 0.9)] = (*NIGHT, 255)


def sun(a, X, Y, x, y, R) -> None:
    q = np.hypot(X - x, Y - y); on = q <= R; a[on] = (7, 5, 9, 255); a[on & (q > R - 1.1)] = (*LIGHT, 255)
    if R > 4: a[on & (q <= R - 1.1) & (q > R - 2.1)] = (*FIRE, 255)


def burn(who: str) -> tuple:
    """-> frames, tails: [(picture, depth)]; tails[k] = the end of sheet k standing still"""
    f = Fluid(W, H, 7 if who == "sun" else 9, cool=2.7 if who == "sun" else 2.4, lift=30 if who == "sun" else -6, curl=20 if who == "sun" else 15); X, Y = f.x + 0.5, f.y + 0.5; floor = Y > CY + 2; tones = TONES if who == "sun" else COLD; far = CX + (-1 if who == "sun" else 1) * 0.0

    rnd = np.random.default_rng(21 if who == "sun" else 22)

    def tick(f, t, old, still=False):
        x, y, z = spot(who, t); R = size(who, t); fast = math.hypot(x - old[0], y - old[1]) * 60; sub = 10 if fast > 420 else 4 if fast > 170 else 2; run = min(1.0, max(0.0, (fast - 140) / 260)); way = math.atan2(y - old[1], x - old[0]); torn = drift(H, W, rnd, 2.6) if run > 0 else 0; gust = drift(H, W, rnd, 5.0) if run > 0 else 0
        for i in range(sub):
            u = (i + 1) / sub; px, py = old[0] + (x - old[0]) * u, old[1] + (y - old[1]) * u; dx, dy = X - px, Y - py; q = np.hypot(dx, dy); ang = np.arctan2(dy, dx); sink = None
            if R > 0.8:
                ring = np.exp(-((q - R) / 1.5) ** 2); jet = 0.45 + 0.5 * np.sin(ang * 5 - 5 * t) + 0.45 * np.sin(ang * 8 + 7 * t); low = 1.0 if who == "sun" else 0.80; ring = ring * (1 - run * np.clip(0.75 + 0.75 * np.cos(ang - way), 0, 1)) if run > 0 else ring; f.q = np.maximum(f.q, ring * np.clip(0.72 + 0.4 * jet, 0, 1.15) * low); 
                if run > 0:      # at speed the fire is torn off behind it: a wake of rags that thins out, never a bar
                    along, side = -(dx * math.cos(way) + dy * math.sin(way)), -dx * math.sin(way) + dy * math.cos(way); wide = R * (0.80 - 0.45 * np.clip(along / 16, 0, 1)); wake = (along > -1) * (along < 15) * np.exp(-(side / wide) ** 4) * np.clip(0.55 + 0.55 * torn - along * 0.02, 0, 1); f.q = np.maximum(f.q, wake * low * run); f.u += wake * (gust * -math.sin(way) * 46 - 30 * math.cos(way)); f.v += wake * (gust * math.cos(way) * 46 - 30 * math.sin(way))
                push = ring * np.clip(jet, -0.2, 2) * (26 if who == "sun" else 13); f.u += push * np.cos(ang); f.v += push * np.sin(ang)
            for j in BLOWS[who]:
                g = G[j]; last = j == 5; w = 0.16 if last else 0.09
                if g - 0.004 <= t < g + w and not still:
                    bx, by = CX, CY - 32; n = spot(who, g + 0.05) if not last else (CX + (-10 if who == "sun" else 10), by - 1.5); m = spot(who, g); ax, ay = n[0] - m[0], n[1] - m[1]; l = math.hypot(ax, ay) + 1e-6; ax, ay = ax / l, ay / l; ex, ey = X - bx, Y - by
                    along, side = ex * ax + ey * ay, -ex * ay + ey * ax; s = (1 - (t - g) / w) ** 0.6; b = np.exp(-(side / (8.5 if last else 5.0)) ** 2 - ((along - 3) / (9 if last else 6)) ** 2); f.q = np.maximum(f.q, b * (1.25 if last else 1.0)); p = b * (1000 if last else 520) * s
                    f.u += p * ax * 0.42; f.v += p * ay * 0.42; f.u += b * np.sign(side) * -ay * (190 if last else 80) * s; f.v += b * np.sign(side) * ax * (230 if last else 80) * s
            if t > G[5] + 0.24:      # everything goes back into the dark between them
                k = smooth(G[5] + 0.24, G[5] + 0.40, t); d = np.hypot(X - CX, Y - CY + 32); sink = -np.exp(-(d / 7.0) ** 2) * 30 * k
                if t > G[5] + 0.5: f.q *= 0.95
            f.step(1 / (60 * sub), sink); f.q[floor] = 0; f.v[floor] = np.minimum(0, f.v[floor])
        a = np.zeros((H, W, 4), np.uint8); heat = f.q * f.edge
        for lim, col in tones: a[heat > lim] = (*col, 255)
        if R > 1.4: (sun(a, X, Y, x, y, R) if who == "sun" else moon(a, X, Y, x, y, R, t))
        return a, z, (x, y)

    out, tails = [], []; old = spot(who, CUT[0])[:2]; n = round((END - CUT[0]) * 60); stops = [round((c - CUT[0]) * 60) for c in CUT[1:-1]]
    for k in range(n):
        if k in stops:
            g, o, L = copy.deepcopy(f), old, []; t = CUT[0] + (k - 1) / 60
            for _ in range(round(HOLD * 60)): a, z, o = tick(g, t, o, True); L.append((a, z))
            tails.append(L)
        a, z, old = tick(f, CUT[0] + k / 60, old); out.append((a, z))
    tails.append([]); return out, tails


def meet(a: np.ndarray, X, Y, t: float) -> None:
    """The last blow: one goes over the other on him, an eclipse with a gold side and a silver side."""
    u = t - G[5]
    if not -0.001 <= u < 0.50: return
    R = 9 + 11 * min(1.0, u / 0.05) if u < 0.20 else 20 * (1 - ((u - 0.20) / 0.30) ** 1.7); q = np.hypot(X - CX, Y - CY + 32); ang = np.arctan2(Y - CY + 32, X - CX); left = X < CX + 3 * np.sin(Y * 0.5 + t * 30)
    rim = R + 1.6 + 1.4 * np.sin(ang * 7 + t * 40) + 0.9 * np.sin(ang * 13 - t * 55); a[(q <= rim + 1.6) & left] = (*FIRE, 255); a[(q <= rim + 1.6) & ~left] = (*VEIL, 255); a[(q <= rim) & left] = (*GOLD, 255); a[(q <= rim) & ~left] = (*SILVER, 255); a[q <= R + 0.6] = (*LIGHT, 255); a[(q <= R + 0.6) & ~left] = (*MOON, 255); a[q <= R - 0.7] = (7, 5, 9, 255)


def shards(a, X, Y, t, L) -> None:
    """Splinters of the moon's stone and embers of the sun, thrown by the last blow and drawn back."""
    u = t - G[5]
    if not 0 < u < 0.62: return
    for an, v, z, s in L:
        d = v * (u ** 0.55) if u < 0.26 else v * (0.26 ** 0.55) * (1 - ((u - 0.26) / 0.36) ** 2); w = 1.1 * max(0.0, u - 0.26); x, y = CX + d * math.cos(an + w), CY - 32 + d * math.sin(an + w) * 0.8
        if y > CY: continue
        cold = math.cos(an) > 0; m = np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.4 * math.sin(s + 14 * u)) < z; a[m] = (*(VEIL if cold else COAL), 255); a[m & (Y < y)] = (*(MOON if cold else GOLD if z < 1.8 else ASH), 255)


def main(out: Path) -> None:
    Path(out).mkdir(parents=True, exist_ok=True)
    with Pool(2) as p: (S, ST), (M, MT) = p.map(burn, ("sun", "moon"))
    Y, X = np.mgrid[0:H, 0:W] + 0.5; r = np.random.default_rng(4); L = [(r.uniform(0, 6.28), r.uniform(50, 120), r.uniform(1.2, 3.0), r.uniform(0, 6)) for _ in range(46)]

    def both(s, m, t) -> tuple:
        b, f = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
        for a, z in sorted((m, s), key=lambda e: e[1]): lay = f if z >= 0 else b; k = a[..., 3] > 0; lay[k] = a[k]
        meet(f, X, Y, t); shards(f, X, Y, t, L); return b, f

    for k in range(6):
        i0, i1 = round((CUT[k] - CUT[0]) * 60), round((CUT[k + 1] - CUT[0]) * 60); fr = [both(S[i], M[i], CUT[0] + i / 60) for i in range(i0, i1)] + [both(s, m, CUT[k + 1] - 0.02) for s, m in zip(ST[k], MT[k])]
        for n, q in (("b", 0), ("f", 1)):
            if any(e[q].any() for e in fr): save(out, "nights_%d_%s" % (k + 1, n), [e[q] for e in fr], (CX, CY))


def bites(out: Path) -> None:
    from kit import RED, WINE
    for n, big, a in (("nights_bite", 0, grasp.bite(30, 6.0, 300, 4)),):
        for f in a:
            for c, d in zip((WINE, RED, FIRE, GOLD, LIGHT), (NIGHT, DUSK, VEIL, SILVER, MOON)): f[(f[..., :3] == c).all(-1) & (f[..., 3] > 0) & ((np.mgrid[0:72, 0:86][1] > 50) | (big == 0)), :3] = d
        save(out, n, a, (50, 38))


if __name__ == "__main__": main(Path(sys.argv[1])); bites(Path(sys.argv[1]))
