"""Vaelor skill 3, Sóng Hư Không (Abyssal Wave, slug "rift"): two clips, one per hit, in the language of veyrath_moves.py.

1 (atk_rift_1): he swings the greatsword up in front of him and over his head, holds it there (the blade gathers a hot glow, a glint),
  then slams it down into the floor ahead of him (cleave burst, heavy shake); the blade stays bitten into the floor while the red
  fissure runs from it to the hero and the small spike column bursts under him (the hit, data/enemies.json + VaelorRiftHud).
2 (atk_rift_2): still leaning on the planted blade he heaves it up a little and drives it in again (a second jolt: the fissure runs
  again), the large spike column bursts under the hero (the hit); then he wrenches the blade out of the floor and settles to rest.

FX params (EnemyRigFx, rig.json via META): rift_smear (the blade's smear on the slam), rift_slam (cleave at the tip), rift_drive (slam
burst at the tip: the second jolt), rift_scrape (sparks while the tip comes out of the floor), rift_glow (a hot rim on the blade while
it gathers power), eyes.
Rig px: 4 rig px = 1 art px; the ground is y 600; he faces left; the sword is in the hero-side hand (arm_back_*).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import vaelor_pose as vp  # noqa: E402
from vaelor_anims import _add, _planted  # noqa: E402
from vaelor_moves import SWORD_TIP, _clip, _keep_up, _stepped  # noqa: E402

REST_BLADE = math.degrees(math.atan2(SWORD_TIP[1], SWORD_TIP[0]))   # the blade's world angle at rest (down-left, about 143 deg)
HIT1 = 1.59     # atk_rift_1: the small spike bursts under the hero (the slam itself is at SLAM)
SLAM = 0.75     # atk_rift_1: the blade bites the floor
HIT2 = 1.09     # atk_rift_2: the large spike bursts (the second drive is at DRIVE)
DRIVE = 0.32
STEP_IN = 34.0  # the hero-side foot's step on the slam (rig px); he stays at range, the blade and the fissure carry the blow
SLAM_ANGLE = 140.0                          # the blade's world angle while bitten into the floor (down-left, steep enough to fit the canvas)
PLANT = (62.0, 598.0)                       # where its tip bites the floor (rig px; the canvas starts at x 0)
FLOOR = 600.0                               # the blade's lowest pixel rests here while planted (the soles end at 604)
BLADE = math.hypot(SWORD_TIP[0], SWORD_TIP[1])   # grip to tip, rig px
# the chop between the hold and the slam, by world angles (upper arm, forearm, blade): the elbow sweeps down through the front, the
# blade leads the hand, and the forearm bends up (never back) so the blade's tip stays inside the canvas on its left
CHOP = [(200.0, 258.0, 245.0), (175.0, 262.0, 190.0), (135.0, 265.0, 150.0), (70.0, 215.0, 145.0)]

META = {
    "smears": [{"param": "rift_smear", "tip": "sword_tip", "mid": "sword_mid", "len": 6, "outer": "ffd27a", "inner": "7a1410"}],
    "bursts": {"rift_slam": {"kind": "cleave", "at": "tip"}, "rift_drive": {"kind": "slam", "at": "tip"},
               "rift_scrape": {"kind": "scrape", "at": "tip"}},
    "rims": [{"param": "rift_glow", "parts": ["sword"], "inner": "ffb347", "outer": "7a1410", "lift": 0.35}],
}


def _arm(rig: vp.Rig, pose: dict, grip: tuple, blade: float, warn: list = None) -> dict:
    """Two-bone IK for the sword arm: the grip (the sword joint) at `grip` (rig px), the blade at world angle `blade` (deg, y down).
    The elbow always bends the natural way (the forearm turned clockwise from the upper arm, as he faces left), never backwards.
    The pose's other parts (torso, pelvis) must be set first. Returns the pose."""
    up, fo, sw = "arm_back_upper", "arm_back_forearm", "sword"
    par_a = rig.world(pose, rig.parent[up])[2]
    sx, sy, _ = rig.world(dict(pose, **{up: (0.0, 0.0, 0.0)}), up)
    l1 = math.dist(rig.pivot[up], rig.pivot[fo])
    l2 = math.dist(rig.pivot[fo], rig.pivot[sw])
    gx, gy = grip
    d = min(max(math.dist((sx, sy), (gx, gy)), abs(l1 - l2) + 0.5), l1 + l2 - 0.5)
    base = math.atan2(gy - sy, gx - sx)
    k = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    th = base - k
    ex, ey = sx + l1 * math.cos(th), sy + l1 * math.sin(th)
    fa = math.atan2(gy - ey, gx - ex)
    rest_up = math.atan2(rig.pivot[fo][1] - rig.pivot[up][1], rig.pivot[fo][0] - rig.pivot[up][0])
    rest_fo = math.atan2(rig.pivot[sw][1] - rig.pivot[fo][1], rig.pivot[sw][0] - rig.pivot[fo][0])
    ur = vp._wrap(math.degrees(th - rest_up) - par_a)
    fr = vp._wrap(math.degrees(fa - rest_fo) - math.degrees(th - rest_up))
    pose[up] = (0.0, 0.0, round(ur, 2))
    pose[fo] = (0.0, 0.0, round(fr, 2))
    pose[sw] = (0.0, 0.0, round(vp._wrap(blade - REST_BLADE - (par_a + ur + fr)), 2))
    got = rig.world(pose, sw)[:2]
    if warn is not None and math.dist(got, grip) > 3.0:
        warn.append("rift: grip (%d, %d) out of reach, at (%d, %d)" % (grip[0], grip[1], got[0], got[1]))
    return pose


def _fk(rig: vp.Rig, pose: dict, upper: float, fore: float, blade: float) -> dict:
    """The sword arm set by world angles (deg, y down): the upper arm, the forearm and the blade. For the chop, where the elbow must
    sweep down through the front (IK keys alone would let it swing the short way, up over his back). Returns the pose."""
    up, fo, sw = "arm_back_upper", "arm_back_forearm", "sword"
    par_a = rig.world(pose, rig.parent[up])[2]
    rest_up = math.degrees(math.atan2(rig.pivot[fo][1] - rig.pivot[up][1], rig.pivot[fo][0] - rig.pivot[up][0]))
    rest_fo = math.degrees(math.atan2(rig.pivot[sw][1] - rig.pivot[fo][1], rig.pivot[sw][0] - rig.pivot[fo][0]))
    ur = vp._wrap(upper - rest_up - par_a)
    fr = vp._wrap((fore - rest_fo) - (upper - rest_up))
    pose[up] = (0.0, 0.0, round(ur, 2))
    pose[fo] = (0.0, 0.0, round(fr, 2))
    pose[sw] = (0.0, 0.0, round(vp._wrap(blade - REST_BLADE - (par_a + ur + fr)), 2))
    return pose


def _mix(a: dict, b: dict, u: float) -> dict:
    """The pose u of the way from a to b (parts missing from one are at rest there)."""
    return {n: tuple(a.get(n, (0.0, 0.0, 0.0))[i] + (b.get(n, (0.0, 0.0, 0.0))[i] - a.get(n, (0.0, 0.0, 0.0))[i]) * u for i in range(3))
            for n in set(a) | set(b)}


def _unwrap(keys: list, back: bool = False) -> None:
    """Every part's rotation keys made continuous (no 360 jumps between successive keys; a key without the part is its rest, 0), so the
    arm and the blade sweep the short way between the poses. Keys sharing a pose dict are only changed once. back: from the last key
    (a clip that ends at rest) to the first."""
    names = sorted({n for _t, pose, _e, _f in keys for n in pose})
    seen = set()
    for n in names:
        prev = None
        for _t, pose, _e, _f in (reversed(keys) if back else keys):
            dx, dy, r = pose.get(n, (0.0, 0.0, 0.0))
            if prev is not None and (id(pose), n) not in seen:
                while r - prev > 180: r -= 360
                while r - prev < -180: r += 360
            if n in pose and (id(pose), n) not in seen:
                pose[n] = (dx, dy, r)
                seen.add((id(pose), n))
            prev = pose.get(n, (0.0, 0.0, 0.0))[2]


def _lever(rig: vp.Rig, body: dict, angle: float, step: float, warn: list, floor: float = FLOOR) -> dict:
    """The blade bitten into the floor at PLANT, at world angle `angle`: the grip sits on the circle round the planted tip (a lever),
    the arm reaches it by IK, the feet are stepped `step` (both planted). The grip is then lifted until the blade's lowest pixel rests
    on the floor line (FLOOR), so the blade never goes under it and its edge, not its tip point, bites the floor."""
    a = math.radians(angle)
    lift = 0.0
    for _ in range(3):
        grip = (PLANT[0] - BLADE * math.cos(a), PLANT[1] - lift - BLADE * math.sin(a))
        pose = _arm(rig, _stepped(rig, body, step, 0.0, warn), grip, angle)
        lift += rig.lowest(pose, "sword") - floor
    return _keep_up(rig, _arm(rig, pose, grip, angle, warn), warn)


def rift(rig: vp.Rig, warn: list) -> dict:
    # 1 ---------------------------------------------------------------------------------------------------------------------------
    body_gather = {"pelvis": (4, 6, 0), "torso": (0, 0, 3), "head": (0, 0, -2), "cape": (0, 0, 2), "loincloth": (0, 0, 1),
                   "arm_front_upper": (0, 0, 4), "arm_front_forearm": (0, 0, 4)}
    body_lift = {"pelvis": (6, -2, 0), "torso": (0, 0, 5), "head": (0, 0, -3), "cape": (0, 0, -3), "loincloth": (0, 0, -2),
                 "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, 6), "hand_front": (0, 0, 6)}
    body_raised = {"pelvis": (8, -4, 0), "torso": (0, 0, 7), "head": (0, 0, -6), "cape": (0, 0, -5), "loincloth": (0, 0, -3),
                   "arm_front_upper": (0, 0, 12), "arm_front_forearm": (0, 0, 8), "hand_front": (0, 0, 10)}
    body_peak = _add(body_raised, {"pelvis": (3, -2, 0), "torso": (0, 0, 2), "head": (0, 0, -2), "cape": (0, 0, -2)})
    # the chop: the blade leads the arm over his head and down in front (keys solved so nothing leaves the 640 canvas on its left)
    body_swing_a = {"pelvis": (6, -3, 0), "torso": (0, 0, 5), "head": (0, 0, -3), "cape": (0, 0, -2),
                    "arm_front_upper": (0, 0, 6), "arm_front_forearm": (0, 0, 4)}
    body_swing_b = {"pelvis": (4, 0, 0), "torso": (0, 0, 3), "head": (0, 0, -1), "cape": (0, 0, 2), "loincloth": (0, 0, 1),
                    "arm_front_upper": (0, 0, -6), "arm_front_forearm": (0, 0, -3), "hand_front": (0, 0, -3)}
    body_swing_c = {"pelvis": (-6, 8, 0), "torso": (0, 0, -4), "head": (0, 0, 3), "cape": (0, 0, 6), "loincloth": (0, 0, 3),
                    "arm_front_upper": (0, 0, -14), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6)}
    body_slam = {"pelvis": (-20, 22, 0), "torso": (0, 0, -12), "head": (0, 0, 8), "cape": (0, 0, 12), "loincloth": (0, 0, 8),
                 "arm_front_upper": (0, 0, -22), "arm_front_forearm": (0, 0, -12), "hand_front": (0, 0, -10)}
    body_follow = _add(body_slam, {"pelvis": (-2, 8, 0), "torso": (0, 0, -3), "head": (0, 0, 2), "cape": (0, 0, 4)})
    body_press = _add(body_slam, {"pelvis": (0, 4, 0), "torso": (0, 0, -1), "head": (0, 0, -2), "cape": (0, 0, -2)})
    k_gather = _keep_up(rig, _arm(rig, _planted(rig, body_gather, warn), (248, 432), REST_BLADE - 3, warn), warn)
    k_sweep = _arm(rig, _planted(rig, _add(body_gather, body_lift), warn), (250, 400), 180.0, warn)
    k_lift = _arm(rig, _planted(rig, body_lift, warn), (220, 300), 222.0, warn)
    k_raised = _arm(rig, _planted(rig, body_raised, warn), (246, 248), 262.0, warn)
    k_peak = _arm(rig, _planted(rig, body_peak, warn), (262, 240), 296.0, warn)
    k_tremble = _arm(rig, _planted(rig, _add(body_peak, {"pelvis": (1, 1, 0)}), warn), (263, 241), 297.5, warn)
    k_swing_a = _fk(rig, _planted(rig, body_swing_a, warn), *CHOP[0])
    k_swing_b = _fk(rig, _planted(rig, body_swing_b, warn), *CHOP[1])
    k_swing_c = _fk(rig, _stepped(rig, body_swing_c, STEP_IN * 0.6, 8.0, warn), *CHOP[2])
    k_swing_d = _fk(rig, _stepped(rig, _mix(body_swing_c, body_slam, 0.6), STEP_IN * 0.8, 4.0, warn), *CHOP[3])
    k_slam = _lever(rig, body_slam, SLAM_ANGLE, STEP_IN, warn)
    k_follow = _lever(rig, body_follow, SLAM_ANGLE + 3.0, STEP_IN, warn)
    k_press = _lever(rig, body_press, SLAM_ANGLE + 1.0, STEP_IN, warn)
    keys1 = [(0.0, {}, "s", {"eyes": 0.35, "rift_glow": 0.0}),
             (0.14, k_gather, "s", {"eyes": 0.5}),
             (0.21, k_sweep, "l", {"eyes": 0.6}),
             (0.28, k_lift, "i", {"eyes": 0.7, "rift_glow": 0.3}),
             (0.42, k_raised, "o", {"eyes": 0.9, "rift_glow": 0.7}),
             (0.52, k_peak, "o", {"eyes": 1.0, "rift_glow": 1.0}),
             (0.63, k_tremble, "s", {"eyes": 1.0, "rift_glow": 1.0, "rift_smear": 1.0}),
             (0.675, k_swing_a, "i", {"rift_smear": 1.0}),
             (0.70, k_swing_b, "l", {"rift_smear": 1.0}),
             (0.718, k_swing_c, "l", {"rift_smear": 1.0}),
             (0.735, k_swing_d, "l", {"rift_smear": 1.0}),
             (SLAM, k_slam, "l", {"rift_smear": 1.0}),
             (0.79, k_follow, "o", {"rift_smear": 0.0, "rift_slam": 1.0, "rift_glow": 0.8}),
             (0.90, k_follow, "s", {"rift_slam": 0.0, "rift_glow": 0.5}),
             (1.20, k_press, "s", {"eyes": 0.9, "rift_glow": 0.3}),
             (1.75, k_press, "s", {"eyes": 0.8, "rift_glow": 0.3})]
    _unwrap(keys1)
    out = {"atk_rift_1": _clip(rig, keys1, 1.75, hit=HIT1)}
    # 2 ---------------------------------------------------------------------------------------------------------------------------
    body_heave = _add(body_press, {"pelvis": (8, -16, 0), "torso": (0, 0, 7), "head": (0, 0, -5), "cape": (0, 0, -6),
                                   "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, 6)})
    body_drive = _add(body_press, {"pelvis": (-5, 10, 0), "torso": (0, 0, -7), "head": (0, 0, 4), "cape": (0, 0, 7)})
    body_out = {"pelvis": (-10, 6, 0), "torso": (0, 0, -6), "head": (0, 0, 2), "cape": (0, 0, 4), "loincloth": (0, 0, 2)}
    body_back = {"pelvis": (-2, 2, 0), "torso": (0, 0, -1), "head": (0, 0, 1)}
    k_heave = _lever(rig, body_heave, SLAM_ANGLE - 8.0, STEP_IN, warn, FLOOR - 3.0)   # the jolt between it and the drive dips
    k_drive = _lever(rig, body_drive, SLAM_ANGLE + 2.0, STEP_IN, warn, FLOOR - 3.0)
    k_hold = _lever(rig, _add(body_drive, {"pelvis": (0, 2, 0)}), SLAM_ANGLE + 1.5, STEP_IN, warn)
    g_hold = rig.world(k_hold, "sword")[:2]
    k_wrench = _keep_up(rig, _arm(rig, _stepped(rig, _add(body_drive, {"pelvis": (6, -8, 0), "torso": (0, 0, 4)}), STEP_IN, 0.0, warn),
                                  (g_hold[0] + 6, g_hold[1] - 24), SLAM_ANGLE + 2.0, warn), warn)
    k_out = _keep_up(rig, _arm(rig, _stepped(rig, body_out, STEP_IN * 0.5, 12.0, warn), (228, 382), 150.0, warn), warn)
    k_back = _keep_up(rig, _arm(rig, _planted(rig, body_back, warn), (238, 430), REST_BLADE + 1, warn), warn)
    keys2 = [(0.0, k_press, "s", {"eyes": 0.8, "rift_glow": 0.3}),
             (0.22, k_heave, "o", {"eyes": 1.0, "rift_glow": 0.6}),
             (DRIVE - 0.02, k_heave, "s", {}),
             (DRIVE, k_drive, "i", {"rift_drive": 1.0, "rift_glow": 1.0}),
             (DRIVE + 0.12, k_hold, "o", {"rift_drive": 0.0, "rift_glow": 0.7}),
             (HIT2, k_hold, "s", {"eyes": 1.0, "rift_glow": 0.5}),
             (1.36, k_hold, "s", {"eyes": 0.8, "rift_glow": 0.2}),
             (1.48, k_wrench, "i", {"rift_scrape": 1.0}),
             (1.64, k_out, "o", {"eyes": 0.6, "rift_glow": 0.0, "rift_scrape": 0.0}),
             (1.86, k_back, "s", {"eyes": 0.4}),
             (2.10, {}, "s", {"eyes": 0.35})]
    _unwrap(keys2, back=True)
    out["atk_rift_2"] = _clip(rig, keys2, 2.10, hit=HIT2)
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    return rift(rig, warn)
