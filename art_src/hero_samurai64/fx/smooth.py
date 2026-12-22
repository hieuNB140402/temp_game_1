"""The samurai's effects at 60 frames a second (a new picture every 16.7 ms; at 30 fps every second one shows). The sheets are added move by move as the
owner reviews them (2026-12-22 on); the make_*_fx.py files keep drawing the ones not redone yet. Dust and sparks come from Aldric's smooth.py.

  twin_draw   Twin Slash, cut 1: the level draw cut, a band of fire round him, its head where the blade is
  twin_fall   Twin Slash, cut 2: the diagonal fall from behind his head
  counter_fall  the counter: the great slanting cut from behind his head, fire torn off it
  death_ash    the fire of the armour goes out: embers and ash drift up off the kneeling man
  chain_rise, chain_level, chain_fall  Crimson Chain Slash: three arcs of deep red fire, each starting where the last one ends
  chain_brand  the three cuts left burning on the enemy (the engraving)
  blink_out, blink_in  he is gone from one spot and back on another: his picture flares, is drawn out to a line of light, and the other way round
  dodge_shade  the shade he leaves where he stood: the enemy's blade goes through it and it blows away as embers
  parry_spray  the blades grate on each other: steel sparks torn off along the enemy's blade and flung up with it
  <name>_oni   the shade and the blinks with the oni head (the game picks them while Undying Flame Body lasts)
  twin_sparks, run_dust   the sparks at the contact, the grit behind a running step

Usage: python -I smooth.py <out dir> [names...]   (out: assets/sprites/vfx/hero_samurai)
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hero_aldric" / "fx"))
import smooth as base  # noqa: E402  (Aldric's builders and the sheet writer)

DT = base.STEP / 1000.0
FIRE = [(74, 14, 10, 255), (150, 28, 16, 255), (226, 96, 30, 255), (247, 183, 51, 255), (255, 240, 176, 255), (255, 252, 236, 255)]     # the rig's own fire


def _noise(a: np.ndarray, t: float, seed: float) -> np.ndarray:
    return 0.5 + 0.25 * np.sin(a * 0.21 + t * 31 + seed) + 0.25 * np.sin(a * 0.47 - t * 47 + seed * 2.3)


def band(img: np.ndarray, a: np.ndarray, d: np.ndarray, r: float, tail: float, head: float, thick: float, t: float, cool: float) -> None:
    """A band of fire from angle tail to head, its sharp white edge at radius r (the blade's tip), tongues licking inwards. a, d: angle and radius (px)
    of every pixel; cool 0..1 burns it down from white to dark red."""
    span = head - tail
    u = (a - tail) / (span if abs(span) > 1e-6 else 1e-6)
    on, uu = (u >= 0) & (u <= 1), np.clip(u, 0, 1)
    w = thick * np.sin(np.pi * uu ** 1.8) ** 0.8
    w = w * (0.62 + 0.55 * _noise(a, t, 1.0))
    k = (d - (r - w)) / np.maximum(1e-6, w)
    body = on & (w > 0.7) & (k >= 0) & (d <= r)
    heat = k * 0.72 + uu * 0.42 - cool * 0.75
    for c, h in enumerate((-9, 0.2, 0.42, 0.62, 0.8, 0.96)):
        img[body & (heat > h)] = FIRE[c]


def _embers(rnd: random.Random, n: int, at, drift: tuple) -> list:
    """(birth, x, y, vx, vy, life): sparks of fire that leave the cut where at(share) says."""
    out = []
    for i in range(n):
        q = i / n
        b, x, y = at(q)
        out.append((b + rnd.uniform(0, 0.03), x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), rnd.uniform(*drift), rnd.uniform(-46, -10), rnd.uniform(0.12, 0.34)))
    return out


def _draw_embers(img: np.ndarray, t: float, em: list) -> None:
    h, w = img.shape[:2]
    for b, x, y, vx, vy, life in em:
        s = t - b
        if 0 <= s < life:
            q = s / life
            xi, yi = int(x + vx * s + 1.5 * math.sin(s * 40 + x)), int(y + vy * s)
            if 1 < xi < w - 3 and 1 < yi < h - 3:
                n = 2 if q < 0.35 else 1
                img[yi:yi + n, xi:xi + n] = FIRE[4 if q < 0.3 else 3 if q < 0.55 else 2 if q < 0.8 else 1]


def twin_draw() -> list:
    W, H, cx, cy, rx, ry = 148, 64, 72.0, 34.0, 54.0, 11.0
    head = [165, 128, 64, 8, -6, -14, -19, -23, -26, -28, -30, -31, -32]
    tail = [180, 180, 179, 176, 168, 152, 132, 110, 88, 66, 44, 24, 6]
    thick = [15, 22, 26, 27, 25, 21, 17, 13.5, 10.5, 8, 6, 4.5, 3.2]
    yy, xx = np.mgrid[0:H, 0:W]
    ex, ey = (xx - cx) / rx, (yy - cy) / ry
    a, d = np.degrees(np.arctan2(ey, ex)), np.hypot(ex, ey) * rx
    a = np.where(a < -90, a + 360, a)
    rnd = random.Random(21)
    em = _embers(rnd, 26, lambda q: (0.03 + 0.05 * q, cx + rx * math.cos(math.radians(150 - 165 * q)), cy + ry * math.sin(math.radians(150 - 165 * q))), (-6, 34))
    out = []
    for f in range(24):
        img, t = np.zeros((H, W, 4), np.uint8), (f + 0.5) * DT
        if f < len(head):
            band(img, a, d, rx, tail[f], head[f], thick[f], t, max(0.0, (f - 5) / 9.0))
        _draw_embers(img, t, em)
        out.append(img)
    return out


def twin_fall() -> list:
    S, r = 136, 48.0
    head = [-116, -88, -48, -2, 22, 29, 32, 34, 35, 35, 35, 35, 35, 35]
    tail = [-140, -139, -135, -125, -108, -88, -68, -49, -32, -17, -4, 8, 18, 26]
    thick = [5, 9, 14, 17, 17, 15.5, 13.5, 11.5, 9.5, 7.6, 6, 4.6, 3.4, 2.4]
    yy, xx = np.mgrid[0:S, 0:S] - (S - 1) / 2.0
    a, d = np.degrees(np.arctan2(yy, xx)), np.hypot(xx, yy)
    rnd = random.Random(22)
    em = _embers(rnd, 30, lambda q: (0.02 + 0.07 * q, S / 2 + r * math.cos(math.radians(-110 + 142 * q)), S / 2 + r * math.sin(math.radians(-110 + 142 * q))), (4, 40))
    out = []
    for f in range(26):
        img, t = np.zeros((S, S, 4), np.uint8), (f + 0.5) * DT
        if f < len(head):
            band(img, a, d, r, tail[f], head[f], thick[f], t, max(0.0, (f - 5) / 10.0))
        _draw_embers(img, t, em)
        out.append(img)
    return out


def twin_sparks() -> list:
    base.CORE, base.GOLD, base.ORANGE, base.RUST = FIRE[5], FIRE[3], FIRE[2], FIRE[1]
    return base.basic_sparks()


ONI = [False]     # the sheets made of his picture, with the oni head of Undying Flame Body on


def _standing() -> Image.Image:
    src = Path(__file__).resolve().parents[1]
    im = Image.open(src / "source" / "source" / "samurai_original.png").convert("RGBA")
    if ONI[0]:
        sys.path.insert(0, str(src / "rig" / "tools"))
        import oni_head
        rig = src.parents[1] / "assets" / "sprites" / "units" / "hero_hellfire_samurai" / "rig"
        head, tail = (np.asarray(Image.open(rig / n).convert("RGBA"))[3::6, 3::6] for n in ("head.png", "ponytail.png"))
        a = np.asarray(im).copy()
        h, w = head.shape[:2]
        on = head[..., 3] > 0
        _, y, x = min((int(np.abs(a[y:y + h, x:x + w].astype(int) - head)[on].sum()), y, x) for y in range(a.shape[0] - h) for x in range(a.shape[1] - w))
        for pic, dy, dx in ((tail, 3, -6), (head, 0, 0)):         # their places in the rig: ponytail (354, 270), head (390, 252), 6 rig px a pixel
            for j, i in zip(*np.nonzero(pic[..., 3])):
                if 0 <= x + dx + i < a.shape[1]:
                    a[y + dy + j, x + dx + i] = 0
        im = Image.fromarray(a)
        im.alpha_composite(oni_head.picture(), (x, y))
    return im


def _oni(make) -> list:
    ONI[0] = True
    try:
        return make()
    finally:
        ONI[0] = False


def dodge_shade() -> list:
    """His own standing picture as a dark red shade with a burning rim; at 0.05 s a cut opens across it, the halves slip apart and burn up from the cut."""
    src = np.asarray(_standing().convert("RGBA"))
    on = np.zeros((92, 104), bool)
    on[18:18 + src.shape[0], 14:14 + src.shape[1]] = src[..., 3] > 128
    inner = on & np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
    yy, xx = np.mgrid[0:92, 0:104]
    line = yy - (54 - (xx - 48) * 0.34)                                      # the cut: from low left up to the right
    grain = np.random.default_rng(5).random(on.shape) * 0.5 + 0.5 * _noise(xx * 6.0 + yy * 9.0, 0.0, 2.0)
    rnd = random.Random(31)
    ys, xs = np.nonzero(inner)
    em = []
    for i in rnd.sample(range(len(ys)), 90):
        b = 0.07 + 0.13 * min(1.0, abs(line[ys[i], xs[i]]) / 26.0) + rnd.uniform(0, 0.04)
        em.append((b, xs[i], ys[i], rnd.uniform(4, 40), rnd.uniform(-70, -16), rnd.uniform(0.12, 0.26)))
    out = []
    for f in range(28):
        t = (f + 0.5) * DT
        img = np.zeros((92, 104, 4), np.uint8)
        gone = max(0.0, (t - 0.07) / 0.17)
        left = grain * 0.35 + np.abs(line) / 30.0 > gone * 1.25 if gone else np.ones(on.shape, bool)
        slip = 0 if t < 0.05 else int(round(min(3.0, (t - 0.05) * 60)))
        for part, dx, dy in ((line < 0, slip, -slip // 2), (line >= 0, -slip // 2, 0)):
            for m, c in ((on & part & left, (238, 98, 38, 235)), (inner & part & left, (112, 16, 26, 150))):
                y, x = np.nonzero(m)
                img[y + dy, x + dx] = c
            if gone:                                                         # the burning edge
                m = on & part & left & ~(grain * 0.35 + np.abs(line) / 30.0 > gone * 1.25 + 0.1)
                y, x = np.nonzero(m)
                img[y + dy, x + dx] = FIRE[3]
        if 0.045 < t < 0.10:
            k = (t - 0.045) / 0.055
            x0, x1 = 16 + 40 * max(0.0, k - 0.4), 16 + 70 * min(1.0, k * 2)
            m = (np.abs(line) < (1.3 if k < 0.5 else 0.7)) & (xx > x0) & (xx < x1)
            img[m] = FIRE[5]
        _draw_embers(img, t, em)
        out.append(img)
    return out


def parry_spray() -> list:
    rnd, S, c = random.Random(41), 144, (48.0, 84.0)
    p = []
    for i in range(64):
        up = i > 20                                                           # first off the contact both ways, then up with the thrown blade
        a = math.radians(rnd.uniform(-86, -28) if up else rnd.choice((rnd.uniform(-20, 24), rnd.uniform(150, 196))))
        p.append((rnd.uniform(0.03, 0.10) if up else rnd.uniform(0, 0.02), a, rnd.uniform(90, 330) if up else rnd.uniform(60, 170), rnd.uniform(0.14, 0.34)))
    out = []
    for f in range(26):
        img, t = np.zeros((S, S, 4), np.uint8), (f + 0.6) * DT
        for b, a, v, life in p:
            s = t - b
            if not 0 <= s < life:
                continue
            for j in range(6 if s < life * 0.5 else 3):
                q = max(0.0, s - j * 0.005)
                x, y = c[0] + math.cos(a) * v * q * (1 - q * 1.3), c[1] + math.sin(a) * v * q * (1 - q * 1.3) + 260 * q * q
                k = s / life + j * 0.1
                xi, yi = int(round(x)), int(round(y))
                if 1 < xi < S - 2 and 1 < yi < S - 2 and not (j and img[yi, xi, 3]):
                    img[yi, xi] = FIRE[5 if k < 0.35 else 4 if k < 0.5 else 3 if k < 0.7 else 2 if k < 0.9 else 1]
        if f < 7:                                                             # the bite between the blades
            n = [4, 9, 12, 9, 6, 4, 2][f]
            for i in range(-n, n + 1):
                w = 1 if abs(i) < n * 0.45 else 0
                for d in range(-w, w + 1):
                    img[int(c[1] + i * 0.3) + d, int(c[0] + i)] = FIRE[5] if abs(i) < n * 0.7 else FIRE[3]
                if abs(i) <= n // 2:
                    img[int(c[1] + i), int(c[0] - i * 0.35)] = FIRE[5]
        out.append(img)
    return out


def counter_fall() -> list:
    S, r = 156, 54.0
    head = [-138, -92, -26, 14, 22, 25, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26]
    tail = [-164, -163, -160, -154, -142, -124, -104, -84, -66, -49, -34, -21, -10, 0, 9, 16]
    thick = [8, 14, 21, 25, 25, 23.5, 21, 18.5, 16, 13.5, 11, 9, 7, 5.2, 3.8, 2.6]
    yy, xx = np.mgrid[0:S, 0:S] - (S - 1) / 2.0
    a, d = np.degrees(np.arctan2(yy, xx)), np.hypot(xx, yy)
    a = np.where(a > 100, a - 360, a)
    rnd = random.Random(23)
    at = lambda q: (0.02 + 0.06 * q, S / 2 + (r - 6) * math.cos(math.radians(-140 + 164 * q)), S / 2 + (r - 6) * math.sin(math.radians(-140 + 164 * q)))
    em = _embers(rnd, 54, at, (6, 60))
    out = []
    for f in range(30):
        img, t = np.zeros((S, S, 4), np.uint8), (f + 0.5) * DT
        if f < len(head):
            band(img, a, d, r, tail[f], head[f], thick[f], t, max(0.0, (f - 6) / 11.0))
        _draw_embers(img, t, em)
        out.append(img)
    return out


def death_ash() -> list:
    W, H, rnd = 88, 120, random.Random(77)
    ash = [(196, 186, 176), (142, 130, 124), (92, 82, 80), (58, 50, 52)]
    p = []
    for i in range(120):
        b = 0.02 + 0.95 * (i / 120) ** 0.8
        p.append((b, 44 + rnd.gauss(0, 9), rnd.uniform(74, 112), rnd.uniform(-6, 12), rnd.uniform(-62, -26), rnd.uniform(0.35, 0.8), i % 3 == 0, rnd.uniform(0, 6)))
    out = []
    for f in range(100):
        img, t = np.zeros((H, W, 4), np.uint8), (f + 0.5) * DT
        for b, x, y, vx, vy, life, big, ph in p:
            s = t - b
            if 0 <= s < life:
                q = s / life
                xi, yi = int(x + vx * s + 2.2 * math.sin(s * 9 + ph)), int(y + vy * s)
                if 1 < xi < W - 3 and 1 < yi < H - 3:
                    n = 2 if big and q < 0.6 else 1
                    col = FIRE[4 if q < 0.12 else 3 if q < 0.26 else 2] if q < 0.38 else (*ash[min(3, int((q - 0.38) / 0.62 * 4))], 255)
                    img[yi:yi + n, xi:xi + n] = col
        out.append(img)
    return out


CRIMSON = [(48, 8, 14, 255), (112, 12, 24, 255), (186, 26, 32, 255), (238, 84, 38, 255), (255, 186, 92, 255), (255, 246, 220, 255)]


def _arc(W: int, H: int, c: tuple, rx: float, up: float, down: float, tail: list, head: list, thick: list, frames: int, seed: int, embers: int, wrap: float) -> list:
    """One crimson arc round c: radius rx across, up above the centre and down below it; angles in degrees, over -180..180 past `wrap`."""
    yy, xx = np.mgrid[0:H, 0:W]
    ex, ey = (xx - c[0]) / rx, np.where(yy < c[1], (yy - c[1]) / up, (yy - c[1]) / down)
    a, d = np.degrees(np.arctan2(ey, ex)), np.hypot(ex, ey) * rx
    a = np.where(a < wrap, a + 360, a) if wrap < 0 else np.where(a > wrap, a - 360, a)
    n = len(head) * 0.45

    def at(q: float) -> tuple:
        g = math.radians(tail[0] + (head[-1] - tail[0]) * q)
        return 0.02 + 0.07 * q, c[0] + (rx - 4) * math.cos(g), c[1] + (rx - 4) / rx * (up if math.sin(g) < 0 else down) * math.sin(g)
    em, out = _embers(random.Random(seed), embers, at, (0, 46)), []
    FIRE[:], keep = CRIMSON, list(FIRE)
    for f in range(frames):
        img, t = np.zeros((H, W, 4), np.uint8), (f + 0.5) * DT
        if f < len(head):
            band(img, a, d, rx, tail[f], head[f], thick[f], t, max(0.0, (f - n) / 11.0))
        _draw_embers(img, t, em)
        out.append(img)
    FIRE[:] = keep
    return out


def chain_rise() -> list:
    head = [118, 82, 34, -18, -58, -78, -86, -90, -93, -95, -96, -97, -97, -97, -97]
    tail = [142, 140, 136, 126, 108, 86, 62, 38, 14, -8, -28, -46, -62, -75, -86]
    thick = [8, 14, 20, 22, 21, 19.5, 17.5, 15, 12.5, 10, 8, 6.2, 4.6, 3.4, 2.4]
    return _arc(138, 112, (66.0, 64.0), 50.0, 54.0, 25.0, tail, head, thick, 27, 41, 34, 179.0)


def chain_level() -> list:
    head = [168, 128, 66, 8, -8, -16, -21, -25, -28, -30, -31, -32, -33, -33]
    tail = [182, 182, 181, 178, 170, 155, 135, 113, 90, 68, 46, 26, 8, -8]
    thick = [16, 24, 29, 30, 28, 24, 20, 16.5, 13.5, 10.5, 8, 6, 4.4, 3.2]
    return _arc(156, 66, (76.0, 35.0), 58.0, 12.0, 12.0, tail, head, thick, 26, 42, 32, -90.0)


def chain_fall() -> list:
    head = [-150, -104, -42, 8, 21, 25, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27]
    tail = [-186, -185, -182, -176, -162, -142, -121, -100, -80, -62, -46, -32, -20, -9, 1, 9, 16]
    thick = [10, 19, 28, 32, 31, 29, 26, 23, 20, 17, 14, 11.4, 9, 7, 5.2, 3.8, 2.6]
    return _arc(176, 146, (84.0, 88.0), 62.0, 62.0, 62.0, tail, head, thick, 32, 43, 64, 120.0)


def chain_brand() -> list:
    W, H, c = 72, 72, (36, 36)
    cuts = [((-13, 19), (13, -17), 0.0), ((-20, 0), (17, -4), 0.0), ((-12, -20), (17, 17), 0.0)]
    rnd, out = random.Random(44), []
    em = []
    for i in range(46):
        (ax, ay), (bx, by), _ = cuts[i % 3]
        q = rnd.random()
        em.append((rnd.uniform(0.04, 0.55), c[0] + ax + (bx - ax) * q, c[1] + ay + (by - ay) * q, rnd.uniform(-10, 10), rnd.uniform(-52, -18), rnd.uniform(0.16, 0.36)))
    yy, xx = np.mgrid[0:H, 0:W]
    FIRE[:], keep = CRIMSON, list(FIRE)
    for f in range(46):
        img, t = np.zeros((H, W, 4), np.uint8), (f + 0.5) * DT
        for n, ((ax, ay), (bx, by), _) in enumerate(cuts):
            L = math.hypot(bx - ax, by - ay)
            u = ((xx - c[0] - ax) * (bx - ax) + (yy - c[1] - ay) * (by - ay)) / (L * L)
            d = np.abs((xx - c[0] - ax) * (by - ay) - (yy - c[1] - ay) * (bx - ax)) / L
            grow, die = min(1.0, (f + 1) / 4.0), max(0.0, (f - 10) / 34.0)
            w = 2.3 * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.7 * (1.25 if n == 2 else 1.0) * (1 - 0.8 * die) * (0.8 + 0.4 * _noise(u * 160 + n * 50, t * 0.5, n))
            on = (u > 0) & (u < grow) & (d < w) & (_noise(xx * 17.0 + yy * 23.0, 0.0, 3.0) > die * 1.02 - 0.04)
            heat = 1 - d / np.maximum(w, 1e-6) * 0.62 - die * 0.85 - max(0, f - 5) * 0.006
            for k, h in enumerate((-9, 0.12, 0.3, 0.5, 0.7, 0.9)):
                img[on & (heat > h)] = FIRE[k]
        _draw_embers(img, t, em)
        out.append(img)
    FIRE[:] = keep
    return out


def _blink(k: float, t: float, seed: float) -> np.ndarray:
    """His standing picture at 0 (whole) .. 1 (a thin line of light, taller than he is); hotter the thinner it gets."""
    src = np.asarray(_standing().convert("RGBA"))
    H, W, foot, mid = 104, 104, 30 + src.shape[0], 49.5
    on = np.zeros((H, W), bool)
    on[30:30 + src.shape[0], 14:14 + src.shape[1]] = src[..., 3] > 128
    yy, xx = np.mgrid[0:H, 0:W]
    sy = 1 + 0.42 * k
    wide = np.maximum(0.03, (1 - k) ** 1.5 * (0.85 + 0.3 * _noise(yy * 9.0, t, seed)))
    x0 = np.round(mid + (xx - mid) / wide).astype(int)
    y0 = np.round(foot - (foot - yy) / sy).astype(int)
    ok = (x0 >= 0) & (x0 < W) & (y0 >= 0) & (y0 < H)
    body = np.zeros((H, W), bool)
    body[ok] = on[y0[ok], x0[ok]]
    core = body & np.roll(body, 1, 1) & np.roll(body, -1, 1) & np.roll(body, 1, 0) & np.roll(body, -1, 0)
    if k > 0.72:
        body |= (np.abs(xx - mid) < 1.2) & (yy > foot - 62 * sy) & (yy < foot)
        core = body & (np.abs(xx - mid) < 0.8)
    img = np.zeros((H, W, 4), np.uint8)
    img[body] = FIRE[2 if k < 0.4 else 3]
    img[core] = FIRE[4 if k < 0.25 else 5]
    return img


def blink_out() -> list:
    rnd = random.Random(71)
    em = [(rnd.uniform(0.03, 0.13), 50 + rnd.gauss(0, 7), rnd.uniform(38, 90), rnd.uniform(-150, -20), rnd.uniform(-40, 14), rnd.uniform(0.1, 0.26)) for _ in range(60)]
    out = []
    for f in range(23):
        t = (f + 0.5) * DT
        img = _blink(min(1.0, (f / 7.0) ** 1.4), t, 3.0) if f < 9 else np.zeros((104, 104, 4), np.uint8)
        _draw_embers(img, t, em)
        out.append(img)
    return out


def blink_in() -> list:
    rnd = random.Random(72)
    em = [(rnd.uniform(0.0, 0.12), 50 + rnd.gauss(0, 7), rnd.uniform(38, 90), rnd.uniform(-60, 60), rnd.uniform(-60, -8), rnd.uniform(0.12, 0.3)) for _ in range(60)]
    out = []
    for f in range(26):
        t = (f + 0.5) * DT
        if f < 9:
            img = _blink(max(0.0, 1 - ((f - 1) / 6.0) ** 0.8) if f > 0 else 1.0, t, 5.0)
            if f == 8:
                img[..., 3] = np.where(_noise(np.arange(104 * 104).reshape(104, 104) * 7.3, 0.0, 1.0) > 0.5, img[..., 3], 0)
        else:
            img = np.zeros((104, 104, 4), np.uint8)
        _draw_embers(img, t, em)
        out.append(img)
    return out


COLD = np.array([(6, 8, 24), (18, 28, 74), (36, 72, 150), (78, 146, 220), (148, 208, 248), (214, 240, 255), (255, 255, 255)], np.uint8)     # make_sever_fx.py


def _cold(frames: list) -> list:
    """The same picture in Soulsever's white-blue: each colour to the step of the cold ramp as bright as it."""
    out = []
    for im in frames:
        im = im.copy()
        lum = im[..., :3].astype(float) @ np.array([0.45, 0.4, 0.15])
        im[..., :3] = COLD[np.clip(np.digitize(lum, [12, 38, 70, 115, 165, 215]), 0, 6)]
        out.append(im)
    return out


HOW = {"blink_cold_out": (lambda: _cold(blink_out()), [49.5, 91.5]), "blink_cold_in": (lambda: _cold(blink_in()), [49.5, 91.5]), "blink_out": (blink_out, [49.5, 91.5]), "blink_in": (blink_in, [49.5, 91.5]), "chain_rise": (chain_rise, [66.0, 64.0]), "chain_level": (chain_level, [76.0, 35.0]), "chain_fall": (chain_fall, [84.0, 88.0]), "chain_brand": (chain_brand, [36.0, 36.0]), "death_ash": (death_ash, [44.0, 112.0]), "counter_fall": (counter_fall, [78.0, 78.0]), "parry_spray": (parry_spray, [48.0, 84.0]), "dodge_shade": (dodge_shade, [14 + 35.5, 18 + 61.5]), "twin_draw": (twin_draw, [72.0, 34.0]), "twin_fall": (twin_fall, [68.0, 68.0]), "twin_sparks": (twin_sparks, base.HOW["basic_sparks"][1]), "run_dust": (base.step_dust, base.HOW["step_dust"][1])}

for _n in ("dodge_shade", "blink_out", "blink_in", "blink_cold_out", "blink_cold_in"):
    HOW[_n + "_oni"] = (lambda m=HOW[_n][0]: _oni(m), HOW[_n][1])

if __name__ == "__main__":
    for n in sys.argv[2:] or HOW:
        base.write(Path(sys.argv[1]), n, HOW[n][0](), HOW[n][1])
