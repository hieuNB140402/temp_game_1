"""The crack Vaelor comes out of (rig clip "enter", rig/tools/vaelor_enter.py: RIFT holds the times): python -I enter.py <out dir>   (cells of 4.96 pt, pivot = the floor under him)
  enter_rift_back   behind him: the crack runs in from the right with fire licking out of it and small cracks branching off, splits open into a hole (stone wall, lava with crusts drifting on it), feels its way
                    on to the left; the blade stops it: the floor caves in round the point, the fire is sucked out from there and the crack cools and shuts
  enter_rift_front  before him: the near lip of the hole (it hides where the rig's own picture ends), slabs, grit, low flames, and what the blow throws up"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
from fxkit import Frame, save  # noqa: E402
from vaelor_enter import RIFT  # noqa: E402

INK, WINE, BLOOD, RED, ORANGE, GOLD, WHITE = (11, 7, 14), (54, 9, 18), (112, 16, 26), (204, 40, 28), (246, 106, 36), (255, 190, 76), (255, 244, 208)
FL = [(128, 138, 146), (96, 105, 114), (72, 80, 90)]; SIDE, SIDE2 = (46, 50, 60), (28, 28, 38); ASH = [(58, 50, 58), (98, 88, 92), (142, 128, 126)]
W, H, PX, PY = 126, 84, 65, 62; TIP = (-39, -1); R = np.random.default_rng(17); N = 114; TAB = np.random.default_rng(4).random((64, 64))
BAYER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0, (H // 4 + 1, W // 4 + 1))[:H, :W]
XX, YY = np.meshgrid(np.arange(W) - PX, np.arange(H) - PY); GR = R.random((H, W)); STR = R.random((W, 12)); GB = np.kron(R.random((H // 2, W // 3 + 1)), np.ones((2, 3)))[:H, :W]
MID, UP, DN = {}, {}, {}; y = goal = 0.; a = b = 1.5
for q in range(60, -46, -1):
    if q % 5 == 0: goal = R.uniform(-2.8, 2.8)
    if q % 4 == 0: a = R.uniform(1.2, 3.0)
    if q % 3 == 0: b = R.uniform(1.0, 2.2)
    y += (goal - y) * .45; MID[q] = y * min(1., abs(q) / 12) * min(1., max(0., (q + 45) / 10)) + (TIP[1] if q < -30 else 0); UP[q], DN[q] = a, b
BR = []                                                          # small cracks off the main one: [(x of the root, [(x, y)])]
for x0, s in ((52, -1), (46, 1), (40, -1), (36, 1), (-31, 1), (-34, -1)):
    X, Y, g, pts = float(x0), MID[x0], R.uniform(-.5, .5), []
    for _ in range(int(R.integers(8, 15))): X -= R.uniform(.7, 1.2); Y += s * R.uniform(.25, .8); pts.append((X, Y))
    BR.append((x0, pts))


def noise(x, y):
    """smooth value noise 0..1"""
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    g = lambda m, n: TAB[(j + n) % 64, (i + m) % 64]
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v


def lerp(keys: list, t: float) -> float:
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = max(0., (t - a) / (b - a)); return u + (v - u) * k * k * (3 - 2 * k) if a else u + (v - u) * k ** 1.3
    return keys[-1][1]


def hole(t: float) -> float: return lerp([(0, 0), (RIFT["open"], 0), (RIFT["wide"], 30), (RIFT["narrow"] + .06, 30), (.80, 14), (RIFT["stab"], 13), (RIFT["shut"], 0)], t)


def lips(x: float, hw: float) -> tuple:
    k = hw / 30.; s = math.sqrt(max(0., 1 - (x / max(hw, .01)) ** 2)); j = math.sin(x * 1.7) * .7 + math.sin(x * .6 + 1) * .6; return -(7.6 * s * k ** .6 + j * s), 7.4 * s * k ** .6 + .4 * j * s


def heat(x: float, t: float) -> float:
    """1 while the crack burns at x; after the blow the cold runs out from the blade"""
    return 1. - max(0., min(1., (t - RIFT["stab"] - .03 - abs(x - TIP[0]) / 100 * .2) / .13))


def dot(a, x, y, c) -> None:
    x, y = int(math.floor(PX + x)), int(math.floor(PY + y))
    if 0 <= x < W and 0 <= y < H: a[y, x] = (*c, 255)


def lava(x: float, v: float, t: float, h: float) -> tuple:
    """the bed: it flows to the left, bright veins between dark crusts; h is how hot it still is"""
    n = float(noise(x * .22 + t * 5, v * .5 + 3)); m = abs(float(noise(x * .30 + t * 5 + 20, v * .7 + t)) - .5) * 2; q = (1 - m) * .75 + n * .45 - (1 - h) * 1.0
    return WHITE if q > 1.0 else GOLD if q > .84 else ORANGE if q > .62 else RED if q > .40 else BLOOD if q > .16 else WINE


def fire(img: np.ndarray, base: np.ndarray, power: np.ndarray, t: float, seed: float, pull: float = 0.) -> None:
    """tongues of fire standing on base[column], power[column] cells high: they split and tear off as they rise. pull leans them to the blade."""
    up = np.maximum(0, base[None, :] - YY); hgt = np.maximum(power, .01)[None, :]; X = XX + pull * up * .5
    warp = (noise(X * .16 + seed, up * .14 + t * 6) - .5) * 5
    n = noise((X + warp) * .30 + seed * 3, up * .15 + t * 11) * .65 + noise((X + warp) * .62 + seed, up * .30 + t * 17) * .35
    v = 1.08 - up / hgt * (1.1) + (n - .52) * (1.0 + .9 * up / hgt); on = (YY <= base[None, :]) & (power[None, :] > .8) & (up < hgt * 1.5)
    for lo, c in ((.16, WINE), (.27, RED), (.52, ORANGE), (.82, GOLD), (1.12, WHITE)): img[on & (v > lo)] = (*c, 255)


def slab(a, x, y, w, h, lean, tone, hot) -> None:
    """a broken floor plate tipped up out of the lip: a jagged shard, light along its upper edge, dark on the right, a crack in it, lit red from below while it is fresh"""
    w = max(3, int(w)); peak = .3 + .4 * ((x * .37) % 1.0)
    for i in range(w):
        u = (i + .5) / w; top = h * (.45 + .55 * (u / peak if u < peak else (1 - u) / (1 - peak))); n = int(round(top))
        for k in range(n + 1):
            c = FL[tone] if k == n else (150, 160, 168) if k == n - 1 and i < w * peak and n > 3 else FL[2] if u < peak + .12 else SIDE
            if i == w - 1 or i == int(w * peak) and 0 < k < n - 1: c = SIDE2
            elif k == 0: c = ORANGE if hot > .55 else RED if hot > .2 else SIDE2
            elif k == 1 and hot > .45 and n > 3: c = BLOOD
            dot(a, x - w / 2 + i + lean * k, y - k, c)


def main() -> None:
    r = np.random.default_rng(5); back, front = [], []
    far = [(x, r.uniform(7, 11), r.uniform(5, 9), r.uniform(-.35, .35), int(r.integers(0, 2))) for x in (-25, -17, -8, 2, 11, 20, 27)]; near = [(x, r.uniform(7, 11), r.uniform(4, 7), r.uniform(-.3, .3), int(r.integers(0, 2))) for x in (-28, -21, -14, 9, 16, 23, 29)]
    fly = [(r.uniform(-24, 24), r.uniform(-45, 45), r.uniform(70, 190), int(r.integers(1, 4)), r.uniform(0, .07)) for _ in range(22)]; em = [(r.uniform(-40, 58), r.uniform(.04, 1.0), r.uniform(24, 70), r.uniform(.25, .6), r.uniform(0, 6)) for _ in range(110)]
    puff = [(s * r.uniform(12, 30), r.uniform(2.4, 5.5), r.uniform(0, .05), r.uniform(3, 9), r.uniform(5, 13)) for s in (-1, 1) for _ in range(9)]; fall = [(TIP[0] + r.uniform(-18, 18), r.uniform(0, .16), r.uniform(18, 46), int(r.integers(2, 7))) for _ in range(30)]
    hit = [(r.uniform(-2.9, -.25), r.uniform(60, 190), r.uniform(.14, .38)) for _ in range(34)]; blast = [(s * r.uniform(.3, 1.), r.uniform(2.5, 6), r.uniform(0, .04), r.uniform(2, 13)) for s in (-1, 1) for _ in range(11)]
    chunk = [(r.uniform(-15, 15), r.uniform(-60, 60), r.uniform(90, 210), int(r.integers(2, 5))) for _ in range(16)]; rim = [(q + r.uniform(-.2, .2), r.uniform(5, 9), r.uniform(4, 9)) for q in np.linspace(3.3, 6.1, 5)]
    for i in range(N):
        t = i / 60; B, F = Frame(W, H), Frame(W, H); a, b = B.a, F.a; hw = hole(t); s = t - RIFT["stab"]
        head = 58 - 76 * min(1., t / RIFT["run"]) ** .9 if t < RIFT["run"] else -18 - 19.5 * max(0., min(1., (t - .42) / (RIFT["stab"] - .44))) ** 1.2 + (.8 * math.sin(t * 40) if t < RIFT["stab"] else 0)
        age = lambda x: t - (58 - x) / 76 * RIFT["run"]; base, pw, low = np.full(W, -99.), np.zeros(W), np.zeros(W); glow = np.zeros((H, W)); edge = {}
        for x in range(60, -46, -1):                                                             # how wide it stands open here
            if x < head or abs(x) < hw - 1: continue
            h = heat(x, t); shut = max(0., min(1., (t - RIFT["stab"] - .16 - abs(x - TIP[0]) / 100 * .2) / .14)); o = min(1., (x - head) / 9) * min(1., .35 + max(0., age(x)) / .1) * (1 - shut)
            if o <= .04: continue
            y0, y1 = MID[x] - UP[x] * o - .4, MID[x] + DN[x] * o + .4; edge[x] = (y0, y1, h, o); base[x + PX] = y1 - 1; young = max(0., 1 - max(0., age(x)) / .16)
            pw[x + PX] = h * o * (2.5 + 7 * float(noise(x * .13, t * 5)) + 6 * young); d = np.maximum(y0 - YY[:, 0], YY[:, 0] - y1); glow[:, x + PX] = np.where(d > 0, h * o * np.maximum(0, 1 - d / (4.5 + 3 * young)), 0)
        g2 = (glow + np.roll(glow, 1, 1) + np.roll(glow, -1, 1)) / 3; m = (g2 > 0) & (BAYER < g2 * .75); a[m] = (*BLOOD, 255); a[m & (g2 > .62)] = (*RED, 255)     # its light on the stones
        for x0, pts in BR:                                                                       # the small cracks
            if x0 not in edge: continue
            n = int(len(pts) * min(1., max(0., age(x0) - .03) / .14)); h = edge[x0][2]
            for k, (X, Y) in enumerate(pts[:n]):
                if edge[x0][3] < .3: break
                dot(a, X, Y + 1, INK); dot(a, X, Y, (GOLD if h > .8 and k < n * .3 else ORANGE if k < n * .55 else RED) if h > .5 else BLOOD if h > .15 else INK)
        for x, (y0, y1, h, o) in edge.items():                                                   # broken lip, dark wall, lava, the near lip
            Y0, Y1 = int(math.floor(y0)), int(math.ceil(y1)); dot(a, x, Y0 - 1, FL[0] if STR[x + 50, 1] > .3 else FL[1]); wall = max(1, int((Y1 - Y0) * .4))
            for v in range(Y0, Y1 + 1): dot(a, x, v, (INK if v == Y0 else WINE if h < .5 else BLOOD) if v - Y0 < wall else INK if v == Y1 else lava(x, v, t, h))
            dot(a, x, Y1 + 1, FL[0] if STR[x + 50, 2] > .45 else FL[1])
        if hw > .6:                                                                              # the hole
            H0 = heat(0, t)
            for x in range(-int(hw), int(hw) + 1):
                y0, y1 = lips(x, hw); D = y1 - y0; cut = .30 + .10 * STR[(x + 50) // 3, 5]
                for v in np.arange(math.floor(y0), math.ceil(y1) + 1):
                    k = (v - y0) / max(1., D); n = STR[((x + 50) // 3) % W, int(v) % 12]
                    dot(a, x, v, FL[0] if v < y0 + 1 else ((SIDE if n > .4 else SIDE2) if k < cut * .55 else (WINE if n > .5 else SIDE2) if k < cut * .8 else BLOOD) if k < cut else lava(x, v * 1.6, t, H0))
                base[x + PX] = lips(x, hw)[0] * .25; pw[x + PX] = H0 * min(1., hw / 14) * math.sqrt(max(0., 1 - (x / hw) ** 2)) * (5 + 13 * float(noise(x * .15 + 9, t * 5)))
        g = min(1., max(0., (t - RIFT["open"]) / .12)) * min(1., hw / 14); hot = 1 - (t - .24) / .7
        if hw > .6:
            for x, w, h, l, tone in far:
                if abs(x) < 29: slab(a, x * hw / 30, lips(x * hw / 30 * .98, hw)[0] + .5, w * min(1, hw / 20 + .3), h * g, l, tone, hot)
        k = np.ones(3) / 3; fire(a, base, np.convolve(pw, k, "same"), t, 1.7, 0 if s < 0 else -min(1., s / .1))
        if hw > .6:
            for x in range(-int(hw) - 1, int(hw) + 2):                                           # the near lip, thick enough to hide what the rig cuts off
                y1 = lips(min(max(x, -hw + .5), hw - .5), hw)[1]; th = 3.0 if hw > 16 else 2.0
                for v in np.arange(0, th + .5): dot(b, x, y1 + v, (GOLD if STR[(x + 50) % W, 3] > .8 else ORANGE if STR[(x + 50) % W, 3] > .45 else FL[0]) if v < 1 and H0 > .4 else FL[0] if v < 1 else FL[1] if v < 2 and GR[int(v) + 5, (x + 50) % W] > .3 else FL[2])
                low[min(W - 1, max(0, x + PX))] = 0 if abs(x) < hw * .45 else H0 * min(1., hw / 14) * 7 * float(noise(x * .2 + 30, t * 6))
            for x, w, h, l, tone in near: slab(b, x * hw / 30, lips(x * hw / 30 * .97, hw)[1] + 2.4, w * min(1, hw / 20 + .3), h * g, l, tone, hot)
            fire(b, np.where(low > 0, np.array([lips(min(max(q - PX, -hw + .5), hw - .5), hw)[1] for q in range(W)]), -99.), low, t, 8.3)
        for x, vx, vy, z, dl in fly:
            q = t - RIFT["open"] - dl
            if q > 0:
                X, Y = x + vx * q, 2 - vy * q + 330 * q * q
                if Y < 7:
                    for j in range(z): dot(a if z < 3 else b, X + j, Y, FL[0]); dot(a if z < 3 else b, X + j, Y + 1, RED if q < .1 else SIDE)
        for x, t0, v, life, ph in em:                                                            # sparks out of the whole length of it
            q = (t - t0) / life
            if 0 < q < 1 and x > head and heat(x, t0) > .5: dot(b if ph > 4 else a, x * (hw / 30 if abs(x) < 24 and hw > 3 else 1) + 2 * math.sin(ph + t * 11), -v * (t - t0), GOLD if q < .3 else ORANGE if q < .62 else RED)
        for t0, k in ((RIFT["open"], 1.), (RIFT["shut"] - .05, .6)):
            for x, rr, dl, rise, blow in puff:
                q = (t - t0 - dl) / .42
                if 0 < q < 1:
                    for j, c in enumerate(ASH):
                        rad = rr * (.5 + .5 * min(1, q * 4)) - 1.3 * j
                        if rad > .7: X, Y = PX + x * k + math.copysign(blow * q, x), PY + 6 - rad * .4 - rise * q - j; m = ((F.x - X) ** 2 + ((F.y - Y) / .62) ** 2 < rad * rad) & (GB > q * 1.2 - .25); b[m] = (*c, 255)
        if s > 0:                                                                                # the weight of the blade: the floor caves in, steps going down to the point, its outer stones tip inwards
            g = 1 - (1 - min(1., s / .12)) ** 3; die = max(0., (s - .40) / .26); X, Y = B.x - PX - TIP[0], (B.y - PY - TIP[1]) / .34; rad = np.hypot(X, Y); th = np.arctan2(Y, X); c0 = np.zeros((H, W), bool); keep = GB > die * 1.15 - .08
            for an, w, h in rim:
                if math.sin(an) < .2 and die < .5: slab(a, TIP[0] + math.cos(an) * 21 * g, TIP[1] + math.sin(an) * 21 * .34 * g + 1, w, h * g * (1 - .5 * die), -.5 * math.cos(an), 1, .6 - s * 3)
            for j, (r0, r1) in enumerate(((22, 12), (12, 0))):
                wob = .8 * np.sin(th * 5 + j); m = (rad < r0 * g + wob) & keep; tone = (FL[2], SIDE)[j]; sect = (np.abs(np.sin(th * (3.5 - j * .5) + j * 1.3)) < .06 * (1 + j)) 
                a[m] = (*tone, 255); a[m & sect] = (*(ORANGE if s < .07 else RED if s < .14 else INK), 255); e = m & (rad > r0 * g + wob - 1.2); a[e & (Y < -3)] = (*(SIDE2 if j else INK), 255); a[e & (Y >= 6)] = (*(FL[1] if j else FL[0]), 255); c0 |= m
            for an in (.35, 2.7, 3.6, 5.5):                                            # cracks out into the stones beyond
                for k in range(int(13 * g * (1 - die))): q = 22 + k; dot(a, TIP[0] + math.cos(an + .1 * math.sin(k * .9)) * q, TIP[1] + math.sin(an + .1 * math.sin(k * .9)) * q * .34, (ORANGE if s < .08 else RED if s < .16 else INK))
            if s < .3: m = (rad < 5.5 * (1 - s / .3)) & c0; a[m] = (*(WHITE if s < .06 else ORANGE if s < .16 else RED), 255)
            for sg, rr, dl, rise in blast:                                                       # dust driven out flat on both sides
                q = (s - dl) / .40
                if 0 < q < 1:
                    for j, c in enumerate(ASH):
                        rad2 = rr * (.45 + .55 * min(1, q * 4)) - 1.4 * j
                        if rad2 > .7: Xc, Yc = PX + TIP[0] + math.copysign(12, sg) + sg * 34 * (1 - (1 - q) ** 2.6), PY + 3 - rad2 * .4 - rise * q - j; m = ((F.x - Xc) ** 2 + ((F.y - Yc) / .6) ** 2 < rad2 * rad2) & (GB > q * 1.25 - .25); b[m] = (*c, 255)
            for x, vx, vy, z in chunk:                                                           # stones hop out of the floor
                Xc, Yc = TIP[0] + x + vx * s, TIP[1] + 2 - vy * s + 420 * s * s
                if Yc < 6:
                    for j in range(z): dot(b, Xc + j, Yc, FL[0]); dot(b, Xc + j, Yc + 1, FL[2]); dot(b, Xc + j, Yc + 2, SIDE2)
            for x, dl, h, L in fall:                                                             # what hung in the air is pulled down to the blade
                q = (s - dl) / .12
                if 0 < q < 1:
                    for k in range(L): dot(b, x + (TIP[0] - x) * .5 * q, -h * (1 - q * q) - k, ASH[2] if k < 2 else ASH[1])
            for an, v, life in hit:
                if s < life:
                    for k in (0, .012): q = max(0, s - k); dot(b, TIP[0] + v * q * math.cos(an), TIP[1] + v * q * math.sin(an) + 220 * q * q, WHITE if s < .04 else GOLD if s < .11 else ORANGE if s < .22 else RED)
        back.append(B); front.append(F)
    for q in (back, front):
        while not q[-1].a[..., 3].any(): q.pop()
    save(Path(sys.argv[1]), "enter_rift_back", back, 60.0, (PX, PY)); save(Path(sys.argv[1]), "enter_rift_front", front, 60.0, (PX, PY))


if __name__ == "__main__": main()
