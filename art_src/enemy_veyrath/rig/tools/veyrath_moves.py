"""Veyrath's attack clips, authored like veyrath_anims.py (pose keys, feet planted or stepped by veyrath_pose.py IK). Every clip names
"hit": when its blow lands, in seconds; EnemyMoveDirector starts the clip so that moment meets the FSM's impact (data/enemies.json).
A combo is one clip per hit, each starting on the pose the last one ended on, so they chain seamlessly.

The choreography follows the kit's own clips (atlas/veyrath_animations.json: rotations per bone, root_x / pelvis_y in art px), stretched
about 2x so the hero can parry, with more weight: a step in, a dip on the blow, follow-through.

FX params (EnemyRigFx): slash1 / slash2 (the blade's smears, rig.json "smears"), bite (the tip bites the floor: chips, a crack, a shake),
drag (sparks while the tip drags along the floor), eyes.
Rig px: 4 rig px = 1 art px; the ground is y 600; he faces left (the hero's side), the scythe is in the left hand (arm_back).
"""

import veyrath_pose as vp
from veyrath_anims import _add, _planted, SCYTHE_TIP

STEP = 44.0   # the left foot's step toward the hero on the first slash (rig px)


REAR = 0.4   # the right foot follows the step by this share of it, so the rear leg is never stretched past its length


def _stepped(rig: vp.Rig, pose: dict, step: float, lift: float, warn: list) -> dict:
    """Both feet planted, the left (hero-side) one moved `step` px forward and lifted `lift` px; the right one follows REAR of it."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    ax, ay = rig.pivot["leg_back_foot"]
    rig.plant(pose, "back", ankle=(ax - step, ay - lift), foot_rot=-6.0 if lift > 0 else 0.0, warn=warn)
    bx, by = rig.pivot["leg_front_foot"]
    rig.plant(pose, "front", ankle=(bx - step * REAR, by), warn=warn)
    return pose


CUT_ARM, CUT_SCY = 2.0, 18.0      # the first blow: the arm level-ish, the blade swinging down through the hero
RISE_ARM, RISE_SCY = 8.0, 10.0    # the hook rising (scythe: from where it rested on the floor)
HOOK_ARM, HOOK_SCY = 34.0, 24.0   # the second blow
HIT1, HIT2 = 0.64, 0.36           # when each blade crosses the hero's chest (checked on pose sheets)


def _tip_down(rig: vp.Rig, pose: dict, warn: list, y: float = 598.0, span: float = 35.0) -> dict:
    """Turn the scythe (at most `span` deg either way) until the blade's tip touches the floor line y; then nothing of it goes lower."""
    base = pose.get("scythe", (0.0, 0.0, 0.0))
    for k in range(0, int(span * 10)):
        for r in (base[2] + k * 0.1, base[2] - k * 0.1):
            if abs(rig.point(dict(pose, scythe=(base[0], base[1], r)), "scythe", SCYTHE_TIP)[1] - y) < 0.6:
                pose["scythe"] = (base[0], base[1], round(r, 2))
                return _keep_up(rig, pose, warn)
    warn.append("scythe tip cannot reach the floor within %d deg" % span)
    return _keep_up(rig, pose, warn)


def _keep_up(rig: vp.Rig, pose: dict, warn: list = None, y: float = 603.0) -> dict:
    """Turn the scythe at the hand by the least amount that keeps every pixel of it (and its mist) above the floor line y."""
    def low(r: float) -> float:
        q = dict(pose, scythe=(base[0], base[1], r))
        return max(rig.lowest(q, "scythe"), rig.lowest(q, "scythe_fx"))
    base = pose.get("scythe", (0.0, 0.0, 0.0))
    if low(base[2]) <= y:
        return pose
    for k in range(1, 900):
        for r in (base[2] + k * 0.1, base[2] - k * 0.1):
            if low(r) <= y:
                pose["scythe"] = (base[0], base[1], round(r, 2))
                if warn is not None and k > 60:
                    warn.append("scythe turned %.1f deg to stay above the floor" % (r - base[2]))
                return pose
    return pose


def scythe_combo(rig: vp.Rig, warn: list) -> dict:
    """Lưỡi Hái Đôi Hắc Khí. 1: the scythe is drawn up and back over the shoulder (the blade flares violet), then brought down in a
    diagonal cut through the hero as he steps in; it ends low in front, the tip on the floor. 2: the blade is dragged back a little,
    then wrenched up from below in a hooking cut and on over his head; he steps back home."""
    # 1 ---------------------------------------------------------------------------------------------------------------------------
    draw = {"pelvis": (18, 8, 3), "torso": (0, 0, 12), "head": (0, 0, -6), "jaw": (0, 0, -10),
            "arm_back_upper": (0, 0, 66), "arm_back_forearm": (0, 0, 32), "hand_back": (0, 0, 14), "scythe": (0, 0, 40),
            "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -8),
            "wing_front_inner": (0, 0, -18), "wing_front_outer": (0, 0, -15), "wing_back": (0, 0, 17),
            "loincloth": (0, 0, -12), "tail_base": (0, 0, -14), "tail_tip": (0, 0, -12)}
    peak = _add(draw, {"pelvis": (4, 2, 1), "torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, -4), "arm_back_upper": (0, 0, 10),
                       "arm_back_forearm": (0, 0, 4), "scythe": (0, 0, 8), "wing_front_inner": (0, 0, -3), "wing_front_outer": (0, 0, -2),
                       "wing_back": (0, 0, 2), "tail_tip": (0, 0, -4)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "arm_back_upper": (0, 0, 2), "scythe": (0, 0, 2), "jaw": (0, 0, -3)})
    swing = {"pelvis": (-24, 8, -2), "torso": (0, 0, -6), "head": (0, 0, 2), "jaw": (0, 0, -18),
             "arm_back_upper": (0, 0, 30), "arm_back_forearm": (0, 0, 12), "hand_back": (0, 0, 6), "scythe": (0, 0, 18),
             "arm_front_upper": (0, 0, 6), "wing_front_inner": (0, 0, 4), "wing_front_outer": (0, 0, 6), "wing_back": (0, 0, -4),
             "loincloth": (0, 0, 6), "tail_base": (0, 0, 4), "tail_tip": (0, 0, 2)}
    cut = {"pelvis": (-32, 16, -4), "torso": (0, 0, -13), "head": (0, 0, 8), "jaw": (0, 0, -20),
           "arm_back_upper": (0, 0, CUT_ARM), "arm_back_forearm": (0, 0, CUT_ARM * 0.4), "hand_back": (0, 0, -2), "scythe": (0, 0, CUT_SCY),
           "arm_front_upper": (0, 0, 20), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
           "wing_front_inner": (0, 0, 20), "wing_front_outer": (0, 0, 22), "wing_back": (0, 0, -20),
           "loincloth": (0, 0, 18), "tail_base": (0, 0, 16), "tail_tip": (0, 0, 14)}
    follow = _add(cut, {"pelvis": (-8, 9, -1), "torso": (0, 0, -5), "head": (0, 0, 2), "arm_back_upper": (0, 0, -16),
                        "arm_back_forearm": (0, 0, -6), "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -8),
                        "wing_back": (0, 0, 6), "loincloth": (0, 0, -8), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)})
    k_draw = _planted(rig, draw, warn)
    k_peak = _planted(rig, peak, warn)
    k_tremble = _planted(rig, tremble, warn)
    k_swing = _stepped(rig, swing, STEP * 0.6, 14.0, warn)
    k_cut = _stepped(rig, cut, STEP, 0.0, warn)
    k_follow = _tip_down(rig, _stepped(rig, follow, STEP, 0.0, warn), warn)
    hold = _tip_down(rig, _stepped(rig, _add(follow, {"torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, 8), "pelvis": (2, -2, 0)}),
                                   STEP, 0.0, warn), warn)
    for k in (k_draw, k_peak, k_tremble, k_swing, k_cut):
        _keep_up(rig, k, warn)
    out = {}
    out["atk_scythe_1"] = _clip(rig, [(0.0, {}, "s", {"eyes": 0.0}), (0.30, k_draw, "o", {"eyes": 1.0}), (0.44, k_peak, "o", {"eyes": 1.0}),
                                      (0.58, k_tremble, "s", {"eyes": 1.0}), (0.63, k_swing, "i", {"slash1": 1.0}), (0.66, k_cut, "l", {"slash1": 1.0}),
                                      (0.70, k_follow, "o", {"slash1": 0.0, "bite": 1.0, "eyes": 0.9}), (0.80, k_follow, "s", {"bite": 0.0}),
                                      (1.15, hold, "s", {"eyes": 0.6})], 1.15, hit=HIT1)
    # 2 ---------------------------------------------------------------------------------------------------------------------------
    hs = hold["scythe"][2]
    drag = _add({n: v for n, v in hold.items() if not n.startswith("leg_")},
                {"pelvis": (14, 2, 1), "torso": (0, 0, -4), "jaw": (0, 0, -4), "arm_back_upper": (0, 0, -12), "arm_back_forearm": (0, 0, -4),
                 "wing_front_inner": (0, 0, 4), "wing_back": (0, 0, -4)})
    coil = _add(drag, {"pelvis": (2, 4, 0), "torso": (0, 0, -2), "jaw": (0, 0, -8), "arm_back_upper": (0, 0, -2),
                       "wing_front_inner": (0, 0, 3), "wing_front_outer": (0, 0, 3), "wing_back": (0, 0, -3), "tail_tip": (0, 0, 4)})
    rise = {"pelvis": (-34, 8, 0), "torso": (0, 0, -2), "head": (0, 0, 2), "jaw": (0, 0, -16),
            "arm_back_upper": (0, 0, RISE_ARM), "arm_back_forearm": (0, 0, RISE_ARM * 0.5), "hand_back": (0, 0, 6), "scythe": (0, 0, hs + RISE_SCY),
            "arm_front_upper": (0, 0, -6), "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 6),
            "loincloth": (0, 0, -6), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)}
    hook = {"pelvis": (-38, -4, 2), "torso": (0, 0, 6), "head": (0, 0, -4), "jaw": (0, 0, -20),
            "arm_back_upper": (0, 0, HOOK_ARM), "arm_back_forearm": (0, 0, HOOK_ARM * 0.5), "hand_back": (0, 0, 10), "scythe": (0, 0, hs + HOOK_SCY),
            "arm_front_upper": (0, 0, -18), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6),
            "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 16),
            "loincloth": (0, 0, -14), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}
    over = {"pelvis": (-30, -8, 3), "torso": (0, 0, 9), "head": (0, 0, -6), "jaw": (0, 0, -14),
            "arm_back_upper": (0, 0, 72), "arm_back_forearm": (0, 0, 36), "hand_back": (0, 0, 14), "scythe": (0, 0, 56),
            "arm_front_upper": (0, 0, -18), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6),
            "wing_front_inner": (0, 0, -22), "wing_front_outer": (0, 0, -20), "wing_back": (0, 0, 18),
            "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -18)}
    top = _add(over, {"pelvis": (2, 2, 0), "torso": (0, 0, -1), "arm_back_upper": (0, 0, -3), "scythe": (0, 0, -3), "jaw": (0, 0, 6),
                      "wing_front_inner": (0, 0, 3), "wing_back": (0, 0, -3), "tail_tip": (0, 0, 6)})
    settle = {"pelvis": (-8, 3, 0), "torso": (0, 0, 2), "head": (0, 0, 1), "jaw": (0, 0, -4),
              "arm_back_upper": (0, 0, 22), "arm_back_forearm": (0, 0, 10), "hand_back": (0, 0, 4), "scythe": (0, 0, 16),
              "wing_front_inner": (0, 0, -4), "wing_front_outer": (0, 0, -3), "wing_back": (0, 0, 4),
              "loincloth": (0, 0, 4), "tail_base": (0, 0, 3), "tail_tip": (0, 0, 6)}
    k_drag = _tip_down(rig, _stepped(rig, drag, STEP, 0.0, warn), warn)
    k_coil = _tip_down(rig, _stepped(rig, coil, STEP, 0.0, warn), warn)
    k_rise = _stepped(rig, rise, STEP, 0.0, warn)
    k_hook = _stepped(rig, hook, STEP, 0.0, warn)
    k_over = _stepped(rig, over, STEP, 0.0, warn)
    k_top = _stepped(rig, top, STEP, 0.0, warn)
    k_back = _stepped(rig, _add(settle, {"pelvis": (-6, -2, 0)}), STEP * 0.4, 16.0, warn)
    k_settle = _planted(rig, settle, warn)
    for k in (k_rise, k_hook, k_over, k_top, k_back, k_settle):
        _keep_up(rig, k, warn)
    out["atk_scythe_2"] = _clip(rig, [(0.0, hold, "s", {"eyes": 0.6}), (0.18, k_drag, "s", {"eyes": 1.0, "drag": 1.0}),
                                      (0.30, k_coil, "s", {"eyes": 1.0, "drag": 1.0}), (0.36, k_rise, "i", {"slash2": 1.0, "drag": 0.0}),
                                      (0.40, k_hook, "l", {"slash2": 1.0, "eyes": 1.0}), (0.50, k_over, "o", {"slash2": 0.0, "eyes": 0.9}),
                                      (0.64, k_top, "s", {"eyes": 0.8}), (0.90, k_back, "s", {"eyes": 0.4}),
                                      (1.02, k_settle, "s", {"eyes": 0.2}), (1.25, {}, "s", {"eyes": 0.0})], 1.25, hit=HIT2)
    return out


def _clip(rig: vp.Rig, keys: list, dur: float, hit: float) -> dict:
    """keys: [(t, pose, ease, fx)]; fx = {param: value} at that key (params missing from a key hold their last value)."""
    tracks = vp.tracks([(t, p, e) for t, p, e, _ in keys], list(rig.parts))
    params = sorted({k for *_, fx in keys for k in fx})
    fx, last = {}, {}
    for t, _p, e, f in keys:
        for k in params:
            last[k] = f.get(k, last.get(k, 0.0))
            fx.setdefault(k, []).append([round(t, 3), last[k], e])
    return {"duration": dur, "loop": False, "hit": hit, "tracks": tracks, "fx": fx}


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    out.update(scythe_combo(rig, warn))
    return out
