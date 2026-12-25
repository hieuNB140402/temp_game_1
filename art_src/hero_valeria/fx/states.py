"""Valeria's state effects, on the heroes' pixel (4.963 pt; units and cells: fxkit.py), 60 pictures a second: python -I states.py <out dir>"""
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


if __name__ == "__main__":
    o = Path(sys.argv[1])
    for name, make in (("hit_sparks", hit_sparks), ("glide_dust", glide_dust), ("gold_cross", gold_cross), ("plant_sparks", plant_sparks), ("knee_dust", knee_dust), ("ember_fall", ember_fall)):
        f, p = make(); save(o, name, f, 60, p)
