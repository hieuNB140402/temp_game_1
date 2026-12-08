#!/usr/bin/env python3
"""Dark Fantasy Pixel Art generator for Blade Pulse (6-pose sprites, icons & 9:16 BGs)."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

POSES = ("idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated")
OUTLINE = (12, 11, 18, 255)

UNIT_STYLES: Dict[str, Dict] = {
    "hero_ronin": {
        "facing": 1, "scale": 1.0, "cloak": (46, 32, 44), "armor": (98, 108, 126),
        "accent": (188, 44, 62), "glow": (255, 192, 88), "helm": "kasa", "weapon": "katana",
    },
    "hero_kunoichi": {
        "facing": 1, "scale": 0.94, "cloak": (28, 30, 56), "armor": (70, 78, 112),
        "accent": (68, 198, 224), "glow": (118, 245, 255), "helm": "hood", "weapon": "daggers",
    },
    "hero_vanguard": {
        "facing": 1, "scale": 1.12, "cloak": (68, 50, 38), "armor": (124, 130, 144),
        "accent": (218, 168, 72), "glow": (255, 228, 128), "helm": "greathelm", "weapon": "mace_shield",
    },
    "enemy_hollow_footman": {
        "facing": -1, "scale": 0.98, "cloak": (42, 40, 48), "armor": (96, 90, 86),
        "accent": (132, 44, 50), "glow": (228, 88, 92), "helm": "cracked_helm", "weapon": "broadsword",
    },
    "enemy_plague_acolyte": {
        "facing": -1, "scale": 0.98, "cloak": (36, 58, 48), "armor": (66, 78, 72),
        "accent": (72, 182, 132), "glow": (118, 255, 178), "helm": "beak_hood", "weapon": "staff",
    },
    "enemy_crypt_hound": {
        "facing": -1, "scale": 0.94, "cloak": (48, 36, 44), "armor": (82, 72, 78),
        "accent": (178, 56, 70), "glow": (255, 104, 92), "helm": "beast", "weapon": "claws",
    },
    "enemy_iron_flagellant": {
        "facing": -1, "scale": 1.06, "cloak": (62, 28, 34), "armor": (104, 94, 92),
        "accent": (170, 36, 48), "glow": (255, 86, 76), "helm": "iron_cage", "weapon": "flail",
    },
    "enemy_obsidian_arbalest": {
        "facing": -1, "scale": 1.0, "cloak": (34, 34, 52), "armor": (66, 70, 96),
        "accent": (152, 88, 218), "glow": (200, 135, 255), "helm": "hood", "weapon": "crossbow",
    },
    "enemy_choir_inquisitor": {
        "facing": -1, "scale": 1.15, "cloak": (82, 24, 38), "armor": (126, 98, 68),
        "accent": (216, 166, 68), "glow": (255, 124, 72), "helm": "mitre", "weapon": "censer_halberd",
    },
    "enemy_cathedral_warden": {
        "facing": -1, "scale": 1.20, "cloak": (76, 28, 58), "armor": (118, 94, 70),
        "accent": (182, 68, 218), "glow": (255, 210, 108), "helm": "horned_crown", "weapon": "halberd",
    },
}


def _c(rgb: Tuple[int, int, int], mul: float = 1.0, a: int = 255) -> Tuple[int, int, int, int]:
    return (max(0, min(255, int(rgb[0] * mul))), max(0, min(255, int(rgb[1] * mul))), max(0, min(255, int(rgb[2] * mul))), a)


def _add_pixel_outline(img: Image.Image) -> Image.Image:
    arr = np.array(img)
    opaque = arr[:, :, 3] > 20
    dilated = ndimage.binary_dilation(opaque, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool))
    arr[dilated & (~opaque)] = OUTLINE
    return Image.fromarray(arr, mode="RGBA")


def _rot_pt(px: float, py: float, cx: float, cy: float, deg: float) -> Tuple[float, float]:
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    dx, dy = px - cx, py - cy
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def _draw_glint(d: ImageDraw.ImageDraw, x: float, y: float, r: int, col: Tuple[int, int, int, int]) -> None:
    d.line([(x - r, y), (x + r, y)], fill=col, width=1)
    d.line([(x, y - r), (x, y + r)], fill=col, width=1)
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 255, 255, 255))


def _draw_weapon(d: ImageDraw.ImageDraw, kind: str, hx: float, hy: float, ang_deg: float, sc: float, f: int, st: Dict) -> Tuple[float, float]:
    wpn_len = (34 if kind in ("halberd", "censer_halberd", "staff") else 26) * sc
    rad = math.radians(ang_deg)
    tx = hx + math.cos(rad) * wpn_len * f
    ty = hy + math.sin(rad) * wpn_len
    d.line([(hx, hy), (tx, ty)], fill=(218, 226, 238, 255), width=max(2, int(3 * sc)))
    d.line([(hx, hy), (tx, ty)], fill=_c(st["glow"], 1.0), width=1)
    # Crossguard
    px, py = -math.sin(rad) * 4 * sc, math.cos(rad) * 4 * sc * f
    d.line([(hx + 4 * math.cos(rad) * f - px, hy + 4 * math.sin(rad) - py), (hx + 4 * math.cos(rad) * f + px, hy + 4 * math.sin(rad) + py)], fill=_c(st["accent"], 1.2), width=2)

    if kind in ("halberd", "censer_halberd"):
        ax = tx - math.cos(rad) * 6 * f
        ay = ty - math.sin(rad) * 6
        d.polygon([(ax, ay), (tx + 2 * f, ty - 5), (tx + 5 * f, ty + 3), (ax - 2 * f, ay + 6)], fill=(196, 206, 222, 255))
    elif kind == "flail":
        d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=(140, 144, 156, 255))
    elif kind == "crossbow":
        d.line([(tx - 4 * f, ty - 7), (tx - 4 * f, ty + 7)], fill=_c(st["accent"], 1.1), width=2)
    elif kind == "staff":
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=_c(st["glow"], 1.0))
    elif kind == "mace_shield":
        d.rectangle([hx + 1 * f - 4, hy - 8, hx + 1 * f + 4, hy + 8], fill=_c(st["armor"], 1.1), outline=_c(st["accent"], 1.2))
    return tx, ty


def render_unit_pixel(unit_id: str, pose: str, out_size: int = 512) -> Image.Image:
    g = 128
    img = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    st = UNIT_STYLES.get(unit_id, UNIT_STYLES["enemy_hollow_footman"])
    f = st["facing"]
    sc = st["scale"]
    foot_y = g - 7

    if pose == "defeated":
        cx = g * 0.5 - 4 * f
        yg = foot_y - 4
        d.polygon([(cx - 28 * f, yg - 8), (cx + 20 * f, yg - 6), (cx + 24 * f, yg + 2), (cx - 30 * f, yg + 2)], fill=_c(st["cloak"], 0.72))
        d.rectangle([cx - 18, yg - 12, cx + 10, yg - 3], fill=_c(st["armor"], 0.78))
        d.ellipse([cx + 9 * f - 6, yg - 13, cx + 9 * f + 6, yg - 2], fill=_c(st["armor"], 0.68))
        d.line([(cx - 20 * f, yg + 1), (cx + 28 * f, yg + 1)], fill=(195, 202, 214, 255), width=2)
        return _add_pixel_outline(img).resize((out_size, out_size), Image.Resampling.NEAREST)

    cfg = {
        "idle":        {"lean": 0,   "cx": 62, "drop": 0,  "stride": 10, "arm_deg": -15,  "wpn_deg": -22},
        "telegraph":   {"lean": -18, "cx": 54, "drop": 6,  "stride": 12, "arm_deg": -128, "wpn_deg": -145},
        "strike":      {"lean": 22,  "cx": 60, "drop": 5,  "stride": 17, "arm_deg": 6,    "wpn_deg": 2},
        "parry_dodge": {"lean": -12, "cx": 56, "drop": 7,  "stride": 11, "arm_deg": -52,  "wpn_deg": -82},
        "hurt":        {"lean": -24, "cx": 52, "drop": 3,  "stride": 8,  "arm_deg": 38,   "wpn_deg": 58},
    }[pose]

    cx = 64.0 + (cfg["cx"] - 64.0) * f
    hip_y = foot_y - 26 * sc + cfg["drop"]
    sh_y = hip_y - 24 * sc
    head_y = sh_y - 6.5 * sc  # connected firmly to collar
    lean = cfg["lean"] * f

    def p(dx: float, dy_abs: float) -> Tuple[float, float]:
        return _rot_pt(cx + dx * f * sc, dy_abs, cx, foot_y, lean)

    # Billowing Cloak
    billow = 13 if pose in ("telegraph", "strike") else 5
    d.polygon([p(-4, sh_y - 2), p(-18 - billow, hip_y + 10 * sc), p(-12, foot_y - 2), p(2, hip_y)], fill=_c(st["cloak"], 0.94))

    # Articulated Legs & Boots
    stride = cfg["stride"]
    hip_pt = p(0, hip_y)
    bf = (cx - stride * f * sc, foot_y)
    ff = (cx + stride * f * sc, foot_y)
    d.line([hip_pt, bf], fill=_c(st["armor"], 0.72), width=max(4, int(6 * sc)))
    d.line([hip_pt, ff], fill=_c(st["armor"], 0.96), width=max(4, int(6 * sc)))
    d.rectangle([min(bf[0] - 4, bf[0] + 5 * f), bf[1] - 4, max(bf[0] - 4, bf[0] + 5 * f), bf[1]], fill=_c(st["cloak"], 0.85))
    d.rectangle([min(ff[0] - 4, ff[0] + 6 * f), ff[1] - 4, max(ff[0] - 4, ff[0] + 6 * f), ff[1]], fill=_c(st["cloak"], 1.0))

    # Armored Torso + Gorget Collar + Sash
    d.polygon([p(-8, sh_y), p(9, sh_y), p(7, hip_y + 3), p(-7, hip_y + 3)], fill=_c(st["armor"], 1.0))
    d.polygon([p(-6, sh_y + 2), p(2, sh_y + 2), p(1, hip_y - 2), p(-5, hip_y - 2)], fill=_c(st["armor"], 1.24))
    d.polygon([p(-7, hip_y - 4), p(7, hip_y - 3), p(6, hip_y + 3), p(-7, hip_y + 2)], fill=_c(st["accent"], 1.05))
    # Gorget collar connecting head to chest
    cx_col, cy_col = p(0, sh_y - 1)
    d.rectangle([cx_col - 6 * sc, cy_col - 3, cx_col + 6 * sc, cy_col + 3], fill=_c(st["cloak"], 1.1))

    # Pauldrons (layered shoulder armor)
    for sx in (-8, 7):
        px, py = p(sx, sh_y + 2)
        d.ellipse([px - 5 * sc, py - 4 * sc, px + 5 * sc, py + 4 * sc], fill=_c(st["armor"], 1.15))

    # Head & Distinctive Dark Fantasy Headgear
    hx, hy = p(1, head_y)
    hr = 6.5 * sc
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=_c(st["armor"], 0.88))
    helm = st["helm"]
    if helm == "kasa":
        d.polygon([(hx - 15 * sc, hy - 1), (hx + 15 * sc, hy - 1), (hx, hy - 11 * sc)], fill=_c(st["cloak"], 1.18))
    elif helm == "horned_crown":
        d.polygon([(hx - 4, hy - 4), (hx - 10, hy - 17), (hx - 1, hy - 6)], fill=_c(st["accent"], 1.2))
        d.polygon([(hx + 4, hy - 4), (hx + 10, hy - 17), (hx + 1, hy - 6)], fill=_c(st["accent"], 1.2))
    elif helm == "mitre":
        d.polygon([(hx - 5, hy - 3), (hx + 5, hy - 3), (hx, hy - 16)], fill=_c(st["accent"], 1.15))
    elif helm in ("hood", "beak_hood"):
        d.polygon([(hx - 8 * sc, hy + 4), (hx - 1 * f, hy - 9 * sc), (hx + 7 * sc, hy + 1)], fill=_c(st["cloak"], 1.15))
        if helm == "beak_hood":
            d.polygon([(hx + 4 * f, hy - 1), (hx + 12 * f, hy + 2), (hx + 4 * f, hy + 3)], fill=(186, 178, 160, 255))
    elif helm == "beast":
        d.polygon([(hx + 4 * f, hy - 2), (hx + 11 * f, hy + 1), (hx + 3 * f, hy + 4)], fill=_c(st["armor"], 1.1))
        d.polygon([(hx - 3 * f, hy - 5), (hx - 6 * f, hy - 12), (hx, hy - 6)], fill=_c(st["accent"], 1.1))

    # Glowing Eye
    ex = hx + 3 * f * sc
    d.rectangle([ex - 1, hy - 1, ex + 1, hy + 1], fill=_c(st["glow"], 1.0))

    # Arm + Weapon
    sh_pt = p(5, sh_y + 3)
    arm_ang = cfg["arm_deg"]
    hand_x = sh_pt[0] + math.cos(math.radians(arm_ang)) * 12 * sc * f
    hand_y = sh_pt[1] + math.sin(math.radians(arm_ang)) * 12 * sc
    d.line([sh_pt, (hand_x, hand_y)], fill=_c(st["armor"], 1.12), width=max(3, int(4 * sc)))
    tx, ty = _draw_weapon(d, st["weapon"], hand_x, hand_y, cfg["wpn_deg"], sc, f, st)

    # Pose-specific VFX overlays
    if pose == "telegraph":
        _draw_glint(d, max(8, min(g - 8, tx)), max(8, min(g - 8, ty)), 7, _c(st["glow"], 1.0))
    elif pose == "strike":
        arc_cx = cx + 18 * f * sc
        arc_cy = sh_y + 6
        pts_o, pts_i = [], []
        for deg in range(-65, 75, 15):
            r = math.radians(deg)
            pts_o.append((min(g - 4, max(4, arc_cx + math.cos(r) * 22 * f)), arc_cy + math.sin(r) * 24))
            pts_i.append((min(g - 4, max(4, arc_cx + math.cos(r) * 14 * f)), arc_cy + math.sin(r) * 18))
        d.polygon(pts_o + list(reversed(pts_i)), fill=_c(st["glow"], 1.0, 225))
        d.line(pts_o, fill=(255, 255, 255, 255), width=2)
    elif pose == "parry_dodge":
        gx = cx + 18 * f * sc
        gy = sh_y + 6
        d.arc([gx - 10, gy - 16, gx + 10, gy + 16], -75 if f == 1 else 105, 75 if f == 1 else 255, fill=(102, 240, 255, 255), width=3)
        _draw_glint(d, gx + 4 * f, gy - 4, 5, (255, 235, 130, 255))
    elif pose == "hurt":
        _draw_glint(d, cx + 2 * f, sh_y + 4, 6, (255, 65, 75, 255))

    return _add_pixel_outline(img).resize((out_size, out_size), Image.Resampling.NEAREST)


def render_item_pixel(tmpl: Dict, out_size: int = 256) -> Image.Image:
    g = 64
    rarity = tmpl.get("baseRarity", "COMMON")
    slot = tmpl.get("slot", "WEAPON")
    rim = {"COMMON": (176, 188, 206), "RARE": (76, 156, 255), "EPIC": (198, 98, 255)}.get(rarity, (180, 180, 190))
    img = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    if slot == "WEAPON":
        d.line([(12, 52), (52, 12)], fill=(224, 232, 242, 255), width=5)
        d.line([(12, 52), (52, 12)], fill=_c(rim, 1.0), width=2)
        d.line([(16, 38), (26, 48)], fill=(205, 155, 72, 255), width=3)
    elif slot == "ARMOR":
        d.polygon([(16, 14), (48, 14), (52, 32), (44, 52), (20, 52), (12, 32)], fill=(82, 88, 108, 255))
        d.polygon([(22, 18), (42, 18), (40, 46), (24, 46)], fill=_c(rim, 0.85))
    elif slot == "RING":
        d.ellipse([14, 16, 50, 52], outline=(212, 178, 92, 255), width=6)
        d.rectangle([27, 10, 37, 20], fill=_c(rim, 1.0))
    else:
        d.polygon([(32, 10), (50, 32), (32, 54), (14, 32)], fill=(58, 52, 78, 255))
        d.rectangle([27, 27, 37, 37], fill=_c(rim, 1.0))
    return _add_pixel_outline(img).resize((out_size, out_size), Image.Resampling.NEAREST)


def pixelize_bg_image(src_path: Path, w: int = 1080, h: int = 1920) -> Image.Image:
    """Convert a portrait illustration into dithered Dark Fantasy Pixel Art (270x480 -> 1080x1920)."""
    gw, gh = 270, 480
    with Image.open(src_path) as im:
        src = im.convert("RGB")
        scale = max(gw / src.width, gh / src.height)
        nw, nh = int(round(src.width * scale)), int(round(src.height * scale))
        resized = src.resize((nw, nh), Image.Resampling.BILINEAR)
        cropped = resized.crop(((nw - gw) // 2, (nh - gh) // 2, (nw - gw) // 2 + gw, (nh - gh) // 2 + gh))
        quant = cropped.quantize(colors=42, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB")
        return quant.resize((w, h), Image.Resampling.NEAREST)


def render_pixel_bg_fallback(is_battle: bool, w: int = 1080, h: int = 1920) -> Image.Image:
    gw, gh = 270, 480
    img = Image.new("RGB", (gw, gh), (12, 11, 18))
    d = ImageDraw.Draw(img)
    for y in range(gh):
        t = y / float(gh)
        band = int((1.0 - t) * 28) if t < 0.56 else max(0, int(14 * (1.0 - (t - 0.56) / 0.3)))
        d.line([(0, y), (gw, y)], fill=(12 + band // 2, 11 + band // 2, 20 + band))
    d.ellipse([112, 36, 162, 86], fill=(225, 232, 245))
    d.ellipse([116, 40, 158, 82], fill=(16, 16, 26))
    for sx, top_y, sw in [(14, 44, 18), (54, 70, 14), (202, 68, 14), (236, 40, 18)]:
        d.rectangle([sx, top_y, sx + sw, 264], fill=(24, 24, 36))
    if is_battle:
        d.rectangle([0, 210, gw, 264], fill=(40, 38, 56))
        d.line([(0, 210), (gw, 210)], fill=(104, 112, 138), width=2)
    return img.resize((w, h), Image.Resampling.NEAREST)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Dark Fantasy Pixel Art PNGs for Blade Pulse.")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--assets-dir", default="assets")
    parser.add_argument("--home-src", default="")
    parser.add_argument("--battle-src", default="")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    assets_dir = Path(args.assets_dir)
    heroes = json.loads((data_dir / "heroes.json").read_text(encoding="utf-8")).get("heroes", [])
    enemies = json.loads((data_dir / "enemies.json").read_text(encoding="utf-8")).get("enemies", [])
    equip = json.loads((data_dir / "equipment.json").read_text(encoding="utf-8")).get("equipmentTemplates", [])

    for uid in [h["id"] for h in heroes] + [e["id"] for e in enemies]:
        for pose in POSES:
            out = assets_dir / "sprites" / "units" / uid / f"{pose}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            render_unit_pixel(uid, pose).save(out, "PNG", optimize=True)

    for tmpl in equip:
        out = assets_dir / "sprites" / "items" / f"{tmpl['id']}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        render_item_pixel(tmpl).save(out, "PNG", optimize=True)

    bg_dir = assets_dir / "sprites" / "backgrounds"
    bg_dir.mkdir(parents=True, exist_ok=True)
    home_src = Path(args.home_src) if args.home_src else None
    battle_src = Path(args.battle_src) if args.battle_src else None
    (pixelize_bg_image(home_src) if (home_src and home_src.exists()) else render_pixel_bg_fallback(False)).save(bg_dir / "bg_home.png", "PNG", optimize=True)
    (pixelize_bg_image(battle_src) if (battle_src and battle_src.exists()) else render_pixel_bg_fallback(True)).save(bg_dir / "bg_battle.png", "PNG", optimize=True)
    print("Pixel Art assets generated OK (60 unit poses, 16 icons, 2 BGs).")


if __name__ == "__main__":
    main()
