#!/usr/bin/env python3
"""
Pixel-exact 2D skeletal rig splitter, occluded-area inpainter, atlas packer,
and Godot 4 exporter for the 64x64 pixel-art chibi samurai sprite.
"""

from __future__ import annotations

import json
import math
import os
import shutil
from collections import OrderedDict
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
SOURCE_PATH = r"C:/Users/nbhie/.gemini/antigravity/brain/c41dd763-9f1e-488e-9307-ac4f75771bf8/.user_uploaded/media_1797686004896_ece800ef.png"

OUT_SOURCE = os.path.join(PROJECT_DIR, "source")
OUT_PARTS = os.path.join(PROJECT_DIR, "parts")
OUT_TRIMMED = os.path.join(PROJECT_DIR, "parts_trimmed")
OUT_GODOT = os.path.join(PROJECT_DIR, "godot")
OUT_PREVIEW = os.path.join(PROJECT_DIR, "preview")

for d in (OUT_SOURCE, OUT_PARTS, OUT_TRIMMED, OUT_GODOT, OUT_PREVIEW):
    os.makedirs(d, exist_ok=True)


# ---------------------------------------------------------------------------
# Color Palette (sampled directly from the source 64x64 sprite!)
# ---------------------------------------------------------------------------
def hx(h: str, a: int = 255) -> Tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


T = (0, 0, 0, 0)

# Outlines (cool dark indigo/plum blacks used in sprite)
OL_DARK = hx("#0c0b12")
OL = hx("#100d17")
OL_WARM = hx("#1a131c")
OL_DEEP = hx("#14101b")
OL_NAVY = hx("#0e111d")

# Hair / Ponytail
HAIR_HI = hx("#453237")
HAIR_MID = hx("#3b2529")
HAIR_SH = hx("#2b1d23")
HAIR_DARK = hx("#201721")
HAIR_TIE = hx("#6b2126")

# Kabuto steel
STEEL_HI = hx("#58535d")
STEEL_MID = hx("#3e363d")
STEEL_SH = hx("#2b2427")

# Red armor (lacquered lamellar)
RED_HI = hx("#e76556")
RED_BR = hx("#ce5a4d")
RED_MID = hx("#a6393a")
RED_BASE = hx("#8a2c2e")
RED_SH = hx("#742125")
RED_DK = hx("#5c1f25")
RED_V_DK = hx("#411b24")

# Gold / brass trim
GOLD_HI = hx("#eeca7d")
GOLD_MID = hx("#dda85d")
GOLD_SH = hx("#ba8949")
GOLD_DK = hx("#895534")

# Dark cloth (sleeve / hakama / tabi)
CL_HI = hx("#41404d")
CL_MID = hx("#343139")
CL_SH = hx("#252529")
CL_DK = hx("#202127")
CL_V_DK = hx("#131420")

# Obi / belt warm charcoal-brown
OBI_HI = hx("#725c53")
OBI_MID = hx("#4a3539")
OBI_SH = hx("#2b2427")

# Skin (neck / behind hands)
SKIN_HI = hx("#fcd6b2")
SKIN_MID = hx("#f8cba4")
SKIN_SH = hx("#d89472")

# Scabbard (saya)
SAYA_HI = hx("#4d4a55")
SAYA_MID = hx("#343139")
SAYA_SH = hx("#202127")
SAYA_DK = hx("#131420")

# Katana blade & hilt (tsuka)
BLADE_HI = hx("#e3e7ec")
BLADE_MID = hx("#b7bcc1")
BLADE_SH = hx("#7b8089")
BLADE_DK = hx("#4c5059")
TSUKA_MID = hx("#4c3c31")
TSUKA_HI = hx("#896448")
TSUKA_SH = hx("#2b2427")


# ---------------------------------------------------------------------------
# Rig Definition (21 parts)
# Coordinates in 64x64 source space (pixel centers at x+0.5, y+0.5)
# Ground-center root origin between feet: (35.5, 61.5)
# ---------------------------------------------------------------------------
ROOT_ORIGIN = (35.5, 61.5)


@dataclass
class BoneSpec:
    name: str
    parent: Optional[str]
    pivot: Tuple[float, float]  # global pivot in 64x64 source px
    z_index: int
    side: str = "center"  # center | right (viewer left) | left (viewer right)
    note: str = ""
    bone_length: float = 6.0
    bone_angle_deg: float = 0.0
    drawn_z_index: Optional[int] = None


# Draw order goes from back (-20) to front (+20)
BONE_SPECS: List[BoneSpec] = [
    BoneSpec("root", None, ROOT_ORIGIN, 0, "center", "Ground anchor between feet", 0.0, 0.0),
    BoneSpec("pelvis", "root", (36.5, 42.5), 5, "center", "Hakama hips & waist base", 4.5, -90.0),
    BoneSpec("torso", "pelvis", (36.5, 38.0), 8, "center", "Do breastplate, obi sash, and nodowa neck guard", 16.5, -85.0),
    BoneSpec("head", "torso", (38.5, 21.5), 20, "center", "Face, bangs, kabuto helmet, kuwagata horns, and shikoro", 12.0, -90.0),
    BoneSpec("ponytail", "head", (31.5, 10.5), -20, "center", "High hair ponytail behind kabuto", 11.0, 145.0),

    # Character's RIGHT side (viewer's LEFT - closer/front shoulder)
    BoneSpec("sode_r", "torso", (29.5, 22.0), 16, "right", "Character's right shoulder armor (viewer left)", 8.0, 130.0),
    BoneSpec("upper_arm_r", "torso", (27.5, 26.5), 7, "right", "Character's right dark upper sleeve (viewer left)", 6.5, 128.0),
    BoneSpec("forearm_r", "upper_arm_r", (23.5, 31.5), 15, "right", "Character's right kote gauntlet + hand (viewer left)", 9.5, 38.0),

    # Character's LEFT side (viewer's RIGHT - far side crossing chest)
    BoneSpec("sode_l", "torso", (44.0, 23.0), 16, "left", "Character's left shoulder armor (viewer right)", 7.5, 48.0),
    BoneSpec("upper_arm_l", "torso", (45.0, 27.0), 7, "left", "Character's left dark upper sleeve (viewer right)", 5.5, 58.0),
    BoneSpec("forearm_l", "upper_arm_l", (48.0, 31.5), 18, "left", "Character's left kote gauntlet + hand gripping hilt (viewer right)", 9.5, 158.0),

    # Waist armor (kusazuri tassets)
    BoneSpec("tasset_r", "pelvis", (28.5, 40.0), 13, "right", "Character's right kusazuri skirt plate (viewer left)", 6.5, 120.0),
    BoneSpec("tasset_c", "pelvis", (38.5, 40.0), 14, "center", "Center front kusazuri skirt plate", 7.0, 90.0),
    BoneSpec("tasset_l", "pelvis", (44.0, 40.0), 13, "left", "Character's left kusazuri skirt plate (viewer right)", 6.5, 62.0),

    # Katana & Scabbard
    BoneSpec("scabbard", "pelvis", (31.5, 37.5), 12, "center", "Black lacquered saya scabbard with gold kojiri tip", 22.0, 156.5),
    BoneSpec("katana", "scabbard", (33.5, 36.2), 11, "center", "Gold tsuba, silver blade (tucked inside scabbard), and tsuka hilt; raise z_index to 17 when drawn", 10.0, -22.0, drawn_z_index=17),

    # Character's RIGHT leg (viewer's LEFT)
    BoneSpec("thigh_r", "pelvis", (29.5, 44.0), 3, "right", "Character's right hakama thigh + knee pad (viewer left)", 7.5, 118.0),
    BoneSpec("shin_r", "thigh_r", (26.0, 50.5), 2, "right", "Character's right suneate greave (viewer left)", 7.5, 116.0),
    BoneSpec("foot_r", "shin_r", (23.0, 57.5), 4, "right", "Character's right tabi boot/sandal (viewer left)", 4.5, 150.0),

    # Character's LEFT leg (viewer's RIGHT)
    BoneSpec("thigh_l", "pelvis", (43.5, 44.0), 3, "left", "Character's left hakama thigh + knee pad (viewer right)", 7.5, 62.0),
    BoneSpec("shin_l", "thigh_l", (46.5, 50.5), 2, "left", "Character's left suneate greave (viewer right)", 7.0, 90.0),
    BoneSpec("foot_l", "shin_l", (46.5, 57.0), 4, "left", "Character's left tabi boot/sandal (viewer right)", 5.5, 28.0),
]

PART_NAMES: List[str] = [b.name for b in BONE_SPECS if b.name != "root"]
BONE_MAP: Dict[str, BoneSpec] = {b.name: b for b in BONE_SPECS}


# ---------------------------------------------------------------------------
# 1. Exact Pixel Ownership Classifier (every opaque pixel -> exactly 1 part)
# ---------------------------------------------------------------------------
def classify_pixel(x: int, y: int) -> str:
    """Assign each opaque pixel (x, y) of the 64x64 samurai sprite to its visible front-most part."""

    # --- PONYTAIL (viewer upper-left, behind kabuto) ---
    if y <= 19 and x <= 31:
        if y <= 10 and x <= 31:
            # Exclude top-left horn tip? Horn starts at x=32, y=2
            return "ponytail"
        if y == 11 and x <= 30:
            return "ponytail"
        if y == 12 and x <= 29:
            return "ponytail"
        if y == 13 and x <= 29:
            return "ponytail"
        if y == 14 and x <= 28:
            return "ponytail"
        if y == 15 and x <= 27:
            return "ponytail"
        if y == 16 and x <= 25:
            return "ponytail"
        if y == 17 and x <= 24:
            return "ponytail"
        if y == 18 and x <= 24:
            return "ponytail"
        if y == 19 and x <= 24:
            return "ponytail"

    # --- HEAD (kabuto + horns + face + shikoro side flaps) ---
    if y <= 20:
        return "head"
    if y == 21:
        # Left gold trim of sode_r starts at (26..29, 21)
        if 30 <= x <= 46:
            return "head"
        # Wait: (30..31,21) bottom of right shikoro flap; (44..46,21) bottom edge of left hair/neck?
        if x <= 29:
            return "sode_r"
        return "head"
    if y == 22 and 35 <= x <= 42:
        # Chin shadow belongs to head bottom/neck seam (Wait: row 22 x=35..41 is dark chin + red nodowa starts y=22..23)
        # Keep (37..40,22) red-dark chin outline on torso? Check: (38..40,22) = 84322f/491e24 dark chin shadow, keep on head?
        # Actually keeping y<=21 on head and y>=22 on torso makes chin cleanly overlap nodowa collar!
        return "torso"

    # --- RIGHT SODE (viewer left shoulder armor: y=21..29, x=21..31) ---
    if 21 <= y <= 22 and 25 <= x <= 31:
        return "sode_r"
    if y == 23 and 24 <= x <= 30:
        return "sode_r"
    if y == 24 and 23 <= x <= 30:
        return "sode_r"
    if y == 25 and 22 <= x <= 29:
        return "sode_r"
    if y == 26 and 21 <= x <= 29:
        return "sode_r"
    if y == 27 and 21 <= x <= 29:
        return "sode_r"
    if y == 28 and 21 <= x <= 28:
        return "sode_r"
    if y == 29 and 25 <= x <= 27:
        return "sode_r"

    # --- LEFT SODE (viewer right shoulder armor: y=22..29, x=44..50) ---
    if y == 22 and 44 <= x <= 46:
        return "sode_l"
    if y == 23 and 44 <= x <= 47:
        return "sode_l"
    if y == 24 and 45 <= x <= 48:
        return "sode_l"
    if y == 25 and 46 <= x <= 49:
        return "sode_l"
    if y == 26 and 46 <= x <= 49:
        return "sode_l"
    if y == 27 and 47 <= x <= 50:
        return "sode_l"
    if y == 28 and 48 <= x <= 50:
        return "sode_l"

    # --- RIGHT UPPER ARM (dark sleeve under sode_r, viewer left: y=28..33, x=21..29) ---
    if y == 28 and x == 29:
        return "torso"
    if y == 29 and 22 <= x <= 24:
        return "upper_arm_r"
    if y == 29 and x == 28:
        return "upper_arm_r"
    if y == 30 and 21 <= x <= 26:
        return "upper_arm_r"
    if y == 31 and 21 <= x <= 25:
        return "upper_arm_r"
    if y == 32 and 21 <= x <= 22:
        return "upper_arm_r"

    # --- RIGHT FOREARM + KOTE GAUNTLET + HAND (viewer left: y=30..39, x=22..32) ---
    if y == 30 and 27 <= x <= 28:
        return "forearm_r"
    if y == 31 and 26 <= x <= 28:
        return "forearm_r"
    if y == 32 and 23 <= x <= 27:
        return "forearm_r"
    if y == 33 and 22 <= x <= 28:
        return "forearm_r"
    if y == 34 and 23 <= x <= 29:
        return "forearm_r"
    if y == 35 and 24 <= x <= 30:
        return "forearm_r"
    if y == 36 and 25 <= x <= 32:
        return "forearm_r"
    if y == 37 and 27 <= x <= 32:
        return "forearm_r"
    if y == 38 and 25 <= x <= 32:
        return "forearm_r"
    if y == 39 and 29 <= x <= 32:
        return "forearm_r"

    # --- LEFT UPPER ARM (dark sleeve under sode_l, viewer right: y=25..30, x=43..49) ---
    if y == 25 and x == 45:
        return "upper_arm_l"
    if y == 26 and 44 <= x <= 45:
        return "upper_arm_l"
    if y == 27 and 44 <= x <= 46:
        return "upper_arm_l"
    if y == 28 and 44 <= x <= 47:
        return "upper_arm_l"
    if y == 29 and 44 <= x <= 49:
        return "upper_arm_l"
    if y == 30 and x == 44:
        return "upper_arm_l"

    # --- LEFT FOREARM + KOTE GAUNTLET + HAND (viewer right: y=30..36, x=38..50) ---
    if y == 30 and 45 <= x <= 50:
        return "forearm_l"
    if y == 31 and 44 <= x <= 50:
        return "forearm_l"
    if y == 32 and 43 <= x <= 50:
        return "forearm_l"
    if y == 33 and 42 <= x <= 49:
        return "forearm_l"
    if y == 34 and 38 <= x <= 48:
        return "forearm_l"
    if y == 35 and 38 <= x <= 43:
        return "forearm_l"
    if y == 36 and 38 <= x <= 42:
        return "forearm_l"

    # --- KATANA (tsuba + silver habaki/blade section + visible dark hilt collar) ---
    if y == 35 and 33 <= x <= 37:
        return "katana"
    if y == 36 and 33 <= x <= 37:
        return "katana"
    if y == 37 and 33 <= x <= 36:
        return "katana"

    # --- TORSO (red cuirass, nodowa neck guard, obi waist sash up to y=39) ---
    if 22 <= y <= 37 and 28 <= x <= 44:
        return "torso"
    if y == 38 and 33 <= x <= 43:
        return "torso"
    if y == 39 and 33 <= x <= 43:
        return "torso"

    # --- SCABBARD (exposed left diagonal blade sheath from x=10..24, y=38..47) ---
    if y == 38 and 24 <= x <= 29:
        # Check: (25..29,38) already assigned forearm_r? Actually (25..32,38) was forearm_r,
        # so wait: (24,38) transparent, (25..26,38) top edge of scabbard?
        return "scabbard"
    if y == 39 and 22 <= x <= 28:
        return "scabbard"
    if y == 40 and x <= 25:
        return "scabbard"
    if y == 41 and x <= 23:
        return "scabbard"
    if y == 42 and x <= 23:
        return "scabbard"
    if y == 43 and x <= 21:
        return "scabbard"
    if y == 44 and x <= 18:
        return "scabbard"
    if y == 45 and x <= 16:
        return "scabbard"
    if y == 46 and x <= 14:
        return "scabbard"
    if y == 47 and x <= 12:
        return "scabbard"

    # --- TASSETS (3 red kusazuri skirt flaps hanging from waist belt y=40..46) ---
    # Right tasset (viewer left)
    if y == 40 and 26 <= x <= 31:
        return "tasset_r"
    if y == 41 and 24 <= x <= 31:
        return "tasset_r"
    if y == 42 and 24 <= x <= 31:
        return "tasset_r"
    if y == 43 and 24 <= x <= 30:
        return "tasset_r"
    if y == 44 and 24 <= x <= 30:
        return "tasset_r"
    if y == 45 and 24 <= x <= 29:
        return "tasset_r"
    if y == 46 and 27 <= x <= 29:
        return "tasset_r"

    # Center front tasset
    if y == 40 and 35 <= x <= 42:
        return "tasset_c"
    if y == 41 and 35 <= x <= 42:
        return "tasset_c"
    if y == 42 and 35 <= x <= 42:
        return "tasset_c"
    if y == 43 and 35 <= x <= 42:
        return "tasset_c"
    if y == 44 and 35 <= x <= 42:
        return "tasset_c"
    if y == 45 and 35 <= x <= 42:
        return "tasset_c"
    if y == 46 and 35 <= x <= 42:
        return "tasset_c"

    # Left tasset (viewer right)
    if y == 40 and 43 <= x <= 47:
        return "tasset_l"
    if y == 41 and 43 <= x <= 48:
        return "tasset_l"
    if y == 42 and 44 <= x <= 49:
        return "tasset_l"
    if y == 43 and 45 <= x <= 50:
        return "tasset_l"
    if y == 44 and 46 <= x <= 50:
        return "tasset_l"
    if y == 45 and 46 <= x <= 50:
        return "tasset_l"

    # --- PELVIS (central dark hakama groin/hip area y=38..47) ---
    if y == 38 and x == 44:
        return "pelvis"
    if y == 39 and 44 <= x <= 46:
        return "pelvis"
    if y == 40 and 32 <= x <= 34:
        return "pelvis"
    if y == 41 and 32 <= x <= 34:
        return "pelvis"
    if y == 42 and 32 <= x <= 34:
        return "pelvis"
    if y == 42 and x == 43:
        return "pelvis"
    if y == 43 and 31 <= x <= 34:
        return "pelvis"
    if y == 43 and 43 <= x <= 44:
        return "pelvis"
    if y == 44 and 31 <= x <= 34:
        return "pelvis"
    if y == 44 and 43 <= x <= 45:
        return "pelvis"
    if y == 45 and 30 <= x <= 34:
        return "pelvis"
    if y == 45 and 43 <= x <= 45:
        return "pelvis"
    if y == 46 and 34 <= x <= 43:
        return "pelvis"
    if y == 47 and 34 <= x <= 41:
        return "pelvis"

    # --- RIGHT LEG (viewer left: thigh_r, shin_r, foot_r) ---
    if x <= 35:
        if 44 <= y <= 50:
            return "thigh_r"
        if y == 51 and x >= 25:
            return "thigh_r"
        if y == 51 and x <= 24:
            return "shin_r"
        if 52 <= y <= 56:
            return "shin_r"
        return "foot_r"

    # --- LEFT LEG (viewer right: thigh_l, shin_l, foot_l) ---
    if 44 <= y <= 50:
        return "thigh_l"
    if 51 <= y <= 56:
        return "shin_l"
    return "foot_l"


# ---------------------------------------------------------------------------
# 2. Occluded-Area Inpainting Helper
#    Strict z-order safety: a layer may ONLY paint occluded pixels where the
#    original pixel is opaque AND owned by a part STRICTLY IN FRONT of it
#    (so rest-pose composite matches the original 64x64 sprite 100% pixel-for-pixel!).
# ---------------------------------------------------------------------------
def paint_bg(
    part_name: str,
    layers: Dict[str, np.ndarray],
    pixels: List[Tuple[int, int, Tuple[int, int, int, int]]],
    inpaints: Dict[str, np.ndarray],
    owner_map: Dict[Tuple[int, int], str],
) -> None:
    """Paint occluded pixels strictly behind higher-z foreground parts."""
    canvas = layers[part_name]
    imask = inpaints[part_name]
    my_z = BONE_MAP[part_name].z_index
    for x, y, col in pixels:
        if not (0 <= x < 64 and 0 <= y < 64):
            continue
        if canvas[y, x, 3] != 0:
            continue
        front_owner = owner_map.get((x, y))
        if front_owner is not None and BONE_MAP[front_owner].z_index > my_z:
            canvas[y, x] = col
            imask[y, x] = True


def rect_px(x0: int, y0: int, x1: int, y1: int, col: Tuple[int, int, int, int]):
    return [(x, y, col) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def apply_inpainting(
    layers: Dict[str, np.ndarray],
    inpaints: Dict[str, np.ndarray],
    owner_map: Dict[Tuple[int, int], str],
) -> None:
    """
    Draw complete, pixel-art-accurate occluded geometry behind overlapping parts
    so rotating, swinging, walking, or drawing the katana NEVER reveals holes.
    """
    def pb(name: str, pts: List[Tuple[int, int, Tuple[int, int, int, int]]]) -> None:
        paint_bg(name, layers, pts, inpaints, owner_map)

    # 1. PONYTAIL: extend base rightward under the kabuto helmet + hair tie
    p = []
    p += [(31, 8, HAIR_TIE), (31, 9, HAIR_TIE), (31, 10, HAIR_SH), (30, 11, HAIR_SH), (30, 12, HAIR_MID)]
    p += [(32, 7, OL_WARM), (32, 8, HAIR_MID), (32, 9, HAIR_SH), (32, 10, HAIR_DARK), (32, 11, HAIR_DARK), (32, 12, OL_WARM)]
    p += [(33, 8, OL_WARM), (33, 9, HAIR_SH), (33, 10, HAIR_DARK), (33, 11, OL_WARM)]
    p += [(34, 9, OL_WARM), (34, 10, OL_WARM)]
    p += [(29, 14, HAIR_SH), (28, 15, HAIR_DARK), (26, 16, HAIR_DARK), (27, 16, OL_WARM)]
    pb("ponytail", p)

    # 2. HEAD: front-most layer (z=20), no pixels hidden behind lower-z layers.
    # (Kabuto dome curve & neck belong behind head inside torso / ponytail.)

    # 3. TORSO: complete full cuirass (do) behind sode, arms, head, forearm_l, and katana!
    p = []
    # Neck cylinder tucked behind head/chin (y=19..21)
    p += [(36, 19, OL_WARM), (37, 19, SKIN_SH), (38, 19, SKIN_MID), (39, 19, SKIN_MID), (40, 19, SKIN_SH), (41, 19, OL_WARM)]
    p += [(36, 20, OL_WARM), (37, 20, SKIN_SH), (38, 20, SKIN_SH), (39, 20, SKIN_SH), (40, 20, OL_WARM), (41, 20, OL_WARM)]
    p += [(34, 21, OL_WARM), (35, 21, RED_DK), (36, 21, OL_WARM), (37, 21, RED_SH), (38, 21, RED_SH),
          (39, 21, RED_SH), (40, 21, RED_DK), (41, 21, OL_WARM), (42, 21, OL_WARM), (43, 21, OL_WARM)]
    # Fill upper shoulder armor core tucked behind sode_r and sode_l
    p += rect_px(29, 22, 31, 24, CL_SH)
    p += [(28, 23, OL), (28, 24, OL), (28, 25, OL), (28, 26, CL_DK), (28, 27, OL)]
    p += [(29, 25, CL_MID), (29, 26, CL_SH), (29, 27, CL_SH)]
    p += [(29, 28, OL), (29, 29, OL)]
    # Left shoulder edge tucked behind sode_l
    p += [(44, 23, CL_SH), (44, 24, CL_MID), (45, 24, OL), (44, 25, CL_MID), (45, 25, OL),
          (44, 26, CL_SH), (45, 26, OL), (44, 27, CL_SH), (45, 27, OL),
          (44, 28, CL_DK), (45, 28, OL), (44, 29, CL_DK)]
    # Complete chest plate (do) lamellar rows BEHIND forearm_l (y=30..36, x=38..44)
    p += [(44, 30, OL), (44, 31, OL), (43, 32, OL), (44, 32, OL)]
    p += [(42, 33, RED_SH), (43, 33, OL), (44, 33, OL)]
    p += [(38, 34, RED_MID), (39, 34, RED_BR), (40, 34, RED_MID), (41, 34, RED_SH), (42, 34, RED_DK), (43, 34, OL)]
    p += [(38, 35, RED_SH), (39, 35, RED_MID), (40, 35, RED_SH), (41, 35, RED_DK), (42, 35, RED_DK), (43, 35, OL)]
    p += [(38, 36, RED_DK), (39, 36, RED_SH), (40, 36, RED_DK), (41, 36, OL), (42, 36, OL), (43, 36, OL)]
    # Complete chest/obi behind katana (x=33..37, y=35..37) and right hand (x=29..32, y=35..39)
    p += [(33, 35, RED_SH), (34, 35, RED_MID), (35, 35, RED_MID), (36, 35, RED_SH), (37, 35, RED_SH)]
    p += [(33, 36, RED_DK), (34, 36, RED_SH), (35, 36, RED_SH), (36, 36, RED_DK), (37, 36, RED_DK)]
    p += [(33, 37, OL), (34, 37, OBI_SH), (35, 37, OBI_MID), (36, 37, OBI_MID)]
    # Right chest edge tucked behind right hand (forearm_r)
    p += [(29, 35, OL), (30, 35, RED_DK), (30, 36, RED_DK), (30, 37, OL), (30, 38, OL)]
    p += [(31, 38, OBI_SH), (32, 38, OBI_MID), (31, 39, OL), (32, 39, OBI_SH)]
    p += [(31, 37, OBI_SH), (32, 37, OBI_MID), (31, 36, RED_DK), (32, 36, RED_SH)]
    # Slight lower overlap into pelvis behind obi/tassets (y=40)
    p += [(32, 40, OBI_SH), (33, 40, OBI_MID), (34, 40, OBI_MID), (35, 40, OBI_HI), (36, 40, OBI_MID),
          (37, 40, OBI_HI), (38, 40, OBI_MID), (39, 40, OBI_MID), (40, 40, OBI_MID), (41, 40, OBI_SH), (42, 40, OL)]
    pb("torso", p)

    # 4. SODE_R: solid rounded top/inner rim tucked behind head shikoro edge (y=21)
    p = [(30, 21, GOLD_MID), (31, 21, OL)]
    pb("sode_r", p)

    # 5. UPPER_ARM_R: complete sleeve tube from shoulder under sode_r (y=24..29) to elbow under forearm_r (y=31..34)
    p = []
    p += [(25, 25, OL), (26, 25, CL_MID), (27, 25, CL_SH), (28, 25, CL_DK), (29, 25, OL)]
    p += [(24, 26, OL), (25, 26, CL_HI), (26, 26, CL_MID), (27, 26, CL_SH), (28, 26, CL_DK), (29, 26, OL)]
    p += [(23, 27, OL), (24, 27, CL_HI), (25, 27, CL_MID), (26, 27, CL_SH), (27, 27, CL_DK), (28, 27, OL)]
    p += [(22, 28, OL), (23, 28, CL_HI), (24, 28, CL_MID), (25, 28, CL_MID), (26, 28, CL_SH), (27, 28, CL_DK), (28, 28, OL)]
    p += [(25, 29, CL_MID), (26, 29, CL_SH), (27, 29, CL_DK)]
    # Rounded elbow bulb tucked inside forearm_r cuff
    p += [(27, 30, OL), (26, 31, OL)]
    p += [(23, 32, CL_MID), (24, 32, CL_SH), (25, 32, CL_DK), (26, 32, OL)]
    p += [(22, 33, OL), (23, 33, CL_SH), (24, 33, CL_DK), (25, 33, OL)]
    p += [(23, 34, OL), (24, 34, OL)]
    pb("upper_arm_r", p)

    # 6. FOREARM_R: forearm_r (z=15) is behind sode_r/head only if overlapping; elbow sits cleanly over upper_arm_r
    p = [(25, 29, OL), (26, 29, OL)]
    pb("forearm_r", p)

    # 7. SODE_L: complete inner left edge (no overlaps above except head at y<=21)
    p = []
    pb("sode_l", p)

    # 8. UPPER_ARM_L: complete dark sleeve under sode_l down to elbow under forearm_l
    p = []
    p += [(44, 23, OL), (45, 23, CL_SH), (46, 23, OL)]
    p += [(44, 24, OL), (45, 24, CL_SH), (46, 24, CL_DK), (47, 24, OL)]
    p += [(44, 25, CL_MID), (45, 25, CL_SH), (46, 25, CL_DK), (47, 25, OL), (48, 25, OL)]
    p += [(46, 26, CL_DK), (47, 26, CL_SH), (48, 26, OL)]
    p += [(47, 27, CL_DK), (48, 27, OL)]
    p += [(48, 28, OL)]
    # Elbow bulb under forearm_l
    p += [(45, 30, CL_MID), (46, 30, CL_SH), (47, 30, CL_SH), (48, 30, CL_DK), (49, 30, OL)]
    p += [(46, 31, CL_SH), (47, 31, CL_SH), (48, 31, CL_DK), (49, 31, OL)]
    p += [(47, 32, OL), (48, 32, OL)]
    pb("upper_arm_l", p)

    # 9. FOREARM_L: front-most arm layer (z=18), clean as-is

    # 10. PELVIS: complete dark hakama waist/hips behind tassets, scabbard, and torso bottom
    p = []
    p += rect_px(30, 38, 43, 38, OBI_SH)
    p += rect_px(29, 39, 44, 39, OBI_MID)
    p += rect_px(27, 40, 46, 40, CL_SH)
    p += rect_px(26, 41, 47, 41, CL_MID)
    p += rect_px(26, 42, 47, 42, CL_MID)
    p += rect_px(26, 43, 47, 43, CL_SH)
    p += rect_px(26, 44, 47, 44, CL_SH)
    p += rect_px(27, 45, 46, 45, CL_DK)
    p += [(28, 46, CL_DK), (29, 46, CL_DK), (30, 46, CL_SH), (31, 46, CL_SH), (32, 46, CL_SH), (33, 46, CL_DK),
          (44, 46, CL_DK), (45, 46, CL_DK)]
    for yy in range(40, 46):
        p.append((25 if yy >= 41 else 26, yy, OL))
        p.append((48 if yy >= 41 else 47, yy, OL))
    p += [(32, 41, CL_HI), (33, 42, CL_HI), (33, 43, CL_HI), (34, 44, CL_MID), (43, 41, CL_HI), (44, 43, CL_HI)]
    p += [(34, 47, OL), (35, 47, OL), (36, 47, OL), (37, 47, OL), (38, 47, OL), (39, 47, OL), (40, 47, OL), (41, 47, OL)]
    pb("pelvis", p)

    # 11. TASSETS (tuck top waist hinge inside forearm_r / tasset_c overlap)
    p_tr = [(27, 39, OL), (28, 39, RED_DK), (29, 39, RED_DK), (30, 39, RED_DK), (31, 39, OL)]
    pb("tasset_r", p_tr)

    p_tc = [(35, 39, OL), (36, 39, RED_DK), (37, 39, RED_SH), (38, 39, RED_MID), (39, 39, RED_MID),
            (40, 39, RED_SH), (41, 39, RED_DK), (42, 39, OL)]
    pb("tasset_c", p_tc)

    p_tl = [(43, 39, OL), (44, 39, RED_DK), (45, 39, RED_DK), (46, 39, OL)]
    pb("tasset_l", p_tl)

    # 12. SCABBARD (saya): continue straight diagonal behind tasset_r & right hand up to mouth (32, 37)
    p_s = []
    for x in range(20, 33):
        yc = 45.6 + (x - 12) * (-0.415)
        yi = round(yc)
        p_s += [(x, yi - 1, OL_DARK), (x, yi, SAYA_HI if x % 3 == 0 else SAYA_MID),
                (x, yi + 1, SAYA_SH), (x, yi + 2, OL_DARK)]
    p_s += [(32, 36, OL_DARK), (32, 37, SAYA_HI), (32, 38, SAYA_SH), (32, 39, OL_DARK)]
    pb("scabbard", p_s)

    # 13. KATANA: full pixel-art blade strictly hidden inside scabbard (z=11 < scabbard z=12)
    #             plus continuous tsuka handle behind left hand (forearm_l z=18)
    p_k = []
    for x in range(14, 34):
        yc = 45.6 + (x - 12) * (-0.415)
        yi = round(yc)
        if x == 14:
            # Kissaki tip (tapered bright edge)
            p_k += [(x, yi, BLADE_HI)]
        elif x == 15:
            p_k += [(x, yi, BLADE_HI), (x, yi + 1, BLADE_MID)]
        else:
            p_k += [(x, yi, BLADE_HI if x % 4 != 0 else BLADE_MID), (x, yi + 1, BLADE_SH if x < 28 else BLADE_MID)]
    tsuka_pts = [
        (37, 34, OL_WARM), (37, 37, OL_WARM),
        (38, 34, TSUKA_SH), (38, 35, TSUKA_HI), (38, 36, TSUKA_MID), (38, 37, OL_WARM),
        (39, 34, TSUKA_MID), (39, 35, TSUKA_SH), (39, 36, TSUKA_MID),
        (40, 33, OL_WARM), (40, 34, TSUKA_HI), (40, 35, TSUKA_MID), (40, 36, OL_WARM),
        (41, 33, OL_WARM), (41, 34, TSUKA_SH), (41, 35, TSUKA_MID), (41, 36, OL_WARM),
        (42, 33, OL_WARM), (42, 34, TSUKA_HI), (42, 35, OL_WARM),
        (43, 32, OL_WARM), (43, 33, GOLD_SH), (43, 34, GOLD_MID), (43, 35, OL_WARM),
        (44, 33, GOLD_DK), (44, 34, OL_WARM),
    ]
    p_k += tsuka_pts
    pb("katana", p_k)

    # 14. THIGH_R: rounded baggy hakama top tucked under tasset_r, scabbard, & pelvis (y=41..46)
    p_thr = []
    p_thr += rect_px(25, 42, 33, 43, CL_SH)
    p_thr += rect_px(26, 41, 32, 41, CL_DK)
    p_thr += [(25, 41, OL), (33, 41, OL), (24, 42, OL), (34, 42, OL), (24, 43, OL), (34, 43, OL)]
    p_thr += [(24, 44, OL), (25, 44, CL_MID), (26, 44, CL_MID), (27, 44, CL_SH), (28, 44, CL_SH),
              (29, 44, CL_HI), (30, 44, CL_MID), (31, 44, CL_MID), (32, 44, CL_SH), (33, 44, CL_DK), (34, 44, OL)]
    p_thr += [(23, 45, OL), (24, 45, CL_MID), (25, 45, CL_MID), (26, 45, CL_SH), (27, 45, CL_MID),
              (28, 45, CL_HI), (29, 45, CL_MID), (30, 45, CL_SH), (31, 45, CL_MID), (32, 45, CL_SH), (33, 45, CL_DK), (34, 45, OL)]
    p_thr += [(26, 46, CL_MID), (27, 46, CL_MID), (28, 46, CL_SH), (29, 46, CL_MID)]
    p_thr += [(x, 40, OL) for x in range(27, 32)]
    pb("thigh_r", p_thr)

    # 15. SHIN_R: rounded knee cap tucked behind thigh_r (y=49..51) + compact ankle cylinder inside foot_r (y=57..58)
    p_shr = []
    p_shr += [(25, 49, OL), (26, 49, CL_SH), (27, 49, CL_SH), (28, 49, CL_DK), (29, 49, OL)]
    p_shr += [(24, 50, OL), (25, 50, CL_MID), (26, 50, CL_MID), (27, 50, CL_SH), (28, 50, CL_DK), (29, 50, OL)]
    p_shr += [(25, 51, RED_BASE), (26, 51, RED_SH), (27, 51, CL_SH), (28, 51, OL)]
    p_shr += [(21, 57, OL), (22, 57, CL_MID), (23, 57, CL_SH), (24, 57, OL)]
    p_shr += [(21, 58, OL), (22, 58, CL_DK), (23, 58, OL)]
    pb("shin_r", p_shr)

    # 16. FOOT_R: front over shin_r, no hidden pixels needed

    # 17. THIGH_L: rounded baggy hakama top tucked under tasset_l & pelvis (y=40..45)
    p_thl = []
    p_thl += rect_px(41, 42, 48, 43, CL_SH)
    p_thl += rect_px(42, 41, 47, 41, CL_DK)
    p_thl += [(41, 41, OL), (48, 41, OL), (40, 42, OL), (49, 42, OL), (40, 43, OL), (49, 43, OL)]
    p_thl += [(40, 44, OL), (41, 44, CL_DK), (42, 44, CL_SH), (43, 44, CL_MID), (44, 44, CL_MID),
              (45, 44, CL_HI), (46, 44, CL_MID), (47, 44, CL_SH), (48, 44, CL_SH), (49, 44, OL)]
    p_thl += [(40, 45, OL), (41, 45, CL_DK), (42, 45, CL_SH), (43, 45, CL_MID), (44, 45, CL_HI),
              (45, 45, CL_MID), (46, 45, CL_SH), (47, 45, CL_SH), (48, 45, CL_DK), (49, 45, OL)]
    p_thl += [(x, 40, OL) for x in range(43, 47)]
    pb("thigh_l", p_thl)

    # 18. SHIN_L: rounded knee cap tucked behind thigh_l (y=49..50) + compact ankle cylinder inside foot_l (y=57..58)
    p_shl = []
    p_shl += [(44, 49, OL), (45, 49, CL_SH), (46, 49, CL_SH), (47, 49, CL_DK), (48, 49, OL)]
    p_shl += [(44, 50, OL), (45, 50, CL_MID), (46, 50, CL_MID), (47, 50, CL_SH), (48, 50, OL)]
    p_shl += [(45, 57, OL), (46, 57, CL_MID), (47, 57, CL_SH), (48, 57, OL)]
    p_shl += [(45, 58, OL), (46, 58, CL_DK), (47, 58, OL)]
    pb("shin_l", p_shl)

    # 19. FOOT_L: front over shin_l, no hidden pixels needed


# ---------------------------------------------------------------------------
# 3. Compositing Helpers (nearest-neighbor & exact pixel diff)
# ---------------------------------------------------------------------------
def composite_layers(layers: Dict[str, np.ndarray], size: Tuple[int, int] = (64, 64)) -> np.ndarray:
    out = np.zeros((size[1], size[0], 4), dtype=np.uint8)
    ordered = sorted(PART_NAMES, key=lambda n: BONE_MAP[n].z_index)
    for name in ordered:
        arr = layers[name]
        mask = arr[:, :, 3] > 0
        out[mask] = arr[mask]
    return out


def compute_trim_bbox(arr: np.ndarray) -> Tuple[int, int, int, int]:
    ys, xs = np.where(arr[:, :, 3] > 0)
    if len(xs) == 0:
        return (0, 0, 1, 1)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


# ---------------------------------------------------------------------------
# 4. Atlas Packer (shelf packing with 2px transparent padding, power-of-two)
# ---------------------------------------------------------------------------
def pack_atlas(trimmed_images: Dict[str, Image.Image], padding: int = 2) -> Tuple[Image.Image, Dict[str, Dict]]:
    items = sorted(trimmed_images.items(), key=lambda kv: (-kv[1].height, -kv[1].width, kv[0]))

    def try_pack(atlas_w: int, atlas_h: int):
        placements = {}
        x, y, row_h = padding, padding, 0
        for name, img in items:
            w, h = img.size
            if x + w + padding > atlas_w:
                x = padding
                y += row_h + padding
                row_h = 0
            if y + h + padding > atlas_h or x + w + padding > atlas_w:
                return None
            placements[name] = (x, y, w, h)
            x += w + padding
            row_h = max(row_h, h)
        return placements

    for aw, ah in [(128, 64), (128, 96), (128, 128), (256, 128), (256, 256)]:
        placements = try_pack(aw, ah)
        if placements is not None:
            atlas = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
            for name, (px, py, pw, ph) in placements.items():
                atlas.paste(trimmed_images[name], (px, py))
            return atlas, {
                n: {"x": px, "y": py, "w": pw, "h": ph}
                for n, (px, py, pw, ph) in placements.items()
            }
    raise RuntimeError("Parts do not fit in 256x256 atlas!")


# ---------------------------------------------------------------------------
# 5. Forward Kinematics Pose Renderer (for pose articulation verification)
# ---------------------------------------------------------------------------
def render_pose(
    layers: Dict[str, np.ndarray],
    angles_deg: Dict[str, float],
    offsets: Dict[str, Tuple[float, float]] | None = None,
    z_overrides: Dict[str, int] | None = None,
    scale: int = 6,
    canvas_size: int = 84,
) -> Image.Image:
    offsets = offsets or {}
    z_overrides = z_overrides or {}

    # Compute world 2D affine transforms for every bone (pivot-based rotation + translation)
    # Transform maps point p in rest 64x64 space -> posed 64x64 space: p' = M @ p
    def mat_mul(A, B):
        return (
            A[0] * B[0] + A[1] * B[3],
            A[0] * B[1] + A[1] * B[4],
            A[0] * B[2] + A[1] * B[5] + A[2],
            A[3] * B[0] + A[4] * B[3],
            A[3] * B[1] + A[4] * B[4],
            A[3] * B[2] + A[4] * B[5] + A[5],
        )

    def mat_rot_at(px, py, deg, tx=0.0, ty=0.0):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return (
            c, -s, px + tx - c * px + s * py,
            s, c, py + ty - s * px - c * py,
        )

    def mat_inv(M):
        a, b, c, d, e, f = M
        det = a * e - b * d
        ia, ib, id_, ie = e / det, -b / det, -d / det, a / det
        return (ia, ib, -(ia * c + ib * f), id_, ie, -(id_ * c + ie * f))

    world_mat: Dict[str, Tuple[float, ...]] = {}
    for b in BONE_SPECS:
        ang = angles_deg.get(b.name, 0.0)
        dx, dy = offsets.get(b.name, (0.0, 0.0))
        local = mat_rot_at(b.pivot[0], b.pivot[1], ang, dx, dy)
        if b.parent is None:
            world_mat[b.name] = local
        else:
            world_mat[b.name] = mat_mul(world_mat[b.parent], local)

    # Shift so character stays nicely centered in canvas_size x canvas_size
    shift_x = (canvas_size - 64) / 2.0
    shift_y = (canvas_size - 64) / 2.0 + 3.0
    out = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))

    ordered = sorted(PART_NAMES, key=lambda n: z_overrides.get(n, BONE_MAP[n].z_index))
    for name in ordered:
        part_img = Image.fromarray(layers[name], mode="RGBA")
        shift = (1, 0, shift_x, 0, 1, shift_y)
        M = mat_mul(shift, world_mat[name])
        Minv = mat_inv(M)
        warped = part_img.transform(
            (canvas_size, canvas_size),
            Image.Transform.AFFINE,
            Minv,
            resample=Image.Resampling.NEAREST,
        )
        out = Image.alpha_composite(out, warped)

    return out.resize((canvas_size * scale, canvas_size * scale), Image.Resampling.NEAREST)


# ---------------------------------------------------------------------------
# 6. Godot 4 Export (.tscn + EditorScript .gd + atlas.json + skeleton.json)
# ---------------------------------------------------------------------------
def build_exports(
    atlas_img: Image.Image,
    atlas_rects: Dict[str, Dict],
    trim_info: Dict[str, Dict],
    inpaint_counts: Dict[str, int],
) -> None:
    aw, ah = atlas_img.size
    atlas_path = os.path.join(PROJECT_DIR, "atlas.png")
    atlas_img.save(atlas_path)
    # Also copy atlas.png inside godot/ so godot/ is self-contained if copied directly
    shutil.copy2(atlas_path, os.path.join(OUT_GODOT, "atlas.png"))

    # --- atlas.json (TexturePacker JSON Hash format + pivot metadata) ---
    frames = OrderedDict()
    for name in PART_NAMES:
        r = atlas_rects[name]
        ti = trim_info[name]
        b = BONE_MAP[name]
        # Normalized pivot inside the 64x64 source frame
        frames[f"{name}.png"] = {
            "frame": {"x": r["x"], "y": r["y"], "w": r["w"], "h": r["h"]},
            "rotated": False,
            "trimmed": True,
            "spriteSourceSize": {
                "x": ti["x"],
                "y": ti["y"],
                "w": ti["w"],
                "h": ti["h"],
            },
            "sourceSize": {"w": 64, "h": 64},
            "pivot": {
                "x": round(b.pivot[0] / 64.0, 6),
                "y": round(b.pivot[1] / 64.0, 6),
            },
            "pivot_px": {"x": b.pivot[0], "y": b.pivot[1]},
            "z_index": b.z_index,
        }

    atlas_json = {
        "frames": frames,
        "meta": {
            "app": "samurai_godot_rig_builder",
            "version": "1.0",
            "format": "RGBA8888",
            "image": "atlas.png",
            "size": {"w": aw, "h": ah},
            "scale": "1",
            "texture_filter": "NEAREST",
            "padding": 2,
            "part_count": len(PART_NAMES),
        },
    }
    with open(os.path.join(PROJECT_DIR, "atlas.json"), "w", encoding="utf-8") as f:
        json.dump(atlas_json, f, indent=2, ensure_ascii=False)
    shutil.copy2(os.path.join(PROJECT_DIR, "atlas.json"), os.path.join(OUT_GODOT, "atlas.json"))

    # --- skeleton.json (Godot-friendly bone hierarchy + local/global pivots + attachments) ---
    bones_out = []
    for b in BONE_SPECS:
        if b.parent is None:
            local_pos = [0.0, 0.0]
        else:
            pp = BONE_MAP[b.parent].pivot
            local_pos = [round(b.pivot[0] - pp[0], 3), round(b.pivot[1] - pp[1], 3)]

        root_rel = [round(b.pivot[0] - ROOT_ORIGIN[0], 3), round(b.pivot[1] - ROOT_ORIGIN[1], 3)]

        entry = {
            "name": b.name,
            "parent": b.parent,
            "side": b.side,
            "local_position": {"x": local_pos[0], "y": local_pos[1]},
            "global_position": {"x": root_rel[0], "y": root_rel[1]},
            "sprite_pivot_px": {"x": b.pivot[0], "y": b.pivot[1]},
            "rest_rotation_deg": 0.0,
            "length": b.bone_length,
            "bone_angle_deg": b.bone_angle_deg,
            "note": b.note,
        }

        if b.name != "root":
            r = atlas_rects[b.name]
            ti = trim_info[b.name]
            # Offset for Godot Sprite2D (centered = false) relative to parent Bone2D pivot:
            offset_x = round(ti["x"] - b.pivot[0], 3)
            offset_y = round(ti["y"] - b.pivot[1], 3)
            entry["attachment"] = {
                "part": b.name,
                "file": f"parts/{b.name}.png",
                "trimmed_file": f"parts_trimmed/{b.name}.png",
                "atlas_frame": f"{b.name}.png",
                "atlas_region": {"x": r["x"], "y": r["y"], "w": r["w"], "h": r["h"]},
                "sprite_source_size": {"x": ti["x"], "y": ti["y"], "w": ti["w"], "h": ti["h"]},
                "source_size": {"w": 64, "h": 64},
                "godot_sprite_offset": {"x": offset_x, "y": offset_y},
                "z_index": b.z_index,
                "z_as_relative": False,
                "inpainted_pixels": inpaint_counts.get(b.name, 0),
            }
            if b.drawn_z_index is not None:
                entry["attachment"]["drawn_z_index"] = b.drawn_z_index
        bones_out.append(entry)

    draw_order = sorted(PART_NAMES, key=lambda n: BONE_MAP[n].z_index)

    skeleton_json = {
        "schema": "godot_skeleton2d_cutout_v1",
        "character": "samurai_chibi_64",
        "source_resolution": {"w": 64, "h": 64},
        "root_origin_px": {"x": ROOT_ORIGIN[0], "y": ROOT_ORIGIN[1]},
        "coordinate_convention": {
            "axes": "+X right, +Y down (Godot 2D native)",
            "facing": "3/4 right",
            "naming": "_r = character's right (viewer's left / front-side); _l = character's left (viewer's right / far-side)",
            "origin": "Ground center between feet at (35.5, 61.5)",
            "texture_filter": "NEAREST (pixel art)",
        },
        "atlas": {
            "image": "atlas.png",
            "metadata": "atlas.json",
            "size": {"w": aw, "h": ah},
        },
        "draw_order": draw_order,
        "bones": bones_out,
        "weapon_mechanics": {
            "rest_state": "katana (z=11) is parented to scabbard (z=12); blade is tucked completely inside scabbard while tsuba/habaki/hilt remain visible.",
            "draw_animation_tip": "Slide katana bone along local vector (+0.918, -0.397) to unsheathe the blade, then set Sprite_katana.z_index = 17 (or reparent to forearm_l/forearm_r) to slash in front of torso.",
        },
    }
    with open(os.path.join(PROJECT_DIR, "skeleton.json"), "w", encoding="utf-8") as f:
        json.dump(skeleton_json, f, indent=2, ensure_ascii=False)
    shutil.copy2(os.path.join(PROJECT_DIR, "skeleton.json"), os.path.join(OUT_GODOT, "skeleton.json"))

    # --- Godot 4 ready-to-open scene: godot/samurai_rig.tscn ---
    load_steps = 2 + len(PART_NAMES)  # 1 ext atlas + 1? (load_steps = 1 + sub_resources + 1 = 2 + N)
    lines = [
        f'[gd_scene load_steps={load_steps} format=3]',
        '',
        '[ext_resource type="Texture2D" path="res://atlas.png" id="1_atlas"]',
        '',
    ]
    for name in PART_NAMES:
        r = atlas_rects[name]
        lines += [
            f'[sub_resource type="AtlasTexture" id="Atlas_{name}"]',
            'atlas = ExtResource("1_atlas")',
            f'region = Rect2({r["x"]}, {r["y"]}, {r["w"]}, {r["h"]})',
            '',
        ]

    lines += [
        '[node name="Samurai" type="Node2D"]',
        'texture_filter = 1',
        '',
        '[node name="Skeleton2D" type="Skeleton2D" parent="."]',
        '',
    ]

    # Build Godot parent paths in Skeleton2D tree order (parents always precede children in BONE_SPECS)
    bone_paths: Dict[str, str] = {}
    for b in BONE_SPECS:
        if b.parent is None:
            parent_path = "Skeleton2D"
            bone_paths[b.name] = f"Skeleton2D/{b.name}"
            lx, ly = 0.0, 0.0
        else:
            parent_path = bone_paths[b.parent]
            bone_paths[b.name] = f"{parent_path}/{b.name}"
            pp = BONE_MAP[b.parent].pivot
            lx = round(b.pivot[0] - pp[0], 3)
            ly = round(b.pivot[1] - pp[1], 3)

        rad = math.radians(b.bone_angle_deg)
        lines += [
            f'[node name="{b.name}" type="Bone2D" parent="{parent_path}"]',
        ]
        if lx != 0.0 or ly != 0.0:
            lines.append(f'position = Vector2({lx}, {ly})')
        lines += [
            f'rest = Transform2D(1, 0, 0, 1, {lx}, {ly})',
            'auto_calculate_length_and_angle = false',
            f'length = {b.bone_length}',
            f'bone_angle = {round(rad, 5)}',
            '',
        ]

        if b.name != "root":
            ti = trim_info[b.name]
            ox = round(ti["x"] - b.pivot[0], 3)
            oy = round(ti["y"] - b.pivot[1], 3)
            lines += [
                f'[node name="Sprite_{b.name}" type="Sprite2D" parent="{bone_paths[b.name]}"]',
                f'z_index = {b.z_index}',
                'z_as_relative = false',
                f'texture = SubResource("Atlas_{b.name}")',
                'centered = false',
                f'offset = Vector2({ox}, {oy})',
                '',
            ]

    with open(os.path.join(OUT_GODOT, "samurai_rig.tscn"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    # --- Godot 4 EditorScript importer: godot/build_samurai_rig.gd ---
    gd_script = '''@tool
extends EditorScript
## Godot 4 EditorScript: đọc skeleton.json + atlas.png -> dựng lại cây Skeleton2D / Bone2D / Sprite2D
## Cách chạy: Mở script trong Script Editor của Godot 4 -> File -> Run (hoặc Ctrl+Shift+X).

const SKELETON_PATH := "res://skeleton.json"
const ATLAS_PATH := "res://atlas.png"
const SAVE_SCENE_PATH := "res://samurai_rig_rebuilt.tscn"


func _run() -> void:
\tif not FileAccess.file_exists(SKELETON_PATH):
\t\tpush_error("Không tìm thấy " + SKELETON_PATH)
\t\treturn
\tif not ResourceLoader.exists(ATLAS_PATH):
\t\tpush_error("Không tìm thấy " + ATLAS_PATH)
\t\treturn

\tvar raw := FileAccess.get_file_as_string(SKELETON_PATH)
\tvar data: Dictionary = JSON.parse_string(raw)
\tif data.is_empty():
\t\tpush_error("Lỗi đọc JSON: " + SKELETON_PATH)
\t\treturn

\tvar atlas_tex: Texture2D = load(ATLAS_PATH)

\tvar root_node := Node2D.new()
\troot_node.name = "Samurai"
\troot_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

\tvar skel := Skeleton2D.new()
\tskel.name = "Skeleton2D"
\troot_node.add_child(skel)
\tskel.owner = root_node

\tvar bone_nodes: Dictionary = {}
\tfor bone_data in data["bones"]:
\t\tvar bname: String = bone_data["name"]
\t\tvar parent_name = bone_data["parent"]

\t\tvar bone := Bone2D.new()
\t\tbone.name = bname
\t\tvar lp: Dictionary = bone_data["local_position"]
\t\tvar pos := Vector2(float(lp["x"]), float(lp["y"]))
\t\tbone.position = pos
\t\tbone.rest = Transform2D(0.0, pos)
\t\tbone.set_autocalculate_length_and_angle(false)
\t\tbone.set_length(float(bone_data.get("length", 6.0)))
\t\tbone.set_bone_angle(deg_to_rad(float(bone_data.get("bone_angle_deg", 0.0))))

\t\tif parent_name == null:
\t\t\tskel.add_child(bone)
\t\telse:
\t\t\tbone_nodes[parent_name].add_child(bone)
\t\tbone.owner = root_node
\t\tbone_nodes[bname] = bone

\t\tif bone_data.has("attachment"):
\t\t\tvar att: Dictionary = bone_data["attachment"]
\t\t\tvar reg: Dictionary = att["atlas_region"]
\t\t\tvar at := AtlasTexture.new()
\t\t\tat.atlas = atlas_tex
\t\t\tat.region = Rect2(float(reg["x"]), float(reg["y"]), float(reg["w"]), float(reg["h"]))

\t\t\tvar sp := Sprite2D.new()
\t\t\tsp.name = "Sprite_" + bname
\t\t\tsp.texture = at
\t\t\tsp.centered = false
\t\t\tvar off: Dictionary = att["godot_sprite_offset"]
\t\t\tsp.offset = Vector2(float(off["x"]), float(off["y"]))
\t\t\tsp.z_index = int(att["z_index"])
\t\t\tsp.z_as_relative = false

\t\t\tbone.add_child(sp)
\t\t\tsp.owner = root_node

\tvar packed := PackedScene.new()
\tvar err := packed.pack(root_node)
\tif err != OK:
\t\tpush_error("Pack scene thất bại: " + str(err))
\t\treturn
\terr = ResourceSaver.save(packed, SAVE_SCENE_PATH)
\tif err != OK:
\t\tpush_error("Lưu scene thất bại: " + str(err))
\t\treturn
\tprint("Đã tạo thành công scene: ", SAVE_SCENE_PATH)
'''
    with open(os.path.join(OUT_GODOT, "build_samurai_rig.gd"), "w", encoding="utf-8", newline="\n") as f:
        f.write(gd_script)


# ---------------------------------------------------------------------------
# 7. Diagnostic & Preview Generators
# ---------------------------------------------------------------------------
def get_font(size: int):
    for fpath in ["arial.ttf", "C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/segoeui.ttf"]:
        try:
            return ImageFont.truetype(fpath, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_checker(img: Image.Image, box: Tuple[int, int, int, int], cell: int = 8,
                 c1=(232, 236, 241, 255), c2=(214, 220, 228, 255)) -> None:
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for y in range(y0, y1, cell):
        for x in range(x0, x1, cell):
            col = c1 if ((x - x0) // cell + (y - y0) // cell) % 2 == 0 else c2
            d.rectangle([x, y, min(x + cell - 1, x1 - 1), min(y + cell - 1, y1 - 1)], fill=col)


def make_parts_sheet(layers: Dict[str, np.ndarray], inpaints: Dict[str, np.ndarray]) -> None:
    """Show every part zoomed 8x: left = pure extracted part, right = magenta/cyan outline marking inpainted pixels."""
    cols = 4
    rows = math.ceil(len(PART_NAMES) / cols)
    cell_w, cell_h = 340, 210
    pad = 24
    W = cols * cell_w + pad * 2
    H = rows * cell_h + 76
    canvas = Image.new("RGBA", (W, H), (248, 250, 252, 255))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(20)
    f_lbl = get_font(14)
    f_sm = get_font(12)

    d.text((pad, 18), "21 Bộ phận Samurai PNG rời (64x64) — Trái: Final (đã vẽ bù)  |  Phải: Viền xanh lá = pixel vẽ bù phần khuất",
           fill=(20, 25, 35, 255), font=f_title)

    for idx, name in enumerate(PART_NAMES):
        c, r = idx % cols, idx // cols
        ox, oy = pad + c * cell_w, 60 + r * cell_h
        d.rounded_rectangle([ox + 4, oy + 4, ox + cell_w - 6, oy + cell_h - 6], radius=8,
                            fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
        b = BONE_MAP[name]
        inp_cnt = int(inpaints[name].sum())
        d.text((ox + 14, oy + 12), f"{name}  (z={b.z_index})", fill=(15, 23, 42, 255), font=f_lbl)
        d.text((ox + 14, oy + 30), f"parent={b.parent} | pivot=({b.pivot[0]}, {b.pivot[1]}) | +{inp_cnt} px bù",
               fill=(71, 85, 105, 255), font=f_sm)

        # Zoom tightly around part bbox (with 2px margin)
        arr = layers[name]
        x0, y0, x1, y1 = compute_trim_bbox(arr)
        x0, y0 = max(0, x0 - 2), max(0, y0 - 2)
        x1, y1 = min(64, x1 + 2), min(64, y1 + 2)
        sub = arr[y0:y1, x0:x1]
        sub_inp = inpaints[name][y0:y1, x0:x1]
        bw, bh = x1 - x0, y1 - y0
        scale = max(4, min(10, min(140 // max(1, bw), 130 // max(1, bh))))
        sw, sh = bw * scale, bh * scale

        # Left preview: final part
        lx = ox + 14 + (148 - sw) // 2
        ly = oy + 54 + (140 - sh) // 2
        draw_checker(canvas, (lx, ly, lx + sw, ly + sh), cell=max(4, scale))
        p_img = Image.fromarray(sub, mode="RGBA").resize((sw, sh), Image.Resampling.NEAREST)
        canvas.alpha_composite(p_img, (lx, ly))
        # Pivot crosshair
        px = lx + (b.pivot[0] - x0) * scale
        py = ly + (b.pivot[1] - y0) * scale
        d.line([px - 5, py, px + 5, py], fill=(239, 68, 68, 255), width=2)
        d.line([px, py - 5, px, py + 5], fill=(239, 68, 68, 255), width=2)

        # Right preview: highlight inpainted pixels in bright green tint
        hl = sub.copy()
        if sub_inp.any():
            m = hl[sub_inp].astype(np.int32)
            hl[sub_inp] = np.stack([
                (m[:, 0] * 45 + 16 * 55) // 100,
                (m[:, 1] * 45 + 230 * 55) // 100,
                (m[:, 2] * 45 + 120 * 55) // 100,
                np.full(len(m), 255, dtype=np.int32),
            ], axis=1).astype(np.uint8)
        rx = ox + 174 + (148 - sw) // 2
        ry = ly
        draw_checker(canvas, (rx, ry, rx + sw, ry + sh), cell=max(4, scale))
        hl_img = Image.fromarray(hl, mode="RGBA").resize((sw, sh), Image.Resampling.NEAREST)
        canvas.alpha_composite(hl_img, (rx, ry))

    canvas.save(os.path.join(OUT_PREVIEW, "01_parts_sheet.png"))


def make_reassembly_check(src_arr: np.ndarray, reasm_arr: np.ndarray) -> int:
    diff = np.any(src_arr != reasm_arr, axis=2)
    diff_count = int(diff.sum())

    scale = 7
    s = 64 * scale
    pad = 28
    W = s * 3 + pad * 4
    H = s + 96
    canvas = Image.new("RGBA", (W, H), (248, 250, 252, 255))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(20)
    f_lbl = get_font(16)

    d.text((pad, 16), f"Kiểm tra ghép lại nguyên gốc (64x64) — Số pixel lệch: {diff_count} / 4096",
           fill=(20, 25, 35, 255), font=f_title)

    # Panel 1: Original
    x1 = pad
    draw_checker(canvas, (x1, 64, x1 + s, 64 + s), cell=14)
    canvas.alpha_composite(Image.fromarray(src_arr, "RGBA").resize((s, s), Image.Resampling.NEAREST), (x1, 64))
    d.text((x1, 42), "Gốc (Original 64x64)", fill=(15, 23, 42, 255), font=f_lbl)

    # Panel 2: Reassembled
    x2 = pad * 2 + s
    draw_checker(canvas, (x2, 64, x2 + s, 64 + s), cell=14)
    canvas.alpha_composite(Image.fromarray(reasm_arr, "RGBA").resize((s, s), Image.Resampling.NEAREST), (x2, 64))
    d.text((x2, 42), "Ghép lại 21 layer theo z_index", fill=(15, 23, 42, 255), font=f_lbl)

    # Panel 3: Diff heatmap
    x3 = pad * 3 + s * 2
    diff_img = np.zeros((64, 64, 4), dtype=np.uint8)
    same_opaque = (src_arr[:, :, 3] > 0) & (~diff)
    diff_img[same_opaque] = (40, 180, 99, 75)
    diff_img[diff] = (239, 68, 68, 255)
    draw_checker(canvas, (x3, 64, x3 + s, 64 + s), cell=14)
    canvas.alpha_composite(Image.fromarray(diff_img, "RGBA").resize((s, s), Image.Resampling.NEAREST), (x3, 64))
    status = "KHỚP TUYỆT ĐỐI 100%" if diff_count == 0 else f"LỆCH {diff_count} px (đỏ)"
    d.text((x3, 42), f"Diff: {status}", fill=(16, 130, 60, 255) if diff_count == 0 else (200, 30, 30, 255), font=f_lbl)

    canvas.save(os.path.join(OUT_PREVIEW, "02_reassembly_check.png"))
    return diff_count


def make_exploded_and_bones(layers: Dict[str, np.ndarray], src_arr: np.ndarray) -> None:
    """Left: skeleton bone hierarchy overlaid on ghosted sprite. Right: exploded part layout."""
    scale = 9
    W, H = 1280, 720
    canvas = Image.new("RGBA", (W, H), (24, 28, 36, 255))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(20)
    f_lbl = get_font(12)

    d.text((28, 18), "Khung xương Skeleton2D (trái) & Sơ đồ tách rời Exploded View (phải)", fill=(241, 245, 249, 255), font=f_title)

    # Left panel: ghost sprite + bone links + joints
    ox, oy = 30, 72
    ghost = src_arr.copy()
    ghost[:, :, 3] = (ghost[:, :, 3].astype(np.int32) * 55 // 100).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(ghost, "RGBA").resize((64 * scale, 64 * scale), Image.Resampling.NEAREST), (ox, oy))

    def to_sc(pt):
        return (ox + pt[0] * scale, oy + pt[1] * scale)

    for b in BONE_SPECS:
        if b.parent is not None:
            p0 = to_sc(BONE_MAP[b.parent].pivot)
            p1 = to_sc(b.pivot)
            d.line([p0, p1], fill=(56, 189, 248, 220), width=3)

    for b in BONE_SPECS:
        p = to_sc(b.pivot)
        col = (250, 204, 21, 255) if b.name == "root" else (244, 63, 94, 255)
        r = 6 if b.name == "root" else 5
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col, outline=(255, 255, 255, 255), width=2)

    # Label key bones neatly on left panel (zero overlap!)
    label_offsets = {
        "head": (10, -18), "ponytail": (-66, -12), "torso": (12, -10), "pelvis": (-20, 26),
        "sode_r": (-52, -16), "sode_l": (12, -16), "upper_arm_r": (-88, -6), "upper_arm_l": (12, -4),
        "forearm_r": (-70, 4), "forearm_l": (12, 0), "tasset_r": (-66, 8), "tasset_c": (10, -14),
        "tasset_l": (12, 2), "scabbard": (-68, -6), "katana": (-28, -28), "thigh_r": (-60, 4),
        "thigh_l": (12, 4), "shin_r": (-54, 4), "shin_l": (12, 4), "foot_r": (-48, 6), "foot_l": (12, 6),
        "root": (-16, 10),
    }
    for b in BONE_SPECS:
        p = to_sc(b.pivot)
        dx, dy = label_offsets.get(b.name, (8, -8))
        tx, ty = p[0] + dx, p[1] + dy
        bb = d.textbbox((tx, ty), b.name, font=f_lbl)
        d.rounded_rectangle([bb[0] - 3, bb[1] - 1, bb[2] + 3, bb[3] + 2], radius=3, fill=(15, 23, 42, 210))
        d.text((tx, ty), b.name, fill=(226, 232, 240, 255), font=f_lbl)

    # Right panel: Exploded view
    ex, ey = 660, 72
    expl_offsets = {
        "ponytail": (-12, -6), "head": (0, -9), "torso": (0, -2), "pelvis": (0, 2),
        "sode_r": (-11, -3), "upper_arm_r": (-12, 0), "forearm_r": (-13, 3),
        "sode_l": (11, -3), "upper_arm_l": (12, 0), "forearm_l": (13, 3),
        "tasset_r": (-8, 6), "tasset_c": (0, 7), "tasset_l": (8, 6),
        "scabbard": (-14, 7), "katana": (8, -1),
        "thigh_r": (-7, 10), "shin_r": (-8, 14), "foot_r": (-9, 17),
        "thigh_l": (7, 10), "shin_l": (8, 14), "foot_l": (9, 17),
    }
    escale = 6
    cx, cy = ex + 300, ey + 300
    for name in sorted(PART_NAMES, key=lambda n: BONE_MAP[n].z_index):
        arr = layers[name]
        x0, y0, x1, y1 = compute_trim_bbox(arr)
        sub = Image.fromarray(arr[y0:y1, x0:x1], "RGBA")
        sw, sh = (x1 - x0) * escale, (y1 - y0) * escale
        sub = sub.resize((sw, sh), Image.Resampling.NEAREST)
        dx, dy = expl_offsets[name]
        px = int(cx + (x0 - 36 + dx) * escale)
        py = int(cy + (y0 - 34 + dy) * escale)
        canvas.alpha_composite(sub, (px, py))

    canvas.save(os.path.join(OUT_PREVIEW, "03_exploded_rig.png"))


def make_pose_tests(layers: Dict[str, np.ndarray]) -> None:
    """Render 4 articulated poses to verify occlusion inpainting leaves ZERO ugly gaps!"""
    poses = [
        (
            "1. Idle / Breathe (nhún nhẹ)",
            {"head": -3, "ponytail": 10, "torso": 2, "sode_r": -5, "sode_l": 4,
             "tasset_r": 4, "tasset_l": -4, "scabbard": 3},
            {"torso": (0, 0.8), "head": (0, 0.5)},
            {},
        ),
        (
            "2. Walk Stride (bước chạy)",
            {"torso": 6, "head": -5, "ponytail": 22, "sode_r": -12, "sode_l": 10,
             "upper_arm_r": 16, "forearm_r": -12, "upper_arm_l": -14, "forearm_l": 10,
             "thigh_r": -22, "shin_r": 22, "foot_r": 2,
             "thigh_l": 18, "shin_l": 14, "foot_l": -28,
             "tasset_r": 12, "tasset_c": -6, "tasset_l": -14, "scabbard": -8},
            {"pelvis": (0, -1.0)},
            {},
        ),
        (
            "3. Katana Draw (rút kiếm)",
            {"torso": -6, "head": 5, "ponytail": -14, "sode_r": -10, "sode_l": 14,
             "upper_arm_r": 16, "forearm_r": -20, "upper_arm_l": -22, "forearm_l": 28,
             "scabbard": 10, "katana": 0, "tasset_r": 8, "tasset_l": -6},
            {"katana": (11.5, -4.8)},  # slide blade partially out of scabbard!
            {},
        ),
        (
            "4. Slash Pose (vung chém)",
            {"torso": 10, "head": -6, "ponytail": 26, "sode_r": -12, "sode_l": -14,
             "upper_arm_r": 22, "forearm_r": -20, "upper_arm_l": -35, "forearm_l": -25,
             "thigh_r": -14, "shin_r": 10, "thigh_l": 14, "shin_l": -8,
             "tasset_r": 14, "tasset_c": 4, "tasset_l": -10, "scabbard": 12, "katana": 148},
            {"katana": (12.0, -5.0)},  # held out-right, blade slashing upward-forward!
            {"katana": 17},  # slash blade in front of torso!
        ),
    ]

    pw, ph = 84 * 4, 84 * 4
    pad = 24
    W = pw * 2 + pad * 3
    H = ph * 2 + pad * 3 + 52
    canvas = Image.new("RGBA", (W, H), (248, 250, 252, 255))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(20)
    f_lbl = get_font(15)
    d.text((pad, 16), "Kiểm tra xoay khớp (Pose Tests) — Xác nhận phần vẽ bù kín khít, không hở lỗ", fill=(20, 25, 35, 255), font=f_title)

    for idx, (label, angs, offs, zov) in enumerate(poses):
        c, r = idx % 2, idx // 2
        ox = pad + c * (pw + pad)
        oy = 56 + r * (ph + pad)
        draw_checker(canvas, (ox, oy, ox + pw, oy + ph), cell=12)
        d.rectangle([ox, oy, ox + pw - 1, oy + ph - 1], outline=(148, 163, 184, 255), width=2)
        posed = render_pose(layers, angs, offs, zov, scale=4, canvas_size=84)
        canvas.alpha_composite(posed, (ox, oy))
        d.rectangle([ox + 6, oy + 6, ox + pw - 8, oy + 32], fill=(15, 23, 42, 200))
        d.text((ox + 14, oy + 11), label, fill=(248, 250, 252, 255), font=f_lbl)

    canvas.save(os.path.join(OUT_PREVIEW, "04_pose_tests.png"))


def make_atlas_preview(atlas_img: Image.Image, atlas_rects: Dict[str, Dict]) -> None:
    scale = 8
    aw, ah = atlas_img.size
    sw, sh = aw * scale, ah * scale
    pad = 24
    canvas = Image.new("RGBA", (sw + pad * 2, sh + 76), (24, 28, 36, 255))
    d = ImageDraw.Draw(canvas)
    f_title = get_font(18)
    f_sm = get_font(10)
    d.text((pad, 16), f"Texture Atlas Preview — atlas.png ({aw}x{ah} px, padding=2px, 21 frames)",
           fill=(241, 245, 249, 255), font=f_title)
    draw_checker(canvas, (pad, 52, pad + sw, 52 + sh), cell=16,
                 c1=(45, 52, 66, 255), c2=(35, 41, 53, 255))
    canvas.alpha_composite(atlas_img.resize((sw, sh), Image.Resampling.NEAREST), (pad, 52))
    for name, r in atlas_rects.items():
        x0, y0 = pad + r["x"] * scale, 52 + r["y"] * scale
        x1, y1 = x0 + r["w"] * scale - 1, y0 + r["h"] * scale - 1
        d.rectangle([x0, y0, x1, y1], outline=(56, 189, 248, 220), width=1)
        d.text((x0 + 2, max(52, y0 - 11)), name, fill=(250, 204, 21, 255), font=f_sm)
    canvas.save(os.path.join(OUT_PREVIEW, "05_atlas_preview.png"))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    # Copy source image
    src_copy = os.path.join(OUT_SOURCE, "samurai_original.png")
    shutil.copy2(SOURCE_PATH, src_copy)
    src_img = Image.open(SOURCE_PATH).convert("RGBA")
    assert src_img.size == (64, 64), f"Expected 64x64, got {src_img.size}"
    src_arr = np.array(src_img)

    # Create blank 64x64 RGBA layers + inpaint trackers
    layers: Dict[str, np.ndarray] = {n: np.zeros((64, 64, 4), dtype=np.uint8) for n in PART_NAMES}
    inpaints: Dict[str, np.ndarray] = {n: np.zeros((64, 64), dtype=bool) for n in PART_NAMES}

    # Assign every opaque pixel strictly once
    owner_map: Dict[Tuple[int, int], str] = {}
    for y in range(64):
        for x in range(64):
            if src_arr[y, x, 3] > 0:
                part = classify_pixel(x, y)
                if part not in layers:
                    raise ValueError(f"Unknown part {part} at ({x}, {y})")
                layers[part][y, x] = src_arr[y, x]
                owner_map[(x, y)] = part

    # Check pre-inpaint exact reassembly
    pre_reasm = composite_layers(layers)
    pre_diffs = np.argwhere(np.any(pre_reasm != src_arr, axis=2))
    print(f"[Pre-inpaint] Reassembly diffs: {len(pre_diffs)}")
    if len(pre_diffs) > 0:
        for y, x in pre_diffs[:15]:
            print(f"  diff ({x},{y}): src={src_arr[y,x].tolist()} got={pre_reasm[y,x].tolist()}")

    # Apply pixel-art inpainting for occluded joints/layers
    apply_inpainting(layers, inpaints, owner_map)

    # Check post-inpaint exact reassembly (hidden pixels must stay strictly behind front parts!)
    post_reasm = composite_layers(layers)
    post_diffs = np.argwhere(np.any(post_reasm != src_arr, axis=2))
    print(f"[Post-inpaint] Reassembly diffs: {len(post_diffs)}")
    if len(post_diffs) > 0:
        for y, x in post_diffs[:30]:
            owners = [n for n in sorted(PART_NAMES, key=lambda k: BONE_MAP[k].z_index) if layers[n][y, x, 3] > 0]
            print(f"  diff ({x},{y}): src={src_arr[y,x].tolist()} got={post_reasm[y,x].tolist()} layers={owners}")

    # Save individual 64x64 PNGs + trimmed PNGs
    trimmed_images: Dict[str, Image.Image] = {}
    trim_info: Dict[str, Dict] = {}
    inpaint_counts: Dict[str, int] = {}

    for name in PART_NAMES:
        arr = layers[name]
        inpaint_counts[name] = int(inpaints[name].sum())
        full_img = Image.fromarray(arr, mode="RGBA")
        full_img.save(os.path.join(OUT_PARTS, f"{name}.png"))

        x0, y0, x1, y1 = compute_trim_bbox(arr)
        trim_img = full_img.crop((x0, y0, x1, y1))
        trim_img.save(os.path.join(OUT_TRIMMED, f"{name}.png"))
        trimmed_images[name] = trim_img
        trim_info[name] = {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}
        print(f"  {name:14s}: trim=({x0:2d},{y0:2d}) {x1-x0:2d}x{y1-y0:2d} | z={BONE_MAP[name].z_index:3d} | +{inpaint_counts[name]:3d} inpaint px")

    # Pack texture atlas + export Godot files
    atlas_img, atlas_rects = pack_atlas(trimmed_images, padding=2)
    print(f"[Atlas] Packed size: {atlas_img.size}")
    build_exports(atlas_img, atlas_rects, trim_info, inpaint_counts)

    # Render diagnostic previews
    make_parts_sheet(layers, inpaints)
    diff_count = make_reassembly_check(src_arr, post_reasm)
    make_exploded_and_bones(layers, src_arr)
    make_pose_tests(layers)
    make_atlas_preview(atlas_img, atlas_rects)
    print(f"[Done] Saved all outputs to {PROJECT_DIR} (final reassembly diff = {diff_count} px)")


if __name__ == "__main__":
    main()
