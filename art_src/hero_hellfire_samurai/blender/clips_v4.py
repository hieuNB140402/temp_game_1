"""v4 clips (the pilot clips; the idle guard holds the blade out toward the enemy, off the body) for the Hellfire Samurai rig (idle, telegraph, strike, parry, parry_dodge, hurt, skill_chain).

    blender -b samurai_rigged.blend -P clips.py -- <out_anim.blend> <rig3d.json>

Durations follow the 2D rig the battle is timed against (rig.json); damage lands when a strike clip starts, so
the first cut of every attack connects within ~0.07 s. Key poses are body-level parameters (anim_lib.py).
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as A  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
OUT, META = args[0], args[1]
rig = A.Rig(bpy.data.objects["samurai_rig"])

R2 = 0.70710678


def scr(sx, dp, z):
    """A point or direction given on the battle screen: sx toward the enemy (screen right), dp away from the camera,
    z up -> model space (the model is shown turned 45 degrees, its forward -Y half toward the camera)."""
    return (R2 * (sx + dp), R2 * (dp - sx), z)


# turns (z) are degrees from the approved 45-degree view: + turns side-on toward the enemy, - turns toward the camera
STANCE = {   # low guard: right foot forward, the blade point-down toward the enemy, off hand by the left hip
    "pelvis_loc": scr(0.0, 0.0, -0.07), "pelvis_rot": (8, 0, 0), "chest_rot": (0, 6, 0), "head_rot": (4, -6, 0),
    "ankle_L": scr(-0.22, 0.12, 0.11), "ankle_R": scr(0.21, -0.08, 0.11), "foot_yaw_L": 10.0, "foot_yaw_R": 40.0,
    "grip": scr(0.24, -0.20, 0.92), "sword_dir": scr(0.66, -0.12, -0.74), "sword_twist": 0.0, "two_hand": 0.0,
    "lwrist": scr(0.10, 0.14, 0.94), "lhand_rot": (0, 0, 0), "elbow_R": (-1.0, 0.35, -0.5), "elbow_L": (1.0, 0.35, -0.5),
    "cape_sway": 0.05, "sash.L_sway": 0.06, "sash.R_sway": 0.06,
}
COIL = {   # the windup: blade cocked over the right shoulder, weight back, torso turned toward the camera
    "pelvis_loc": scr(-0.06, 0.0, -0.10), "pelvis_rot": (-6, 0, 0), "chest_rot": (-18, -4, 0), "head_rot": (24, 0, 0),
    "grip": scr(-0.16, -0.10, 1.38), "sword_dir": scr(-0.60, 0.10, 0.79), "lwrist": scr(0.28, -0.02, 1.12),
}
LUNGE = {"ankle_R": scr(0.30, -0.10, 0.11), "pelvis_loc": scr(0.12, 0.0, -0.12)}
CUT1 = {   # first contact: diagonal down cut into the enemy
    "pelvis_rot": (12, 0, 0), "chest_rot": (10, 14, 0), "head_rot": (-8, 0, 0),
    "grip": scr(0.34, -0.14, 1.10), "sword_dir": scr(0.86, 0.0, -0.51), "lwrist": scr(-0.02, 0.14, 1.00), "elbow_R": (-1.0, 0.0, -0.2),
}
FOLLOW1 = {"grip": scr(0.30, 0.0, 0.82), "sword_dir": scr(0.50, 0.30, -0.81), "chest_rot": (14, 18, 0)}


def k(t, e, *parts):
    p = {}
    for x in parts:
        p.update(x)
    return (t, e, p)


CLIPS = {
    "idle": dict(dur=2.4, loop=True, keys=[
        k(0.0, "inout", STANCE),
        k(1.2, "inout", {"chest_rot": (0, 8, 0), "pelvis_loc": scr(0.0, 0.0, -0.078), "grip": scr(0.24, -0.20, 0.91),
                         "sword_dir": scr(0.68, -0.14, -0.72), "head_rot": (8, -8, 0)}),
        k(2.4, "inout", STANCE)]),
    "telegraph": dict(dur=0.4, keys=[
        k(0.0, "inout", STANCE), k(0.25, "out", COIL), k(0.4, "inout", {"chest_rot": (-20, -4, 0)})]),
    "strike": dict(dur=0.52, hits=[0.045, 0.17], trail=[[0.02, 0.10], [0.13, 0.22]], keys=[
        k(0.0, "inout", STANCE, COIL, {"chest_rot": (-20, -4, 0)}),
        k(0.045, "snap", LUNGE, CUT1),
        k(0.09, "out", FOLLOW1),
        k(0.12, "inout", {"grip": scr(0.24, 0.0, 0.84), "sword_dir": scr(0.70, 0.25, -0.67), "chest_rot": (10, 12, 0)}),
        k(0.17, "snap", {"grip": scr(0.32, -0.16, 1.16), "sword_dir": scr(0.82, -0.10, 0.56), "chest_rot": (2, 4, 0), "pelvis_rot": (10, 0, 0)}),
        k(0.23, "out", {"grip": scr(0.30, -0.26, 1.40), "sword_dir": scr(0.40, -0.22, 0.89)}),
        k(0.52, "inout", STANCE)]),
    "skill_chain": dict(dur=0.66, hits=[0.045, 0.15, 0.29], trail=[[0.02, 0.09], [0.115, 0.20], [0.25, 0.36]], keys=[
        k(0.0, "inout", STANCE, COIL, {"chest_rot": (-20, -4, 0)}),
        k(0.045, "snap", LUNGE, CUT1),
        k(0.08, "out", FOLLOW1),
        k(0.11, "inout", {"grip": scr(0.16, 0.16, 1.02), "sword_dir": scr(0.20, 0.92, -0.33), "chest_rot": (18, 6, 0)}),
        k(0.15, "snap", {"grip": scr(0.36, -0.06, 1.06), "sword_dir": scr(0.95, -0.25, 0.0), "chest_rot": (6, 8, 0)}),
        k(0.19, "out", {"grip": scr(0.10, -0.30, 1.10), "sword_dir": scr(-0.10, -0.95, 0.12), "chest_rot": (-8, 6, 0)}),
        k(0.24, "out", {"grip": scr(0.0, -0.06, 1.62), "sword_dir": scr(-0.50, 0.0, 0.86), "two_hand": 1.0, "chest_rot": (0, -8, 0),
                        "pelvis_loc": scr(0.0, 0.0, -0.06), "pelvis_rot": (8, 0, 0), "elbow_L": (1.0, 0.2, -0.3), "elbow_R": (-1.0, 0.2, -0.3)}),
        k(0.29, "snap", {"grip": scr(0.36, -0.10, 0.96), "sword_dir": scr(0.76, 0.0, -0.65), "chest_rot": (12, 24, 0),
                         "pelvis_loc": scr(0.17, 0.0, -0.17), "ankle_R": scr(0.32, -0.10, 0.11), "head_rot": (-4, 6, 0)}),
        k(0.36, "out", {"grip": scr(0.36, -0.10, 0.92)}),
        k(0.66, "inout", STANCE, {"two_hand": 0.0, "elbow_L": (1.0, 0.35, -0.5), "elbow_R": (-1.0, 0.35, -0.5)})]),
    "parry": dict(dur=0.62, hits=[0.05], blend=0.0, keys=[
        k(0.0, "inout", STANCE),
        k(0.05, "snap", {"grip": scr(0.24, -0.12, 1.16), "sword_dir": scr(0.32, -0.16, 0.93), "sword_twist": 90.0, "two_hand": 1.0,
                         "chest_rot": (8, 2, 0), "pelvis_loc": scr(0.05, 0.0, -0.10), "elbow_L": (1.0, -0.2, -0.6), "head_rot": (6, 0, 0)}),
        k(0.13, "out", {"grip": scr(0.18, -0.12, 1.20), "pelvis_loc": scr(-0.03, 0.0, -0.10), "chest_rot": (12, -4, 0)}),
        k(0.40, "inout", {"grip": scr(0.20, -0.12, 1.18)}),
        k(0.62, "inout", STANCE, {"two_hand": 0.0})]),
    "parry_dodge": dict(dur=0.4, blend=0.05, keys=[
        k(0.0, "inout", STANCE),
        k(0.10, "out", {"pelvis_loc": scr(-0.17, 0.0, -0.05), "chest_rot": (-4, -12, 0), "ankle_L": scr(-0.34, 0.13, 0.11),
                        "ankle_R": scr(0.0, -0.10, 0.13), "grip": scr(-0.02, -0.28, 0.96), "sword_dir": scr(0.40, -0.25, -0.88), "head_rot": (10, 4, 0)}),
        k(0.22, "inout", {"pelvis_loc": scr(-0.16, 0.0, -0.06)}),
        k(0.40, "inout", STANCE)]),
    "hurt": dict(dur=0.42, blend=0.03, keys=[
        k(0.0, "inout", STANCE),
        k(0.06, "snap", {"chest_rot": (-14, -18, 4), "head_rot": (0, -16, 0), "pelvis_loc": scr(-0.10, 0.0, -0.06),
                         "grip": scr(-0.04, -0.30, 0.92), "sword_dir": scr(0.05, -0.30, -0.95), "lwrist": scr(0.12, 0.10, 1.02)}),
        k(0.18, "out", {"chest_rot": (-8, -10, 2), "head_rot": (4, -9, 0), "pelvis_loc": scr(-0.08, 0.0, -0.07)}),
        k(0.42, "inout", STANCE)]),
}

meta = {"fps": A.FPS, "blade_bone": "katana", "clips": {}}
for name, c in CLIPS.items():
    A.bake_clip(rig, name, c["keys"], c["dur"], loop=c.get("loop", False))
    meta["clips"][name] = {"duration": c["dur"], "loop": bool(c.get("loop", False)), "hits": c.get("hits", []), "trail": c.get("trail", [])}
    if "blend" in c:
        meta["clips"][name]["blend"] = c["blend"]   # a hard cut (a parry must snap, not fade in)
    print("CLIP", name, c["dur"])
rig.ob.animation_data.action = bpy.data.actions["idle"]
with open(META, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
