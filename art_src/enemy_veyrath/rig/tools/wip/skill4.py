"""Veyrath skill 4, Nhãn Hồn Phệ Mệnh (kit skill_4_nhan_hon_phe_menh): four clips, one per hit, each starting on the pose the last one
ended on (veyrath_moves.py is the model: pose dicts {part: (dx, dy, rot)} from rest in parent space, keys (t, pose, ease, fx)).

1 atk_souleye_1  he rears back, jaw wide, wings spread, the scythe's gem lifted beside his face; the eyes flare and he holds still
                 (the tell), then the head snaps forward and the twin eye beam fires (the beam itself is drawn in the arena, VeyrathSoulEyeFx).
2 atk_souleye_2  a shorter second rear and hold, a harder snap: the second beam.
3 atk_souleye_3  the scythe is swung up high, the gem flares (hold), then he steps in and thrusts the gem at the hero: the soul chain flies.
4 atk_souleye_4  he sinks and grips (the free claw clenched), holds with the gem flaring, then heaves back, the scythe wrenched up over his
                 shoulder: the chain snaps tight and bursts; he arches as the stolen soul flows into him, and settles home.
  atk_souleye_break  the chain was perfectly dodged: it whips through nothing, he lurches after it, drags the scythe back and recovers.

FX params: eyes (EnemyRigFx).
"""
import veyrath_pose as vp
from veyrath_anims import _add, _planted
from veyrath_moves import _stepped, _keep_up, _clip

HIT1, HIT2, HIT3, HIT4 = 0.66, 0.40, 0.62, 0.62   # the beam leaves the eyes / the chain leaves the gem / the chain bursts
DUR1, DUR2, DUR3, DUR4, DUR_BREAK = 0.95, 0.75, 1.00, 1.45, 0.95
STEP3 = 30.0   # the step toward the hero on the chain's thrust (rig px)

META: dict = {}


def beams(rig: vp.Rig, warn: list) -> dict:
    # 1 -----------------------------------------------------------------------------------------------------------------------------
    rear = {"pelvis": (14, 8, 3), "torso": (0, 0, 13), "head": (0, 0, 14), "jaw": (0, 0, -28),
            "arm_back_upper": (0, 0, -8), "arm_back_forearm": (0, 0, -6), "hand_back": (0, 0, -4), "scythe": (0, 0, -8),
            "arm_front_upper": (0, 0, -18), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -8),
            "wing_front_inner": (0, 0, -24), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 20),
            "loincloth": (0, 0, -6), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -10)}
    peak = _add(rear, {"pelvis": (3, 2, 1), "torso": (0, 0, 3), "head": (0, 0, 4), "jaw": (0, 0, -4), "wing_front_inner": (0, 0, -3),
                       "wing_back": (0, 0, 3), "arm_back_upper": (0, 0, -2), "tail_tip": (0, 0, -4)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "head": (0, 0, 1), "jaw": (0, 0, -2), "torso": (0, 0, 1)})
    fire = {"pelvis": (-14, 8, -2), "torso": (0, 0, -7), "head": (0, 0, -10), "jaw": (0, 0, -22),
            "arm_back_upper": (0, 0, 6), "arm_back_forearm": (0, 0, 2), "hand_back": (0, 0, 2), "scythe": (0, 0, 2),
            "arm_front_upper": (0, 0, -6), "arm_front_forearm": (0, 0, -4),
            "wing_front_inner": (0, 0, 10), "wing_front_outer": (0, 0, 12), "wing_back": (0, 0, -8),
            "loincloth": (0, 0, 6), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 8)}
    recoil = _add(fire, {"pelvis": (5, -2, 1), "torso": (0, 0, 2), "head": (0, 0, 6), "jaw": (0, 0, 4)})
    hold1 = _add(fire, {"pelvis": (3, -1, 0), "torso": (0, 0, 1), "head": (0, 0, 3), "jaw": (0, 0, 8)})
    k = {n: _keep_up(rig, _planted(rig, p, warn), warn) for n, p in
         {"rear": rear, "peak": peak, "tremble": tremble, "fire": fire, "recoil": recoil, "hold1": hold1}.items()}
    out = {}
    out["atk_souleye_1"] = _clip(rig, [(0.0, {}, "s", {"eyes": 0.0}), (0.30, k["rear"], "o", {"eyes": 0.8}),
                                       (0.44, k["peak"], "o", {"eyes": 1.0}), (0.58, k["tremble"], "s", {"eyes": 1.0}),
                                       (0.66, k["fire"], "i", {"eyes": 1.0}), (0.76, k["recoil"], "o", {"eyes": 0.9}),
                                       (DUR1, k["hold1"], "s", {"eyes": 0.7})], DUR1, hit=HIT1)
    # 2 -----------------------------------------------------------------------------------------------------------------------------
    rear2 = _add(rear, {"pelvis": (-4, 0, 0), "torso": (0, 0, -3), "head": (0, 0, -2)})
    peak2 = _add(rear2, {"head": (0, 0, 3), "jaw": (0, 0, -3), "torso": (0, 0, 2), "wing_back": (0, 0, 2)})
    fire2 = _add(fire, {"pelvis": (-6, 3, -1), "torso": (0, 0, -3), "head": (0, 0, -4), "wing_front_inner": (0, 0, 4),
                        "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -3)})
    recoil2 = _add(fire2, {"pelvis": (6, -2, 1), "torso": (0, 0, 3), "head": (0, 0, 7), "jaw": (0, 0, 6)})
    end2 = {"pelvis": (0, 4, 0), "torso": (0, 0, 1), "head": (0, 0, 0), "jaw": (0, 0, -10),
            "arm_back_upper": (0, 0, 14), "arm_back_forearm": (0, 0, 6), "hand_back": (0, 0, 2), "scythe": (0, 0, 4),
            "wing_front_inner": (0, 0, -4), "wing_back": (0, 0, 4), "tail_tip": (0, 0, -4)}
    for n, p in {"rear2": rear2, "peak2": peak2, "fire2": fire2, "recoil2": recoil2, "end2": end2}.items():
        k[n] = _keep_up(rig, _planted(rig, p, warn), warn)
    out["atk_souleye_2"] = _clip(rig, [(0.0, k["hold1"], "s", {"eyes": 0.7}), (0.20, k["rear2"], "o", {"eyes": 1.0}),
                                       (0.32, k["peak2"], "s", {"eyes": 1.0}), (0.40, k["fire2"], "i", {"eyes": 1.0}),
                                       (0.50, k["recoil2"], "o", {"eyes": 0.9}), (DUR2, k["end2"], "s", {"eyes": 0.6})], DUR2, hit=HIT2)
    return out, k["end2"]


def chain(rig: vp.Rig, warn: list, start: dict) -> dict:
    # 3 -----------------------------------------------------------------------------------------------------------------------------
    raise_ = {"pelvis": (14, 6, 2), "torso": (0, 0, 8), "head": (0, 0, 6), "jaw": (0, 0, -14),
              "arm_back_upper": (0, 0, 62), "arm_back_forearm": (0, 0, 32), "hand_back": (0, 0, 10), "scythe": (0, 0, -18),
              "arm_front_upper": (0, 0, -30), "arm_front_forearm": (0, 0, -20), "hand_front": (0, 0, -10),
              "wing_front_inner": (0, 0, -16), "wing_front_outer": (0, 0, -12), "wing_back": (0, 0, 14),
              "loincloth": (0, 0, -8), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -10)}
    peak = _add(raise_, {"pelvis": (3, 2, 1), "torso": (0, 0, 2), "arm_back_upper": (0, 0, 4), "scythe": (0, 0, -3),
                         "jaw": (0, 0, -4), "wing_front_inner": (0, 0, -3), "wing_back": (0, 0, 3)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "arm_back_upper": (0, 0, 1), "scythe": (0, 0, -1), "jaw": (0, 0, -2)})
    swing = {"pelvis": (-12, 8, -2), "torso": (0, 0, -4), "head": (0, 0, -2), "jaw": (0, 0, -18),
             "arm_back_upper": (0, 0, 44), "arm_back_forearm": (0, 0, 20), "hand_back": (0, 0, 6), "scythe": (0, 0, 0),
             "arm_front_upper": (0, 0, -36), "arm_front_forearm": (0, 0, -22), "hand_front": (0, 0, -12),
             "wing_front_inner": (0, 0, 2), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -2)}
    thrust = {"pelvis": (-26, 12, -3), "torso": (0, 0, -10), "head": (0, 0, -4), "jaw": (0, 0, -22),
              "arm_back_upper": (0, 0, 28), "arm_back_forearm": (0, 0, 10), "hand_back": (0, 0, 4), "scythe": (0, 0, 8),
              "arm_front_upper": (0, 0, -42), "arm_front_forearm": (0, 0, -24), "hand_front": (0, 0, -16),
              "wing_front_inner": (0, 0, 14), "wing_front_outer": (0, 0, 16), "wing_back": (0, 0, -12),
              "loincloth": (0, 0, 10), "tail_base": (0, 0, 10), "tail_tip": (0, 0, 8)}
    taut = _add(thrust, {"pelvis": (8, -3, 1), "torso": (0, 0, 3), "head": (0, 0, 1), "jaw": (0, 0, 8), "arm_back_upper": (0, 0, -3),
                         "wing_front_inner": (0, 0, -5), "wing_front_outer": (0, 0, -5), "wing_back": (0, 0, 4)})
    k = {"raise": _planted(rig, raise_, warn), "peak": _planted(rig, peak, warn), "tremble": _planted(rig, tremble, warn),
         "swing": _stepped(rig, swing, STEP3 * 0.5, 12.0, warn), "thrust": _stepped(rig, thrust, STEP3, 0.0, warn),
         "taut": _stepped(rig, taut, STEP3, 0.0, warn),
         "lean": _stepped(rig, _add(thrust, {"pelvis": (-6, 2, -1), "torso": (0, 0, -3), "arm_back_upper": (0, 0, 4), "head": (0, 0, -2)}), STEP3, 0.0, warn)}
    for p in k.values():
        _keep_up(rig, p, warn)
    out = {}
    # the chain leaves the gem on the thrust (0.52) and reaches the hero 0.1 s later, as he leans on into it (the hit)
    out["atk_souleye_3"] = _clip(rig, [(0.0, start, "s", {"eyes": 0.6}), (0.26, k["raise"], "o", {"eyes": 0.8}),
                                       (0.34, k["peak"], "o", {"eyes": 1.0}), (0.46, k["tremble"], "s", {"eyes": 1.0}),
                                       (0.49, k["swing"], "i", {"eyes": 1.0}), (0.52, k["thrust"], "l", {}),
                                       (0.62, k["lean"], "o", {}), (0.74, k["lean"], "s", {}),
                                       (DUR3, k["taut"], "s", {"eyes": 0.8})], DUR3, hit=HIT3)
    # 4 -----------------------------------------------------------------------------------------------------------------------------
    grip = _add(taut, {"pelvis": (2, 6, 0), "torso": (0, 0, -4), "jaw": (0, 0, -6), "arm_back_upper": (0, 0, 4), "scythe": (0, 0, 4),
                       "arm_front_upper": (0, 0, 18), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 30)})
    gpeak = _add(grip, {"pelvis": (0, 2, 0), "torso": (0, 0, -1), "jaw": (0, 0, -4), "hand_front": (0, 0, 4)})
    gtremble = _add(gpeak, {"pelvis": (1, 1, 0), "arm_back_upper": (0, 0, 1), "jaw": (0, 0, -2)})
    wrench = {"pelvis": (18, 4, 4), "torso": (0, 0, 14), "head": (0, 0, 8), "jaw": (0, 0, -26),
              "arm_back_upper": (0, 0, 66), "arm_back_forearm": (0, 0, 34), "hand_back": (0, 0, 12), "scythe": (0, 0, -14),
              "arm_front_upper": (0, 0, -48), "arm_front_forearm": (0, 0, -28), "hand_front": (0, 0, 20),
              "wing_front_inner": (0, 0, -22), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 18),
              "loincloth": (0, 0, -12), "tail_base": (0, 0, -14), "tail_tip": (0, 0, -16)}
    arch = _add(wrench, {"pelvis": (4, -2, 1), "torso": (0, 0, 3), "head": (0, 0, 4), "jaw": (0, 0, 2), "wing_front_inner": (0, 0, -3),
                         "wing_back": (0, 0, 3)})
    settle = {"pelvis": (6, 3, 1), "torso": (0, 0, 4), "head": (0, 0, 2), "jaw": (0, 0, -6),
              "arm_back_upper": (0, 0, 20), "arm_back_forearm": (0, 0, 10), "hand_back": (0, 0, 4), "scythe": (0, 0, 2),
              "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, -6), "hand_front": (0, 0, 6),
              "wing_front_inner": (0, 0, -5), "wing_back": (0, 0, 5), "tail_tip": (0, 0, -5)}
    k4 = {"grip": _stepped(rig, grip, STEP3, 0.0, warn), "gpeak": _stepped(rig, gpeak, STEP3, 0.0, warn),
          "gtremble": _stepped(rig, gtremble, STEP3, 0.0, warn), "wrench": _stepped(rig, wrench, STEP3 * 0.3, 0.0, warn),
          "arch": _planted(rig, arch, warn), "settle": _planted(rig, settle, warn)}
    for p in k4.values():
        _keep_up(rig, p, warn)
    out["atk_souleye_4"] = _clip(rig, [(0.0, k["taut"], "s", {"eyes": 0.8}), (0.26, k4["grip"], "o", {"eyes": 0.9}),
                                       (0.42, k4["gpeak"], "o", {"eyes": 1.0}), (0.56, k4["gtremble"], "s", {"eyes": 1.0}),
                                       (0.62, k4["wrench"], "i", {"eyes": 1.0}), (0.80, k4["arch"], "o", {"eyes": 1.0}),
                                       (1.15, k4["settle"], "s", {"eyes": 0.5}), (DUR4, {}, "s", {"eyes": 0.0})], DUR4, hit=HIT4)
    # break: the chain whips through nothing ------------------------------------------------------------------------------------------
    lurch = _add(k["thrust"], {"pelvis": (-10, 6, -2), "torso": (0, 0, -6), "head": (0, 0, -6), "jaw": (0, 0, 6),
                               "arm_back_upper": (0, 0, -10), "scythe": (0, 0, 6)})
    drag = {"pelvis": (2, 6, 0), "torso": (0, 0, 2), "head": (0, 0, 4), "jaw": (0, 0, -16),
            "arm_back_upper": (0, 0, 8), "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, 2),
            "arm_front_upper": (0, 0, -8), "wing_front_inner": (0, 0, -6), "wing_back": (0, 0, 6), "tail_tip": (0, 0, -6)}
    kb = {"lurch": _stepped(rig, {n: v for n, v in lurch.items() if not n.startswith("leg_")}, STEP3, 0.0, warn),
          "drag": _stepped(rig, drag, STEP3 * 0.4, 14.0, warn)}
    for p in kb.values():
        _keep_up(rig, p, warn)
    out["atk_souleye_break"] = _clip(rig, [(0.0, k["thrust"], "s", {"eyes": 1.0}), (0.16, kb["lurch"], "o", {"eyes": 0.8}),
                                           (0.50, kb["drag"], "s", {"eyes": 0.5}), (0.70, _planted(rig, drag, warn), "s", {"eyes": 0.3}),
                                           (DUR_BREAK, {}, "s", {"eyes": 0.0})], DUR_BREAK, hit=0.0)
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    out, end2 = beams(rig, warn)
    out.update(chain(rig, warn, end2))
    return out
