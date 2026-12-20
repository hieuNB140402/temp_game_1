"""Vaelor, skill 2: Mưa Lưỡi Kiếm Đỏ (Crimson Flurry), work in progress (build with VAELOR_EXTRA=<this file>).

Four clips, one per hit, each starting on the pose the last one ended on (veyrath_moves.py and Veyrath's skill5.py are the models). The
owner's GIF (05_skill2_crimson_flurry.gif, 2.6 s): two level red cuts, the sword dropping to the floor, a claw rake of the free hand with
the sword left low, a straight thrust whose shockwave bursts through the dummy, then he walks home. Here about 1.7x slower (impacts
0.54 / 0.68 / 0.84 s apart), every blow with its own tell (a hold of 0.10 to 0.13 s at the peak, a glint from data/enemies.json):
  atk_flurry_1  the blade swept up in front of him and raised high over his head (hot rim, a red glint on the tip, a hold), then brought
                over and down into a level cut through the hero's chest with a short step in; it stops level, a little low.
  atk_flurry_2  the blade flicked back up, upright in front of his face (glint, hold), then cut down level through the hero's waist (one
                frame level there) and on into the floor in front of him: the tip bites the floor (chips, a short crack, sparks).
  atk_flurry_3  the sword left on the floor, he leans back and draws the free claw up behind his shoulder (violet rim and glint, a hold),
                then lunges, the claw swung over and raked down across the hero's chest (three violet streaks).
  atk_flurry_4  he steps back, the sword pulled up from the floor and drawn far back past his hip, the point raised at the hero's head
                (a white-hot glint, a longer hold: dodge only), then drives it straight into the chest with a stamp of the front foot;
                he holds, draws it out and steps home to rest.
The hero stands at rig x 50 at reach 240 (chest y 370, waist y 450); the rig's SubViewport ends at x 0, so the blade never reaches past
MIN_X (the thrust's tip stops there). _clip samples every segment (the game's cubic eases) and adds a key wherever the sword would dip
under the floor or past that edge between two keys.
FX params: eyes; smears flurry_cut (the blade's crimson smear on the cuts), flurry_claw (three violet streaks off the claws),
flurry_thrust (a ribbon along the tip on the thrust); rims flurry_rim (the blade, hot red), flurry_clawrim (the claw hand, violet);
bursts flurry_bite (the tip hits the floor: slam), flurry_stamp (the front foot on the thrust: slam).
"""
import math

import vaelor_pose as vp
from vaelor_anims import _add, _planted
from vaelor_moves import SWORD_TIP, _keep_up, _stepped
from vaelor_moves import _clip as _clip0

BLADE0 = math.degrees(math.atan2(SWORD_TIP[1], SWORD_TIP[0]))   # the blade's world angle at rest (142.7: down-left)
CLAW = (-28.0, 52.0)   # the claws' tip in hand_front space (rig.json fx_points hand_front_claw)
ARM = ("arm_back_upper", "arm_back_forearm", "sword")
FREE = ("arm_front_upper", "arm_front_forearm", "hand_front")
HIT1, HIT2, HIT3, HIT4 = 0.63, 0.33, 0.46, 0.60
DUR1, DUR2, DUR3, DUR4 = 0.84, 0.55, 0.70, 1.60
MIN_X = 4.0   # nothing of the blade left of this rig x (the SubViewport's edge)

META = {
    "smears": [
        {"param": "flurry_cut", "tip": "sword_tip", "mid": "sword_mid", "len": 6, "outer": "ff5a3a", "inner": "5a0d10"},
        {"param": "flurry_claw", "tip": "hand_front_claw", "mid": "flurry_claw_mid", "copies": 3, "gap": [12, -4], "len": 5,
         "outer": "d46bff", "inner": "2a0a3a"},
        {"param": "flurry_thrust", "tip": "sword_tip", "mid": "flurry_tip_up", "len": 6, "outer": "ffe0c0", "inner": "ff3b2a"},
        {"param": "flurry_thrust", "tip": "sword_tip", "mid": "flurry_tip_dn", "len": 6, "outer": "ffe0c0", "inner": "ff3b2a"},
    ],
    "bursts": {"flurry_bite": {"kind": "slam", "at": "tip"}, "flurry_stamp": {"kind": "slam", "at": "flurry_foot"}},
    "fx_points": {"flurry_claw_mid": ["hand_front", [-16.0, 24.0]],
                  # two points beside the blade near its tip, across it (the thrust's ribbon runs between them and the tip)
                  "flurry_tip_up": ["sword", [-150.0, 100.0]], "flurry_tip_dn": ["sword", [-162.0, 150.0]],
                  "flurry_foot": ["leg_back_foot", [-24.0, 46.0]]},
    # EnemyRigRim: a hard two-pixel rim (hot red round the blade, violet round the claw hand) while it is drawn back and strikes, the
    # parts brightened a little (more would wash out the art's detail). The copies are drawn at the first part's z: list the lowest first
    # (the forearm, z 16, under the hand), or a copy covers a part under it
    "rims": [{"param": "flurry_rim", "parts": ["sword"], "inner": "ffd0a0", "outer": "ff3b2a", "lift": 0.35},
             {"param": "flurry_clawrim", "parts": ["arm_front_forearm", "hand_front"], "inner": "f0c8ff", "outer": "b03cff", "lift": 0.2}],
}


def _wrap(a: float) -> float:
    while a > 180: a -= 360
    while a < -180: a += 360
    return a


def _ik(rig: vp.Rig, pose: dict, chain: tuple, end: tuple, at: tuple, bend: float, warn: list, what: str) -> None:
    """Two-bone IK: rotate chain[0] and chain[1] so that chain[1]'s point `end` (its space, rig px from its pivot) lands on `at`."""
    a, b = chain[0], chain[1]
    da = pose.get(a, (0.0, 0.0, 0.0))
    ax, ay, _r = rig.world(dict(pose, **{a: (da[0], da[1], 0.0)}), a)
    par_a = rig.world(pose, rig.parent[a])[2]
    l1, l2 = math.dist(rig.pivot[a], rig.pivot[b]), math.hypot(*end)
    d = math.dist((ax, ay), at)
    if d > l1 + l2 + 3:
        warn.append("%s short by %.1f px (to %d, %d)" % (what, d - l1 - l2, at[0], at[1]))
    d = max(abs(l1 - l2) + 0.5, min(l1 + l2 - 0.5, d))
    base = math.atan2(at[1] - ay, at[0] - ax)
    a1 = base + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = ax + l1 * math.cos(a1), ay + l1 * math.sin(a1)
    a2 = math.atan2(at[1] - ey, at[0] - ex)
    r1 = math.atan2(rig.pivot[b][1] - rig.pivot[a][1], rig.pivot[b][0] - rig.pivot[a][0])
    r2 = math.atan2(end[1], end[0])
    u = _wrap(math.degrees(a1 - r1) - par_a)
    f = _wrap(math.degrees(a2 - r2) - math.degrees(a1 - r1))
    pose[a] = (da[0], da[1], round(u, 2))
    pose[b] = (0.0, 0.0, round(f, 2))


def _grip(rig: vp.Rig, pose: dict, at: tuple, blade, warn: list, bend: float = -1.0) -> None:
    """The sword arm: the grip (the sword joint) at `at`; blade = the blade's world angle (deg, y down: 180 points at the hero, -90 up)
    or a rig point the tip is aimed at. The blade is then turned back by the least amount that keeps it right of MIN_X."""
    up, fo, sw = ARM
    end = (rig.pivot[sw][0] - rig.pivot[fo][0], rig.pivot[sw][1] - rig.pivot[fo][1])
    _ik(rig, pose, ARM, end, at, bend, warn, "sword arm")
    gx, gy, _ = rig.world(dict(pose, sword=(0.0, 0.0, 0.0)), sw)
    if isinstance(blade, tuple):
        blade = math.degrees(math.atan2(blade[1] - gy, blade[0] - gx))
    fa = rig.world(pose, fo)[2]
    pose[sw] = (0.0, 0.0, round(_wrap(blade - BLADE0 - fa), 2))
    for _k in range(400):
        tx = rig.point(pose, sw, SWORD_TIP)[0]
        if tx >= MIN_X: break
        r = pose[sw][2]
        pose[sw] = (0.0, 0.0, round(r + (0.25 if math.sin(math.radians(blade)) >= 0 else -0.25), 2))   # away from the edge


def _claw(rig: vp.Rig, pose: dict, at: tuple, hand: float, warn: list, bend: float = 1.0) -> None:
    """The free arm: the claws' tip at `at`, the hand at world angle `hand` (0 = as at rest, claws down; + turns them forward)."""
    up, fo, ha = FREE
    c, s = math.cos(math.radians(hand)), math.sin(math.radians(hand))
    wx, wy = at[0] - (CLAW[0] * c - CLAW[1] * s), at[1] - (CLAW[0] * s + CLAW[1] * c)
    end = (rig.pivot[ha][0] - rig.pivot[fo][0], rig.pivot[ha][1] - rig.pivot[fo][1])
    _ik(rig, pose, FREE, end, (wx, wy), bend, warn, "claw")
    pose[ha] = (0.0, 0.0, round(_wrap(hand - rig.world(pose, fo)[2]), 2))


def _key(rig: vp.Rig, body: dict, grip: tuple, blade, warn: list, legs=("plant",), claw=None, bend: float = -1.0, keep: bool = True) -> dict:
    """A pose: body (every part but the legs and the arms that are placed), the grip and the blade (see _grip), the claw
    ((x, y), hand angle) or None (the free arm as in body); legs ("plant",) or ("step", step, lift)."""
    skip = set(ARM) | (set(FREE) if claw is not None else set())
    pose = {n: v for n, v in body.items() if not n.startswith("leg_") and n not in skip}
    for n in (ARM[0], FREE[0]):   # a shoulder's shift (dx, dy) stays; the IK sets its turn
        if n in body and n in skip: pose[n] = (body[n][0], body[n][1], 0.0)
    _grip(rig, pose, grip, blade, warn, bend)
    if claw is not None:
        _claw(rig, pose, claw[0], claw[1], warn)
    pose = _planted(rig, pose, warn) if legs[0] == "plant" else _stepped(rig, pose, legs[1], legs[2], warn)
    return _keep_up(rig, pose, warn) if keep else pose


def _tip(rig: vp.Rig, pose: dict) -> tuple:
    return rig.point(pose, "sword", SWORD_TIP)


def _floor_tip(rig: vp.Rig, body: dict, grip: tuple, warn: list, legs=("plant",), claw=None, y: float = 595.0) -> dict:
    """A pose with the blade turned down until its tip touches the floor line y (from the grip at `grip`)."""
    lo, hi = 100.0, 175.0
    for _i in range(40):
        mid = (lo + hi) * 0.5
        p = _key(rig, body, grip, mid, [], legs, claw, keep=False)
        if _tip(rig, p)[1] > y: lo = mid   # under the line: turn it up (toward level)
        else: hi = mid
    return _key(rig, body, grip, hi, warn, legs, claw)


FLOOR = 603.0   # nothing of the sword below this rig y (the soles' last row is 604)


def _ease(u: float, e: str) -> float:
    if e == "l": return u
    if e == "i": return u ** 3
    if e == "o": return 1 - (1 - u) ** 3
    return u * u * (3 - 2 * u)


def _blend(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n in set(a) | set(b):
        p, q = a.get(n, (0.0, 0.0, 0.0)), b.get(n, (0.0, 0.0, 0.0))
        out[n] = tuple(round(p[i] + (q[i] - p[i]) * u, 2) for i in range(3))
    return out


def _bad(rig: vp.Rig, pose: dict) -> float:
    """How far the sword is out of bounds in a pose: under FLOOR, or its tip left of MIN_X (rig px, 0 when fine)."""
    return max(0.0, rig.lowest(pose, "sword") - FLOOR, MIN_X - _tip(rig, pose)[0])


def _clip(rig: vp.Rig, keys: list, dur: float, hit: float, warn: list = None) -> dict:
    """vaelor_moves._clip, after a guard: between two keys the joints turn on their own and the blade can dip under the floor (or out
    past the viewport's edge) when no key does; each segment is sampled with the game's cubic eases and, where the sword goes out, a
    key is added there with the blended pose and the sword turned back in (_keep_up, the tip edge). fx {} on it: every param holds."""
    keys = list(keys)
    for _round in range(30):
        worst = None
        for i in range(len(keys) - 1):
            (t0, a, _e0, _f0), (t1, b, e1, _f1) = keys[i], keys[i + 1]
            for k in range(1, 12):
                u = k / 12.0
                q = _blend(a, b, _ease(u, e1))
                m = _bad(rig, q)
                if m > 0.3 and (worst is None or m > worst[0]): worst = (m, i, t0 + (t1 - t0) * u, q)
        if worst is None: break
        _m, i, t, q = worst
        q = _keep_up(rig, q, None, FLOOR - 3)
        for _k in range(200):
            if _tip(rig, q)[0] >= MIN_X: break
            q["sword"] = (q["sword"][0], q["sword"][1], round(q["sword"][2] + 0.5, 2))
        keys.insert(i + 1, (round(t, 3), q, keys[i + 1][2], {}))
    else:
        if warn is not None: warn.append("flurry guard gave up")
    return _clip0(rig, keys, dur, hit)


SNAP = ("flurry_bite", "flurry_stamp")


def _snap(clip: dict) -> dict:
    """A burst fires when its param crosses 0.5: make it rise on its key, not halfway there."""
    for k in SNAP:
        if k not in clip["fx"]: continue
        out = []
        for key in clip["fx"][k]:
            if out and key[1] > 0.5 >= out[-1][1] and key[0] - out[-1][0] > 0.002:
                out.append([round(key[0] - 0.001, 3), out[-1][1], "l"])
            out.append(key)
        clip["fx"][k] = out
    return clip


STANCE = 24.0   # where the hero-side foot stands for the cuts and the claw's coil (a short step in on the first cut)


def cuts(rig: vp.Rig, warn: list) -> tuple:
    # 1 ------------------------------------------------------------------------------------------------------------------------
    raise_ = {"pelvis": (12, 6, 2), "torso": (0, 0, 7), "head": (0, 0, -4), "cape": (0, 0, -5), "loincloth": (0, 0, -4),
              "arm_front_upper": (0, 0, -10), "arm_front_forearm": (0, 0, 6), "hand_front": (0, 0, 8)}
    peak = _add(raise_, {"pelvis": (3, 2, 1), "torso": (0, 0, 2), "head": (0, 0, -1), "cape": (0, 0, -2)})
    swing = {"pelvis": (-6, 6, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "cape": (0, 0, 4), "loincloth": (0, 0, 4),
             "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, -4)}
    cut = {"pelvis": (-16, 10, -2), "torso": (0, 0, -9), "head": (0, 0, 5), "cape": (0, 0, 9), "loincloth": (0, 0, 7),
           "arm_front_upper": (0, 0, 14), "arm_front_forearm": (0, 0, -8), "hand_front": (0, 0, -6)}
    follow = _add(cut, {"pelvis": (-3, 3, -1), "torso": (0, 0, -2), "cape": (0, 0, 3)})
    settle = _add(cut, {"pelvis": (2, -1, 0), "torso": (0, 0, 2), "cape": (0, 0, -2)})
    k_lift = _key(rig, _add(raise_, {"pelvis": (-6, -2, -1), "torso": (0, 0, -4)}), (258.0, 340.0), 126.0, warn)   # the grip up first, the blade hanging
    k_raise = _key(rig, raise_, (262.0, 252.0), -78.0, warn)
    k_peak = _key(rig, peak, (266.0, 246.0), -72.0, warn)
    k_trem = _key(rig, _add(peak, {"pelvis": (1, 1, 0)}), (267.0, 245.0), -71.0, warn)
    k_swing = _key(rig, swing, (240.0, 296.0), -135.0, warn, ("step", STANCE * 0.6, 12.0))
    k_cut = _key(rig, cut, (218.0, 362.0), 178.0, warn, ("step", STANCE, 0.0))
    k_follow = _key(rig, follow, (222.0, 382.0), 168.0, warn, ("step", STANCE, 0.0))
    k_settle = _key(rig, settle, (226.0, 376.0), 172.0, warn, ("step", STANCE, 0.0))
    c1 = _clip(rig, [(0.0, {}, "s", {"eyes": 0.0, "flurry_cut": 0.0, "flurry_rim": 0.0}),
                     (0.12, k_lift, "s", {"eyes": 0.6}), (0.28, k_raise, "o", {"eyes": 1.0, "flurry_rim": 0.6}), (0.40, k_peak, "o", {"eyes": 1.0, "flurry_rim": 1.0}),
                     (0.52, k_trem, "s", {}), (0.58, k_swing, "i", {"flurry_cut": 1.0}), (HIT1, k_cut, "l", {"flurry_cut": 1.0}),
                     (0.70, k_follow, "o", {"flurry_cut": 0.0, "flurry_rim": 0.0, "eyes": 0.9}),
                     (DUR1, k_settle, "s", {"eyes": 0.8})], DUR1, hit=HIT1)
    # 2 ------------------------------------------------------------------------------------------------------------------------
    cock = {"pelvis": (-4, 6, 1), "torso": (0, 0, 2), "head": (0, 0, -2), "cape": (0, 0, -4), "loincloth": (0, 0, -2),
            "arm_front_upper": (0, 0, -6), "arm_front_forearm": (0, 0, 4), "hand_front": (0, 0, 6)}
    peak2 = _add(cock, {"pelvis": (2, 1, 1), "torso": (0, 0, 2), "cape": (0, 0, -2)})
    swing2 = {"pelvis": (-14, 10, -1), "torso": (0, 0, -6), "head": (0, 0, 3), "cape": (0, 0, 6), "loincloth": (0, 0, 5)}
    cut2 = {"pelvis": (-18, 16, -2), "torso": (0, 0, -10), "head": (0, 0, 6), "cape": (0, 0, 10), "loincloth": (0, 0, 8),
            "arm_front_upper": (0, 0, 10), "arm_front_forearm": (0, 0, -6)}
    down = {"pelvis": (-16, 20, -2), "torso": (0, 0, -12), "head": (0, 0, 7), "cape": (0, 0, 8), "loincloth": (0, 0, 6),
            "arm_front_upper": (0, 0, 8), "arm_front_forearm": (0, 0, -4)}
    low = _add(down, {"pelvis": (2, -2, 0), "torso": (0, 0, 2), "head": (0, 0, -1), "cape": (0, 0, -3)})
    k_cock = _key(rig, cock, (252.0, 300.0), -100.0, warn, ("step", STANCE, 0.0))
    k_peak2 = _key(rig, peak2, (256.0, 294.0), -96.0, warn, ("step", STANCE, 0.0))
    k_trem2 = _key(rig, _add(peak2, {"pelvis": (1, 1, 0)}), (257.0, 293.0), -95.0, warn, ("step", STANCE, 0.0))
    k_swing2 = _key(rig, swing2, (232.0, 384.0), -172.0, warn, ("step", STANCE, 0.0))
    k_cut2 = _key(rig, cut2, (224.0, 444.0), 176.0, warn, ("step", STANCE, 0.0))
    k_cut2b = _key(rig, _add(cut2, {"pelvis": (-1, 2, 0), "torso": (0, 0, -1)}), (226.0, 452.0), 170.0, warn, ("step", STANCE, 0.0))
    k_down = _floor_tip(rig, down, (252.0, 456.0), warn, ("step", STANCE, 0.0))
    k_low = _floor_tip(rig, low, (256.0, 452.0), warn, ("step", STANCE, 0.0))
    c2 = _snap(_clip(rig, [(0.0, k_settle, "s", {"eyes": 0.8, "flurry_cut": 0.0, "flurry_rim": 0.0, "flurry_bite": 0.0}),
                           (0.10, k_cock, "o", {"eyes": 1.0, "flurry_rim": 1.0}), (0.15, k_peak2, "o", {}), (0.25, k_trem2, "s", {}),
                           (0.29, k_swing2, "i", {"flurry_cut": 1.0}), (HIT2, k_cut2, "l", {"flurry_cut": 1.0}),
                           (0.36, k_cut2b, "l", {}),   # a frame level at the waist, so the cut reads before the blade drops
                           (0.42, k_down, "o", {"flurry_cut": 0.0, "flurry_bite": 1.0, "flurry_rim": 0.0}),
                           (0.48, k_down, "s", {"flurry_bite": 0.0}), (DUR2, k_low, "s", {"eyes": 0.8})], DUR2, hit=HIT2))
    return c1, c2, k_low


def rake(rig: vp.Rig, low: dict, warn: list) -> tuple:
    coil = _add(low, {"pelvis": (14, -2, 3), "torso": (0, 0, 10), "head": (0, 0, -6), "cape": (0, 0, -8), "loincloth": (0, 0, -6)})
    peak = _add(coil, {"pelvis": (3, 2, 1), "torso": (0, 0, 2), "head": (0, 0, -2), "cape": (0, 0, -2)})
    swing = {"pelvis": (-24, 14, -2), "torso": (0, 0, -6), "head": (0, 0, 4), "cape": (0, 0, 6), "loincloth": (0, 0, 6),
             "arm_front_upper": (-20, 4, 0)}
    rk = {"pelvis": (-40, 20, -3), "torso": (0, 0, -12), "head": (0, 0, 8), "cape": (0, 0, 12), "loincloth": (0, 0, 10),
          "arm_front_upper": (-40, 8, 0)}
    follow = _add(rk, {"pelvis": (-2, 3, -1), "torso": (0, 0, -2), "cape": (0, 0, 2)})
    back = {"pelvis": (-24, 12, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "cape": (0, 0, 4), "loincloth": (0, 0, 2),
            "arm_front_upper": (-14, 2, 0)}
    k_coil = _floor_tip(rig, coil, (276.0, 436.0), warn, ("step", STANCE, 0.0), ((500.0, 262.0), -130.0))
    k_peak = _floor_tip(rig, peak, (280.0, 432.0), warn, ("step", STANCE, 0.0), ((508.0, 254.0), -136.0))
    k_trem = _floor_tip(rig, _add(peak, {"pelvis": (1, 1, 0)}), (281.0, 433.0), warn, ("step", STANCE, 0.0), ((509.0, 253.0), -137.0))
    k_swing = _floor_tip(rig, swing, (262.0, 450.0), warn, ("step", 44.0, 12.0), ((300.0, 300.0), -40.0))
    k_rake = _floor_tip(rig, rk, (262.0, 450.0), warn, ("step", 60.0, 0.0), ((150.0, 384.0), 70.0))
    k_follow = _floor_tip(rig, follow, (262.0, 452.0), warn, ("step", 60.0, 0.0), ((176.0, 440.0), 45.0), y=590.0)
    k_back = _floor_tip(rig, back, (260.0, 446.0), warn, ("step", 60.0, 0.0), ((262.0, 436.0), 40.0), y=588.0)
    c3 = _clip(rig, [(0.0, low, "s", {"eyes": 0.8, "flurry_claw": 0.0, "flurry_clawrim": 0.0}), (0.16, k_coil, "o", {"eyes": 1.0, "flurry_clawrim": 0.7}),
                     (0.26, k_peak, "o", {"flurry_clawrim": 1.0}), (0.37, k_trem, "s", {}), (0.42, k_swing, "i", {"flurry_claw": 1.0}),
                     (HIT3, k_rake, "l", {"flurry_claw": 1.0}), (0.54, k_follow, "o", {"flurry_claw": 0.0, "eyes": 0.9}),
                     (0.62, k_follow, "s", {"flurry_clawrim": 0.0}), (DUR3, k_back, "s", {"eyes": 0.8})], DUR3, hit=HIT3)
    return c3, k_back


def thrust(rig: vp.Rig, k_from: dict, warn: list) -> dict:
    guard = ((392.0, 452.0), 10.0)   # the claw back by his hip
    cock = {"pelvis": (22, 6, 4), "torso": (0, 0, 8), "head": (0, 0, -5), "cape": (0, 0, -8), "loincloth": (0, 0, -6)}
    peak = _add(cock, {"pelvis": (4, 2, 1), "torso": (0, 0, 2), "head": (0, 0, -2), "cape": (0, 0, -3)})
    lunge = {"pelvis": (-8, 10, -2), "torso": (0, 0, -5), "head": (0, 0, 3), "cape": (0, 0, 6), "loincloth": (0, 0, 6)}
    drive = {"pelvis": (-18, 16, -3), "torso": (0, 0, -9), "head": (0, 0, 2), "cape": (0, 0, 12), "loincloth": (0, 0, 10)}
    stay = _add(drive, {"pelvis": (1, -1, 0), "torso": (0, 0, 1), "cape": (0, 0, -3)})
    pull = {"pelvis": (6, 6, 1), "torso": (0, 0, 3), "head": (0, 0, -2), "cape": (0, 0, -4), "loincloth": (0, 0, -3)}
    home = {"pelvis": (0, 2, 0), "torso": (0, 0, 1), "cape": (0, 0, -1)}
    aim = (60.0, 250.0)   # in the cock the point is raised at the hero's head, far back
    k_step = _key(rig, _add(cock, {"pelvis": (-10, -2, -1)}), (318.0, 420.0), 170.0, warn, ("step", 30.0, 16.0), guard)
    k_cock = _key(rig, cock, (352.0, 418.0), aim, warn, ("step", 8.0, 0.0), guard)
    k_peak = _key(rig, peak, (364.0, 418.0), aim, warn, ("step", 8.0, 0.0), guard)
    k_trem = _key(rig, _add(peak, {"pelvis": (1, 1, 0)}), (365.0, 419.0), aim, warn, ("step", 8.0, 0.0), guard)
    k_lunge = _key(rig, lunge, (296.0, 386.0), aim, warn, ("step", 26.0, 14.0), guard)
    k_drive = _key(rig, drive, (218.0, 374.0), (30.0, 370.0), warn, ("step", 44.0, 0.0), guard)
    k_stay = _key(rig, stay, (222.0, 376.0), (30.0, 372.0), warn, ("step", 44.0, 0.0), guard)
    k_pull = _key(rig, pull, (300.0, 410.0), 160.0, warn, ("step", 20.0, 16.0), guard)
    k_home = _key(rig, home, (246.0, 430.0), 146.0, warn)
    return _snap(_clip(rig, [(0.0, k_from, "s", {"eyes": 0.8, "flurry_rim": 0.0, "flurry_thrust": 0.0, "flurry_stamp": 0.0}),
                             (0.18, k_step, "s", {"eyes": 1.0}), (0.32, k_cock, "o", {"flurry_rim": 1.0}),
                             (0.40, k_peak, "o", {"eyes": 1.0}), (0.53, k_trem, "s", {}),
                             (0.57, k_lunge, "i", {"flurry_thrust": 1.0}), (HIT4, k_drive, "l", {"flurry_thrust": 1.0, "flurry_stamp": 1.0}),
                             (0.68, k_stay, "o", {"flurry_thrust": 0.0}), (0.92, k_stay, "s", {"flurry_rim": 0.0, "flurry_stamp": 0.0, "eyes": 0.9}),
                             (1.14, k_pull, "s", {"eyes": 0.6}), (1.38, k_home, "s", {"eyes": 0.3}),
                             (DUR4, {}, "s", {"eyes": 0.0})], DUR4, hit=HIT4))


def build(rig: vp.Rig, warn: list) -> dict:
    c1, c2, low = cuts(rig, warn)
    c3, end3 = rake(rig, low, warn)
    c4 = thrust(rig, end3, warn)
    out = {"atk_flurry_1": c1, "atk_flurry_2": c2, "atk_flurry_3": c3, "atk_flurry_4": c4}
    for c in out.values():   # build_vaelor.py merges META's rims too; the clips carry them as well (EnemyRigRim reads either)
        c["rims"] = META["rims"]
    return out
