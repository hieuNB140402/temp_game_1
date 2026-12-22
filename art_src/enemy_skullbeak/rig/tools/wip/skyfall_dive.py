"""Skyfall Dive (atk_skullbeak_dive), three hits from the air, built in with SKULLBEAK_EXTRA. The owner's brief: it spreads both wings and
shoots up; in the air it flicks one wing, then the other, each throwing feathers at the hero; then it gathers, points its beak down and
plunges: the body drawn out into one straight line, the beak first, both wings tight against it.

  atk_dive_1   a deep crouch with the wings high, the big downbeat that lifts it (0.46 s), two more beats up; the hero-side wing flicks
  atk_dive_2   hovering, the front wing whips across
  atk_dive_3   one more beat higher while it glides over (EnemyMoveDirector approach "dive"), it tips over and hangs still (the tell),
               the plunge PLUNGE .. HIT_3 (dy eases "i" like the glide's x, so the path is a straight line), the beak strikes,
               it kicks off backwards and lands
AIR is how high the hips fly (rig px)."""
import skullbeak_pose as vp
from skullbeak_anims import wings

RELEASE_1, HIT_1, END_1 = 1.14, 1.34, 1.50
RELEASE_2, HIT_2, END_2 = 0.36, 0.58, 0.86
PLUNGE, HIT_3, END_3 = 0.60, 0.78, 1.38
AIR = -185.0
DROP = 150.0   # rig px the body falls in the plunge

LEGS = {"thigh_l": (0, 0, -12), "tarsus_l": (0, 0, 34), "foot_l": (0, 0, 24), "thigh_r": (0, 0, 14), "tarsus_r": (0, 0, 30), "foot_r": (0, 0, 22)}   # hanging claws
PUSH = {"thigh_l": (0, 0, -34), "tarsus_l": (0, 0, -8), "foot_l": (0, 0, 40), "thigh_r": (0, 0, 8), "tarsus_r": (0, 0, 2), "foot_r": (0, 0, 40)}     # kicked straight
STOOP = {"pelvis": (0, 0, -111, .88, 1.12), "neck": (0, -6, 50), "head": (0, 0, 51), "jaw": (0, 0, 24), "tail": (0, 0, 21),
         "thigh_l": (-14, -6, -46, .8, .9), "tarsus_l": (0, 0, -17), "foot_l": (0, 0, -61), "thigh_r": (0, 0, -6, .8, .95), "tarsus_r": (0, 0, -20), "foot_r": (0, 0, -3),
         "wing_r_inner": (-14, 22, 60, .4, .4), "wing_r_outer": (0, 0, -48, 1.6, 2.3), "wing_r_tips": (0, 0, -8), "wing_l_inner": (20, 30, -70, .3, .3), "wing_l_outer": (0, 0, 24, 2.4, 3.0)}


def at(dx: float, dy: float, *poses) -> dict:
    return vp.add({"pelvis": (dx, dy, 0)}, *poses)


def build(rig: vp.Rig, warn: list) -> dict:
    parts = list(rig.parts)
    body = {"torso": (0, 0, 7), "neck": (0, 0, -3), "head": (0, 0, -4), "tail": (0, 0, 10)}
    crouch = rig.planted(vp.add(wings(20, 36, 8), {"pelvis": (4, 30, 0), "torso": (0, 0, -8), "head": (0, 0, 4), "jaw": (0, 0, 10), "tail": (0, 0, -6)}), warn)
    crouch2 = rig.planted(vp.add(wings(24, 40, 12), {"pelvis": (4, 34, 0), "torso": (0, 0, -10), "head": (0, 0, 6), "jaw": (0, 0, 14), "tail": (0, 0, -8)}), warn)
    up, down = wings(16, 34, -12), wings(-30, -24, 18)
    gather_l = {"wing_l_inner": (0, 0, -32), "wing_l_outer": (0, 0, -30), "wing_l_tips": (0, 0, -10), "wing_r_inner": (0, 0, -14), "wing_r_outer": (0, 0, -30), "torso": (0, 0, -6), "head": (0, 0, -4)}
    whip_l = {"wing_l_inner": (0, 0, 4), "wing_l_outer": (0, 0, -12), "wing_l_tips": (0, 0, -34), "wing_r_inner": (0, 0, -8), "wing_r_outer": (0, 0, -20)}
    open_l = {"wing_l_inner": (0, 0, 10), "wing_l_outer": (0, 0, 30), "wing_l_tips": (0, 0, 22), "wing_r_inner": (0, 0, 6), "wing_r_outer": (0, 0, 2), "torso": (0, 0, 5), "head": (0, 0, 4), "jaw": (0, 0, -18)}
    draw_r = {"wing_l_inner": (0, 0, 6), "wing_l_outer": (0, 0, 14), "wing_r_inner": (0, 0, -18), "wing_r_outer": (0, 0, -50), "wing_r_tips": (0, 0, -14), "torso": (0, 0, 9), "head": (0, 0, -5)}
    whip_r = {"wing_l_inner": (0, 0, 8), "wing_l_outer": (0, 0, 16), "wing_r_inner": (0, 0, 18), "wing_r_outer": (0, 0, 4), "wing_r_tips": (0, 0, -34)}
    cross_r = {"wing_l_inner": (0, 0, 10), "wing_l_outer": (0, 0, 22), "wing_r_inner": (0, 0, 50), "wing_r_outer": (0, 0, 42), "wing_r_tips": (0, 0, 16), "torso": (0, 0, -9), "head": (0, 0, 10), "jaw": (0, 0, -20)}

    k1 = [(0.0, {}, "s"), (0.24, crouch, "s"), (0.36, crouch2, "s"), (0.48, at(0, -64, down, PUSH, body, {"head": (0, 0, 10), "jaw": (0, 0, -20)}), "o"),
          (0.62, at(2, -118, up, LEGS, body), "s"), (0.76, at(0, AIR - 14, down, LEGS, body), "s"), (0.95, at(4, AIR + 4, gather_l, LEGS, body), "s"), (1.05, at(6, AIR + 6, gather_l, LEGS, body, {"wing_l_outer": (0, 0, -4)}), "s"),
          (1.11, at(0, AIR - 2, whip_l, LEGS, body), "i"), (1.18, at(-8, AIR - 8, open_l, LEGS, body, {"wing_l_tips": (0, 0, 10), "wing_l_outer": (0, 0, 7)}), "o"),
          (1.30, at(-6, AIR - 2, open_l, LEGS, body), "s"), (END_1, at(6, AIR + 4, draw_r, LEGS, body), "s")]
    k2 = [(0.0, at(6, AIR + 4, draw_r, LEGS, body), "s"), (0.24, at(9, AIR - 6, draw_r, LEGS, body, {"wing_r_outer": (0, 0, -9), "torso": (0, 0, 2)}), "s"),
          (0.32, at(0, AIR - 2, whip_r, LEGS, body), "i"), (0.40, at(-12, AIR + 4, cross_r, LEGS, body, {"wing_r_tips": (0, 0, 12)}), "o"),
          (0.62, at(-10, AIR + 10, cross_r, LEGS, body), "s"), (END_2, at(0, AIR + 12, up, LEGS, body), "s")]
    # where the beak ends: the tip on the hero's chest line, so the hips' height at the strike follows from it
    beak = tuple(rig_point(rig, STOOP))
    y_hit = (880.0 - 160.0 / 0.8271) - beak[1]
    top = y_hit - DROP
    tip_over = vp.add(vp.mix(vp.add(up, LEGS), STOOP, 0.62), {"wing_r_inner": (0, 0, -16), "wing_l_inner": (0, 0, 14)})
    pierce = vp.add(STOOP, {"neck": (0, 0, -4), "head": (0, 0, -3), "pelvis": (0, 0, 5)})
    kick = at(46, -96, wings(14, 30, -8), LEGS, {"torso": (0, 0, 10), "head": (0, 0, 8), "jaw": (0, 0, -16)})
    land = rig.planted(vp.add(wings(-8, -12, 10), {"pelvis": (4, 18, 0), "torso": (0, 0, -5)}), warn)
    k3 = [(0.0, at(0, AIR + 12, up, LEGS, body), "s"), (0.13, at(0, AIR - 20, down, LEGS, body), "s"), (0.27, at(0, AIR - 40, up, LEGS, body, {"head": (0, 0, -8)}), "s"),
          (0.44, at(0, top + 6, tip_over), "s"), (0.53, at(0, top - 4, STOOP), "s"), (PLUNGE, at(0, top, STOOP), "s"), (HIT_3, at(0, y_hit, STOOP), "i"),
          (0.83, at(-6, y_hit + 8, pierce), "o"), (0.92, at(0, y_hit + 4, pierce), "s"), (1.10, kick, "s"), (1.24, land, "i"), (END_3, {}, "s")]
    print("skyfall: beak %s hips at the strike %.0f, at the top %.0f" % (beak, y_hit, top))
    def clip(keys, dur, hit, fx) -> dict: return {"duration": dur, "loop": False, "hit": hit, "tracks": vp.tracks(keys, parts), "fx": fx}
    e3 = [[0.0, 0.0, "l"], [0.4, 0.0, "l"], [0.52, 1.0, "s"], [0.85, 1.0, "l"], [1.0, 0.0, "s"], [END_3, 0.0, "l"]]
    land_dust = [[0.0, 0.0, "l"], [1.225, 0.0, "l"], [1.23, 1.0, "l"], [1.29, 0.0, "l"], [END_3, 0.0, "l"]]
    return {"atk_dive_1": clip(k1, END_1, HIT_1, {}),
            "atk_dive_2": clip(k2, END_2, HIT_2, {}), "atk_dive_3": clip(k3, END_3, HIT_3, {"eyes": e3, "dust": land_dust})}


def rig_point(rig: vp.Rig, pose: dict) -> tuple:
    """The beak's tip in this pose (art point (18, 48) on the head, build_skullbeak.FX_POINTS)."""
    hx, hy = rig.pivot["head"]
    return rig.point(pose, "head", ((18.0 - 37.0) * 4, (48.0 - 32.0) * 4))

