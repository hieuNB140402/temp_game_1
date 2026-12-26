"""Valeria's state effects, on the heroes' pixel (4.963 pt; units and cells: fxkit.py), 60 pictures a second: python -I states.py <out dir> [names]"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, Z, cells, grain_of, save  # noqa: E402
WHITE, STEEL, GREY = (255, 250, 244), (196, 200, 214), (120, 122, 142)
GOLD, EMBER = (255, 214, 120), (190, 110, 44)
HOT, RED, CRIM, WINE = (255, 170, 150), (226, 40, 52), (160, 20, 36), (84, 12, 28)


def hit_sparks():
    """The blow lands on the breastplate: a long cut of light goes through it and opens red, steel and gold chips fly back over her and fall,
    drops of crimson are drawn out along their way, and dust runs from under the foot that is dragged back."""
    rng = np.random.default_rng(11); W, H, cx, cy, gy = 92, 82, 54.0, 28.0, 73.0; out = []
    chips = [(rng.uniform(150, 262), rng.uniform(70, 165), rng.uniform(0.20, 0.38), k % 3 == 0) for k in range(11)]
    drops = [(rng.uniform(140, 235), rng.uniform(35, 90), rng.uniform(0.24, 0.40), rng.uniform(0.6, 1.25)) for _ in range(12)]
    dust = [(rng.uniform(66, 78), rng.uniform(14, 40), rng.uniform(3, 13), rng.uniform(0.6, 1.35)) for _ in range(13)]
    for i in range(30):
        t = i / 60; f = Frame(W, H)
        for x0, v, up, r in dust:   # behind everything
            u = t / 0.46
            if u < 1: f.disc(x0 - v * (1 - (1 - u) ** 2) * 0.6, gy - up * u, r * (1 - u) + 0.35, (128, 122, 124) if u < 0.35 else (92, 90, 98))
        if t < 0.17:
            u = t / 0.17; grow = 1 - (1 - min(1, u * 2.6)) ** 3; thin = (1 - u) ** 0.8; q = math.radians(-154)
            for l, w, col in ((30, 6.2, WINE), (28, 4.6, RED), (24, 2.7, WHITE if u < 0.6 else HOT)):
                a, b = l * grow, l * 0.62 * grow; dx, dy = math.cos(q), math.sin(q)
                f.line(cx, cy, cx + dx * a, cy + dy * a, w * thin, 0.25, col); f.line(cx, cy, cx - dx * b, cy - dy * b, w * thin, 0.25, col)
        if t < 0.085:
            u = t / 0.085; l = 13 * (0.55 + 0.45 * u)
            for ang in (62, 242): x, y = cx + math.cos(math.radians(ang)) * l, cy + math.sin(math.radians(ang)) * l; f.line(cx, cy, x, y, 3.4 * (1 - u) + 0.5, 0.3, WHITE)
            f.disc(cx, cy, 3.6 * (1 - u) + 0.6, WHITE)
        for a, v, life, sz in drops:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * s, cy + math.sin(q) * v * s + 150 * s * s); k = 1 - 0.6 * t / life
                f.line(*at(t), *at(max(0, t - 0.035)), sz * 1.5 * k, 0.3, CRIM if t > 0.10 else RED)
        for a, v, life, gold in chips:
            if 0.01 < t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - 0.7 * s * s), min(gy, cy + math.sin(q) * v * s + 230 * s * s)); u = t / life
                f.line(*at(t), *at(max(0, t - 0.045)), 1.5 * (1 - 0.5 * u), 0.3, (GOLD if gold else STEEL) if u < 0.7 else (EMBER if gold else GREY)); x, y = at(t)
                if u < 0.6: f.disc(x, y, 0.6, WHITE)
        out.append(f)
    return out, (cx, cy)


def glide_dust():
    """The dodge: two shades of her, grey going to crimson, stay on the way back and crumble from the front; a puff where the right foot springs off,
    a thin line of dust with a few sparks along the drag of the left heel, a small puff where she stops. The origin is where she stood."""
    rng = np.random.default_rng(23); W, H, ox, gy = 126, 88, 66.0, 84.0; out = []; back = 18.3
    slide = lambda t: back * (1 - 2 ** (-10 * min(t, 0.12) / 0.11))
    P = [(ox - 22 + rng.uniform(-3, 4), 0.0, rng.uniform(4, 16), rng.uniform(2, 7), rng.uniform(0.7, 1.5)) for _ in range(8)]
    for k in range(17):   # along the heel's drag: born as it passes
        u = k / 16; P.append((ox + 21 - back * u + rng.uniform(-1, 1), 0.012 + 0.16 * u, rng.uniform(-3, 6), rng.uniform(2, 6), rng.uniform(0.55, 1.2)))
    P += [(ox - 22 - back + rng.uniform(-3, 2), 0.085, -rng.uniform(5, 18), rng.uniform(2, 7), rng.uniform(0.7, 1.4)) for _ in range(8)]
    S = [(0.03 + 0.012 * k, rng.uniform(18, 46), rng.uniform(26, 52)) for k in range(6)]
    grain = grain_of(rng, H, W); shades = []
    for k, (dx, born, life, dim, lit, alpha) in enumerate(((0.0, 0.0, 0.30, (58, 52, 66), (150, 146, 160), 150), (-9.0, 0.03, 0.32, (92, 18, 34), (222, 66, 72), 170))):
        a = np.asarray(Image.open(Path(__file__).parent / f"shade_{k}.png")); on = np.zeros((cells(H), cells(W)), bool); tone = np.zeros(on.shape)
        y0, x0 = round((gy - 102) / Z), round((ox + dx - 45) / Z); a = a[max(0, -y0):]; y0 = max(0, y0); h, w = a.shape[:2]; h = min(h, on.shape[0] - y0); w = min(w, on.shape[1] - x0)
        on[y0:y0 + h, x0:x0 + w] = a[:h, :w, 3] > 0; tone[y0:y0 + h, x0:x0 + w] = a[:h, :w, :3].mean(2) / 255
        inner = on & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
        shades.append((born, life, on, inner, tone, dim, lit, alpha, ox + dx))
    for i in range(33):
        t = i / 60; f = Frame(W, H)
        for born, life, on, inner, tone, dim, lit, alpha, mid in shades:
            u = (t - born) / life
            if not 0 <= u < 1: continue
            eaten = 1.5 * max(0.0, u - 0.18) / 0.82; stay = grain * 0.55 + (0.5 - (f.x - mid) / 90.0) * 0.95 > eaten   # from the enemy's side
            al = int(alpha * (1 - 0.55 * u)); mix = lambda q: tuple(int(a + (b - a) * q) for a, b in zip(dim, lit))
            for lo, hi, q in ((0.0, 0.25, 0.0), (0.25, 0.5, 0.35), (0.5, 1.1, 0.7)): f.put(inner & stay & (tone >= lo) & (tone < hi), mix(q), al)
            f.put(on & ~inner & stay, lit, min(255, al + 40))
        for x, born, vx, up, r in P:
            u = (t - born) / 0.34
            if 0 <= u < 1: f.disc(x + vx * 0.34 * u, gy - up * u ** 0.8, r * (1 - u) + 0.35, (150, 144, 146) if u < 0.3 else (112, 108, 114) if u < 0.65 else (84, 82, 92))
        for born, vx, vy in S:
            s = t - born
            if 0 <= s < 0.13:
                x0 = ox + 21 - slide(born); at = lambda q: (x0 + vx * q, min(gy, gy - vy * q + 260 * q * q)); f.line(*at(s), *at(max(0, s - 0.03)), 1.2, 0.3, GOLD if s < 0.06 else EMBER)
        out.append(f)
    return out, (ox, gy)


def gold_cross():
    """The parry: where the blades meet a small white star, an X of gold sparks thrown along its four arms, and a ring of gold light that opens, thins and
    breaks into pieces; a few chips fall."""
    rng = np.random.default_rng(31); W, H, cx, cy = 84, 84, 42.0, 40.0; out = []
    arms = [(a + rng.uniform(-9, 9), rng.uniform(75, 190), rng.uniform(0.16, 0.30)) for a in (-52, 52, 128, -128) for _ in range(5)]
    chips = [(rng.uniform(-160, -20), rng.uniform(35, 90), rng.uniform(0.28, 0.44)) for _ in range(10)]
    f0 = Frame(W, H); ang = np.degrees(np.arctan2(f0.y - cy, f0.x - cx)); tilt = math.radians(-6)   # the ring is seen from the side, standing on the blade: narrow, so that her face stays clear
    rx, ry = (f0.x - cx) * math.cos(tilt) - (f0.y - cy) * math.sin(tilt), (f0.x - cx) * math.sin(tilt) + (f0.y - cy) * math.cos(tilt)
    dist = np.hypot(rx / 0.36, ry); ang = np.degrees(np.arctan2(ry, rx / 0.36)); fat = 1 + 1.3 * np.abs(np.cos(np.radians(ang)))   # an even line all round
    piece = np.floor((ang + 180) / 15).astype(int) % 24; keep = rng.random(24)
    for i in range(28):
        t = i / 60; f = Frame(W, H)
        if t < 0.26:
            u = (t + 0.012) / 0.272; r = 6 + 25 * (1 - (1 - u) ** 2.6); w = (2.6 * (1 - u) ** 1.2 + 0.8) * fat; on = keep[piece] > 1.35 * (u - 0.42)
            f.put(on & (np.abs(dist - r) < w / 2 + 0.6 * fat), EMBER); f.put(on & (np.abs(dist - r) < w / 2), GOLD)
            if u < 0.55: f.put(on & (np.abs(dist - r + 0.3) < w / 4), (255, 250, 224))
        if t < 0.15:
            u = t / 0.15; l = 11 + 15 * (1 - (1 - min(1, u * 1.8)) ** 2); hole = 30 * max(0, u - 0.35)
            for a in (-52, 52, 128, -128):
                c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
                if hole < l:
                    for k, col in ((4.4, EMBER), (3.0, GOLD), (1.5, (255, 250, 224))): f.line(cx + c * hole, cy + q * hole, cx + c * l, cy + q * l, k * (1 - 0.75 * u), 0.3, col)
        if t < 0.07: f.cross(cx, cy, 7 * (1 - t / 0.09), WHITE)
        for a, v, life in arms:
            if 0.02 < t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - 1.1 * s * s), cy + math.sin(q) * v * (s - 1.1 * s * s) + 60 * s * s); u = t / life
                f.line(*at(t), *at(max(0, t - 0.04)), 1.7 * (1 - 0.5 * u), 0.3, GOLD if u < 0.65 else EMBER)
        for a, v, life in chips:
            if 0.05 < t < life:
                q = math.radians(a); x, y = cx + math.cos(q) * v * t, cy + math.sin(q) * v * t + 260 * t * t; f.disc(x, y, 0.7, GOLD if t < life * 0.6 else EMBER)
        out.append(f)
    return out, (cx, cy)


def plant_sparks():
    """The point goes into the stone: a short white flash, gold and steel sparks thrown low to both sides, chips of stone, a crack that stays a while."""
    rng = np.random.default_rng(41); W, H, cx, gy = 60, 34, 30.0, 27.0; out = []
    sp = [(rng.uniform(-170, -10), rng.uniform(45, 115), rng.uniform(0.14, 0.28), k % 3) for k in range(14)]
    ch = [(rng.uniform(-150, -30), rng.uniform(30, 60), rng.uniform(0.25, 0.4)) for _ in range(7)]
    crack = [((0, 0), (-7, 1.4)), ((-7, 1.4), (-13, 0.6)), ((0, 0), (6, 1.8)), ((6, 1.8), (15, 1.2)), ((-2, 0.4), (-5, 3.6)), ((4, 1.2), (8, 4.0))]
    for i in range(44):
        t = i / 60; f = Frame(W, H); g = min(1.0, t / 0.07)
        if t < 0.7:
            for k, ((x0, y0), (x1, y1)) in enumerate(crack):
                if t < 0.38 + 0.05 * k: f.line(cx + x0 * g, gy + y0, cx + x1 * g, gy + y1, 1.3, 0.7, (22, 20, 28))
        if t < 0.09:
            u = t / 0.09; f.line(cx, gy, cx, gy - 15 * (1 - u) - 1, 4.5 * (1 - u) + 0.5, 0.3, WHITE)
            for sgn in (-1, 1): f.line(cx, gy, cx + sgn * (5 + 13 * u), gy - 1, 3 * (1 - u) + 0.4, 0.3, GOLD)
        for a, v, life in ch:
            if 0.01 < t < life:
                q = math.radians(a); f.disc(cx + math.cos(q) * v * t, min(gy + 2, gy + math.sin(q) * v * t + 230 * t * t), 0.9, (96, 92, 100))
        for a, v, life, c in sp:
            if 0.01 < t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * s, min(gy + 1, gy + math.sin(q) * v * s + 200 * s * s)); u = t / life
                f.line(*at(t), *at(max(0, t - 0.035)), 1.6 * (1 - 0.5 * u), 0.3, (GOLD, STEEL, GOLD)[c] if u < 0.6 else EMBER)
        out.append(f)
    return out, (cx, gy)


def knee_dust():
    """The knee comes down: low dust rolls out to both sides."""
    rng = np.random.default_rng(43); W, H, cx, gy = 70, 24, 35.0, 20.0; out = []
    P = [(rng.choice((-1, 1)) * rng.uniform(8, 27), rng.uniform(1, 9), rng.uniform(0.55, 1.3), rng.uniform(0.30, 0.55), rng.uniform(-11, 11)) for _ in range(26)]
    for i in range(33):
        t = i / 60; f = Frame(W, H)
        for vx, up, r, life, x0 in P:
            u = t / life
            if u < 1: f.disc(cx + x0 + vx * 0.8 * (1 - (1 - u) ** 2), gy - up * u, r * (1 - u) + 0.35, (150, 144, 146) if u < 0.3 else (112, 108, 114) if u < 0.65 else (84, 82, 92))
        out.append(f)
    return out, (cx, gy)


def ember_fall():
    """From the moment the sword is planted a few red embers drip from the blade to the floor; when she comes apart, from the feet up, they pour off
    her, are carried up and back, and go out."""
    rng = np.random.default_rng(47); W, H, ox, gy = 126, 110, 62.0, 104.0; out = []; T0 = 0.34; P = []
    for k in range(16):   # along the blade: (12, -26) at the guard to (57, 0) at the point
        u = rng.random(); P.append((rng.uniform(0.05, 1.0), ox + 12 + 44 * u, gy - 26 + 26 * u, rng.uniform(-3, 3), rng.uniform(4, 10), rng.uniform(0.5, 0.9), 0.62, 1))
    for k in range(230):
        y = rng.random() ** 0.9 * 50; x = rng.normal(0, 9) - 3 + (rng.uniform(-22, 16) if y < 14 else 0); born = 0.98 - T0 + 0.60 * (y / 52) + rng.uniform(-0.03, 0.10)
        P.append((born, ox + x, gy - y, rng.uniform(-34, -4), -rng.uniform(16, 62), rng.uniform(0.3, 0.75), rng.choice((0.5, 0.62, 0.9, 1.15)), 0))
    for k in range(12):   # a few off the sword, which stays behind (RigFx keeps the blade out of the ash)
        u = rng.random(); P.append((1.02 - T0 + 0.42 * (1 - u) + rng.uniform(0, 0.08), ox + 12 + 44 * u, gy - 26 + 26 * u, rng.uniform(-24, 2), -rng.uniform(10, 48), rng.uniform(0.3, 0.6), 0.62, 0))
    for i in range(116):
        t = i / 60; f = Frame(W, H)
        for born, x, y, vx, vy, life, r, drip in P:
            s = t - born
            if not 0 <= s < life: continue
            u = s / life; px = x + vx * s + (0 if drip else 3.2 * math.sin(s * 9 + x)); py = y + vy * s + (22 * s * s if drip else 0)
            if drip: py = min(py, gy)
            col = ((255, 220, 170) if u < 0.15 else (255, 96, 74) if u < 0.4 else RED if u < 0.65 else CRIM if u < 0.85 else WINE)
            if r > 0.8 and u < 0.5: f.disc(px, py, r * (1 - 0.6 * u), col)
            else: f.disc(px, py, 0.62, col)
        out.append(f)
    return out, (ox, gy)


# The black swords of the Order, thrown into the Pit after her: (cells from her place, cells of floor behind her, when it strikes, how steep, length).
ORDER = ((-43.0, 0.4, 0.66, 66.0, 1.0), (33.0, 2.4, 0.75, 96.0, 0.96), (-27.0, 3.4, 0.83, 79.0, 0.92), (49.0, 0.4, 0.90, 109.0, 1.06), (-11.0, 4.0, 0.96, 71.0, 0.96), (20.0, 4.0, 1.02, 88.0, 0.90))


def black_sword(f, tx, ty, deg, size, lo=0.0, hi=60.0, sink=1e9, glow=None):
    """A knight's sword of the Order, its point at (tx, ty), falling along `deg` (0 to the right, 90 straight down). Drawn from its own two axes, so the edges stay hard at
    any angle. lo..hi: only that stretch of its length (a splinter). Units: pommel 0, guard 11 to 13, point 60."""
    a = math.radians(deg); ux, uy = math.cos(a), math.sin(a); dx, dy = f.x - tx, f.y - ty
    u = 60.0 + (dx * ux + dy * uy) / size; v = -dx * uy + dy * ux; ok = (u >= lo) & (u <= hi) & (f.y < sink)
    wide = np.where(u > 53, np.maximum(0.7, 3.4 * (60 - u) / 7), 3.4); blade = ok & (u > 13)
    f.put(blade & (np.abs(v) <= wide + 0.5), (14, 11, 19)); f.put(blade & (np.abs(v) <= wide - 0.8), (62, 58, 74))
    f.put(blade & (v < -0.5) & (v >= -wide + 0.6), (168, 166, 184)); f.put(blade & (np.abs(v) <= 0.6) & (u < 46), (24, 20, 32)); f.put(blade & (v > 1.2) & (v <= wide - 0.4), (40, 36, 50))
    f.put(ok & (u > 3) & (u <= 11) & (np.abs(v) <= 1.5), (44, 24, 34)); f.put(ok & (u > 3) & (u <= 11) & (np.abs(v) <= 1.5) & (np.floor(u / 1.4) % 2 == 0), (24, 15, 24))
    f.put(ok & (u >= 0) & (u <= 3) & (np.abs(v) <= 2.1), (112, 96, 74)); f.put(ok & (u >= 0) & (u <= 1.4) & (np.abs(v) <= 2.1), (64, 53, 46))
    bar = ok & (np.abs(u - 12 + np.abs(v) * 0.16) <= 1.5) & (np.abs(v) <= 9.5); f.put(bar, (112, 96, 74)); f.put(bar & (np.abs(v) > 7.6), (176, 158, 122)); f.put(bar & (v > 0) & (np.abs(v) <= 7.6), (76, 63, 54)); f.put(ok & (np.abs(u - 12) <= 1.3) & (np.abs(v) <= 1.3), (196, 188, 172))
    if glow: f.put(blade & (np.abs(v - 1.3 * np.sin(u * 0.55) * np.sign(np.sin(u * 0.23))) <= 0.75), glow)   # a crack runs through it


def enter_swords():
    """The Order's verdict: six black swords thrown into the Pit after her strike the stones round her while she lies there, one a breath sooner than the last. They quiver, then stand
    like grave markers, a torn strip of the Order's cloth on each. Her cut breaks them all, the nearest first. The origin is her place."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig/tools"))
    import valeria_anims as va
    rng = np.random.default_rng(113); W, H, ox, gy = 226, 124, 112.0, 112.0; out = []; T0 = 0.55; C = 7.0 / 6.0; FALL = 0.085; Q = []
    for k, (x, up, hit, deg, size) in enumerate(ORDER):
        px, py = ox + x * C, gy - up * C; crack = va.ENTER_CUT + 0.035 + 0.0030 * abs(x - 14.0) * (1.0 if x > 0 else 0.8)
        cuts = [0.0, 13.6] + sorted(rng.uniform(17, 50, 5)) + [60.0]; push = 1 if x > 0 else -1
        bits = [(lo, hi, push * rng.uniform(10, 95) + (hi - 30) * -0.6, rng.uniform(40, 190) * (1.15 - lo / 90), push * rng.uniform(200, 760) * rng.choice((1, 1, -0.6)), rng.uniform(0.26, 0.52)) for lo, hi in zip(cuts, cuts[1:])]
        chips = [(rng.uniform(-70, 60), rng.uniform(40, 150), rng.uniform(0.16, 0.34), rng.random() < 0.5) for _ in range(13)]
        glass = [(rng.uniform(0, 46), push * rng.uniform(-40, 210), rng.uniform(-30, 190), rng.uniform(0.16, 0.42)) for _ in range(18)]
        Q.append((px, py, hit, deg, size, crack, bits, chips, glass, rng.uniform(0, 6)))
    for i in range(int((va.ENTER_CUT + 0.68 - T0) * 60)):
        t = T0 + i / 60; f = Frame(W, H)
        for px, py, hit, deg, size, crack, bits, chips, glass, ph in sorted(Q, key=lambda q: q[1]):
            a = math.radians(deg); ux, uy = math.cos(a), math.sin(a); s = t - hit; sunk = 7.0
            if s < -FALL: continue
            if s < 0:   # it comes: the sword and the air torn behind it
                back = -s / FALL * 140
                x, y = px - ux * back, py - uy * back
                for off, w, col in ((0, 3.2, (30, 24, 40)), (-1.2, 1.4, (120, 116, 138)), (0.8, 0.9, CRIM)): f.line(x - ux * 40 - uy * off, y - uy * 40 + ux * off, x - ux * 118 - uy * off, y - uy * 118 + ux * off, w, 0.3, col)
                black_sword(f, x, y, deg, size); continue
            if t < crack:
                sway = 5.0 * math.exp(-9 * s) * math.sin(s * 62); black_sword(f, px + ux * sunk, py + uy * sunk, deg + sway, size, sink=py + 0.8)
                b = math.radians(deg + sway); hx, hy = px + math.cos(b) * (sunk - 47 * size), py + math.sin(b) * (sunk - 47 * size)   # the strip of cloth on the guard
                for j in range(9):
                    fall = min(1.0, s / 0.12); xx = hx - 4.5 - j * (0.5 + 1.0 * (1 - fall)) + math.sin(t * 7 + ph - j * 0.55) * j * 0.22; yy = hy + 1 + j * 1.5 * (0.35 + 0.65 * fall)
                    f.disc(xx, yy, 1.5 if j < 6 else 0.8, (84, 20, 32) if j % 3 else (52, 14, 26))
                if crack - t < 0.06: black_sword(f, px + ux * sunk, py + uy * sunk, deg + sway, size, sink=py + 0.8, glow=HOT if crack - t < 0.03 else RED)
            else:
                q = t - crack
                for lo, hi, vx, vy, spin, life in bits:
                    if q >= life: continue
                    mid = (lo + hi) / 2 - 60 + sunk / size; cx, cy = px + ux * mid * size + vx * q, py + uy * mid * size - vy * q + 330 * q * q; d2 = deg + spin * q; b = math.radians(d2); keep = 1 - 0.55 * max(0.0, q / life - 0.4) / 0.6
                    m0, m1 = (lo + hi) / 2 - (hi - lo) / 2 * keep, (lo + hi) / 2 + (hi - lo) / 2 * keep; back = (60 - (lo + hi) / 2) * size
                    black_sword(f, cx + math.cos(b) * back, cy + math.sin(b) * back, d2, size, m0, m1, gy + 2)
                for at, vx, vy, life in glass:
                    if q >= life: continue
                    u = q / life; pos = lambda z: (px - ux * at + vx * z, min(gy + 1, py - uy * at - vy * z + 260 * z * z)); f.line(*pos(q), *pos(max(0, q - 0.022)), 1.7 * (1 - 0.6 * u), 0.3, WHITE if u < 0.12 else HOT if u < 0.28 else RED if u < 0.55 else CRIM if u < 0.8 else WINE)
            if s < 0.36:   # the stone it splits
                if s < 0.05: f.cross(px, py, 11 * (1 - s / 0.06), (232, 226, 214))
                for vx, up, life, big in chips:
                    if s < life: f.disc(px + vx * s, min(py + 1.5, py - up * s + 330 * s * s), (1.2 if big else 0.62) * (1 - 0.4 * s / life), (150, 143, 150) if s < life * 0.5 else (98, 93, 104))
        out.append(f)
    return out, (ox, gy)


def enter_glare():
    """She lifts her head: two eyes light up red under the hair and leave a short streak behind them as she moves into the cut. The origin is her place."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig/tools"))
    import valeria_anims as va
    from build_valeria import FLOOR, STAND_X, grown
    from valeria_pose import solve
    W, H, ox, gy = 110, 74, 44.0, 68.0; out = []; T0 = va.ENTER_LOOK
    def eye(t, dx):
        x, y, a = solve(grown(va.enter(t))).w["head"]; a = math.radians(a); return ox + x + dx * math.cos(a) + 4.13 * math.sin(a) - STAND_X, gy + y - FLOOR + dx * math.sin(a) - 4.13 * math.cos(a)
    for i in range(26):
        t = T0 + i / 60; f = Frame(W, H); s = i / 60; g = min(1.0, s / 0.05) * (1.0 if s < 0.20 else max(0.0, 1 - (s - 0.20) / 0.20))
        if g > 0.05:
            for dx in (3.4, -0.4):
                x, y = eye(t, dx); x, y = (math.floor(x / Z) + 0.5) * Z, (math.floor(y / Z) + 0.5) * Z
                if dx < 0:   # one thin streak, from the near eye back past her temple
                    n = int(9 * g * min(1.0, s / 0.10))
                    for k in range(1, n): f.disc(x - k * Z, y - (Z if k > 5 else 0), 0.4, RED if k < 4 else CRIM if k < 7 else WINE)
                f.disc(x, y, 0.4, WHITE if g > 0.9 and s < 0.10 else HOT if g > 0.6 else RED)
        out.append(f)
    return out, (ox, gy)


def enter_crash():
    """The fall and the floor of the Pit. Torn air follows her down; where she strikes, the stones crack open round her, slabs and grit leap up and a wall of old ash rolls out to both
    sides, hangs and thins. The cracks stay black under her until she cuts: then they burn red once and go out. The origin is her place."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig/tools"))
    import valeria_anims as va
    rng = np.random.default_rng(127); W, H, ox, gy = 214, 130, 104.0, 114.0; out = []; HIT, CUT = va.ENTER_HIT, va.ENTER_CUT; U = 4.254
    x0, y0 = va.ENTER_ROAD[0][1:]; wind = [(rng.uniform(-17, 17), rng.uniform(-6, 40), rng.uniform(8, 44), rng.random()) for _ in range(15)]
    at = lambda t: next((tuple(p + (q - p) * (t - a[0]) / (b[0] - a[0]) for p, q in zip(a[1:], b[1:])) for a, b in zip(va.ENTER_ROAD, va.ENTER_ROAD[1:]) if t < b[0]), (0.0, 0.0))
    arms = []   # each crack: a jagged run of points, flat on the floor
    for a in (-172, -156, -24, -8, 10, 28, 152, 171):
        L = rng.uniform(26, 58); q = [(0.0, 0.0)]
        for n in range(1, 8): r = L * n / 7; b = math.radians(a + rng.uniform(-13, 13)); q.append((math.cos(b) * r, math.sin(b) * r * 0.24))
        arms.append((q, rng.uniform(0.9, 1.5)))
    rock = [(rng.uniform(-24, 24), rng.uniform(-150, 150), rng.uniform(70, 330), rng.uniform(0.9, 3.4), rng.uniform(0.35, 0.8)) for _ in range(46)]
    puff = [(rng.uniform(-0.05, 0.05), rng.choice((-1, 1)) * rng.uniform(30, 235), rng.uniform(2, 30), rng.uniform(4.5, 10.5), rng.uniform(0.45, 1.05)) for _ in range(76)]
    tall = [(rng.uniform(-0.03, 0.02), rng.uniform(-95, 95), rng.uniform(80, 330), rng.uniform(2.8, 6.6), rng.uniform(0.35, 0.8)) for _ in range(56)]
    ASH = ((172, 166, 170), (134, 128, 136), (98, 93, 104), (70, 66, 78))
    for i in range(int((CUT + 0.45) * 60)):
        t = i / 60; f = Frame(W, H); s = t - HIT
        if s < 0.05:   # the air behind her
            px, py = ox + at(t)[0] / U, gy + at(t)[1] / U - 22; dx, dy = -x0 / U, -y0 / U; d = math.hypot(dx, dy); dx, dy = dx / d, dy / d; g = min(1.0, t / 0.2) if s < 0 else 1 - s / 0.05
            for off, back, l, c in wind: f.line(px + off - dx * back, py - dy * back, px + off - dx * (back + l * g), py - dy * (back + l * g), 1.3 * g, 0.3, (150, 146, 160) if c < 0.45 else (92, 88, 104) if c < 0.8 else CRIM)
        if s >= 0:
            grow = min(1.0, s / 0.07); burn = t - CUT - 0.03; shut = max(0.0, (burn - 0.22) / 0.18)
            for q, w in arms:
                n = int(1 + 6 * grow)
                for a, b in zip(q[:n], q[1:n + 1]):
                    away = math.hypot(*b) / 58
                    if away > 1 - shut: continue
                    e = burn - 0.10 * away; col = (18, 15, 22) if e < 0 else HOT if e < 0.05 else RED if e < 0.13 else CRIM if e < 0.22 else WINE
                    f.line(ox + a[0], gy + a[1], ox + b[0], gy + b[1], w * (1.7 - away) * (1.3 if 0 <= e < 0.13 else 1), w * (1.3 - away), col)
            if s < 0.07:   # the blow itself: a low white burst that throws spikes out along the floor
                b = 1 - s / 0.08; f.disc(ox, gy - 2, 46 * b, (236, 228, 218), 0.24)
                for a, l in ((-168, 70), (-150, 52), (-118, 44), (-92, 58), (-64, 46), (-32, 56), (-11, 72)): f.line(ox, gy - 3, ox + math.cos(math.radians(a)) * l * (0.6 + 6 * s), gy - 3 + math.sin(math.radians(a)) * l * (0.6 + 6 * s), 6.5 * b, 0.4, (236, 228, 218))
            for born, vx, y, r, life in puff:
                q = (s - born) / life
                if 0 <= q < 1:
                    z = (1 - math.exp(-3.2 * q)) / 0.96; x = ox + math.copysign(8, vx) + vx * life * 0.40 * z; yy = gy + 1 - y * z * (0.35 + 0.65 * q); size = r * (0.45 + 0.75 * z) * (1 - q) ** 0.55
                    tone = min(3, int(q * 3.4)); f.disc(x, yy, size, ASH[min(3, tone + 1)], 0.72); f.disc(x - 0.2 * size, yy - 0.3 * size, size * 0.62, ASH[tone], 0.72)
            for born, vx, up, r, life in tall:
                q = (s - born) / life
                if 0 <= q < 1: z = s - born; f.disc(ox + vx * z, min(gy, gy - up * z + 190 * z * z), r * (1 - q) ** 0.7, ASH[min(3, int(q * 4))])
            for x, vx, up, r, life in rock:
                if s < life: q = s / life; f.disc(ox + x + vx * s, min(gy + 2, gy - up * s + 520 * s * s), r * 0.8 * (1 - 0.4 * q), (150, 143, 150) if r < 2 else (108, 102, 114)); f.disc(ox + x + vx * s + 0.5 * r, min(gy + 2, gy - up * s + 520 * s * s) + 0.5 * r, r * 0.5 * (1 - 0.4 * q), (62, 58, 70))
        out.append(f)
    return out, (ox, gy)


def enter_ashfall():
    """The ash she stirred comes down again all round her, slow, a few flakes still red; her cut blows it away. The origin is her place."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig/tools"))
    import valeria_anims as va
    rng = np.random.default_rng(131); W, H, ox, gy = 206, 100, 100.0, 92.0; out = []; T0 = 0.60; CUT = va.ENTER_CUT
    P = [(rng.uniform(-0.6, 1.1), rng.uniform(-76, 78), rng.uniform(18, 86), rng.uniform(16, 34), rng.uniform(0, 6.3), rng.uniform(0.9, 1.7), rng.random()) for _ in range(74)]
    for i in range(int((CUT + 0.30 - T0) * 60)):
        t = T0 + i / 60; f = Frame(W, H); blow = max(0.0, t - CUT - 0.05)
        for born, x, y, v, ph, life, c in P:
            s = t - T0 - born
            if t - T0 < 0.12 and born < 0 and c > (t - T0) / 0.12: continue
            if not 0 <= s < life or blow > 0.10 + 0.14 * c: continue
            px, py = ox + x + 2.6 * math.sin(s * 3.1 + ph), gy - y + v * s
            if blow: dx = px - ox - 10; px += math.copysign(420, dx) * blow * (1 - blow); py -= 70 * blow
            if py > gy + 2: continue
            col = ((255, 118, 88) if s < life * 0.4 else RED if s < life * 0.7 else CRIM) if c > 0.80 else (176, 170, 176) if c > 0.5 else (124, 118, 128)
            if blow: f.line(px, py, px - math.copysign(5, px - ox), py + 0.8, 1.0, 0.3, col)
            else: f.disc(px, py, 0.62 if c < 0.72 or c > 0.8 else 0.95, col)
        out.append(f)
    return out, (ox, gy)


def enter_embers():
    """What the rising cut throws up: embers and chips of stone in a fan before her, that hang, sway and go out. The origin is her place."""
    rng = np.random.default_rng(101); W, H, ox, gy = 104, 104, 26.0, 98.0; out = []; P = []
    for k in range(46):
        a = math.radians(rng.uniform(18, 84)); v = rng.uniform(70, 250); P.append((rng.uniform(0, 0.05), ox + rng.uniform(4, 26), gy - rng.uniform(0, 8), math.cos(a) * v, math.sin(a) * v, rng.uniform(0.30, 0.72), rng.choice((0.62, 0.62, 0.95, 1.2)), k % 6 == 0))
    for i in range(46):
        t = i / 60; f = Frame(W, H)
        for b, x, y, vx, vy, life, r, stone in P:
            s = t - b
            if not 0 <= s < life: continue
            slow = lambda q: (1 - math.exp(-4.2 * q)) / 4.2; u = s / life
            at = lambda q: (x + vx * slow(q) + (0 if stone else 2.2 * math.sin(q * 8 + x) * q), min(gy, y - vy * slow(q) + (260 if stone else 26) * q * q)); px, py = at(s)
            if stone: f.disc(px, py, 1.2 * (1 - 0.4 * u), (150, 143, 150) if u < 0.5 else (112, 107, 118)); continue
            col = WHITE if u < 0.08 else GOLD if u < 0.18 else HOT if u < 0.3 else RED if u < 0.6 else CRIM if u < 0.85 else WINE
            if s < 0.10: f.line(px, py, *at(max(0, s - 0.03)), r * 1.8, 0.4, col)
            else: f.disc(px, py, r * (1 - 0.5 * u), col)
        out.append(f)
    return out, (ox, gy)


if __name__ == "__main__":
    o = Path(sys.argv[1])
    only = sys.argv[2:]
    for name, make in (("hit_sparks", hit_sparks), ("glide_dust", glide_dust), ("gold_cross", gold_cross), ("plant_sparks", plant_sparks), ("knee_dust", knee_dust), ("ember_fall", ember_fall), ("enter_crash", enter_crash), ("enter_ashfall", enter_ashfall), ("enter_embers", enter_embers), ("enter_swords", enter_swords), ("enter_glare", enter_glare)):
        if only and name not in only: continue
        f, p = make(); save(o, name, f, 60, p)
