"""Vaelor S4, Gầm Thét Long Tộc (Draconic Roar): three sonic rings, one clip per ring (atk_roar_1..3), built in with VAELOR_EXTRA.

The owner's GIF (07_skill4_draconic_roar.gif, 2.66 s): he draws a breath and rears, the eyes and the chest rune blazing, then roars; three
rings leave the mouth about 0.42 s apart and fly left to the hero. Stretched about 2x: each ring has its own wind-up (a recoil of the head,
a still hold with the glint, then the thrust that throws the ring), so the hero can read every launch.

Timing of every clip (s): the ring is born at the mouth on the thrust, 0.52 s before its "hit" (it swells there 0.12 s, then flies 0.40 s;
VaelorRoarHud draws it from data/enemies.json "ring"). The hit is the ring reaching the hero's chest. Feet stay planted (approach none).
FX params: eyes (EnemyRigFx), roar_rim (a hard orange rim round the head while he roars, META "rims").
"""

import vaelor_pose as vp
from vaelor_anims import _add, _planted
from vaelor_moves import _keep_up, _clip

BORN = 0.52          # the ring leaves the mouth this long before the hit (the thrust)
HIT1, HIT2, HIT3 = 1.22, 0.80, 0.84
DUR1, DUR2, DUR3 = 1.30, 0.88, 1.80

# roar_mouth: where a ring is born, a little in front of the mouth so the swelling ring does not cover his face
META = {"rims": [{"param": "roar_rim", "parts": ["head"], "inner": "ff8a2a", "outer": "6a1410", "lift": 0.35}],
        "fx_points": {"roar_mouth": ["head", [-68.0, -16.0]]}}


def _p(rig: vp.Rig, pose: dict, warn: list) -> dict:
    """Feet planted where they are at rest, the sword kept above the floor."""
    return _keep_up(rig, _planted(rig, pose, warn), warn)


def _jit(pose: dict, k: float) -> dict:
    """A small shudder of the roar (k = +-1): head, chest and claws shake against each other."""
    return _add(pose, {"torso": (0, 0, 0.8 * k), "head": (0, 0, -1.6 * k), "pelvis": (0, 0.6 * k, 0), "hand_front": (0, 0, 2.0 * k),
                       "arm_front_forearm": (0, 0, -1.0 * k), "cape": (0, 0, -1.4 * k)})


def roar(rig: vp.Rig, warn: list) -> dict:
    """1: a breath drawn in, he rears (head back, chest out, the claw spread, the sword hanging), holds, then thrusts his head at the hero
    and roars: ring 1. 2 and 3: the head snaps back, holds, and thrusts again (3 the widest); after ring 3 he settles back to rest."""
    inhale = {"pelvis": (4, -3, 1), "torso": (0, 0, 4), "head": (0, 0, 7), "cape": (0, 0, -3), "loincloth": (0, 0, 2),
              "arm_front_upper": (0, 0, -8), "arm_front_forearm": (0, 0, -6), "hand_front": (0, 0, -8),
              "arm_back_upper": (0, 0, -3), "arm_back_forearm": (0, 0, -2), "sword": (0, 0, -4)}
    rear = {"pelvis": (5, -6, 3), "torso": (0, 0, 12), "head": (0, 0, 20), "cape": (0, 0, -6), "loincloth": (0, 0, 3),
            "arm_front_upper": (0, 0, -18), "arm_front_forearm": (0, 0, -14), "hand_front": (0, 0, -16),
            "arm_back_upper": (0, 0, -6), "arm_back_forearm": (0, 0, -4), "sword": (0, 0, -12)}
    still = _add(rear, {"pelvis": (1, -1, 0), "torso": (0, 0, 1), "head": (0, 0, 2), "hand_front": (0, 0, -3)})
    shout = {"pelvis": (-12, 6, -1), "torso": (0, 0, -8), "head": (-8, 2, -5), "cape": (0, 0, -16), "loincloth": (0, 0, -6),
             "arm_front_upper": (0, 0, -40), "arm_front_forearm": (0, 0, -24), "hand_front": (0, 0, -24),
             "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 4), "sword": (0, 0, 4)}
    k_inhale, k_rear, k_still, k_shout = (_p(rig, q, warn) for q in (inhale, rear, still, shout))
    k_a, k_b = _p(rig, _jit(shout, 1.0), warn), _p(rig, _jit(shout, -1.0), warn)
    out = {}
    e, r = "eyes", "roar_rim"
    out["atk_roar_1"] = _clip(rig, [(0.0, {}, "s", {e: 0.35, r: 0.0}), (0.30, k_inhale, "s", {e: 0.7, r: 0.0}),
                                    (0.50, k_rear, "o", {e: 1.0, r: 0.7}), (0.64, k_still, "s", {e: 1.0, r: 0.8}),
                                    (0.70, k_shout, "o", {e: 1.0, r: 1.0}), (0.82, k_a, "s", {}), (0.92, k_b, "s", {}),
                                    (1.02, k_a, "s", {}), (1.12, k_b, "s", {}), (1.22, k_a, "s", {r: 0.8}), (1.30, k_shout, "s", {r: 0.7})],
                            DUR1, hit=HIT1)
    # 2 -----------------------------------------------------------------------------------------------------------------------------
    back2 = _add(shout, {"pelvis": (6, -4, 1), "torso": (0, 0, 7), "head": (8, -2, 14), "hand_front": (0, 0, 8), "cape": (0, 0, 6),
                         "arm_front_upper": (0, 0, 10)})
    still2 = _add(back2, {"head": (0, 0, 2), "torso": (0, 0, 1)})
    shout2 = _add(shout, {"pelvis": (-2, 1, 0), "torso": (0, 0, -1), "head": (0, 0, -2), "arm_front_upper": (0, 0, -3), "cape": (0, 0, -3)})
    k_back2, k_still2, k_shout2 = (_p(rig, q, warn) for q in (back2, still2, shout2))
    k_a2, k_b2 = _p(rig, _jit(shout2, 1.0), warn), _p(rig, _jit(shout2, -1.0), warn)
    out["atk_roar_2"] = _clip(rig, [(0.0, k_shout, "s", {e: 1.0, r: 0.7}), (0.12, k_back2, "o", {r: 0.8}), (0.24, k_still2, "s", {r: 0.9}),
                                    (0.28, k_shout2, "o", {r: 1.0}), (0.40, k_a2, "s", {}), (0.50, k_b2, "s", {}), (0.60, k_a2, "s", {}),
                                    (0.70, k_b2, "s", {}), (0.80, k_a2, "s", {r: 0.8}), (0.88, k_shout2, "s", {r: 0.7})],
                            DUR2, hit=HIT2)
    # 3: the widest roar, then he settles --------------------------------------------------------------------------------------------
    back3 = _add(shout2, {"pelvis": (8, -6, 1), "torso": (0, 0, 9), "head": (9, -3, 18), "hand_front": (0, 0, 10), "cape": (0, 0, 8),
                          "arm_front_upper": (0, 0, 14)})
    still3 = _add(back3, {"head": (0, 0, 2), "torso": (0, 0, 1), "pelvis": (1, -1, 0)})
    shout3 = _add(shout, {"pelvis": (-4, 2, -1), "torso": (0, 0, -3), "head": (-3, 1, -3), "arm_front_upper": (0, 0, -6),
                          "arm_front_forearm": (0, 0, -4), "hand_front": (0, 0, -6), "cape": (0, 0, -6), "arm_back_upper": (0, 0, 2)})
    settle = {"pelvis": (2, 2, 0), "torso": (0, 0, 2), "head": (0, 0, 3), "cape": (0, 0, -3),
              "arm_front_upper": (0, 0, -4), "arm_front_forearm": (0, 0, -3), "hand_front": (0, 0, -4)}
    k_back3, k_still3, k_shout3, k_settle = (_p(rig, q, warn) for q in (back3, still3, shout3, settle))
    k_a3, k_b3 = _p(rig, _jit(shout3, 1.0), warn), _p(rig, _jit(shout3, -1.0), warn)
    out["atk_roar_3"] = _clip(rig, [(0.0, k_shout2, "s", {e: 1.0, r: 0.7}), (0.14, k_back3, "o", {r: 0.8}), (0.28, k_still3, "s", {r: 1.0}),
                                    (0.32, k_shout3, "o", {r: 1.0}), (0.44, k_a3, "s", {}), (0.54, k_b3, "s", {}), (0.64, k_a3, "s", {}),
                                    (0.74, k_b3, "s", {}), (0.84, k_a3, "s", {r: 0.9}), (0.98, k_shout3, "s", {r: 0.6}),
                                    (1.36, k_settle, "s", {e: 0.6, r: 0.0}), (DUR3, {}, "s", {e: 0.35})],
                            DUR3, hit=HIT3)
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    return roar(rig, warn)
