"""The Skullbeak's clips for rig.json (states here, the attacks in wip/). Rig px: 4 = 1 art px; + rot = clockwise; it faces left.
The wing behind the head (wing_l) lifts with + rot, the front wing (wing_r) with - rot; the jaw opens with - rot."""
import math
import sys

import skullbeak_pose as vp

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
META = {"fx_points": {"over_skull": ["pelvis", [-122.0, -132.0]]},   # above the hanging skull of the slump
        "loops": [{"param": "spark", "sheet": V + "feather_puff", "at": "chest", "loop": False},
                  {"param": "stars", "sheet": V + "stun_stars", "at": "over_skull", "loop": True},
                  {"param": "plumes", "sheet": V + "feather_fall", "at": "ground_mid", "loop": False},
                  {"param": "dust", "sheet": V + "dust_puff", "at": "ground_mid", "loop": False}]}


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


def hurt(rig: vp.Rig, warn: list) -> dict:
    """Struck from the left: the chest snaps back, the skull whips up with the beak gaping, the wings flare, plumes fly loose."""
    peak = rig.planted(vp.add(wings(13, 16, 12), {"pelvis": (10, 4, 3), "torso": (0, 0, 10), "neck": (0, 0, 8), "head": (0, 0, 16), "jaw": (0, 0, -16), "tail": (0, 0, 12)}), warn)
    back = rig.planted(vp.add(wings(-5, -7, -6), {"pelvis": (4, 5, 1), "torso": (0, 0, 2), "neck": (0, 0, -4), "head": (0, 0, -5), "jaw": (0, 0, -6), "tail": (0, 0, -6)}), warn)
    return _clip(rig, [(0.0, {}, "s"), (0.07, peak, "o"), (0.23, back, "s"), (0.5, {}, "s")], 0.5, {"spark": _pulse(0.02, 0.5)})


# stunned: sunk on bent legs, the chest hanging forward, the skull lolling at the knees, the wings dropped to the stones
SLUMP = {"pelvis": (6, 26, 2), "torso": (0, 0, -15), "neck": (0, 0, -10), "head": (0, 0, -16), "jaw": (0, 0, -9), "tail": (0, 0, 7),
         "wing_r_inner": (0, 0, 27), "wing_r_outer": (0, 0, 2), "wing_r_tips": (0, 0, 8), "wing_l_inner": (0, 0, 2), "wing_l_outer": (0, 0, 14), "wing_l_tips": (0, 0, 22)}


def stagger(rig: vp.Rig, warn: list) -> dict:
    """Break: thrown upright with both wings flung open, a lurch forward, then it sinks into the slump."""
    reel = rig.planted(vp.add(wings(22, 26, 16), {"pelvis": (16, 2, 6), "torso": (0, 0, 15), "neck": (0, 0, 10), "head": (0, 0, 20), "jaw": (0, 0, -22), "tail": (0, 0, 16)}), warn)
    lurch = rig.planted(vp.mix(vp.add(wings(-4, -6, -8), {"pelvis": (8, 10, -2), "torso": (0, 0, -6), "head": (0, 0, -4), "jaw": (0, 0, -14)}), SLUMP, 0.25), warn)
    sink = rig.planted(vp.add(SLUMP, {"pelvis": (0, 5, 0), "torso": (0, 0, -3), "head": (0, 0, -5)}), warn)
    keys = [(0.0, {}, "s"), (0.1, reel, "o"), (0.2, reel, "l"), (0.42, lurch, "s"), (0.64, sink, "s"), (0.85, rig.planted(SLUMP, warn), "s")]
    return _clip(rig, keys, 0.85, {"spark": _pulse(0.02, 0.85), "stars": _hold(0.62, 0.85), "dust": _pulse(0.6, 0.85)}, "stunned")


def stunned(rig: vp.Rig, warn: list) -> dict:
    """Loop: the slump sways, the skull rolls from side to side under the circling sparks, the wing tips drag."""
    dur, keys = 2.4, []
    for i in range(17):
        t = i / 16
        keys.append((t * dur, rig.planted(vp.add(SLUMP, {
            "pelvis": (3.0 * _s(t, 0.0), 1.5 * _s(t * 2, 0.1), 0), "torso": (0, 0, 2.2 * _s(t, 0.05)), "neck": (0, 0, 3.0 * _s(t, 0.12)), "head": (0, 0, 5.0 * _s(t, 0.2)),
            "jaw": (0, 0, 3.0 * _s(t * 2, 0.2)), "wing_r_inner": (0, 0, 1.8 * _s(t, 0.1)), "wing_r_outer": (0, 0, 1.6 * _s(t, 0.2)), "wing_l_inner": (0, 0, 1.4 * _s(t, 0.12)),
            "wing_l_outer": (0, 0, 1.6 * _s(t, 0.22)), "tail": (0, 0, 2.0 * _s(t, 0.3))}), warn), "l"))
    return _clip(rig, keys, dur, {"stars": _on(dur)}, loop=True)


def hurt_stunned(rig: vp.Rig, warn: list) -> dict:
    base = rig.planted(SLUMP, warn)
    flinch = rig.planted(vp.add(SLUMP, wings(8, 9, 8), {"pelvis": (8, -3, 2), "torso": (0, 0, 9), "head": (0, 0, 15), "jaw": (0, 0, -12)}), warn)
    return _clip(rig, [(0.0, base, "s"), (0.07, flinch, "o"), (0.42, base, "s")], 0.42, {"spark": _pulse(0.02, 0.42), "stars": _on(0.42)}, "stunned")


def recover(rig: vp.Rig, warn: list) -> dict:
    """It heaves up, throws the wings wide with a screech, shakes the skull and settles."""
    dip = rig.planted(vp.add(SLUMP, {"pelvis": (0, 2, 0), "head": (0, 0, -4)}), warn)
    up = rig.planted(vp.add(wings(20, 24, 14), {"pelvis": (2, -2, 0), "torso": (0, 0, 9), "neck": (0, 0, 6), "head": (0, 0, 14), "jaw": (0, 0, -20), "tail": (0, 0, -8)}), warn)
    shake = rig.planted(vp.add(wings(3, 2, -6), {"pelvis": (0, 3, 0), "neck": (0, 0, -5), "head": (0, 0, -9), "jaw": (0, 0, 6)}), warn)
    keys = [(0.0, rig.planted(SLUMP, warn), "s"), (0.12, dip, "s"), (0.36, up, "o"), (0.5, up, "l"), (0.7, shake, "s"), (0.95, {}, "s")]
    return _clip(rig, keys, 0.95, {"stars": [[0.0, 1.0, "l"], [0.12, 0.0, "l"], [0.95, 0.0, "l"]]}, "idle")


def defeated(rig: vp.Rig, warn: list) -> dict:
    """The last blow: flung back with a dying screech, one broken beat of the wings that does not lift it, the legs give, it pitches onto its
    chest with the wings spread over the stones and the skull drops; plumes float down and it burns away to ash."""
    reel = rig.planted(vp.add(wings(24, 28, 18), {"pelvis": (18, 0, 8), "torso": (0, 0, 16), "neck": (0, 0, 10), "head": (0, 0, 24), "jaw": (0, 0, -24), "tail": (0, 0, 16)}), warn)
    beat = rig.planted(vp.add(wings(-16, -14, -16), {"pelvis": (14, 8, 0), "torso": (0, 0, 0), "head": (0, 0, 6), "jaw": (0, 0, -18)}), warn)
    knees = rig.planted({"pelvis": (8, 52, -4), "torso": (0, 0, -16), "neck": (0, 0, -4), "head": (0, 0, 6), "jaw": (0, 0, -16), "tail": (0, 0, -6),
                         "wing_r_inner": (0, 0, -8), "wing_r_outer": (0, 0, -34), "wing_r_tips": (0, 0, -12), "wing_l_inner": (0, 0, -4), "wing_l_outer": (0, 0, 40), "wing_l_tips": (0, 0, 16)}, warn)
    down = rig.planted({"pelvis": (0, 72, -8), "torso": (0, 0, -31), "neck": (0, 0, 24), "head": (0, 0, 34), "jaw": (0, 0, 14), "tail": (0, 0, -16),
                        "wing_r_inner": (0, 0, 62), "wing_r_outer": (0, 0, -36), "wing_r_tips": (0, 0, -12), "wing_l_inner": (0, 0, 24), "wing_l_outer": (0, 0, 66), "wing_l_tips": (0, 0, 14)}, warn)
    bounce = vp.add(down, {"head": (0, 0, 6), "wing_r_outer": (0, 0, -6), "wing_l_outer": (0, 0, 6)})
    d = 2.9
    keys = [(0.0, {}, "s"), (0.1, reel, "o"), (0.26, reel, "l"), (0.46, beat, "s"), (0.74, knees, "i"), (0.8, knees, "l"), (1.04, down, "i"), (1.12, bounce, "o"), (1.24, down, "s"), (d, down, "l")]
    fx = {"spark": _pulse(0.03, d), "dust": _pulse(1.03, d), "plumes": _pulse(0.5, d), "eyes": [[0.0, 0.0, "l"], [0.1, 1.0, "o"], [0.8, 0.8, "l"], [1.3, 0.0, "s"], [d, 0.0, "l"]],
          "smoke": [[0.0, 0.0, "s"], [1.8, 0.0, "s"], [1.85, 1.0, "s"], [2.65, 1.0, "l"], [d, 0.0, "l"]], "fade": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [2.65, 1.0, "l"], [d, 1.0, "l"]]}
    return _clip(rig, keys, d, fx)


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
    for fn in (hurt, stagger, stunned, hurt_stunned, recover, defeated): anims[fn.__name__] = fn(rig, warn)
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn: print("WARN", w)
    return anims
