"""Feather Fan (atk_skullbeak_fan), two hits from the ground, built in with SKULLBEAK_EXTRA. The owner's brief: it keeps its place, folds both
wings over the belly to gather, then flicks one wing out and then the other, each flick throwing sharp feathers straight at the hero.

  atk_fan_1   0 .. 0.44 s the crouch, both wings folded over the belly; a shivering hold to 0.60; the hero-side wing cracks open (the feathers
              leave at RELEASE_1); they land at `hit`; then the other wing is drawn up and back
  atk_fan_2   the front wing, already high, whips down and across (RELEASE_2); they land at `hit`; back to rest
The feathers are projectiles in the hit data (EnemyMoveDirector "to" / "travel")."""
import skullbeak_pose as vp

RELEASE_1, HIT_1, END_1 = 0.70, 0.92, 1.12
RELEASE_2, HIT_2, END_2 = 0.36, 0.56, 1.15

FOLD = {"pelvis": (4, 16, 0), "torso": (0, 0, -7), "neck": (0, 0, -4), "head": (0, 0, -8), "jaw": (0, 0, 14), "tail": (0, 0, 8),
        "wing_r_inner": (0, 0, 46), "wing_r_outer": (0, 0, 42), "wing_r_tips": (0, 0, 12), "wing_l_inner": (0, 0, -42), "wing_l_outer": (0, 0, -38), "wing_l_tips": (0, 0, -12)}
OPEN_L = {"pelvis": (-6, 8, 0), "torso": (0, 0, 5), "neck": (0, 0, 2), "head": (0, 0, 6), "jaw": (0, 0, -18), "tail": (0, 0, -6),
          "wing_r_inner": (0, 0, 40), "wing_r_outer": (0, 0, 34), "wing_r_tips": (0, 0, 4), "wing_l_inner": (0, 0, 14), "wing_l_outer": (0, 0, 34), "wing_l_tips": (0, 0, 18)}
DRAW_R = {"pelvis": (8, 5, 2), "torso": (0, 0, 10), "neck": (0, 0, -2), "head": (0, 0, -6), "jaw": (0, 0, 4), "tail": (0, 0, 8),
          "wing_r_inner": (0, 0, -20), "wing_r_outer": (0, 0, -58), "wing_r_tips": (0, 0, -16), "wing_l_inner": (0, 0, 4), "wing_l_outer": (0, 0, 8), "wing_l_tips": (0, 0, -4)}
CROSS_R = {"pelvis": (-12, 14, -2), "torso": (0, 0, -10), "neck": (0, 0, 6), "head": (0, 0, 12), "jaw": (0, 0, -20), "tail": (0, 0, -10),
           "wing_r_inner": (0, 0, 52), "wing_r_outer": (0, 0, 44), "wing_r_tips": (0, 0, 14), "wing_l_inner": (0, 0, 8), "wing_l_outer": (0, 0, 16), "wing_l_tips": (0, 0, 10)}


def build(rig: vp.Rig, warn: list) -> dict:
    def P(*p) -> dict: return rig.planted(vp.add(*p), warn)
    lift = {"pelvis": (2, -2, 0), "torso": (0, 0, 4), "head": (0, 0, 5), "jaw": (0, 0, -8), "wing_r_inner": (0, 0, -8), "wing_r_outer": (0, 0, -10), "wing_l_inner": (0, 0, 8), "wing_l_outer": (0, 0, 10)}
    shiver = {"pelvis": (0, 1.5, 0), "wing_r_outer": (0, 0, 2.5), "wing_l_outer": (0, 0, -2.5), "head": (0, 0, -2)}
    whip = vp.mix(FOLD, OPEN_L, 0.45)
    whip.update({"wing_l_inner": (0, 0, 8), "wing_l_outer": (0, 0, -14), "wing_l_tips": (0, 0, -34)})   # the wrist leads, the tips drag
    k1 = [(0.0, {}, "s"), (0.14, P(lift), "s"), (0.44, P(FOLD), "s"), (0.49, P(FOLD, shiver), "s"), (0.54, P(FOLD), "s"), (0.60, P(FOLD, shiver), "s"),
          (0.66, P(whip), "i"), (RELEASE_1 + 0.03, P(OPEN_L, {"wing_l_outer": (0, 0, 8), "wing_l_tips": (0, 0, 10)}), "o"), (0.84, P(OPEN_L), "s"), (END_1, P(DRAW_R), "s")]
    lash = vp.mix(DRAW_R, CROSS_R, 0.5)
    lash.update({"wing_r_inner": (0, 0, 16), "wing_r_outer": (0, 0, 6), "wing_r_tips": (0, 0, -34)})
    k2 = [(0.0, P(DRAW_R), "s"), (0.12, P(DRAW_R, {"wing_r_outer": (0, 0, -8), "torso": (0, 0, 2), "wing_r_tips": (0, 0, -6)}), "s"), (0.24, P(DRAW_R, {"wing_r_outer": (0, 0, -9), "torso": (0, 0, 2)}), "s"),
          (0.32, P(lash), "i"), (RELEASE_2 + 0.04, P(CROSS_R, {"wing_r_tips": (0, 0, 12)}), "o"), (0.62, P(CROSS_R), "s"),
          (0.88, P({"pelvis": (0, 5, 0), "torso": (0, 0, 2), "wing_r_inner": (0, 0, -6), "wing_r_outer": (0, 0, -8), "wing_r_tips": (0, 0, 8), "wing_l_inner": (0, 0, -3)}), "s"), (END_2, {}, "s")]
    e1 = [[0.0, 0.0, "l"], [0.3, 0.0, "l"], [0.46, 1.0, "s"], [0.8, 1.0, "l"], [1.0, 0.0, "s"], [END_1, 0.0, "l"]]
    return {"atk_fan_1": {"duration": END_1, "loop": False, "hit": HIT_1, "tracks": vp.tracks(k1, list(rig.parts)), "fx": {"eyes": e1}},
            "atk_fan_2": {"duration": END_2, "loop": False, "hit": HIT_2, "tracks": vp.tracks(k2, list(rig.parts)), "fx": {}}}
