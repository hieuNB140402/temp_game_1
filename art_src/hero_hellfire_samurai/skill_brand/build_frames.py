#!/usr/bin/env python3
"""CODE-DRAWN animation: Hellfire Samurai 'skill_brand' (igniting the katana), 12 frames of 512x512.

No image model is used. Bodies come from the existing samurai atlas cells; the katana, the wiping hand
(2-bone arm), heat gradient, flames and embers are drawn here with Pillow on a 4 px block grid.
Run:  python build_frames.py <atlas_in.png> <out_dir>      (writes frames/f00..f11.png and sheet.png)
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

from PIL import Image

Q = 4  # block size of newly drawn pixels (the source art uses ~4-5 px blocks)
CELL = 512

OUTLINE = (15, 17, 23, 255)
STEEL = [(40, 37, 41, 255), (66, 62, 67, 255), (104, 98, 104, 255)]       # dark, mid, edge highlight
ARMOR = [(27, 25, 28, 255), (52, 49, 54, 255), (88, 84, 90, 255)]         # fill, mid, highlight
FIRE = [
    (122, 36, 18, 255),    # 0 ember red-brown
    (200, 52, 14, 255),    # 1 red
    (244, 98, 18, 255),    # 2 orange
    (255, 154, 30, 255),   # 3 light orange
    (255, 208, 66, 255),   # 4 yellow
    (255, 240, 150, 255),  # 5 white-hot
]


# --------------------------------------------------------------------------- low-level drawing

def block(img: Image.Image, x: float, y: float, col, size: int = 1) -> None:
    """Paint a Q-aligned block (size blocks wide/high) with its top-left at canvas (x, y)."""
    bx, by = int(x // Q) * Q, int(y // Q) * Q
    w = Q * size
    for yy in range(by, by + w):
        for xx in range(bx, bx + w):
            if 0 <= xx < CELL and 0 <= yy < CELL:
                img.putpixel((xx, yy), col)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def fire_color(h: float, jitter: float = 0.0):
    idx = max(0.0, min(5.0, h * 5.0 + jitter))
    return FIRE[int(round(idx))]


def thick_line(img: Image.Image, p0, p1, thick: float, col) -> None:
    """Rasterise a thick line as Q-blocks (used for arm segments and blade sections)."""
    dist = max(1.0, math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    steps = int(dist / (Q * 0.5)) + 1
    r = thick / 2.0
    for i in range(steps + 1):
        t = i / steps
        cx, cy = lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t)
        n = int(r / Q) + 1
        for oy in range(-n, n + 1):
            for ox in range(-n, n + 1):
                if math.hypot(ox * Q, oy * Q) <= r + Q * 0.5:
                    block(img, cx + ox * Q, cy + oy * Q, col)


# --------------------------------------------------------------------------- katana

class Blade:
    """Straight-ish katana described by a centre line from the hilt to the tip."""

    def __init__(self, base, length, rise, droop=0.0):
        self.base = base
        self.length = length
        self.rise = rise      # tip is `rise` px above the base (slight upward sweep)
        self.droop = droop

    def point(self, s: float):
        x = self.base[0] + self.length * s
        y = self.base[1] - self.rise * (s ** 2) + self.droop * s
        return x, y

    def normal(self, s: float):
        x0, y0 = self.point(max(0.0, s - 0.01))
        x1, y1 = self.point(min(1.0, s + 0.01))
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy) or 1.0
        return -dy / n, dx / n


def draw_blade(img, blade: Blade, heat, rng: random.Random, flicker: float = 0.0) -> None:
    """heat(s) in [0,1]: 0 dark charred steel ... 1 white-hot. Draws outline first, then the body."""
    steps = int(blade.length / (Q * 0.6))
    for layer in ("outline", "body"):
        for i in range(steps + 1):
            s = i / steps
            cx, cy = blade.point(s)
            nx, ny = blade.normal(s)
            half = lerp(10.0, 5.0, s)  # blade half-thickness tapers toward the tip
            if layer == "outline":
                for k in (-1.0, 1.0):
                    block(img, cx + nx * (half + Q * 0.5) * k, cy + ny * (half + Q * 0.5) * k, OUTLINE)
                block(img, cx, cy, OUTLINE, 1)
                continue
            h = max(0.0, min(1.0, heat(s)))
            for off in (-half * 0.7, -half * 0.25, half * 0.25, half * 0.7):
                px, py = cx + nx * off, cy + ny * off
                edge = off < -half * 0.5  # the upper edge catches light
                if h < 0.12:
                    col = STEEL[2] if edge else (STEEL[1] if off < 0 else STEEL[0])
                    if rng.random() < 0.06:
                        col = FIRE[0]
                else:
                    boost = h + (0.2 if abs(off) < half * 0.4 else (-0.1 if off > 0 else 0.0))
                    col = fire_color(boost, rng.uniform(-0.25, 0.25) * min(1.0, h * 2.0))
                block(img, px, py, col)
    # tsuba (guard) and wrapped grip stub
    gx, gy = blade.base
    for dy in (-12, -8, -4, 0, 4, 8):
        block(img, gx - Q, gy + dy - 4, (92, 62, 34, 255) if dy not in (-12, 8) else OUTLINE)


def flame_tongue(img, x, y, nx, ny, height: int, width: int, lean: float, h: float, rng: random.Random) -> None:
    """One teardrop flame: wide yellow base narrowing to a red tip, leaning with `lean`."""
    for k in range(height):
        frac = k / max(1, height - 1)
        w = max(1, int(round(width * (1.0 - frac ** 1.4))))
        col = fire_color(lerp(1.0, 0.12, frac ** 0.9) * min(1.0, h + 0.25), rng.uniform(-0.18, 0.18))
        cx = x + nx * (-(6 + k * Q)) + lean * (k ** 1.35)
        cy = y + ny * (-(6 + k * Q))
        for j in range(w):
            block(img, cx + (j - (w - 1) / 2.0) * Q, cy, col)


def draw_glow(img, blade: Blade, heat, strength: float) -> None:
    """Soft stepped halo (semi-transparent orange blocks) around the heated blade; drawn under the blade."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    steps = int(blade.length / (Q * 0.7))
    for i in range(steps + 1):
        s = i / steps
        h = heat(s)
        if h < 0.2:
            continue
        cx, cy = blade.point(s)
        nx, ny = blade.normal(s)
        for ring, alpha in ((3, 84), (4, 60), (5, 38), (6, 20)):
            for k, weight in ((-1.0, 1.0), (1.0, 0.22)):
                a = int(alpha * weight * strength * min(1.0, h * 1.4))
                x, y = cx + nx * ring * Q * k, cy + ny * ring * Q * k
                bx, by = int(x // Q) * Q, int(y // Q) * Q
                for yy in range(by, by + Q):
                    for xx in range(bx, bx + Q):
                        if 0 <= xx < CELL and 0 <= yy < CELL and layer.getpixel((xx, yy))[3] < a:
                            layer.putpixel((xx, yy), (255, 120 + ring * 8, 24, a))
    img.alpha_composite(layer)


def draw_flames(img, blade: Blade, heat, rng: random.Random, intensity: float, t: int) -> None:
    """Teardrop flames of varied size rising from the heated blade, plus drifting sparks."""
    n = int(blade.length / (Q * 2.2))
    for i in range(n):
        s = (i + 0.5) / n
        h = heat(s)
        if h < 0.25:
            continue
        cx, cy = blade.point(s)
        nx, ny = blade.normal(s)
        wave = 0.55 + 0.45 * math.sin(t * 1.9 + i * 0.8)
        height = int(max(2, (3 + rng.random() * 5 + 4 * wave) * h * intensity))
        width = 3 if (h > 0.7 and rng.random() < 0.55 and height > 5) else 2
        lean = 0.05 + 0.03 * math.sin(t * 1.1 + i)
        flame_tongue(img, cx, cy, nx, ny, height, width, lean, h, rng)
    for _ in range(int(14 * intensity)):
        s = rng.random()
        if heat(s) < 0.3:
            continue
        cx, cy = blade.point(s)
        block(img, cx + rng.uniform(-14, 22), cy - rng.uniform(34, 96) * min(1.2, intensity), fire_color(rng.uniform(0.55, 1.0)), 1)


# --------------------------------------------------------------------------- wiping hand (2-bone arm)

def two_bone(shoulder, hand, l1: float, l2: float, bend_down: bool = True):
    dx, dy = hand[0] - shoulder[0], hand[1] - shoulder[1]
    d = min(math.hypot(dx, dy), l1 + l2 - 0.5)
    d = max(d, abs(l1 - l2) + 0.5)
    a = math.atan2(dy, dx)
    cos_i = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    ang = math.acos(max(-1.0, min(1.0, cos_i)))
    ang = a + (ang if bend_down else -ang)
    elbow = (shoulder[0] + l1 * math.cos(ang), shoulder[1] + l1 * math.sin(ang))
    return elbow


def draw_arm(img, shoulder, hand, glow: float = 0.0, min_len: float = 84.0, fist: bool = False) -> None:
    # stretchable limb: total length follows the reach so the elbow only bends slightly
    reach = math.hypot(hand[0] - shoulder[0], hand[1] - shoulder[1])
    total = max(reach / 0.93, min_len)
    elbow = two_bone(shoulder, hand, total * 0.48, total * 0.52)
    for thick, col in ((20, OUTLINE), (13, ARMOR[0])):
        thick_line(img, shoulder, elbow, thick, col)
        thick_line(img, elbow, hand, thick - 3, col)
    rng = random.Random(int(hand[0] * 7 + hand[1]))
    for seg in ((shoulder, elbow), (elbow, hand)):
        for _ in range(16):
            t = rng.random()
            px, py = lerp(seg[0][0], seg[1][0], t), lerp(seg[0][1], seg[1][1], t)
            block(img, px + rng.uniform(-4, 4), py + rng.uniform(-3, 3), ARMOR[1] if rng.random() < 0.8 else ARMOR[2])
    thick_line(img, (elbow[0], elbow[1] - 4), (hand[0] - 12, hand[1] - 5), 3, ARMOR[1])
    # vambrace plate bands
    for t in (0.35, 0.62, 0.85):
        px, py = lerp(elbow[0], hand[0], t), lerp(elbow[1], hand[1], t)
        block(img, px, py - 8, ARMOR[2]); block(img, px, py + 2, OUTLINE)
    block(img, elbow[0] - 4, elbow[1] - 6, ARMOR[2])
    # orange lava crack on the forearm
    mx, my = lerp(elbow[0], hand[0], 0.45), lerp(elbow[1], hand[1], 0.45)
    block(img, mx, my, FIRE[1])
    block(img, mx + Q, my + Q, FIRE[0])
    if fist:
        draw_fist(img, hand)
    else:
        draw_hand(img, hand, 1.0, glow)


def draw_grip(img, blade: Blade) -> None:
    """Wrapped hilt behind the guard, running back toward the main hand at the chest."""
    gx, gy = blade.base
    thick_line(img, (gx - 40, gy + 3), (gx - 2, gy), 14, OUTLINE)
    thick_line(img, (gx - 38, gy + 3), (gx - 3, gy), 8, (62, 40, 30, 255))
    for k in range(5):
        block(img, gx - 36 + k * 8, gy - 1 + (k % 2) * 2, (122, 82, 44, 255))


def draw_fist(img, c) -> None:
    """Main-hand gauntlet clenched around the hilt."""
    x, y = c
    for dx in range(-3, 3):
        for dy in range(-3, 3):
            block(img, x + dx * Q, y + dy * Q, OUTLINE)
    for dx in range(-2, 2):
        for dy in range(-2, 2):
            block(img, x + dx * Q, y + dy * Q, ARMOR[1] if dy < 1 else ARMOR[0])
    for dx in range(-2, 2):
        block(img, x + dx * Q, y - 2 * Q, ARMOR[2])
    for dy in (-1, 0, 1):
        block(img, x + 2 * Q, y + dy * Q, OUTLINE)


def draw_hand(img, c, grip: float = 1.0, heat_glow: float = 0.0) -> None:
    """Steel gauntlet over the blade: back plate, fingers curled forward over the blade, thumb on top."""
    x, y = c
    for dx in range(-4, 4):
        for dy in range(-3, 3):
            block(img, x + dx * Q, y + dy * Q, OUTLINE)
    for dx in range(-3, 3):
        for dy in range(-2, 2):
            block(img, x + dx * Q, y + dy * Q, STEEL[1])
    for dx in range(-3, 3):
        block(img, x + dx * Q, y - 2 * Q, STEEL[2])      # lit top edge
        block(img, x + dx * Q, y + 1 * Q, STEEL[0])      # shaded underside
    for dy in (-1, 0, 1):                                # fingers: three horizontal bands wrapping the blade
        block(img, x + 3 * Q, y + dy * Q, STEEL[2] if dy == -1 else STEEL[1])
        block(img, x + 4 * Q, y + dy * Q, OUTLINE)
    block(img, x - 1 * Q, y - 3 * Q, OUTLINE); block(img, x, y - 3 * Q, STEEL[2]); block(img, x + 1 * Q, y - 3 * Q, OUTLINE)
    glow = FIRE[3 if heat_glow > 0.5 else 2]
    for k in (-3, -2, -1):
        block(img, x + k * Q, y + 2 * Q, glow)           # heat rim along the palm edge


# --------------------------------------------------------------------------- bases

def cell_of(atlas: Image.Image, idx: int) -> Image.Image:
    return atlas.crop(((idx % 4) * CELL, (idx // 4) * CELL, (idx % 4) * CELL + CELL, (idx // 4) * CELL + CELL)).convert("RGBA")


def erase(img: Image.Image, x0, y0, x1, y1) -> None:
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            if 0 <= x < CELL and 0 <= y < CELL:
                img.putpixel((x, y), (0, 0, 0, 0))


def is_fire(px) -> bool:
    r, g, b, a = px
    return a > 0 and r > 130 and r > g * 1.1 and g >= b


def darken_blade(img: Image.Image, region) -> None:
    """Recolour fire pixels in region to charred steel (keeps outline), with a few embers."""
    x0, y0, x1, y1 = region
    rng = random.Random(7)
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            px = img.getpixel((x, y))
            if is_fire(px):
                lum = (px[0] + px[1] + px[2]) / 3
                tone = 0 if lum < 120 else (1 if lum < 175 else 2)
                col = STEEL[tone]
                if rng.random() < 0.05:
                    col = FIRE[0]
                img.putpixel((x, y), col)


def fire_pixels(img, region):
    x0, y0, x1, y1 = region
    return [(x, y) for y in range(y0, y1, 3) for x in range(x0, x1, 3) if is_fire(img.getpixel((x, y)))]


def add_sparks(img, region, rng, n: int) -> None:
    pts = fire_pixels(img, region)
    for _ in range(n if pts else 0):
        x, y = rng.choice(pts)
        block(img, x + rng.uniform(-12, 16), y - rng.uniform(10, 46), fire_color(rng.uniform(0.5, 1.0)), 1)


def draw_swing_arc(img, centre, radius, a0, a1, rng) -> None:
    """Crescent afterimage of the blade sweeping from angle a0 to a1 (degrees, 0 = right, counter-clockwise up)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(lerp(a0, a1, t))
        for r, alpha in ((radius, 190), (radius - 8, 160), (radius + 8, 130), (radius - 16, 100), (radius - 26, 60), (radius + 18, 60)):
            x, y = centre[0] + r * math.cos(ang), centre[1] - r * math.sin(ang)
            a = int(alpha * (0.15 + 0.85 * t ** 1.5))
            bx, by = int(x // Q) * Q, int(y // Q) * Q
            for yy in range(by, by + Q):
                for xx in range(bx, bx + Q):
                    if 0 <= xx < CELL and 0 <= yy < CELL and layer.getpixel((xx, yy))[3] < a:
                        layer.putpixel((xx, yy), (255, 150 + int(70 * t), 40, a))
    img.alpha_composite(layer)


# --------------------------------------------------------------------------- frames

def build(atlas_path: Path, out_dir: Path) -> None:
    atlas = Image.open(atlas_path).convert("RGBA")
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frames: list[Image.Image] = []

    # F0: ready stance (idle cell 0) with a DARK blade.
    f = cell_of(atlas, 0)
    darken_blade(f, (300, 120, 470, 345))
    frames.append(f)
    # F1: step in with the lowered, dark blade (cell 7).
    f = cell_of(atlas, 7)
    darken_blade(f, (282, 330, 512, 500))
    frames.append(f)

    # F2-F8: lunge body (cell 6); the katana is held level IN FRONT OF THE CHEST, the off-hand wipes along it.
    base6 = cell_of(atlas, 6)
    erase(base6, 292, 150, 512, 430)       # old blade + baked-in swoosh
    erase(base6, 236, 314, 304, 366)       # both old forearms: re-drawn below as 2-bone arms at chest height
    blade = Blade((290, 308), 165, 14)
    main_shoulder, main_hand = (232, 326), (268, 311)
    wipe_shoulder = (238, 320)
    wipe = [  # (hand_s, heat_front_s, heat_level, flame, hand_lift)
        (-0.05, 0.00, 0.00, 0.0, 14),   # F2: dark blade held level, free hand rising to the guard
        (0.06, 0.06, 0.40, 0.5, 0),     # F3: palm on the blade, first embers under it
        (0.18, 0.18, 0.65, 0.8, 0),     # F4: sliding, blade behind the hand glows
        (0.30, 0.30, 0.85, 1.1, 0),     # F5: bright, small flames lick up
        (0.42, 0.66, 0.95, 1.4, -12),   # F6: flick off the blade, fire races to the tip
        (0.32, 1.00, 1.00, 1.7, -26),   # F7: hand lifts away, whole blade ablaze
        (0.20, 1.00, 1.00, 2.0, -10),   # F8: peak
    ]
    for i, (hs, front, level, flame, lift) in enumerate(wipe):
        f = base6.copy()
        rng = random.Random(100 + i)

        def heat(s, front=front, level=level, hs=hs):
            if s > front:
                return 0.0
            behind = 1.0 - 0.35 * (front - s) / max(front, 0.01)
            return level * behind * (1.0 if s > 0.02 else 0.8)

        draw_glow(f, blade, heat, 1.0 + 0.3 * flame)
        draw_grip(f, blade)
        draw_blade(f, blade, heat, rng)
        draw_flames(f, blade, heat, rng, flame, i)
        draw_arm(f, main_shoulder, main_hand, glow=0.0, min_len=62.0, fist=True)
        bx, by = blade.point(max(hs, 0.0))
        draw_arm(f, wipe_shoulder, (bx + 6 + min(hs, 0.0) * 120, by + 6 + lift), glow=level)
        frames.append(f)

    # F9..F11: swing up into the existing telegraph poses (cells 3, 5, 4), already blazing.
    for n, idx in enumerate((3, 5, 4)):
        f = cell_of(atlas, idx)
        rng = random.Random(300 + n)
        if n == 0:   # the blade has just whipped up from horizontal: crescent afterimage
            draw_swing_arc(f, (255, 335), 175, 8, 128, rng)
        add_sparks(f, (0, 100, 300, 360), rng, 16 - 4 * n)
        frames.append(f)

    for i, fr in enumerate(frames):
        fr.save(frames_dir / f"f{i:02d}.png")
    sheet = Image.new("RGBA", (4 * CELL, 3 * CELL), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.alpha_composite(fr, ((i % 4) * CELL, (i // 4) * CELL))
    sheet.save(out_dir / "sheet.png")
    print("frames:", len(frames), "->", out_dir)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
