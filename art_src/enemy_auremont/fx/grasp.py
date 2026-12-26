"""The Hand That Holds the Sun: a small sun of molten gold lies in his palm, exactly where the hand is, for all four blows; it runs out behind the hand, slaps and spatters where it lands, and while he holds the last blow all the gold that was shed goes back into his fist. python -I grasp.py <out dir>.
One run of time (0 = the first blow) cut into sheets: grasp_1..4 and grasp_hold; grasp_floor the stones under the last blow (behind the hero); grasp_bite what stays on him; grasp_spear the last blow, through him and out of his back, where it sets and breaks (both on a HIT). Pivot: the hero's place on the floor; the hero's pixel."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import aurum as au  # noqa: E402
from aurum import Gold  # noqa: E402
from kit import save  # noqa: E402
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


def gold() -> list:
    g = Gold(-64, 128, 126, seed=12, cool=0.95, g=700, soak=9.0); out = []; old = palm(START); n = round((END - START) * 60); r = g.rng; ov = (0.0, 0.0)
    for k in range(n):
        t = START + k / 60; x, y = palm(t); R = size(t); vx, vy = (x - old[0]) * 60, (y - old[1]) * 60; sp = math.hypot(vx, vy); held = smooth(1.95, 2.30, t) * (t < G[3] - 0.10); px, py = x - CX, CY - y; ox, oy = old[0] - CX, CY - old[1]
        if R > 1.5 and not held:      # it runs out behind the hand: a rope of it, thick by the sun and torn at its end
            m = int(min(90, 0.30 * sp * min(1.0, R / 5) + (r.random() < 0.16) * 14)); u = r.random(m); th = r.uniform(0, math.tau, m); q = R * 0.62 * np.sqrt(r.random(m)); g.add(np.stack([ox + (px - ox) * u + q * np.cos(th), oy + (py - oy) * u + q * np.sin(th)], 1), np.stack([vx * r.uniform(0.25, 0.62, m), -vy * r.uniform(0.25, 0.62, m)], 1), np.clip(0.85 + r.normal(0, 0.08, m), 0, 1))
        for j, gap in enumerate(G):
            last = j == 3; w = 0.11 if last else 0.05
            if gap - 0.004 <= t < gap + w:      # it is driven out of the hand by the blow
                ax, ay = AIM[j]; m = 120 if last else 70; s = r.uniform(0.25, 1.0, m) * (1 - 0.5 * (t - gap) / w); side = r.normal(0, 0.16 if last else 0.75, m); v0 = 500 if last else (250, 290, 300)[j]; g.add(np.stack([px + r.normal(0, 2.2, m), py + r.normal(0, 2.2, m)], 1), np.stack([(ax - side * ay) * v0 * s, -(ay + side * ax) * v0 * s], 1), np.full(m, 1.0))
        if held > 0:      # all the gold that lies about goes back into the fist
            if t < 2.50:
                m = int(7 * held); a0 = r.uniform(0, math.tau, m); d0 = r.uniform(24, 46, m); bx = np.clip(px + d0 * np.cos(a0) * 1.3 - 8, -60, 100); by = np.maximum(1.0, py + d0 * np.sin(a0))
                for b in range(m): g.blob(bx[b], by[b], r.uniform(0.8, 1.7), r.uniform(0.8, 1.7), (0, 40), n=6, heat=0.55)
        for _ in range(2):
            if held > 0.05:      # drop by drop, no longer one body
                if len(g.p):
                    dx, dy = px - g.p[:, 0], py - g.p[:, 1]; q = np.hypot(dx, dy) + 1e-6; tw = 0.42 * np.clip((q - 7) / 14, 0, 1); want = np.stack([dx / q - tw * dy / q, dy / q + tw * dx / q], 1) * (55 + 200 * held); g.v += (want - g.v) * 0.11 * held; g.v[:, 1] -= g.g * (1 - held) / 120; g.p = g.p + g.v / 120; g.p[:, 1] = np.maximum(0.3, g.p[:, 1]); g.streak = np.clip(g.streak + (1.6 if held > 0.5 else -0.5) / 120, 0, 1); g.age += 1 / 120; g.keep((q > max(3.0, R * 1.1)) & (t < 2.62))
                g.t += 1 / 120; continue
            g.step(1 / 120)
        fade = max(0.0, (t - END + 0.34) / 0.34); a = au.flow(g, t, W, H, CX, CY, fade)
        if R > 1.2:
            hot = 0.62 + 0.20 * min(1, sp / 300) + 0.34 * held; au.ball(a, x, y, R, min(1.0, hot), t, (vx * 0.6, vy * 0.6))
        old = (x, y); out.append(a)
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
                    if hot > 0: a[q < th * 0.62] = au.PAL[6 if hot > 0.75 else 5 if hot > 0.4 else 4 if hot > 0.15 else 2]
            for x0, vx, vy, z, sp in st:
                x, y = 6 + x0 + vx * t, -vy * t + 330 * t * t
                if t < 1 and y < 4: m = np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.5 * math.sin(sp + 9 * t)) < z; a[m] = (50, 44, 40, 255); a[m & (Y < y - z * 0.2)] = (122, 110, 90, 255)
        out.append(a)
    return out


def stuck(g, dt) -> None:      # it holds on to him, then slides
    k = 0.90 if g.t > 0.05 else 0.985; g.v[:, 0] *= k; g.v[:, 1] = g.v[:, 1] * k + g.g * dt * (0.90 if g.t < 0.30 else 0.62)


def bite(n: int, r0: float, seed: int) -> list:
    """What stays on him where the hand was: a splash that clings, slides, sets and flakes off."""
    w, h, cx, cy = 86, 72, 50, 38; g = Gold(-46, 34, 66, seed=seed, cool=1.9, g=700); g.hold = stuck; r = g.rng; out = []; OY = 34      # OY: its own floor, that far under the pivot
    for b in range(9):
        a0 = b * math.tau / 9 + r.uniform(-0.25, 0.25); l = r.uniform(0.6, 1.5); s = 250 * l; g.blob(1.5 * math.cos(a0), OY + 1.5 * math.sin(a0), r0 * 0.36, r0 * 0.36, (s * math.cos(a0) - 50, s * math.sin(a0)), n=5)
    g.blob(0, OY, r0 * 0.8, r0 * 0.8, (-30, 0), n=5)
    for k in range(n):
        for _ in range(2): g.step(1 / 120)
        out.append(au.flow(g, k / 60, w, h, cx, cy + OY, max(0.0, (k - n * 0.55) / (n * 0.45))))
    return out


SPINES = ((180, 52, 4.8), (166, 38, 3.4), (195, 40, 3.6), (149, 29, 3.0), (214, 28, 3.0), (131, 19, 2.4), (232, 18, 2.4), (173, 44, 2.0))
def spear() -> tuple:
    """Through him: it comes out of his back in spines, stands there set, cracks and comes down. (its frames, pivot): the pivot is where the hand is on him."""
    w, h, cx, cy = 92, 80, 66, 40; floor = cy + 30; Y, X = np.mgrid[0:h, 0:w] + 0.5; X, Y = X - cx, Y - cy; out = []; still = None; r = np.random.default_rng(5); bump = [(r.uniform(0, 6), r.uniform(0.35, 0.6)) for _ in SPINES]
    for k in range(62):
        t = k / 60; heat = float(np.interp(t, [0, 0.06, 0.30, 0.50], [1, 0.95, 0.42, 0.12])); m = np.zeros((h, w), bool); hi = np.zeros((h, w))
        if t < 0.52:
            for i, (an, l, wd) in enumerate(SPINES):
                g = 1 - (1 - min(1, max(0, t - i * 0.004) / 0.075)) ** 3; a0 = math.radians(an); ux, uy = math.cos(a0), math.sin(a0); al, si = X * ux + Y * uy, -X * uy + Y * ux; L = l * g + 1; u = np.clip(al / L, 0, 1); si = si - 1.6 * np.sin(u * 4 + bump[i][0]) * u; wdt = wd * (1 - u) ** 0.85 * (1 + 0.28 * np.sin(al * bump[i][1] + bump[i][0])); on = (al > -2) & (al < L) & (np.abs(si) < wdt); hh = np.sqrt(np.maximum(0, wdt ** 2 - si ** 2)); hi = np.where(on & (hh > hi), hh, hi); m |= on
            a = au.metal(m, heat, t, high=hi, ripple=0.12)
            if heat < 0.4: au.crust(a, m, 1.1 * (1 - heat / 0.4), seed=31)
            still = a
        else: a = au.fall_apart(still, t - 0.52, 8, floor, cx, 40, 60)
        out.append(a)
    return out, (cx, cy)


if __name__ == "__main__":      # python -I grasp.py <out dir> [gold|ground|bite|spear ...]
    o = Path(sys.argv[1])
    for what in sys.argv[2:] or ["gold", "ground", "bite", "spear"]:
        if what == "ground": save(o, "grasp_floor", ground(), (CX, CY))
        elif what == "bite": save(o, "grasp_bite", bite(40, 6.0, 4), (50, 38))
        elif what == "spear": f, p = spear(); save(o, "grasp_spear", f, p)
        else:
            fr = gold()
            for c, (a, b) in CUTS.items(): save(o, "grasp_" + c, fr[round((a - START) * 60):round((b - START) * 60)], (CX, CY))
