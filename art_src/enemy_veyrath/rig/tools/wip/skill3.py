"""Veyrath skill 3, Vũ Dực Hắc Phong (kit skill_3_vu_duc_hac_phong): three clips, one per hit, chained (each starts on the pose the last
one ended on; the last ends at rest). Authored like veyrath_moves.py (pose dicts {part: (dx, dy, rot)} from rest in parent space; keys
(t, pose, ease, fx); feet planted by IK unless he leaves the floor on purpose).

The kit's clip (1.5 s, hits 0.44 / 0.76 / 1.12): wings up and spread, a downbeat (gust), up again and a second beat while he lifts off
(root_y -20), the scythe drawn high in the air (root_y -30), then a dive forward onto the hero (root_x -24) and a crouch on landing.
Here, stretched about 2x with holds at the peaks:
  1 atk_gale_1  wings raised and spread to the full, he rears back (dust rises under him), a hold with a flare on the wing, then one great
                downbeat: he bows into it and the gust leaves the wings (EnemyMoveDirector / VeyrathGaleHud draw it to the hero).
  2 atk_gale_2  he coils low with the wings folded down and forward (hold, glint on the wing, dust starts to turn), then rips them up
                and back in one whirling backstroke that drags the air (the vortex at the hero, data fx) home to him; then he crouches
                and springs into the air.
  3 atk_gale_3  hovering, two wing beats lift him higher while the scythe goes up behind his head; a hold at the top (glint on the blade),
                then the dive: he pitches forward and drops (the actor dashes in at the same time, data "approach": "dash"), the blade
                crosses the hero's chest, the tip bites the floor (a cleave: chips, crack, shake) and he lands in a crouch, then rises.
FX params (EnemyRigFx): eyes; slash3 (the scythe's smear on the dive); bursts: dust (sweep: dust raised off the floor under him while
the wings beat), land (sweep: dust blown out from the feet on landing), bite3 (cleave at the tip: chips, crack, the dive's screen shake).
The wind itself (streaks, the vortex, bone ash) is drawn in the game by VeyrathGaleHud from the attack's data.
"""

import veyrath_pose as vp
from veyrath_anims import _add, _planted
from veyrath_moves import _stepped, _keep_up, _tip_down, _clip

HIT1, HIT2, HIT3 = 0.76, 0.56, 0.72   # the downbeat sends the gust / the backstroke drags it home (the vortex) / the blade crosses the chest
DUR1, DUR2, DUR3 = 1.2, 1.0, 1.7

META = {
    "smears": [
        {"param": "slash3", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 7, "outer": "d440ff", "inner": "2a1038"},
    ],
    "bursts": {"dust": {"kind": "sweep", "at": "ground_mid"}, "land": {"kind": "sweep", "at": "feet_mid"},
               "bite3": {"kind": "cleave", "at": "tip"}},
    "fx_points": {"ground_mid": ["pelvis", [0.0, 162.0]], "feet_mid": ["pelvis", [-20.0, 162.0]]},
}


def _air(rig: vp.Rig, pose: dict, back=(0.0, 0.0), front=(0.0, 0.0), toes: float = -20.0, warn: list = None) -> dict:
    """Off the floor: the legs hang from the pelvis wherever it is; back / front shift each ankle from where it would be (rig px),
    toes = the feet's world angle (negative: toes down)."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    px, py, _ = pose.get("pelvis", (0.0, 0.0, 0.0))
    for side, ft, off in (("back", "leg_back_foot", back), ("front", "leg_front_foot", front)):
        ax, ay = rig.pivot[ft]
        rig.plant(pose, side, ankle=(ax + px + off[0], ay + py + off[1]), foot_rot=toes, warn=warn)
    return pose


def gust(rig: vp.Rig, warn: list) -> tuple:
    spread = {"pelvis": (12, 8, 2), "torso": (0, 0, 10), "head": (0, 0, -8), "jaw": (0, 0, -12),
              "wing_front_inner": (0, 0, -50), "wing_front_outer": (0, 0, -30), "wing_back": (0, 0, 30),
              "arm_back_upper": (0, 0, 10), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, -8),
              "arm_front_upper": (0, 0, -22), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -10),
              "loincloth": (0, 0, -10), "tail_base": (0, 0, -14), "tail_tip": (0, 0, -10)}
    peak = _add(spread, {"pelvis": (3, 4, 1), "torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, -4),
                         "wing_front_inner": (0, 0, -8), "wing_front_outer": (0, 0, -6), "wing_back": (0, 0, 6),
                         "arm_front_upper": (0, 0, -4), "tail_tip": (0, 0, -4)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "wing_front_inner": (0, 0, -2), "wing_back": (0, 0, 2), "jaw": (0, 0, -2)})
    beat = {"pelvis": (0, 12, 0), "torso": (0, 0, 0), "head": (0, 0, 0), "jaw": (0, 0, -16),
            "wing_front_inner": (-4, 0, 0), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -6),
            "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, -4),
            "arm_front_upper": (0, 0, -4), "loincloth": (0, 0, 2), "tail_base": (0, 0, -4), "tail_tip": (0, 0, -2)}
    slam = {"pelvis": (-12, 16, -2), "torso": (0, 0, -12), "head": (0, 0, 8), "jaw": (0, 0, -20),
            "wing_front_inner": (-10, 0, 28), "wing_front_outer": (0, 0, 32), "wing_back": (0, 0, -34),
            "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, 0),
            "arm_front_upper": (0, 0, 16), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 8),
            "loincloth": (0, 0, 14), "tail_base": (0, 0, 12), "tail_tip": (0, 0, 10)}
    follow = _add(slam, {"pelvis": (-2, 3, 0), "torso": (0, 0, -2), "wing_front_inner": (0, 0, 5), "wing_front_outer": (0, 0, 6),
                         "wing_back": (0, 0, -4), "loincloth": (0, 0, -4), "tail_tip": (0, 0, 4)})
    hold = {"pelvis": (-6, 8, -1), "torso": (0, 0, -5), "head": (0, 0, 3), "jaw": (0, 0, -8),
            "wing_front_inner": (0, 0, 12), "wing_front_outer": (0, 0, 14), "wing_back": (0, 0, -10),
            "arm_back_upper": (0, 0, 4), "arm_back_forearm": (0, 0, 2), "arm_front_upper": (0, 0, 6),
            "loincloth": (0, 0, 4), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 6)}
    keys = [(0.0, {}, "s", {"eyes": 0.0, "dust": 0.0}),
            (0.36, _planted(rig, spread, warn), "o", {"eyes": 1.0, "dust": 1.0}),
            (0.50, _planted(rig, peak, warn), "o", {"eyes": 1.0}),
            (0.64, _planted(rig, tremble, warn), "s", {"eyes": 1.0}),
            (0.69, _planted(rig, beat, warn), "i", {"dust": 0.0}),
            (0.73, _planted(rig, slam, warn), "l", {}),
            (0.82, _planted(rig, follow, warn), "o", {"eyes": 0.9}),
            (DUR1, _planted(rig, hold, warn), "s", {"eyes": 0.6})]
    for k in keys:
        _keep_up(rig, k[1], warn)
    return {"atk_gale_1": _clip(rig, keys, DUR1, hit=HIT1)}, keys[-1][1]


def vortex(rig: vp.Rig, warn: list, start: dict) -> tuple:
    coil = {"pelvis": (-10, 14, -2), "torso": (0, 0, -10), "head": (0, 0, 6), "jaw": (0, 0, -10),
            "wing_front_inner": (0, 0, 34), "wing_front_outer": (0, 0, 36), "wing_back": (0, 0, -30),
            "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, -4),
            "arm_front_upper": (0, 0, 24), "arm_front_forearm": (0, 0, 14), "hand_front": (0, 0, 10),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 10)}
    peak = _add(coil, {"pelvis": (-3, 3, 0), "torso": (0, 0, -3), "head": (0, 0, 2), "jaw": (0, 0, -4),
                       "wing_front_inner": (0, 0, 5), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -5),
                       "arm_front_upper": (0, 0, 4), "tail_tip": (0, 0, 4)})
    tremble = _add(peak, {"pelvis": (-1, 1, 0), "wing_front_inner": (0, 0, 1), "jaw": (0, 0, -2)})
    rip = {"pelvis": (12, 4, 3), "torso": (0, 0, 12), "head": (0, 0, -8), "jaw": (0, 0, -22),
           "wing_front_inner": (6, 0, -56), "wing_front_outer": (0, 0, -34), "wing_back": (0, 0, 36),
           "arm_back_upper": (0, 0, -8), "arm_back_forearm": (0, 0, -6), "scythe": (0, 0, -6),
           "arm_front_upper": (0, 0, -28), "arm_front_forearm": (0, 0, -20), "hand_front": (0, 0, -16),
           "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}
    over = _add(rip, {"pelvis": (2, 0, 1), "torso": (0, 0, 2), "wing_front_inner": (0, 0, -4), "wing_front_outer": (0, 0, -3),
                      "wing_back": (0, 0, 3), "jaw": (0, 0, 4), "tail_tip": (0, 0, -4)})
    crouch = {"pelvis": (4, 32, 0), "torso": (0, 0, -6), "head": (0, 0, 4), "jaw": (0, 0, -10),
              "wing_front_inner": (0, 0, -40), "wing_front_outer": (0, 0, -28), "wing_back": (0, 0, 32),
              "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, -4),
              "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, -6),
              "loincloth": (0, 0, 4), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 4)}
    spring = {"pelvis": (2, -60, -2), "torso": (0, 0, 2), "head": (0, 0, -2), "jaw": (0, 0, -14),
              "wing_front_inner": (0, 0, 30), "wing_front_outer": (0, 0, 32), "wing_back": (0, 0, -28),
              "arm_back_upper": (0, 0, 10), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, 4),
              "arm_front_upper": (0, 0, 6), "loincloth": (0, 0, 12), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 16)}
    hover = {"pelvis": (6, -88, 0), "torso": (0, 0, 4), "head": (0, 0, -2), "jaw": (0, 0, -8),
             "wing_front_inner": (0, 0, -10), "wing_front_outer": (0, 0, -6), "wing_back": (0, 0, 8),
             "arm_back_upper": (0, 0, 14), "arm_back_forearm": (0, 0, 8), "scythe": (0, 0, 6),
             "arm_front_upper": (0, 0, -6), "arm_front_forearm": (0, 0, -4),
             "loincloth": (0, 0, 10), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 14)}
    k_hover = _air(rig, hover, back=(-10, -36), front=(20, -22), toes=-24.0, warn=warn)
    keys = [(0.0, start, "s", {"eyes": 0.6, "dust": 0.0}),
            (0.28, _planted(rig, coil, warn), "o", {"eyes": 1.0}),
            (0.38, _planted(rig, peak, warn), "o", {"eyes": 1.0}),
            (0.49, _planted(rig, tremble, warn), "s", {"eyes": 1.0, "dust": 1.0}),
            (0.56, _planted(rig, rip, warn), "i", {}),
            (0.62, _planted(rig, over, warn), "o", {}),
            (0.76, _planted(rig, crouch, warn), "s", {"dust": 0.0}),
            (0.84, _air(rig, spring, back=(-4, -6), front=(10, -8), toes=-30.0, warn=warn), "o", {"dust": 1.0}),
            (0.90, _air(rig, _add(spring, {"pelvis": (1, -10, 0)}), back=(-6, -4), front=(14, -6), toes=-28.0, warn=warn), "s", {"dust": 0.0}),
            (DUR2, k_hover, "s", {"eyes": 0.8})]
    for k in keys[1:]:
        _keep_up(rig, k[1], warn)
    return {"atk_gale_2": _clip(rig, keys, DUR2, hit=HIT2)}, k_hover


def dive(rig: vp.Rig, warn: list, start: dict) -> dict:
    up = {"pelvis": (8, -94, 1), "torso": (0, 0, 6), "head": (0, 0, -4), "jaw": (0, 0, -10),
          "wing_front_inner": (0, 0, -32), "wing_front_outer": (0, 0, -22), "wing_back": (0, 0, 26),
          "arm_back_upper": (0, 0, 30), "arm_back_forearm": (0, 0, 14), "hand_back": (0, 0, 6), "scythe": (0, 0, 14),
          "arm_front_upper": (0, 0, -8), "loincloth": (0, 0, 8), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 12)}
    down = {"pelvis": (10, -100, 2), "torso": (0, 0, 8), "head": (0, 0, -5), "jaw": (0, 0, -12),
            "wing_front_inner": (0, 0, 22), "wing_front_outer": (0, 0, 26), "wing_back": (0, 0, -20),
            "arm_back_upper": (0, 0, 50), "arm_back_forearm": (0, 0, 24), "hand_back": (0, 0, 8), "scythe": (0, 0, 24),
            "arm_front_upper": (0, 0, -12), "loincloth": (0, 0, 12), "tail_base": (0, 0, 12), "tail_tip": (0, 0, 16)}
    peak = {"pelvis": (14, -96, 4), "torso": (0, 0, 11), "head": (0, 0, -7), "jaw": (0, 0, -16),
            "wing_front_inner": (0, 0, -40), "wing_front_outer": (0, 0, -28), "wing_back": (0, 0, 32),
            "arm_back_upper": (0, 0, 62), "arm_back_forearm": (0, 0, 30), "hand_back": (0, 0, 10), "scythe": (0, 0, 30),
            "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -8),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -14)}
    tremble = _add(peak, {"pelvis": (1, -1, 0), "torso": (0, 0, 1), "arm_back_upper": (0, 0, 2), "scythe": (0, 0, 2), "jaw": (0, 0, -3)})
    plunge = {"pelvis": (-8, -60, -8), "torso": (0, 0, -18), "head": (0, 0, 6), "jaw": (0, 0, -20),
              "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 16),
              "arm_back_upper": (0, 0, 50), "arm_back_forearm": (0, 0, 20), "hand_back": (0, 0, 8), "scythe": (0, 0, 40),
              "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6),
              "loincloth": (0, 0, -14), "tail_base": (0, 0, -16), "tail_tip": (0, 0, -18)}
    cross = {"pelvis": (-22, -22, -6), "torso": (0, 0, -16), "head": (0, 0, 7), "jaw": (0, 0, -22),
             "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 10), "wing_back": (0, 0, -6),
             "arm_back_upper": (0, 0, 30), "arm_back_forearm": (0, 0, 12), "hand_back": (0, 0, 2), "scythe": (0, 0, 28),
             "arm_front_upper": (0, 0, 16), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 6),
             "loincloth": (0, 0, 8), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 2)}
    strike = {"pelvis": (-30, 10, -4), "torso": (0, 0, -15), "head": (0, 0, 8), "jaw": (0, 0, -22),
              "wing_front_inner": (0, 0, 22), "wing_front_outer": (0, 0, 26), "wing_back": (0, 0, -20),
              "arm_back_upper": (0, 0, 2), "arm_back_forearm": (0, 0, 1), "hand_back": (0, 0, -2), "scythe": (0, 0, 18),
              "arm_front_upper": (0, 0, 20), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
              "loincloth": (0, 0, 16), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 12)}
    land = _add(strike, {"pelvis": (-4, 18, 0), "torso": (0, 0, -4), "head": (0, 0, 2), "arm_back_upper": (0, 0, -12),
                         "arm_back_forearm": (0, 0, -5), "wing_front_inner": (0, 0, 8), "wing_front_outer": (0, 0, 8),
                         "wing_back": (0, 0, -8), "loincloth": (0, 0, -6), "tail_base": (0, 0, -4), "tail_tip": (0, 0, -6)})
    crouch = _add(land, {"pelvis": (2, 2, 0), "torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, 8)})
    rise = {"pelvis": (-10, 6, -1), "torso": (0, 0, -3), "head": (0, 0, 2), "jaw": (0, 0, -6),
            "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 6),
            "arm_back_upper": (0, 0, 14), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, 10),
            "loincloth": (0, 0, 4), "tail_base": (0, 0, 3), "tail_tip": (0, 0, 6)}
    k_up = _air(rig, up, back=(-14, -44), front=(22, -26), toes=-26.0, warn=warn)
    k_down = _air(rig, down, back=(-8, -30), front=(16, -16), toes=-30.0, warn=warn)
    k_peak = _air(rig, peak, back=(-16, -50), front=(24, -34), toes=-24.0, warn=warn)
    k_tremble = _air(rig, tremble, back=(-16, -50), front=(24, -34), toes=-24.0, warn=warn)
    k_plunge = _air(rig, plunge, back=(-20, -30), front=(30, -40), toes=-10.0, warn=warn)
    k_cross = _air(rig, cross, back=(-14, -14), front=(20, -20), toes=-6.0, warn=warn)
    k_strike = _air(rig, strike, back=(-6, -2), front=(10, -6), toes=-2.0, warn=warn)
    k_land = _tip_down(rig, _stepped(rig, land, 30.0, 0.0, warn), warn)
    k_crouch = _tip_down(rig, _stepped(rig, crouch, 30.0, 0.0, warn), warn)
    k_rise = _stepped(rig, rise, 12.0, 0.0, warn)
    for k in (k_up, k_down, k_peak, k_tremble, k_plunge, k_cross, k_strike, k_rise):
        _keep_up(rig, k, warn)
    keys = [(0.0, start, "s", {"eyes": 0.8, "slash3": 0.0, "bite3": 0.0, "land": 0.0}),
            (0.10, k_up, "s", {"eyes": 1.0}),
            (0.20, k_down, "s", {}),
            (0.30, k_peak, "o", {"eyes": 1.0}),
            (0.43, k_tremble, "s", {"eyes": 1.0}),
            (0.60, k_plunge, "i", {"slash3": 1.0}),
            (HIT3, k_cross, "l", {"slash3": 1.0}),
            (0.76, k_strike, "l", {"slash3": 1.0}),
            (0.80, k_land, "o", {"slash3": 0.0, "bite3": 1.0, "land": 1.0, "eyes": 0.9}),
            (0.90, k_crouch, "s", {"bite3": 0.0, "land": 0.0}),
            (1.30, k_rise, "s", {"eyes": 0.5}),
            (DUR3, {}, "s", {"eyes": 0.0})]
    return {"atk_gale_3": _clip(rig, keys, DUR3, hit=HIT3)}


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    clips, end1 = gust(rig, warn)
    out.update(clips)
    clips, end2 = vortex(rig, warn, end1)
    out.update(clips)
    out.update(dive(rig, warn, end2))
    return out
