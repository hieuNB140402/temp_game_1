"""The Skullbeak's clips for rig.json (the idle here, the states in skullbeak_states.py, the attacks in wip/). Rig px: 4 = 1 art px; + rot = clockwise; it faces left.
The wing behind the head (wing_l) lifts with + rot, the front wing (wing_r) with - rot; the jaw opens with - rot."""
import math
import sys

import skullbeak_pose as vp
import skullbeak_states

IDLE_SEC = 2.8
EXTRA: list = []


def _w(part: str, phase: float, **amp) -> dict:
    return {"part": part, "wave": dict(amp, phase=phase)}


def idle(rig: vp.Rig, warn: list) -> dict:
    """A slow, heavy breath on bent legs: the hips sink and rise with the feet planted, the wings lift with the in-breath from the wrist
    out (the tips a beat late), the skull bobs behind the chest and turns with one quick bird-like jerk a loop, the beak clacks after it."""
    n = 16
    keys = []
    for i in range(n + 1):
        t = i / n
        s = math.sin(math.tau * t)
        sh = 0.0 if not 0.56 < t < 0.86 else (1.0 if 0.6 < t < 0.8 else 0.5)   # the jerk: out, held, back
        keys.append((t * IDLE_SEC, rig.planted({
            "pelvis": (0, 2.2 - 2.2 * s, 0), "torso": (0, 0, 1.2 * s), "neck": (0, 0, 1.6 * _s(t, 0.08) - 3.0 * sh), "head": (0, 0, 1.4 * _s(t, 0.14) + 9.0 * sh),
            "wing_r_inner": (0, 0, -3.0 * _s(t, 0.04)), "wing_r_outer": (0, 0, -3.0 * _s(t, 0.12)), "wing_r_tips": (0, 0, -3.5 * _s(t, 0.22)),
            "wing_l_inner": (0, 0, 2.6 * _s(t, 0.06)), "wing_l_outer": (0, 0, 2.8 * _s(t, 0.14)), "wing_l_tips": (0, 0, 3.2 * _s(t, 0.24)),
            "tail": (0, 0, 2.6 * _s(t, 0.2))}, warn), "s" if sh in (0.5,) else "l"))
    clack = [[0.0, 0, 0, 0, 1, 1, "s"], [0.55, 0, 0, 0, 1, 1, "s"], [0.7, 0, 0, 14, 1, 1, "s"], [0.76, 0, 0, 0, 1, 1, "o"], [0.8, 0, 0, 11, 1, 1, "s"],
             [0.86, 0, 0, 0, 1, 1, "s"], [1.0, 0, 0, 0, 1, 1, "s"]]
    tr = vp.tracks(keys, list(rig.parts)) + [{"part": "jaw", "keys": [[round(k[0] * IDLE_SEC, 3)] + k[1:] for k in clack]}]
    return {"duration": IDLE_SEC, "loop": True, "tracks": tr}


def _s(t: float, late: float) -> float:
    return math.sin(math.tau * (t - late))


V = "res://assets/sprites/vfx/enemy_skullbeak/"
META = {"fx_points": {"over_skull": ["pelvis", [-40.0, -262.0]], "floor": ["", [500.0, 886.0]]},   # above the hanging skull of the slump
        "loops": [{"param": "spark", "sheet": V + "feather_puff", "at": "chest", "loop": False, "level": True},
                  {"param": "stars", "sheet": V + "stun_crows", "at": "over_skull", "loop": True, "level": True},
                  {"param": "plumes", "sheet": V + "feather_fall", "at": "floor", "loop": False},
                  {"param": "gust", "sheet": V + "lift_gust", "at": "floor", "loop": False},
                  {"param": "dust", "sheet": V + "dust_puff", "at": "floor", "loop": False}]}


def _pulse(t: float, dur: float, width: float = 0.06) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [round(t + width, 3), 0.0, "l"], [dur, 0.0, "l"]]


def _hold(on_at: float, dur: float) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, on_at - 0.005), 0.0, "l"], [on_at, 1.0, "l"], [dur, 1.0, "l"]]


def _on(dur: float) -> list:
    return [[0.0, 1.0, "l"], [dur, 1.0, "l"]]


def wings(inner: float, outer: float, tips: float = 0.0, far: float = 1.0) -> dict:
    """Both wings moved alike: + lifts and opens, - drops and folds them (the far wing by `far` times as much)."""
    return {"wing_r_inner": (0, 0, -inner), "wing_r_outer": (0, 0, -outer), "wing_r_tips": (0, 0, -tips),
            "wing_l_inner": (0, 0, inner * far), "wing_l_outer": (0, 0, outer * far), "wing_l_tips": (0, 0, tips * far)}


def _clip(rig: vp.Rig, keys: list, dur: float, fx: dict, nxt: str = "", loop: bool = False) -> dict:
    out = {"duration": dur, "loop": loop, "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}
    if nxt: out["next"] = nxt
    return out


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("SKULLBEAK_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict) -> dict:
    rig, warn = vp.Rig(parts), []
    anims = {"idle": idle(rig, warn)}
    anims.update(skullbeak_states.build(rig, warn))
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn: print("WARN", w)
    return anims
