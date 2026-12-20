"""Aldric's code-drawn effect sheets (FxFlip: sheet.png + sheet.json), in the kit's physical palette (no magic): steel white-silver to
smoke grey, friction gold and orange, on the 64 grid (1 px = 1 art px; FxFlip draws them at px 4.963, the hero's pixel).

  slash_basic   Trảm Thiết Căn Bản: a crescent of the overhead diagonal cut, from above his head down to the front, 3 frames
                (the leading edge, the full arc, the arc thinning out), 76 x 76: radius 33, about the sword's reach
  slash_rend    Lưỡi Cắt Rách Giáp: a thin crescent rising from low in front up to the right, gold rim of steel friction, 3 frames
  sparks_fan    a fan of long steel sparks thrown up and to the right (white, gold, orange), 4 frames, 40 x 40
  chips_iron    3-4 grey iron chips flying up and out, tumbling, 4 frames, 32 x 32
  icon_armor    the cracked shield (orange) that pops over the enemy as Armor Break takes hold, 5 frames (pop, hold, fade), 18 x 20
  thrust_cone   Mũi Kiếm Xẻ Thịt hit 1: a cone of compressed air wrapped along the thrust, closing on a white-gold point, 4 frames, 64 x 24
  tear_blood    hit 2: the horizontal tear of the drag cut, white streaked with dark red, blood droplets thrown along it, 4 frames, 72 x 28
  ring_flat     Đập Cạnh Khiên Đè Thế hit 1: a flat ring of compressed air bursting where the shield's edge meets the chest, stepped
                cream to grey, 4 frames, 56 x 40 (seen edge-on: an upright ellipse)
  x_impact      hit 2: an X of white and orange where the flat of the blade comes down, 4 frames, 40 x 40
  ground_crack  two short cracks opening in the stones under the enemy's feet, with a puff of grit, 4 frames, 48 x 16
  stone_chunks  Chấn Địa Phá Sơn hit 1: 10 square grey-brown stone chunks bursting up out of the floor, 5 frames, 48 x 48
  slash_vertical  hit 2: the thick vertical streak of the chop, white-silver with friction orange, top to floor, 4 frames, 28 x 72
  crack_star    a star of cracks spreading in the stones where the chop lands, 4 frames, 64 x 20
  smear_flat    Phán Quyết Thành Lũy hit 2: the flat horizontal smear of the sweeping cut, white-silver with a hot orange edge, 4 frames, 96 x 16
  giant_sword   Phán Quyết Thành Lũy hit 4: the kit's vertical sword (parts/sword_vertical.png) point down, 2 x 2, that falls from the
                sky behind the enemy and stands in the stones (pivot = the ground line): falling with streaks, white flash, stuck with a
                pale aura (the point under the ground line, so it reads as driven deep), fading twice, 22 x 88 (played at px 8.5)
  eclipse_sun   the black sun of the eclipse, far off in the sky: a dark disc with a thin white-bronze rim, fading in, held, fading, 48 x 48
  slash_heavy   Khí Thế Chiến Trường hit 2: the heavy diagonal cut from above, a thick crescent with a hot gold rim, 3 frames, 76 x 76
  glint_cross   a cold steel glint: a white-bronze cross star that flares and shrinks (the shield's rim, a blade at the ready), 5 frames, 24 x 24

Usage: python -I make_fx.py <out dir>   (out: assets/sprites/vfx/hero_aldric)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CORE, MID, EDGE, OUT = (250, 245, 245, 255), (200, 212, 216, 255), (124, 130, 140, 255), (40, 38, 46, 200)
GOLD, ORANGE, IRON, IRON_D = (250, 216, 118, 255), (232, 142, 68, 255), (150, 152, 160, 255), (84, 86, 96, 255)


def crescent(size: int, r: float, a0: float, a1: float, thick: float, upto: float, fade: float, rim=None, ccw: bool = False) -> np.ndarray:
    """A crescent swept clockwise from a0 to a1 (degrees, 0 = right, 90 = down) around the frame centre, drawn up to the fraction upto of
    the sweep, thickest in its middle; fade thins it from the tail (0..1)."""
    img = np.zeros((size, size, 4), np.uint8)
    c = (size - 1) / 2.0
    for y in range(size):
        for x in range(size):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            u = ((a0 - ang) % 360.0) / ((a0 - a1) % 360.0) if ccw else ((ang - a0) % 360.0) / ((a1 - a0) % 360.0)
            if u > upto or u < fade:
                continue
            w = thick * math.sin(math.pi * min(1.0, (u - fade) / max(1e-6, upto - fade))) if upto > fade else 0.0
            if w <= 0.3:
                continue
            inner = r - w * 0.35
            outer = r + w * 0.65
            if d < inner - 0.9 or d > outer + 0.9:
                continue
            if inner <= d <= outer:
                k = (d - inner) / max(1e-6, outer - inner)
                img[y, x] = (rim if (rim and k > 0.82) else CORE) if k > 0.55 else (MID if k > 0.25 else EDGE)
            else:
                img[y, x] = OUT
    return img


def _sheet(out: Path, name: str, frames: list, ms: list, pivot: list = None) -> None:
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    h, w = frames[0].shape[:2]
    Image.fromarray(np.concatenate(frames, axis=1), "RGBA").save(d / "sheet.png")
    fr = [{"filename": "%s %d" % (name, i), "frame": {"x": i * w, "y": 0, "w": w, "h": h}, "duration": m} for i, m in enumerate(ms)]
    (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": w * len(frames), "h": h},
                                                                      "loop": False, "pivot": pivot or [w / 2.0, h / 2.0]}}, indent=1))
    print(name, len(frames), (w, h))


def _line(img: np.ndarray, x0: float, y0: float, x1: float, y1: float, col: tuple) -> None:
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        u = i / max(1, n)
        x, y = int(round(x0 + (x1 - x0) * u)), int(round(y0 + (y1 - y0) * u))
        if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
            img[y, x] = col


def sparks_fan() -> list:
    """Long sparks from the centre fanning up-right (-35 deg) over about 70 deg, growing then thinning out."""
    import random
    rnd = random.Random(7)
    rays = [(-35.0 + rnd.uniform(-38, 38), rnd.uniform(0.6, 1.0), rnd.choice([CORE, GOLD, GOLD, ORANGE])) for _ in range(12)]
    out = []
    for f, (r0, r1) in enumerate(((2, 9), (5, 16), (10, 19), (15, 20))):
        img = np.zeros((40, 40, 4), np.uint8)
        for ang, k, col in rays:
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            a, b = r0 * k, r1 * k
            if f == 3 and k < 0.8: continue
            _line(img, 20 + c * a, 20 + s_ * a, 20 + c * b, 20 + s_ * b, col if f < 3 else ORANGE)
        out.append(img)
    return out


def chips_iron() -> list:
    """3-4 iron chips (2 x 2 / 3 x 2 grey with a dark edge) flying up and out, falling back a little."""
    chips = [(-60, 9, (3, 2)), (-25, 11, (2, 2)), (-95, 7, (2, 3)), (-5, 8, (2, 2))]
    out = []
    for f in range(4):
        img = np.zeros((32, 32, 4), np.uint8)
        for ang, spd, (w, h) in chips:
            t = (f + 1) / 4.0
            x = 16 + math.cos(math.radians(ang)) * spd * t * 1.4
            y = 16 + math.sin(math.radians(ang)) * spd * t * 1.4 + 6 * t * t
            ww, hh = (w, h) if f % 2 == 0 else (h, w)
            for yy in range(hh):
                for xx in range(ww):
                    px, py = int(x) + xx, int(y) + yy
                    if 0 <= px < 32 and 0 <= py < 32:
                        img[py, px] = IRON_D if (yy == hh - 1 or xx == ww - 1) else IRON
        out.append(img)
    return out


def icon_armor() -> list:
    """The cracked shield: an orange heater shield with a dark outline and a black crack, popping in, holding, fading."""
    shape = ["..########..", ".#oooooooo#.", "#oooooooooo#", "#oooo#ooooo#", "#oooo##oooo#", "#ooooo#oooo#", "#oooo##oooo#",
             ".#ooo#oooo#.", ".#oooo#ooo#.", "..#ooo#oo#..", "...#oo#o#...", "....#oo#....", ".....##....."]
    base = np.zeros((len(shape), len(shape[0]), 4), np.uint8)
    for y, row in enumerate(shape):
        for x, ch in enumerate(row):
            if ch == "#": base[y, x] = (40, 24, 18, 255)
            elif ch == "o": base[y, x] = ORANGE if (x + y) % 5 else GOLD
    out = []
    for f, (sc, alpha) in enumerate(((0.6, 1.0), (1.2, 1.0), (1.0, 1.0), (1.0, 0.8), (1.0, 0.4))):
        img = Image.new("RGBA", (18, 20), (0, 0, 0, 0))
        b = Image.fromarray(base, "RGBA")
        w, h = max(1, round(b.width * sc)), max(1, round(b.height * sc))
        b = b.resize((w, h), Image.NEAREST)
        a = np.asarray(b).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        img.alpha_composite(Image.fromarray(a, "RGBA"), ((18 - w) // 2, (20 - h) // 2))
        out.append(np.asarray(img))
    return out


BLOOD, BLOOD_D = (216, 56, 56, 255), (120, 24, 30, 255)


def thrust_cone() -> list:
    """A horizontal cone pointing right: lines from a wide mouth on the left closing on the tip at the right edge, then the tip flash."""
    out = []
    for f in range(4):
        img = np.zeros((24, 64, 4), np.uint8)
        reach = (24, 44, 60, 60)[f]
        for k, dy in enumerate((-8, -5, -2, 2, 5, 8)):
            if f == 3 and k % 2: continue
            col = (CORE, MID, MID, EDGE)[f] if abs(dy) < 6 else EDGE
            _line(img, 60 - reach, 12 + dy * (1.0 if f < 3 else 0.6), 60, 12, col)
        if f >= 1:   # the point: a little white-gold star at the tip
            for dx, dy, c in ((0, 0, CORE), (-1, 0, GOLD), (1, 0, GOLD), (0, -1, GOLD), (0, 1, GOLD), (-2, 0, GOLD), (0, -2, GOLD) if f == 2 else (0, 0, CORE)):
                x, y = 60 + dx, 12 + dy
                if 0 <= x < 64 and 0 <= y < 24: img[y, x] = c
        out.append(img)
    return out


def tear_blood() -> list:
    """The drag cut's tear: a long horizontal streak (white core, red edges) opening from the right to the left, droplets flying off."""
    import random
    rnd = random.Random(3)
    drops = [(rnd.uniform(10, 62), rnd.uniform(-6, 6), rnd.uniform(-1.5, -0.4), rnd.uniform(-1.2, 1.4)) for _ in range(9)]
    out = []
    for f in range(4):
        img = np.zeros((28, 72, 4), np.uint8)
        x0 = (52, 22, 6, 6)[f]
        for x in range(x0, 68):
            u = (x - x0) / max(1, 68 - x0)
            w = 1 if f == 3 else (2 if u < 0.2 or u > 0.85 else 3)
            for dy in range(-w, w + 1):
                y = 14 + dy + int(round(2 * (u - 0.5)))
                c = (CORE if f < 3 else MID) if abs(dy) == 0 else (MID if abs(dy) < w and dy < 0 else (BLOOD if dy > 0 else EDGE))
                if 0 <= y < 28: img[y, x] = c
        for (dx, dy, vx, vy) in drops:
            t = f + 1
            x, y = int(dx + vx * t * 3), int(14 + dy + vy * t * 2 + 0.4 * t * t)
            if 0 <= x < 71 and 0 <= y < 27 and f >= 1:
                img[y, x] = BLOOD; img[y, x + 1] = BLOOD_D
        out.append(img)
    return out


CREAM = (244, 236, 214, 255)


def ring_flat() -> list:
    """An upright ellipse ring (the shock seen edge-on), growing, thick then thin, cream to grey."""
    out = []
    for f, (rx, ry, w, col) in enumerate(((6, 10, 2.2, CORE), (12, 16, 2.6, CREAM), (18, 19, 2.0, MID), (23, 21, 1.2, EDGE))):
        img = np.zeros((40, 56, 4), np.uint8)
        for y in range(40):
            for x in range(56):
                d = math.hypot((x - 27.5) / rx, (y - 19.5) / ry)
                if abs(d - 1.0) * min(rx, ry) <= w / 2.0:
                    img[y, x] = col
        out.append(img)
    return out


def x_impact() -> list:
    """Two crossed bars of light (white core, orange edge) flashing then thinning."""
    out = []
    for f, (ln, w) in enumerate(((8, 1), (16, 2), (18, 1), (12, 0))):
        img = np.zeros((40, 40, 4), np.uint8)
        for sgn in (-1, 1):
            for i in range(-ln, ln + 1):
                for o in range(-w - 1, w + 2):
                    x, y = 20 + i, 20 + sgn * i + o
                    if 0 <= x < 40 and 0 <= y < 40:
                        img[y, x] = CORE if abs(o) <= w - 1 or w == 0 and o == 0 else ORANGE if abs(o) <= w else (GOLD if f < 2 else EDGE)
        out.append(img)
    return out


def ground_crack() -> list:
    """Two zigzag cracks spreading out from the middle, dark with a light lip, grit kicked up."""
    path = [(0, 0), (3, 1), (5, 0), (8, 2), (11, 1), (14, 3), (17, 2)]
    out = []
    for f in range(4):
        img = np.zeros((16, 48, 4), np.uint8)
        n = (3, 5, 7, 7)[f]
        for sgn in (-1, 1):
            for (x0, y0), (x1, y1) in zip(path[:n - 1], path[1:n]):
                _line(img, 24 + sgn * x0, 10 + y0, 24 + sgn * x1, 10 + y1, (30, 28, 34, 255) if f < 3 else (60, 58, 66, 255))
                _line(img, 24 + sgn * x0, 9 + y0, 24 + sgn * x1, 9 + y1, (150, 144, 136, 255) if f < 3 else (0, 0, 0, 0))
        for k in range(6 if f < 3 else 2):
            x, y = 24 + (k - 3) * 5 + f, 8 - f * 2 - (k % 2) * 2
            if 0 <= x < 48 and 0 <= y < 16: img[y, x] = (138, 124, 110, 255)
        out.append(img)
    return out


STONE, STONE_D = (128, 116, 104, 255), (78, 70, 64, 255)


def stone_chunks() -> list:
    import random
    rnd = random.Random(11)
    chunks = [(rnd.uniform(-75, -105) + rnd.uniform(-35, 35), rnd.uniform(6, 13), rnd.choice((2, 3, 3, 4))) for _ in range(10)]
    out = []
    for f in range(5):
        img = np.zeros((48, 48, 4), np.uint8)
        t = (f + 1) / 5.0
        for ang, spd, sz in chunks:
            x = 24 + math.cos(math.radians(ang)) * spd * t * 1.6
            y = 40 + math.sin(math.radians(ang)) * spd * t * 2.2 + 18 * t * t
            for yy in range(sz):
                for xx in range(sz):
                    px, py = int(x) + xx, int(y) + yy
                    if 0 <= px < 48 and 0 <= py < 48: img[py, px] = STONE_D if (xx == sz - 1 or yy == sz - 1) else STONE
        if f < 2:
            for k in range(-10, 11):
                y = 44 - abs(k) // 4
                if 0 <= 24 + k < 48: img[y, 24 + k] = (150, 140, 128, 200)
        out.append(img)
    return out


def slash_vertical() -> list:
    out = []
    for f, (top, w) in enumerate(((50, 3), (8, 5), (2, 4), (2, 2))):
        img = np.zeros((72, 28, 4), np.uint8)
        for y in range(top, 70):
            u = (y - top) / max(1, 70 - top)
            ww = max(1, int(round(w * (0.5 + 0.5 * math.sin(math.pi * min(1.0, u * 1.2 + 0.1))))))
            for dx in range(-ww, ww + 1):
                x = 14 + dx + int(round(3 * (u - 0.5)))
                if 0 <= x < 28:
                    img[y, x] = CORE if abs(dx) <= ww // 3 else (MID if dx < 0 else ORANGE) if f < 3 else EDGE
        out.append(img)
    return out


def crack_star() -> list:
    rays = [(-170, 26), (-150, 18), (-20, 18), (-5, 27), (175, 14), (10, 12)]
    out = []
    for f in range(4):
        img = np.zeros((20, 64, 4), np.uint8)
        k = (0.4, 0.8, 1.0, 1.0)[f]
        for ang, ln in rays:
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)) * 0.35
            px, py = 32.0, 10.0
            for i in range(int(ln * k)):
                jitter = 1 if (i // 3) % 2 else -1
                nx, ny = 32 + c * i, 10 + s_ * i + jitter * 0.6
                _line(img, px, py, nx, ny, (28, 26, 32, 255) if f < 3 else (58, 56, 64, 255))
                px, py = nx, ny
        out.append(img)
    return out


BRONZE = (214, 168, 108, 255)


def glint_cross() -> list:
    out = []
    for f, (ln, w) in enumerate(((3, 0), (8, 1), (11, 1), (7, 0), (3, 0))):
        img = np.zeros((24, 24, 4), np.uint8)
        for i in range(-ln, ln + 1):
            for o in range(-w, w + 1):
                for x, y in ((12 + i, 12 + o), (12 + o, 12 + i)):
                    if 0 <= x < 24 and 0 <= y < 24:
                        img[y, x] = CORE if abs(i) < ln * 0.5 and o == 0 else (BRONZE if abs(i) > ln * 0.7 else MID)
        for dx, dy in ((-2, -2), (2, 2), (-2, 2), (2, -2)):
            if f in (1, 2): img[12 + dy, 12 + dx] = BRONZE
        out.append(img)
    return out


def smear_flat() -> list:
    out = []
    for f, (x1, w) in enumerate(((26, 2), (76, 3), (96, 3), (96, 1))):   # it grows the way the blade goes (left to right), then thins
        img = np.zeros((16, 96, 4), np.uint8)
        for x in range(0, x1):
            u = 1.0 - x / max(1, x1)
            ww = max(0, int(round(w * math.sin(math.pi * min(1.0, u * 1.1 + 0.05)))))
            for dy in range(-ww, ww + 2):
                y = 8 + dy
                if 0 <= y < 16:
                    img[y, x] = CORE if dy <= 0 and dy > -ww else (ORANGE if dy > 0 else MID) if f < 3 else EDGE
        out.append(img)
    return out


def eclipse_sun() -> list:
    out = []
    for f, a in enumerate((0.3, 0.7, 1.0, 0.7, 0.35)):
        img = np.zeros((48, 48, 4), np.uint8)
        for y in range(48):
            for x in range(48):
                d = math.hypot(x - 23.5, y - 23.5)
                if d <= 17.0: img[y, x] = (10, 8, 14, int(255 * a))
                elif d <= 18.6: img[y, x] = (*CORE[:3], int(255 * a))
                elif d <= 20.0 and (x + y) % 3 == 0: img[y, x] = (*BRONZE[:3], int(200 * a))
        out.append(img)
    return out


def giant_sword() -> list:
    """The kit's own vertical sword (source/parts/sword_vertical.png, 11 x 44, point up), the owner's call (2026-12-20): turned point
    down and doubled (each kit pixel 2 x 2), a 1 px pale aura round it, driven deep: the ground line is row GL, the point under it is
    buried in the stuck frames (8 kit px), so the hilt stays clear of the battle HUD at the top of the screen. 22 x 88, played at px 8.5."""
    src = np.asarray(Image.open(Path(__file__).resolve().parent.parent / "source" / "parts" / "sword_vertical.png").convert("RGBA"))
    src = src[::-1].repeat(2, 0).repeat(2, 1).copy()       # point down, 2 x 2
    src[..., 3] = np.where(src[..., 3] > 128, 255, 0)
    H, W = src.shape[:2]
    GL = H - 16
    AURA = (226, 234, 244)

    def frame(buried: bool, a: float, flash: bool, aura: bool) -> np.ndarray:
        img = src.copy()
        body = img[..., 3] > 0
        if flash:
            img[body] = (255, 255, 255, 255)
        if aura and not flash:
            grow = np.zeros_like(body)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    grow |= np.roll(np.roll(body, dy, 0), dx, 1)
            img[grow & ~body] = (*AURA, 140)
        if buried:
            img[GL:] = 0
        img[..., 3] = (img[..., 3].astype(float) * a).astype(np.uint8)
        return img

    falling = frame(False, 0.9, False, False)
    cx = W // 2
    for k, x in enumerate((cx - 8, cx + 7, cx - 4, cx + 3)):   # streaks above the hilt: the fall
        for y in range(0, 26 - k * 5):
            if falling[y, x, 3] == 0: falling[y, x] = (*MID[:3], max(0, 170 - y * 6))
    return [falling, frame(True, 1.0, True, False), frame(True, 1.0, False, True), frame(True, 0.95, False, True),
            frame(True, 0.6, False, True), frame(True, 0.28, False, False)]


def main() -> None:
    out = Path(sys.argv[1]) / "slash_basic"
    out.mkdir(parents=True, exist_ok=True)
    size = 76
    frames = [crescent(size, 33.0, -110.0, 60.0, 5.0, 0.6, 0.0), crescent(size, 33.0, -110.0, 60.0, 6.5, 1.0, 0.1),
              crescent(size, 33.0, -110.0, 60.0, 3.5, 1.0, 0.55)]
    sheet = np.concatenate(frames, axis=1)
    Image.fromarray(sheet, "RGBA").save(out / "sheet.png")
    fr = [{"filename": "slash_basic %d" % i, "frame": {"x": i * size, "y": 0, "w": size, "h": size}, "duration": ms}
          for i, ms in enumerate((45, 60, 70))]
    (out / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": size * 3, "h": size},
                                                                        "loop": False, "pivot": [size / 2.0, size / 2.0]}}, indent=1))
    print("slash_basic", sheet.shape)
    root = Path(sys.argv[1])
    # the rising cut: from low in front (100 deg, below and ahead) up to the upper right (-40 deg), counter-clockwise
    rend = [crescent(76, 31.0, 100.0, -40.0, 4.0, 0.6, 0.0, GOLD, True), crescent(76, 31.0, 100.0, -40.0, 4.5, 1.0, 0.1, GOLD, True),
            crescent(76, 31.0, 100.0, -40.0, 2.5, 1.0, 0.55, GOLD, True)]
    _sheet(root, "slash_rend", rend, [40, 55, 65])
    _sheet(root, "sparks_fan", sparks_fan(), [35, 40, 45, 55])
    _sheet(root, "chips_iron", chips_iron(), [50, 50, 60, 70])
    _sheet(root, "icon_armor", icon_armor(), [60, 70, 380, 120, 120])
    _sheet(root, "thrust_cone", thrust_cone(), [35, 40, 50, 60])
    _sheet(root, "tear_blood", tear_blood(), [40, 45, 60, 80])
    _sheet(root, "ring_flat", ring_flat(), [40, 45, 55, 70])
    _sheet(root, "x_impact", x_impact(), [35, 45, 55, 70])
    _sheet(root, "ground_crack", ground_crack(), [50, 60, 300, 200])
    _sheet(root, "stone_chunks", stone_chunks(), [40, 45, 50, 60, 70])
    _sheet(root, "slash_vertical", slash_vertical(), [30, 40, 55, 70])
    _sheet(root, "crack_star", crack_star(), [40, 60, 400, 250])
    _sheet(root, "glint_cross", glint_cross(), [40, 50, 70, 60, 60])
    heavy = [crescent(76, 32.0, -120.0, 55.0, 6.0, 0.6, 0.0, GOLD), crescent(76, 32.0, -120.0, 55.0, 8.0, 1.0, 0.1, GOLD),
             crescent(76, 32.0, -120.0, 55.0, 4.5, 1.0, 0.55, GOLD)]
    _sheet(root, "slash_heavy", heavy, [40, 55, 70])
    _sheet(root, "smear_flat", smear_flat(), [35, 45, 60, 80])
    _sheet(root, "eclipse_sun", eclipse_sun(), [150, 150, 1700, 200, 200])
    _sheet(root, "giant_sword", giant_sword(), [160, 70, 300, 400, 150, 150], [11.0, 72.0])


if __name__ == "__main__":
    main()
