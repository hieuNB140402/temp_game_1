#!/usr/bin/env python3
"""Procedural Dark Fantasy 2D sprite, icon & arena backdrop generator for Blade Pulse.

Generates crisp, shaded, transparent RGBA PNGs (512x512 foot-anchored 6-pose sprites,
256x256 rarity-rimmed item icons, and fallback 1080x1920 arena backgrounds) so every
unit, item, and screen renders with authentic Dark Fantasy silhouettes even offline.
Never overwrites existing files unless --overwrite is passed.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter

POSES = ("idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated")

UNIT_STYLES: Dict[str, Dict] = {
    "hero_ronin": {
        "facing": 1, "scale": 1.0, "cloak": (48, 34, 44), "armor": (96, 104, 120),
        "accent": (186, 46, 62), "glow": (255, 190, 92), "helm": "kasa", "weapon": "katana",
    },
    "hero_kunoichi": {
        "facing": 1, "scale": 0.94, "cloak": (28, 30, 52), "armor": (68, 74, 102),
        "accent": (72, 200, 224), "glow": (110, 240, 255), "helm": "hood", "weapon": "daggers",
    },
    "hero_vanguard": {
        "facing": 1, "scale": 1.12, "cloak": (64, 48, 36), "armor": (122, 128, 138),
        "accent": (218, 168, 72), "glow": (255, 228, 130), "helm": "greathelm", "weapon": "mace_shield",
    },
    "enemy_hollow_footman": {
        "facing": -1, "scale": 0.98, "cloak": (42, 40, 48), "armor": (92, 86, 82),
        "accent": (128, 42, 48), "glow": (220, 90, 95), "helm": "cracked_helm", "weapon": "broadsword",
    },
    "enemy_plague_acolyte": {
        "facing": -1, "scale": 0.98, "cloak": (36, 54, 48), "armor": (64, 72, 68),
        "accent": (74, 178, 132), "glow": (115, 255, 178), "helm": "beak_hood", "weapon": "staff",
    },
    "enemy_crypt_hound": {
        "facing": -1, "scale": 0.92, "cloak": (46, 36, 44), "armor": (76, 68, 74),
        "accent": (175, 58, 72), "glow": (255, 105, 95), "helm": "beast", "weapon": "claws",
    },
    "enemy_iron_flagellant": {
        "facing": -1, "scale": 1.06, "cloak": (58, 28, 34), "armor": (98, 90, 88),
        "accent": (165, 36, 46), "glow": (255, 88, 78), "helm": "iron_cage", "weapon": "flail",
    },
    "enemy_obsidian_arbalest": {
        "facing": -1, "scale": 1.0, "cloak": (32, 34, 48), "armor": (60, 64, 86),
        "accent": (146, 86, 212), "glow": (195, 130, 255), "helm": "hood", "weapon": "crossbow",
    },
    "enemy_choir_inquisitor": {
        "facing": -1, "scale": 1.16, "cloak": (76, 24, 38), "armor": (118, 92, 64),
        "accent": (212, 162, 68), "glow": (255, 120, 75), "helm": "mitre", "weapon": "censer_halberd",
    },
    "enemy_cathedral_warden": {
        "facing": -1, "scale": 1.24, "cloak": (72, 28, 56), "armor": (112, 88, 66),
        "accent": (176, 68, 214), "glow": (255, 206, 108), "helm": "horned_crown", "weapon": "halberd",
    },
}


def _rot(pts: List[Tuple[float, float]], cx: float, cy: float, angle_deg: float) -> List[Tuple[float, float]]:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    out = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        out.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return out


def _shade(col: Tuple[int, int, int], factor: float, alpha: int = 255) -> Tuple[int, int, int, int]:
    return (
        max(0, min(255, int(col[0] * factor))),
        max(0, min(255, int(col[1] * factor))),
        max(0, min(255, int(col[2] * factor))),
        alpha,
    )


def render_unit_pose(unit_id: str, pose: str, size: int = 512) -> Image.Image:
    st = UNIT_STYLES.get(unit_id, UNIT_STYLES["enemy_hollow_footman"])
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    f = st["facing"]
    sc = st["scale"]
    cx = size * 0.5
    foot_y = size - 28.0

    # Pose kinematics
    lean = {"idle": 0, "telegraph": -14, "strike": 20, "parry_dodge": -10, "hurt": -18, "defeated": -68}[pose]
    drop = {"idle": 0, "telegraph": 10, "strike": 8, "parry_dodge": 14, "hurt": 6, "defeated": 88}[pose]
    wpn_ang = {"idle": -12, "telegraph": -62, "strike": 48, "parry_dodge": 28, "hurt": -32, "defeated": 72}[pose]
    shift_x = {"idle": 0, "telegraph": -16, "strike": 28, "parry_dodge": -14, "hurt": -22, "defeated": -10}[pose] * f

    body_cx = cx + shift_x
    hip_y = foot_y - 105 * sc + drop
    sh_y = hip_y - 98 * sc
    head_y = sh_y - 42 * sc

    def tx(dx: float, dy: float) -> Tuple[float, float]:
        pts = _rot([(body_cx + dx * f * sc, dy)], body_cx, foot_y, lean * f)
        return pts[0]

    # Cloak / cape
    cloak_pts = [
        tx(-18, sh_y - 6),
        tx(-68 - (14 if pose in ("strike", "telegraph") else 0), hip_y + 42 * sc),
        tx(-36, foot_y - 12),
        tx(12, hip_y + 20 * sc),
    ]
    draw.polygon(cloak_pts, fill=_shade(st["cloak"], 0.92), outline=_shade(st["cloak"], 0.45))

    # Legs (unless defeated)
    if pose == "defeated":
        draw.polygon([tx(-42, foot_y - 36), tx(24, foot_y - 26), tx(38, foot_y), tx(-34, foot_y)], fill=_shade(st["armor"], 0.65))
    else:
        draw.polygon([tx(-22, hip_y), tx(-6, hip_y), tx(-18, foot_y), tx(-36, foot_y)], fill=_shade(st["armor"], 0.72), outline=(18, 16, 24, 255))
        draw.polygon([tx(6, hip_y), tx(24, hip_y), tx(32, foot_y), tx(12, foot_y)], fill=_shade(st["armor"], 0.88), outline=(18, 16, 24, 255))

    # Torso armor + sash
    torso = [tx(-30, sh_y), tx(32, sh_y), tx(24, hip_y + 8), tx(-26, hip_y + 8)]
    draw.polygon(torso, fill=_shade(st["armor"], 1.0), outline=(20, 18, 26, 255))
    sash = [tx(-28, hip_y - 18), tx(26, hip_y - 14), tx(22, hip_y + 10), tx(-26, hip_y + 6)]
    draw.polygon(sash, fill=_shade(st["accent"], 1.0))

    # Pauldrons
    for side in (-1, 1):
        px, py = tx(side * 34, sh_y + 6)
        r = 22 * sc
        draw.ellipse([px - r, py - r * 0.7, px + r, py + r * 0.7], fill=_shade(st["armor"], 1.12), outline=(22, 20, 30, 255))

    # Head & Helmet
    hx, hy = tx(4, head_y)
    hr = 26 * sc
    draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=_shade(st["armor"], 0.85), outline=(18, 16, 24, 255))
    helm = st["helm"]
    if helm == "kasa":
        draw.polygon([(hx - 54 * sc, hy - 8 * sc), (hx + 54 * sc, hy - 8 * sc), (hx, hy - 42 * sc)], fill=_shade(st["cloak"], 1.1), outline=(20, 18, 28, 255))
    elif helm == "horned_crown":
        draw.polygon([(hx - 18 * sc, hy - 18 * sc), (hx - 34 * sc, hy - 62 * sc), (hx - 6 * sc, hy - 26 * sc)], fill=_shade(st["accent"], 1.15))
        draw.polygon([(hx + 18 * sc, hy - 18 * sc), (hx + 34 * sc, hy - 62 * sc), (hx + 6 * sc, hy - 26 * sc)], fill=_shade(st["accent"], 1.15))
    elif helm == "mitre":
        draw.polygon([(hx - 20 * sc, hy - 12 * sc), (hx + 20 * sc, hy - 12 * sc), (hx, hy - 66 * sc)], fill=_shade(st["accent"], 1.05), outline=(24, 18, 26, 255))
    elif helm in ("hood", "beak_hood"):
        draw.polygon([(hx - 28 * sc, hy + 14 * sc), (hx - 4 * sc * f, hy - 34 * sc), (hx + 24 * sc, hy + 6 * sc)], fill=_shade(st["cloak"], 1.08))

    # Glowing eyes
    ex = hx + 11 * f * sc
    ey = hy - 2 * sc
    draw.ellipse([ex - 5, ey - 3, ex + 5, ey + 3], fill=_shade(st["glow"], 1.0))

    # Weapon
    wx, wy = tx(26, sh_y + 28)
    wpn_len = 158 * sc if st["weapon"] in ("halberd", "censer_halberd", "staff") else 128 * sc
    tip_x = wx + math.cos(math.radians(wpn_ang)) * wpn_len * f
    tip_y = wy + math.sin(math.radians(wpn_ang)) * wpn_len
    draw.line([(wx, wy), (tip_x, tip_y)], fill=(215, 222, 232, 255), width=max(5, int(8 * sc)))
    draw.line([(wx, wy), (tip_x, tip_y)], fill=_shade(st["glow"], 0.9, 190), width=max(2, int(3 * sc)))
    if st["weapon"] == "mace_shield":
        sx, sy = tx(42, sh_y + 42)
        draw.rounded_rectangle([sx - 18 * sc, sy - 42 * sc, sx + 18 * sc, sy + 42 * sc], radius=8, fill=_shade(st["armor"], 1.05), outline=_shade(st["accent"], 1.1), width=3)

    # Subtle moonlit rim aura on strike / telegraph
    if pose in ("telegraph", "strike"):
        glow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer, "RGBA")
        gd.ellipse([tip_x - 24, tip_y - 24, tip_x + 24, tip_y + 24], fill=_shade(st["glow"], 1.0, 120))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(10))
        img = Image.alpha_composite(img, glow_layer)

    return img


def render_item_icon(tmpl: Dict, size: int = 256) -> Image.Image:
    rarity = tmpl.get("baseRarity", "COMMON")
    slot = tmpl.get("slot", "WEAPON")
    rim_map = {
        "COMMON": (172, 182, 198),
        "RARE": (76, 152, 255),
        "EPIC": (196, 98, 255),
    }
    rim = rim_map.get(rarity, (180, 180, 190))
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = size // 2, size // 2

    # Soft inner rarity glow
    d.ellipse([36, 36, size - 36, size - 36], fill=(rim[0], rim[1], rim[2], 42))
    if slot == "WEAPON":
        d.line([(54, size - 54), (size - 48, 48)], fill=(224, 230, 240, 255), width=18)
        d.line([(54, size - 54), (size - 48, 48)], fill=(rim[0], rim[1], rim[2], 220), width=6)
        d.line([(68, size - 98), (112, size - 54)], fill=(195, 150, 75, 255), width=12)
    elif slot == "ARMOR":
        d.polygon([(64, 62), (192, 62), (206, 130), (174, 206), (82, 206), (50, 130)], fill=(78, 84, 102, 255), outline=(rim[0], rim[1], rim[2], 255), width=6)
    elif slot == "RING":
        d.ellipse([54, 54, size - 54, size - 54], outline=(205, 175, 96, 255), width=22)
        d.ellipse([cx - 22, 38, cx + 22, 82], fill=(rim[0], rim[1], rim[2], 255), outline=(255, 255, 255, 220), width=3)
    else:  # TALISMAN
        d.polygon([(cx, 38), (size - 52, cy), (cx, size - 38), (52, cy)], fill=(54, 48, 72, 255), outline=(rim[0], rim[1], rim[2], 255), width=8)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(rim[0], rim[1], rim[2], 255))
    return img


def render_battle_bg(w: int = 1080, h: int = 1920) -> Image.Image:
    img = Image.new("RGB", (w, h), (14, 13, 22))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / float(h)
        if t < 0.52:
            c = (int(18 + 18 * (1 - t)), int(18 + 20 * (1 - t)), int(30 + 30 * (1 - t)))
        else:
            fade = max(0.0, 1.0 - (t - 0.52) / 0.35)
            c = (int(14 * fade + 10), int(13 * fade + 9), int(20 * fade + 15))
        d.line([(0, y), (w, y)], fill=c)
    # Eclipsed moon
    d.ellipse([440, 140, 640, 340], fill=(220, 226, 240))
    d.ellipse([452, 152, 628, 328], fill=(16, 16, 26))
    # Cathedral gothic pillars & bridge floor
    for px in (70, 240, 780, 950):
        d.rectangle([px, 120, px + 56, 920], fill=(24, 24, 36))
    d.polygon([(0, 840), (w, 840), (w, 1056), (0, 1056)], fill=(38, 36, 52))
    d.line([(0, 840), (w, 840)], fill=(96, 102, 128), width=4)
    return img


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local Dark Fantasy PNGs for Blade Pulse.")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--assets-dir", default="assets")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    assets_dir = Path(args.assets_dir)

    heroes = json.loads((data_dir / "heroes.json").read_text(encoding="utf-8")).get("heroes", [])
    enemies = json.loads((data_dir / "enemies.json").read_text(encoding="utf-8")).get("enemies", [])
    equip = json.loads((data_dir / "equipment.json").read_text(encoding="utf-8")).get("equipmentTemplates", [])

    for uid in [h["id"] for h in heroes] + [e["id"] for e in enemies]:
        for pose in POSES:
            out = assets_dir / "sprites" / "units" / uid / f"{pose}.png"
            if args.overwrite or not out.exists():
                out.parent.mkdir(parents=True, exist_ok=True)
                render_unit_pose(uid, pose).save(out, "PNG", optimize=True)

    for tmpl in equip:
        out = assets_dir / "sprites" / "items" / f"{tmpl['id']}.png"
        if args.overwrite or not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            render_item_icon(tmpl).save(out, "PNG", optimize=True)

    for bg_name in ("bg_home.png", "bg_battle.png"):
        out = assets_dir / "sprites" / "backgrounds" / bg_name
        if args.overwrite or not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            render_battle_bg().save(out, "PNG", optimize=True)

    print("Local Dark Fantasy sprites & icons generated OK.")


if __name__ == "__main__":
    main()
