"""Veyrath's clips for rig.json (CutoutRig track forms: "wave" = amp * sin(TAU * (t / duration * harm + phase)), "keys" = absolute offsets
from rest). Rig px: 4 rig px = 1 art px. Godot 2D: y down, +rot = clockwise. He faces left, so for the front wing (spread up and right)
a negative rot lifts it; the back wing (spread up and left, behind the head) mirrors it.

Round 2 (2026-12-20): idle (approved). Round 3: hurt, stagger / stunned / hurt_stunned / recover (approved); defeated. The kit's own idle (atlas/veyrath_animations.json, 1.6 s, wings 8 to 9 deg) is only a reference:
this one is slower and calmer, like Malvok's, with the wings breathing instead of flapping.
"""

import veyrath_pose as vp

IDLE_SEC = 3.2


def _w(part: str, phase: float, **amp) -> dict:
    return {"part": part, "wave": dict(amp, phase=phase)}


def idle() -> dict:
    tracks = [
        # body: the chest rises and falls, the head follows a beat late, the jaw hangs a little open on the out-breath
        _w("torso", 0.0, dy=3.0, rot=0.5),
        _w("head", 0.08, dy=1.0, rot=1.0),
        _w("jaw", 0.18, rot=-2.5),
        # wings: a slow lift with the in-breath; the outer front wing trails the inner one
        _w("wing_front_inner", 0.04, rot=-3.0),
        _w("wing_front_outer", 0.14, rot=-2.5),
        _w("wing_back", 0.06, rot=2.5),
        # scythe arm: the weight of the blade sways a little behind the breath
        _w("arm_back_upper", 0.12, rot=0.8),
        _w("arm_back_forearm", 0.2, rot=0.6),
        _w("scythe", 0.28, rot=1.0),
        # free claw: the fingers flex
        _w("arm_front_upper", 0.1, rot=-0.8),
        _w("arm_front_forearm", 0.18, rot=0.7),
        _w("hand_front", 0.26, rot=1.4),
        # cloth and tail: follow-through
        _w("loincloth", 0.3, rot=1.5),
        _w("tail_base", 0.05, rot=1.8),
        _w("tail_tip", 0.22, rot=3.5),
    ]
    return {"duration": IDLE_SEC, "loop": True, "tracks": tracks}


def _add(*poses) -> dict:
    out = {}
    for p in poses:
        for n, v in p.items():
            a = out.get(n, (0.0, 0.0, 0.0))
            out[n] = (a[0] + v[0], a[1] + v[1], a[2] + v[2])
    return out


def _planted(rig: vp.Rig, pose: dict, warn: list) -> dict:
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    for side in ("back", "front"):
        rig.plant(pose, side, warn=warn)
    return pose


SCYTHE_TIP = (-82.0, 122.0)   # the blade's tip in scythe-joint space (kit marker scythe_tip)


def _plant_scythe(rig: vp.Rig, pose: dict, y: float = 600.0) -> dict:
    """Turn the scythe at the hand until its tip touches the floor line y (rig px), the nearest such turn to its current one."""
    base = pose.get("scythe", (0.0, 0.0, 0.0))
    best = None
    for k in range(-600, 601):
        r = base[2] + k * 0.1
        ty = rig.point(dict(pose, scythe=(base[0], base[1], r)), "scythe", SCYTHE_TIP)[1]
        if abs(ty - y) < 0.6 and (best is None or abs(k) < abs(best[0])):
            best = (k, r)
    if best is not None:
        pose["scythe"] = (base[0], base[1], round(best[1], 2))
    return pose


EXTRA: list = []   # clip modules named in VEYRATH_EXTRA (work in progress): build_veyrath.py merges their META into rig.json


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    """VEYRATH_EXTRA=<a.py>:<b.py> adds each module's clips (its build(rig, warn) -> {name: clip}); its META = {"smears": [...],
    "bursts": {...}, "fx_points": {...}} goes into rig.json. Lets a skill in progress (rig/tools/wip/) build without touching the others."""
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("VEYRATH_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict, sizes: dict, grid: int) -> dict:
    rig, warn = vp.Rig(parts), []
    import veyrath_states   # hurt, the stagger set, defeated
    anims = {"idle": idle(), **veyrath_states.build(rig, warn)}
    EXTRA.append(veyrath_states)
    import veyrath_moves   # the attack clips (imports this module's helpers)
    anims.update(veyrath_moves.build(rig, warn))
    _extra(rig, warn, anims)
    import veyrath_attacks  # the reworked attacks take over from the old ones
    anims.update(veyrath_attacks.build(rig, warn))
    EXTRA.append(veyrath_attacks)
    import veyrath_enter    # how he comes into a fight
    anims.update(veyrath_enter.build(rig, warn))
    for w in warn:
        print("WARN", w)
    return anims
