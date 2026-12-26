"""Royal Decree: the black sun comes down at the king's word, and the stones under the hero give way. python -I decree.py <out dir>. One run of time for all three blows, cut into sheets
(wire.py lays them end to end): decree_1..3 the sun, decree_floor_1..3 the ground (behind the hero). 0 = the first blow. Pivot: the hero's place on the floor; the hero's pixel."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
from fluid import Fluid  # noqa: E402
from king_decree import GAPS, sun  # noqa: E402
import king_pose  # noqa: E402
from kit import FIRE, GOLD, LIGHT, RED, WINE, save  # noqa: E402

_RIG = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]})      # where build_king.py put it
W, H, CX, CY = 210, 236, 105, 196      # CY: the floor line
R = 20.0
START, END = -1.15, GAPS[2] + 1.25
CUTS = {"1": (START, GAPS[1] - 0.15), "2": (GAPS[1] - 0.15, GAPS[1] + 0.45), "hold": (GAPS[1] + 0.45, GAPS[2] - 0.30), "3": (GAPS[2] - 0.30, END)}
STONE = ((24, 20, 20), (50, 44, 40), (84, 75, 63), (122, 110, 90))
FLAT = 0.27      # how flat the floor is seen


def road(t: float) -> float: return sun(_RIG, t)


def sky() -> list:
    f = Fluid(W, H, 31, cool=2.7, lift=26, curl=22); r = f.r; X, Y = f.x + 0.5 - CX, f.y + 0.5 - CY; floor = Y > 3; out = []; old = road(START); n = round((END - START) * 60)
    for k in range(n):
        t = START + k / 60; y = road(t); sh = 1.3 * math.sin(t * 77) * (t > 1.5 and t < GAPS[2] - 0.12); vy = (y - old) * 60; old = y; dx, dy = X - sh, Y - y; q = np.hypot(dx, dy); ang = np.arctan2(dy, dx); sunk = t > GAPS[2] + 0.1
        jet = 0.4 + 0.5 * np.sin(ang * 9 - 2 * t) + 0.5 * np.sin(ang * 14 + 3 * t + 2) + 0.35 * np.sin(ang * 21 - 4 * t); ring = np.exp(-((q - R) / 1.8) ** 2) * (0 if sunk else 1); load = 1 + 0.9 * max(0.0, min(1.0, (t - 1.2) / 0.6)) * (t < GAPS[2])
        for _ in range(2):
            f.q = np.maximum(f.q, ring * np.clip(0.62 + 0.42 * jet, 0, 1.15)); push = ring * np.clip(jet, -0.3, 2) * 44 * load; f.u += push * np.cos(ang); f.v += push * np.sin(ang) + ring * vy * 0.10
            for g, w, s in ((GAPS[0], 0.10, 0.5), (GAPS[1], 0.12, 0.7)):      # what is under it is driven out along the floor
                if g <= t < g + w: b = np.exp(-(X / 9) ** 2 - ((Y + 2) / 3.5) ** 2); f.q = np.maximum(f.q, b * 0.62 * s); f.u += b * np.sign(X) * 520 * s
            if GAPS[2] <= t < GAPS[2] + 0.62:      # it goes through: the fire comes up out of every crack
                u = (t - GAPS[2]) / 0.62; w = 13 + 22 * u; b = np.exp(-((Y + 1) / 2.6) ** 2) * (np.abs(X) < w); lick = np.clip(0.2 + np.sin(X * 0.55 + 3) + 0.7 * np.sin(X * 1.07 - 21 * t) + 0.5 * np.sin(X * 0.23 + 9 * t), 0, 2); f.q = np.maximum(f.q, b * lick * (1.1 - 0.5 * u)); f.v -= b * lick * 300 * (1 - u) ** 0.7; f.u += b * X * 3.2
            f.step(1 / 120); f.q[floor] = 0; f.v[floor] = np.minimum(0, f.v[floor])
        a = f.paint(); on = (q <= R) & ~floor
        if on.any() and not (sunk and y > 24):
            a[on] = (7, 5, 9, 255); a[on & (q > R - 1.2)] = (*LIGHT, 255); a[on & (q <= R - 1.2) & (q > R - 2.4)] = (*(RED if t < 1.4 else FIRE), 255)
        out.append(a)
    return out


def ground() -> list:
    """Plates of the floor: cracked, pressed in, and at the last blow broken down into a pit whose rim stands up."""
    r = np.random.default_rng(14); X, Y = np.mgrid[0:H, 0:W][1] + 0.5 - CX, (np.mgrid[0:H, 0:W][0] + 0.5 - CY); out = []; n = round((END - START) * 60)
    P = 74; pa, pr = r.uniform(0, math.tau, P), 62 * np.sqrt(r.uniform(0.0, 1, P)); px, py = pr * np.cos(pa), pr * np.sin(pa); tilt = r.uniform(-1, 1, (P, 2)); tone = r.integers(0, 3, P); late = r.uniform(0, 0.05, P); stones = [(r.uniform(-34, 34), r.uniform(-70, 70), r.uniform(90, 215), r.uniform(0.9, 2.6), r.uniform(0, 6), g) for g in GAPS for _ in range({0.0: 8, GAPS[1]: 12, GAPS[2]: 34}[g])]
    for k in range(n):
        t = START + k / 60; a = np.zeros((H, W, 4), np.uint8); fade = max(0.0, (t - GAPS[2] - 0.75) / 0.45)
        reach = 0.0 if t < 0 else 21 * min(1, t / 0.07) + (15 * min(1, (t - GAPS[1]) / 0.07) if t >= GAPS[1] else 0) + (26 * min(1, (t - GAPS[2]) / 0.09) if t >= GAPS[2] else 0)
        if reach > 0:
            deep = (2.0 if t < GAPS[1] else 3.4) if t < GAPS[2] else 3.4 + 7.5 * min(1, (t - GAPS[2]) / 0.12); big = t >= GAPS[2]; order = np.argsort(py)
            rows = np.full((H, W), -1); best = np.full((H, W), 1e9); second = np.full((H, W), 1e9)
            fx, fy = X, Y / FLAT
            for i in range(P):
                sink = deep * max(0.0, 1 - pr[i] / (reach * 0.72)) - (2.6 if big else 0.9) * math.exp(-((pr[i] - reach * 0.8) / 9) ** 2) * (1 + 0.5 * tilt[i, 0])
                d = np.hypot(fx - px[i], (Y - sink) / FLAT - py[i]); m = d < best; second = np.where(m, best, np.minimum(second, d)); rows[m] = i; best[m] = d[m]
            lim = pr[rows] + 6 * tilt[rows, 1]; near = np.hypot(fx, fy); on = (near < reach * (0.9 + 0.13 * tilt[rows, 0])) & (rows >= 0); crack = second - best < (3.4 if big else 2.2); lean = tilt[rows, 0] * (fx - px[rows]) * 0.05 + tilt[rows, 1] * 0.5
            c = np.array(STONE, np.uint8)[np.clip(tone[rows] + (lean > 0.35) - (lean < -0.45) - (near < reach * 0.4) * (2 if big else 1) + 1, 0, 3)]
            glow = max(0.0, 1 - (t - (GAPS[2] if big else GAPS[1] if t >= GAPS[1] else 0)) / (0.9 if big else 0.4)); hot = near / max(1.0, reach)
            c[crack] = (12, 9, 10); c[crack & (hot < glow * 1.05)] = WINE; c[crack & (hot < glow * 0.8)] = RED; c[crack & (hot < glow * 0.55)] = FIRE; c[crack & (hot < glow * 0.3)] = GOLD
            plates = on & (crack | big | (near < reach * 0.55)); keep = r.random((H, W)) > fade if fade else True; a[plates & keep, :3] = c[plates & keep]; a[plates & keep, 3] = 255
        for x0, vx, vy, z, sp, g in stones:
            s = t - g
            if 0 < s < 1.2:
                x, y = x0 + vx * s, 0.30 * (abs(x0) % 7) - vy * s + 330 * s * s
                if y < 5: m = (np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.5 * math.sin(sp + 9 * s)) < z); a[m] = (*STONE[1], 255); a[m & (Y < y - z * 0.2)] = (*STONE[3], 255)
        out.append(a)
    return out


def part(frames: list, name: str) -> list: a, b = CUTS[name]; return frames[round((a - START) * 60):round((b - START) * 60)]


if __name__ == "__main__":
    o = Path(sys.argv[1]); kind = sys.argv[2:] or ["sky", "ground"]
    for w in kind:
        fr = sky() if w == "sky" else ground()
        for c in CUTS: save(o, "decree_%s%s" % ("" if w == "sky" else "floor_", c), part(fr, c), (CX, CY))
