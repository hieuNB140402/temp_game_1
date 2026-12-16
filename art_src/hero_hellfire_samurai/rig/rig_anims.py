"""Rig animations (merged into rig.json by build_rig.py). Offsets are in 256-space px (2 canvas px each), rotation in degrees.
Tracks: {"part", "keys": [[t, dx, dy, rot, sx, sy, ease]]} and/or {"part", "wave": {dx, dy, rot, sx, sy, phase, harm}} (see scenes/battle/CutoutRig.gd)."""

ANIMS = {
    "idle": {
        "duration": 2.4, "loop": True,
        "tracks": [
            {"part": "torso", "wave": {"dy": 1.3, "sy": 0.012, "dx": 0.5, "rot": 0.5, "phase": 0.0}},
            {"part": "head", "wave": {"dy": 0.4, "rot": 0.9, "phase": 0.12}},
            {"part": "arm_back", "wave": {"rot": 1.6, "dy": 0.3, "phase": 0.18}},
            {"part": "arm_front", "wave": {"rot": -1.3, "dy": 0.3, "phase": 0.2}},
            {"part": "hand_front", "wave": {"rot": 0.9, "phase": 0.32}},
            {"part": "leg_front", "wave": {"dy": 0.15, "phase": 0.0}},
        ],
    },
}
