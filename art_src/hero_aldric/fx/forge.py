"""The forge of Triple Ironbreaker: the legion's own, out of the ash on his plate (ash.py), its fallen smiths at the fires. The shield throws the enemy into the air and
their anvil settles under it; as his blade pins it there, two of them ride the great hammer down on both: the anvil cracks red, bursts in two and the molten iron
flies; then hall, hammer and men are ash again and go home.
forge_far (the hall), anvil (behind the enemy), hammer (over all). Origin: the enemy's feet at home.
Usage: python -I forge.py <out: assets/sprites/vfx/hero_aldric> [names]"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import ruin as RUIN  # noqa: E402
import ash as ASH  # noqa: E402
from castle import Part, masonry  # noqa: E402
from cuts3 import GOLD, ORANGE, RUST, STEEL, WHITE, Frame, dust, save  # noqa: E402

W, H, OX, GY = 268, RUIN.H, 204.0, RUIN.GY
T0, THRUST, RISE, PIN, SPLIT = 0.16, 0.55, 0.85, 1.30, 1.44
HAZE = ((44, 50, 62), (58, 66, 80), (72, 81, 95), (86, 96, 110), (106, 117, 129))
IRON = ((16, 16, 24), (36, 37, 49), (56, 58, 73), (84, 88, 104), (128, 134, 148), (196, 202, 210))
HAZE = tuple(tuple(int(v) for v in np.array(c) * 0.8 + ASH.ashen(c) * 0.2) for c in HAZE); SH, COMES, HOME = (H, W), (OX - 113.0, GY - 38.0), (OX - 26.0, GY - 42.0)      # his plate as he sets out, and over the pinned enemy
F0, F1, F2, F3 = (96, 40, 34), (190, 78, 36), (246, 158, 58), (255, 226, 140)


def hall():
    """The wall of the hall: buttresses, a corbel table, three furnace mouths (left open), stacks above."""
    w, h = 268, 82; p = Part(0, w, h, 0, 3); masonry(p, 0, w, 22, HAZE, 3, False)
    for x in range(w):
        for y in (22, 23, 24): p.im[y, x] = HAZE[4 if y == 22 else 3 if y == 23 else 0]
        if x % 6 < 3: p.im[25:28, x] = HAZE[2]; p.im[28, x] = HAZE[0]
    for b in (0, 62, 124, 186, 250): masonry(p, b, b + 14, 16, HAZE, b + 1, True); p.im[16:18, b:b + 14] = HAZE[4]; p.im[19, b:b + 14] = HAZE[0]
    for b, top in ((22, 2), (86, 5), (146, 0), (214, 4)):                                                     # stacks
        masonry(p, b, b + 12, top + 3, HAZE, b, True); p.im[top:top + 3, b - 1:b + 13] = HAZE[3]; p.on[top:top + 3, b - 1:b + 13] = True; p.im[top, b - 1:b + 13] = HAZE[4]; p.im[top + 3, b:b + 12] = HAZE[0]
        p.on[:22, :][:, b + 12:b + 13] &= False
    mouths = []
    for cx in (38, 100, 162, 225):                                                                       # the mouths
        r = 15; y0 = h - 34
        for y in range(y0 - r - 3, h):
            for x in range(cx - r - 3, cx + r + 4):
                d = math.hypot(x + 0.5 - cx, min(0, y - y0)); dx = abs(x + 0.5 - cx)
                if (y < y0 and d <= r + 3) or (y >= y0 and dx <= r + 3):
                    inside = (y < y0 and d <= r) or (y >= y0 and dx <= r and y < h - 5); a = int(math.degrees(math.atan2(y0 - y, x - cx)) // 18) if y < y0 else y // 5
                    p.im[y, x] = (30, 22, 30) if inside else HAZE[1 + (a % 3)] if a % 1 == 0 else HAZE[0]
        mouths.append((cx, y0, r))
    return p, mouths


def forge_far(frames=124):
    rng = np.random.default_rng(4); p, mouths = hall(); x0 = 0; out = []; w = p.im.shape[1]; P = [(rng.uniform(x0, W), rng.uniform(0, 0.2), rng.uniform(-30, 30), rng.uniform(0, 9), rng.uniform(1.2, 3.2)) for _ in range(46)]
    em = [(rng.integers(0, 4), rng.uniform(0, 1), rng.uniform(-13, 13), rng.uniform(0.5, 1.1), rng.uniform(-14, 14)) for _ in range(56)]; chains = [(66, 44, 0.0, True), (78, 30, 1.0, False), (128, 38, 2.0, True), (190, 34, 3.0, True), (12, 36, 4.0, False), (246, 40, 5.0, True)]
    wall = ASH.Body(SH, ASH.stone(SH, p.im[:p.h], p.on[:p.h], x0, GY - p.h), (0, GY - p.h, W, GY), T0 + 0.03, 0.20, 1.50, 0.24, 61, 7, 4, 0.0, 1); smiths = []
    for n, (sx, y, deep, con, kind) in enumerate(((66, GY - 4, 0.42, 0.75, "lift"), (128, GY - 3, 0.34, 0.8, "haul"), (22, GY - 5, 0.5, 0.7, "guard"))):                                    # the legion's smiths, at their fires
        beat = (lambda t, n=n: int(t * 9 + n) % 3) if kind != "haul" else (lambda t: 0 if t < THRUST else 1 if t < RISE else 3 if t < PIN else 4)
        smiths.append(ASH.Body(SH, ASH.still(SH, sx, y, beat, deep, con, kind=kind), (sx - 26, y - 56, sx + 26, y), T0 + 0.10 + 0.02 * n, 0.16, 1.47 + 0.03 * n, 0.18, 64 + n, 3, 3, 0.0, 2))
    G = np.array([g for b in (wall, *smiths) for g in b.grains(COMES, HOME)], float); floor = ASH.pool(SH, 5, 0, W, GY, T0 + 0.05, 1.7, 90)
    for i in range(frames):
        t = T0 + i / 60; f = Frame(W, H); y0 = GY - p.h; lit = min(1.0, max(0.0, (t - T0 - 0.20) / 0.16)); heat = 0.35 + 0.25 * (t > THRUST) + 0.2 * (t > RISE) + 0.45 * (t > PIN) * math.exp(-2.2 * max(0, t - PIN))
        wall.draw(f, t); there = f.a[..., 3] > 0
        for k, (cx, my, r) in enumerate(mouths):                                                     # fire in tongues, brighter with every blow
            for dx in range(-r, r + 1, 1):
                x = x0 + cx + dx
                if not 0 <= x < W: continue
                top = 34 + math.sqrt(max(0, r * r - dx * dx)) - 5; hh = (0.5 + 0.5 * math.cos(dx / r * 1.45)) * (15 + 30 * heat) * (0.72 + 0.28 * math.sin(t * 17 + dx * 0.9 + k * 2) * math.sin(t * 11 + dx * 0.43)); hh = min(hh, top) * lit
                for q, col in ((1.0, (74, 46, 48)), (0.82, (140, 72, 52)), (0.52, (192, 120, 70)), (0.22, (222, 180, 116))):
                    b = y0 + p.h - 5; ya = int(b - hh * q); f.a[max(0, ya):min(GY, b), x] = (*col, 255) if ya < min(GY, b) else f.a[max(0, ya):min(GY, b), x]
            for g in range(-10, 11, 5):                                                              # the grate
                x = x0 + cx + g
                if 0 <= x < W: f.a[min(GY, y0 + p.h - 15):min(GY, y0 + p.h - 5), x] = (*HAZE[0], 255)
        f.a[~there] = 0                                                                              # no fire where the wall is not yet, or no longer
        for b in smiths: b.draw(f, t)
        if t > T0 + 0.12 and t < 1.56:
            for cx, l, ph, hook in chains:                                                          # chains from beams out of sight
                sw = 0.05 * math.sin(t * 3 + ph) + sum(0.12 * math.exp(-4 * (t - b)) * math.sin(26 * (t - b) + ph) for b in (THRUST, RISE, PIN) if t > b); drop = min(1, (t - T0 - 0.12) / 0.14); L = l * drop + 14
                for j in range(0, int(L), 3): x, y = cx + math.sin(sw) * j, j * math.cos(sw); f.line(x, y, x, y + 1.6, 2.4 if j % 6 else 1.2, 2.4 if j % 6 else 1.2, HAZE[0 if j % 6 else 1])
                x, y = cx + math.sin(sw) * L, L
                if hook: f.line(x, y, x + 2.5, y + 4, 2.6, 2.6, HAZE[0]); f.line(x + 2.5, y + 4, x - 2, y + 6.5, 2.4, 2.0, HAZE[0]); f.line(x - 2, y + 6.5, x - 3.6, y + 3.5, 2.0, 1.0, HAZE[0])
        for k, ph, dx, sp, vx in em:                                                                 # embers off the fires
            u = (t * sp + ph) % 1; x = x0 + mouths[k][0] + dx + vx * u; y = GY - 12 - 78 * u
            if T0 + 0.3 < t < 1.55: f.disc(x, y, 1.1 * (1 - 0.6 * u), F3 if u < 0.25 else F2 if u < 0.55 else F1 if u < 0.8 else F0)
        floor(f, t); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(GY))


def make_anvil():
    """60 x 19: the face, the horn to the left, the heel, the waist, the spread foot. (im, on)"""
    w, h = 66, 21; im = np.zeros((h, w, 3), np.uint8); on = np.zeros((h, w), bool); r = np.random.default_rng(5); cx = 38.0
    for y in range(h):
        for x in range(w):
            u, v = x + 0.5, y + 0.5; dx = u - cx
            if v < 8: lo = 18 if v > 1 else 19; horn = 1 + (v - 0.5) ** 1.25 * 1.05; a, b = (horn if v < 7 else 14), 62 - max(0, v - 5) * 1.4
            elif v < 14: q = (v - 8) / 6; half = 15 - 4.5 * math.sin(math.pi * min(1, q * 0.9 + 0.1)); a, b = cx - half, cx + half
            else: half = 14 + (v - 14) * 1.9; a, b = cx - half, cx + half
            if not a <= u <= b: continue
            on[y, x] = True; e = min(u - a, b - u); t = 2
            if v < 1.2: t = 5
            elif v < 2.4: t = 4
            elif v < 6: t = 3 if u < 30 else 2
            elif v < 8: t = 1
            elif v < 14: t = 3 if dx < -5 else 2 if dx < 5 else 1
            elif v < 15.4: t = 4 if dx < 6 else 3
            else: t = 3 if dx < -8 else 2 if dx < 10 else 1
            if e < 1 or v > h - 1: t = 0
            elif r.random() < 0.07: t = max(1, t - 1)
            if 46 <= x <= 49 and 1 < v < 4: t = 0                                                   # the hardy hole
            im[y, x] = IRON[t]
    return im, on


BRONZE = ((44, 26, 26), (96, 56, 40), (150, 92, 54), (206, 140, 78), (250, 202, 128)); WOOD = ((30, 20, 22), (58, 38, 34), (86, 56, 44), (118, 78, 56), (150, 104, 72)); HAFT = 88


def make_hammer():
    """The great hammer of the order, 80 wide: a steel head with two flared faces, bronze straps and rivets, a carved border, a medallion with the sign of the
    order and a socket with langets; a long haft of dark wood, bound in leather and ringed, to a pommel with a loop of chain."""
    w, hh = 80, 46; h = HAFT + hh; im = np.zeros((h, w, 3), np.uint8); on = np.zeros((h, w), bool); r = np.random.default_rng(6); cx = w / 2

    def px(x, y, c):
        if 0 <= x < w and 0 <= y < h: im[y, x] = c; on[y, x] = True
    for y in range(6, HAFT + 6):                                                                     # the haft: round, lit from the left
        half = 3.6 if y > 14 else 3.9
        for x in range(int(cx - 6), int(cx + 6)):
            u = x + 0.5 - cx
            if abs(u) > half + 1: continue
            grain = (int(y * 0.37 + math.sin(y * 0.21 + x) * 1.3) + x) % 5 == 0; t = 3 if u < -1.6 else 2 if u < 1 else 1
            wrap = 16 <= y < 58
            if wrap: q = (y + int(u * 0.9)) % 6; col = (24, 18, 22) if q == 0 else ((112, 66, 58), (88, 50, 46), (62, 36, 36))[0 if u < -1.2 else 1 if u < 1.4 else 2] if q < 5 else (46, 28, 30)
            else: col = WOOD[max(1, t - (1 if grain else 0))] if not (u < -2.4 and not grain) else WOOD[4]
            px(x, y, (14, 12, 18) if abs(u) > half else col)
    for y0, n, wd in ((14, 3, 5.4), (36, 2, 4.8), (58, 3, 5.4), (74, 4, 5.8)):                                       # rings
        for y in range(y0 - 1, y0 + n + 1):
            for x in range(int(cx - wd - 1), int(cx + wd + 2)):
                u = x + 0.5 - cx
                if abs(u) <= wd + 1: px(x, y, BRONZE[0] if abs(u) > wd or y in (y0 - 1, y0 + n) else BRONZE[4 if u < -2.5 and y == y0 else 3 if u < 0 else 2 if u < 3 else 1])
    for y in range(0, 14):                                                                           # the pommel
        for x in range(int(cx - 9), int(cx + 9)):
            u, v = x + 0.5 - cx, y + 0.5 - 7; d = math.hypot(u, v * 1.05)
            if d < 7: px(x, y, BRONZE[0] if d > 6 else BRONZE[4 if u + v < -4.4 else 3 if u + v < 0 else 2 if u + v < 4 else 1])
            if d < 2.8: px(x, y, (30, 12, 16) if d > 2 else (101, 82, 108) if u + v > -0.5 else ASH.PALE)
    T = HAFT
    for y in range(T, h):                                                                            # the head
        v = y - T + 0.5
        for x in range(w):
            u = x + 0.5 - cx; a = abs(u); face = v > hh - 11 or v < 10; half = (38.5 if v > hh - 11 else 36.5) if face else 31.5 + 1.6 * abs(v - 23) / 13
            e_v = min(v, hh - v); bev = max(0.0, 3.4 - e_v) * 1.1; e = half - bev - a
            if e < 0: continue
            t = 4 if u < -half + 7 else 3 if u < -4 else 2 if u < half * 0.55 else 1
            if face:
                k = (hh - v) if v > hh - 11 else v
                t = 5 if (v > hh - 1.8 and a < half - 3) else 4 if k < 3.4 else t if k < 8.6 else 1 if k < 9.8 else 0
                if 3.4 < k < 8.6 and (x // 2 + (0 if v < 10 else 1)) % 4 == 0 and int(k) in (5, 6): t = 0   # the carved border
                elif int(k) == 7 and (x // 2 + (0 if v < 10 else 1)) % 4 == 1: t = min(5, t + 1)
                if r.random() < 0.05: t = max(1, t - 1)
                col = IRON[t]
            else:
                col = IRON[max(1, t - 1)] if r.random() < 0.10 else IRON[t]
                if a > half - 3.2 and u > 0: col = IRON[1]
                if 11.8 < v < hh - 12.8 and 17.4 < a < 23.6:                                           # the straps, with their rivets
                    q = a - 17.4; col = BRONZE[0] if q < 0.9 or q > 5.2 else BRONZE[(4 if q < 2 else 3 if q < 4 else 2) if u < 0 else (3 if q < 2 else 2 if q < 4 else 1)]
                    if 1.6 < q < 4.8 and int(v) in (14, 15, 22, 23, 30, 31): col = BRONZE[4] if (int(v) % 2 == 0) and q < 3.4 else BRONZE[0] if int(v) % 2 else BRONZE[3]
                elif 25.4 < a < 29.4 and 13 < v < hh - 14: col = ASH.LAMP if (int(v) + int(a)) % 5 in (0, 1) and int(a) % 2 == 0 else (70, 55, 77) if (int(v) + int(a)) % 5 == 2 else col          # letters, ash in them
            if e < 1 or v < 1: col = IRON[0]
            px(x, y, col)
    for y in range(T + 9, T + 36):                                                                     # the medallion
        for x in range(int(cx - 15), int(cx + 15)):
            u, v = x + 0.5 - cx, y + 0.5 - (T + 22.5); d = math.hypot(u, v)
            if d > 13.4: continue
            if d > 12.4: col = IRON[0]
            elif d > 9.6: col = BRONZE[4 if u + v < -10 else 3 if u + v < 0 else 2 if u + v < 10 else 1]
            elif d > 8.6: col = BRONZE[0]
            else:
                col = (58, 34, 46) if u + v < 0 else (42, 24, 36); arm = (abs(u) < 1.6 + 0.12 * abs(v) and abs(v) < 7.2) or (abs(v + 1) < 1.5 + 0.14 * abs(u) and abs(u) < 6.4)
                if arm: col = (236, 214, 178) if u + v < -1.5 else (196, 156, 116) if u + v < 3 else (140, 98, 78)
            if 10.4 < d < 11.6 and int(math.degrees(math.atan2(v, u)) + 360) % 45 < 9: col = BRONZE[0]
            px(x, y, col)
    for y in range(T - 6, T + 11):                                                                     # the socket and its langets
        for x in range(int(cx - 10), int(cx + 10)):
            u = x + 0.5 - cx; wd = 8.4 if y < T + 1 else 6.4 - max(0, y - T - 6) * 1.1
            if abs(u) < wd: px(x, y, IRON[0] if abs(u) > wd - 1 or y == T - 6 else IRON[5 if u < -4 and y < T else 4 if u < -2 else 3 if u < 2 else 2])
            if y in (T - 3, T + 4) and int(abs(u)) in (3,): px(x, y, BRONZE[4 if u < 0 else 2])
    return im, on


ANVIL, HAMMER = make_anvil(), make_hammer(); AX, HX = OX + 5, OX + 13                                # where they stand; the enemy has been driven about 17 px off its place


def paste(f, pic, x0, y0, low=None, hot=0.0):
    im, on = pic; h, w = on.shape; x0, y0 = int(round(x0)), int(round(y0)); a, b, c, d = max(0, x0), min(W, x0 + w), max(0, y0), min(H if low is None else low, y0 + h)
    if a >= b or c >= d: return
    m = on[c - y0:d - y0, a - x0:b - x0]; part = im[c - y0:d - y0, a - x0:b - x0].astype(float)
    if hot > 0: part = part * (1 - hot) + np.array(F2) * hot
    f.a[c:d, a:b][m] = np.concatenate([part.astype(np.uint8)[m], np.full((m.sum(), 1), 255, np.uint8)], 1)


def anvil(frames=84, t0=0.90):
    rng = np.random.default_rng(9); im, on = ANVIL; h, w = on.shape; out = []; b0 = t0 + 0.02; crack = np.cumsum(rng.choice((-1, 0, 1, 1), h)); crack = crack - int(crack.mean()) + 38; xs = np.arange(w)[None, :]; left, right = on & (xs < crack[:, None]), on & (xs >= crack[:, None])
    P = [(AX + rng.uniform(-26, 26), SPLIT - t0 + rng.uniform(0, 0.05), rng.uniform(-190, 190), rng.uniform(0, 16), rng.uniform(1.6, 4.4)) for _ in range(40)]
    veins = [(rng.uniform(-22, 22), rng.uniform(4, 17), rng.uniform(-2.6, 2.6), rng.uniform(5, 13)) for _ in range(9)]
    up = ASH.Body(SH, ASH.stone(SH, im, on, AX - 38, GY - h + 1), (AX - 38, GY - h, AX + 28, GY), b0, 0.12, 9.0, 0.1, 71, 4, 3, 0.0, 3); G = list(up.grains((OX - 34.0, GY - 34.0), HOME))
    for _ in range(170): s = rng.choice((-1, 1)); life = rng.uniform(0.16, 0.30); G.append((AX + s * rng.uniform(8, 44), GY - rng.uniform(0, 18), HOME[0] + rng.uniform(-9, 9), HOME[1] + rng.uniform(-9, 9), 1.62 + rng.uniform(0, 0.24), life, rng.normal(3, 12), rng.choice((1, 1, 2, 2, 3, 3, 4)), 1 + (rng.random() < 0.3), 1))
    G = np.array(G, float)
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H); k = 1.0; jolt = 2.4 * math.exp(-16 * (t - PIN)) if t > PIN else 0; x0, y0 = AX - 38, GY - (h - 1) * k + jolt
        if t < SPLIT:
            if t < b0 + 0.26: up.draw(f, t)
            else: paste(f, ANVIL, x0, y0, GY)
            if t > PIN:
                u = min(1.0, (t - PIN) / 0.10); c0, c1 = (WHITE, GOLD) if t < PIN + 0.05 else (F3, F2)
                for y in range(int(h * u)): f.line(x0 + crack[y], y0 + y, x0 + crack[min(h - 1, y + 1)], y0 + y + 1, 3.0 * (0.5 + 0.8 * (t - PIN) / 0.14), 3.0, c1); f.line(x0 + crack[y], y0 + y, x0 + crack[min(h - 1, y + 1)], y0 + y + 1, 1.2, 1.2, c0)
                for dx, y, dy, l in veins: s = 1 if dx > 0 else -1; f.line(x0 + crack[int(y)], y0 + y, x0 + crack[int(y)] + s * l * u, y0 + min(h - 2, max(1, y + dy * u)), 1.7, 0.6, F2)
        else:
            z = t - SPLIT; gone = max(0.0, (t - 1.62) / 0.26)
            for half, s in ((left, -1), (right, 1)):
                a = s * 34 * (1 - math.exp(-7 * z)); px = AX + s * (15 + 13 * (1 - math.exp(-6 * z))); py = GY - 9 - 16 * math.sin(min(1.0, z / 0.22) * math.pi) + 2
                g = Frame(W, H); RUIN.put(g, im, half, 38 + s * 13, 11, a, px, py); m = g.a[..., 3] > 0
                e = np.random.default_rng(3).random((H, W)) * 0.6 + 0.4 * np.abs(g.x - px) / 24; hot = m & (np.abs(g.x - (px - s * 13)) < 5 - 9 * z); g.a[hot] = (*(F3 if z < 0.12 else F2 if z < 0.3 else F1), 255)
                if gone > 0: q = m & (e < gone + 0.2); g.a[q, :3] = ASH.ashen(g.a[q, :3]).astype(np.uint8); g.a[m & (e < gone)] = 0
                m = g.a[..., 3] > 0; f.a[m] = g.a[m]
        dust(f, t - t0, P, GY, 0.5); ASH.fly(f, G, t); out.append(f)
    return out, (OX, float(GY))


HANG, DROP = 46, 1.13                                                                                 # how high it is held while the ash settles, and when it comes down


def hammer(frames=84, t0=0.98):
    """Two of the fallen stand on its head with their hands on the haft, and bring it down with their weight."""
    H1, gy = H + 90, GY + 90; S1 = (H1, W)
    rng = np.random.default_rng(12); im, on = HAMMER; h, w = on.shape; rest = int(gy - 42 - h); out = []; x0 = int(round(HX - w / 2)); men = [(HX - 19, 0.16, 1.0), (HX + 21, 0.16, 1.0)]
    ring = [(rng.uniform(0, 360), rng.uniform(150, 460), rng.uniform(0.14, 0.40)) for _ in range(96)]; melt = [(rng.uniform(-168, -12), rng.uniform(140, 430), rng.uniform(1.8, 4.2), rng.uniform(0, 0.07)) for _ in range(64)]

    def whole(dy, pose):
        """The hammer and its men dy over where it comes to rest."""
        rgb, o = ASH.stone(S1, im, on, x0, rest - dy)(0); rgb, o = rgb.copy(), o.copy()
        for n, (mx, deep, con) in enumerate(men):
            a, b = ASH.still(S1, mx, rest - dy + HAFT + 2, pose, deep, con, kind="lift" if pose < 0 else "haul")(0)
            if n: a, b = a[:, ::-1], b[:, ::-1]; q = int(round(2 * mx - (W - 1))); a, b = np.roll(a, q, 1), np.roll(b, q, 1)                                       # the second faces him
            rgb[b] = a[b]; o |= b
        return rgb, o
    P0, P1 = whole(HANG, 3), whole(0, 4); box = lambda dy: (x0, rest - dy, x0 + w, rest - dy + h); A = ASH.Body(S1, lambda t: P0, box(HANG), t0, 0.12, 9.0, 0.1, 75, 4, 3, 0.0, 2); B = ASH.Body(S1, lambda t: P1, box(0), -9.0, 0.1, PIN + 0.13, 0.19, 76, 4, 3, 0.0, 3)
    G = np.array(A.grains((HX - 44, gy - 64), HOME) + B.grains((0, 0), (HOME[0], HOME[1] + 90)), float); low = np.arange(H1)[:, None]
    for i in range(frames):
        t = t0 + i / 60; f = Frame(W, H1); u = min(1.0, max(0.0, (t - DROP) / (PIN - DROP)))
        if t < DROP: A.draw(f, t)
        elif t < PIN:
            d = int(round(HANG * u ** 2.0 - 5 * math.sin(math.pi * min(1.0, u / 0.35)) * (u < 0.35))); rgb, o = P0; q = np.roll(o, d, 0) & (low >= max(0, d)); f.a[q] = np.concatenate([np.clip(np.roll(rgb, d, 0)[q], 0, 255).astype(np.uint8), np.full((q.sum(), 1), 255, np.uint8)], 1); y = rest - HANG + d
            for dx in (-34, -25, 27, 35): f.line(HX + dx, y + HAFT - 30 * u - 4, HX + dx, y + HAFT - 1, 0.3, 1.8, WHITE if abs(dx) < 28 else STEEL)
        else: B.draw(f, t)
        ASH.fly(f, G, t)
        z = t - PIN
        if z >= 0:                                                                                   # the ring of the blow, and what it throws
            cy = gy - 24
            if z < 0.17:
                q = z / 0.17; r = 16 + 84 * (1 - (1 - q) ** 2); wd = 4.0 * (1 - q) + 0.4; pts = [(HX + r * math.cos(k * math.pi / 24), cy + r * 0.36 * math.sin(k * math.pi / 24)) for k in range(49)]
                for (a, b), (c, d) in zip(pts, pts[1:]): f.line(a, b, c, d, wd, wd, WHITE if q < 0.3 else GOLD if q < 0.7 else ORANGE)
            for a, v, life in ring:
                if z < life: q = math.radians(a); g = lambda s: (HX + math.cos(q) * (16 + v * (s - 0.7 * s * s)), min(gy, cy + math.sin(q) * (6 + v * 0.62 * s) + 210 * s * s)); q1 = z / life; f.line(*g(z), *g(max(0, z - 0.034)), 1.8 * (1 - 0.4 * q1), 0.3, WHITE if q1 < 0.25 else GOLD if q1 < 0.55 else ORANGE if q1 < 0.8 else RUST)
        z = t - SPLIT
        if 0 <= z < 0.42:                                                                            # jets of it out of the broken anvil
            for dx, high, w0, lag, tilt in ((0, 86, 9, 0.0, 2), (-15, 52, 6.5, 0.025, -13), (16, 60, 7, 0.015, 12)):
                q = (z - lag) / 0.36
                if not 0 <= q < 1: continue
                hh = high * (1 - (1 - min(1, q / 0.38)) ** 2.2); foot = hh * max(0.0, (q - 0.45) / 0.55) ** 1.3; wd = w0 * (1 - 0.55 * q)
                for share, c in ((1.0, F1), (0.68, F2), (0.36, F3 if q > 0.2 else WHITE)):
                    for k in range(12):
                        u0, u1 = k / 12, (k + 1) / 12; p = lambda u: (HX - 8 + dx + tilt * u * u + 1.7 * math.sin(u * 9 - t * 40 + dx), gy - foot - (hh - foot) * u); f.line(*p(u0), *p(u1), wd * share * (1 - 0.8 * u0), wd * share * (1 - 0.8 * u1), c)
        if z >= 0:                                                                                   # molten iron
            for a, v, r, b in melt:
                s = z - b; q = math.radians(a); X, Y = HX - 6 + math.cos(q) * v * s, gy - 10 + math.sin(q) * v * s + 480 * s * s
                if s >= 0 and Y < gy: k = 1 - min(0.7, s * 1.2); vx, vy = math.cos(q) * v, math.sin(q) * v + 960 * s; n = math.hypot(vx, vy); l = 3 + n * 0.022; f.line(X, Y, X - vx / n * l, Y - vy / n * l, r * k * 1.5 + 0.8, 0.5, F1); f.line(X, Y, X - vx / n * l * 0.6, Y - vy / n * l * 0.6, r * k * 0.9 + 0.4, 0.4, F3 if s < 0.22 else F2)
                elif s >= 0 and s < 0.62: X = HX - 6 + math.cos(q) * v * min(s, (-math.sin(q) * v / 480)); f.line(X - r * 1.6, gy, X + r * 1.6, gy, 1.7, 1.7, F2 if s < 0.4 else F1 if s < 0.52 else F0)
        out.append(f)
    return out, (OX, float(gy))


def rise(): return RUIN._streak("rise", 0.795, 0.90, 4.6)


if __name__ == "__main__":
    for name in ("forge_far", "anvil", "hammer", "rise"):
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        fr, piv = globals()[name](); save(Path(sys.argv[1]), name, fr, 60.0, piv)
