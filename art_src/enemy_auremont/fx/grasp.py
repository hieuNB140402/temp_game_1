"""The Hand That Holds the Sun: a small black sun burns in his palm, exactly where the hand is, for all four blows, and the fire trails behind it by itself. python -I grasp.py <out dir>.
One run of time (0 = the first blow) cut into sheets: grasp_1..4 and grasp_hold; grasp_floor the stones under the last blow (behind the hero). Pivot: the hero's place on the floor; the hero's pixel."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
from fluid import Fluid  # noqa: E402
from kit import FIRE, GOLD, LIGHT, RED, WINE, save  # noqa: E402
import king_grasp as kg  # noqa: E402
import king_pose  # noqa: E402
from king_solve import solve  # noqa: E402

_RIG = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]})
PX = 4.963
W, H, CX, CY = 196, 132, 66, 118
G = kg.GAPS; START, END = -1.15, G[3] + 1.0
CUTS = {"1": (START, G[1] - 0.14), "2": (G[1] - 0.14, G[2] - 0.20), "3": (G[2] - 0.20, 1.62), "hold": (1.62, G[3] - 0.14), "4": (G[3] - 0.14, END)}
AIM = {0: (-1.0, 0.05), 1: (-0.75, -0.66), 2: (-0.30, 0.95), 3: (-1.0, 0.04)}      # which way each blow drives the fire


def palm(t: float) -> tuple: x, y = kg.palm(_RIG, solve, t); return CX + x / PX, CY + y / PX


def smooth(a, b, t): u = max(0.0, min(1.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def size(t: float) -> float:
    """The sun's radius: lit in the palm, shut small in the fist after each blow, drawn in to a point while he holds it, and out."""
    r = 6.2 * smooth(-1.1, -0.75, t); r -= 2.6 * smooth(0.02, 0.16, t); r += 1.4 * smooth(0.36, 0.52, t); r -= 1.0 * smooth(0.6, 0.75, t); r += 2.0 * smooth(0.8, 1.05, t); r -= 2.4 * smooth(1.18, 1.35, t); r += 3.6 * smooth(1.5, 1.85, t); r -= 4.4 * smooth(1.92, 2.45, t)
    return r + 5.2 * smooth(G[3] - 0.10, G[3], t) - 9.5 * smooth(G[3] + 0.02, G[3] + 0.22, t)


def fire() -> list:
    f = Fluid(W, H, 12, cool=3.0, lift=34, curl=20); X, Y = f.x + 0.5, f.y + 0.5; floor = Y > CY + 2; out = []; old = palm(START); n = round((END - START) * 60); r = np.random.default_rng(3)
    motes = [(r.uniform(0, 6.28), r.uniform(14, 34), r.uniform(0, 0.55)) for _ in range(70)]
    for k in range(n):
        t = START + k / 60; x, y = palm(t); R = size(t); vx, vy = (x - old[0]) * 60, (y - old[1]) * 60; sub = 3 if math.hypot(vx, vy) > 160 else 2; held = smooth(1.95, 2.35, t) * (t < G[3] - 0.12)
        for i in range(sub):
            u = (i + 1) / sub; px, py = old[0] + (x - old[0]) * u, old[1] + (y - old[1]) * u; dx, dy = X - px, Y - py; q = np.hypot(dx, dy); ang = np.arctan2(dy, dx); sink = None
            if R > 0.8:
                ring = np.exp(-((q - R) / 1.5) ** 2); jet = 0.45 + 0.5 * np.sin(ang * 5 - 5 * t) + 0.45 * np.sin(ang * 8 + 7 * t); f.q = np.maximum(f.q, ring * np.clip(0.72 + 0.4 * jet, 0, 1.15) * (1 - 0.35 * held)); push = ring * np.clip(jet, -0.2, 2) * 30 * (1 - held); f.u += push * np.cos(ang) + ring * vx * 0.10; f.v += push * np.sin(ang) + ring * vy * 0.10
            if held > 0:      # all the light near him goes into the fist
                sink = -np.exp(-(q / 5.0) ** 2) * 26 * held; arm = np.clip(np.sin(ang * 3 + q * 0.32 - 9 * t) - 0.72, 0, 1) * 3.6; far = np.exp(-((q - 12) / 3.2) ** 2) * arm; f.q = np.maximum(f.q, far * 0.80 * held * (1 - 0.6 * smooth(2.42, 2.6, t))); f.u += far * (-np.sin(ang) * 16 - np.cos(ang) * 10); f.v += far * (np.cos(ang) * 16 - np.sin(ang) * 10); f.q *= 1 - 0.07 * held
            for j, g in enumerate(G):
                last = j == 3; w = 0.20 if last else 0.085
                if g - 0.004 <= t < g + w:
                    ax, ay = AIM[j]; along, side = dx * ax + dy * ay, -dx * ay + dy * ax; s = (1 - (t - g) / w) ** 0.6; wide = (7.5 if last else 4.2); b = np.exp(-(side / wide) ** 2 - ((along - 3) / (9 if last else 5)) ** 2)
                    f.q = np.maximum(f.q, b * (1.25 if last else 1.05)); p = b * (1050 if last else 560) * s; f.u += p * ax * 0.45; f.v += p * ay * 0.45; f.u += b * np.sign(side) * -ay * 60; f.v += b * np.sign(side) * ax * (150 if last else 90) * s
            f.step(1 / (60 * sub), sink); f.q[floor] = 0; f.v[floor] = np.minimum(0, f.v[floor])
        old = (x, y); a = f.paint(); q = np.hypot(X - x, Y - y)
        if R > 1.4:
            on = q <= R; a[on] = (7, 5, 9, 255); a[on & (q > R - 1.0)] = (*LIGHT, 255)
            if R > 4: a[on & (q <= R - 1.0) & (q > R - 1.9)] = (*FIRE, 255)
        if held > 0:
            for an, d, p in motes:      # sparks torn off everything and swallowed
                u = ((t * 1.7 + p * 3) % 1.0); d2 = d * (1 - u * u); a2 = an + 1.6 * u; mx, my = x + d2 * math.cos(a2), y + d2 * math.sin(a2) * 0.85; m = (np.abs(X - mx) < 0.8) & (np.abs(Y - my) < 0.8)
                if u < held: a[m] = (*(GOLD if u > 0.6 else FIRE if u > 0.3 else RED), 255)
        out.append(a)
    return out


def ground() -> list:
    """Under the last blow: his front foot goes into the floor, the crack runs on under the hero, stones leap."""
    r = np.random.default_rng(8); X, Y = np.mgrid[0:H, 0:W][1] + 0.5 - CX, np.mgrid[0:H, 0:W][0] + 0.5 - CY; out = []; T0 = -0.05; n = 68; arms = []
    for a, l in ((3.14, 52), (2.75, 24), (3.5, 26), (0.1, 30), (0.55, 18), (5.9, 17), (4.4, 12), (1.7, 11)):
        p = [(16.0, 0.0)]; d = 0.0
        while d < l: s = r.uniform(3, 6); a2 = a + r.uniform(-0.5, 0.5); p.append((p[-1][0] + s * math.cos(a2), p[-1][1] + s * math.sin(a2) * 0.27)); d += s
        arms.append(p)
    st = [(r.uniform(-30, 30), r.uniform(-85, 40), r.uniform(80, 190), r.uniform(0.9, 2.3), r.uniform(0, 6)) for _ in range(26)]
    for k in range(n):
        t = T0 + k / 60; a = np.zeros((H, W, 4), np.uint8); reach = max(0.0, min(1.0, t / 0.09)); fade = max(0.0, (t - 0.7) / 0.35); glow = max(0.0, 1 - t / 0.6)
        if reach > 0:
            for p in arms:
                m = max(1, round((len(p) - 1) * reach))
                for i, ((x0, y0), (x1, y1)) in enumerate(zip(p[:m], p[1:m + 1])):
                    d = math.hypot(x1 - x0, y1 - y0) + 1e-6; w = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / d / d, 0, 1); q = np.hypot(X - x0 - w * (x1 - x0), (Y - y0 - w * (y1 - y0)) * 1.4); th = 1.9 * (1 - i / len(p)) + 0.5; hot = glow * 1.2 - i / len(p)
                    if fade < 1 - i / len(p) * 0.8: a[q < th + 0.9] = (50, 44, 40, 255); a[q < th] = (12, 9, 10, 255)
                    if hot > 0: a[q < th * 0.62] = (*(GOLD if hot > 0.75 else FIRE if hot > 0.4 else RED if hot > 0.15 else WINE), 255)
            for x0, vx, vy, z, sp in st:
                x, y = 6 + x0 + vx * t, -vy * t + 330 * t * t
                if t < 1 and y < 4: m = np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.5 * math.sin(sp + 9 * t)) < z; a[m] = (50, 44, 40, 255); a[m & (Y < y - z * 0.2)] = (122, 110, 90, 255)
        out.append(a)
    return out


def bite(n: int, r0: float, p: float, seed: int) -> list:
    """The blow goes into him: fire bursts out round the hand and is dragged on towards his back, as the HP goes."""
    f = Fluid(86, 72, seed, cool=5.2, lift=30, curl=26); X, Y = f.x + 0.5 - 50, f.y + 0.5 - 38; q = np.hypot(X, Y) + 1e-6; r = np.random.default_rng(seed); out = []; sp = [(r.uniform(0, 6.28), r.uniform(60, 170), r.uniform(0.10, 0.34)) for _ in range(26)]
    for k in range(n):
        t = k / 60
        for _ in range(2):
            if t < 0.07: b = np.exp(-(q / r0) ** 2); star = 0.7 + 0.5 * np.sin(np.arctan2(Y, X) * 5 + seed); f.q = np.maximum(f.q, b * 1.3 * star); f.u += b * p * (star * X / q - 0.55); f.v += b * p * star * Y / q * 0.8
            f.step(1 / 120, None)
        a = f.paint()
        if t < 0.05: m = q < r0 * 0.55; a[m] = (*LIGHT, 255)
        for an, v, life in sp:
            if t < life: d = v * t * (1 - t); m = (np.abs(X - d * math.cos(an) + 12 * t) < 0.8) & (np.abs(Y - d * math.sin(an) - 90 * t * t) < 0.8); a[m] = (*(GOLD if t < life * 0.5 else FIRE), 255)
        out.append(a)
    return out


if __name__ == "__main__":
    o = Path(sys.argv[1])
    if (sys.argv[2:] or ["fire"])[0] == "ground": save(o, "grasp_floor", ground(), (CX, CY))
    elif sys.argv[2:] == ["bite"]: save(o, "grasp_bite", bite(30, 6.0, 300, 4), (50, 38)); save(o, "grasp_bite_big", bite(36, 9.5, 420, 9), (50, 38))
    else:
        fr = fire()
        for c, (a, b) in CUTS.items(): save(o, "grasp_" + c, fr[round((a - START) * 60):round((b - START) * 60)], (CX, CY))
