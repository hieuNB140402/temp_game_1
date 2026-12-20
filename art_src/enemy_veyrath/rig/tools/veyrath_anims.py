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


HURT_SEC = 0.45


def hurt(rig: vp.Rig, warn: list) -> dict:
    """Hit from the left (the hero's side): he snaps back from the waist, the head jerks, the jaw gapes, the wings flare up, the free
    claw and the tail fly back; the feet stay planted. The battle cuts to idle about 0.2 s in (UnitActor.play_hurt), so the peak is early."""
    peak = {"pelvis": (9, 3, 4), "torso": (0, 0, 7), "head": (0, 0, 10), "jaw": (0, 0, -14),
            "wing_front_inner": (0, 0, -9), "wing_front_outer": (0, 0, -7), "wing_back": (0, 0, 8),
            "arm_back_upper": (0, 0, -6), "arm_back_forearm": (0, 0, -8), "scythe": (0, 0, 6),
            "arm_front_upper": (0, 0, -14), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -12),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, -8), "tail_tip": (0, 0, -12)}
    back = {"pelvis": (4, 1, 2), "torso": (0, 0, 3), "head": (0, 0, 3), "jaw": (0, 0, -6),
            "wing_front_inner": (0, 0, -3), "wing_front_outer": (0, 0, -2), "wing_back": (0, 0, 3),
            "arm_back_upper": (0, 0, -2), "arm_back_forearm": (0, 0, -3), "scythe": (0, 0, 2),
            "arm_front_upper": (0, 0, -5), "arm_front_forearm": (0, 0, -3), "hand_front": (0, 0, -4),
            "loincloth": (0, 0, -4), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 8)}
    for pose in (peak, back):
        for side in ("back", "front"):
            rig.plant(pose, side, warn=warn)
    keys = [(0.0, {}, "s"), (0.07, peak, "o"), (0.2, back, "s"), (HURT_SEC, {}, "s")]
    return {"duration": HURT_SEC, "loop": False, "tracks": vp.tracks(keys, list(rig.parts))}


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


# Stunned: sunk on bent knees, slumped forward from the waist, head hanging, jaw slack, wings and arms drooping, tail on the floor
STUNNED = {"pelvis": (6, 14, 3), "torso": (0, 0, -12), "head": (0, 0, -14), "jaw": (0, 0, -10),
           "wing_front_inner": (0, 0, 12), "wing_front_outer": (0, 0, 10), "wing_back": (0, 0, -10),
           "arm_back_upper": (0, 0, 14), "arm_back_forearm": (0, 0, 8), "scythe": (0, 0, -6),
           "arm_front_upper": (0, 0, 16), "arm_front_forearm": (0, 0, 12), "hand_front": (0, 0, 10),
           "loincloth": (0, 0, -4), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 10)}
STUNNED_SEC = 2.4


def stagger(rig: vp.Rig, warn: list) -> dict:
    """The Break gauge is full: knocked upright and back (a bigger hurt), a stumble forward, then he sinks into the stunned slump."""
    reel = {"pelvis": (14, 2, 8), "torso": (0, 0, 12), "head": (0, 0, 16), "jaw": (0, 0, -18),
            "wing_front_inner": (0, 0, -14), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 12),
            "arm_back_upper": (0, 0, -8), "arm_back_forearm": (0, 0, -10), "scythe": (0, 0, 10),
            "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -14), "hand_front": (0, 0, -14),
            "loincloth": (0, 0, 12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}
    stumble = {"pelvis": (10, 8, -2), "torso": (0, 0, -6), "head": (0, 0, -8), "jaw": (0, 0, -12),
               "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -4),
               "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, -4),
               "arm_front_upper": (0, 0, 6), "arm_front_forearm": (0, 0, 6), "hand_front": (0, 0, 4),
               "loincloth": (0, 0, -6), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 6)}
    sink = _add(STUNNED, {"pelvis": (0, 3, 0), "torso": (0, 0, -2), "head": (0, 0, -3)})
    keys = [(0.0, {}, "s"), (0.1, _planted(rig, reel, warn), "o"), (0.32, _planted(rig, stumble, warn), "s"),
            (0.55, _planted(rig, sink, warn), "o"), (0.8, _planted(rig, STUNNED, warn), "s")]
    return {"duration": 0.8, "loop": False, "next": "stunned", "tracks": vp.tracks(keys, list(rig.parts))}


def stunned(rig: vp.Rig, warn: list) -> dict:
    """Loop while staggered: the slump holds; the head lolls, the jaw works, the wings twitch, the tail tip flicks."""
    base = _planted(rig, STUNNED, warn)
    tracks = vp.tracks([(0.0, base, "l"), (STUNNED_SEC, base, "l")], list(rig.parts))
    tracks += [_w("head", 0.0, rot=3.0), _w("jaw", 0.15, rot=2.0), _w("torso", 0.05, dy=2.0, rot=1.0),
               _w("wing_front_inner", 0.2, rot=2.0), _w("wing_front_outer", 0.3, rot=1.5), _w("wing_back", 0.22, rot=-1.5),
               _w("hand_front", 0.4, rot=2.0), _w("tail_tip", 0.35, rot=3.0)]
    return {"duration": STUNNED_SEC, "loop": True, "tracks": tracks}


def hurt_stunned(rig: vp.Rig, warn: list) -> dict:
    """A hit while stunned (the +30% turn): a flinch inside the slump, then back to it (UnitActor plays stunned after)."""
    base = _planted(rig, STUNNED, warn)
    flinch = _planted(rig, _add(STUNNED, {"pelvis": (5, -2, 3), "torso": (0, 0, 6), "head": (0, 0, 10), "jaw": (0, 0, -8),
                                          "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 5),
                                          "tail_tip": (0, 0, -8)}), warn)
    keys = [(0.0, base, "s"), (0.07, flinch, "o"), (0.4, base, "s")]
    return {"duration": 0.4, "loop": False, "next": "stunned", "tracks": vp.tracks(keys, list(rig.parts))}


def recover(rig: vp.Rig, warn: list) -> dict:
    """The stagger ends: he pushes up off his knees, the head comes up and shakes once, the wings snap open, back to idle."""
    up = {"pelvis": (4, 4, -2), "torso": (0, 0, -4), "head": (0, 0, 6), "jaw": (0, 0, -6),
          "wing_front_inner": (0, 0, -12), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 10),
          "arm_back_upper": (0, 0, -4), "arm_back_forearm": (0, 0, -4), "scythe": (0, 0, 4),
          "arm_front_upper": (0, 0, -8), "arm_front_forearm": (0, 0, -6), "hand_front": (0, 0, -6),
          "loincloth": (0, 0, 6), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)}
    shake = {"pelvis": (1, 1, 0), "head": (0, 0, -6), "jaw": (0, 0, -3),
             "wing_front_inner": (0, 0, -4), "wing_front_outer": (0, 0, -3), "wing_back": (0, 0, 3),
             "tail_base": (0, 0, 3), "tail_tip": (0, 0, 5)}
    keys = [(0.0, _planted(rig, STUNNED, warn), "s"), (0.3, _planted(rig, up, warn), "o"), (0.5, _planted(rig, shake, warn), "s"),
            (0.9, {}, "s")]
    return {"duration": 0.9, "loop": False, "next": "idle", "tracks": vp.tracks(keys, list(rig.parts))}


SCYTHE_TIP = (-82.0, 122.0)   # the blade's tip in scythe-joint space (kit marker scythe_tip)
DEATH_SEC = 2.8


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


def defeated(rig: vp.Rig, warn: list) -> dict:
    """The killing blow: thrown back once more (eyes flare), a stumble, the scythe comes down and bites into the floor, the knees give,
    the wings collapse and he slumps over the haft; the eyes go out, black ash rises and he burns away from the wing tips down."""
    reel = {"pelvis": (16, 0, 10), "torso": (0, 0, 14), "head": (0, 0, 18), "jaw": (0, 0, -20),
            "wing_front_inner": (0, 0, -16), "wing_front_outer": (0, 0, -12), "wing_back": (0, 0, 14),
            "arm_back_upper": (0, 0, -10), "arm_back_forearm": (0, 0, -12), "scythe": (0, 0, 12),
            "arm_front_upper": (0, 0, -24), "arm_front_forearm": (0, 0, -16), "hand_front": (0, 0, -16),
            "loincloth": (0, 0, 14), "tail_base": (0, 0, -14), "tail_tip": (0, 0, -18)}
    stumble = {"pelvis": (8, 12, -4), "torso": (0, 0, -10), "head": (0, 0, -12), "jaw": (0, 0, -14),
               "wing_front_inner": (0, 0, 8), "wing_front_outer": (0, 0, 6), "wing_back": (0, 0, -6),
               "arm_back_upper": (0, 0, 12), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, -6),
               "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 6),
               "loincloth": (0, 0, -8), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 8)}
    kneel = {"pelvis": (6, 40, 4), "torso": (0, 0, -14), "head": (0, 0, -16), "jaw": (0, 0, -14),
             "wing_front_inner": (0, 0, 22), "wing_front_outer": (0, 0, 18), "wing_back": (0, 0, -18),
             "arm_back_upper": (0, 0, 10), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, 0),
             "arm_front_upper": (0, 0, 20), "arm_front_forearm": (0, 0, 14), "hand_front": (0, 0, 10),
             "loincloth": (0, 0, -6), "tail_base": (0, 0, 14), "tail_tip": (0, 0, -16)}   # the tail lies along the floor
    slump = _add(kneel, {"pelvis": (0, 4, 2), "torso": (0, 0, -10), "head": (0, 0, -10), "jaw": (0, 0, -4),
                         "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -4),
                         "arm_back_upper": (0, 0, 4), "arm_front_upper": (0, 0, 4), "tail_base": (0, 0, -4), "tail_tip": (0, 0, 2)})
    kneel, slump = _planted(rig, kneel, warn), _planted(rig, slump, warn)
    _plant_scythe(rig, kneel); _plant_scythe(rig, slump)
    keys = [(0.0, {}, "s"), (0.12, _planted(rig, reel, warn), "o"), (0.45, _planted(rig, stumble, warn), "s"),
            (0.85, kneel, "i"), (1.2, slump, "o"), (DEATH_SEC, slump, "l")]
    fx = {"eyes": [[0.0, 0.0, "s"], [0.12, 1.0, "o"], [0.5, 1.0, "s"], [0.85, 0.8, "i"], [1.3, 0.0, "s"], [DEATH_SEC, 0.0, "l"]],
          "smoke": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [1.9, 1.0, "s"], [2.6, 1.0, "l"], [DEATH_SEC, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.9, 0.0, "s"], [2.6, 1.0, "l"], [DEATH_SEC, 1.0, "l"]]}
    return {"duration": DEATH_SEC, "loop": False, "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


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
    anims = {"idle": idle(), "hurt": hurt(rig, warn), "stagger": stagger(rig, warn), "stunned": stunned(rig, warn),
             "hurt_stunned": hurt_stunned(rig, warn), "recover": recover(rig, warn), "defeated": defeated(rig, warn)}
    import veyrath_moves   # the attack clips (imports this module's helpers)
    anims.update(veyrath_moves.build(rig, warn))
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
