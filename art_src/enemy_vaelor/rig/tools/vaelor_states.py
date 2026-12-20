"""Vaelor's state clips: hurt, the stagger set (stagger > stunned loop, hurt_stunned, recover) and defeated. Same language as
vaelor_anims.py; modelled on Veyrath's approved states (art_src/enemy_veyrath/rig/tools/veyrath_anims.py), following the owner's GIFs
(02_hit_hurt: he is knocked back to the right, the sword flung up, iron flakes and sparks; 03_stun: hunched, head hanging, the sword
planted point-down in front of him, soul wisps circling the horns).

Directions: he faces left, +rot = clockwise. torso / head +rot lean back (away from the hero), -rot forward. The sword arm hangs down-left:
+rot swings it forward and up. The cape hangs down-right from his back: -rot flares it out to the right, +rot draws it in.
FX params: eyes, gore (iron flakes and sparks off the chest, EnemyRigBursts), wisps (the stun wisps loop, EnemyRigFx "loops"), smoke, fade.
"""

import vaelor_pose as vp
from vaelor_anims import _add, _planted, _w
from vaelor_moves import _keep_up, _tip_down

HURT_SEC = 0.45
STUNNED_SEC = 2.4
DEATH_SEC = 2.8


def hurt(rig: vp.Rig, warn: list) -> dict:
    """Hit from the left: thrown back from the waist, the head jerks, the sword flies up, the free claw comes up to the chest,
    the cape flares; the feet stay planted. The battle cuts to idle about 0.2 s in, so the peak is early."""
    peak = {"pelvis": (9, 3, 4), "torso": (0, 0, 8), "head": (0, 0, 11),
            "arm_back_upper": (0, 0, 22), "arm_back_forearm": (0, 0, 10), "sword": (0, 0, 14),
            "arm_front_upper": (0, 0, 18), "arm_front_forearm": (0, 0, 28), "hand_front": (0, 0, 10),
            "cape": (0, 0, -10), "loincloth": (0, 0, 10)}
    back = {"pelvis": (4, 1, 2), "torso": (0, 0, 3), "head": (0, 0, 3),
            "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 3), "sword": (0, 0, 5),
            "arm_front_upper": (0, 0, 7), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 4),
            "cape": (0, 0, 4), "loincloth": (0, 0, -4)}
    keys = [(0.0, {}, "s"), (0.07, _keep_up(rig, _planted(rig, peak, warn), warn), "o"), (0.2, _planted(rig, back, warn), "s"), (HURT_SEC, {}, "s")]
    fx = {"gore": [[0.0, 0.0, "s"], [0.02, 1.0, "l"], [0.12, 0.0, "l"], [HURT_SEC, 0.0, "l"]],
          "eyes": [[0.0, 0.4, "s"], [0.07, 1.0, "o"], [HURT_SEC, 0.4, "s"]]}
    return {"duration": HURT_SEC, "loop": False, "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


# Stunned: sunk on bent knees, hunched forward over the sword planted point-down in front, head hanging, the free arm limp, cape drooping
STUNNED = {"pelvis": (6, 16, 3), "torso": (0, 0, -14), "head": (0, 0, -18),
           "arm_back_upper": (0, 0, 85), "arm_back_forearm": (0, 0, -30), "sword": (0, 0, -90),   # the hilt at chest height, the blade upright
           "arm_front_upper": (0, 0, 12), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
           "cape": (0, 0, 8), "loincloth": (0, 0, -6)}


def _stunned(rig: vp.Rig, warn: list, extra: dict = None) -> dict:
    return _tip_down(rig, _planted(rig, _add(STUNNED, extra or {}), warn), warn)


def stagger(rig: vp.Rig, warn: list) -> dict:
    """The Break gauge is full: knocked upright and back (a bigger hurt), a stumble forward, then he sinks onto his sword."""
    reel = {"pelvis": (14, 2, 8), "torso": (0, 0, 13), "head": (0, 0, 18),
            "arm_back_upper": (0, 0, 28), "arm_back_forearm": (0, 0, 14), "sword": (0, 0, 18),
            "arm_front_upper": (0, 0, 22), "arm_front_forearm": (0, 0, 30), "hand_front": (0, 0, 12),
            "cape": (0, 0, -14), "loincloth": (0, 0, 12)}
    stumble = {"pelvis": (10, 9, -2), "torso": (0, 0, -7), "head": (0, 0, -9),
               "arm_back_upper": (0, 0, 60), "arm_back_forearm": (0, 0, -16), "sword": (0, 0, -58),
               "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, 6), "hand_front": (0, 0, 4),
               "cape": (0, 0, 6), "loincloth": (0, 0, -6)}
    keys = [(0.0, {}, "s"), (0.1, _keep_up(rig, _planted(rig, reel, warn), warn), "o"),
            (0.32, _keep_up(rig, _planted(rig, stumble, warn), warn), "s"),
            (0.55, _stunned(rig, warn, {"pelvis": (0, 3, 0), "torso": (0, 0, -2), "head": (0, 0, -3)}), "o"),
            (0.8, _stunned(rig, warn), "s")]
    fx = {"eyes": [[0.0, 0.4, "s"], [0.1, 1.0, "o"], [0.8, 0.1, "s"]], "wisps": [[0.0, 0.0, "s"], [0.6, 0.0, "s"], [0.8, 1.0, "s"]]}
    return {"duration": 0.8, "loop": False, "next": "stunned", "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


def stunned(rig: vp.Rig, warn: list) -> dict:
    """Loop while staggered: the slump on the sword holds; the head lolls, the shoulders tremble, the cape stirs; wisps circle the horns."""
    base = _stunned(rig, warn)
    tracks = vp.tracks([(0.0, base, "l"), (STUNNED_SEC, base, "l")], list(rig.parts))
    tracks += [_w("head", 0.0, rot=3.0), _w("torso", 0.05, dy=2.0, rot=1.0), _w("cape", 0.2, rot=2.5),
               _w("arm_front_upper", 0.3, rot=1.5), _w("hand_front", 0.4, rot=2.0)]
    fx = {"wisps": [[0.0, 1.0, "l"], [STUNNED_SEC, 1.0, "l"]], "eyes": [[0.0, 0.1, "s"], [1.2, 0.3, "s"], [STUNNED_SEC, 0.1, "s"]]}
    return {"duration": STUNNED_SEC, "loop": True, "tracks": tracks, "fx": fx}


def hurt_stunned(rig: vp.Rig, warn: list) -> dict:
    """A hit while stunned (the +30% turn): a flinch inside the slump, then back to it (UnitActor plays stunned after)."""
    base = _stunned(rig, warn)
    flinch = _stunned(rig, warn, {"pelvis": (5, -2, 3), "torso": (0, 0, 6), "head": (0, 0, 10), "cape": (0, 0, -6)})
    keys = [(0.0, base, "s"), (0.07, flinch, "o"), (0.4, base, "s")]
    fx = {"gore": [[0.0, 0.0, "s"], [0.02, 1.0, "l"], [0.12, 0.0, "l"], [0.4, 0.0, "l"]], "wisps": [[0.0, 1.0, "l"], [0.4, 1.0, "l"]]}
    return {"duration": 0.4, "loop": False, "next": "stunned", "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


def recover(rig: vp.Rig, warn: list) -> dict:
    """The stagger ends: he pulls the sword out of the floor and stands, the head comes up and shakes once, the cape snaps out."""
    up = {"pelvis": (4, 4, -2), "torso": (0, 0, -4), "head": (0, 0, 6),
          "arm_back_upper": (0, 0, 10), "arm_back_forearm": (0, 0, 4), "sword": (0, 0, 8),
          "arm_front_upper": (0, 0, -6), "arm_front_forearm": (0, 0, -4), "cape": (0, 0, -10), "loincloth": (0, 0, 6)}
    shake = {"pelvis": (1, 1, 0), "head": (0, 0, -6), "cape": (0, 0, -4), "sword": (0, 0, 2)}
    lift = _keep_up(rig, _planted(rig, _add(STUNNED, {"pelvis": (0, -8, -1), "torso": (0, 0, 8), "head": (0, 0, 10),
                                                      "arm_back_upper": (0, 0, -15), "arm_back_forearm": (0, 0, 10), "sword": (0, 0, 40)}), warn), warn)
    keys = [(0.0, _stunned(rig, warn), "s"), (0.16, lift, "o"), (0.34, _keep_up(rig, _planted(rig, up, warn), warn), "s"),
            (0.52, _planted(rig, shake, warn), "s"), (0.9, {}, "s")]
    fx = {"wisps": [[0.0, 1.0, "s"], [0.15, 0.0, "s"], [0.9, 0.0, "s"]], "eyes": [[0.0, 0.1, "s"], [0.35, 0.9, "o"], [0.9, 0.35, "s"]]}
    return {"duration": 0.9, "loop": False, "next": "idle", "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


def defeated(rig: vp.Rig, warn: list) -> dict:
    """The killing blow: thrown back once more (the eyes flare), a stumble, the sword comes down and bites into the floor, the knees give
    and he slumps over the hilt; the eyes go out, black ash rises and he burns away to embers from the horns down."""
    reel = {"pelvis": (16, 0, 10), "torso": (0, 0, 15), "head": (0, 0, 20),
            "arm_back_upper": (0, 0, 32), "arm_back_forearm": (0, 0, 16), "sword": (0, 0, 20),
            "arm_front_upper": (0, 0, 26), "arm_front_forearm": (0, 0, 32), "hand_front": (0, 0, 14),
            "cape": (0, 0, -16), "loincloth": (0, 0, 14)}
    stumble = {"pelvis": (8, 12, -4), "torso": (0, 0, -10), "head": (0, 0, -12),
               "arm_back_upper": (0, 0, 60), "arm_back_forearm": (0, 0, -16), "sword": (0, 0, -58),
               "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 6),
               "cape": (0, 0, 8), "loincloth": (0, 0, -8)}
    kneel = {"pelvis": (6, 40, 4), "torso": (0, 0, -16), "head": (0, 0, -18),
             "arm_back_upper": (0, 0, 85), "arm_back_forearm": (0, 0, -15), "sword": (0, 0, -90),
             "arm_front_upper": (0, 0, 20), "arm_front_forearm": (0, 0, 14), "hand_front": (0, 0, 10),
             "cape": (0, 0, 16), "loincloth": (0, 0, -6)}
    slump = _add(kneel, {"pelvis": (0, 4, 2), "torso": (0, 0, -10), "head": (0, 0, -10), "arm_front_upper": (0, 0, 4), "cape": (0, 0, 4)})
    k_kneel = _tip_down(rig, _planted(rig, kneel, warn), warn)
    k_slump = _tip_down(rig, _planted(rig, slump, warn), warn)
    keys = [(0.0, {}, "s"), (0.12, _keep_up(rig, _planted(rig, reel, warn), warn), "o"), (0.45, _keep_up(rig, _planted(rig, stumble, warn), warn), "s"),
            (0.85, k_kneel, "i"), (1.2, k_slump, "o"), (DEATH_SEC, k_slump, "l")]
    fx = {"eyes": [[0.0, 0.0, "s"], [0.12, 1.0, "o"], [0.5, 1.0, "s"], [0.85, 0.8, "i"], [1.3, 0.0, "s"], [DEATH_SEC, 0.0, "l"]],
          "smoke": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [1.9, 1.0, "s"], [2.6, 1.0, "l"], [DEATH_SEC, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.9, 0.0, "s"], [2.6, 1.0, "l"], [DEATH_SEC, 1.0, "l"]],
          "bite": [[0.0, 0.0, "s"], [0.84, 0.0, "s"], [0.86, 1.0, "l"], [1.0, 0.0, "l"], [DEATH_SEC, 0.0, "l"]]}
    return {"duration": DEATH_SEC, "loop": False, "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx}


def build(rig: vp.Rig, warn: list) -> dict:
    return {"hurt": hurt(rig, warn), "stagger": stagger(rig, warn), "stunned": stunned(rig, warn),
            "hurt_stunned": hurt_stunned(rig, warn), "recover": recover(rig, warn), "defeated": defeated(rig, warn)}


META = {"bursts": {"gore": {"kind": "gore", "at": "chest_rune"}, "bite": {"kind": "slam", "at": "tip"}},
        "loops": [{"param": "wisps", "sheet": "res://assets/sprites/vfx/enemy_vaelor/stun_wisps", "at": "horns"}],
        "fx_points": {"horns": ["head", [8.0, -112.0]]}}
