"""Feather Fan (atk_skullbeak_fan), two hits from the air, built in with SKULLBEAK_EXTRA. Danced anew on 2026-12-27 (Task 20.182): thrown from the ground
the feather was at the hero before he could be seen to answer it, so the owner sent the bird up and further off:
  atk_fan_1   a crouch, it springs off the stones and backs away up to the right, wings high and body leaning back; one great beat of both wings
              down the slant at the hero, the body thrown after them: a feather leaves at RELEASE_1 and flies FLY s
  atk_fan_2   it treads the air on one small beat (end of the first clip), leans back further, beats harder (RELEASE_2), glides home and lands
The height is the hips' (rig px); the way across is X (battle pt from the hero's place, by s from the wind-up): `path(k)` writes it for the hit data.
  - the downstroke is made with the wing straight from the shoulder to the feathers; the upstroke with the wrist folded and the feathers hanging;
  - never turn a wing's inner part under the body: the shoulder is left empty and the wing looks broken."""
import math

import skullbeak_bake as bk
import skullbeak_pose as vp
from skullbeak_states import body, wing

IMPACT = (1.15, 1.91)            # s, as in data/enemies.json
START = (0.0, 1.35)              # each clip begins here
CUE = (0.0, 1.43)                # when the director takes up the path of each hit (telegraphCueMs)
RELEASE_1, HIT_1, END_1 = 0.71, 1.15, 1.35
RELEASE_2, HIT_2, END_2 = 0.12, 0.56, 1.15
X = [(0.0, 561.6, "l"), (0.22, 566, "s"), (0.36, 592, "s"), (0.56, 660, "s"), (0.68, 676, "o"), (0.78, 666, "s"), (0.94, 662, "s"), (1.14, 628, "s"), (1.24, 632, "s"), (1.42, 682, "s"), (1.55, 666, "s"), (1.75, 654, "s"), (2.12, 574, "s"), (2.30, 561.6, "s")]


def cross(t: float) -> float:
    for (t0, a, _), (t1, b, e) in zip(X, X[1:]):
        if t < t1: return a + (b - a) * vp.ease((t - t0) / (t1 - t0), e)
    return X[-1][1]


def path(k: int) -> list:
    """[[s from the impact, px from the hero], ...] of hit k, from its cue until the next one's."""
    a, b = CUE[k], (CUE + (2.50,))[k + 1]
    return [[round(a + i / 30 - IMPACT[k], 3), round(cross(a + i / 30), 1)] for i in range(int(round((b - a) * 30)) + 1)]


def w(l: tuple, r: tuple) -> dict: return {**wing("l", *l), **wing("r", *r)}


HIGH, LEVEL, LOW, LIFT = w((-4, 116, 8), (8, 102, 8)), w((-18, 100, 10), (2, 66, 10)), w((-34, 64, 0), (-12, 14, 0)), w((18, 34, -22), (24, 26, -22))
CUP, GLIDE = w((-30, 42, -14), (-20, -8, -14)), w((18, 96, 0), (0, 70, 0))
AIR = {"air": (1, 0, 0)}
HANG = {"@l": (6, 14, 26), "@r": (4, 18, 30), **AIR}
KICK = {"@l": (-22, -10, 34), "@r": (-8, -2, 36), **AIR}        # the legs swing forward as the body is thrown after the wings


def fly(dx: float, dy: float, tilt: float, wings: dict, legs: dict = HANG, jaw: float = 6, tail: float = 6) -> dict:
    """In the air: the hips' height and tilt (minus: beak down); the neck and the head make up for it, so it keeps looking at him."""
    h = -tilt * 0.72
    return {**body(dx, dy, tilt, tilt * 0.12, h * 0.35, h * 0.65, jaw, tail), **wings, **legs}


def build(rig: vp.Rig, warn: list) -> dict:
    P = vp.add
    squat = {**body(16, 34, 5, 8, -6, -7, 2, -12), **HIGH}
    up = fly(6, -196, 17, HIGH, HANG, 8, -6)                    # leaning back under raised wings: the draw
    k1 = [(0.0, {}, "s"), (0.11, {**body(6, 18, 2, 4, -3, -3, 0, -6), **LIFT}, "s"), (0.21, squat, "s"), (0.25, P(squat, {"pelvis": (2, 4, 0)}, wing("l", 2, 4, 5), wing("r", 3, 4, 5)), "s"),
          (0.31, {**body(0, -26, 4, 8, -3, -5, 20, 4), **LEVEL}, "i"), (0.38, fly(0, -108, 10, LOW, HANG, 16, 16), "l"), (0.47, fly(2, -160, 10, LIFT), "o"), (0.56, fly(4, -184, 14, HIGH), "s"), (0.65, up, "s"),
          (0.71, fly(-6, -196, 3, LEVEL, HANG, 26, 8), "i"), (0.78, fly(-20, -178, -15, LOW, KICK, 34, 18), "l"), (0.88, fly(-8, -200, -7, CUP, HANG, 24, 12), "o"), (0.99, fly(0, -206, 3, LIFT, HANG, 10), "s"),
          (1.08, fly(2, -198, 6, HIGH), "s"), (1.17, fly(0, -212, 5, LOW, HANG, 8, 12), "s"), (1.26, fly(2, -216, 8, LIFT), "o"), (END_1, fly(5, -208, 15, HIGH, HANG, 8, -4), "s")]
    k2 = [(0.0, fly(5, -208, 15, HIGH, HANG, 8, -4), "s"), (0.07, fly(12, -204, 23, P(HIGH, wing("l", 2, 5, 6), wing("r", 3, 5, 6)), HANG, 4, -10), "s"), (0.12, fly(-4, -206, 4, LEVEL, HANG, 28, 8), "i"),
          (0.19, fly(-28, -182, -21, LOW, KICK, 38, 22), "l"), (0.30, fly(-10, -214, -9, CUP, HANG, 28, 14), "o"), (0.42, fly(0, -216, 3, LIFT, HANG, 12), "s"), (0.51, fly(0, -196, 8, HIGH), "s"),
          (0.61, fly(0, -158, 8, LOW, HANG, 8, 14), "s"), (0.70, fly(0, -112, 9, GLIDE, HANG, 6, 10), "s"), (0.78, {**body(0, -34, 5, 4, -2, -3, 8, 4), **w((8, 78, 4), (14, 60, 4)), "@l": (-2, 2, 6), "@r": (0, 2, 8), **AIR}, "i"),
          (0.84, {**body(2, 28, -1, -6, 3, 5, 8, -10), **w((14, 44, 6), (20, 40, 6))}, "l"), (0.90, {**body(2, 32, -1, -6, 3, 5, 6, -10), **w((10, 30, -2), (16, 26, -2))}, "o"), (END_2, {}, "s")]
    shiver = lambda t0, t1: lambda t: {"wing_l_outer": (0, 0, 2.0 * math.sin(math.tau * 13 * t)), "wing_r_outer": (0, 0, -2.0 * math.sin(math.tau * 13 * t))} if t0 < t < t1 else {}
    e1 = [[0.0, 0.0, "l"], [0.45, 0.0, "l"], [0.60, 1.0, "s"], [0.95, 1.0, "l"], [1.15, 0.0, "s"], [END_1, 0.0, "l"]]
    e2 = [[0.0, 0.0, "l"], [0.08, 1.0, "s"], [0.45, 1.0, "l"], [0.65, 0.0, "s"], [END_2, 0.0, "l"]]
    return {"atk_fan_1": {"duration": END_1, "loop": False, "hit": HIT_1, "tracks": bk.bake(rig, k1, END_1, warn, sway=shiver(0.56, 0.66)), "fx": {"eyes": e1}},
            "atk_fan_2": {"duration": END_2, "loop": False, "hit": HIT_2, "tracks": bk.bake(rig, k2, END_2, warn), "fx": {"eyes": e2}}}
