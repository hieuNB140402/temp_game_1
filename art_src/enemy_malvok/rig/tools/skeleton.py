"""Malvok's skeleton and rest pose, in full.png space (2048 canvas, facing left, ground at GROUND_Y).
Each part: parent, pivot (where it joins its parent, in the part's own sheet px), attach (where it sits on the parent, in the parent's sheet px),
world angle at rest (degrees, clockwise positive like Godot), z. The sheet parts are scaled by SHEET_SCALE into full space; the cleaver is cut
from full.png and is already in full space (its local px = full px)."""
import json
import math
from pathlib import Path

SHEET_SCALE = 1.6
GROUND_Y = 1880

# name: (parent, pivot, attach_on_parent, world_angle, z)
PARTS = {
    "pelvis":     ("",           (160, 55),  None,        4, 11),
    "torso":      ("pelvis",     (150, 280), (160, 32),  -12, 13),
    "head": ("torso",      (180, 290), (122, 74),  -12, 15),
    "jaw":        ("head",       (128, 34),  (150, 296), -14, 14),
    "cape": ("torso",      (175, 38),  (215, 64),  -20, 0),
    "pauldron_r": ("torso",      (100, 118), (236, 132), -23, 16),
    "fore_r":     ("pauldron_r", (72, 42),   (150, 268), -11, 17),
    "claw_r":     ("fore_r",     (102, 24),  (74, 206),  18, 18),
    "arm_l":      ("torso",      (86, 58),   (52, 168),  6, 19),
    "fore_l":     ("arm_l",      (76, 22),   (76, 228),  67, 20),
    "claw_l":     ("fore_l",     (60, 14),   (62, 164),  29, 22),
    "cleaver":    ("claw_l",     None,       (74, 88),   0, 21),
    "loincloth":  ("pelvis",     (92, 18),   (160, 52),  2, 12),
    "thigh_l":    ("pelvis",     (128, 40),  (86, 92),   2, 10),
    "shin_l":     ("thigh_l",    (40, 40),   (62, 224),  5, 9),
    "foot_l":     ("shin_l",     (182, 50),  (116, 232), 0, 8),
    "thigh_r": ("pelvis",     (88, 26),   (238, 96),  -52, 6),
    "shin_r": ("thigh_r",    (60, 44),   (96, 254),  22, 5),
    "foot_r":     ("shin_r",     (70, 14),   (132, 226), 0, 4),
    "tail_base": ("pelvis",     (40, 70),   (282, 92),  36, 3),
    "tail_mid": ("tail_tip",   (24, 40),   (226, 128), 26, 1),
    "tail_tip": ("tail_base",  (16, 126),  (322, 192), 22, 2),
    "spine_0":    ("torso",      (24, 150),  (214, 40),  8, 7),
    "spine_1":    ("torso",      (20, 120),  (262, 70),  28, 7),
    "spine_2":    ("torso",      (16, 100),  (160, 22),  -14, 7),
}
ROOT_POS = (1121.0, 1056.0)   # pelvis pivot in full space


def load_cleaver(work: Path) -> dict:
    return json.loads((work / "cleaver.json").read_text())


def _rot(v, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def part_scale(name: str) -> float:
    return 1.0 if name == "cleaver" else SHEET_SCALE


def solve(work: Path, parts: dict = None, root=ROOT_POS) -> dict:
    """World transform per part: {name: {"pos": world pivot (full px), "angle": world deg, "pivot": local pivot (part px), "scale", "z"}}."""
    parts = parts or PARTS
    cl = load_cleaver(work)
    out = {}
    def get(name):
        if name in out:
            return out[name]
        parent, pivot, attach, ang, z = parts[name]
        if name == "cleaver":
            pivot = tuple(cl["grip"])
        if parent == "":
            pos = root
        else:
            p = get(parent)
            ax = (attach[0] - p["pivot"][0], attach[1] - p["pivot"][1])
            ax = (ax[0] * p["scale"], ax[1] * p["scale"])
            ax = _rot(ax, p["angle"])
            pos = (p["pos"][0] + ax[0], p["pos"][1] + ax[1])
        out[name] = {"pos": pos, "angle": ang, "pivot": pivot, "scale": part_scale(name), "z": z, "parent": parent}
        return out[name]
    for n in parts:
        get(n)
    return out


def world_point(tr: dict, name: str, local) -> tuple:
    t = tr[name]
    v = ((local[0] - t["pivot"][0]) * t["scale"], (local[1] - t["pivot"][1]) * t["scale"])
    v = _rot(v, t["angle"])
    return (round(t["pos"][0] + v[0]), round(t["pos"][1] + v[1]))


PROBES = {"horn_top": ("head", (270, 5)), "eye": ("head", (120, 250)), "neck": ("torso", (92, 60)), "grip": ("cleaver", None),
          "tip": ("cleaver", "tip"), "foot_l_bottom": ("foot_l", (40, 150)), "foot_r_bottom": ("foot_r", (70, 158)),
          "knee_l": ("shin_l", (40, 40)), "knee_r": ("shin_r", (60, 44)), "tail_end": ("tail_tip", (230, 130)), "claw_r": ("claw_r", (60, 150)),
          "cape_end": ("cape", (430, 440))}
TARGETS = {"horn_top": (990, 180), "eye": (760, 572), "grip": (642, 1282), "tip": (64, 1584), "foot_l_bottom": (760, 1880),
           "foot_r_bottom": (1530, 1880), "tail_end": (1800, 1760), "claw_r": (1300, 1300), "cape_end": (1880, 1060)}


def report(work: Path) -> None:
    tr = solve(work)
    cl = load_cleaver(work)
    for k, (n, loc) in PROBES.items():
        if loc is None:
            p = tuple(round(v) for v in tr[n]["pos"])
        elif loc == "tip":
            p = world_point(tr, n, cl["tip"])
        else:
            p = world_point(tr, n, loc)
        t = TARGETS.get(k)
        print(f"{k:14s} {p}  target {t}  d={(p[0]-t[0], p[1]-t[1]) if t else ''}")
