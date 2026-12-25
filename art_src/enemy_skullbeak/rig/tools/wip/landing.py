"""The Skullbeak comes in (UnitEntrance, clip "enter"), built in with SKULLBEAK_EXTRA: it glides down out of the upper right corner, rears up and beats once against the
air to brake, its claws find the stones, it sinks into its weight, folds its wings, and the skull's jaw claps shut: the first name on the list.
The way is WAY (battle pt from its place, right and down); the wings are always straight on the way down and fold on the way up (feather_fan.py)."""
import skullbeak_bake as bk
import skullbeak_pose as vp
from skullbeak_states import body, wing
from wip.skyfall_dive import BRAKE, GLIDE, HANG, HIGH, LIFT, LOW, SWEPT, TUCK, feet, fly, w

TOUCH, CLAP, DUR = 0.66, 1.02, 1.3
# it falls out of the corner, and the one beat (0.36 to 0.46) stops it dead in the air, even lifts it a little
WAY = [(0.0, 425, -620, "l"), (0.10, 318, -462, "l"), (0.24, 160, -214, "l"), (0.31, 96, -126, "l"), (0.38, 58, -92, "o"), (0.47, 40, -106, "s"), (0.56, 16, -70, "s"), (TOUCH, 0, 0, "i")]


def way(t: float) -> tuple:
    for (t0, x0, y0, _), (t1, x1, y1, e) in zip(WAY, WAY[1:]):
        if t < t1:
            u = vp.ease((t - t0) / (t1 - t0), e)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return 0.0, 0.0


def build(rig: vp.Rig, warn: list) -> dict:
    reach, near = feet((-26, 4, -16), (-14, 6, -14)), feet((-8, 2, -6), (-4, 4, -6))
    sunk = {**body(4, 34, -2, -9, -4, -4, 6, -16), **LIFT, "@l": (0, 0, 0), "@r": (0, 0, 0)}
    half = {**body(2, 12, 0, 0, 3, 8, 24, 4), **w((10, 16, -10), (13, 12, -10))}
    call = {**body(0, 5, 1, 5, 5, 12, 34, 5), **w((3, 4, -3), (4, 3, -3))}
    clap = {**body(-2, 9, -1, -5, -3, -7, 0, -5)}
    keys = [(0.0, fly(0, 0, -40, SWEPT, TUCK, 4), "s"), (0.18, fly(0, 0, -44, SWEPT, TUCK, 14), "s"), (0.27, fly(0, 0, -16, GLIDE, HANG, 20), "s"), (0.335, fly(0, 0, 30, HIGH, reach, 34, 18), "s"),
            (0.385, fly(0, 0, 38, BRAKE, reach, 38, 24), "o"), (0.47, fly(0, -6, 18, LOW, reach, 28, 24), "l"), (0.56, fly(0, 0, 8, w((-8, 74, 4), (2, 48, 4)), near, 18, 12), "s"),
            (TOUCH, {**body(0, 8, 5, 2, -2, -4, 14, 2), **w((4, 60, 0), (10, 44, 0)), "@l": (0, 0, 0), "@r": (0, 0, 0), "air": (0, 0, 0)}, "l"),
            (0.75, vp.add(sunk, {"pelvis": (0, 9, 0), "torso": (0, 0, -3)}), "o"), (0.89, half, "s"), (0.96, call, "s"),
            (CLAP, clap, "i"), (1.10, vp.add(clap, {"pelvis": (0, -3, 0)}), "s"), (DUR, {}, "s")]
    return {"enter": {"duration": DUR, "loop": False, "next": "idle", "tracks": bk.bake(rig, keys, DUR, warn),
                      "fx": {"eyes": [[0.0, 0.0, "l"], [0.9, 0.0, "l"], [CLAP, 1.0, "s"], [1.12, 1.0, "l"], [DUR, 0.0, "s"]]}}}


META = {"enter": {"hidden": 0.0, "shakes": [[0.42, 4.0, 0.1], [TOUCH, 7.0, 0.14]], "path": [[round(i / 30, 3), *(round(v, 1) for v in way(i / 30 + 1e-6))] for i in range(21)]}}
