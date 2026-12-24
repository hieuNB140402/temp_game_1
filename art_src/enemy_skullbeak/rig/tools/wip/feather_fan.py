"""Feather Fan (atk_skullbeak_fan), two hits from the ground, built in with SKULLBEAK_EXTRA. Danced anew on 2026-12-24 as a real bird fans:
  - the downstroke is made with the wing straight from the shoulder to the feathers, the wrist leading and the tips trailing (springs);
  - the upstroke is made with the wrist folded and the feathers hanging, so the wing never swings back the way it came;
  - the body answers the wings: it sinks as they rise and is thrown up and back as they beat; the skull stays on the hero.
  atk_fan_1   a small beat to gather, the wings go up and hold (0.52 .. 0.60 s), one great beat of both (a feather leaves at RELEASE_1)
  atk_fan_2   a deep crouch under raised wings, a beat so strong that it lifts the bird off the stones (RELEASE_2), and it lands
Never turn a wing's inner part under the body: the shoulder is left empty and the wing looks broken."""
import math

import skullbeak_bake as bk
import skullbeak_pose as vp
from skullbeak_states import body, wing

RELEASE_1, HIT_1, END_1 = 0.70, 0.92, 1.12
RELEASE_2, HIT_2, END_2 = 0.36, 0.56, 1.15

HIGH = {**wing("l", -4, 116, 8), **wing("r", 8, 102, 8)}        # straight, thrown up and back
LEVEL = {**wing("l", -18, 100, 10), **wing("r", 2, 66, 10)}     # straight, on the way down
LOW = {**wing("l", -34, 64, 0), **wing("r", -12, 14, 0)}        # the end of the beat
CUP = {**wing("l", -30, 42, -14), **wing("r", -20, -8, -14)}    # the feathers go on when the arm has stopped
LIFT = {**wing("l", 18, 34, -22), **wing("r", 24, 26, -22)}     # the upstroke: wrists first, feathers hanging
GATHER = {**body(4, 16, 1, 1, -2, -2, 4, -4), **LIFT}


def build(rig: vp.Rig, warn: list) -> dict:
    P = vp.add
    sink = {**body(8, 20, 3, 6, -4, -5, 4, -8), **LIFT}
    small = {**body(-4, -8, 1, 3, 1, 0, 10, 8), **wing("l", -16, 60, 0), **wing("r", -2, 20, 0)}
    coil = {**body(16, 26, 5, 8, -6, -7, 2, -12), **HIGH}
    beat = {**body(2, 2, 2, 6, -2, -4, 26, 6), **LEVEL}
    full = {**body(4, -16, 4, 11, -4, -8, 34, 16), **LOW}
    after = {**body(2, -10, 3, 8, -3, -6, 26, 10), **CUP}
    k1 = [(0.0, {}, "s"), (0.13, P(LIFT, body(4, 10, 1, 2, -1, -1, 0, -4)), "s"), (0.25, small, "i"), (0.31, P(small, wing("l", 0, -14, -8), wing("r", -4, -14, -8)), "o"),
          (0.41, sink, "s"), (0.52, coil, "o"), (0.60, P(coil, {"pelvis": (3, 5, 0)}, wing("l", 2, 4, 5), wing("r", 3, 4, 5)), "s"),
          (0.67, beat, "i"), (0.74, full, "l"), (0.84, after, "o"), (0.98, P(sink, {"pelvis": (-2, -8, 0)}), "s"), (END_1, GATHER, "s")]

    squat = {**body(18, 34, 6, 6, -7, -7, 2, -14), **HIGH}
    push = {**body(4, -14, 3, 8, -3, -5, 28, 6), **LEVEL, "@l": (0, 0, 0), "@r": (0, 0, 0)}
    fly = {**body(6, -58, 6, 14, -5, -10, 36, 20), **LOW, "@l": (4, 14, 26), "@r": (2, 18, 30), "air": (1, 0, 0)}
    top = {**body(8, -70, 5, 11, -4, -8, 28, 14), **CUP, "@l": (0, 12, 22), "@r": (0, 16, 26), "air": (1, 0, 0)}
    drop = {**body(6, -26, 3, 6, -2, -4, 12, 2), **wing("l", 8, 70, 4), **wing("r", 18, 56, 4), "@l": (-2, 2, 6), "@r": (0, 2, 8), "air": (1, 0, 0)}
    land = {**body(2, 30, -1, -6, 3, 5, 8, -10), **wing("l", 14, 44, 6), **wing("r", 20, 40, 6)}
    k2 = [(0.0, GATHER, "s"), (0.13, squat, "s"), (0.25, P(squat, {"pelvis": (2, 6, 0)}, wing("l", 2, 5, 6), wing("r", 3, 5, 6)), "s"),
          (0.32, push, "i"), (0.39, fly, "l"), (0.48, top, "o"), (0.58, drop, "i"), (0.64, land, "l"), (0.70, P(land, {"pelvis": (0, 5, 0)}, wing("l", -4, -14, -8), wing("r", -4, -14, -8)), "o"),
          (0.92, P(body(0, 4, 0, 1, 0, 0, 0, 0), wing("l", 5, 4, -3), wing("r", 5, 4, -3)), "s"), (END_2, {}, "s")]
    shiver = lambda t0, t1: lambda t: {"wing_l_outer": (0, 0, 2.2 * math.sin(math.tau * 13 * t)), "wing_r_outer": (0, 0, -2.2 * math.sin(math.tau * 13 * t)), "torso": (0, 0, 0.8 * math.sin(math.tau * 13 * t))} if t0 < t < t1 else {}
    e1 = [[0.0, 0.0, "l"], [0.34, 0.0, "l"], [0.5, 1.0, "s"], [0.8, 1.0, "l"], [1.0, 0.0, "s"], [END_1, 0.0, "l"]]
    e2 = [[0.0, 0.0, "l"], [0.16, 1.0, "s"], [0.5, 1.0, "l"], [0.7, 0.0, "s"], [END_2, 0.0, "l"]]
    return {"atk_fan_1": {"duration": END_1, "loop": False, "hit": HIT_1, "tracks": bk.bake(rig, k1, END_1, warn, sway=shiver(0.50, 0.61)), "fx": {"eyes": e1}},
            "atk_fan_2": {"duration": END_2, "loop": False, "hit": HIT_2, "tracks": bk.bake(rig, k2, END_2, warn, sway=shiver(0.13, 0.26)), "fx": {"eyes": e2}}}
