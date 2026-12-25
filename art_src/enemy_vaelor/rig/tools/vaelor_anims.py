"""Vaelor's clips for rig.json (CutoutRig track forms: "wave" = amp * sin(TAU * (t / duration * harm + phase)), "keys" = absolute offsets
from rest; clip "fx" tracks = [[t, value, ease]] for EnemyRigFx params such as "eyes"). Rig px: 4 rig px = 1 art px. Godot 2D: y down,
+rot = clockwise. He faces left; the greatsword is in the hero-side hand (arm_back_*), the cape trails to the right from his back.

Round 1 (2026-12-20): idle. The kit's own idle (skeleton_atlas.json, 1.6 s) is only a reference: like Malvok's and Veyrath's, this one is
slower and heavier (the owner's GIF: a slow heavy breath, the cape flowing, the eyes and runes pulsing with it).
"""

import vaelor_pose as vp

IDLE_SEC = 3.0


def _w(part: str, phase: float, **amp) -> dict:
    return {"part": part, "wave": dict(amp, phase=phase)}


def idle() -> dict:
    tracks = [
        # body: a slow heavy breath from the chest, the head a beat late
        _w("torso", 0.0, dy=3.0, rot=0.7),
        _w("head", 0.08, dy=1.0, rot=1.2),
        # the cape flows out behind him, the loincloth follows
        _w("cape", 0.18, rot=3.5),
        _w("loincloth", 0.28, rot=1.6),
        # sword arm: the blade's weight sways a little behind the breath (the tip stays well off the floor)
        _w("arm_back_upper", 0.12, rot=0.8),
        _w("arm_back_forearm", 0.2, rot=0.6),
        _w("sword", 0.3, rot=0.9),
        # free arm: the claws flex
        _w("arm_front_upper", 0.1, rot=-0.8),
        _w("arm_front_forearm", 0.18, rot=0.7),
        _w("hand_front", 0.26, rot=1.4),
    ]
    # the eyes glow up with each in-breath (EnemyRigFx "eyes")
    fx = {"eyes": [[0.0, 0.35, "s"], [IDLE_SEC * 0.25, 0.75, "s"], [IDLE_SEC * 0.75, 0.35, "s"], [IDLE_SEC, 0.35, "s"]]}
    return {"duration": IDLE_SEC, "loop": True, "tracks": tracks, "fx": fx}


def _add(*poses) -> dict:
    out = {}
    for p in poses:
        for n, v in p.items():
            a = out.get(n, (0.0, 0.0, 0.0))
            out[n] = (a[0] + v[0], a[1] + v[1], a[2] + v[2])
    return out


def _planted(rig: vp.Rig, pose: dict, warn: list) -> dict:
    """The pose with both feet planted where they are at rest (leg keys solved by IK)."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    for side in ("back", "front"):
        rig.plant(pose, side, warn=warn)
    return pose


EXTRA: list = []   # clip modules named in VAELOR_EXTRA (work in progress): build_vaelor.py merges their META into rig.json


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    """VAELOR_EXTRA=<a.py>:<b.py> adds each module's clips (its build(rig, warn) -> {name: clip}); its META = {"smears": [...],
    "bursts": {...}, "fx_points": {...}, "rims": [...]} goes into rig.json. Lets a skill in progress build without touching the others."""
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("VAELOR_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict, sizes: dict, grid: int) -> dict:
    rig, warn = vp.Rig(parts), []
    anims = {"idle": idle()}
    import vaelor_states   # hurt, the stagger set, defeated (its META joins rig.json like a skill module's)
    anims.update(vaelor_states.build(rig, warn))
    EXTRA.append(vaelor_states)
    _extra(rig, warn, anims)
    import vaelor_attacks   # the reworked attacks replace the first versions (wip/)
    anims.update(vaelor_attacks.build(rig, warn))
    EXTRA.append(vaelor_attacks)
    import vaelor_enter   # how he comes into a fight
    anims["enter"] = vaelor_enter.enter(rig)
    for w in warn:
        print("WARN", w)
    return anims
