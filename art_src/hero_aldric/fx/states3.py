"""Aldric's state effects of review round 3, on his own pixel (4.963 pt), 60 pictures a second: python -I states3.py <out dir> [names]"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from fxkit import Frame, save  # noqa: E402
WHITE, STEEL, GREY, DARK = (255, 250, 244), (200, 212, 216), (124, 130, 140), (62, 60, 74)
GOLD, ORANGE, RUST = (250, 216, 118), (232, 142, 68), (150, 74, 44)
D1, D2, D3 = (150, 144, 146), (112, 108, 114), (84, 82, 92)


def dust(f, t, P, gy, life=0.4):
    for x, born, vx, up, r in P:
        u = (t - born) / life
        if 0 <= u < 1: f.disc(x + vx * life * (1 - (1 - u) ** 2) * 0.6, gy - up * u ** 0.8, r * (1 - u) + 0.35, D1 if u < 0.3 else D2 if u < 0.65 else D3)


def plate_hit():
    """The blow grinds across the breastplate: a slanting gash of white light with a burning edge, a fan of forge sparks thrown back
    over him, torn plates that turn over and fall, and grit pressed out from under both boots."""
    rng = np.random.default_rng(7); W, H, cx, cy, gy = 84, 78, 46.0, 30.0, 66.0; out = []
    sp = [(rng.uniform(140, 268), rng.uniform(80, 260), rng.uniform(0.12, 0.36)) for _ in range(38)]
    pl = [(rng.uniform(165, 250), rng.uniform(48, 105), rng.uniform(0.32, 0.46), rng.uniform(9, 20), rng.uniform(1.5, 2.6)) for _ in range(6)]
    P = [(cx + x0 + rng.uniform(-2, 2), 0.02, side * rng.uniform(8, 34), rng.uniform(1, 5), rng.uniform(0.6, 1.4)) for x0, side in ((9, 1), (3, -1), (-9, 1), (-15, -1)) for _ in range(5)]   # pressed out from under both feet
    for i in range(29):
        t = i / 60; f = Frame(W, H); dust(f, t, P, gy)
        if t < 0.15:
            u = t / 0.15; grow = 1 - (1 - min(1, u * 3)) ** 3; thin = (1 - u) ** 0.8; q = math.radians(-147); dx, dy = math.cos(q), math.sin(q)
            for l, w, col in ((24, 5.4, RUST), (23, 4.0, ORANGE if u < 0.6 else RUST), (20, 2.4, WHITE if u < 0.6 else GOLD)):
                f.line(cx, cy, cx + dx * l * grow, cy + dy * l * grow, w * thin, 0.25, col); f.line(cx, cy, cx - dx * l * 0.6 * grow, cy - dy * l * 0.6 * grow, w * thin, 0.25, col)
        if t < 0.07: f.cross(cx, cy, 8 * (1 - t / 0.09), WHITE)
        for a, v, life in sp:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - 0.9 * s * s), min(gy, cy + math.sin(q) * v * s + 290 * s * s)); u = t / life
                f.line(*at(t), *at(max(0, t - 0.032)), 1.4 * (1 - 0.4 * u), 0.3, WHITE if u < 0.18 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        for a, v, life, spin, sz in pl:
            if 0.05 < t < life:
                q = math.radians(a); x, y = cx + math.cos(q) * v * t, min(gy - 0.5, cy + math.sin(q) * v * t + 240 * t * t); w = sz * abs(math.cos(spin * t)) + 0.6
                f.line(x - w, y + 0.5, x + w, y - 0.5, 2.4, 1.6, DARK); f.line(x - w * 0.8, y - 0.2, x + w * 0.8, y - 1.0, 1.0, 1.0, STEEL if t < life * 0.7 else GREY)
        out.append(f)
    return out, (cx, cy)


def plough():
    """The dodge: he slides back low, and what holds him is iron on stone. Dust rolls up along both boots, and the sword point ploughs a bright
    scratch with a spray of sparks thrown on ahead of it, toward the enemy. The origin is where he stood."""
    rng = np.random.default_rng(11); W, H, ox, gy = 112, 40, 58.0, 34.0; out = []
    P = [(ox - 14 + rng.uniform(-3, 3), 0.0, rng.uniform(4, 18), rng.uniform(2, 7), rng.uniform(0.8, 1.6)) for _ in range(7)]                # the spring
    P += [(ox + 11 - 12 * k / 13 + rng.uniform(-1, 1), 0.01 + 0.012 * k, rng.uniform(4, 16), rng.uniform(2, 6), rng.uniform(0.6, 1.4)) for k in range(14)]   # the front heel's drag
    P += [(ox - 34 + rng.uniform(-3, 2), 0.085, -rng.uniform(6, 26), rng.uniform(3, 9), rng.uniform(0.9, 1.9)) for _ in range(11)]             # the back boot lands
    tip = lambda t: ox + float(np.interp(t, (0, 0.03, 0.08, 0.13, 0.2), (15, 6, -6, -3.5, -2)))                                          # where the sword point is (measured in the game)
    sp = [(0.03 + 0.0036 * k, rng.uniform(-62, -8), rng.uniform(70, 230), rng.uniform(0.10, 0.24)) for k in range(26)]
    for i in range(33):
        t = i / 60; f = Frame(W, H); dust(f, t, P, gy, 0.42)
        if 0.03 <= t < 0.3:                                                # the scratch: hot where the point is, cooling from its far end
            a, b = tip(0.03), min(tip(t), tip(0.03)); a = a + (b - a) * max(0.0, (t - 0.12) / 0.18)
            f.line(a, gy, b, gy, 1.2, 1.2, RUST); f.line((a + b) / 2, gy, b, gy, 1.0, 1.0, ORANGE if t < 0.2 else RUST)
            if t < 0.15: f.disc(b, gy - 0.5, 1.6, WHITE)
        for born, ang, v, life in sp:
            s0 = t - born
            if 0 <= s0 < life:
                q = math.radians(ang); x0 = tip(born); at = lambda s: (x0 + math.cos(q) * v * (s - 0.9 * s * s), min(gy, gy + math.sin(q) * v * s + 300 * s * s)); u = s0 / life
                f.line(*at(s0), *at(max(0, s0 - 0.03)), 1.3, 0.3, WHITE if u < 0.2 else GOLD if u < 0.5 else ORANGE if u < 0.8 else RUST)
        out.append(f)
    return out, (ox, gy)


def bulwark():
    """The parry: where the blow meets the shield's edge a ring of gold stands up on edge, cracks and is flung out in shards; a wedge of sparks
    is ground off the iron, up and away from him. Narrow, so that it never covers his helm. The origin is the point of the clash."""
    rng = np.random.default_rng(31); W, H, cx, cy = 104, 96, 34.0, 52.0; out = []; R1 = 25.0
    seg = [(k / 14 * 2 * math.pi + rng.uniform(-0.1, 0.1), rng.uniform(0.28, 0.42), rng.uniform(20, 62), rng.uniform(-7, 7)) for k in range(14)]
    sp = [(rng.uniform(-96, 34), rng.uniform(120, 360), rng.uniform(0.14, 0.34)) for _ in range(34)]
    for i in range(30):
        t = i / 60; f = Frame(W, H); r = R1 * (1 - (1 - min(1.0, t / 0.07)) ** 3)
        for a, span, v, turn in seg:                                                        # the ring, then its pieces
            u = max(0.0, (t - 0.10) / 0.24)
            if u >= 1: continue
            far = v * (1 - (1 - u) ** 2) * 0.35; q0 = a - span * (1 - 0.6 * u) / 2; q1 = a + span * (1 - 0.6 * u) / 2; dx, dy = max(0.0, math.cos(a)) * far + (6 + v * 0.55) * u, math.sin(a) * far * 0.8 + 12 * u * u   # all of them toward the enemy
            pt = lambda q, k: (cx + dx + math.cos(q) * (r + k) * 0.36, cy + dy + math.sin(q) * (r + k))
            w = 3.2 * (1 - u) ** 0.7 * min(1.0, 0.5 + t / 0.05)
            f.line(*pt(q0, 1.2), *pt(q1, 1.2), w, w * 0.7, RUST if u > 0.4 else ORANGE); f.line(*pt(q0, 0), *pt(q1, 0), w * 0.7, w * 0.4, WHITE if t < 0.08 else GOLD if u < 0.6 else ORANGE)
        for a, v, life in sp:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - 1.1 * s * s), cy + math.sin(q) * v * (s - 1.1 * s * s) + 260 * s * s); u = t / life
                f.line(*at(t), *at(max(0, t - 0.03)), 1.5 * (1 - 0.4 * u), 0.3, WHITE if u < 0.25 else GOLD if u < 0.6 else ORANGE if u < 0.85 else RUST)
        out.append(f)
    return out, (cx, cy)


def stamp():
    """The front boot stamped down behind the shield: dust thrown low both ways, a few chips. The origin is the boot."""
    rng = np.random.default_rng(5); W, H, ox, gy = 70, 26, 35.0, 22.0; out = []
    P = [(ox + rng.uniform(-5, 5), 0.0, s * rng.uniform(16, 60), rng.uniform(1, 7), rng.uniform(0.8, 1.8)) for s in (-1, 1) for _ in range(10)]
    ch = [(rng.uniform(-150, -30), rng.uniform(50, 120), rng.uniform(0.2, 0.36)) for _ in range(9)]
    for i in range(27):
        t = i / 60; f = Frame(W, H); dust(f, t, P, gy, 0.42)
        for a, v, life in ch:
            if t < life: q = math.radians(a); f.disc(ox + math.cos(q) * v * t, min(gy, gy + math.sin(q) * v * t + 260 * t * t), 0.8, GREY if t < life * 0.6 else DARK)
        out.append(f)
    return out, (ox, gy)


def planted():
    """The sword goes into the floor: sparks thrown up along the blade, the flags crack out from it (hot, then cold, then only dark lines), stone
    chips hop and fall, dust rolls off. The cracks stay with him. The origin is where the blade meets the stones."""
    rng = np.random.default_rng(77); W, H, cx, gy = 96, 62, 48.0, 50.0; out = []
    sp = [(rng.uniform(-150, -30), rng.uniform(90, 260), rng.uniform(0.14, 0.34)) for _ in range(30)]
    ch = [(rng.uniform(-155, -25), rng.uniform(60, 140), rng.uniform(0.3, 0.55), rng.uniform(0.7, 1.4)) for _ in range(12)]
    P = [(cx + rng.uniform(-3, 3), 0.01, s * rng.uniform(14, 66), rng.uniform(1, 8), rng.uniform(0.8, 1.9)) for s in (-1, 1) for _ in range(12)]
    cr = []
    for a, l in ((-172, 21), (-8, 24), (158, 13), (24, 15), (96, 6)):                       # lying on the floor: flat, jagged
        x, y, q = cx, gy, math.radians(a); pts = [(x, y)]
        for k in range(6): q2 = q + rng.uniform(-0.5, 0.5); x += math.cos(q2) * l / 6; y += math.sin(q2) * l / 6 * 0.7; pts.append((x, y))
        cr.append(pts)
    for i in range(88):
        t = i / 60; f = Frame(W, H); n = 6 * (1 - (1 - min(1.0, t / 0.09)) ** 2); col = WHITE if t < 0.05 else GOLD if t < 0.13 else ORANGE if t < 0.28 else RUST if t < 0.5 else (34, 30, 40)
        for pts in cr:
            for k in range(6):
                if k < n: f.line(*pts[k], *pts[k + 1], 1.5 - 0.15 * k, 1.35 - 0.15 * k, col)
        dust(f, t, P, gy, 0.5)
        for a, v, life in sp:
            if t < life:
                q = math.radians(a); at = lambda s: (cx + math.cos(q) * v * (s - 0.8 * s * s), min(gy, gy + math.sin(q) * v * s + 330 * s * s)); u = t / life
                f.line(*at(t), *at(max(0, t - 0.03)), 1.5, 0.3, WHITE if u < 0.2 else GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST)
        for a, v, life, r in ch:
            if t < life: q = math.radians(a); f.disc(cx + math.cos(q) * v * t, min(gy + 1, gy + math.sin(q) * v * t + 420 * t * t), r, GREY if r < 1 else D3)
        out.append(f)
    return out, (cx, gy)


def thud():
    """Something of iron set down on the stones: dust thrown out low on both sides, a few chips. The origin is the place on the floor."""
    rng = np.random.default_rng(19); W, H, ox, gy = 84, 28, 42.0, 24.0; out = []
    P = [(ox + rng.uniform(-6, 6), 0.0, s * rng.uniform(16, 78), rng.uniform(1, 9), rng.uniform(1.0, 2.3)) for s in (-1, 1) for _ in range(13)]
    ch = [(rng.uniform(-155, -25), rng.uniform(50, 120), rng.uniform(0.25, 0.42)) for _ in range(9)]
    for i in range(34):
        t = i / 60; f = Frame(W, H); dust(f, t, P, gy, 0.54)
        for a, v, life in ch:
            if t < life: q = math.radians(a); f.disc(ox + math.cos(q) * v * t, min(gy, gy + math.sin(q) * v * t + 330 * t * t), 0.8, GREY if t < life * 0.6 else DARK)
        out.append(f)
    return out, (ox, gy)


ALL = {"planted": planted, "thud": thud, "plate_hit": plate_hit, "plough": plough, "bulwark": bulwark, "stamp": stamp}
if __name__ == "__main__":
    for name in sys.argv[2:] or ALL:
        f, p = ALL[name](); save(Path(sys.argv[1]), name, f, 60, p)
