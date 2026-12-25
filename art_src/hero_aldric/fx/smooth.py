"""Aldric's effects at 60 frames a second, one builder per effect (a new picture every 16.7 ms; at 30 fps every second one shows).
Each move's sheets are added here as the owner reviews the move; make_fx.py keeps drawing the ones not redone yet.

  basic_sweep   Iron Cut: the level cut's streak round him, its head where the blade is, full at the hit, then thinning from the tail
  counter_cut   the counter: the heavy slanting crescent with a gold rim
  rend_plough, rend_cut, rend_plates, icon_armor60   Armor-Rending Edge
  pierce_thrust, pierce_bleed, pierce_rip   Flesh-Splitting Point
  slam_wave, slam_chop, slam_burst, ground_break   Shield Edge Slam
  ram_wind, ram_crash, slide_dust, ap_mote   Tempo Ram
  hilt_jab, combo_thrust   Hilt and Point
  quake_ridge, quake_chop, quake_break   Mountain-Breaking Quake
  bulwark_wall  Raise the Bulwark; shield_run_front, shield_run_back   the light round his shield while he has a Shield (BastionHud)
  iron_cut, iron_clang, steel_glint   Ironwall Counter; counter_wave   the Counter it leaves, when it answers a hit
  roar_wave, roar_will, roar_ground, blade_burn, war_chop   Battlefield Warcry; blade_run   fire on his blade while he has Atk Up (BastionHud)
  maul_swing, collapse_chop, collapse_sink, bleed_burst   Twin Collapse
  edge_rise, pin_drop, pin_cracks, shield_shards   Triple Ironbreaker
  heaven_rise, sky_rift, heaven_pillar, seal_*   Iron Judgment of the Fallen
  verdict_*   the ultimate, Bastion Verdict
  knee_dust     defeated: the knee slams down on the stones
  step_dust     grit behind each heavy step
  drag_dust     the dodge: grit along the front heel's drag
  basic_sparks  steel friction sparks thrown off the contact, falling, cooling from white to orange

Usage: python -I smooth.py <out dir> [names...]   (out: assets/sprites/vfx/hero_aldric)
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STEP = 1000.0 / 60.0
CORE, MID, EDGE, OUT = (250, 245, 245, 255), (200, 212, 216, 255), (124, 130, 140, 255), (40, 38, 46, 200)
GOLD, ORANGE, RUST = (250, 216, 118, 255), (232, 142, 68, 255), (150, 74, 44, 255)


def basic_sparks() -> list:
    rnd = random.Random(11)
    p = [(math.radians(rnd.uniform(-75, 40)), rnd.uniform(70, 190), rnd.uniform(0.11, 0.27)) for _ in range(16)]
    out = []
    for f in range(17):
        img, t = np.zeros((112, 112, 4), np.uint8), (f + 0.6) * STEP / 1000.0
        for a, v, life in p:
            if t > life:
                continue
            for j in range(4):   # the spark and its short streak
                s = max(0.0, t - j * 0.006)
                x = 40 + math.cos(a) * v * s * (1 - s * 1.2)
                y = 44 + math.sin(a) * v * s * (1 - s * 1.2) + 330 * s * s
                q = t / life + j * 0.14
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < 112 and 0 <= yi < 112 and not (j and img[yi, xi, 3]) and (j < 2 or q < 0.8):
                    img[yi, xi] = CORE if q < 0.3 else GOLD if q < 0.55 else ORANGE if q < 0.85 else RUST
        if f < 5:   # the flash at the contact
            n = [3, 6, 5, 3, 2][f]
            for i in range(-n, n + 1):
                c = CORE if abs(i) <= n // 2 else GOLD
                img[44, 40 + i] = c
                img[44 + i, 40] = c
            m = n // 2
            for i in range(-m, m + 1):
                img[44 + i, 40 + i] = img[44 - i, 40 + i] = GOLD if i else CORE
        out.append(img)
    return out


RIM = (255, 206, 92, 255)


def level(tail: float, head: float, thick: float, rim: bool = True, size: tuple = (176, 48, 88.0, 20.0, 62.0, 11.0)) -> np.ndarray:
    """The level cut's streak: a band on a flat ellipse seen a little from above, from angle tail to head (degrees, 180 = behind him,
    90 = towards the viewer, 0 = ahead), smoke grey on its far edge, white, a gold friction rim on the near one."""
    w, h, cx, cy, rx, ry = size
    img = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx - cx) / rx, (yy - cy) / ry
    a, d = np.degrees(np.arctan2(dy, dx)), np.hypot(dx, dy)
    a = np.where(a < -90, a + 360, a)
    u = (tail - a) / max(1e-6, tail - head)
    on, uu = (u >= 0) & (u <= 1), np.clip(u, 0, 1)
    b = thick * np.sin(np.pi * uu ** 1.7)
    inner = 1.0 - b
    k = (d - inner) / np.maximum(1e-6, b)
    body = on & (b > 0.035) & (d >= inner) & (d <= 1.0)
    img[body] = EDGE
    img[body & (k > 0.22)] = MID
    img[body & (k > 0.45)] = CORE
    if rim:
        img[body & (k > 0.86)] = RIM
    return img


def basic_sweep() -> list:
    """Iron Cut's streak, its head is where the blade is, full at the hit, then drawn thin from the tail."""
    head = [150, 100, 34, 6, -8, -14, -18, -21, -24, -27, -30]
    tail = [178, 178, 176, 172, 160, 142, 122, 102, 84, 66, 48]
    thick = [0.34, 0.5, 0.6, 0.62, 0.58, 0.46, 0.36, 0.27, 0.2, 0.14, 0.1]
    return [level(t, h, w, i < 8) for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def arc(size: int, r: float, tail: float, head: float, thick: float, rim: bool = True) -> np.ndarray:
    """A standing crescent from tail to head (degrees, 0 = right, 90 = down) with a hot rim, thickest nearer the head."""
    img = np.zeros((size, size, 4), np.uint8)
    yy, xx = np.mgrid[0:size, 0:size] - (size - 1) / 2.0
    d, a = np.hypot(xx, yy), np.degrees(np.arctan2(yy, xx))
    u = (a - tail) / max(1e-6, head - tail)
    on, uu = (u >= 0) & (u <= 1), np.clip(u, 0, 1)
    w = thick * np.sin(np.pi * uu ** 1.6)
    k = (d - (r - w)) / np.maximum(1e-6, w)
    on &= w > 0.9
    img[on & (k >= -0.9 / np.maximum(w, 1)) & (k <= 1 + 0.9 / np.maximum(w, 1))] = OUT
    body = on & (k >= 0) & (k <= 1)
    img[body] = EDGE
    img[body & (k > 0.2)] = MID
    img[body & (k > 0.42)] = CORE
    if rim:
        img[body & (k > 0.78)] = RIM
        img[body & (k > 0.92)] = ORANGE
    return img


def counter_cut() -> list:
    """The counter's slanting cut: a heavy crescent from over the shoulder down through the enemy, white in a gold rim."""
    head = [-92, -46, 18, 40, 46, 49, 51, 52, 52, 52, 52, 52, 52]
    tail = [-124, -122, -116, -106, -92, -76, -59, -42, -25, -9, 5, 18, 30]
    thick = [3, 6.5, 10.5, 11, 10.2, 9.3, 8.2, 7, 5.9, 4.8, 3.7, 2.7, 1.9]
    return [arc(132, 51.0, t, h, w, i < 9) for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def step_dust() -> list:
    """Grit kicked up behind a heavy heel: a few grey puffs rolling back and up, thinning to nothing."""
    rnd = random.Random(5)
    puffs = [(rnd.uniform(-34, -6), rnd.uniform(-13, -2), rnd.uniform(1.2, 2.6), rnd.uniform(0.6, 1.0)) for _ in range(9)]
    out = []
    for f in range(20):
        img, u = np.zeros((32, 64, 4), np.uint8), (f + 1) / 20.0
        yy, xx = np.mgrid[0:32, 0:64]
        go = 1 - (1 - u) ** 2.2
        for vx, vy, r, life in puffs:
            q = u / life
            if q >= 1:
                continue
            x, y, rr = 44 + vx * go, 27 + vy * go, r * (0.7 + 1.1 * go) * (1 - q ** 3)
            d = np.hypot(xx - x, (yy - y) * 1.25)
            thin = ((xx + yy) % 2 == 0) | (q < 0.55)
            img[(d <= rr) & thin] = (112, 112, 116, 235)
            img[(d <= rr * 0.62) & (yy <= y) & thin] = (158, 156, 154, 235)
        out.append(img)
    return out


def drag_dust() -> list:
    """The front heel dragged back over the stones: a low streak of grit laid along the way (24 px, right to left), lifting and thinning."""
    rnd = random.Random(9)
    bits = [(rnd.uniform(0, 1), rnd.uniform(1.0, 2.2), rnd.uniform(-7, -1.5), rnd.uniform(0.5, 1.0)) for _ in range(13)]
    chips = [(rnd.uniform(0.2, 1), rnd.uniform(18, 46), rnd.uniform(-60, -28)) for _ in range(6)]
    out = []
    for f in range(22):
        img, t = np.zeros((32, 64, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:32, 0:64]
        for at, r, vy, life in bits:
            q = (t - at * 0.13) / (0.24 * life)
            if not 0 <= q < 1:
                continue
            x, y, rr = 50 - 24 * at + 5 * q, 27 + vy * q, r * (0.8 + 0.9 * q) * (1 - q ** 3)
            thin = ((xx + yy) % 2 == 0) | (q < 0.5)
            d = np.hypot(xx - x, (yy - y) * 1.3)
            img[(d <= rr) & thin] = (112, 112, 116, 235)
            img[(d <= rr * 0.6) & (yy <= y) & thin] = (158, 156, 154, 235)
        for at, vx, vy in chips:
            s = t - at * 0.13
            y = 27 + vy * s + 260 * s * s
            if s > 0 and y <= 28:
                img[int(y), int(50 - 24 * at + vx * s * 0.4)] = (96, 92, 92, 255)
        out.append(img)
    return out


def knee_dust() -> list:
    """The knee slams down: grit thrown low to both sides, chips hopping, a cloud that rolls out along the floor and thins."""
    rnd = random.Random(21)
    puffs = [(rnd.choice((-1, 1)) * rnd.uniform(30, 105), rnd.uniform(-26, -4), rnd.uniform(1.8, 3.9), rnd.uniform(0.55, 1.0)) for _ in range(26)]
    chips = [(rnd.uniform(-85, 85), rnd.uniform(-105, -50)) for _ in range(14)]
    out = []
    for f in range(32):
        img, t = np.zeros((48, 112, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:48, 0:112]
        for vx, vy, r, life in puffs:
            q = t / (0.5 * life)
            if q >= 1:
                continue
            go = (1 - math.exp(-6 * t)) / 6
            x, y, rr = 56 + vx * go * 1.9, 42 + vy * go * 1.6, r * (0.7 + 0.9 * q) * (1 - q ** 3)
            thin = ((xx + yy) % 2 == 0) | (q < 0.45)
            d = np.hypot(xx - x, (yy - y) * 1.3)
            img[(d <= rr) & (yy <= 45) & thin] = (112, 112, 116, 235)
            img[(d <= rr * 0.6) & (yy <= y) & thin] = (158, 156, 154, 235)
        for vx, vy in chips:
            y = 43 + vy * t + 330 * t * t
            if y <= 44:
                img[int(y), int(56 + vx * t * 0.8)] = (96, 92, 92, 255)
        out.append(img)
    return out


def rend_plough() -> list:
    """The sword's point dragged over the stones (aldric_rend.tip, 0.16 to 0.52 s): sparks kicked back and up from it, a scratch that cools behind it.
    The canvas is his home's 64 grid moved by (54, -20)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig" / "tools"))
    import aldric_rend as R
    rnd = random.Random(8)
    t0, t1 = 0.18, 0.52
    born = [t0 + (t1 - t0) * (i + rnd.random()) / 110 for i in range(110)]
    bits = [(b, math.radians(rnd.uniform(188, 262)), rnd.uniform(70, 205), rnd.uniform(0.08, 0.24)) for b in born]
    out = []
    for f in range(38):
        img, t = np.zeros((58, 168, 4), np.uint8), t0 + (f + 0.5) * STEP / 1000.0
        for i in range(160):                                  # the scratch
            at = t0 + (t1 - t0) * i / 159
            q = (t - at) / 0.17
            if 0 <= q < 1 and (q < 0.55 or i % 3):
                img[41, int(round(R.tip(at)[0] + 54))] = CORE if q < 0.12 else GOLD if q < 0.3 else ORANGE if q < 0.6 else RUST
        for b, a, v, life in bits:
            if not 0 <= t - b < life:
                continue
            for j in range(4):
                u = max(0.0, t - b - j * 0.007)
                x, y = R.tip(b)[0] + 54 + math.cos(a) * v * u + 0.35 * v * u, 40.4 + math.sin(a) * v * u + 340 * u * u
                q = (t - b) / life + j * 0.14
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < 168 and 0 <= yi <= 42 and not (j and img[yi, xi, 3]) and (j < 2 or q < 0.8):
                    img[yi, xi] = CORE if q < 0.3 else GOLD if q < 0.55 else ORANGE if q < 0.85 else RUST
        if t < t1:                                            # the bite at the point
            x = int(round(R.tip(t)[0] + 54))
            n = 2 + f % 2
            img[41, x - n:x + n + 1] = GOLD
            img[41 - n:26, x] = GOLD
            img[40:42, x - 1:x + 2] = CORE
        out.append(img)
    return out


def rend_cut() -> list:
    """The rip: a crescent from the stones up through the armour, over his head, gold rimmed."""
    head = [74, 42, 4, -30, -53, -66, -72, -76, -78, -79, -80, -80, -80]
    tail = [100, 98, 94, 84, 66, 45, 24, 4, -14, -30, -44, -57, -67]
    thick = [3, 6.5, 9.5, 10.5, 9.8, 8.9, 7.9, 6.8, 5.7, 4.6, 3.6, 2.7, 1.9]
    return [arc(112, 41.0, -t, -h, w, i < 9)[::-1].copy() for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def rend_plates() -> list:
    """Plates of armour torn loose: thrown up and away, turning, falling back; hot edges that cool."""
    rnd = random.Random(5)
    p = [(math.radians(rnd.uniform(-108, -28)), rnd.uniform(70, 150), rnd.uniform(1.6, 3.4), rnd.uniform(-900, 900), rnd.uniform(0.34, 0.6), rnd.uniform(0, 360)) for _ in range(11)]
    out = []
    for f in range(37):
        img, t = np.zeros((104, 128, 4), np.uint8), (f + 0.6) * STEP / 1000.0
        yy, xx = np.mgrid[0:104, 0:128]
        for a, v, r, w, life, a0 in p:
            q = t / life
            if q >= 1:
                continue
            x, y = 40 + math.cos(a) * v * t, 60 + math.sin(a) * v * t + 260 * t * t
            c, s = math.cos(math.radians(a0 + w * t)), math.sin(math.radians(a0 + w * t))
            u, k = (xx - x) * c + (yy - y) * s, -(xx - x) * s + (yy - y) * c
            size = r * (1 if q < 0.75 else 1 - (q - 0.75) * 3)
            on = (np.abs(u) <= size) & (np.abs(k) <= size * 0.62) & (yy < 102) & (xx < 126) & (yy > 1)
            img[on] = (74, 70, 82, 255)
            img[on & (k < 0)] = (128, 122, 134, 255)
            img[on & (u > size - 1.2)] = GOLD if q < 0.3 else ORANGE if q < 0.55 else (52, 48, 60, 255)
        out.append(img)
    return out


def icon_armor60() -> list:
    """The cracked shield over the enemy: the approved icon, popping in, splitting along its crack and thinning away."""
    src = Path(sys.argv[1]) / "icon_armor" / "sheet.png"
    ic = np.array(Image.open(src).convert("RGBA"))[:, 36:54]    # its third frame, at rest
    out = []
    for f in range(46):
        t = f / 60.0
        z = 0.45 + 0.8 * min(1, t / 0.07) if t < 0.07 else 1.25 - 0.25 * min(1, (t - 0.07) / 0.08)
        img = np.zeros((44, 44, 4), np.uint8)
        gap = 0.0 if t < 0.2 else min(2.0, (t - 0.2) * 14)
        drop = 0.0 if t < 0.5 else (t - 0.5) * 16
        for y in range(44):
            for x in range(44):
                side = -1 if x < 22 else 1
                u, v = (x + 0.5 - 22 - side * gap / 2) / z + 9, (y + 0.5 - 22 - drop * (1 if side > 0 else 0.5)) / z + 10
                if 0 <= u < 18 and 0 <= v < 20 and (u - 9) * side >= 0 and ic[int(v), int(u), 3] > 100:
                    if t > 0.55 and (x * 7 + y * 5) % 8 < (t - 0.55) * 42:
                        continue
                    img[y, x] = ic[int(v), int(u)]
        out.append(img)
    return out


BLOOD = [(236, 92, 82, 255), (204, 34, 40, 255), (150, 16, 28, 255), (92, 10, 20, 255)]


def pierce_thrust() -> list:
    """The thrust: speed lines drawn into one point (the canvas's pivot), white, a gold edge at the point."""
    rnd = random.Random(3)
    rays = [(dy, rnd.uniform(26, 58) * (1 - abs(dy) / 14), rnd.uniform(0, 0.25)) for dy in (-7, -5, -3, -2, 0, 1, 3, 4, 6)]
    out = []
    for f in range(10):
        img, u = np.zeros((40, 96, 4), np.uint8), (f + 1) / 10.0
        for dy, ln, late in rays:
            head = min(1.0, (u + 0.25) / 0.45)
            tail = max(0.0, (u - 0.2 - late) / 0.62)
            for i in range(int(ln)):
                k = i / max(1.0, ln - 1)                  # 0 at the back, 1 at the point
                if tail <= k <= head:
                    y = 20 + dy * (1 - k) ** 0.8
                    x = int(round(80 - ln + i))
                    if abs(dy) > 3 and k < 0.35 and (i + dy) % 2:
                        continue
                    img[int(round(y)), x] = CORE if k > 0.45 else MID if k > 0.2 else EDGE
        if 2 <= f <= 8:
            n = [6, 9, 8, 6, 4, 3, 2][f - 2]
            for i in range(n):
                for w in range(-(n - i) // 3, (n - i) // 3 + 1):
                    img[20 + w, 80 + i] = CORE if abs(w) < (n - i) // 3 else GOLD
        out.append(img)
    return out


def _drops(rnd, n: int, ang: tuple, speed: tuple, floor: float, spread: float) -> list:
    p = []
    for _ in range(n):
        a, v = math.radians(rnd.uniform(*ang)), rnd.uniform(*speed)
        p.append((rnd.uniform(0, spread), math.cos(a) * v, math.sin(a) * v, rnd.choice((1, 1, 2)), rnd.uniform(0.2, 0.42), floor + rnd.uniform(-2, 1)))
    return p


def _spray(img, t: float, drops: list, ox: int, oy: int) -> None:
    """Drops thrown from (ox, oy): a short streak, then a flat splat on the floor that dries away."""
    h, w = img.shape[:2]
    for born, vx, vy, r, dry, fl in drops:
        s = t - born
        if s < 0:
            continue
        g = 640.0
        land = (-vy + math.sqrt(vy * vy + 2 * g * fl)) / (2 * g) * 2
        if s < land:
            for j in range(4):
                q = max(0.0, s - j * 0.008)
                x, y = int(round(ox + vx * q)), int(round(oy + vy * q + 0.5 * g * q * q))
                if 1 <= x < w - 2 and 1 <= y < h - 2 and not (j and img[y, x, 3]):
                    img[y:y + (r if j < 2 else 1), x:x + (r if j < 2 else 1)] = BLOOD[min(3, j)] if s < 0.25 else BLOOD[min(3, j + 1)]
        elif s - land < dry:
            x, y = int(round(ox + vx * land)), int(round(oy + fl))
            n = 1 + r - (1 if (s - land) / dry > 0.6 else 0)
            for i in range(-n, n + 1):
                if 1 <= x + i < w - 1 and ((s - land) / dry < 0.5 or (x + i) % 2):
                    img[y, x + i] = BLOOD[2 if abs(i) < n else 3]


def pierce_bleed() -> list:
    """The blade goes in: a short spurt back along it."""
    d = _drops(random.Random(4), 16, (165, 235), (25, 90), 29.0, 0.05)
    out = []
    for f in range(40):
        img = np.zeros((64, 88, 4), np.uint8)
        _spray(img, (f + 0.7) * STEP / 1000.0, d, 62, 26)
        out.append(img)
    return out


def pierce_rip() -> list:
    """The blade is wrenched out: a torn red ribbon up along its way, and the spray that falls on the stones."""
    d = _drops(random.Random(17), 32, (186, 256), (45, 185), 29.0, 0.06) + _drops(random.Random(6), 7, (280, 330), (40, 100), 29.0, 0.04)
    out = []
    for f in range(48):
        img, t = np.zeros((108, 136, 4), np.uint8), (f + 0.7) * STEP / 1000.0
        head, tail = min(1.0, (f + 1) / 4.0), max(0.0, (f - 2) / 9.0)
        for i in range(161):
            k = i / 160.0
            if tail < 1 and tail <= k <= head:
                x = 92 + (1 - k) ** 2 * 0 + 2 * k * (1 - k) * -10 + k * k * -40
                y = 70 + 2 * k * (1 - k) * -26 + k * k * -30
                n = 3.6 * math.sin(math.pi * min(1, max(0.02, (k - tail) / max(0.05, head - tail))) ** 0.7) * (1 - 0.6 * tail)
                for w in range(-int(round(n)), int(round(n)) + 1):
                    q = w / max(1.0, n)
                    img[int(round(y + w * 0.9)), int(round(x - w * 0.5))] = CORE if -0.35 < q < 0.25 and tail < 0.5 else BLOOD[0] if q < -0.35 else BLOOD[1] if q < 0.6 else BLOOD[3]
        _spray(img, t, d, 92, 70)
        out.append(img)
    return out


def slam_wave() -> list:
    """The shove: the air pressed out ahead of the shield's face, three curved fronts that spread, open and break up."""
    out = []
    for f in range(16):
        img, t = np.zeros((88, 80, 4), np.uint8), (f + 1) / 16.0
        yy, xx = np.mgrid[0:88, 0:80]
        for n, (late, reach, half) in enumerate(((0.0, 46, 34), (0.12, 32, 26), (0.26, 20, 18))):
            u = (t - late) / (1 - late)
            if u <= 0:
                continue
            go = 1 - (1 - u) ** 2.4
            r, cx = 12 + half * go, 14 + reach * go - (12 + half * go) * 0.55
            d = np.hypot((xx - cx) / 0.62, yy - 44)
            a = np.degrees(np.arctan2(yy - 44, (xx - cx) / 0.62))
            w = 4.4 * (1 - u) ** 0.8 * np.clip(1 - np.abs(a) / 72.0, 0, 1) ** 0.5
            on = (np.abs(d - r) <= w / 2) & (np.abs(a) < 72)
            if u > 0.5:
                on &= ((a // 9).astype(int) % 3 != n % 3) | (u < 0.68)
            c = CORE if u < 0.45 else MID if u < 0.72 else EDGE
            img[on] = c
            img[on & (d - r > w * 0.22) & (u < 0.6)] = GOLD if n == 0 else c
        out.append(img)
    return out


def slam_chop() -> list:
    """The shield's edge coming down: a short heavy smear, iron grey into white, gold on the rim."""
    head = [-108, -66, -18, 6, 14, 17, 18, 19, 19, 19, 19]
    tail = [-134, -132, -124, -108, -84, -60, -38, -20, -6, 5, 12]
    thick = [4, 8, 11, 11.5, 10.5, 9, 7.4, 5.8, 4.4, 3.2, 2]
    return [arc(100, 36.0, t, h, w, i < 7) for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def slam_burst() -> list:
    """The edge bites: jagged spikes of light, longest down and out, over a white heart."""
    rnd = random.Random(12)
    sp = [(math.radians(a + rnd.uniform(-9, 9)), rnd.uniform(16, 26) + (12 if 10 < a < 170 else 0), rnd.uniform(2.4, 4.2)) for a in range(-160, 200, 30)]
    out = []
    for f in range(13):
        img, u = np.zeros((96, 96, 4), np.uint8), (f + 1) / 13.0
        yy, xx = np.mgrid[0:96, 0:96] - 48.0
        tip, root = 1 - (1 - min(1, u / 0.4)) ** 2, max(0.0, (u - 0.3) / 0.7)
        for a, ln, w in sp:
            along, off = xx * math.cos(a) + yy * math.sin(a), np.abs(-xx * math.sin(a) + yy * math.cos(a))
            k = along / ln
            on = (k >= root * 0.96) & (k <= tip) & (off <= w * (1 - k) * (1 - 0.6 * root) + 0.35)
            img[on] = GOLD if u < 0.55 else ORANGE if u < 0.8 else RUST
            img[on & (off <= w * (1 - k) * 0.5 * (1 - root))] = CORE
        if u < 0.5:
            img[np.hypot(xx, yy) <= 6 * (1 - u * 1.8)] = CORE
        out.append(img)
    return out


def ground_break() -> list:
    """The stones split under the enemy: cracks run out along the floor, shards hop, then the cracks fill with dust and go."""
    rnd = random.Random(31)
    cracks = []
    for a0 in (-160, -24, -4, 20, 158, 180, 62, 116):
        x, y, a, pts = 0.0, 0.0, math.radians(a0), [(0.0, 0.0)]
        for _ in range(rnd.randint(4, 7)):
            st = rnd.uniform(5, 10)
            b = a + rnd.uniform(-0.6, 0.6)
            x, y = x + math.cos(b) * st, y + math.sin(b) * st * 0.3
            pts.append((x, y))
        cracks.append(pts)
    chips = [(rnd.uniform(-46, 46), rnd.uniform(-120, -55), rnd.uniform(-40, 40), rnd.choice((1, 2, 2, 3))) for _ in range(16)]
    out = []
    for f in range(54):
        img, t = np.zeros((80, 176, 4), np.uint8), (f + 1) * STEP / 1000.0
        go = 1 - (1 - min(1, t / 0.1)) ** 2
        for ci, pts in enumerate(cracks):
            m = (len(pts) - 1) * go
            for i in range(len(pts) - 1):
                for j in range(12):
                    k = i + j / 12.0
                    if k > m or (t > 0.42 and (k * 37 + ci * 5) % 7 < (t - 0.42) * 17):
                        continue
                    x = 88 + pts[i][0] + (pts[i + 1][0] - pts[i][0]) * j / 12.0
                    y = 54 + pts[i][1] + (pts[i + 1][1] - pts[i][1]) * j / 12.0
                    xi, yi = int(round(x)), int(round(y))
                    if k < 0.8:
                        img[yi + 1, xi] = (40, 38, 46, 255)
                    img[yi, xi] = (40, 38, 46, 255)
                    if t < 0.12 and k < m * 0.7:
                        img[yi, xi] = GOLD if (i + j) % 2 else ORANGE
                    elif not img[yi - 1, xi, 3]:
                        img[yi - 1, xi] = (142, 144, 150, 255)
        for x0, vy, vx, r in chips:
            y = vy * t + 300 * t * t
            if y <= 0:
                x, yy0 = int(88 + x0 * 0.5 + vx * t), int(52 + y)
                img[yy0:yy0 + r, x:x + r] = (92, 90, 96, 255)
                img[yy0, x:x + r] = (150, 150, 156, 255)
        out.append(img)
    return out


def ram_wind() -> list:
    """The run behind the shield (aldric_ram.body, 0.2 s to the blow): the air parts round its face and streams back, longer as he speeds up."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig" / "tools"))
    import aldric_ram as M
    t0, t1 = 0.2, M.IMPACT
    st = [(sg, off, ph, ln) for sg in (-1, 1) for off, ph, ln in ((17, 0.0, 1.0), (21, 0.37, 0.72), (26, 0.71, 0.5))]
    out = []
    for f in range(21):
        img, t = np.zeros((84, 208, 4), np.uint8), t0 + (f + 0.5) * STEP / 1000.0
        ex = 40 + M.body(min(t, t1)) + 62
        fast = min(1.0, (t - t0) / (t1 - t0))
        gone = max(0.0, (t - t1) / 0.08)
        for sg, off, ph, ln in st:
            n = int((14 + 32 * fast) * ln * (1 - gone))
            if gone >= 1:
                continue
            for i in range(-9, n):
                if i < 0:                                  # round the rim of the shield
                    q = (i + 9) / 9.0
                    x, y = ex + 3 - 11 * q * q, sg * (5 + (off - 5) * math.sin(q * math.pi / 2))
                else:
                    x, y = ex - 8 - i, sg * (off + 2.5 * math.sin(i / 9.0 + ph * 6 + f * 0.5))
                k = max(0, i) / max(1.0, n)
                if (i + int(f * 3 + ph * 20)) % 13 > (10 if k < 0.5 else 6):
                    continue
                yi, xi = int(round(42 + y)), int(round(x))
                if 1 <= xi < 206:
                    img[yi, xi] = CORE if k < 0.3 else MID if k < 0.65 else EDGE
                    if k < 0.35 and off < 22:
                        img[yi + sg, xi] = MID
        if fast > 0.4 and gone < 1:                        # the pressed air ahead of it
            for a in range(-46, 47):
                if (a + f * 5) % 23 < 17:
                    img[int(round(42 + 20 * math.sin(math.radians(a)))), int(round(ex - 12 + 20 * math.cos(math.radians(a))))] = CORE
        out.append(img)
    return out


def ram_crash() -> list:
    """The whole weight lands: a cone of splinters thrown ahead, a white heart flattened on the shield, dust beaten off it."""
    rnd = random.Random(23)
    sp = [(math.radians(a + rnd.uniform(-5, 5)), rnd.uniform(26, 46) * (1 - abs(a) / 150), rnd.uniform(2.6, 4.6)) for a in range(-78, 90, 13)]
    out = []
    for f in range(15):
        img, u = np.zeros((104, 80, 4), np.uint8), (f + 1) / 15.0
        yy, xx = np.mgrid[0:104, 0:80]
        yy, xx = yy - 52.0, xx - 20.0
        tip, root = 1 - (1 - min(1, u / 0.45)) ** 2, max(0.0, (u - 0.22) / 0.78)
        for a, ln, w in sp:
            along, off = xx * math.cos(a) + yy * math.sin(a), np.abs(-xx * math.sin(a) + yy * math.cos(a))
            k = along / ln
            on = (k >= 0.12 + root * 0.86) & (k <= tip) & (off <= w * (1 - k) * (1 - 0.5 * root) + 0.35)
            img[on] = CORE if u < 0.3 else GOLD if u < 0.6 else ORANGE if u < 0.82 else RUST
            img[on & (off > w * (1 - k) * 0.55)] = GOLD if u < 0.45 else ORANGE
        if u < 0.42:                                       # the heart: a short lens bent round the shield, gone before it is a line
            q = u / 0.42
            half = 8 + 11 * min(1, q * 2)
            bend = xx + 2 + 5 * (yy / 19.0) ** 2
            img[(bend / (5.5 * (1 - q) + 1.2)) ** 2 + (yy / half) ** 2 <= 1 - 0.6 * q] = CORE
        out.append(img)
    return out


def slide_dust() -> list:
    """The enemy's feet ploughed back over the stones: two low furrows of grit, left to right, rolling up and thinning."""
    rnd = random.Random(41)
    bits = [(rnd.random(), rnd.choice((0, 1)), rnd.uniform(1.3, 3.0), rnd.uniform(-16, -3), rnd.uniform(0.6, 1.0)) for _ in range(34)]
    chips = [(rnd.random(), rnd.uniform(10, 60), rnd.uniform(-85, -35)) for _ in range(12)]
    out = []
    for f in range(32):
        img, t = np.zeros((40, 88, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:40, 0:88]
        for at, foot, r, vy, life in bits:
            q = (t - at * 0.14) / (0.36 * life)
            if not 0 <= q < 1:
                continue
            x, y, rr = 14 + 16 * at + foot * 22 + 9 * q, 34 + vy * q * 0.8, r * (0.75 + 0.9 * q) * (1 - q ** 3)
            thin = ((xx + yy) % 2 == 0) | (q < 0.45)
            d = np.hypot(xx - x, (yy - y) * 1.3)
            img[(d <= rr) & thin & (yy < 38)] = (112, 112, 116, 235)
            img[(d <= rr * 0.6) & (yy <= y) & thin] = (158, 156, 154, 235)
        for at, vx, vy in chips:
            s = t - at * 0.14
            y = 34 + vy * s + 300 * s * s
            if s > 0 and y <= 36:
                img[int(y), int(16 + 30 * at + vx * s)] = (96, 92, 92, 255)
        out.append(img)
    return out


def ap_mote() -> list:
    """The tempo he takes back: a gold spark-diamond that turns as it flies, crumbs behind it, and a small ring of light as it is taken in."""
    out = []
    for f in range(34):
        img = np.zeros((40, 40, 4), np.uint8)
        yy, xx = np.mgrid[0:40, 0:40] - 20.0
        if f < 26:
            w = 1.6 + 2.6 * abs(math.cos(f * 0.32))
            grow = min(1.0, (f + 1) / 5.0)
            on = np.abs(xx) / (w * grow + 0.4) + np.abs(yy) / (6.0 * grow + 0.4) <= 1
            img[on] = ORANGE
            img[np.abs(xx) / (w * grow * 0.75 + 0.3) + np.abs(yy) / (4.6 * grow + 0.3) <= 1] = GOLD
            img[np.abs(xx) / (w * grow * 0.4 + 0.3) + np.abs(yy) / (2.8 * grow + 0.3) <= 1] = CORE
            for j in range(1, 6):
                if (f + j) % 3:
                    x, y = 20 + 2 + j * 2.6, 20 + 2.4 * math.sin(f * 0.7 + j * 1.9)
                    img[int(y), int(x)] = GOLD if j < 3 else ORANGE if j < 5 else RUST
        else:
            u = (f - 25) / 9.0
            for a in range(0, 360, 45):
                for r in range(int(3 + 9 * u), int(5 + 11 * u ** 0.6) + 1):
                    x, y = 20 + r * math.cos(math.radians(a)), 20 + r * math.sin(math.radians(a))
                    img[int(round(y)), int(round(x))] = CORE if u < 0.4 else GOLD if u < 0.75 else ORANGE
        out.append(img)
    return out


def hilt_jab() -> list:
    """The pommel lands: a small hard pop, four blunt spikes and a dented ring of chips, over in a fifth of a second."""
    rnd = random.Random(8)
    chips = [(math.radians(a + rnd.uniform(-12, 12)), rnd.uniform(60, 125)) for a in range(-100, 110, 21)]
    out = []
    for f in range(13):
        img, u = np.zeros((56, 56, 4), np.uint8), (f + 1) / 13.0
        yy, xx = np.mgrid[0:56, 0:56] - 28.0
        tip, root = 1 - (1 - min(1, u / 0.35)) ** 2, max(0.0, (u - 0.25) / 0.6)
        for a, ln in ((-52, 17), (52, 17), (0, 21), (-128, 10), (128, 10)):
            a = math.radians(a)
            k, off = (xx * math.cos(a) + yy * math.sin(a)) / ln, np.abs(-xx * math.sin(a) + yy * math.cos(a))
            on = (k >= root) & (k <= tip) & (off <= 4.2 * (1 - k) * (1 - 0.7 * min(1, root)) + 0.4)
            img[on] = GOLD if u < 0.6 else ORANGE
            img[on & (off <= 2.0 * (1 - k))] = CORE
        if u < 0.4:
            img[np.hypot(xx, yy) <= 5.5 * (1 - u * 2)] = CORE
        t = (f + 1) * STEP / 1000.0
        for a, v in chips:
            q = 1 - math.exp(-t * 9)
            x, y = 28 + math.cos(a) * v * q / 6.5, 28 + math.sin(a) * v * q / 6.5 + 60 * t * t
            if u < 0.95:
                img[int(y), int(x)] = CORE if u < 0.4 else MID
        out.append(img)
    return out


def combo_thrust() -> list:
    """The last thrust goes through: speed lines drawn into the point, then a long white lance and torn air out behind the enemy."""
    rnd = random.Random(19)
    inn = [(dy, rnd.uniform(34, 70) * (1 - abs(dy) / 18), rnd.uniform(0, 0.2)) for dy in (-10, -8, -6, -4, -2, -1, 1, 3, 5, 7, 9)]
    outw = [(math.radians(a), rnd.uniform(0.62, 1.0), rnd.uniform(1.2, 2.2)) for a in (-30, -19, -9, 8, 18, 29)]
    out = []
    for f in range(20):
        img, u = np.zeros((72, 184, 4), np.uint8), (f + 1) / 20.0
        yy, xx = np.mgrid[0:72, 0:184]
        yy, xx = yy - 36.0, xx - 86.0
        head, tail = min(1.0, (u + 0.15) / 0.3), max(0.0, (u - 0.18) / 0.4)
        for dy, ln, late in inn:
            for i in range(int(ln)):
                k = i / max(1.0, ln - 1)
                if tail + late * 0.4 <= k <= head:
                    if abs(dy) > 4 and k < 0.4 and (i + dy) % 2:
                        continue
                    img[int(round(36 + dy * (1 - k) ** 0.8)), int(round(86 - ln + i))] = CORE if k > 0.4 else MID if k > 0.18 else EDGE
        if u > 0.14:
            v = (u - 0.14) / 0.86
            tip, root = 1 - (1 - min(1, v / 0.28)) ** 2, max(0.0, (v - 0.2) / 0.8) ** 0.8
            for a, ln, w in outw:
                ln = 40 * ln
                k, off = (xx * math.cos(a) + yy * math.sin(a)) / ln, np.abs(-xx * math.sin(a) + yy * math.cos(a))
                on = (k >= 0.1 + root) & (k <= tip) & (off <= w * np.sin(np.pi * np.clip(k, 0, 1)) * (1 - root) + 0.3)
                on &= ~((v > 0.45) & ((xx.astype(int) // 3 + int(a * 40)) % 3 == 0))
                img[on] = GOLD if v < 0.35 else ORANGE if v < 0.65 else RUST
            k = xx / 50.0
            on = (k >= -0.12 + root * 1.1) & (k <= tip) & (np.abs(yy) <= 5.2 * (1 - np.clip(k, 0, 1)) ** 0.7 * (1 - root) + 0.3)
            img[on] = GOLD
            img[on & (np.abs(yy) <= 3.4 * (1 - np.clip(k, 0, 1)) ** 0.7 * (1 - root))] = CORE
        out.append(img)
    return out


ROCK = ((44, 42, 50, 255), (74, 72, 80, 255), (108, 106, 112, 255), (156, 154, 158, 255))   # outline, shade, face, lit edge


def _poly(img: np.ndarray, pts: list, col: tuple) -> None:
    from PIL import ImageDraw
    im = Image.fromarray(img)
    ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=col)
    img[:] = np.array(im)


def _spike(img: np.ndarray, x: float, floor: float, h: float, w: float, lean: float) -> None:
    """A blade of rock standing out of the floor: a shaded right side, a face, a lit left edge."""
    if h < 1.5:
        return
    tx, ty = x + lean * h, floor - h
    _poly(img, [(x - w - 1, floor + 1), (tx - 0.5, ty - 1), (tx + 1, ty - 1), (x + w + 1, floor + 1)], ROCK[0])
    _poly(img, [(x - w, floor), (tx, ty), (x + w, floor)], ROCK[1])
    _poly(img, [(x - w, floor), (tx, ty), (x + w * 0.15, floor)], ROCK[2])
    for i in range(int(h * 0.75)):
        k = i / h
        img[int(round(ty + i)), int(round(tx + (x - w - tx) * k))] = ROCK[3]


def _dust(img: np.ndarray, puffs: list, t: float, x0: float, floor: float) -> None:
    """Low rolling dust: puffs of (late, x, vx, vy, r, life)."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for late, px, vx, vy, r, life in puffs:
        q = (t - late) / life
        if not 0 <= q < 1:
            continue
        go = (1 - math.exp(-5 * (t - late))) / 5
        x, y, rr = x0 + px + vx * go, floor + vy * go, r * (0.7 + 0.9 * q) * (1 - q ** 3)
        thin = ((xx + yy) % 2 == 0) | (q < 0.4)
        d = np.hypot(xx - x, (yy - y) * 1.3)
        img[(d <= rr) & (yy <= floor + 3) & thin] = (112, 112, 116, 235)
        img[(d <= rr * 0.6) & (yy <= y) & thin] = (158, 156, 154, 235)


def quake_ridge() -> list:
    """The shield's point goes into the floor: blades of rock break out one after another, taller towards the enemy, stand, and crumble."""
    rnd = random.Random(27)
    sp = [(0.0 + i * 0.022, 8 + i * 8.6 + rnd.uniform(-1.5, 1.5), 7 + i * 3.4 + rnd.uniform(-2, 2), 3 + i * 0.45, rnd.uniform(0.12, 0.34)) for i in range(7)]
    sp += [(d + 0.02, x + rnd.uniform(-4, 4), h * 0.5, w * 0.8, -ln * 0.7) for d, x, h, w, ln in sp[1:]]
    puffs = [(d + rnd.uniform(0, 0.05), x, rnd.uniform(-26, 40), rnd.uniform(-22, -4), rnd.uniform(2, 3.8), rnd.uniform(0.35, 0.62)) for d, x, *_ in sp for _ in range(3)]
    puffs += [(0.44 + d * 0.5 + rnd.uniform(0, 0.06), x, rnd.uniform(-24, 24), rnd.uniform(-14, -3), rnd.uniform(2, 3.4), rnd.uniform(0.3, 0.45)) for d, x, *_ in sp for _ in range(2)]
    chips = [(d, x, rnd.uniform(-20, 60), rnd.uniform(-150, -70), rnd.choice((1, 2, 2))) for d, x, *_ in sp for _ in range(2)]
    out = []
    for f in range(62):
        img, t = np.zeros((72, 104, 4), np.uint8), (f + 1) * STEP / 1000.0
        for d, x, h, w, ln in sorted(sp, key=lambda q: -q[2]):
            u = t - d
            if u <= 0:
                continue
            up = min(1.0, u / 0.055)
            k = (1 - (1 - up) ** 2) * (1 + 0.14 * math.exp(-u * 22)) if u < 0.4 else 1.0
            down = max(0.0, (t - 0.42 - d * 0.5) / 0.2)
            _spike(img, 10 + x, 62, h * k * max(0.0, 1 - down ** 2), w * (1 - 0.3 * min(1, down)), ln)
        _dust(img, puffs, t, 10, 61)
        for d, x, vx, vy, r in chips:
            u = t - d
            y = 60 + vy * u + 330 * u * u
            if u > 0 and 1 < y <= 62:
                xi = int(min(100, 10 + x + vx * u))
                img[int(y):int(y) + r, xi:xi + r] = ROCK[2]
                img[int(y), xi:xi + r] = ROCK[3]
        out.append(img)
    return out


def quake_chop() -> list:
    """The sword over his head and down into the floor: one tall heavy crescent, white with a hot rim, drawn thin from the top."""
    head = [-116, -78, -24, 22, 37, 40, 41, 42, 42, 42, 42, 42, 42]
    tail = [-138, -136, -130, -122, -106, -86, -64, -42, -22, -5, 9, 20, 29]
    thick = [5, 10, 14, 16, 15.5, 14, 12, 10, 8, 6, 4.6, 3.4, 2.2]
    return [arc(148, 47.0, t, h, w, i < 9) for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def quake_break() -> list:
    """The ground splits: a jagged rift runs out both ways, slabs are thrown up on edge beside it and fall back, boulders fly, a wall of dust."""
    rnd = random.Random(44)
    rift = {}
    for sg, ln in ((-1, 46), (1, 52)):
        y, pts = 0.0, []
        for i in range(ln + 1):
            if i % 5 == 0:
                y = max(-3.0, min(4.0, y + rnd.uniform(-2.6, 2.8)))
            pts.append((sg * i, y))
        rift[sg] = pts
    slabs = [(0.01 + abs(x) * 0.0011, x, h, w, ln) for x, h, w, ln in ((-34, 9, 6, -0.7), (-23, 15, 7, -0.55), (-11, 21, 7, -0.35), (1, 26, 6, 0.1), (12, 22, 8, 0.4), (25, 15, 7, 0.6), (37, 9, 6, 0.75))]
    rocks = [(rnd.uniform(-22, 24), rnd.uniform(-74, 78), rnd.uniform(-205, -95), rnd.uniform(1.8, 4.6), rnd.uniform(0, 6), rnd.uniform(-9, 9), [rnd.uniform(0.7, 1.1) for _ in range(7)]) for _ in range(15)]
    puffs = [(rnd.uniform(0, 0.09), rnd.uniform(-34, 34), 0, rnd.uniform(-46, -6), rnd.uniform(2.6, 5.6), rnd.uniform(0.4, 0.85)) for _ in range(46)]
    puffs = [(d, x, x * rnd.uniform(1.2, 3.4), vy, r, lf) for d, x, _, vy, r, lf in puffs]
    out = []
    for f in range(66):
        img, t = np.zeros((104, 168, 4), np.uint8), (f + 1) * STEP / 1000.0
        go = 1 - (1 - min(1, t / 0.09)) ** 2
        close = max(0.0, (t - 0.45) / 0.4)
        for sg, pts in rift.items():
            n = int(len(pts) * go)
            for i, (x, y) in enumerate(pts[:n]):
                w = 3.4 * (1 - i / len(pts)) ** 0.8 * (1 - close)
                if close > 0 and (i * 7) % 11 < close * 11:
                    continue
                for k in range(-int(round(w)), int(round(w)) + 1):
                    img[int(round(88 + y * 0.6)) + k, 84 + x] = (22, 20, 26, 255)
                if t < 0.2:
                    img[int(round(88 + y * 0.6)), 84 + x] = GOLD if t < 0.1 else ORANGE
                img[int(round(88 + y * 0.6)) - int(round(w)) - 1, 84 + x] = ROCK[3]
        for d, x, h, w, ln in sorted(slabs, key=lambda q: -q[2]):
            u = t - d
            if u <= 0:
                continue
            k = (1 - (1 - min(1, u / 0.07)) ** 2) * (1 + 0.16 * math.exp(-u * 16))
            down = max(0.0, (u - 0.34) / 0.2)
            _spike(img, 84 + x, 88, h * k * max(0.0, 1 - down ** 2), w, ln)
        _dust(img, puffs, t, 84, 88)
        for x0, vx, vy, r, a0, sp, rr in rocks:
            y = 84 + vy * t + 270 * t * t
            if y > 88 or y < 6:
                continue
            x, a = 84 + x0 + vx * t, a0 + sp * t
            pt = [(math.cos(a + i * math.tau / 7) * r * q, math.sin(a + i * math.tau / 7) * r * q) for i, q in enumerate(rr)]
            if not 8 < x < 160:
                continue
            _poly(img, [(x + px * 1.25, y + py * 1.25) for px, py in pt], ROCK[0])
            _poly(img, [(x + px, y + py) for px, py in pt], ROCK[1])
            _poly(img, [(x + px * 0.75 - 0.6, y + py * 0.65 - 0.8) for px, py in pt], ROCK[2])
            if r > 2.4:
                img[int(y - r * 0.55), int(x - r * 0.4):int(x + r * 0.3) + 1] = ROCK[3]
        out.append(img)
    return out


def _wall() -> np.ndarray:
    """A length of battlement, 38 x 46: courses of cut stone, a taller middle, three merlons, gold along its top edges."""
    img = np.zeros((46, 38, 4), np.uint8)
    top = lambda x: (8 if 12 <= x < 26 else 15) - (6 if (12 <= x < 16 or 22 <= x < 26 or 0 <= x < 5 or 33 <= x < 38 or 17 <= x < 21) else 0)
    rnd = random.Random(6)
    tone = {}
    for y in range(46):
        for x in range(38):
            if y < top(x):
                continue
            row = y // 6
            brick = (x + (row % 2) * 4) // 8
            joint = y % 6 == 5 or (x + (row % 2) * 4) % 8 == 7
            t = tone.setdefault((row, brick), rnd.choice((1, 2, 2, 2)))
            img[y, x] = ROCK[0] if joint else ROCK[t]
            if not joint and (y % 6 == 0 or (x + (row % 2) * 4) % 8 == 0) and t == 2:
                img[y, x] = ROCK[3]
            if y == top(x) or (y < top(x - 1) if x else False) or (y < top(x + 1) if x < 37 else False):
                img[y, x] = GOLD
            elif y == top(x) + 1:
                img[y, x] = ORANGE
    img[8:, 0] = img[8:, 37] = ROCK[0]
    return img


def bulwark_wall() -> list:
    """The wall comes up out of the floor in three thrusts with grit at its foot, a band of light climbs it, then it goes stone by stone into gold
    motes that fly to the shield (left, low) and the lifted sword (left, high). The pivot is the wall's foot."""
    wall, rnd = _wall(), random.Random(15)
    H, W = 46, 38
    gone = {(cy, cx): 0.24 + 0.17 * (1 - cx / 13.0) * 0.35 + 0.17 * cy / 16.0 * 0.4 + rnd.uniform(0, 0.09) for cy in range(16) for cx in range(13)}
    fly = [(cy, cx, rnd.uniform(0.17, 0.25), rnd.uniform(-14, 14), rnd.random() < 0.38) for (cy, cx) in gone if rnd.random() < 0.42 and wall[min(45, cy * 3 + 1), min(37, cx * 3 + 1), 3]]
    puffs = [(rnd.uniform(0, 0.1), rnd.uniform(-20, 20), 0, rnd.uniform(-20, -3), rnd.uniform(2, 4), rnd.uniform(0.3, 0.55)) for _ in range(24)]
    puffs = [(d, x, x * rnd.uniform(0.8, 2.6), vy, r, lf) for d, x, _, vy, r, lf in puffs]
    fx, fy = 78, 90                                            # the foot's middle on the canvas
    out = []
    for f in range(42):
        img, t = np.zeros((100, 128, 4), np.uint8), (f + 1) * STEP / 1000.0
        for cx in range(W):
            late = 0.0 if 12 <= cx < 26 else 0.045 if cx < 12 else 0.075
            u = max(0.0, min(1.0, (t - late) / 0.09))
            up = int(round(H * (1 - (1 - u) ** 2.2)))
            for y in range(H - up, H):
                sy = y - (H - up)
                c = wall[sy, cx]
                if not c[3] or t > gone[(sy // 3, cx // 3)]:
                    continue
                yy, xx = fy - H + y, fx - W // 2 + cx
                band = (t - 0.1) / 0.12 * 60                     # the light's height over the floor
                near = abs((fy - yy) - band + 0.25 * cx)
                left = gone[(sy // 3, cx // 3)] - t
                img[yy, xx] = CORE if near < 2.2 or left < 0.018 else GOLD if near < 4.5 or left < 0.045 else c
        _dust(img, puffs, t, fx, fy)
        for cy, cx, dur, bend, high in fly:
            u = (t - gone[(cy, cx)]) / dur
            if not 0 <= u <= 1:
                continue
            x0, y0 = fx - W // 2 + cx * 3, fy - H + cy * 3
            x1, y1 = (14, 22) if high else (42, 70)
            e = u * u
            x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e + bend * math.sin(math.pi * u)
            xi, yi = int(max(1, min(125, x))), int(max(1, min(97, y)))
            img[yi, xi] = CORE if u < 0.7 else GOLD
            tx, ty = int(max(1, min(126, x + 2.5 * u + 1))), int(max(1, min(98, y - (y1 - y0) * 0.05 * u)))
            img[ty, tx] = GOLD if u < 0.6 else ORANGE
        out.append(img)
    return out


def _rim_run(name: str, frames: int) -> list:
    """A light that runs once round the rim of one of the rig's shield pictures, drawn on that picture's own art pixels."""
    src = Path(__file__).resolve().parents[1] / "rig" / "out" / name
    if not src.exists():
        src = Path(sys.argv[1]).resolve().parents[1] / "units" / "hero_aldric_veyr" / "rig" / name
    a = np.array(Image.open(src).convert("RGBA"))[3::6, 3::6, 3] > 0
    a = np.pad(a, 2)                                           # the pivot (2, 2) is the picture's own corner
    p = np.pad(a, 1)
    edge = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    p = np.pad(a & ~edge, 1)
    inner = (a & ~edge) & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    yy, xx = np.nonzero(a)
    cy, cx = yy.mean(), xx.mean()
    gy, gx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    ang = (np.degrees(np.arctan2(gy - cy, gx - cx)) + 115) % 360      # 0 = the top left corner, clockwise
    out = []
    for f in range(frames):
        img, head = np.zeros((*a.shape, 4), np.uint8), (f + 1) / frames * 440 - 5
        d = head - ang
        img[edge & (d >= 0) & (d < 78)] = RUST
        img[edge & (d >= 0) & (d < 58)] = ORANGE
        img[edge & (d >= 0) & (d < 38)] = GOLD
        img[(edge & (d >= 0) & (d < 16))] = CORE
        img[(inner & (d >= 0) & (d < 18))] = GOLD
        out.append(img)
    return out


COLD, PALE, DEEP = (236, 246, 255, 255), (168, 206, 236, 255), (92, 124, 164, 255)      # the light of his steel on guard


def _cold(img: np.ndarray) -> np.ndarray:
    """A gold rimmed crescent in cold steel."""
    out = img.copy()
    for a, b in ((GOLD, COLD), (ORANGE, PALE), (RUST, DEEP), (MID, PALE), (EDGE, DEEP)):
        out[(img[..., :3] == a[:3]).all(-1) & (img[..., 3] > 0)] = b
    warm = (out[..., 0].astype(int) > out[..., 2].astype(int) + 14) & (out[..., 3] > 0)
    out[warm] = PALE
    return out


def iron_cut() -> list:
    """The answering slash: a lean cold crescent, up from the hip across the enemy."""
    head = [62, 20, -22, -48, -60, -66, -69, -71, -72, -73, -73]
    tail = [84, 82, 76, 60, 36, 12, -10, -28, -42, -53, -62]
    thick = [3, 6, 8.4, 8, 7, 5.8, 4.7, 3.7, 2.9, 2.2, 1.6]
    return [_cold(arc(100, 36.0, -t, -h, w, i < 8)[::-1].copy()) for i, (h, t, w) in enumerate(zip(head, tail, thick))]


def iron_clang() -> list:
    """The blade rung on the shield's rim: a white star, sparks thrown up in a fan, three thin rings of sound that open and break."""
    rnd = random.Random(37)
    sp = [(math.radians(rnd.uniform(-168, -12)), rnd.uniform(110, 260), rnd.uniform(0.14, 0.36)) for _ in range(22)]
    out = []
    for f in range(27):
        img, t = np.zeros((112, 112, 4), np.uint8), (f + 0.8) * STEP / 1000.0
        yy, xx = np.mgrid[0:112, 0:112] - 60.0
        yy = yy - 6.0
        d, a = np.hypot(xx, yy), np.degrees(np.arctan2(yy, xx))
        for late, reach in ((0.0, 42), (0.06, 34), (0.12, 26)):
            u = (t - late) / 0.27
            if 0 < u < 1:
                r = 5 + reach * (1 - (1 - u) ** 2)
                on = (np.abs(d - r) < 0.62) & (a < 12) | (np.abs(d - r) < 0.62) & (a > 168)
                on &= ((a // 8).astype(int) % 3 != 1) | (u < 0.45)
                img[on] = COLD if u < 0.4 else PALE if u < 0.7 else DEEP
        for ang, v, life in sp:
            if t > life:
                continue
            for j in range(4):
                s = max(0.0, t - j * 0.009)
                go = (1 - math.exp(-5 * s)) / 5
                x, y = 60 + math.cos(ang) * v * go * 1.5, 66 + math.sin(ang) * v * go * 1.5 + 130 * s * s
                q = t / life + j * 0.12
                if 1 < x < 110 and 1 < y < 110:
                    img[int(y), int(x)] = COLD if q < 0.4 else GOLD if q < 0.7 else ORANGE
        u = t / 0.12
        if u < 1:
            on = (np.abs(xx) ** 0.55 + np.abs(yy) ** 0.55) <= (17 * (1 - u) + 2) ** 0.55
            img[on] = COLD
        out.append(img)
    return out


def steel_glint() -> list:
    """The light that runs down the blade on guard, from the hilt (the pivot) to the point, and stands there as a small star."""
    out = []
    for f in range(17):
        img = np.zeros((25, 56, 4), np.uint8)
        head = 6 + (f + 1) * 4.2
        for i in range(8, 42):
            d = head - i
            if 0 <= d < 13:
                img[12, i] = COLD if d < 6 else PALE
                if d < 5:
                    img[11, i] = COLD
                if d < 2.5:
                    img[13, i] = img[10, i] = PALE
        k = f - 7
        if 0 <= k < 10:
            n = [3, 6, 9, 10, 9, 7, 5, 4, 2, 1][k]
            for i in range(-n, n + 1):
                img[12, 42 + i] = COLD if abs(i) < n * 0.6 else PALE
                img[12 + i, 42] = COLD if abs(i) < n * 0.6 else PALE
            if n > 5:
                img[11:14, 41:44] = COLD
        out.append(img)
    return out


def counter_wave() -> list:
    """Counter: a cold blade of air that leaves the shield; it flies point first, opening, its tail torn into threads."""
    out = []
    for f in range(12):
        img, u = np.zeros((72, 56, 4), np.uint8), (f + 1) / 12.0
        yy, xx = np.mgrid[0:72, 0:56]
        r = 14 + 14 * min(1, u * 1.6)
        d, a = np.hypot(xx - (44 - r), yy - 36), np.degrees(np.arctan2(yy - 36, xx - (44 - r)))
        w = 6.4 * np.clip(1 - np.abs(a) / 74, 0, 1) ** 0.6 * (1 if u < 0.75 else (1 - u) * 4)
        on = (np.abs(a) < 74) & (d <= r) & (d >= r - w)
        img[on] = PALE
        img[on & (d >= r - w * 0.55)] = COLD
        img[on & (d < r - w * 0.85)] = DEEP
        for n, dy in enumerate((-19, -11, -4, 5, 12, 20)):
            ln = int((9 + (n * 5) % 8) * min(1, u * 2) * (1 if u < 0.75 else (1 - u) * 4))
            x0 = 44 - r + math.sqrt(max(0, r * r - dy * dy)) - 7 if abs(dy) < r else 0
            for i in range(ln):
                if x0 and (i + f + n) % 5:
                    xi = int(x0 - i)
                    if xi > 1:
                        img[36 + dy, xi] = PALE if i < ln * 0.5 else DEEP
        out.append(img)
    return out


def _fire(k: float) -> tuple:
    return CORE if k > 0.78 else GOLD if k > 0.48 else ORANGE if k > 0.2 else RUST


def _blade_fire(frames: int, band) -> list:
    """Fire on the blade, drawn on the sword picture's own art pixels (45 x 23, 8 px of margin): the pivot is that picture's corner. band(f, u) is how
    much of it burns at u (0 = guard, 1 = point)."""
    x0, y0, x1, y1 = 12.0, 6.5, 43.5, 21.5
    ln = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
    yy, xx = np.mgrid[0:39, 0:61] - 8.0
    u = ((xx - x0) * ux + (yy - y0) * uy) / ln
    v = -(xx - x0) * uy + (yy - y0) * ux
    out = []
    for f in range(frames):
        img, t = np.zeros((39, 61, 4), np.uint8), f * STEP / 1000.0
        for side, ph in ((-1, 0.0), (1, 2.1)):
            n = np.sin(u * 23 - t * 31 + ph) + 0.8 * np.sin(u * 41 - t * 47 + ph * 2.3) + 0.6 * np.sin(u * 11 - t * 19 + ph)
            h = (2.2 + 1.5 * n) * band(f, u) * np.clip(1.25 - u * 0.75, 0, 1)
            d = v * side - 1.6
            on = (u > 0.02) & (u < 1.02) & (d > -0.6) & (d < h)
            k = 1 - d / np.maximum(0.6, h)
            for lo, c in ((0.0, RUST), (0.25, ORANGE), (0.55, GOLD), (0.85, CORE)):
                img[on & (k >= lo)] = c
        out.append(img)
    return out


def blade_burn() -> list:
    """Warcry: the blade takes fire in the roar and burns until the chop has landed (1.1 s)."""
    n = 66
    return _blade_fire(n, lambda f, u: min(1.0, f / 9.0) * min(1.0, (n - f) / 9.0) * 1.25)


def blade_run() -> list:
    """While he has Atk Up: a lick of fire that runs down the blade from the guard to the point."""
    return _blade_fire(34, lambda f, u: np.clip(1 - np.abs(u - (f / 34.0 * 1.5 - 0.25)) / 0.24, 0, 1) * 1.15)


def roar_wave() -> list:
    """The roar: ragged golden fronts of sound thrown out round his head, thick and short lived, with streaks between them."""
    rnd = random.Random(52)
    st = [(rnd.uniform(0, 360), rnd.uniform(0, 0.24), rnd.uniform(6, 13)) for _ in range(40)]
    out = []
    for f in range(33):
        img, t = np.zeros((136, 176, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:136, 0:176]
        yy, xx = yy - 68.0, xx - 88.0
        d, a = np.hypot(xx / 1.28, yy), np.degrees(np.arctan2(yy, xx / 1.28))
        for n, late in enumerate((0.0, 0.11, 0.22)):
            u = (t - late) / 0.28
            if not 0 < u < 1:
                continue
            r = 13 + 50 * (1 - (1 - u) ** 1.8) + 1.6 * np.sin(np.radians(a) * 9 + n * 2) + 1.1 * np.sin(np.radians(a) * 17 + f)
            w = 3.6 * (1 - u) ** 0.7 + 0.4
            on = np.abs(d - r) < w / 2
            if u > 0.35:
                on &= (np.sin(np.radians(a) * 13 + n * 1.7) > (u - 0.35) * 2.6 - 1.0)
            img[on] = CORE if u < 0.28 else GOLD if u < 0.6 else ORANGE if u < 0.85 else RUST
            if u < 0.6:
                img[on & (d > r + w * 0.12)] = GOLD if u < 0.28 else ORANGE
        for a0, late, ln in st:
            u = (t - late) / 0.26
            if not 0 < u < 1:
                continue
            r = 18 + 44 * (1 - (1 - u) ** 2)
            for i in range(int(ln * (1 - u * 0.6))):
                x, y = 88 + math.cos(math.radians(a0)) * (r - i) * 1.28, 68 + math.sin(math.radians(a0)) * (r - i)
                if 1 < x < 174 and 1 < y < 134:
                    img[int(y), int(x)] = CORE if u < 0.4 else GOLD if u < 0.75 else ORANGE
        out.append(img)
    return out


def roar_will() -> list:
    """His will: a crown of pixel fire that stands up round him from the floor while he roars, then is left behind and sinks (drawn behind him)."""
    out = []
    xs = np.arange(72)
    for f in range(40):
        img, t = np.zeros((84, 72, 4), np.uint8), f * STEP / 1000.0
        life = min(1.0, (f + 1) / 6.0) * min(1.0, (40 - f) / 14.0)
        q = np.clip(1 - (np.abs(xs - 36) / 30.0) ** 2, 0, 1)
        n = np.sin(xs * 0.72 + t * 23) + 0.8 * np.sin(xs * 1.31 - t * 31) + 0.6 * np.sin(xs * 0.33 + t * 13)
        h = np.maximum(0, (26 + 15 * n) * q ** 0.6 * life)
        yy, xx = np.mgrid[0:84, 0:72]
        up = 80 - yy
        k = up / np.maximum(1, h[xx])
        on = (up >= 0) & (k < 1) & (h[xx] > 1.5)
        img[on] = RUST
        img[on & (k < 0.82)] = ORANGE
        img[on & (k < 0.5)] = GOLD
        img[on & (k < 0.3) & (np.abs(xx - 36) > 12) & ((xx + yy) % 2 == 0)] = CORE
        for i in range(9):                                     # sparks torn off the tips
            s = (t * 2.3 + i * 0.137) % 1.0
            x, y = 36 + 26 * math.sin(i * 2.4) + 3 * math.sin(t * 9 + i), 58 - 52 * s
            if life > 0.35 and 1 < y < 82:
                img[int(y), int(x)] = GOLD if s < 0.5 else ORANGE
        out.append(img)
    return out


def roar_ground() -> list:
    """The stomp and the roar: grit driven out along the floor to both sides in a low wall that rolls, thins and settles."""
    rnd = random.Random(61)
    puffs = [(rnd.uniform(0, 0.16), sg * rnd.uniform(6, 16), sg * rnd.uniform(120, 330), rnd.uniform(-20, -3), rnd.uniform(1.8, 4.2), rnd.uniform(0.3, 0.6)) for sg in (-1, 1) for _ in range(30)]
    chips = [(rnd.choice((-1, 1)) * rnd.uniform(60, 190), rnd.uniform(-110, -40)) for _ in range(16)]
    out = []
    for f in range(44):
        img, t = np.zeros((40, 184, 4), np.uint8), (f + 1) * STEP / 1000.0
        _dust(img, puffs, t, 92, 32)
        for vx, vy in chips:
            x, y = 92 + vx * t * 0.7, 32 + vy * t + 330 * t * t
            if 1 < y <= 33 and 1 < x < 182:
                img[int(y), int(x)] = ROCK[2]
        out.append(img)
    return out


def war_chop() -> list:
    """The burning sword comes down: a heavy crescent of fire, white at its heart, embers shaken off it."""
    head = [-116, -78, -24, 20, 36, 40, 41, 42, 42, 42, 42, 42, 42]
    tail = [-138, -136, -130, -122, -106, -86, -64, -42, -22, -5, 9, 20, 29]
    thick = [6, 11, 15, 17, 16.5, 15, 13, 11, 9, 7, 5, 3.6, 2.4]
    rnd = random.Random(70)
    em = [(rnd.uniform(-110, 35), rnd.uniform(34, 48), rnd.uniform(-20, 45), rnd.uniform(-50, 10), rnd.uniform(0.02, 0.07), rnd.uniform(0.18, 0.36)) for _ in range(30)]
    out = []
    for f in range(26):
        img, t = np.zeros((148, 148, 4), np.uint8), (f + 1) * STEP / 1000.0
        if f < len(head):
            a = arc(148, 47.0, tail[f], head[f], thick[f], True)
            img[:] = a
            for c0, c1 in ((MID, GOLD), (EDGE, ORANGE), (OUT, RUST)):
                img[(a == np.array(c0, np.uint8)).all(-1)] = c1
        for a0, r, vx, vy, late, life in em:
            u = (t - late) / life
            if 0 < u < 1:
                s = t - late
                x, y = 73.5 + math.cos(math.radians(a0)) * r + vx * s, 73.5 + math.sin(math.radians(a0)) * r + vy * s + 90 * s * s
                img[int(y), int(x)] = GOLD if u < 0.4 else ORANGE if u < 0.75 else RUST
        out.append(img)
    return out


def maul_swing() -> list:
    """The shield swung round like a maul: a broad iron smear from behind his hip up through the enemy, gold on its outer edge."""
    head = [72, 46, 10, -14, -28, -38, -44, -48, -50, -51, -52, -52]
    tail = [96, 95, 92, 86, 74, 58, 42, 24, 4, -14, -29, -40]
    thick = [6, 12, 16, 17, 16, 14, 12, 9.5, 7.5, 5.6, 4, 2.6]
    out = []
    for i, (h, t, w) in enumerate(zip(head, tail, thick)):
        a = arc(140, 47.0, -t, -h, w, i < 8)[::-1].copy()
        a[(a == np.array(CORE, np.uint8)).all(-1)] = CORE if i < 5 else MID
        out.append(a)
    return out


def collapse_chop() -> list:
    """All his weight behind the sword: the tallest crescent he has, a second thin edge torn off its back."""
    head = [-118, -84, -30, 24, 42, 46, 47, 48, 48, 48, 48, 48, 48, 48]
    tail = [-142, -141, -137, -130, -116, -98, -78, -57, -37, -18, 0, 14, 26, 35]
    thick = [6, 12, 17, 20, 19.5, 18, 16, 13.5, 11, 8.6, 6.4, 4.6, 3.2, 2]
    out = []
    for i, (h, t, w) in enumerate(zip(head, tail, thick)):
        img = arc(172, 56.0, t, h, w, i < 10)
        if 2 <= i <= 9:
            e = arc(172, 66.0, t + 14, h - 10 - i * 2, 4.4 * (1 - i / 12.0), False)
            on = (e[..., 3] > 0) & (img[..., 3] == 0)
            img[on] = e[on]
        out.append(img)
    return out


def collapse_sink() -> list:
    """The floor gives way under the enemy: a pit opens, the slabs round it tip up and outward, dust is squeezed out to both sides and falls back in."""
    rnd = random.Random(83)
    slabs = [(x, h, w, ln) for x, h, w, ln in ((-47, 11, 6, -0.9), (-36, 17, 7, -0.75), (-24, 12, 6, -0.6), (25, 13, 6, 0.6), (37, 18, 7, 0.75), (48, 11, 6, 0.9))]
    puffs = [(rnd.uniform(0, 0.1), sg * rnd.uniform(24, 46), sg * rnd.uniform(60, 260), rnd.uniform(-40, -4), rnd.uniform(2.4, 5.4), rnd.uniform(0.4, 0.8)) for sg in (-1, 1) for _ in range(26)]
    rocks = [(rnd.uniform(-34, 34), rnd.uniform(-70, 70), rnd.uniform(-190, -90), rnd.choice((2, 2, 3, 4))) for _ in range(18)]
    out = []
    for f in range(66):
        img, t = np.zeros((100, 188, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:100, 0:188]
        go = 1 - (1 - min(1, t / 0.08)) ** 2
        close = max(0.0, min(1.0, (t - 0.5) / 0.45))
        k = np.hypot((xx - 94) / (42.0 * go + 0.5), (yy - 82) / (7.5 * go + 0.3)) + 0.05 * np.sin(xx * 1.3)
        open_ = (((xx * 7 + yy * 13) % 11) >= close * 12)
        img[(k < 1) & open_] = ROCK[0]
        img[(k < 0.86) & open_] = (22, 20, 26, 255)
        img[(k > 0.86) & (k < 1) & (yy > 82) & open_] = ROCK[3]
        if t < 0.2:
            img[(k < 0.8) & (k > 0.62) & (yy < 82)] = GOLD if t < 0.09 else ORANGE
        down = max(0.0, min(1.0, (t - 0.42) / 0.22))
        for x, h, w, ln in slabs:
            up = max(0.0, 1 - (1 - min(1, max(0, t - 0.015) / 0.06)) ** 2) * (1 + 0.18 * math.exp(-t * 14))
            _spike(img, 94 + x, 84, h * up * (1 - down ** 2), w, ln)
        _dust(img, puffs, t, 94, 85)
        for x0, vx, vy, r in rocks:
            y = 82 + vy * t + 280 * t * t
            if 4 < y < 84:
                x = int(94 + x0 + vx * t)
                img[int(y):int(y) + r, x:x + r] = ROCK[1]
                img[int(y), x:x + r] = ROCK[3]
        out.append(img)
    return out


def bleed_burst() -> list:
    """An open wound bursts: a red star torn out of the enemy, then the spray that rains on the stones."""
    d = _drops(random.Random(23), 46, (190, 350), (60, 210), 38.0, 0.05)
    rnd = random.Random(9)
    sp = [(math.radians(a + rnd.uniform(-10, 10)), rnd.uniform(16, 32), rnd.uniform(2.6, 4.4)) for a in range(-180, 180, 28)]
    out = []
    for f in range(54):
        img, t = np.zeros((128, 176, 4), np.uint8), (f + 0.7) * STEP / 1000.0
        yy, xx = np.mgrid[0:128, 0:176]
        yy, xx = yy - 76.0, xx - 88.0
        u = (f + 1) / 14.0
        if u <= 1:
            tip, root = 1 - (1 - min(1, u / 0.4)) ** 2, max(0.0, (u - 0.25) / 0.75)
            for a, ln, w in sp:
                along, off = xx * math.cos(a) + yy * math.sin(a), np.abs(-xx * math.sin(a) + yy * math.cos(a))
                k = along / ln
                on = (k >= root * 0.96) & (k <= tip) & (off <= w * (1 - k) * (1 - 0.5 * root) + 0.4)
                img[on] = BLOOD[2]
                img[on & (off <= w * (1 - k) * 0.7)] = BLOOD[1]
                if u < 0.6:
                    img[on & (off <= w * (1 - k) * 0.3)] = BLOOD[0]
        _spray(img, t, d, 88, 76)
        out.append(img)
    return out


def edge_rise() -> list:
    """The shield's edge ripped up under the enemy: a steep heavy crescent from the floor to over its head, chips of iron carried up with it."""
    head = [70, 34, -12, -46, -62, -70, -75, -78, -80, -81, -82, -82, -82]
    tail = [92, 91, 87, 78, 62, 44, 25, 6, -12, -29, -44, -57, -68]
    thick = [5, 10, 14, 15, 14, 12.4, 10.8, 9, 7.2, 5.6, 4.2, 3, 2]
    rnd = random.Random(29)
    ch = [(rnd.uniform(-20, 26), rnd.uniform(-10, 40), rnd.uniform(-215, -110), rnd.uniform(-50, 60), rnd.choice((1, 2, 2, 3)), rnd.uniform(0.02, 0.07)) for _ in range(20)]
    out = []
    for f in range(32):
        img, t = np.zeros((148, 148, 4), np.uint8), (f + 1) * STEP / 1000.0
        if f < len(head):
            img[:] = arc(148, 50.0, -tail[f], -head[f], thick[f], f < 9)[::-1]
        for x0, y0, vy, vx, r, late in ch:
            s = t - late
            if s > 0 and s < 0.46:
                x, y = int(100 + x0 + vx * s), int(74 + y0 + vy * s + 260 * s * s)
                if 2 < x < 142 and 2 < y < 142:
                    img[y:y + r, x:x + r] = (128, 122, 134, 255) if r > 1 else GOLD
                    img[y, x:x + r] = GOLD if s < 0.1 else ORANGE if s < 0.2 else (188, 186, 192, 255)
        out.append(img)
    return out


def pin_drop() -> list:
    """The sword driven down: a long blade of light that falls along it into the floor, wide above, a needle at the point, then torn upward."""
    out = []
    ax, ay = math.cos(math.radians(62)), math.sin(math.radians(62))
    for f in range(16):
        img, u = np.zeros((148, 104, 4), np.uint8), (f + 1) / 16.0
        yy, xx = np.mgrid[0:148, 0:104]
        k = -((xx - 84) * ax + (yy - 138) * ay) / 124.0          # 0 at the point, 1 at the top
        off = np.abs(-(xx - 84) * ay + (yy - 138) * ax)
        bot, top = max(0.0, 1 - u / 0.2), min(1.02, 1.02 - max(0.0, u - 0.22) * 1.25)
        w = (0.4 + 8.5 * np.sin(np.pi * np.clip(k, 0, 1) ** 0.62) ** 1.3) * (1 - max(0.0, u - 0.25)) ** 1.8
        on = (k >= bot) & (k <= top) & (off <= w) & (yy > 1) & (xx > 1) & (yy < 146)
        img[on] = ORANGE if u < 0.6 else RUST
        img[on & (off <= w * 0.82)] = GOLD if u < 0.75 else ORANGE
        img[on & (off <= w * 0.55)] = CORE if u < 0.8 else GOLD
        out.append(img)
    return out


def pin_cracks() -> list:
    """The stones pinned through: a star of cracks shoots out along the floor full of light, beats twice, cools; splinters of iron and grit go up."""
    rnd = random.Random(57)
    cracks = []
    for a0, n in ((-172, 9), (-150, 6), (-120, 4), (-55, 4), (-28, 6), (-8, 9), (9, 8), (32, 6), (68, 4), (112, 4), (148, 6), (171, 8)):
        x, y, pts = 0.0, 0.0, [(0.0, 0.0)]
        for _ in range(n):
            st, b = rnd.uniform(6, 10), math.radians(a0 + rnd.uniform(-34, 34))
            x, y = x + math.cos(b) * st, y + math.sin(b) * st * 0.26
            pts.append((x, y))
        cracks.append(pts)
    sh = [(math.radians(rnd.uniform(-165, -15)), rnd.uniform(90, 230), rnd.uniform(1.5, 3.6), rnd.uniform(-700, 700), rnd.uniform(0, 360)) for _ in range(18)]
    puffs = [(rnd.uniform(0, 0.08), rnd.uniform(-20, 20), 0, rnd.uniform(-44, -8), rnd.uniform(2, 4.6), rnd.uniform(0.35, 0.7)) for _ in range(28)]
    puffs = [(d, x, x * rnd.uniform(3, 8), vy, r, lf) for d, x, _, vy, r, lf in puffs]
    out = []
    for f in range(60):
        img, t = np.zeros((104, 192, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:104, 0:192]
        go = 1 - (1 - min(1, t / 0.09)) ** 2
        heat = max(0.0, 1 - t / 0.62) * (0.75 + 0.25 * math.cos(t * 26))
        for ci, pts in enumerate(cracks):
            m = (len(pts) - 1) * go
            for i in range(len(pts) - 1):
                for j in range(11):
                    k = i + j / 11.0
                    if k > m or (t > 0.62 and (k * 41 + ci * 7) % 9 < (t - 0.62) * 26):
                        continue
                    x = int(round(96 + pts[i][0] + (pts[i + 1][0] - pts[i][0]) * j / 11.0))
                    y = int(round(84 + pts[i][1] + (pts[i + 1][1] - pts[i][1]) * j / 11.0))
                    q = heat * 1.15 - k / 11.0
                    col = CORE if q > 0.62 else GOLD if q > 0.4 else ORANGE if q > 0.18 else RUST if q > 0.04 else ROCK[0]
                    img[y + 1, x] = ROCK[0]
                    img[y, x] = col
                    if k < 2.2:
                        img[y - 1, x] = col
        _dust(img, puffs, t, 96, 86)
        for a, v, r, w, a0 in sh:
            x, y = 96 + math.cos(a) * v * t, 82 + math.sin(a) * v * t + 330 * t * t
            if y > 84 or not 6 < x < 186 or y < 6:
                continue
            c, s = math.cos(math.radians(a0 + w * t)), math.sin(math.radians(a0 + w * t))
            uu, kk = (xx - x) * c + (yy - y) * s, -(xx - x) * s + (yy - y) * c
            on = np.abs(uu) / (r * 1.5) + np.abs(kk) / (r * 0.7) <= 1
            img[on] = (128, 122, 134, 255)
            img[on & (kk < 0)] = GOLD if t < 0.12 else (200, 198, 204, 255)
        out.append(img)
    return out


def shield_shards() -> list:
    """Skill 11 while he has a Shield: it breaks off his raised shield in kites of light that hang over the enemy, then all drive down into it as the sword
    does. The pivot is the enemy's feet; 18 frames of bursting and hanging, the fall, a splash of splinters."""
    rnd = random.Random(91)
    kites = [(rnd.uniform(-46, 40), rnd.uniform(-112, -76), rnd.uniform(-14, 14), rnd.uniform(-34, -6), rnd.uniform(2.6, 5.0), rnd.uniform(0, 0.05)) for _ in range(15)]
    sp = [(math.radians(rnd.uniform(-170, -10)), rnd.uniform(50, 150)) for _ in range(26)]
    out = []
    for f in range(40):
        img, t = np.zeros((132, 128, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:132, 0:128]
        for x1, y1, x2, y2, r, late in kites:
            a = 1 - (1 - min(1, t / 0.16)) ** 3
            x, y = -18 + (x1 + 18) * a, -62 + (y1 + 62) * a + 1.4 * math.sin(t * 18 + x1)
            dx, dy = x2 - x1, y2 - y1
            fall = (t - 0.22 - late) / 0.075
            if fall >= 1:
                continue
            if fall > 0:
                x, y = x1 + dx * fall ** 1.6, y1 + dy * fall ** 1.6
            tip = 0 if t < 0.02 else min(1.0, t / 0.18)
            ang = math.atan2(dy, dx) * tip + (1 - tip) * (x1 * 0.3)
            c, s = math.cos(ang), math.sin(ang)
            uu, kk = (xx - 64 - x) * c + (yy - 122 - y) * s, -(xx - 64 - x) * s + (yy - 122 - y) * c
            ln = r * (1.6 if fall <= 0 else 3.2)
            q = np.abs(uu) / np.where(uu > 0, ln, ln * 0.6) + np.abs(kk) / (r * (0.72 if fall <= 0 else 0.5))
            img[(q <= 1.18)] = ORANGE
            img[(q <= 0.95)] = GOLD
            img[(q <= 0.6)] = CORE
        u = (t - 0.27) / 0.3
        if u > 0:
            for a, v in sp:
                s = t - 0.27
                x, y = 64 + math.cos(a) * v * s, 104 + math.sin(a) * v * s + 240 * s * s
                if u < 0.95 and 2 < y < 126 and 2 < x < 125:
                    img[int(y):int(y) + (2 if u < 0.45 else 1), int(x):int(x) + (2 if u < 0.45 else 1)] = CORE if u < 0.25 else GOLD if u < 0.6 else ORANGE
        out.append(img)
    return out


def heaven_rise() -> list:
    """The great rising cut: Twin Collapse's tall double crescent turned over, from the stones to over the enemy's head."""
    return [a[::-1].copy() for a in collapse_chop()]


def sky_rift() -> list:
    """The clouds torn open over the enemy: a ragged eye of light that widens, shafts that lean out of it, sparks sucked up into it; it closes as the
    pillar has gone through. The pivot is the eye's middle."""
    rnd = random.Random(101)
    rays = [(rnd.uniform(-46, 46), rnd.uniform(26, 58), rnd.uniform(-0.35, 0.35), rnd.uniform(0, 6)) for _ in range(9)]
    mote = [(rnd.uniform(-52, 52), rnd.uniform(40, 74), rnd.uniform(0, 0.4)) for _ in range(26)]
    out = []
    for f in range(44):
        img, t = np.zeros((104, 168, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:104, 0:168]
        yy, xx = yy - 22.0, xx - 84.0
        o = min(1.0, t / 0.3) ** 0.7 * (1 - max(0.0, (t - 0.52) / 0.22) ** 2)
        if o > 0.02:
            edge = 1 + 0.12 * np.sin(xx * 0.31 + t * 9) + 0.08 * np.sin(xx * 0.83 - t * 15)
            k = np.hypot(xx / (56 * o + 2), yy / (11 * o + 1)) / edge
            for x0, ln, lean, ph in rays:
                w = (3.2 + 1.4 * math.sin(t * 14 + ph)) * o
                q = yy / (ln * o + 1)
                on = (q > 0) & (q < 1) & (np.abs(xx - x0 * o - lean * yy) < w * (1 - q * 0.4)) & ((xx + yy) % 2 == 0) & (((xx + 2 * yy) % 4 == 0) | (q < 0.5))
                img[on] = GOLD
            img[k < 1.14] = RUST
            img[k < 1.0] = ORANGE
            img[k < 0.86] = GOLD
            img[k < 0.62] = CORE
        for x0, y0, late in mote:
            u = (t - late) / 0.3
            if 0 < u < 1 and t < 0.6:
                x, y = int(84 + x0 * (1 - u * 0.75)), int(22 + y0 * (1 - u) ** 1.2)
                img[y:y + 2, x] = CORE if u > 0.6 else GOLD
        out.append(img)
    return out


def _pillar(h: int) -> np.ndarray:
    """An iron pillar of h px, point down, 44 wide: fluted dark iron, bands with gold rivets, runes that glow, the point white hot."""
    img = np.zeros((h, 44, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:44]
    dx = xx - 21.5
    half = np.where(yy > h - 26, 14.5 * np.clip((h - 1 - yy) / 26.0, 0, 1) ** 0.75, 14.5)
    band = ((yy % 30) < 5) & (yy < h - 28)
    half = np.where(band, half + 2, half)
    on = np.abs(dx) <= half
    img[on] = (74, 70, 84, 255)
    img[on & (dx < -half * 0.45)] = (128, 124, 140, 255)
    img[on & (dx < -half * 0.45) & (xx % 4 == 1)] = (176, 174, 188, 255)
    img[on & (dx > half * 0.4)] = (50, 46, 60, 255)
    img[on & (np.abs(dx - 1) < 0.7)] = (50, 46, 60, 255)
    img[on & band] = (104, 98, 112, 255)
    img[on & band & ((yy % 30) == 0)] = (196, 192, 204, 255)
    img[on & band & ((yy % 30) == 2) & (xx % 6 == 1)] = GOLD
    glyph = ("0110", "1001", "1101", "1001", "0010", "0100", "1111", "0100", "1010", "0101")
    for y in range(8, h - 34):
        q = (y % 30) - 9
        if 0 <= q < 16:
            row = glyph[(q // 2 + (y // 30) * 3) % len(glyph)]
            for i in range(8):
                if row[i // 2] == "1":
                    img[y, 18 + i] = CORE if 2 <= i <= 5 else GOLD
    heat = (yy - (h - 40)) / 40.0
    img[on & (heat > 0.25) & ((xx + yy) % 2 == 0)] = ORANGE
    img[on & (heat > 0.5)] = ORANGE
    img[on & (heat > 0.68)] = GOLD
    img[on & (heat > 0.82)] = CORE
    e = on & ~(np.roll(on, 1, 1) & np.roll(on, -1, 1))
    img[e] = (30, 26, 36, 255)
    return img


def heaven_pillar() -> list:
    """The pillar comes down: five frames of falling with its light torn out behind it, 0.2 s standing in the stones and ringing, then it goes from the top
    down in gold crumbs that rise. The pivot is where it strikes; the first frame that stands is frame 5."""
    rnd = random.Random(113)
    H, W, F = 176, 92, 168
    col = _pillar(158)
    grain = np.random.default_rng(7).random((158, 44))
    crumbs = [(rnd.uniform(-15, 15), rnd.uniform(0, 1), rnd.uniform(-70, -24), rnd.uniform(-26, 26), rnd.uniform(0.14, 0.26)) for _ in range(90)]
    streak = [(rnd.uniform(-20, 20), rnd.uniform(24, 90)) for _ in range(16)]
    out = []
    for f in range(46):
        img = np.zeros((H, W, 4), np.uint8)
        drop = [150, 118, 82, 46, 14, -5, -2, -3][f] if f < 8 else -3          # px still to fall; below 0 it is in the floor
        t = (f - 5) * STEP / 1000.0
        shake = [0, 2, -2, 1, -1, 1][f - 5] if 5 <= f < 11 else 0
        gone = max(0.0, (t - 0.2) / 0.26)
        top = F - 158 - drop
        for y in range(158):
            yo = top + y
            if not F - 113 <= yo < min(F, H - 1) or gone >= 1:      # above that it is still behind the clouds (sky_rift)
                continue
            row = col[y].copy()
            keep = row[:, 3] > 0
            if gone > 0:
                keep &= grain[y] * 0.35 + max(0, y - 45) / 113.0 * 0.72 > gone * 1.1 - 0.02
            lit = f in (5, 6) or (gone > 0 and False)
            if lit:
                row[keep] = np.where((np.arange(44) % 44)[keep][:, None] > 0, np.array(CORE if f == 5 else GOLD, np.uint8), 0)
            elif gone > 0:
                edge = keep & (grain[y] * 0.35 + max(0, y - 45) / 113.0 * 0.72 < gone * 1.1 + 0.1)
                row[edge] = GOLD
            img[yo, 24 + shake:68 + shake][keep] = row[keep]
        if f < 6:                                                            # light torn out along its way
            for x0, ln in streak:
                x = int(46 + x0 * 1.1)
                for i in range(int(ln)):
                    y = F - drop - 30 - i
                    if F - 108 < y < F and not img[y, x, 3]:
                        img[y, x] = CORE if i < ln * 0.4 else GOLD if i < ln * 0.75 else ORANGE
        if 5 <= f < 24:                                                       # an aura that stands by it and lets go
            w = 1 - (f - 5) / 19.0
            for sg in (-1, 1):
                for y in range(F - 106, F - 2):
                    x = int(round(46 + sg * (18 + (1 - w) * 12 + 1.6 * math.sin(y * 0.22 + f * 0.8))))
                    if 1 < x < W - 2 and (y + f) % 7 < 7 * w:
                        img[y, x] = GOLD if w > 0.4 else ORANGE
        for x0, h0, vy, vx, life in crumbs:
            s = t - 0.2 - h0 * 0.23
            if 0 < s < life:
                x, y = int(46 + x0 + vx * s), int(58 + h0 * 104 + vy * s)
                if 2 < x < W - 3 and 2 < y < F:
                    img[y:y + (2 if s < life * 0.5 else 1), x:x + (2 if s < life * 0.5 else 1)] = CORE if s < life * 0.3 else GOLD if s < life * 0.7 else ORANGE
        out.append(img)
    return out


SEALS = {"armor": ((250, 154, 74, 255), (128, 62, 30, 255), ("0111110", "0100010", "0110110", "0101010", "0100110", "0011100", "0001000")),
         "bleed": ((236, 72, 80, 255), (110, 16, 26, 255), ("0001000", "0001000", "0011100", "0111110", "0111110", "0111110", "0011100")),
         "weak": ((196, 170, 240, 255), (78, 56, 118, 255), ("0011100", "0011100", "0011100", "1111111", "0111110", "0011100", "0001000")),
         "atk": ((255, 224, 130, 255), (140, 96, 24, 255), ("0001000", "0011100", "0011100", "0011100", "0011100", "0111110", "0001000"))}


def seal(kind: str, x1: float, y1: float) -> list:
    """One of Judgment's four seals: a diamond of that status's colour with its sign, drawn out of the enemy (Atk Up: out of him) to its place under the
    torn clouds, where it turns bright; as the pillar falls it dives into the blow. The pivot is the enemy's feet."""
    c, d, sign = SEALS[kind]
    x0, y0 = (-56, -56) if kind == "atk" else (0, -40)
    out, trail = [], []
    for f in range(26):
        img, t = np.zeros((172, 172, 4), np.uint8), (f + 1) * STEP / 1000.0
        yy, xx = np.mgrid[0:172, 0:172]
        a = 1 - (1 - min(1.0, t / 0.16)) ** 3
        x, y = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a + math.sin(t * 16 + x1) * (1 if t > 0.16 else 0)
        go = max(0.0, (t - 0.31) / 0.1)
        if go > 0:
            x, y = x1 * (1 - min(1, go) ** 1.7), y1 + (-24 - y1) * min(1, go) ** 1.7
        trail.append((x, y))
        for i, (px, py) in enumerate(trail[-7:-1]):
            r = 1.0 + i * 0.7
            img[(np.abs(xx - 86 - px) + np.abs(yy - 162 - py) <= r) & ((xx + yy) % 2 == 0)] = c
        px, py = int(round(86 + x)), int(round(162 + y))
        q = np.abs(xx - px) + np.abs(yy - py)
        r = min(10, 3 + f * 1.4)
        if go < 0.75:
            img[q <= r + 1] = d
            img[q <= r] = c
            img[q <= r - 1.5] = d if not 0.13 < t < 0.2 else CORE
            if r >= 9:
                for j, row in enumerate(sign):
                    for i, v in enumerate(row):
                        if v == "1":
                            img[py - 3 + j, px - 3 + i] = CORE if j < 3 else c
        elif go < 1:
            img[q <= 5] = c
            img[q <= 3] = CORE
        if not img[..., 3].any():
            break
        out.append(img)
    return out


def verdict_sweep() -> list:
    """The ultimate's level sweep: Iron Cut's streak, wider, heavier, burning gold on its near edge."""
    head = [150, 100, 34, 4, -12, -19, -24, -28, -31, -34, -37, -40, -42]
    tail = [178, 178, 177, 174, 165, 150, 132, 112, 92, 72, 53, 35, 18]
    thick = [0.4, 0.6, 0.74, 0.78, 0.74, 0.64, 0.53, 0.43, 0.34, 0.26, 0.19, 0.14, 0.1]
    out = []
    for h, t, w in zip(head, tail, thick):
        a = level(t, h, w, True, (212, 64, 106.0, 26.0, 78.0, 16.0))
        rim = (a == np.array(RIM, np.uint8)).all(-1)
        a[np.roll(rim, 1, 0) & (a[..., 3] == 0)] = ORANGE
        out.append(a)
    return out


def _eclipse(f: int, cover: float, grow: float, period: int = 30) -> np.ndarray:
    """One frame of the sun behind the black disc: cover 0..1 how far the disc has come in, grow 0..1 how far the corona stands out."""
    img = np.zeros((128, 128, 4), np.uint8)
    yy, xx = np.mgrid[0:128, 0:128] - 63.5
    d, a, w = np.hypot(xx, yy), np.arctan2(yy, xx), math.tau * f / period
    ray = 6 + 4.2 * np.sin(a * 5 + w) + 3.2 * np.sin(a * 11 - w * 2) + 2.6 * np.sin(a * 17 + w * 3) + 5 * np.maximum(0, np.cos(a * 4)) ** 14 * (1.4 + math.sin(w))
    r = 25 + np.maximum(0.8, ray * grow)
    img[d < r] = RUST
    img[d < 25 + np.maximum(0.8, ray * grow) * 0.72] = ORANGE
    img[d < 25 + np.maximum(0.8, ray * grow) * 0.42] = GOLD
    img[d < 26.4] = CORE
    if cover < 1:
        img[(d < 25)] = GOLD
        img[(d < 22)] = CORE
    img[(np.hypot(xx + 52 * (1 - cover), yy + 8 * (1 - cover)) < 25) & (d < 26.4)] = (10, 8, 16, 255)
    return img


def verdict_dawn() -> list:
    """The eclipse comes: a pale sun opens over the field and the black disc slides across it; as they close the corona leaps out."""
    out = []
    for f in range(30):
        u = (f + 1) / 30.0
        img = _eclipse(f, 1 - (1 - min(1, u / 0.8)) ** 1.6, max(0.05, min(1.25, (u - 0.6) / 0.28) if u < 0.94 else 1.0))
        k = min(1.0, u / 0.22)
        if k < 1:
            yy, xx = np.mgrid[0:128, 0:128] - 63.5
            img[np.hypot(xx, yy) > 30 * k] = 0
        out.append(img)
    return out


def verdict_eclipse() -> list:
    """The eclipse stands: its corona turning and licking (a loop of 30)."""
    return [_eclipse(f, 1.0, 1.0) for f in range(30)]


def verdict_dusk() -> list:
    """The great sword has left it: the corona flares, the disc splits down the middle and the halves slide apart and burn away."""
    out = []
    for f in range(22):
        u = (f + 1) / 22.0
        a = _eclipse(f, 1.0, 1.7 * (1 - u) + 0.05)
        img = np.zeros_like(a)
        gap = int(round(1 + 15 * u ** 1.4))
        img[:, 64 - 45 - gap:64 - gap] = a[:, 19:64]
        img[:, 64 + gap:64 + 45 + gap] = a[:, 64:109]
        yy, xx = np.mgrid[0:128, 0:128]
        grain = ((xx * 7 + yy * 13) % 17) / 17.0
        img[grain < (u - 0.35) * 1.6] = 0
        if u < 0.4:
            img[20:108, 63:65] = CORE
        out.append(img)
    return out


def _fort(pic: np.ndarray, places: list, size: tuple, foot: tuple, seed: int) -> list:
    """Stonework that heaves up out of the floor course by course, stands with a glow in its joints, and at 0.6 s is blown apart stone by stone.
    pic is one length of it, places the middles of the lengths."""
    rnd, (H, W), (fx, fy) = random.Random(seed), size, foot
    h, w = pic.shape[:2]
    out, stones = [], []
    for px in places:
        for ty in range(0, h, 6):
            for tx in range(0, w, 7):
                t = pic[ty:ty + 6, tx:tx + 7]
                if t[..., 3].any():
                    x, y = px - w / 2 + tx, -h + ty
                    stones.append((t, x, y, x * rnd.uniform(1.6, 4.2) + rnd.uniform(-40, 40), rnd.uniform(-190, -40) + y * 0.9, rnd.uniform(0.26, 0.56), rnd.uniform(0, 0.03)))
    puffs = [(rnd.uniform(0, 0.16), rnd.choice(places) + rnd.uniform(-w / 2, w / 2), 0, rnd.uniform(-26, -4), rnd.uniform(2, 4.6), rnd.uniform(0.3, 0.6)) for _ in range(34)]
    puffs = [(d, x, x * rnd.uniform(0.2, 1.2), vy, r, lf) for d, x, _, vy, r, lf in puffs]
    for f in range(72):
        img, t = np.zeros((H, W, 4), np.uint8), (f + 1) * STEP / 1000.0
        if t < 0.6:
            for px in places:
                for cx in range(w):
                    late = abs(px - w / 2 + cx) * 0.0016 + (cx // 7 % 2) * 0.02
                    u = max(0.0, min(1.0, (t - late) / 0.15))
                    up = int(round(h * (1 - (1 - u) ** 2.4)))
                    x = int(fx + px - w // 2 + cx)
                    if up and 0 < x < W - 1:
                        col = pic[:up, cx].copy()
                        lit = (np.arange(fy - up, fy) - (fy - h * (t - 0.16) / 0.2))
                        glow = (np.abs(lit + 3.0 * math.sin(cx * 0.55)) < 5) & (col == np.array(ROCK[3], np.uint8)).all(-1)      # light climbs the stones' edges
                        col[glow] = GOLD
                        joint = (col == np.array(ROCK[0], np.uint8)).all(-1)
                        if t > 0.48:                                # the joints heat up before it goes
                            col[joint & ((np.arange(up) * 5 + cx * 3) % 7 < (t - 0.48) * 60)] = ORANGE if t < 0.55 else GOLD
                        on = col[:, 3] > 0
                        img[fy - up:fy, x][on] = col[on]
        else:
            for tile, x, y, vx, vy, life, late in stones:
                s = max(0.0, t - 0.6 - late)
                if s > life:
                    continue
                g = min(0.0, y + vy * s + 330 * s * s)
                xi, yi = int(round(fx + x + vx * s)), int(round(fy + g))
                n = 6 if s < life * 0.55 else 4 if s < life * 0.8 else 2
                for j in range(n):
                    for i in range(min(n + 1, tile.shape[1])):
                        if j < tile.shape[0] and tile[j, i, 3] and 0 < xi + i < W - 1 and 0 < yi + j < fy:
                            img[yi + j, xi + i] = CORE if s < 0.025 else GOLD if s < 0.07 and (i + j) % 2 else tile[j, i]
        _dust(img, puffs, t if t < 0.6 else t - 0.6 + 0.02, fx, fy)
        out.append(img)
    return out


def verdict_wall() -> list:
    """The bastion behind the enemy: three lengths of battlement, taller than it is."""
    a = _wall()
    return _fort(np.concatenate([a, a[18:42]]), [-38, 0, 38], (120, 260), (130, 112), 71)


def verdict_towers() -> list:
    """Its two front towers, either side of the enemy: nowhere to go."""
    return _fort(_wall()[2:46, 11:27], [-46, 46], (100, 260), (130, 92), 72)


def _great_sword() -> np.ndarray:
    """The sword of the verdict, 45 x 116, point down, in his own sword's steel and bronze."""
    img = np.zeros((116, 45, 4), np.uint8)
    yy, xx = np.mgrid[0:116, 0:45]
    dx = xx - 22
    half = np.where(yy > 100, 8.0 * np.clip((115 - yy) / 15.0, 0, 1), 8.0 - (yy - 36) * 0.012)
    b = (yy >= 34) & (np.abs(dx) <= half)
    img[b] = (150, 158, 168, 255)
    img[b & (dx < 0)] = (206, 214, 220, 255)
    img[b & (np.abs(dx) >= half - 1.6)] = (244, 246, 248, 255)
    img[b & (dx > 0) & (np.abs(dx) >= half - 1.6)] = (108, 114, 128, 255)
    img[b & (np.abs(dx) <= 1) & (yy < 96)] = (92, 98, 112, 255)
    rune = b & (np.abs(dx) <= 1) & (yy < 92) & (yy % 9 < 6)
    img[rune] = GOLD
    img[rune & (dx == 0)] = CORE
    bronze, dark, lit = (156, 96, 58, 255), (88, 50, 34, 255), (222, 158, 98, 255)
    g = (np.abs(yy - 31 - np.abs(dx) * 0.16) <= 3.4) & (np.abs(dx) <= 21)
    img[g] = bronze
    img[g & (yy - 31 - np.abs(dx) * 0.16 < -1.8)] = lit
    img[g & (yy - 31 - np.abs(dx) * 0.16 > 2)] = dark
    img[(np.abs(dx) + np.abs(yy - 31) <= 5)] = GOLD
    img[(np.abs(dx) + np.abs(yy - 31) <= 3)] = CORE
    gr = (yy >= 9) & (yy < 27) & (np.abs(dx) <= 3)
    img[gr] = dark
    img[gr & ((yy + dx) % 4 < 2)] = bronze
    po = np.hypot(dx, yy - 5) <= 5
    img[po] = bronze
    img[po & (np.hypot(dx + 1, yy - 4) <= 2.6)] = lit
    on = img[..., 3] > 0
    e = on & ~(np.roll(on, 1, 1) & np.roll(on, -1, 1) & np.roll(on, 1, 0) & np.roll(on, -1, 0))
    img[e & (yy < 36)] = (40, 26, 26, 255)
    return img


def verdict_sword() -> list:
    """The great sword falls out of the eclipse (5 frames), stands in the stones through the enemy and rings, light running down its runes, then goes from
    the pommel down in gold. The pivot is where it strikes."""
    rnd, sw = random.Random(131), _great_sword()
    grain = np.random.default_rng(11).random((116, 45))
    streak = [(rnd.uniform(-20, 20), rnd.uniform(16, 70)) for _ in range(20)]
    crumbs = [(rnd.uniform(-9, 9), rnd.uniform(0, 1), rnd.uniform(-90, -30), rnd.uniform(-22, 22), rnd.uniform(0.14, 0.28)) for _ in range(80)]
    H, W, F = 128, 84, 120
    out = []
    for f in range(46):
        img = np.zeros((H, W, 4), np.uint8)
        drop = [90, 70, 46, 20, 2, -9, -7, -8][f] if f < 8 else -8
        t = (f - 4) * STEP / 1000.0
        shake = [0, 2, -2, 2, -1, 1, 0, 1][f - 4] if 4 <= f < 12 else 0
        gone = max(0.0, (t - 0.32) / 0.28)
        for y in range(116):
            yo = F - 116 - drop + y
            if not (F - 92 if f < 4 else 1) <= yo < F or gone >= 1:
                continue
            row = sw[y].copy()
            keep = row[:, 3] > 0
            if gone > 0:
                v = grain[y] * 0.3 + y / 116.0 * 0.78
                keep &= v > gone * 1.12 - 0.02
                row[keep & (v < gone * 1.12 + 0.1)] = GOLD
            elif f in (4, 5):
                row[keep] = CORE if f == 4 else GOLD
            elif t < 0.3 and abs(y - 36 - t * 260) < 5:
                row[keep] = np.where((np.abs(np.arange(45) - 22) < 7)[keep][:, None], np.array(CORE, np.uint8), row[keep])
            img[yo, 19 + shake:64 + shake][keep] = row[keep]
        if f < 5:
            for x0, ln in streak:
                x = int(42 + x0)
                for i in range(int(ln)):
                    y = F - drop - 84 + 40 - i if abs(x0) < 9 else F - drop - 80 - i + 30
                    if F - 92 < y < F and not img[y, x, 3]:
                        img[y, x] = CORE if i < ln * 0.4 else GOLD if i < ln * 0.75 else ORANGE
        for x0, h0, vy, vx, life in crumbs:
            s = t - 0.32 - h0 * 0.24
            if 0 < s < life:
                x, y = int(42 + x0 + vx * s), int(6 + h0 * 110 + vy * s)
                if 2 < x < W - 3 and 2 < y < F:
                    n = 2 if s < life * 0.5 else 1
                    img[y:y + n, x:x + n] = CORE if s < life * 0.3 else GOLD if s < life * 0.7 else ORANGE
        out.append(img)
    return out


HOW = {"verdict_sweep": (verdict_sweep, [106.0, 26.0]), "verdict_dawn": (verdict_dawn, [64.0, 64.0]), "verdict_eclipse": (verdict_eclipse, [64.0, 64.0]), "verdict_dusk": (verdict_dusk, [64.0, 64.0]),
       "verdict_wall": (verdict_wall, [130.0, 112.0]), "verdict_towers": (verdict_towers, [130.0, 92.0]), "verdict_sword": (verdict_sword, [42.0, 120.0]), "heaven_rise": (heaven_rise, None), "sky_rift": (sky_rift, [84.0, 22.0]), "heaven_pillar": (heaven_pillar, [46.0, 168.0]),
       "seal_armor": (lambda: seal("armor", -36, -82), [86.0, 162.0]), "seal_bleed": (lambda: seal("bleed", -12, -90), [86.0, 162.0]),
       "seal_weak": (lambda: seal("weak", 12, -90), [86.0, 162.0]), "seal_atk": (lambda: seal("atk", 36, -82), [86.0, 162.0]), "edge_rise": (edge_rise, None), "pin_drop": (pin_drop, [84.0, 138.0]), "pin_cracks": (pin_cracks, [96.0, 84.0]), "shield_shards": (shield_shards, [64.0, 122.0]), "maul_swing": (maul_swing, None), "collapse_chop": (collapse_chop, None), "collapse_sink": (collapse_sink, [94.0, 84.0]), "bleed_burst": (bleed_burst, [88.0, 76.0]), "blade_burn": (blade_burn, [8.0, 8.0]), "blade_run": (blade_run, [8.0, 8.0]), "roar_wave": (roar_wave, [88.0, 68.0]), "roar_will": (roar_will, [36.0, 80.0]), "roar_ground": (roar_ground, [92.0, 32.0]), "war_chop": (war_chop, None), "iron_cut": (iron_cut, None), "iron_clang": (iron_clang, [60.0, 66.0]), "steel_glint": (steel_glint, [8.0, 12.0]), "counter_wave": (counter_wave, [44.0, 36.0]), "bulwark_wall": (bulwark_wall, [78.0, 90.0]), "shield_run_front": (lambda: _rim_run("shield_front.png", 42), [2.0, 2.0]), "shield_run_back": (lambda: _rim_run("shield_back.png", 42), [2.0, 2.0]), "quake_ridge": (quake_ridge, [10.0, 62.0]), "quake_chop": (quake_chop, None), "quake_break": (quake_break, [84.0, 88.0]), "hilt_jab": (hilt_jab, None), "combo_thrust": (combo_thrust, [86.0, 36.0]), "ram_wind": (ram_wind, [69.5, 42.0]), "ram_crash": (ram_crash, [20.0, 52.0]), "slide_dust": (slide_dust, [25.0, 36.0]), "ap_mote": (ap_mote, None), "slam_wave": (slam_wave, [14.0, 44.0]), "slam_chop": (slam_chop, None), "slam_burst": (slam_burst, None), "ground_break": (ground_break, [88.0, 54.0]), "pierce_thrust": (pierce_thrust, [80.0, 20.0]), "pierce_bleed": (pierce_bleed, [62.0, 26.0]), "pierce_rip": (pierce_rip, [92.0, 70.0]), "rend_plough": (rend_plough, [83.5, 41.0]), "rend_cut": (rend_cut, None), "rend_plates": (rend_plates, [40.0, 60.0]), "icon_armor60": (icon_armor60, None), "knee_dust": (knee_dust, [56.0, 43.0]), "counter_cut": (counter_cut, None), "drag_dust": (drag_dust, [50.0, 28.0]), "basic_sweep": (basic_sweep, [88.0, 20.0]), "step_dust": (step_dust, [44.0, 28.0]), "basic_sparks": (basic_sparks, [40.0, 44.0])}


def write(root: Path, name: str, frames: list, pivot) -> None:
    """Trimmed frames side by side in rows of at most 1024 px; FxFlip puts the empty border back (spriteSourceSize)."""
    h, w = frames[0].shape[:2]
    fr, cells, x, y, row = [], [], 0, 0, 0
    for im in frames:
        ys, xs = np.nonzero(im[..., 3])
        b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, 1, 1)
        cw, ch = int(b[2] - b[0]), int(b[3] - b[1])
        for e in (b[0] == 0 and cw > 1, b[1] == 0 and ch > 1, b[2] == w, b[3] == h):
            assert not e, name + ": touches the frame's edge"
        if x + cw > 1024:
            x, y, row = 0, y + row + 1, 0
        cells.append((x, y, im[b[1]:b[3], b[0]:b[2]]))
        fr.append({"frame": {"x": x, "y": y, "w": cw, "h": ch}, "spriteSourceSize": {"x": int(b[0]), "y": int(b[1]), "w": cw, "h": ch},
                   "sourceSize": {"w": w, "h": h}, "duration": round(STEP, 3)})
        x, row = x + cw + 1, max(row, ch)
    sheet = np.zeros((y + row, max(c[0] + c[2].shape[1] for c in cells), 4), np.uint8)
    for cx, cy, c in cells:
        sheet[cy:cy + c.shape[0], cx:cx + c.shape[1]] = c
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet, "RGBA").save(d / "sheet.png")
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": sheet.shape[1], "h": sheet.shape[0]},
                                                                      "loop": False, "pivot": pivot or [w / 2.0, h / 2.0]}}))
    print(name, len(frames), sheet.shape[1], "x", sheet.shape[0])


if __name__ == "__main__":
    for n in sys.argv[2:] or HOW:
        write(Path(sys.argv[1]), n, HOW[n][0](), HOW[n][1])
