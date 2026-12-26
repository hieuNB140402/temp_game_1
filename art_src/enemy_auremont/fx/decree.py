"""Royal Decree: the black sun comes down at the king's word, and the stones under the hero give way. python -I decree.py <out dir>. One run of time for all three blows, cut into sheets
(wire.py lays them end to end): decree_1..3 the sun, decree_floor_1..3 the ground (behind the hero). 0 = the first blow. Pivot: the hero's place on the floor; the hero's pixel."""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig/tools"))
import aurum as au  # noqa: E402
from aurum import Gold  # noqa: E402
from scipy.ndimage import distance_transform_edt, gaussian_filter  # noqa: E402
from king_decree import GAPS, sun  # noqa: E402
import king_pose  # noqa: E402
from kit import save  # noqa: E402

WINE, RED, FIRE, GOLD = au.TONES[2], au.TONES[3], au.TONES[4], au.TONES[5]      # in the cracks of the floor: gold

_RIG = king_pose.Rig({p["name"]: p for p in json.loads(Path(__import__("os").environ["KING_RIG"], "rig.json").read_text())["parts"]})      # where build_king.py put it
W, H, CX, CY = 210, 236, 105, 196      # CY: the floor line
R = 20.0
START, END = -1.15, GAPS[2] + 1.25
CUTS = {"1": (START, GAPS[1] - 0.15), "2": (GAPS[1] - 0.15, GAPS[1] + 0.45), "hold": (GAPS[1] + 0.45, GAPS[2] - 0.30), "3": (GAPS[2] - 0.30, END)}
STONE = ((24, 20, 20), (50, 44, 40), (84, 75, 63), (122, 110, 90))
FLAT = 0.27      # how flat the floor is seen


def road(t: float) -> float: return sun(_RIG, t)


def hero_wall(g) -> None:
    """where he stands the gold has to run over him: head, shoulders, body (cells, up from the floor)"""
    i, j = np.mgrid[0:g.nx, 0:g.ny]; x, y = i + 0.5 + g.x0, j + 0.5; g.wall |= (np.hypot(x, (y - 31) * 1.1) < 7.5) | (np.hypot(x / 1.35, y - 19) < 7.0) | ((np.abs(x) < 6.5) & (y < 20))


def cling(g, dt) -> None:
    """gold that touches him holds on and only creeps"""
    c = np.floor(g.p - (g.x0, 0)).astype(int); w = gaussian_filter(g.wall.astype(float), 1.1); on = w[np.clip(c[:, 0], 0, g.nx - 1), np.clip(c[:, 1], 0, g.ny - 1)] > 0.16
    stiff = np.where(on, 0.80 + 0.17 * (1 - g.streak), 1.0); k = np.where(on, stiff ** (dt * 120 * 0.55), 1.0); g.v *= k[:, None]


SEA = (-62, 62, 150)
def body(g) -> tuple:
    if not len(g.p): return np.zeros((H, W), bool), np.zeros((H, W))
    d = au.splat(g.p, np.ones(len(g.p)), W, H, CX, CY); h = au.splat(g.p, g.streak, W, H, CX, CY) / np.maximum(d, 1e-6); m = d > 0.60; m[CY + 3:] = False; return m, h


def look(g, t, fade=0.0) -> np.ndarray:
    m, h = body(g); a = au.metal(m, np.clip(h, 0, 1), t, thick=5.0, ripple=0.13); old = m & (h < 0.30); au.crust(a, old, 1.0)
    if fade > 0: a[m & (au.waves((H, W), 21, 1.6) < -2.6 + 5.4 * fade)] = 0
    return a


def gout(k) -> dict:
    """What the king's sun lets go of at blow k (0 or 1): fall (nobody has answered yet), then over him (hit), thrown off his guard (parry) or down on the bare stones (dodge)."""
    t0 = GAPS[k]; big = 1.0 if k == 0 else 1.35; lead, tail = 0.12, 0.95; out = {}; y0 = -road(t0 - lead) - R + 3; sp = -(max(8, y0 - 40)) / lead + 40
    def fresh(): g = Gold(*SEA, seed=40 + k, cool=1.15); g.blob(0, y0, 7.5 * big, 7 * big, (0, sp)); g.blob(1, y0 + 9, 4.5 * big, 7 * big, (0, sp * 0.86)); hero_wall(g); g.hold = cling; return g
    def run(g, a, b, turn=None):
        fr = []
        for i in range(round((b - a) * 60)):
            t = a + i / 60
            for _ in range(2): g.step(1 / 120)
            fr.append(look(g, t, max(0.0, (t - tail + 0.32) / 0.32)))
        return fr
    g = fresh(); fr = run(g, -lead, 0.0); at = copy.deepcopy(g); more = run(g, 0.0, tail); out["fall"] = fr + more[:7]; out["hit"] = more[6:]; at.wall[:] = False; at.hold = None
    q = copy.deepcopy(at); r = q.rng; n = len(q.p); q.v = np.stack([120 + r.normal(0, 75, n) - 0.0 * q.p[:, 0], 150 + r.normal(0, 60, n)], 1); q.v[: n // 4, 0] *= -0.7; out["parry"] = run(q, 0.0, tail)
    d = copy.deepcopy(at); d.v[:, 1] -= 160; out["dodge"] = run(d, 0.0, tail); return out


def coat() -> list:
    """The last blow: he has been under it. What is left on him when it has gone through."""
    g = Gold(*SEA, seed=77, cool=1.0); hero_wall(g); g.hold = cling; g.blob(0, 40, 10, 5, (0, -60)); g.blob(-9, 27, 3, 8, (-20, -40)); g.blob(9, 27, 3, 8, (20, -40)); fr = []
    for i in range(66):
        for _ in range(2): g.step(1 / 120)
        fr.append(look(g, i / 60, max(0.0, (i / 60 - 0.72) / 0.36)))
    return fr


TIPS = 9
def crown(t: float) -> tuple:
    """The splash of the great blow stands up round him, and stands still: a crown. t from the blow. Returns (behind him, before him)."""
    F, B = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
    if t < 0: return B, F
    grow = 1 - (1 - min(1, t / 0.17)) ** 3; grow *= 1 + 0.10 * math.sin(min(1, max(0, (t - 0.12) / 0.2)) * math.pi); heat = float(np.interp(t, [0, 0.10, 0.45, 0.75], [1, 0.95, 0.40, 0.14]))
    th = np.linspace(0, math.tau, 1500, endpoint=False); s = np.linspace(0, 1, 90)[:, None]; tip = np.abs(((th * TIPS / math.tau + 0.75) % 1) - 0.5) * 2; which = np.floor(th * TIPS / math.tau + 0.75).astype(int) % TIPS      # a gap before his face
    high = np.array([1.0, 0.82, 1.08, 0.9, 1.0, 0.78, 1.05, 0.88, 0.95])[which]; top = (11 + 23 * high * (1 - tip) ** 1.7) * grow * (1 - 0.34 * np.clip(np.sin(th), 0, 1) ** 3); r = 22 + 5 * grow + (3 + 6 * (1 - tip)) * s ** 1.6 * grow
    hy = top * s; x = r * np.cos(th); y = r * np.sin(th) * 0.27 - hy; face = np.cos(th) * 0.9 + 0.35 * np.sin(th * TIPS * 2 + 1) * (0.35 + 0.5 * s) + 0.10 * np.sin(hy * 0.9 + th * 6)
    lev = np.interp(-face, [-1, -0.7, -0.4, -0.15, 0.0, 0.1, 0.35, 0.7, 1], [3.2, 2.4, 3.2, 4.2, 5.6, 5.9, 4.0, 2.6, 1.6]); inner = np.sin(th) < 0; lev = np.where(inner, lev * 0.55 + 0.4, lev) + 1.4 * (s > 0.86); beads = (s > 0.93) & (tip < 0.12)
    lev = np.where(heat > 0.55, np.maximum(lev, 2.4) + (heat - 0.55) * 3, lev - (0.55 - heat) * 2.6); lev = np.where(beads, 6 if heat > 0.3 else 4, lev); hy = np.broadcast_to(hy, x.shape)
    px, py = np.round(x + CX - 0.5).astype(int), np.round(y + CY - 0.5).astype(int); L = np.clip(np.round(lev), 0, 6).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < H); back = np.broadcast_to(inner, x.shape)
    for im, q in ((B, back & ok), (F, ~back & ok)):
        o = np.argsort(np.broadcast_to(np.sin(th), x.shape)[q], kind="stable"); im[py[q][o], px[q][o]] = au.PAL[L[q][o]]; cold = max(0.0, 1 - heat / 0.45); mm = im[..., 3] > 0
        if cold > 0: au.crust(im, mm, cold * 1.1, seed=31)
    return B, F


def broken(fr: list, t: float, seed: int) -> np.ndarray: return au.fall_apart(fr[0], t, seed, CY + 4, CX)


def sky() -> tuple:
    """(what hangs over him and falls, what stands up behind him)"""
    n = round((END - START) * 60); front, back = [], []; Y, X = np.mgrid[0:H, 0:W] + 0.5; X, Y = X - CX, Y - CY; drip = Gold(-62, 62, 230, seed=9, cool=0.9); old = road(START); sag = 0.0; still = None
    for k in range(n):
        t = START + k / 60; y = road(t); v = (y - old) * 60; old = y; sh = 1.2 * math.sin(t * 77) * (1.5 < t < GAPS[2] - 0.12); sag += (np.clip(v / 420, -0.10, 0.30) - sag) * 0.35      # it is soft: it hangs back when it is drawn, runs on when it is stopped
        ry, rx = R * (1 + 0.5 * sag), R * (1 - 0.35 * sag); ang = np.arctan2(Y - y, X - sh); wob = 1 + 0.018 * np.sin(ang * 3 + t * 4.0) + 0.014 * np.sin(ang * 5 - t * 6.3)
        q = np.hypot((X - sh) / rx, (Y - y) / ry) / wob; m = q < 1; dome = R * np.sqrt(np.maximum(0, 1 - q * q))
        if t < GAPS[2] - 0.05 and drip.rng.random() < 0.13 + 0.25 * (abs(v) > 60): drip.blob(sh + drip.rng.normal(0, 8), -y - R * 0.86, 1.5, 2.2, (0, -max(0, v) - 10), n=5)
        if abs(t - GAPS[2]) < 1 / 120:      # what is thrown out beyond the crown
            for i in range(26): b = drip.rng.uniform(0.35, math.pi - 0.35); v0 = drip.rng.uniform(150, 330); drip.blob(24 * math.cos(b), 5, drip.rng.uniform(0.8, 2.1), 1.6, (v0 * math.cos(b) * 0.9, v0 * math.sin(b)), n=6)
        for _ in range(2): drip.step(1 / 120)
        d, h = body(drip); high = dome.copy(); u = d & ~m; hd = np.minimum(distance_transform_edt(np.pad(u, 1))[1:-1, 1:-1], 3) * 1.3; high[u] = hd[u]; near = float(np.clip((t - 1.45) / 0.35, 0, 1)) * (t < GAPS[2] + 0.1); hot = 0.50 + 0.36 * near
        a = np.zeros((H, W, 4), np.uint8); f = Y > 3
        au.over(a, au.metal(u & ~f, np.clip(h, 0.35, 1), t, high=high)); au.over(a, au.metal(m & ~f, hot, t, thick=16, high=high, ripple=0.17))
        B, F = crown(t - GAPS[2]); s = t - GAPS[2]
        if s > 0.66:
            if still is None: still = (B, F)
            B, F = broken([still[0]], s - 0.66, 5), broken([still[1]], s - 0.66, 6)
        au.over(a, F); a[CY + 13:] = 0; front.append(a); back.append(B)
    return front, back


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
            plates = on & (crack | big | (near < reach * 0.55)); keep = (late[rows] / 0.05) > fade if fade else True; a[plates & keep, :3] = c[plates & keep]; a[plates & keep, 3] = 255
        for x0, vx, vy, z, sp, g in stones:
            s = t - g
            if 0 < s < 1.2:
                x, y = x0 + vx * s, 0.30 * (abs(x0) % 7) - vy * s + 330 * s * s
                if y < 5: m = (np.abs(X - x) + np.abs(Y - y) * (0.8 + 0.5 * math.sin(sp + 9 * s)) < z); a[m] = (*STONE[1], 255); a[m & (Y < y - z * 0.2)] = (*STONE[3], 255)
        out.append(a)
    return out


def part(frames: list, name: str) -> list: a, b = CUTS[name]; return frames[round((a - START) * 60):round((b - START) * 60)]


if __name__ == "__main__":      # python -I decree.py <out dir> [sky|ground|gout0|gout1|coat ...]
    o = Path(sys.argv[1])
    for w in sys.argv[2:] or ["sky", "ground", "gout0", "gout1", "coat"]:
        if w == "sky":
            f, b = sky()
            for c in CUTS: save(o, "decree_" + c, part(f, c), (CX, CY))
            save(o, "decree_crown", part(b, "3")[18:], (CX, CY))
        elif w == "ground":
            fr = ground()
            for c in CUTS: save(o, "decree_floor_" + c, part(fr, c), (CX, CY))
        elif w == "coat": save(o, "decree_coat", coat(), (CX, CY))
        else:
            for c, fr in gout(int(w[-1])).items(): save(o, "decree_%s_%d" % (c, int(w[-1]) + 1), fr, (CX, CY))
