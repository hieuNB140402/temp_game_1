#!/usr/bin/env python3
"""2D/3D hybrid for the Hellfire Samurai 'skill_brand' clip: the bodies stay 2D (atlas cells), the katana, flames, sparks and the swing
trail are rendered in 3D (tools/pixel3d/WeaponRig.gd) and composited on top; the off-hand arm and the fist stay code-drawn.

  python3 build_hybrid.py plan                 # erase the old blades, write plan.json + bodies/
  godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs plan.json> <abs weapon dir>
  python3 build_hybrid.py compose              # snap/outline/glow the 3D layer, composite, write out/sheet.png and compare.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "skill_brand"))
import build_frames as bf  # noqa: E402  (hand-coded 2D clip: arms, fist, helpers)

ATLAS = ROOT / "assets/sprites/units/hero_hellfire_samurai/hero_hellfire_samurai-atlas-00.png"
OLD_ATLAS = HERE.parent / "skill_brand/out/sheet.png"
CELL = 512
CANVAS_PER_UNIT = 160.0           # PPU 40 logical px x 4
GUARD_PX = 0.17 * CANVAS_PER_UNIT
LEN_PX = 1.05 * CANVAS_PER_UNIT
PALETTE = ["#0f1117", "#1b191c", "#343136", "#58545a", "#78707a", "#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096",
           "#7a5414", "#c88c1e", "#ffc83c", "#ffeb96", "#464c5c", "#788094", "#b4bccc", "#462c1e", "#704628", "#a06e3c"]
PAL = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in PALETTE]
FIRE_PAL = set(PAL[5:11])
MAIN_HAND, MAIN_SHOULDER, WIPE_SHOULDER = (268, 311), (232, 326), (238, 320)
WIPE = [  # (hand_s, heat_front, level, flame, sparks, hand_lift)
    (-0.05, 0.00, 0.00, 0.0, 0.0, 14),
    (0.06, 0.06, 0.40, 0.5, 0.2, 0),
    (0.18, 0.18, 0.65, 0.8, 0.4, 0),
    (0.30, 0.30, 0.85, 1.1, 0.5, 0),
    (0.42, 0.66, 0.95, 1.4, 0.7, -12),
    (0.32, 1.00, 1.00, 1.7, 0.9, -26),
    (0.20, 1.00, 1.00, 2.0, 1.0, -10),
]


def dist_to_segment(p, a, b) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy or 1.0
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / l2))
    return math.hypot(p[0] - (ax + t * dx), p[1] - (ay + t * dy))


def find_blade(img: Image.Image, region, body_ref):
    """Largest connected blob of fire-coloured pixels in `region` = the baked-in blade. Returns (near, tip) end points."""
    x0, y0, x1, y1 = region
    px = img.load()
    pts = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if bf.is_fire(px[x, y])}
    best, seen = [], set()
    for start in pts:
        if start in seen:
            continue
        comp, stack = [], [start]
        seen.add(start)
        while stack:
            cx, cy = stack.pop()
            comp.append((cx, cy))
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    n = (cx + dx, cy + dy)
                    if n in pts and n not in seen:
                        seen.add(n)
                        stack.append(n)
        if len(comp) > len(best):
            best = comp
    mx = sum(p[0] for p in best) / len(best)
    my = sum(p[1] for p in best) / len(best)
    sxx = sum((p[0] - mx) ** 2 for p in best)
    syy = sum((p[1] - my) ** 2 for p in best)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in best)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ux, uy = math.cos(ang), math.sin(ang)
    proj = [(p[0] - mx) * ux + (p[1] - my) * uy for p in best]
    e0 = (mx + min(proj) * ux, my + min(proj) * uy)
    e1 = (mx + max(proj) * ux, my + max(proj) * uy)
    near, tip = (e0, e1) if math.dist(e0, body_ref) < math.dist(e1, body_ref) else (e1, e0)
    return near, tip


def erase_blade(img: Image.Image, near, tip, radius: float = 9.0) -> None:
    d = (tip[0] - near[0], tip[1] - near[1])
    n = math.hypot(*d) or 1.0
    a = (near[0] + d[0] / n * 6, near[1] + d[1] / n * 6)
    px = img.load()
    for y in range(max(0, int(min(a[1], tip[1]) - radius)), min(CELL, int(max(a[1], tip[1]) + radius) + 1)):
        for x in range(max(0, int(min(a[0], tip[0]) - radius)), min(CELL, int(max(a[0], tip[0]) + radius) + 1)):
            if px[x, y][3] > 0 and dist_to_segment((x, y), a, tip) <= radius:
                px[x, y] = (0, 0, 0, 0)


def blade_entry(near, tip, level, front, flame, sparks, seed, trail=None):
    d = (tip[0] - near[0], tip[1] - near[1])
    length = math.hypot(*d)
    ang = math.degrees(math.atan2(-d[1], d[0]))
    ux, uy = d[0] / length, d[1] / length
    hilt = [near[0] - ux * GUARD_PX, near[1] - uy * GUARD_PX]
    e = {"hilt": hilt, "angle": ang, "scale": max(0.4, length / LEN_PX), "front": front, "level": level, "flame": flame, "sparks": sparks, "seed": seed}
    if trail:
        e.update({"trail_on": True, "trail_from": trail[0], "trail_to": ang})
    return e


def plan() -> None:
    atlas = Image.open(ATLAS).convert("RGBA")
    (HERE / "bodies").mkdir(exist_ok=True)
    frames, bodies = [], []
    # F0 (cell 0) and F1 (cell 7): dark blade, no heat.
    for idx, region, ref in ((0, (290, 100, 500, 350), (296, 342)), (7, (270, 330, 512, 500), (290, 385))):
        body = bf.cell_of(atlas, idx)
        near, tip = find_blade(body, region, ref)
        erase_blade(body, near, tip)
        bodies.append(body)
        frames.append(blade_entry(near, tip, 0.0, 0.0, 0.0, 0.0, 2000 + len(frames)))
    # F2-F8: lunge body, blade held level at the chest.
    base6 = bf.cell_of(atlas, 6)
    bf.erase(base6, 292, 150, 512, 430)
    bf.erase(base6, 236, 314, 304, 366)
    for i, (hs, front, level, flame, sparks, lift) in enumerate(WIPE):
        bodies.append(base6.copy())
        frames.append({"hilt": list(MAIN_HAND), "angle": 4.0, "scale": 1.0, "front": front, "level": level, "flame": flame, "sparks": sparks, "seed": 2002 + i})
    # F9-F11: the telegraph poses (cells 3, 5, 4), blade up and back, blazing.
    for k, (idx, flame, sparks, trail) in enumerate(((3, 1.3, 0.8, (8.0,)), (5, 1.1, 0.6, None), (4, 0.9, 0.4, None))):
        body = bf.cell_of(atlas, idx)
        near, tip = find_blade(body, (0, 100, 200, 345), (190, 320))
        erase_blade(body, near, tip)
        bodies.append(body)
        frames.append(blade_entry(near, tip, 1.0, 1.0, flame, sparks, 2009 + k, trail))
    for i, b in enumerate(bodies):
        b.save(HERE / "bodies" / f"b{i:02d}.png")
    (HERE / "plan.json").write_text(json.dumps({"frames": frames}, indent=1))
    print("plan:", len(frames), "frames")
    for i, f in enumerate(frames):
        print(i, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in f.items() if k in ("angle", "scale", "front", "level")}, [round(c) for c in f["hilt"]])


def snap(px):
    r, g, b = px[:3]
    return (*min(PAL, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2), 255)


def process_layer(raw: Image.Image, level: float, pal=None, hot_colors=None, glow_rgb=(255, 130, 28)):
    """128px 3D layer -> palette-snapped 512px layer with a dark outline on the solid (non-fire) parts + a stepped orange glow."""
    pal = pal or PAL
    hot_colors = hot_colors or FIRE_PAL
    raw = raw.convert("RGBA")
    w, h = raw.size
    src = raw.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()
    hot = Image.new("L", (w, h), 0)
    hp = hot.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] > 127:
                r0, g0, b0 = src[x, y][:3]
                c = (*min(pal, key=lambda q: (q[0] - r0) ** 2 + (q[1] - g0) ** 2 + (q[2] - b0) ** 2), 255)
                dst[x, y] = c
                if c[:3] in hot_colors:
                    hp[x, y] = 255
    solid = [[dst[x, y][3] > 0 and hp[x, y] == 0 for x in range(w)] for y in range(h)]   # snapshot: new outline pixels must not spread
    for y in range(h):
        for x in range(w):
            if dst[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and solid[ny][nx]:
                        dst[x, y] = bf.OUTLINE
                        break
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if level > 0.3:
        gp = glow.load()
        radius = 6
        steps = ((2.0, 90), (3.5, 60), (5.0, 38), (6.5, 20))   # (max distance, alpha): stepped, round halo
        for y in range(h):
            for x in range(w):
                if hp[x, y] == 0:
                    continue
                for dy in range(-radius, radius + 1):
                    for dx in range(-radius, radius + 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and dst[nx, ny][3] == 0:
                            d = math.hypot(dx, dy)
                            for dmax, alpha in steps:
                                if d <= dmax:
                                    a = int(alpha * level)
                                    if gp[nx, ny][3] < a:
                                        gp[nx, ny] = (glow_rgb[0], min(255, glow_rgb[1] + int(d * 8)), glow_rgb[2], a)
                                    break
    return out.resize((w * 4, h * 4), Image.NEAREST), glow.resize((w * 4, h * 4), Image.NEAREST)


def compose() -> None:
    plan_data = json.loads((HERE / "plan.json").read_text())["frames"]
    out_dir = HERE / "out"
    (out_dir / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for i, fr in enumerate(plan_data):
        body = Image.open(HERE / "bodies" / f"b{i:02d}.png").convert("RGBA")
        layer, glow = process_layer(Image.open(HERE / "weapon" / f"w{i:02d}.png"), float(fr["level"]))
        f = body.copy()
        f.alpha_composite(glow)
        f.alpha_composite(layer)
        if 2 <= i <= 8:
            hs, front, level, flame, sparks, lift = WIPE[i - 2]
            d = (math.cos(math.radians(4.0)), -math.sin(math.radians(4.0)))
            reach = GUARD_PX + max(hs, 0.0) * LEN_PX
            hand = (MAIN_HAND[0] + d[0] * reach + 6 + min(hs, 0.0) * 120, MAIN_HAND[1] + d[1] * reach + 6 + lift)
            bf.draw_arm(f, MAIN_SHOULDER, MAIN_HAND, glow=0.0, min_len=62.0, fist=True)
            bf.draw_arm(f, WIPE_SHOULDER, hand, glow=level)
        frames.append(f)
        f.save(out_dir / "frames" / f"f{i:02d}.png")
    sheet = Image.new("RGBA", (4 * CELL, 3 * CELL), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, ((i % 4) * CELL, (i // 4) * CELL))
    sheet.save(out_dir / "sheet.png")
    if OLD_ATLAS.exists():
        old = Image.open(OLD_ATLAS).convert("RGBA")
        crop = (20, 80, 500, 500)
        tw, th = crop[2] - crop[0], crop[3] - crop[1]
        cmp = Image.new("RGBA", (tw * 6, th * 4), (60, 60, 72, 255))
        for i in range(12):
            for k, im in enumerate((old.crop(((i % 4) * CELL, (i // 4) * CELL, (i % 4) * CELL + CELL, (i // 4) * CELL + CELL)), frames[i])):
                cmp.alpha_composite(im.crop(crop), (((i % 3) * 2 + k) * tw, (i // 3) * th))
        cmp.convert("RGB").resize((cmp.width // 2, cmp.height // 2), Image.NEAREST).save(out_dir / "compare_old_vs_hybrid.png")
    print("composed", len(frames))


if __name__ == "__main__":
    {"plan": plan, "compose": compose}[sys.argv[1]]()
