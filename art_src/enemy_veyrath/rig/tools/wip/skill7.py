"""Veyrath skill 7, Đêm Tàn Cánh Rách (kit skill_7_dem_tan_canh_rach, his Phase 2 ultimate): six clips, one per hit, chained (each starts
on the pose the last one ended on; the last ends at rest). Authored like veyrath_moves.py (pose dicts {part: (dx, dy, rot)} from rest in
parent space; keys (t, pose, ease, fx); feet planted by IK unless he leaves the floor on purpose).

The kit's clip (2.65 s, hits 0.58 / 0.88 / 1.14 / 1.48 / 1.84 / 2.28): the sky goes dark, only the eyes and the red gem burn; the gem
bursts; a shadow glide and a diagonal cut; a spinning reverse cut in the air that leaves a violet cross; the wings beat a rain of spikes;
a lunge and a hooking toss; a leap and a chop that splits the sky. Here stretched about 2x, with long holds on the opener and the finisher:
  1 atk_nightfall_1  he sinks, then rears up roaring, the wings tear open to the full and the scythe goes up with the gem to the sky; a long
                     hold while it blazes red (the tell), then he thrusts it out at the hero at arm's length and it bursts (dodge only).
  2 atk_nightfall_2  he leans into a shadow glide (the actor dashes in) with the scythe cocked high behind him, then cuts down diagonally
                     through the hero (the first stroke of the cross); the tip ends on the floor.
  3 atk_nightfall_3  he sinks over the blade (its tip scraping the floor, a violet glint), springs up and wrenches it up the other diagonal
                     (the cross is complete) and on over his head, rising into the air.
  4 atk_nightfall_4  hovering (the actor drifts back), the scythe held high, the wings beat three times and a rain of wing spikes flies at
                     the hero (drawn in the arena, VeyrathNightfallHud); he drops to a crouch.
  5 atk_nightfall_5  a crimson glint on the hooked blade, he lunges low (the actor dashes in) and plants the blade at the hero's feet, then
                     wrenches it up through him (the toss) and over his head, and coils for the leap.
  6 atk_nightfall_6  he leaps, the wings spread to the full and the scythe goes up over his head; a long hold at the top, then he drops
                     and splits the hero top to bottom: the tip bites the floor (a cleave), he stays down, rises and stands.
FX params (EnemyRigFx): eyes; slash1 / slash2 (the base rig's pink and violet scythe smears) on the cross cuts; slash7h (crimson, the hook),
slash7f (long, the finisher); bursts: roar7 (the opener's rumble), drag (the tip dragged on the floor), land7 (dust on landing),
bite7 (the finisher's cleave). Everything outside the rig (the dark sky, the gem's blaze, the spikes, the sky split) is VeyrathNightfallHud.
"""
import math

import veyrath_pose as vp
from veyrath_anims import _add, _planted
from veyrath_moves import _stepped, _keep_up, _tip_down, _clip, STEP

HIT = (1.35, 0.37, 0.40, 0.55, 0.45, 0.76)   # when each blow lands in its clip (s): the blade crosses the hero's chest (pose sheets)
DUR = (1.75, 0.70, 0.70, 0.95, 0.80, 1.80)   # chained: next impact = this impact + (this duration - this hit) + next hit
LUNGE = 60.0   # the hook's step in (rig px)

META = {
    "smears": [
        {"param": "slash7h", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 7, "outer": "ff245b", "inner": "4a0d1e"},
        {"param": "slash7f", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 9, "outer": "ff4d9b", "inner": "2a1038"},
    ],
    "bursts": {"roar7": {"kind": "roar", "at": "mouth_center"}, "land7": {"kind": "sweep", "at": "nf_feet"},
               "bite7": {"kind": "cleave", "at": "tip"}},
    "fx_points": {"nf_feet": ["pelvis", [-20.0, 162.0]]},
}


def _air(rig: vp.Rig, pose: dict, back=(4.0, -24.0), front=(-6.0, -18.0), toes: float = -20.0, warn: list = None) -> dict:
    """Off the floor: each ankle hangs where it would be with the pelvis moved, shifted by back / front (rig px); toes = the feet's angle."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    px, py, _ = pose.get("pelvis", (0.0, 0.0, 0.0))
    for side, ft, off in (("back", "leg_back_foot", back), ("front", "leg_front_foot", front)):
        ax, ay = rig.pivot[ft]
        rig.plant(pose, side, ankle=(ax + px + off[0], ay + py + off[1]), foot_rot=toes, warn=warn)
    return pose


def _top(rig: vp.Rig, pose: dict) -> float:
    """The highest rig y any opaque pixel reaches in this pose (the rig viewport starts at 0)."""
    best = 1e9
    for n in rig.parts:
        x, y, a = rig.world(pose, n)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        best = min(best, min((y + px * s + py * c for px, py in vp.PIXELS.get(n, [(0.0, 0.0)])), default=y))
    return best


def _up(rig: vp.Rig, keys: list, warn: list, clip: str) -> list:
    for t, pose, *_ in keys:
        _keep_up(rig, pose, warn)
        if _top(rig, pose) < 2.0:
            warn.append("%s at %.2f s leaves the top of the viewport (y %.0f)" % (clip, t, _top(rig, pose)))
    return keys


def opener(rig: vp.Rig, warn: list) -> tuple:
    gather = {"pelvis": (6, 10, 1), "torso": (0, 0, -4), "head": (0, 0, -6), "jaw": (0, 0, -4),
              "arm_back_upper": (0, 0, 10), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, -6),
              "arm_front_upper": (0, 0, 6), "arm_front_forearm": (0, 0, 4),
              "wing_front_inner": (0, 0, 8), "wing_front_outer": (0, 0, 6), "wing_back": (0, 0, -6),
              "loincloth": (0, 0, 4), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 6)}
    tear = {"pelvis": (14, -4, 3), "torso": (0, 0, 14), "head": (0, 0, 12), "jaw": (0, 0, -30),
            "arm_back_upper": (0, 0, 36), "arm_back_forearm": (0, 0, 24), "hand_back": (0, 0, 8), "scythe": (0, 0, -16),
            "arm_front_upper": (0, 0, -40), "arm_front_forearm": (0, 0, -22), "hand_front": (0, 0, -16),
            "wing_front_inner": (0, 0, -52), "wing_front_outer": (0, 0, -34), "wing_back": (0, 0, 34),
            "loincloth": (0, 0, -10), "tail_base": (0, 0, -18), "tail_tip": (0, 0, -16)}
    peak = _add(tear, {"pelvis": (3, -2, 1), "torso": (0, 0, 3), "head": (0, 0, 3), "jaw": (0, 0, -4),
                       "wing_front_inner": (0, 0, -5), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 4), "tail_tip": (0, 0, -4)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "jaw": (0, 0, -2), "arm_back_upper": (0, 0, 1)})
    thrust = {"pelvis": (-16, 10, -3), "torso": (0, 0, -12), "head": (0, 0, -6), "jaw": (0, 0, -26),
              "arm_back_upper": (0, 0, 50), "arm_back_forearm": (0, 0, 0), "hand_back": (0, 0, 0), "scythe": (0, 0, -30),
              "arm_front_upper": (0, 0, 18), "arm_front_forearm": (0, 0, 8),
              "wing_front_inner": (0, 0, 22), "wing_front_outer": (0, 0, 26), "wing_back": (0, 0, -22),
              "loincloth": (0, 0, 18), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 12)}
    blast = _add(thrust, {"pelvis": (-4, 2, 0), "torso": (0, 0, -2), "arm_back_upper": (0, 0, 2), "wing_front_inner": (0, 0, 3),
                          "wing_back": (0, 0, -3)})
    recoil = _add(blast, {"pelvis": (8, -4, 1), "torso": (0, 0, 4), "head": (0, 0, 4), "jaw": (0, 0, 6), "arm_back_upper": (0, 0, 6),
                          "scythe": (0, 0, -4)})
    ready = {"pelvis": (-4, 12, -2), "torso": (0, 0, -6), "head": (0, 0, 2), "jaw": (0, 0, -14),
             "arm_back_upper": (0, 0, 60), "arm_back_forearm": (0, 0, 30), "hand_back": (0, 0, 12), "scythe": (0, 0, 36),
             "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, -6),
             "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 8), "wing_back": (0, 0, -6),
             "loincloth": (0, 0, -8), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -10)}
    k = {n: _planted(rig, p, warn) for n, p in {"gather": gather, "tear": tear, "peak": peak, "tremble": tremble,
                                                "thrust": thrust, "blast": blast, "recoil": recoil, "ready": ready}.items()}
    keys = _up(rig, [(0.0, {}, "s", {"eyes": 0.0, "roar7": 0.0}), (0.30, k["gather"], "s", {"eyes": 0.4}),
                     (0.64, k["tear"], "o", {"eyes": 1.0, "roar7": 1.0}), (0.80, k["peak"], "o", {"roar7": 0.0}),
                     (1.23, k["tremble"], "s", {"eyes": 1.0}), (1.31, k["thrust"], "i", {}), (HIT[0], k["blast"], "l", {}),
                     (1.47, k["recoil"], "o", {"eyes": 0.9}), (DUR[0], k["ready"], "s", {"eyes": 0.8})], warn, "1")
    return {"atk_nightfall_1": _clip(rig, keys, DUR[0], hit=HIT[0])}, keys[-1][1]


def cross(rig: vp.Rig, warn: list, start: dict) -> tuple:
    # 2: the shadow glide and the diagonal cut ---------------------------------------------------------------------------------------
    lean = {"pelvis": (-12, 14, -3), "torso": (0, 0, -12), "head": (0, 0, 2), "jaw": (0, 0, -16),
            "arm_back_upper": (0, 0, 64), "arm_back_forearm": (0, 0, 32), "hand_back": (0, 0, 12), "scythe": (0, 0, 40),
            "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6),
            "wing_front_inner": (0, 0, 10), "wing_front_outer": (0, 0, 12), "wing_back": (0, 0, -10),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 12)}
    glide = _add(lean, {"pelvis": (-8, -2, -1), "torso": (0, 0, -2), "head": (0, 0, 2), "jaw": (0, 0, -2),
                        "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 2), "scythe": (0, 0, 4),
                        "wing_front_inner": (0, 0, 4), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -4),
                        "loincloth": (0, 0, 4), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 4)})
    swing = {"pelvis": (-30, 10, -3), "torso": (0, 0, -8), "head": (0, 0, 2), "jaw": (0, 0, -20),
             "arm_back_upper": (0, 0, 34), "arm_back_forearm": (0, 0, 14), "hand_back": (0, 0, 6), "scythe": (0, 0, 20),
             "arm_front_upper": (0, 0, 8), "wing_front_inner": (0, 0, 2), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -2),
             "loincloth": (0, 0, 8), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 4)}
    cut = {"pelvis": (-38, 18, -5), "torso": (0, 0, -16), "head": (0, 0, 8), "jaw": (0, 0, -22),
           "arm_back_upper": (0, 0, 0), "arm_back_forearm": (0, 0, 0), "hand_back": (0, 0, -2), "scythe": (0, 0, 16),
           "arm_front_upper": (0, 0, 22), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
           "wing_front_inner": (0, 0, 20), "wing_front_outer": (0, 0, 22), "wing_back": (0, 0, -20),
           "loincloth": (0, 0, 18), "tail_base": (0, 0, 16), "tail_tip": (0, 0, 14)}
    follow = _add(cut, {"pelvis": (-4, 6, -1), "torso": (0, 0, -5), "head": (0, 0, 2), "arm_back_upper": (0, 0, -6),
                        "arm_back_forearm": (0, 0, -3), "scythe": (0, 0, 14), "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -8),
                        "wing_back": (0, 0, 6), "loincloth": (0, 0, -8), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)})
    k = {"lean": _stepped(rig, lean, 14.0, 10.0, warn), "glide": _stepped(rig, glide, 20.0, 12.0, warn),
         "swing": _stepped(rig, swing, STEP * 0.8, 6.0, warn), "cut": _stepped(rig, cut, STEP, 0.0, warn),
         "follow": _tip_down(rig, _stepped(rig, follow, STEP, 0.0, warn), warn)}
    k["hold"] = _tip_down(rig, _stepped(rig, _add(follow, {"torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, 8), "pelvis": (2, -2, 0)}),
                                        STEP, 0.0, warn), warn)
    keys = _up(rig, [(0.0, start, "s", {"eyes": 0.8, "slash1": 0.0}), (0.10, k["lean"], "o", {"eyes": 1.0}),
                     (0.27, k["glide"], "s", {}), (HIT[1], k["swing"], "i", {"slash1": 1.0}), (0.42, k["cut"], "l", {"slash1": 1.0}),
                     (0.50, k["follow"], "o", {"slash1": 0.0, "eyes": 0.9}), (DUR[1], k["hold"], "s", {"eyes": 0.8})], warn, "2")
    out = {"atk_nightfall_2": _clip(rig, keys, DUR[1], hit=HIT[1])}
    # 3: the reverse cut, springing up ----------------------------------------------------------------------------------------------
    hold = k["hold"]
    coil = _add({n: v for n, v in hold.items() if not n.startswith("leg_")},
                {"pelvis": (6, 10, 1), "torso": (0, 0, -5), "head": (0, 0, -2), "jaw": (0, 0, -8), "arm_back_upper": (0, 0, -8),
                 "arm_back_forearm": (0, 0, -4), "wing_front_inner": (0, 0, 8), "wing_front_outer": (0, 0, 8), "wing_back": (0, 0, -8),
                 "tail_tip": (0, 0, 6)})
    tense = _add(coil, {"pelvis": (1, 2, 0), "torso": (0, 0, -1), "jaw": (0, 0, -3)})
    cut_pose = {"torso": (0, 0, 6), "head": (0, 0, -4), "jaw": (0, 0, -22), "hand_back": (0, 0, 6),
                "arm_front_upper": (0, 0, -18), "arm_front_forearm": (0, 0, -8),
                "wing_front_inner": (0, 0, -22), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 18),
                "loincloth": (0, 0, -14), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}

    def arc(arm: float, fa: float, sc: float, px: float, py: float, extra: dict = None) -> dict:
        return _add(cut_pose, {"pelvis": (px, py, 1), "arm_back_upper": (0, 0, arm), "arm_back_forearm": (0, 0, fa), "scythe": (0, 0, sc)},
                    extra or {})
    over = {"pelvis": (-30, -74, 3), "torso": (0, 0, 14), "head": (0, 0, -6), "jaw": (0, 0, -16),
            "arm_back_upper": (0, 0, 74), "arm_back_forearm": (0, 0, 36), "hand_back": (0, 0, 14), "scythe": (0, 0, 56),
            "arm_front_upper": (0, 0, -22), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -8),
            "wing_front_inner": (0, 0, -32), "wing_front_outer": (0, 0, -24), "wing_back": (0, 0, 28),
            "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -18)}
    hover = {"pelvis": (-14, -82, 1), "torso": (0, 0, 6), "head": (0, 0, -2), "jaw": (0, 0, -14),
             "arm_back_upper": (0, 0, 54), "arm_back_forearm": (0, 0, 26), "hand_back": (0, 0, 10), "scythe": (0, 0, 34),
             "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -12),
             "wing_front_inner": (0, 0, -38), "wing_front_outer": (0, 0, -28), "wing_back": (0, 0, 30),
             "loincloth": (0, 0, 10), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 14)}
    k3 = {"coil": _tip_down(rig, _stepped(rig, coil, STEP, 0.0, warn), warn),
          "tense": _tip_down(rig, _stepped(rig, tense, STEP, 0.0, warn), warn),
          "spring": _air(rig, arc(-6, -4, 2, -34, -14), back=(-30, -6), front=(-4, -4), toes=-12.0, warn=warn),
          "rcut": _air(rig, arc(14, 6, 13, -36, -36), warn=warn),
          "high": _air(rig, arc(44, 20, 30, -34, -58, {"torso": (0, 0, 4)}), warn=warn),
          "over": _air(rig, over, warn=warn), "hover": _air(rig, hover, warn=warn)}
    keys = _up(rig, [(0.0, hold, "s", {"eyes": 0.8, "slash2": 0.0, "drag": 0.0}), (0.14, k3["coil"], "s", {"eyes": 1.0, "drag": 1.0}),
                     (0.28, k3["tense"], "s", {"drag": 0.0}), (0.34, k3["spring"], "i", {"slash2": 1.0}),
                     (HIT[2], k3["rcut"], "l", {"slash2": 1.0}), (0.47, k3["high"], "l", {}),
                     (0.56, k3["over"], "o", {"slash2": 0.0, "eyes": 0.9}), (DUR[2], k3["hover"], "s", {"eyes": 0.9})], warn, "3")
    out["atk_nightfall_3"] = _clip(rig, keys, DUR[2], hit=HIT[2])
    return out, k3["hover"]


def barrage(rig: vp.Rig, warn: list, start: dict) -> tuple:
    base = {"pelvis": (-6, -86, -1), "torso": (0, 0, 8), "head": (0, 0, 4), "jaw": (0, 0, -24),
            "arm_back_upper": (0, 0, 54), "arm_back_forearm": (0, 0, 26), "hand_back": (0, 0, 10), "scythe": (0, 0, 34),
            "arm_front_upper": (0, 0, -30), "arm_front_forearm": (0, 0, -18), "hand_front": (0, 0, -12),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 12)}
    up_w = {"wing_front_inner": (0, 0, -48), "wing_front_outer": (0, 0, -32), "wing_back": (0, 0, 34)}
    down_w = {"wing_front_inner": (0, 0, 22), "wing_front_outer": (0, 0, 28), "wing_back": (0, 0, -24)}
    beat = {"pelvis": (0, 10, 0), "torso": (0, 0, -10), "head": (0, 0, -8), "jaw": (0, 0, -4), "arm_back_upper": (0, 0, -4)}

    def hov(*poses) -> dict:
        return _air(rig, _add(base, *poses), warn=warn)

    land = {"pelvis": (4, 20, 0), "torso": (0, 0, -10), "head": (0, 0, 4), "jaw": (0, 0, -14),
            "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 2), "hand_back": (0, 0, 0), "scythe": (0, 0, 10),
            "arm_front_upper": (0, 0, 12), "arm_front_forearm": (0, 0, 8),
            "wing_front_inner": (0, 0, 12), "wing_front_outer": (0, 0, 14), "wing_back": (0, 0, -10),
            "loincloth": (0, 0, 12), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 8)}
    crouch = _add(land, {"pelvis": (2, 6, 0), "torso": (0, 0, -3), "head": (0, 0, 2), "jaw": (0, 0, 4), "arm_back_upper": (0, 0, -4)})
    k = {"up1": hov(up_w), "dn1": hov(down_w, beat), "up2": hov(up_w, {"pelvis": (0, -2, 0)}), "dn2": hov(down_w, beat),
         "up3": hov(up_w, {"pelvis": (0, -4, 0), "torso": (0, 0, 2), "jaw": (0, 0, -4)}),
         "dn3": hov(down_w, beat, {"pelvis": (0, 4, 0), "torso": (0, 0, -2), "jaw": (0, 0, -6), "wing_front_inner": (0, 0, 6),
                                   "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -4)}),
         "after": hov(_add(down_w, {"wing_front_inner": (0, 0, -6)}), {"pelvis": (0, 18, 0), "torso": (0, 0, -6),
                                                                       "arm_back_upper": (0, 0, -12), "scythe": (0, 0, -6)}),
         "land": _tip_down(rig, _planted(rig, land, warn), warn), "crouch": _tip_down(rig, _planted(rig, crouch, warn), warn)}
    keys = _up(rig, [(0.0, start, "s", {"eyes": 0.9, "land7": 0.0}), (0.09, k["up1"], "o", {"eyes": 1.0}), (0.18, k["dn1"], "i", {}),
                     (0.28, k["up2"], "o", {}), (0.37, k["dn2"], "i", {}), (0.47, k["up3"], "o", {}),
                     (HIT[3], k["dn3"], "i", {}), (0.66, k["after"], "o", {"eyes": 0.9}),
                     (0.80, k["land"], "i", {"land7": 1.0}), (DUR[3], k["crouch"], "o", {"land7": 0.0, "eyes": 0.8})], warn, "4")
    return {"atk_nightfall_4": _clip(rig, keys, DUR[3], hit=HIT[3])}, k["crouch"]


def hook(rig: vp.Rig, warn: list, start: dict) -> tuple:
    tell = {"pelvis": (8, 26, 1), "torso": (0, 0, -14), "head": (0, 0, 4), "jaw": (0, 0, -14),
            "arm_back_upper": (0, 0, 4), "arm_back_forearm": (0, 0, -2), "hand_back": (0, 0, -2), "scythe": (0, 0, 12),
            "arm_front_upper": (0, 0, 14), "arm_front_forearm": (0, 0, 8),
            "wing_front_inner": (0, 0, 14), "wing_front_outer": (0, 0, 16), "wing_back": (0, 0, -12),
            "loincloth": (0, 0, 12), "tail_base": (0, 0, 12), "tail_tip": (0, 0, 10)}
    low = {"pelvis": (-46, 16, -6), "head": (0, 0, 6), "jaw": (0, 0, -24), "hand_back": (0, 0, 4),
           "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6),
           "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 8), "wing_back": (0, 0, -6),
           "loincloth": (0, 0, 10), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 8)}

    def sweep(arm: float, fa: float, sc: float, tor: float, extra: dict = None) -> dict:
        return _add(low, {"torso": (0, 0, tor), "arm_back_upper": (0, 0, arm), "arm_back_forearm": (0, 0, fa), "scythe": (0, 0, sc)},
                    extra or {})
    lunge = sweep(30, 0, 30, -22, {"pelvis": (-4, 6, -2), "wing_front_inner": (0, 0, 12), "wing_front_outer": (0, 0, 12),
                                    "wing_back": (0, 0, -10), "tail_tip": (0, 0, 8)})
    fling = {"pelvis": (-36, -4, 3), "torso": (0, 0, 8), "head": (0, 0, -6), "jaw": (0, 0, -18),
             "arm_back_upper": (0, 0, 70), "arm_back_forearm": (0, 0, 30), "hand_back": (0, 0, 10), "scythe": (0, 0, 40),
             "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -10),
             "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, -16), "wing_back": (0, 0, 18),
             "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}
    coil = {"pelvis": (-16, 22, 0), "torso": (0, 0, -6), "head": (0, 0, 2), "jaw": (0, 0, -16),
            "arm_back_upper": (0, 0, 70), "arm_back_forearm": (0, 0, 34), "hand_back": (0, 0, 12), "scythe": (0, 0, 46),
            "arm_front_upper": (0, 0, -16), "arm_front_forearm": (0, 0, -8),
            "wing_front_inner": (0, 0, -30), "wing_front_outer": (0, 0, -24), "wing_back": (0, 0, 28),
            "loincloth": (0, 0, -6), "tail_base": (0, 0, -8), "tail_tip": (0, 0, -10)}
    k = {"tell": _tip_down(rig, _planted(rig, tell, warn), warn), "lunge": _tip_down(rig, _stepped(rig, lunge, LUNGE, 0.0, warn), warn),
         "under": _stepped(rig, sweep(40, 4, -10, -16), LUNGE, 0.0, warn), "hook": _stepped(rig, sweep(52, 10, 4, -12), LUNGE, 0.0, warn),
         "fling": _stepped(rig, fling, LUNGE, 0.0, warn), "coil": _stepped(rig, coil, LUNGE * 0.5, 0.0, warn)}
    keys = _up(rig, [(0.0, start, "s", {"eyes": 0.8, "slash7h": 0.0}), (0.14, k["tell"], "o", {"eyes": 1.0}),
                     (0.30, k["lunge"], "i", {}), (0.39, k["under"], "s", {"slash7h": 1.0}),
                     (HIT[4], k["hook"], "l", {"slash7h": 1.0}), (0.54, k["fling"], "o", {"slash7h": 0.0, "eyes": 0.9}),
                     (DUR[4], k["coil"], "s", {"eyes": 1.0})], warn, "5")
    return {"atk_nightfall_5": _clip(rig, keys, DUR[4], hit=HIT[4])}, k["coil"]


def finisher(rig: vp.Rig, warn: list, start: dict) -> dict:
    leap = {"pelvis": (-10, -66, 2), "torso": (0, 0, 12), "head": (0, 0, 6), "jaw": (0, 0, -28),
            "arm_back_upper": (0, 0, 70), "arm_back_forearm": (0, 0, 30), "hand_back": (0, 0, 10), "scythe": (0, 0, 30),
            "arm_front_upper": (0, 0, -30), "arm_front_forearm": (0, 0, -16), "hand_front": (0, 0, -10),
            "wing_front_inner": (0, 0, -50), "wing_front_outer": (0, 0, -34), "wing_back": (0, 0, 34),
            "loincloth": (0, 0, 10), "tail_base": (0, 0, -16), "tail_tip": (0, 0, -18)}
    top = _add(leap, {"pelvis": (0, -6, 0), "torso": (0, 0, 3), "head": (0, 0, 2), "jaw": (0, 0, -2),
                      "wing_front_inner": (0, 0, -4), "wing_back": (0, 0, 4), "arm_back_upper": (0, 0, 2)})
    tremble = _add(top, {"pelvis": (1, -1, 0), "jaw": (0, 0, -3), "torso": (0, 0, 1)})
    over = {"pelvis": (-24, -50, -4), "torso": (0, 0, -8), "head": (0, 0, 4), "jaw": (0, 0, -24),
            "arm_back_upper": (0, 0, 64), "arm_back_forearm": (0, 0, 28), "hand_back": (0, 0, 10), "scythe": (0, 0, 40),
            "arm_front_upper": (0, 0, 0), "wing_front_inner": (0, 0, -4), "wing_front_outer": (0, 0, 0), "wing_back": (0, 0, 4),
            "loincloth": (0, 0, -12), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -12)}
    plunge = {"pelvis": (-32, -30, -6), "torso": (0, 0, -16), "head": (0, 0, 6), "jaw": (0, 0, -26),
              "arm_back_upper": (0, 0, 40), "arm_back_forearm": (0, 0, 16), "hand_back": (0, 0, 6), "scythe": (0, 0, 28),
              "arm_front_upper": (0, 0, 10), "wing_front_inner": (0, 0, 12), "wing_front_outer": (0, 0, 16), "wing_back": (0, 0, -12),
              "loincloth": (0, 0, -6), "tail_base": (0, 0, -4), "tail_tip": (0, 0, -6)}
    chop = {"pelvis": (-40, 18, -6), "torso": (0, 0, -22), "head": (0, 0, 10), "jaw": (0, 0, -30),
            "arm_back_upper": (0, 0, 20), "arm_back_forearm": (0, 0, 4), "hand_back": (0, 0, -2), "scythe": (0, 0, 22),
            "arm_front_upper": (0, 0, 28), "arm_front_forearm": (0, 0, 12), "hand_front": (0, 0, 8),
            "wing_front_inner": (0, 0, 30), "wing_front_outer": (0, 0, 32), "wing_back": (0, 0, -28),
            "loincloth": (0, 0, 26), "tail_base": (0, 0, 10), "tail_tip": (0, 0, -4)}
    bite = _add(chop, {"pelvis": (-4, 8, -1), "torso": (0, 0, -4), "arm_back_upper": (0, 0, -6), "arm_back_forearm": (0, 0, -4)})
    buried = _add(bite, {"pelvis": (0, 4, 0), "torso": (0, 0, -2), "jaw": (0, 0, 10), "head": (0, 0, -2)})
    rise = {"pelvis": (-10, 6, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "jaw": (0, 0, -6),
            "arm_back_upper": (0, 0, 14), "arm_back_forearm": (0, 0, 6), "scythe": (0, 0, 8),
            "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 6),
            "loincloth": (0, 0, 4), "tail_base": (0, 0, 3), "tail_tip": (0, 0, 6)}
    k = {"leap": _air(rig, leap, warn=warn), "top": _air(rig, top, warn=warn), "tremble": _air(rig, tremble, warn=warn),
         "over": _air(rig, over, back=(-10, -16), front=(10, -20), toes=-12.0, warn=warn),
         "plunge": _air(rig, plunge, back=(-20, -10), front=(30, -16), toes=-6.0, warn=warn),
         "chop": _stepped(rig, chop, STEP, 0.0, warn),
         "bite": _tip_down(rig, _stepped(rig, bite, STEP, 0.0, warn), warn),
         "buried": _tip_down(rig, _stepped(rig, buried, STEP, 0.0, warn), warn),
         "rise": _stepped(rig, rise, STEP * 0.4, 14.0, warn), "home": _planted(rig, _add(rise, {"pelvis": (6, -3, 1)}), warn)}
    keys = _up(rig, [(0.0, start, "s", {"eyes": 1.0, "slash7f": 0.0, "bite7": 0.0, "land7": 0.0}),
                     (0.22, k["leap"], "o", {"eyes": 1.0}), (0.36, k["top"], "o", {}), (0.60, k["tremble"], "s", {}),
                     (0.68, k["over"], "i", {"slash7f": 1.0}), (HIT[5], k["plunge"], "l", {"slash7f": 1.0}),
                     (0.81, k["chop"], "l", {}), (0.85, k["bite"], "o", {"slash7f": 0.0, "bite7": 1.0, "land7": 1.0}),
                     (0.95, k["bite"], "s", {"bite7": 0.0, "land7": 0.0}),
                     (1.15, k["buried"], "s", {"eyes": 0.8}), (1.45, k["rise"], "s", {"eyes": 0.4}),
                     (1.62, k["home"], "s", {"eyes": 0.2}), (DUR[5], {}, "s", {"eyes": 0.0})], warn, "6")
    return {"atk_nightfall_6": _clip(rig, keys, DUR[5], hit=HIT[5])}


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    clips, end1 = opener(rig, warn)
    out.update(clips)
    clips, end3 = cross(rig, warn, end1)
    out.update(clips)
    clips, end4 = barrage(rig, warn, end3)
    out.update(clips)
    clips, end5 = hook(rig, warn, end4)
    out.update(clips)
    out.update(finisher(rig, warn, end5))
    return out
