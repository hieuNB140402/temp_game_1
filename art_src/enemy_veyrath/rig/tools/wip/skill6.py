"""Veyrath skill 6, Mưa Khí Mộ Địa (kit skill_6_mua_khi_mo_dia): four clips, one per hit, chained (each starts on the pose the last one
ended on; the last ends at rest). Authored like veyrath_moves.py (pose dicts {part: (dx, dy, rot)} from rest in parent space; keys
(t, pose, ease, fx); feet planted by IK unless he leaves the floor on purpose).

The kit's clip (1.95 s, hits 0.48 / 0.84 / 1.16 / 1.56): he crouches, springs up and hovers high on beating wings (root_y -22 to -28 art px)
while he works the field from afar, then lands. Here, stretched about 2.5x with a hold at every peak (the gem and the eyes flare):
  1 atk_grave_1  a crouch, one great wing beat lifts him off the floor, the scythe goes up overhead (hold), then a slash through the empty
                 air: grave mist pours off the blade and rolls along the floor to the hero (the hit: it reaches him). He hovers on.
  2 atk_grave_2  hovering, he draws the scythe down under his feet, the free claw spread back (hold: the ground under the hero cracks
                 and glows), then rips the blade up in front of him over his head: grave spikes burst up under the hero.
  3 atk_grave_3  the scythe held up high, its blade hanging point down (hold: a line of cracks glows from his side to the hero), then
                 driven straight down at the mist: spikes run along the floor and burst biggest under the hero (his buffs lose a turn).
  4 atk_grave_4  he drops out of the air and lands in a dip, draws the scythe up behind his head (hold), then brings it round and out
                 level in front of him, the blade pointing at the hero: a phantom of the scythe flies off it, level across the arena
                 at chest height through the hero. Follow-through, a step home, rest.
FX params (EnemyRigFx): eyes; smears grave1 (the slash in the air), grave2 (the rip up), grave3 (the stab), grave4 (the sweep); bursts lift (dust and mist
blown off the floor by the first wing beat), land6 (on landing; "land" is skill 3's). The mist, the ground tells, the spikes and the phantom scythe are drawn
in the arena by VeyrathGraveHud from the attack's data.
"""

import veyrath_pose as vp
from veyrath_anims import _add, _planted
from veyrath_moves import _keep_up, _clip, _stepped

HIT1, HIT2, HIT3, HIT4 = 1.00, 0.62, 0.64, 0.90   # the mist reaches the hero / spikes / spikes / the phantom crosses the hero
DUR1, DUR2, DUR3, DUR4 = 1.30, 0.95, 1.00, 1.70
HOVER = -80.0   # the pelvis while he hovers (rig px; the kit: root_y -22 to -28 art px, kept lower to stay in the rig canvas)
STEP4 = 34.0    # the step in on the sweep

META = {
    "smears": [
        {"param": "grave1", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 7, "outer": "c84bff", "inner": "2a1038"},
        {"param": "grave2", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "b442e8", "inner": "2a1038"},
        {"param": "grave3", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "d440ff", "inner": "2a1038"},
        {"param": "grave4", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 8, "outer": "ff4d9b", "inner": "5a1f6e"},
    ],
    "bursts": {"lift": {"kind": "sweep", "at": "grave_feet"}, "land6": {"kind": "sweep", "at": "grave_feet"}},
    "fx_points": {"grave_feet": ["pelvis", [-20.0, 162.0]]},
}

W_UP = {"wing_front_inner": (0, 0, -30), "wing_front_outer": (0, 0, -20), "wing_back": (0, 0, 24)}
W_SPREAD = {"wing_front_inner": (0, 0, -38), "wing_front_outer": (0, 0, -24), "wing_back": (0, 0, 30)}
W_DOWN = {"wing_front_inner": (0, 0, 20), "wing_front_outer": (0, 0, 24), "wing_back": (0, 0, -18)}
W_MID = {"wing_front_inner": (0, 0, -8), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 6)}


def _air(rig: vp.Rig, pose: dict, back=(-4.0, -54.0), front=(24.0, -40.0), toes: float = -38.0, warn: list = None) -> dict:
    """Off the floor: the legs hang from the pelvis wherever it is, the knees drawn up; back / front shift each ankle from where it would
    hang (rig px), toes = the feet's world angle (negative: toes down)."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    px, py, _ = pose.get("pelvis", (0.0, 0.0, 0.0))
    for side, ft, off in (("back", "leg_back_foot", back), ("front", "leg_front_foot", front)):
        ax, ay = rig.pivot[ft]
        rig.plant(pose, side, ankle=(ax + px + off[0], ay + py + off[1]), foot_rot=toes, warn=warn)
    return pose


def _w(base: dict, wings: dict) -> dict:
    out = dict(base)
    out.update(wings)
    return out


def _arm(a: float, f: float, h: float, s: float) -> dict:
    return {"arm_back_upper": (0, 0, a), "arm_back_forearm": (0, 0, f), "hand_back": (0, 0, h), "scythe": (0, 0, s)}


def mist(rig: vp.Rig, warn: list) -> tuple:
    crouch = _w(dict(_arm(-6, -4, 0, -4), **{"pelvis": (6, 30, 2), "torso": (0, 0, 8), "head": (0, 0, -4), "jaw": (0, 0, -8),
                "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, -6),
                "loincloth": (0, 0, -6), "tail_base": (0, 0, -8), "tail_tip": (0, 0, -6)}), W_UP)
    lift = _w(dict(_arm(30, 14, 6, 6), **{"pelvis": (4, -36, 0), "torso": (0, 0, 2), "head": (0, 0, -2), "jaw": (0, 0, -12),
              "arm_front_upper": (0, 0, -16), "arm_front_forearm": (0, 0, -8),
              "loincloth": (0, 0, 10), "tail_base": (0, 0, 12), "tail_tip": (0, 0, 14)}), W_DOWN)
    rise = _w(dict(_arm(50, 24, 10, 6), **{"pelvis": (8, HOVER + 6, 1), "torso": (0, 0, 6), "head": (0, 0, -6), "jaw": (0, 0, -14),
              "arm_front_upper": (0, 0, -24), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -8),
              "loincloth": (0, 0, 6), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 10)}), W_UP)
    peak = _w(dict(_arm(60, 30, 12, 8), **{"pelvis": (12, HOVER - 6, 2), "torso": (0, 0, 10), "head": (0, 0, -8), "jaw": (0, 0, -18),
              "arm_front_upper": (0, 0, -28), "arm_front_forearm": (0, 0, -14), "hand_front": (0, 0, -10),
              "loincloth": (0, 0, 4), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -10)}), W_SPREAD)
    tremble = _add(peak, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "arm_back_upper": (0, 0, 2), "scythe": (0, 0, 2), "jaw": (0, 0, -3),
                          "wing_front_inner": (0, 0, -2), "wing_back": (0, 0, 2)})
    swing = _w(dict(_arm(24, 8, 2, 4), **{"pelvis": (-6, HOVER + 2, -2), "torso": (0, 0, -8), "head": (0, 0, 4), "jaw": (0, 0, -22),
               "arm_front_upper": (0, 0, -6), "loincloth": (0, 0, 8), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 4)}),
               {"wing_front_inner": (0, 0, 10), "wing_front_outer": (0, 0, 14), "wing_back": (0, 0, -8)})
    cut = _w(dict(_arm(-14, -8, -4, -12), **{"pelvis": (-12, HOVER + 8, -3), "torso": (0, 0, -14), "head": (0, 0, 8), "jaw": (0, 0, -22),
             "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6), "loincloth": (0, 0, 14), "tail_base": (0, 0, 12),
             "tail_tip": (0, 0, 10)}), W_DOWN)
    follow = _add(cut, {"pelvis": (2, -6, 1), "torso": (0, 0, 3), "arm_back_upper": (0, 0, -6), "scythe": (0, 0, -4),
                        "wing_front_inner": (0, 0, -16), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 14),
                        "loincloth": (0, 0, -6), "tail_tip": (0, 0, -6)})
    up = _w(dict(_arm(0, 0, 0, -2), **{"pelvis": (-2, HOVER - 6, 0), "torso": (0, 0, -4), "head": (0, 0, 2), "jaw": (0, 0, -12),
            "arm_front_upper": (0, 0, -8), "loincloth": (0, 0, -4), "tail_base": (0, 0, -4), "tail_tip": (0, 0, -8)}), W_UP)
    down = _w(_add(up, {"pelvis": (0, 8, 0), "torso": (0, 0, 1), "jaw": (0, 0, 2), "loincloth": (0, 0, 6), "tail_tip": (0, 0, 8)}), W_DOWN)
    end = _w(dict(_arm(8, 4, 0, 2), **{"pelvis": (2, HOVER, 0), "torso": (0, 0, 0), "head": (0, 0, 0), "jaw": (0, 0, -8),
             "arm_front_upper": (0, 0, -8), "loincloth": (0, 0, 2), "tail_base": (0, 0, 2), "tail_tip": (0, 0, 4)}), W_MID)
    k = {"crouch": _planted(rig, crouch, warn), "lift": _air(rig, lift, back=(-4, -8), front=(10, -6), toes=-30.0, warn=warn),
         "rise": _air(rig, rise, warn=warn), "peak": _air(rig, peak, warn=warn), "tremble": _air(rig, tremble, warn=warn),
         "swing": _air(rig, swing, warn=warn), "cut": _air(rig, cut, back=(-14, -30), front=(16, -18), warn=warn),
         "follow": _air(rig, follow, warn=warn), "up": _air(rig, up, warn=warn), "down": _air(rig, down, back=(-8, -40), front=(22, -26), warn=warn),
         "end": _air(rig, end, warn=warn)}
    for p in k.values():
        _keep_up(rig, p, warn)
    keys = [(0.0, {}, "s", {"eyes": 0.0, "lift": 0.0, "grave1": 0.0}),
            (0.16, k["crouch"], "s", {"eyes": 0.6}),
            (0.30, k["lift"], "o", {"eyes": 1.0, "lift": 1.0}),
            (0.44, k["rise"], "o", {"lift": 0.0}),
            (0.56, k["peak"], "o", {"eyes": 1.0}),
            (0.70, k["tremble"], "s", {}),
            (0.75, k["swing"], "i", {"grave1": 1.0}),
            (0.79, k["cut"], "l", {"grave1": 1.0}),
            (0.90, k["follow"], "o", {"grave1": 0.0, "eyes": 0.9}),
            (HIT1, k["up"], "s", {}),
            (1.15, k["down"], "s", {"eyes": 0.8}),
            (DUR1, k["end"], "s", {"eyes": 0.7})]
    return {"atk_grave_1": _clip(rig, keys, DUR1, hit=HIT1)}, k["end"]


def spikes(rig: vp.Rig, warn: list, start: dict) -> tuple:
    # 2: the scythe drawn down low under him (hold), then ripped up over his head: the spikes rise ---------------------------------
    lower = _w(dict(_arm(-6, -4, 0, -10), **{"pelvis": (6, HOVER - 4, 2), "torso": (0, 0, -8), "head": (0, 0, 6), "jaw": (0, 0, -14),
               "arm_front_upper": (0, 0, -30), "arm_front_forearm": (0, 0, -20), "hand_front": (0, 0, -16),
               "loincloth": (0, 0, 4), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 8)}), W_UP)
    coil = _w(dict(_arm(-14, -8, -2, -16), **{"pelvis": (10, HOVER + 2, 3), "torso": (0, 0, -12), "head": (0, 0, 8), "jaw": (0, 0, -20),
              "arm_front_upper": (0, 0, -40), "arm_front_forearm": (0, 0, -26), "hand_front": (0, 0, -20),
              "loincloth": (0, 0, 8), "tail_base": (0, 0, 8), "tail_tip": (0, 0, 10)}), W_SPREAD)
    ctremble = _add(coil, {"pelvis": (1, 1, 0), "arm_back_upper": (0, 0, -1), "scythe": (0, 0, -2), "hand_front": (0, 0, 4), "jaw": (0, 0, -3)})
    rip = _w(dict(_arm(30, 14, 6, 22), **{"pelvis": (-4, HOVER - 6, -1), "torso": (0, 0, 2), "head": (0, 0, -4), "jaw": (0, 0, -24),
             "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -8),
             "loincloth": (0, 0, -4), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)}), W_DOWN)
    top = _w(dict(_arm(60, 30, 12, 14), **{"pelvis": (-2, HOVER - 12, 2), "torso": (0, 0, 9), "head": (0, 0, -6), "jaw": (0, 0, -20),
             "arm_front_upper": (0, 0, -24), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -8),
             "loincloth": (0, 0, -10), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -14)}),
             {"wing_front_inner": (0, 0, 14), "wing_front_outer": (0, 0, 18), "wing_back": (0, 0, -12)})
    over = _add(top, {"pelvis": (2, 4, 0), "torso": (0, 0, -1), "arm_back_upper": (0, 0, -3), "scythe": (0, 0, -3), "jaw": (0, 0, 6),
                      "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 16), "tail_tip": (0, 0, 6)})
    end2 = _w(dict(_arm(50, 24, 10, 6), **{"pelvis": (4, HOVER, 1), "torso": (0, 0, 6), "head": (0, 0, -4), "jaw": (0, 0, -10),
              "arm_front_upper": (0, 0, -14), "arm_front_forearm": (0, 0, -8),
              "loincloth": (0, 0, -2), "tail_base": (0, 0, -2), "tail_tip": (0, 0, 2)}), W_MID)
    k = {"lower": _air(rig, lower, warn=warn), "coil": _air(rig, coil, warn=warn), "ctremble": _air(rig, ctremble, warn=warn),
         "rip": _air(rig, rip, back=(-8, -40), front=(22, -26), warn=warn), "top": _air(rig, top, back=(-8, -40), front=(22, -26), warn=warn),
         "over": _air(rig, over, warn=warn), "end2": _air(rig, end2, warn=warn)}
    for p in k.values():
        _keep_up(rig, p, warn)
    out = {}
    out["atk_grave_2"] = _clip(rig, [(0.0, start, "s", {"eyes": 0.7, "grave2": 0.0}), (0.16, k["lower"], "s", {"eyes": 0.9}),
                                     (0.30, k["coil"], "o", {"eyes": 1.0}), (0.46, k["ctremble"], "s", {}),
                                     (0.56, k["rip"], "i", {"grave2": 1.0}), (HIT2, k["top"], "l", {"grave2": 1.0, "eyes": 1.0}),
                                     (0.74, k["over"], "o", {"grave2": 0.0, "eyes": 0.9}), (DUR2, k["end2"], "s", {"eyes": 0.7})], DUR2, hit=HIT2)
    # 3: the scythe held up high, blade hanging (hold), then driven straight down at the mist ----------------------------------------
    raise_ = _w(dict(_arm(70, 36, 12, -96), **{"pelvis": (8, HOVER - 8, 2), "torso": (0, 0, 8), "head": (0, 0, -6), "jaw": (0, 0, -14),
                 "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -6),
                 "loincloth": (0, 0, -6), "tail_base": (0, 0, -8), "tail_tip": (0, 0, -10)}), W_UP)
    peak = _w(_add(raise_, {"pelvis": (2, -2, 1), "torso": (0, 0, 3), "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 4),
                            "scythe": (0, 0, -6), "jaw": (0, 0, -4)}), W_SPREAD)
    stremble = _add(peak, {"pelvis": (1, 1, 0), "arm_back_upper": (0, 0, 1), "scythe": (0, 0, -1), "jaw": (0, 0, -2)})
    stab = _w(dict(_arm(-6, -4, 0, 24), **{"pelvis": (-8, HOVER + 6, -3), "torso": (0, 0, -16), "head": (0, 0, 8), "jaw": (0, 0, -24),
               "arm_front_upper": (0, 0, 12), "arm_front_forearm": (0, 0, 8),
               "loincloth": (0, 0, 12), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 8)}), W_DOWN)
    deep = _add(stab, {"pelvis": (-4, 6, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "arm_back_upper": (0, 0, -10), "arm_back_forearm": (0, 0, -6),
                       "scythe": (0, 0, 8)})
    follow3 = _w(_add(deep, {"pelvis": (4, -8, 1), "torso": (0, 0, 4), "jaw": (0, 0, 8), "arm_back_upper": (0, 0, 6)}), W_UP)
    end3 = _w(dict(_arm(16, 8, 0, 6), **{"pelvis": (0, HOVER, 0), "torso": (0, 0, -2), "head": (0, 0, 2), "jaw": (0, 0, -10),
               "arm_front_upper": (0, 0, -10), "loincloth": (0, 0, 2), "tail_base": (0, 0, 2), "tail_tip": (0, 0, 4)}), W_MID)
    k3 = {"raise": _air(rig, raise_, warn=warn), "peak": _air(rig, peak, warn=warn), "stremble": _air(rig, stremble, warn=warn),
          "stab": _air(rig, stab, back=(-14, -30), front=(16, -18), warn=warn), "deep": _air(rig, deep, back=(-14, -28), front=(16, -16), warn=warn),
          "follow3": _air(rig, follow3, warn=warn), "end3": _air(rig, end3, warn=warn)}
    for p in k3.values():
        _keep_up(rig, p, warn)
    out["atk_grave_3"] = _clip(rig, [(0.0, k["end2"], "s", {"eyes": 0.7, "grave3": 0.0}), (0.18, k3["raise"], "o", {"eyes": 0.9}),
                                     (0.30, k3["peak"], "o", {"eyes": 1.0}), (0.46, k3["stremble"], "s", {}),
                                     (0.58, k3["stab"], "i", {"grave3": 1.0}), (HIT3, k3["deep"], "l", {"grave3": 1.0}),
                                     (0.78, k3["follow3"], "o", {"grave3": 0.0, "eyes": 0.9}), (DUR3, k3["end3"], "s", {"eyes": 0.7})], DUR3, hit=HIT3)
    return out, k3["end3"]


def sweep(rig: vp.Rig, warn: list, start: dict) -> dict:
    drop = _w(dict(_arm(20, 10, 0, 6), **{"pelvis": (4, -36, 0), "torso": (0, 0, 4), "head": (0, 0, -2), "jaw": (0, 0, -10),
              "arm_front_upper": (0, 0, -14), "loincloth": (0, 0, -10), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -14)}), W_UP)
    dip = _w(dict(_arm(24, 12, 0, 8), **{"pelvis": (8, 30, 2), "torso": (0, 0, -6), "head": (0, 0, 4), "jaw": (0, 0, -12),
             "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, 6),
             "loincloth": (0, 0, 10), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 8)}), W_DOWN)
    wind = _w(dict(_arm(70, 34, 14, 40), **{"pelvis": (12, 12, 3), "torso": (0, 0, 12), "head": (0, 0, -8), "jaw": (0, 0, -14),
              "arm_front_upper": (0, 0, 16), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 6),
              "loincloth": (0, 0, -10), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -14)}), W_UP)
    peak = _w(_add(wind, {"pelvis": (4, 2, 1), "torso": (0, 0, 3), "arm_back_upper": (0, 0, 6), "scythe": (0, 0, 4), "jaw": (0, 0, -4),
                          "tail_tip": (0, 0, -4)}), W_SPREAD)
    tremble = _add(peak, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "arm_back_upper": (0, 0, 2), "scythe": (0, 0, 2), "jaw": (0, 0, -2)})
    swing = _w(dict(_arm(64, 20, 8, 18), **{"pelvis": (-8, 12, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "jaw": (0, 0, -20),
               "arm_front_upper": (0, 0, -8), "loincloth": (0, 0, 6), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 2)}),
               {"wing_front_inner": (0, 0, 4), "wing_front_outer": (0, 0, 6), "wing_back": (0, 0, -4)})
    release = _w(dict(_arm(62, 4, 0, -2), **{"pelvis": (-30, 14, -4), "torso": (0, 0, -12), "head": (0, 0, 8), "jaw": (0, 0, -22),
                 "arm_front_upper": (0, 0, 20), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
                 "loincloth": (0, 0, 16), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 12)}), W_DOWN)
    follow = _add(release, {"pelvis": (-6, 6, -1), "torso": (0, 0, -4), "arm_back_upper": (0, 0, -10), "arm_back_forearm": (0, 0, -4),
                            "scythe": (0, 0, -6), "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -6), "wing_back": (0, 0, 6),
                            "loincloth": (0, 0, -6), "tail_tip": (0, 0, -6)})
    hold = _add(follow, {"torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, 8), "pelvis": (2, -2, 0)})
    settle = dict(_arm(10, 4, 0, 4), **{"pelvis": (-6, 3, 0), "torso": (0, 0, 2), "head": (0, 0, 1), "jaw": (0, 0, -4),
                  "wing_front_inner": (0, 0, -4), "wing_front_outer": (0, 0, -3), "wing_back": (0, 0, 4),
                  "loincloth": (0, 0, 4), "tail_base": (0, 0, 3), "tail_tip": (0, 0, 6)})
    k = {"drop": _air(rig, drop, back=(-6, -10), front=(12, -8), toes=-28.0, warn=warn), "dip": _planted(rig, dip, warn),
         "wind": _planted(rig, wind, warn), "peak": _planted(rig, peak, warn), "tremble": _planted(rig, tremble, warn),
         "swing": _stepped(rig, swing, STEP4 * 0.6, 12.0, warn), "release": _stepped(rig, release, STEP4, 0.0, warn),
         "follow": _stepped(rig, follow, STEP4, 0.0, warn), "hold": _stepped(rig, hold, STEP4, 0.0, warn),
         "back": _stepped(rig, _add(settle, {"pelvis": (-4, -2, 0)}), STEP4 * 0.4, 14.0, warn), "settle": _planted(rig, settle, warn)}
    for p in k.values():
        _keep_up(rig, p, warn)
    keys = [(0.0, start, "s", {"eyes": 0.7, "land6": 0.0, "grave4": 0.0}),
            (0.16, k["drop"], "i", {"eyes": 0.8}),
            (0.26, k["dip"], "o", {"land6": 1.0}),
            (0.36, k["dip"], "s", {"land6": 0.0}),
            (0.52, k["wind"], "o", {"eyes": 1.0}),
            (0.62, k["peak"], "o", {}),
            (0.74, k["tremble"], "s", {}),
            (0.78, k["swing"], "i", {"grave4": 1.0}),
            (0.82, k["release"], "l", {"grave4": 1.0}),
            (0.94, k["follow"], "o", {"grave4": 0.0, "eyes": 0.9}),
            (1.10, k["hold"], "s", {"eyes": 0.6}),
            (1.38, k["back"], "s", {"eyes": 0.3}),
            (1.52, k["settle"], "s", {"eyes": 0.1}),
            (DUR4, {}, "s", {"eyes": 0.0})]
    return {"atk_grave_4": _clip(rig, keys, DUR4, hit=HIT4)}


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    clips, end1 = mist(rig, warn)
    out.update(clips)
    clips, end3 = spikes(rig, warn, end1)
    out.update(clips)
    out.update(sweep(rig, warn, end3))
    return out
