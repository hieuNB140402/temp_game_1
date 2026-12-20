"""Veyrath skill 5, Loạn Trảm Oan Hồn (kit skill_5_loan_tram_oan_hon): five clips, one per hit, chained (each starts on the pose the
last one ended on; the last ends at rest). Authored like veyrath_moves.py (pose dicts {part: (dx, dy, rot)} from rest in parent space;
keys (t, pose, ease, fx); feet planted by IK unless he leaves the floor on purpose). The scythe arm is placed by a two-bone IK here
(_key: the hand at a rig point, the scythe turned so its spike or its blade's tip points at a target), so each blow can be aimed at the
hero's chest or hip (the hero stands at rig x 50 at reach 240; chest y 370, hip y 470).

The kit's clip (1.85 s, hits 0.38 / 0.58 / 0.82 / 1.06 / 1.44): a short twirl of the scythe at his side (telegraph, pink at the gem),
a thrust with the top spike, a hook yanked back, a spinning crescent, a dash and a cut across the hip, then a leap (root_y -26) and a
vertical cleave that splits the floor. Here, about 2x slower, every blow with its own tell (a hold of about 0.1 s, a glint):
  1 atk_frenzy_1  the scythe whirls one full turn at his side (a pink ring), he draws it back level, the spike at the hero (hold,
                  glint on the spike), then lunges in a step: the spike drives straight into the chest.
  2 atk_frenzy_2  the blade is flicked up and out past the hero (hold, violet glint on the blade's tip), comes down into his chest and is
                  yanked back toward Veyrath, who leans back into the pull.
  3 atk_frenzy_3  he twists away, the scythe swung up behind the shoulder (wings flared, hold, pink glint), then spins back into a wide
                  crescent that falls through the hero; the blade ends low in front.
  4 atk_frenzy_4  a dash-crouch to the flank, the blade reaching out low past the hero's hips (hold, glint), then wrenched back in
                  across the hip (outside in) and up.
  5 atk_frenzy_5  a deep crouch, the scythe over the shoulder (glint), a leap; at the top the blade hangs over his head, edge down,
                  like a headsman's (hold, glint), then he drops with a vertical cleave through the hero; the tip splits the floor (cleave: chips, crack, the big
                  shake), he lands in a crouch, rises and steps home.
FX params (EnemyRigFx): eyes; smears fz_twirl (the blade's ring while it whirls), fz_thrust (the spike's streak), fz_hook, fz_spin,
fz_hip, fz_cleave (the blade); bursts fz_bite (cleave at the tip), fz_dash (dust kicked behind the feet), fz_land (dust on landing).
"""
import math

import veyrath_pose as vp
from veyrath_anims import _add, _planted, SCYTHE_TIP
from veyrath_moves import _stepped, _keep_up, _tip_down, _clip

PROBE = None   # a list: every key's (clip, t, pose) is appended to it (tools/probe5.py)

SPIKE = (-136.0, -54.0)   # the top spike in scythe space (kit marker scythe_top_spike)
HIT1, HIT2, HIT3, HIT4, HIT5 = 0.66, 0.34, 0.42, 0.36, 0.80
DUR1, DUR2, DUR3, DUR4, DUR5 = 0.80, 0.50, 0.54, 0.54, 1.70
STEP1, STEP4, STEP5 = 44.0, 46.0, 44.0   # how far the hero-side foot is forward: the lunge, the dash, the landing (rig px)
ARM = ("arm_back_upper", "arm_back_forearm", "hand_back")

META = {
    "smears": [
        {"param": "fz_twirl", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 9, "outer": "ff4d9b", "inner": "5a1f6e"},
        {"param": "fz_thrust", "tip": "scythe_top_spike", "mid": "fz_spike_up", "len": 6, "outer": "ffd6ec", "inner": "ff4d9b"},
        {"param": "fz_thrust", "tip": "scythe_top_spike", "mid": "fz_spike_dn", "len": 6, "outer": "ffd6ec", "inner": "ff4d9b"},
        {"param": "fz_hook", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "c84bff", "inner": "2a1038"},
        {"param": "fz_spin", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 8, "outer": "ff4d9b", "inner": "5a1f6e"},
        {"param": "fz_hip", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 6, "outer": "d440ff", "inner": "2a1038"},
        {"param": "fz_cleave", "tip": "scythe_tip", "mid": "scythe_blade_mid", "len": 7, "outer": "ff245b", "inner": "4a0d2a"},
    ],
    "bursts": {"fz_bite": {"kind": "cleave", "at": "tip"}, "fz_dash": {"kind": "run", "at": "fz_feet"},
               "fz_land": {"kind": "sweep", "at": "fz_feet"}},
    "fx_points": {"fz_feet": ["pelvis", [-20.0, 162.0]], "fz_spike_up": ["scythe", [-128.0, -84.0]], "fz_spike_dn": ["scythe", [-140.0, -24.0]]},
}


def _wrap(a: float) -> float:
    while a > 180: a -= 360
    while a < -180: a += 360
    return a


def _arm(rig: vp.Rig, pose: dict, hand: tuple, elbow: float, warn: list) -> None:
    """Two-bone IK of the scythe arm: the hand's pivot at `hand` (rig px); elbow +1 / -1 picks the side the elbow bends to."""
    up, fo, ha = ARM
    par_a = rig.world(pose, rig.parent[up])[2]
    sx, sy, _ = rig.world(dict(pose, **{up: (0.0, 0.0, 0.0)}), up)
    l1, l2 = math.dist(rig.pivot[up], rig.pivot[fo]), math.dist(rig.pivot[fo], rig.pivot[ha])
    d = math.dist((sx, sy), hand)
    if d > l1 + l2 + 4:
        warn.append("scythe arm short by %.1f px (hand at %d, %d)" % (d - l1 - l2, hand[0], hand[1]))
    d = max(abs(l1 - l2) + 0.5, min(l1 + l2 - 0.5, d))
    base = math.atan2(hand[1] - sy, hand[0] - sx)
    th = base + elbow * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = sx + l1 * math.cos(th), sy + l1 * math.sin(th)
    fa = math.atan2(hand[1] - ey, hand[0] - ex)
    r_th = math.atan2(rig.pivot[fo][1] - rig.pivot[up][1], rig.pivot[fo][0] - rig.pivot[up][0])
    r_fo = math.atan2(rig.pivot[ha][1] - rig.pivot[fo][1], rig.pivot[ha][0] - rig.pivot[fo][0])
    pose[up] = (0.0, 0.0, round(_wrap(math.degrees(th - r_th) - par_a), 2))
    pose[fo] = (0.0, 0.0, round(_wrap(math.degrees(fa - r_fo) - math.degrees(th - r_th)), 2))


def _aim_scythe(rig: vp.Rig, pose: dict, world: float, grip: float = 0.35) -> None:
    """Turn the scythe to world angle `world` (deg from its rest look; any number of whole turns); the fist follows `grip` of it."""
    pa = rig.world(pose, "arm_back_forearm")[2]
    hand_w = max(-40.0, min(40.0, _wrap(world) * grip))
    pose["hand_back"] = (0.0, 0.0, round(hand_w - pa, 2))
    pose["scythe"] = (0.0, 0.0, round(world - hand_w, 2))


def _angle_to(rig: vp.Rig, pose: dict, local: tuple, target: tuple) -> float:
    """The scythe world angle that points the scythe-space point `local` from the hand at `target`."""
    x, y, _ = rig.world(pose, "scythe")
    want = math.degrees(math.atan2(target[1] - y, target[0] - x))
    return _wrap(want - math.degrees(math.atan2(local[1], local[0])))


def _key(rig: vp.Rig, body: dict, hand: tuple, aim, warn: list, legs=("plant",), elbow: float = -1.0) -> dict:
    """A pose: body (every part but the scythe arm), the hand at `hand`, the scythe aimed: ("spike" | "tip", (x, y)) or ("rot", deg);
    legs ("plant",) | ("step", step, lift) | ("air", back, front, toes)."""
    pose = {n: v for n, v in body.items() if not n.startswith("leg_") and n not in ARM and n != "scythe"}
    _arm(rig, pose, hand, elbow, warn)
    if aim[0] == "rot":
        _aim_scythe(rig, pose, aim[1], aim[2] if len(aim) > 2 else 0.35)
    else:
        _aim_scythe(rig, pose, 0.0)
        _aim_scythe(rig, pose, _angle_to(rig, pose, SPIKE if aim[0] == "spike" else SCYTHE_TIP, aim[1]))
    if legs[0] == "plant":
        pose = _planted(rig, pose, warn)
    elif legs[0] == "step":
        pose = _stepped(rig, pose, legs[1], legs[2], warn)
    else:
        pose = _air(rig, pose, legs[1], legs[2], legs[3], warn)
    return pose


def _air(rig: vp.Rig, pose: dict, back=(0.0, 0.0), front=(0.0, 0.0), toes: float = -20.0, warn: list = None) -> dict:
    """Off the floor: each ankle hangs where it would be under the moved pelvis, shifted by back / front (rig px); toes = the feet's
    world angle (negative: toes down)."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    px, py, _ = pose.get("pelvis", (0.0, 0.0, 0.0))
    for side, ft, off in (("back", "leg_back_foot", back), ("front", "leg_front_foot", front)):
        ax, ay = rig.pivot[ft]
        rig.plant(pose, side, ankle=(ax + px + off[0], ay + py + off[1]), foot_rot=toes, warn=warn)
    return pose


def _probe(name: str, keys: list) -> None:
    if PROBE is not None:
        for t, p, _e, _f in keys: PROBE.append((name, t, p))


def _chain(rig: vp.Rig, keys: list, dirs: dict = None) -> list:
    """Unwrap every key's rotations against the key before it (whole turns), so no joint spins the long way between two keys; the
    scythe's sweep takes the turn direction dirs[i] (+1 clockwise, -1 against, on screen) into key i where given, else the short way."""
    dirs = dirs or {}
    out = [keys[0]]
    prev = dict(keys[0][1])
    for i, (t, pose, ease, fx) in enumerate(keys[1:], 1):
        pose = {n: v for n, v in pose.items()}
        for n in set(prev) | set(pose):
            if n == "scythe": continue
            a = pose.get(n, (0.0, 0.0, 0.0))
            b = prev.get(n, (0.0, 0.0, 0.0))
            r = a[2]
            while r - b[2] > 180.0: r -= 360.0
            while r - b[2] < -180.0: r += 360.0
            if r != a[2]: pose[n] = (a[0], a[1], r)
        sc = pose.get("scythe", (0.0, 0.0, 0.0))
        d = rig.world(pose, "scythe")[2] - rig.world(prev, "scythe")[2]
        sign, shift = dirs.get(i, 0), 0.0
        if sign == 0:
            while d + shift > 180.0: shift -= 360.0
            while d + shift <= -180.0: shift += 360.0
        elif sign > 0:
            while d + shift <= 0.0: shift += 360.0
            while d + shift > 360.0: shift -= 360.0
        else:
            while d + shift >= 0.0: shift -= 360.0
            while d + shift < -360.0: shift += 360.0
        pose["scythe"] = (sc[0], sc[1], round(sc[2] + shift, 2))
        out.append((t, pose, ease, fx))
        prev = pose
    return out


def thrust(rig: vp.Rig, warn: list) -> tuple:
    lift = {"pelvis": (2, 4, 0), "torso": (0, 0, 2), "jaw": (0, 0, -8), "arm_front_upper": (0, 0, -6),
            "wing_front_inner": (0, 0, -6), "wing_back": (0, 0, 5)}
    hand0 = (220.0, 404.0)
    spin = [_key(rig, _add(lift, {"pelvis": (0, 1 if i % 2 else 0, 0), "tail_tip": (0, 0, (-6, 4, -4, 2)[i])}), hand0, ("rot", r, 0.0), warn)
            for i, r in enumerate((-95.0, -185.0, -275.0, -345.0))]   # one whole turn against the clock: under, behind, over, in front
    coil = {"pelvis": (16, 6, 3), "torso": (0, 0, 9), "head": (0, 0, -5), "jaw": (0, 0, -12),
            "arm_front_upper": (0, 0, -16), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6),
            "wing_front_inner": (0, 0, -14), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 12),
            "loincloth": (0, 0, -8), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -10)}
    lunge = {"pelvis": (-32, 10, -3), "torso": (0, 0, -11), "head": (0, 0, 6), "jaw": (0, 0, -20),
             "arm_front_upper": (0, 0, 18), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
             "wing_front_inner": (0, 0, 16), "wing_front_outer": (0, 0, 18), "wing_back": (0, 0, 8),
             "loincloth": (0, 0, 14), "tail_base": (0, 0, 12), "tail_tip": (0, 0, 10)}
    drive = _add(lunge, {"pelvis": (-6, 2, -1), "torso": (0, 0, -3)})
    recoil = _add(lunge, {"pelvis": (6, -2, 1), "torso": (0, 0, 3), "jaw": (0, 0, 6), "wing_front_inner": (0, 0, -4), "loincloth": (0, 0, -4)})
    chest = (36.0, 372.0)
    k_coil = _key(rig, coil, (290.0, 394.0), ("spike", chest), warn)
    k_trem = _key(rig, _add(coil, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "jaw": (0, 0, -3)}), (291.0, 395.0), ("spike", chest), warn)
    k_lunge = _key(rig, lunge, (204.0, 382.0), ("spike", chest), warn, ("step", STEP1 * 0.7, 12.0))
    k_drive = _key(rig, drive, (180.0, 378.0), ("spike", (30.0, 370.0)), warn, ("step", STEP1, 0.0))
    k_recoil = _key(rig, recoil, (198.0, 388.0), ("spike", (40.0, 380.0)), warn, ("step", STEP1, 0.0))
    keys = [(0.0, {}, "s", {"eyes": 0.0, "fz_twirl": 0.0, "fz_thrust": 0.0}),
            (0.08, _key(rig, lift, hand0, ("rot", -10.0, 0.0), warn), "s", {"eyes": 0.6, "fz_twirl": 1.0})]
    for i, p in enumerate(spin):
        keys.append((0.14 + 0.06 * i, p, "l", {}))
    keys += [(0.46, k_coil, "o", {"fz_twirl": 0.0, "eyes": 1.0}),
             (0.58, k_trem, "s", {"eyes": 1.0}),
             (0.63, k_lunge, "i", {"fz_thrust": 1.0}),
             (HIT1, k_drive, "o", {"fz_thrust": 1.0}),
             (0.70, k_drive, "s", {"fz_thrust": 0.0}),
             (DUR1, k_recoil, "s", {"eyes": 0.8})]
    for k in keys[1:]:
        _keep_up(rig, k[1], warn)
    keys = _chain(rig, keys, {2: -1, 3: -1, 4: -1, 5: -1})   # the twirl: one whole turn against the clock
    _probe("atk_frenzy_1", keys)
    return {"atk_frenzy_1": _clip(rig, keys, DUR1, hit=HIT1)}, keys[-1][1]


def hook(rig: vp.Rig, warn: list, start: dict) -> tuple:
    flick = {"pelvis": (-34, 6, -2), "torso": (0, 0, -10), "head": (0, 0, 4), "jaw": (0, 0, -14),
             "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6),
             "wing_front_inner": (0, 0, -12), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 10),
             "loincloth": (0, 0, 8), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)}
    catch = _add(flick, {"pelvis": (2, 2, 1), "torso": (0, 0, 3), "jaw": (0, 0, -6)})
    yank = {"pelvis": (-12, 6, 3), "torso": (0, 0, 8), "head": (0, 0, -6), "jaw": (0, 0, -22),
            "arm_front_upper": (0, 0, -20), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -8),
            "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, -18), "wing_back": (0, 0, 16),
            "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -14)}
    settle = _add(yank, {"pelvis": (2, 1, 0), "torso": (0, 0, -2), "jaw": (0, 0, 8)})
    k_flick = _key(rig, flick, (168.0, 350.0), ("tip", (20.0, 328.0)), warn, ("step", STEP1, 0.0))
    k_trem = _key(rig, _add(flick, {"pelvis": (-1, 1, 0), "jaw": (0, 0, -3)}), (167.0, 348.0), ("tip", (18.0, 324.0)), warn, ("step", STEP1, 0.0))
    k_catch = _key(rig, catch, (188.0, 384.0), ("tip", (50.0, 404.0)), warn, ("step", STEP1, 0.0))
    k_yank = _key(rig, yank, (250.0, 418.0), ("tip", (150.0, 530.0)), warn, ("step", STEP1, 0.0))
    k_settle = _key(rig, settle, (252.0, 422.0), ("tip", (156.0, 540.0)), warn, ("step", STEP1, 0.0))
    keys = [(0.0, start, "s", {"eyes": 0.8, "fz_hook": 0.0}),
            (0.16, k_flick, "o", {"eyes": 1.0}),
            (0.27, k_trem, "s", {}),
            (HIT2, k_catch, "i", {"fz_hook": 1.0}),
            (0.40, k_yank, "o", {"fz_hook": 1.0}),
            (0.44, k_settle, "s", {"fz_hook": 0.0}),
            (DUR2, k_settle, "s", {"eyes": 0.8})]
    for k in keys[1:]:
        _keep_up(rig, k[1], warn)
    keys = _chain(rig, keys)
    _probe("atk_frenzy_2", keys)
    return {"atk_frenzy_2": _clip(rig, keys, DUR2, hit=HIT2)}, keys[-1][1]


def crescent(rig: vp.Rig, warn: list, start: dict) -> tuple:
    wind = {"pelvis": (14, 6, 3), "torso": (0, 0, 16), "head": (0, 0, -8), "jaw": (0, 0, -12),
            "arm_front_upper": (0, 0, -24), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -10),
            "wing_front_inner": (0, 0, -28), "wing_front_outer": (0, 0, -22), "wing_back": (0, 0, 24),
            "loincloth": (0, 0, -14), "tail_base": (0, 0, -16), "tail_tip": (0, 0, -16)}
    over = {"pelvis": (-10, 2, 0), "torso": (0, 0, 4), "head": (0, 0, -4), "jaw": (0, 0, -16),
            "arm_front_upper": (0, 0, -10), "wing_front_inner": (0, 0, -16), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 12),
            "loincloth": (0, 0, -4), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -6)}
    cut = {"pelvis": (-28, 14, -4), "torso": (0, 0, -14), "head": (0, 0, 8), "jaw": (0, 0, -20),
           "arm_front_upper": (0, 0, 22), "arm_front_forearm": (0, 0, 10), "hand_front": (0, 0, 8),
           "wing_front_inner": (0, 0, 24), "wing_front_outer": (0, 0, 26), "wing_back": (0, 0, 6),
           "loincloth": (0, 0, 18), "tail_base": (0, 0, 16), "tail_tip": (0, 0, 16)}
    follow = _add(cut, {"pelvis": (-4, 8, -1), "torso": (0, 0, -4), "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -8),
                        "wing_back": (0, 0, 6), "loincloth": (0, 0, -8), "tail_base": (0, 0, -6), "tail_tip": (0, 0, -8)})
    k_wind = _key(rig, wind, (326.0, 404.0), ("tip", (480.0, 424.0)), warn, ("step", STEP1 * 0.6, 0.0))
    k_trem = _key(rig, _add(wind, {"pelvis": (1, 1, 0), "torso": (0, 0, 1), "jaw": (0, 0, -3)}), (328.0, 404.0), ("tip", (482.0, 420.0)), warn,
                  ("step", STEP1 * 0.6, 0.0))
    k_over = _key(rig, over, (250.0, 296.0), ("tip", (236.0, 120.0)), warn, ("step", STEP1, 10.0))
    k_cut = _key(rig, cut, (202.0, 420.0), ("tip", (50.0, 396.0)), warn, ("step", STEP1, 0.0))
    k_follow = _tip_down(rig, _key(rig, follow, (214.0, 482.0), ("tip", (100.0, 598.0)), warn, ("step", STEP1, 0.0)), warn)
    keys = [(0.0, start, "s", {"eyes": 0.8, "fz_spin": 0.0}),
            (0.20, k_wind, "o", {"eyes": 1.0}),
            (0.33, k_trem, "s", {}),
            (0.385, k_over, "i", {"fz_spin": 1.0}),
            (HIT3, k_cut, "l", {"fz_spin": 1.0}),
            (0.47, k_follow, "o", {"fz_spin": 0.0, "eyes": 0.9}),
            (DUR3, k_follow, "s", {})]
    for k in keys[1:5]:
        _keep_up(rig, k[1], warn)
    keys = _chain(rig, keys, {1: -1, 3: -1, 4: -1, 5: -1})   # back under, then one sweep against the clock: up behind, over, down in front
    _probe("atk_frenzy_3", keys)
    return {"atk_frenzy_3": _clip(rig, keys, DUR3, hit=HIT3)}, keys[-1][1]


def hip(rig: vp.Rig, warn: list, start: dict) -> tuple:
    reach = {"pelvis": (-36, 26, -4), "torso": (0, 0, -18), "head": (0, 0, 10), "jaw": (0, 0, -14),
             "arm_front_upper": (0, 0, 24), "arm_front_forearm": (0, 0, 14), "hand_front": (0, 0, 10),
             "wing_front_inner": (0, 0, 14), "wing_front_outer": (0, 0, 16), "wing_back": (0, 0, 10),
             "loincloth": (0, 0, 14), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 12)}
    wrench = {"pelvis": (-30, 24, -1), "torso": (0, 0, -10), "head": (0, 0, 4), "jaw": (0, 0, -22),
              "arm_front_upper": (0, 0, -16), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6),
              "wing_front_inner": (0, 0, -18), "wing_front_outer": (0, 0, -16), "wing_back": (0, 0, 14),
              "loincloth": (0, 0, -12), "tail_base": (0, 0, -12), "tail_tip": (0, 0, -16)}
    up = _add(wrench, {"pelvis": (6, -6, 1), "torso": (0, 0, 6), "jaw": (0, 0, 8), "wing_front_inner": (0, 0, 4)})
    k_reach = _key(rig, reach, (176.0, 470.0), ("tip", (0.0, 470.0)), warn, ("step", STEP4, 0.0))
    k_trem = _key(rig, _add(reach, {"pelvis": (-1, 1, 0), "jaw": (0, 0, -3)}), (175.0, 471.0), ("tip", (-2.0, 472.0)), warn, ("step", STEP4, 0.0))
    k_wrench = _key(rig, wrench, (204.0, 470.0), ("tip", (50.0, 474.0)), warn, ("step", STEP4, 0.0))
    k_through = _key(rig, _add(wrench, {"pelvis": (4, -2, 1), "torso": (0, 0, 4)}), (246.0, 452.0), ("tip", (110.0, 420.0)), warn, ("step", STEP4, 0.0))
    k_up = _key(rig, up, (258.0, 390.0), ("tip", (150.0, 300.0)), warn, ("step", STEP4, 0.0))
    keys = [(0.0, start, "s", {"eyes": 0.8, "fz_hip": 0.0, "fz_dash": 0.0}),
            (0.16, k_reach, "o", {"eyes": 1.0, "fz_dash": 1.0}),
            (0.27, k_trem, "s", {"fz_dash": 0.0}),
            (HIT4, k_wrench, "i", {"fz_hip": 1.0}),
            (0.40, k_through, "l", {"fz_hip": 1.0}),
            (0.46, k_up, "o", {"fz_hip": 0.0}),
            (DUR4, k_up, "s", {"eyes": 0.8})]
    for k in keys[1:]:
        _keep_up(rig, k[1], warn)
    keys = _chain(rig, keys)
    _probe("atk_frenzy_4", keys)
    return {"atk_frenzy_4": _clip(rig, keys, DUR4, hit=HIT4)}, keys[-1][1]


def cleave(rig: vp.Rig, warn: list, start: dict) -> dict:
    crouch = {"pelvis": (-30, 40, 0), "torso": (0, 0, -8), "head": (0, 0, 4), "jaw": (0, 0, -12),
              "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, -6),
              "wing_front_inner": (0, 0, -36), "wing_front_outer": (0, 0, -26), "wing_back": (0, 0, 28),
              "loincloth": (0, 0, 4), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 4)}
    spring = {"pelvis": (-34, -60, -2), "torso": (0, 0, 4), "head": (0, 0, -2), "jaw": (0, 0, -14),
              "wing_front_inner": (0, 0, 26), "wing_front_outer": (0, 0, 28), "wing_back": (0, 0, -24),
              "loincloth": (0, 0, 12), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 16)}
    apex = {"pelvis": (-38, -118, 3), "torso": (0, 0, 12), "head": (0, 0, -8), "jaw": (0, 0, -16),
            "arm_front_upper": (0, 0, -22), "arm_front_forearm": (0, 0, -10), "hand_front": (0, 0, -8),
            "wing_front_inner": (0, 0, -40), "wing_front_outer": (0, 0, -28), "wing_back": (0, 0, 32),
            "loincloth": (0, 0, 12), "tail_base": (0, 0, -10), "tail_tip": (0, 0, -14)}
    plunge = {"pelvis": (-44, -60, -6), "torso": (0, 0, -14), "head": (0, 0, 6), "jaw": (0, 0, -22),
              "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6),
              "wing_front_inner": (0, 0, -14), "wing_front_outer": (0, 0, -6), "wing_back": (0, 0, 12),
              "loincloth": (0, 0, -14), "tail_base": (0, 0, -14), "tail_tip": (0, 0, -18)}
    cross = {"pelvis": (-46, -14, -6), "torso": (0, 0, -18), "head": (0, 0, 8), "jaw": (0, 0, -24),
             "arm_front_upper": (0, 0, 18), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 6),
             "wing_front_inner": (0, 0, 10), "wing_front_outer": (0, 0, 14), "wing_back": (0, 0, 20),
             "loincloth": (0, 0, 8), "tail_base": (0, 0, 6), "tail_tip": (0, 0, 4)}
    land = {"pelvis": (-50, 28, -4), "torso": (0, 0, -18), "head": (0, 0, 10), "jaw": (0, 0, -20),
            "arm_front_upper": (0, 0, 22), "arm_front_forearm": (0, 0, 12), "hand_front": (0, 0, 8),
            "wing_front_inner": (0, 0, 26), "wing_front_outer": (0, 0, 28), "wing_back": (0, 0, 20),
            "loincloth": (0, 0, 16), "tail_base": (0, 0, 14), "tail_tip": (0, 0, 12)}
    hold = _add(land, {"pelvis": (2, 2, 0), "torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, 8)})
    rise = {"pelvis": (-12, 6, -1), "torso": (0, 0, -3), "head": (0, 0, 2), "jaw": (0, 0, -6),
            "wing_front_inner": (0, 0, -6), "wing_front_outer": (0, 0, -4), "wing_back": (0, 0, 6),
            "loincloth": (0, 0, 4), "tail_base": (0, 0, 3), "tail_tip": (0, 0, 6)}
    k_crouch = _key(rig, crouch, (292.0, 336.0), ("tip", (420.0, 250.0)), warn, ("step", STEP4, 0.0))
    k_glint = _key(rig, _add(crouch, {"pelvis": (0, 2, 0), "jaw": (0, 0, -4)}), (294.0, 334.0), ("tip", (434.0, 246.0)), warn, ("step", STEP4, 0.0))
    k_spring = _key(rig, spring, (272.0, 262.0), ("tip", (400.0, 150.0)), warn, ("air", (-12.0, -10.0), (-6.0, -8.0), -30.0))
    k_apex = _key(rig, apex, (274.0, 156.0), ("tip", (180.0, 0.0)), warn, ("air", (-6.0, -40.0), (18.0, -28.0), -24.0))
    k_trem = _key(rig, _add(apex, {"pelvis": (1, -2, 0), "torso": (0, 0, 1), "jaw": (0, 0, -3)}), (276.0, 154.0), ("tip", (182.0, -4.0)), warn,
                  ("air", (-6.0, -40.0), (18.0, -28.0), -24.0))
    k_plunge = _key(rig, plunge, (212.0, 248.0), ("tip", (60.0, 200.0)), warn, ("air", (-16.0, -30.0), (24.0, -36.0), -12.0))
    k_cross = _key(rig, cross, (198.0, 384.0), ("tip", (48.0, 404.0)), warn, ("air", (-8.0, -10.0), (14.0, -16.0), -6.0))
    k_land = _tip_down(rig, _key(rig, land, (208.0, 470.0), ("tip", (90.0, 598.0)), warn, ("step", STEP5, 0.0)), warn)
    k_hold = _tip_down(rig, _key(rig, hold, (210.0, 468.0), ("tip", (92.0, 598.0)), warn, ("step", STEP5, 0.0)), warn)
    k_rise = _key(rig, rise, (220.0, 418.0), ("rot", 6.0), warn, ("step", STEP5 * 0.3, 14.0))
    for k in (k_crouch, k_glint, k_spring, k_apex, k_trem, k_plunge, k_cross, k_rise):
        _keep_up(rig, k, warn)
    keys = [(0.0, start, "s", {"eyes": 0.8, "fz_cleave": 0.0, "fz_bite": 0.0, "fz_land": 0.0}),
            (0.22, k_crouch, "o", {"eyes": 1.0}),
            (0.32, k_glint, "s", {}),
            (0.40, k_spring, "o", {"fz_land": 1.0}),
            (0.52, k_apex, "o", {"fz_land": 0.0}),
            (0.66, k_trem, "s", {"eyes": 1.0}),
            (0.75, k_plunge, "i", {"fz_cleave": 1.0}),
            (HIT5, k_cross, "l", {"fz_cleave": 1.0}),
            (0.84, k_land, "l", {"fz_cleave": 0.0, "fz_bite": 1.0, "fz_land": 1.0, "eyes": 1.0}),
            (0.96, k_hold, "s", {"fz_bite": 0.0, "fz_land": 0.0}),
            (1.34, k_rise, "s", {"eyes": 0.5}),
            (DUR5, {}, "s", {"eyes": 0.0})]
    keys = _chain(rig, keys, {1: 1, 6: -1, 7: -1, 8: -1})   # up over the top to the shoulder; the cleave comes over and down in front
    _probe("atk_frenzy_5", keys)
    return {"atk_frenzy_5": _clip(rig, keys, DUR5, hit=HIT5)}


def build(rig: vp.Rig, warn: list) -> dict:
    out = {}
    clips, end = thrust(rig, warn)
    out.update(clips)
    clips, end = hook(rig, warn, end)
    out.update(clips)
    clips, end = crescent(rig, warn, end)
    out.update(clips)
    clips, end = hip(rig, warn, end)
    out.update(clips)
    out.update(cleave(rig, warn, end))
    return out
