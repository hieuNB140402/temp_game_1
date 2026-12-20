"""Veyrath, skill 2: Tử Trảo & Vĩ Gai (claw and spiked tail), work in progress (build with VEYRATH_EXTRA=<this file>).

Three clips, one per hit, each starting on the pose the last one ended on (veyrath_moves.py is the model):
  atk_rend_1  he sinks low, the free claw drawn up behind his shoulder and the tail coiled up like a spring, a red glint on the claws
              and a hold; then a lunge and a diagonal rake down through the hero (three blood streaks), the claws stop above the floor.
  atk_rend_2  he winds the other way, the tail cocked out behind him at chest height (its spike glints), then spins round on his
              feet (the whole rig's x scale 1 -> -1, about his footprint): the tail sweeps level across the hero's chest; he spins back
              with the tail curled up over his back.
  atk_rend_3  the tail rears higher over his back, a hold with a violet glint on the spike, then he bends into it and the tail is
              slammed down on the floor in front of him (on the hero): a cleave burst there and a screen shake.
FX params: rake (three streaks off the claws), lash (the tail's wide smear, from the spike to the middle of the tail), whip (the
slam's narrower streak off the spike), slam (the spike hits
the floor: EnemyRigBursts cleave), tailrim (a hard pale rim round the tail and the tail brightened: EnemyRigRim), eyes. The scythe is
swung back and held upright behind his back all through, out of the hero's way and off the floor.
Round 2 (owner): he stands at reach 230 (was 180), so every blow steps in further (LUNGE 76) and reaches further; the wings fold for the
spin, so they do not sweep over the hero.
"""

import math

import veyrath_pose as vp
from veyrath_anims import _add, _planted
from veyrath_moves import _keep_up, _stepped

CLAW = (8.0, 42.0)      # the claws' tip in hand_front space (kit marker hand_front_claw)
SPIKE = (76.0, 16.0)    # the tail's spike in tail_tip space (kit marker tail_tip_spike)
FLOOR = 603.0           # nothing of the claw or the tail below this rig y (the soles' last row is 604)
LUNGE = 84.0            # the hero-side foot's step toward the hero on the rake and the slam (rig px)
STANCE = 56.0           # where that foot stands for the lash and the holds: he steps back half after the rake, so he stands clear of the hero
HIT1, HIT2, HIT3 = 0.67, 0.48, 0.55

# the scythe arm swung back and the elbow folded up: the scythe stands upright behind his back, the blade up beside the tail (clear of the
# hero, off the floor, not under his legs); while this skill plays the scythe arm is drawn behind the body (Z; no pixel changes at rest)
SCY_BACK = {"arm_back_upper": (0, 0, -60), "arm_back_forearm": (0, 0, -90), "hand_back": (0, 0, 0), "scythe": (0, 0, 0)}
# on the way there (and back home) the scythe is first raised in front, the elbow folded: a straight swing back would drag the blade
# along the floor under his legs
SCY_VIA = {"arm_back_upper": (0, 0, 60), "arm_back_forearm": (0, 0, -150), "hand_back": (0, 0, 0), "scythe": (0, 0, 75)}
SCY_MID = {"arm_back_upper": (0, 0, 0), "arm_back_forearm": (0, 0, -180), "hand_back": (0, 0, 0), "scythe": (0, 0, 120)}   # then behind him
# the tail is drawn in front of the torso and the wings (behind the near leg, the loincloth and the pelvis, which hide its root), so
# the coiled spring, the lash and the raised sting read over the body; neither override changes a pixel at rest
Z = {"arm_back_upper": -5, "arm_back_forearm": -4, "scythe": -3, "scythe_fx": -2, "hand_back": -1, "tail_base": 10, "tail_tip": 10}

META = {
    "smears": [
        # the claws' three rake streaks (blood red), the fingers spread along the hand
        {"param": "rake", "tip": "hand_front_claw", "mid": "rend_claw_mid", "copies": 3, "gap": [10, -4], "len": 5,
         "outer": "ff245b", "inner": "5a1f2a"},
        # the tail's lash: a wide swath from the spike to the middle of the tail, pale pink edge into violet
        {"param": "lash", "tip": "tail_tip_spike", "mid": "rend_tail_mid", "len": 8, "outer": "ffc2ec", "inner": "c84bff"},
        # the slam's whip over his shoulder: a narrower streak off the spike (a wide one would lie over his body as the tail turns)
        {"param": "whip", "tip": "tail_tip_spike", "mid": "rend_tail_tip_mid", "len": 6, "outer": "ffc2ec", "inner": "b03cff"},
    ],
    "bursts": {"slam": {"kind": "cleave", "at": "tail_tip_spike"}},
    "fx_points": {"rend_claw_mid": ["hand_front", [4.0, 18.0]], "rend_tail_mid": ["tail_base", [54.0, 16.0]],
                  "rend_tail_tip_mid": ["tail_tip", [30.0, 8.0]]},
    # EnemyRigRim: while "tailrim" is up the tail gets a hard two-pixel rim (pale pink inside, violet outside) and is brightened, so the
    # dark, thin tail reads at game size on the lash and the slam
    "rims": [{"param": "tailrim", "parts": ["tail_base", "tail_tip"], "inner": "ffd9f3", "outer": "b03cff", "lift": 0.8}],
}


def _claw(rig: vp.Rig, pose: dict, at: tuple, hand: float, warn: list, bend: float = 1.0) -> dict:
    """Two-bone IK on the free arm: the claws' tip goes to `at` (rig px) with the hand at world angle `hand` (0 = as at rest, claws down;
    + turns them forward). bend picks the elbow's side. Changes the pose in place."""
    up, fo, ha = "arm_front_upper", "arm_front_forearm", "hand_front"
    c, s = math.cos(math.radians(hand)), math.sin(math.radians(hand))
    wx, wy = at[0] - (CLAW[0] * c - CLAW[1] * s), at[1] - (CLAW[0] * s + CLAW[1] * c)
    sh = pose.get(up, (0.0, 0.0, 0.0))
    sx, sy, _a = rig.world(dict(pose, **{up: (sh[0], sh[1], 0)}), up)
    par_a = rig.world(pose, "torso")[2]
    l1, l2 = math.dist(rig.pivot[up], rig.pivot[fo]), math.dist(rig.pivot[fo], rig.pivot[ha])
    d = math.dist((sx, sy), (wx, wy))
    if d > l1 + l2 - 0.5:
        if d > l1 + l2 + 4: warn.append("claw short by %.1f px" % (d - l1 - l2))
        d = l1 + l2 - 0.5
    base = math.atan2(wy - sy, wx - sx)
    a1 = base + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
    a2 = math.atan2(wy - ey, wx - ex)
    r1 = math.atan2(rig.pivot[fo][1] - rig.pivot[up][1], rig.pivot[fo][0] - rig.pivot[up][0])
    r2 = math.atan2(rig.pivot[ha][1] - rig.pivot[fo][1], rig.pivot[ha][0] - rig.pivot[fo][0])
    u = vp._wrap(math.degrees(a1 - r1) - par_a)
    f = vp._wrap(math.degrees(a2 - r2) - math.degrees(a1 - r1))
    pose[up], pose[fo] = (sh[0], sh[1], round(u, 2)), (0.0, 0.0, round(f, 2))
    pose[ha] = (0.0, 0.0, round(vp._wrap(hand - (par_a + u + f)), 2))
    return pose


GUARD = ("scythe", "scythe_fx", "tail_base", "tail_tip")
SNAP = ("slam",)   # fx params that fire a burst (EnemyRigBursts): they jump to 1 on their key


def _ease(u: float, e: str, cubic: bool) -> float:
    if e == "l": return u
    if e == "i": return u ** 3 if cubic else u * u
    if e == "o": return 1 - (1 - u) ** 3 if cubic else 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)


def _blend(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n in set(a) | set(b):
        p, q = a.get(n, (0.0, 0.0, 0.0)), b.get(n, (0.0, 0.0, 0.0))
        r = q[2]
        while r - p[2] > 180: r -= 360
        while r - p[2] < -180: r += 360
        out[n] = (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (r - p[2]) * u)
    return out


_PIX = {}


def _low(rig: vp.Rig, pose: dict) -> float:
    """rig.lowest over GUARD, on every 3rd opaque pixel (fast enough to sample whole clips)."""
    out = -1e9
    for n in GUARD:
        if n not in _PIX: _PIX[n] = vp.PIXELS.get(n, [(0.0, 0.0)])[::3] + vp.PIXELS.get(n, [(0.0, 0.0)])[-1:]
        x, y, a = rig.world(pose, n)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out = max(out, max(y + px * s + py * c for px, py in _PIX[n]))
    return out


def _guard(rig: vp.Rig, keys: list, warn: list) -> list:
    """Between keys the parts turn on their own, and a blade or the tail can sweep under the floor even when no key is: sample each
    segment (with the game's cubic eases) and, where anything dips under FLOOR, add a key there with the
    sampled pose lifted clear (scythe turned at the hand, tail turned at the tip)."""
    keys = list(keys)
    for t, q, *_r in keys:
        if _low(rig, q) > FLOOR + 0.5:
            warn.append("key at %.2f s: %s %.1f px under" % (t, max(GUARD, key=lambda n: rig.lowest(q, n)), _low(rig, q) - FLOOR))
    for _round in range(40):
        bad = None
        for i in range(len(keys) - 1):
            (t0, a, _e0, _f0, s0), (t1, b, e1, _f1, s1) = keys[i], keys[i + 1]
            for k in range(1, 16):
                u = k / 16.0
                for cubic in (True,):
                    ue = _ease(u, e1, cubic)
                    q = _blend(a, b, ue)
                    m = _low(rig, q)
                    if m > max(FLOOR, _low(rig, a), _low(rig, b)) + 0.5 and (bad is None or m > bad[0]):
                        spin = None
                        if s0 is not None or s1 is not None:
                            ax = (s0 or s1)[1]
                            sx0, sx1 = (s0 or (1.0, ax))[0], (s1 or (1.0, ax))[0]
                            spin = (round(sx0 + (sx1 - sx0) * ue, 3), ax)
                        bad = (m, i, t0 + (t1 - t0) * u, q, spin)
        if bad is None: return keys
        _m, i, t, q, spin = bad
        last = "%.3f s %.1f px (keys %.3f %.1f / %.3f %.1f)" % (t, _m - FLOOR, keys[i][0], _low(rig, keys[i][1]) - FLOOR,
                                                               keys[i + 1][0], _low(rig, keys[i + 1][1]) - FLOOR)
        q = {n: (round(v[0], 2), round(v[1], 2), round(v[2], 2)) for n, v in q.items()}
        q = _tail_up(rig, _keep_up(rig, q, None, FLOOR - 4), warn, FLOOR - 4)
        keys.insert(i + 1, (round(t, 3), q, keys[i + 1][2], None, spin))   # fx None: not an fx key
    warn.append("floor guard gave up at " + last)
    return keys


def _scythe_still(pose: dict) -> dict:
    """In a pose with the scythe swung back (SCY_BACK), turn the upper arm against the pelvis and torso so the arm and the blade keep the
    world angle they have over a straight body (a bent torso would otherwise lift the blade up behind him like a fin)."""
    if pose.get("arm_back_upper", (0, 0, 0))[2] != SCY_BACK["arm_back_upper"][2]: return pose
    lean = pose.get("pelvis", (0, 0, 0))[2] + pose.get("torso", (0, 0, 0))[2]
    pose["arm_back_upper"] = (0.0, 0.0, round(SCY_BACK["arm_back_upper"][2] - lean, 2))
    return pose


WING_ROOT = 6.0   # the inner wing turns at most this far either way: past it its root opens see-through gaps at the shoulder (hole scan)


def _wing_root(pose: dict) -> dict:
    """Clamp the inner wing's turn; the outer wing (its child) takes the difference, so the wing's tip still moves as posed."""
    d = pose.get("wing_front_inner", (0, 0, 0))
    r = max(-WING_ROOT, min(WING_ROOT, d[2]))
    if r != d[2]:
        o = pose.get("wing_front_outer", (0, 0, 0))
        pose["wing_front_inner"] = (d[0], d[1], r)
        pose["wing_front_outer"] = (o[0], o[1], round(o[2] + d[2] - r, 2))
    return pose


def _clip2(rig: vp.Rig, keys: list, dur: float, hit: float, warn: list) -> dict:
    """keys: [(t, pose, ease, fx, spin)]; spin = (sx, axis_x) turns the whole rig about rig x axis_x (1 faces the hero, -1 his back),
    None = facing the hero. fx = {param: value} at that key (missing params hold their last value)."""
    keys = [(t, _keep_up(rig, _wing_root(_scythe_still(dict(p))), None, FLOOR), e, f, sp) for t, p, e, f, sp in keys]
    keys = _guard(rig, keys, warn)
    tracks = vp.tracks([(t, p, e) for t, p, e, _f, _s in keys], list(rig.parts))
    for tr in tracks:   # the IK wraps angles to +-180: keep each track continuous (a turn past 180 must not spin back the long way)
        for a, b in zip(tr["keys"], tr["keys"][1:]):
            while b[3] - a[3] > 180: b[3] -= 360
            while b[3] - a[3] < -180: b[3] += 360
    if any(s is not None for *_, s in keys):
        root = []
        for t, _p, e, _f, s in keys:
            sx, ax = s if s is not None else (1.0, 0.0)
            root.append([round(t, 3), round(ax * (1.0 - sx), 2), 0.0, 0.0, round(sx, 3), 1.0, e])
        tracks.append({"part": "", "keys": root})
    params = sorted({k for _t, _p, _e, fx, _s in keys if fx is not None for k in fx})
    fx, last = {}, {}
    for t, _p, e, f, _s in keys:
        if f is None: continue
        for k in params:
            last[k] = f.get(k, last.get(k, 0.0))
            fx.setdefault(k, []).append([round(t, 3), last[k], e])
    for k in SNAP:   # a burst fires when its param crosses 0.5: make it rise on its key, not halfway there (the tail still in the air)
        if k not in fx: continue
        out = []
        for key in fx[k]:
            if out and key[1] > 0.5 >= out[-1][1] and key[0] - out[-1][0] > 0.002:
                out.append([round(key[0] - 0.001, 3), out[-1][1], "l"])
            out.append(key)
        fx[k] = out
    return {"duration": dur, "loop": False, "hit": hit, "tracks": tracks, "fx": fx, "z": Z}


def _ik2(rig: vp.Rig, pose: dict, a: str, b: str, end: tuple, at: tuple, warn: list, bend: float = 1.0) -> dict:
    """Two-bone IK: rotate joint a and its child b so that b's point `end` (b space, rig px from its pivot) lands on `at`."""
    ax, ay, _r = rig.world(dict(pose, **{a: (pose.get(a, (0, 0, 0))[0], pose.get(a, (0, 0, 0))[1], 0)}), a)
    par = rig.parent[a]
    par_a = rig.world(pose, par)[2] if par else 0.0
    l1 = math.dist(rig.pivot[a], rig.pivot[b])
    l2 = math.hypot(*end)
    d = math.dist((ax, ay), at)
    if d > l1 + l2 - 0.5:
        if d > l1 + l2 + 4: warn.append("%s short by %.1f px" % (b, d - l1 - l2))
        d = l1 + l2 - 0.5
    d = max(d, abs(l1 - l2) + 0.5)
    base = math.atan2(at[1] - ay, at[0] - ax)
    a1 = base + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = ax + l1 * math.cos(a1), ay + l1 * math.sin(a1)
    a2 = math.atan2(at[1] - ey, at[0] - ex)
    r1 = math.atan2(rig.pivot[b][1] - rig.pivot[a][1], rig.pivot[b][0] - rig.pivot[a][0])
    r2 = math.atan2(end[1], end[0])
    u = vp._wrap(math.degrees(a1 - r1) - par_a)
    f = vp._wrap(math.degrees(a2 - r2) - math.degrees(a1 - r1))
    da, db = pose.get(a, (0, 0, 0)), pose.get(b, (0, 0, 0))
    pose[a], pose[b] = (da[0], da[1], round(u, 2)), (db[0], db[1], round(f, 2))
    return pose


def _sting(rig: vp.Rig, pose: dict, at: tuple, warn: list, bend: float = 1.0) -> dict:
    """The tail's spike on `at`; then turned up just enough that no pixel of the tail is under the floor."""
    _ik2(rig, pose, "tail_base", "tail_tip", SPIKE, at, warn, bend)
    return _tail_up(rig, pose, warn)


def _tail_up(rig: vp.Rig, pose: dict, warn: list, floor: float = FLOOR) -> dict:
    """Turn the tail tip (then the base, if that is not enough) by the least amount that keeps every pixel of the tail above floor."""
    def low(q: dict) -> float:
        return max(rig.lowest(q, "tail_tip"), rig.lowest(q, "tail_base"))
    if low(pose) <= floor: return pose
    for n in ("tail_tip", "tail_base"):
        d = pose.get(n, (0.0, 0.0, 0.0))
        for k in range(1, 361):
            for r in (d[2] + k * 0.25, d[2] - k * 0.25):
                q = dict(pose, **{n: (d[0], d[1], r)})
                if low(q) <= floor:
                    pose[n] = (d[0], d[1], round(r, 2))
                    return pose
    warn.append("tail still under the floor")
    return pose


def _feet_mid(rig: vp.Rig, pose: dict) -> float:
    return round((rig.world(pose, "leg_back_foot")[0] + rig.world(pose, "leg_front_foot")[0]) * 0.5, 1)


def _shoulder(rig: vp.Rig, pose: dict) -> tuple:
    d = pose.get("arm_front_upper", (0, 0, 0))
    return rig.world(dict(pose, arm_front_upper=(d[0], d[1], 0)), "arm_front_upper")[:2]


def _aim(rig: vp.Rig, pose: dict, off: tuple, hand: float, warn: list, bend: float = 1.0) -> dict:
    """The claws `off` (rig px) from the shoulder, the hand at world angle `hand`."""
    sx, sy = _shoulder(rig, pose)
    return _claw(rig, pose, (sx + off[0], sy + off[1]), hand, warn, bend)


def rake(rig: vp.Rig, warn: list) -> tuple:
    """1: he sinks low and folds forward, the claw drawn far back behind his hip and the tail coiled up behind him like a spring; a
    hold with a red glint on the claws; then he springs: a lunge, and the claw rakes forward and up through the hero's chest, under
    his own jaw; it stops reaching out in front."""
    coil = {"pelvis": (18, 24, -3), "torso": (0, 0, -16), "head": (0, 0, 14), "jaw": (0, 0, -12),
            "wing_front_inner": (0, 0, -12), "wing_front_outer": (0, 0, -8), "wing_back": (0, 0, 10),
            "loincloth": (0, 0, -6), "tail_base": (0, 0, -44), "tail_tip": (0, 0, -34)}
    coil.update(SCY_BACK)
    peak = _add(coil, {"pelvis": (4, 4, 0), "torso": (0, 0, -3), "head": (0, 0, 2), "jaw": (0, 0, -6), "tail_base": (0, 0, -4),
                       "tail_tip": (0, 0, -6), "wing_front_inner": (0, 0, -3), "wing_back": (0, 0, 2)})
    tremble = _add(peak, {"pelvis": (1, 1, 0), "jaw": (0, 0, -3), "tail_tip": (0, 0, -3)})
    swing = _add(SCY_BACK, {"pelvis": (-44, 16, -3), "torso": (0, 0, -10), "head": (0, 0, 10), "jaw": (0, 0, -18),
                            "wing_front_inner": (0, 0, 2), "wing_back": (0, 0, -2), "loincloth": (0, 0, 8),
                            "tail_base": (0, 0, -40), "tail_tip": (0, 0, -28)})
    cut = _add(SCY_BACK, {"pelvis": (-74, 26, -4), "torso": (0, 0, -4), "head": (0, 0, 8), "jaw": (0, 0, -22),
                          "wing_front_inner": (0, 0, 14), "wing_front_outer": (0, 0, 12), "wing_back": (0, 0, -14),
                          "loincloth": (0, 0, 16), "tail_base": (0, 0, -36), "tail_tip": (0, 0, -24)})
    follow = _add(cut, {"pelvis": (-4, 4, -1), "torso": (0, 0, 2), "head": (0, 0, 2), "loincloth": (0, 0, -6),
                        "tail_base": (0, 0, 4), "tail_tip": (0, 0, 6)})
    k_coil = _aim(rig, _planted(rig, coil, warn), (88, 52), -85, warn)
    k_peak = _aim(rig, _planted(rig, peak, warn), (94, 48), -92, warn)
    k_tremble = _aim(rig, _planted(rig, tremble, warn), (95, 47), -95, warn)
    swing["arm_front_upper"] = (-20, 4, 0)   # the shoulder twists forward into the rake (the torso under it is painted in)
    cut["arm_front_upper"] = (-44, 8, 0)
    follow["arm_front_upper"] = (-46, 10, 0)
    k_swing = _aim(rig, _stepped(rig, swing, LUNGE * 0.6, 14.0, warn), (8, 102), -5, warn)
    k_cut = _aim(rig, _stepped(rig, cut, LUNGE, 0.0, warn), (-120, 30), 80, warn)
    k_follow = _aim(rig, _stepped(rig, follow, LUNGE, 0.0, warn), (-124, 22), 100, warn)
    k_draw = _aim(rig, _stepped(rig, _add(follow, {"pelvis": (6, -2, 1)}), LUNGE, 0.0, warn), (-64, 64), 50, warn)   # the claw drawn out of him
    # first the scythe is raised in front (SCY_VIA), then it goes behind his back while he sinks
    k_pull = _keep_up(rig, dict(SCY_VIA, tail_base=(0, 0, -10), tail_tip=(0, 0, -8), head=(0, 0, 4)), None, FLOOR - 6)
    k_mid = _keep_up(rig, dict(_planted(rig, _add(coil, {"pelvis": (-10, -12, 1)}), warn), **SCY_MID), None, FLOOR - 6)
    keys = [(0.0, {}, "s", {"eyes": 0.0}, None), (0.10, k_pull, "s", {"eyes": 0.5}, None), (0.20, k_mid, "s", {}, None),
            (0.30, k_coil, "s", {"eyes": 1.0}, None), (0.46, k_peak, "o", {"eyes": 1.0}, None),
            (0.60, k_tremble, "s", {"eyes": 1.0}, None), (0.64, k_swing, "i", {"rake": 1.0}, None), (0.67, k_cut, "l", {"rake": 1.0}, None),
            (0.76, k_follow, "o", {"rake": 0.0, "eyes": 0.9}, None), (1.06, k_draw, "s", {"eyes": 0.7}, None)]
    return _clip2(rig, keys, 1.06, HIT1, warn), k_draw


def lash(rig: vp.Rig, k_from: dict, warn: list) -> tuple:
    """2: he draws back over his heels and twists away, the tail cocked out behind him at chest height (a pink glint on the spike) and
    a hold; then he spins round on his feet: the tail sweeps level across the hero's chest, flicks up, and he spins back to face him
    with the tail raised behind his back."""
    wind = _add(SCY_BACK, {"pelvis": (-34, 10, 4), "torso": (0, 0, 8), "head": (0, 0, -4), "jaw": (0, 0, -10),
                           "arm_front_upper": (-8, 2, 0), "wing_front_inner": (0, 0, -20), "wing_front_outer": (0, 0, 12),
                           "wing_back": (0, 0, 10), "loincloth": (0, 0, 8)})
    hold = _add(wind, {"pelvis": (2, 2, 1), "torso": (0, 0, 2), "jaw": (0, 0, -6)})
    # the wings fold down along his back for the spin (spread, the front wing would sweep over the hero as he turns)
    turn = _add(SCY_BACK, {"pelvis": (-30, 10, -3), "torso": (0, 0, -6), "head": (0, 0, 4), "jaw": (0, 0, -20),
                           "arm_front_upper": (0, 0, 0), "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 64),
                           "wing_back": (0, 0, 12), "loincloth": (0, 0, -14)})
    flick = _add(turn, {"pelvis": (-2, 2, -1), "torso": (0, 0, -4), "loincloth": (0, 0, 6)})
    curl = _add(SCY_BACK, {"pelvis": (-30, 10, 1), "torso": (0, 0, 2), "head": (0, 0, -2), "jaw": (0, 0, -8),
                           "wing_front_inner": (0, 0, 6), "wing_front_outer": (0, 0, 60), "wing_back": (0, 0, 8)})   # still folded
    k_wind = _sting(rig, _aim(rig, _stepped(rig, wind, STANCE, 0.0, warn), (-30, 86), 20, warn), (494, 396), warn)
    k_hold = _sting(rig, _aim(rig, _stepped(rig, hold, STANCE, 0.0, warn), (-28, 88), 22, warn), (498, 394), warn)
    k_turn = _sting(rig, _aim(rig, _stepped(rig, turn, STANCE, 0.0, warn), (60, 66), -40, warn), (510, 394), warn)
    k_hit = _sting(rig, _aim(rig, _stepped(rig, turn, STANCE, 0.0, warn), (70, 60), -50, warn), (514, 392), warn)
    k_flick = _sting(rig, _aim(rig, _stepped(rig, flick, STANCE, 0.0, warn), (74, 50), -60, warn), (470, 350), warn)
    k_curl = _sting(rig, _aim(rig, _stepped(rig, curl, STANCE, 0.0, warn), (40, 80), -20, warn), (430, 330), warn)
    k_back = _sting(rig, _aim(rig, _stepped(rig, curl, STANCE, 0.0, warn), (30, 86), -10, warn), (490, 380), warn)
    # out of the rake's lunge he steps back half (the hero-side foot lifted), into the wind
    k_step = _sting(rig, _aim(rig, _stepped(rig, _add(wind, {"pelvis": (-10, 0, -2)}), (STANCE + LUNGE) * 0.5, 18.0, warn), (-30, 86), 20, warn),
                    (490, 396), warn)
    ax = _feet_mid(rig, k_turn)
    keys = [(0.0, k_from, "s", {"eyes": 0.7, "tailrim": 0.0}, None), (0.10, k_step, "s", {}, None),
            (0.20, k_wind, "o", {"eyes": 1.0, "tailrim": 1.0}, None),
            (0.30, k_hold, "s", {"eyes": 1.0}, None),
            (0.38, k_turn, "s", {"lash": 1.0}, (1.0, ax)), (0.43, k_turn, "l", {"lash": 1.0}, (0.3, ax)),
            (HIT2, k_hit, "l", {"lash": 1.0, "eyes": 1.0}, (-0.95, ax)), (0.50, k_hit, "o", {"lash": 1.0}, (-1.0, ax)),
            (0.60, k_flick, "o", {"lash": 0.0, "eyes": 0.9}, (-1.0, ax)), (0.74, k_curl, "s", {"eyes": 0.9, "tailrim": 0.0}, (-1.0, ax)),
            (0.80, k_curl, "s", {}, (-1.0, ax)), (0.85, k_back, "i", {}, (0.0, ax)), (0.90, k_back, "o", {}, (1.0, ax)),
            (1.00, k_back, "s", {"eyes": 0.8}, None)]
    return _clip2(rig, keys, 1.0, HIT2, warn), k_back


def slam(rig: vp.Rig, k_from: dict, warn: list) -> dict:
    """3: he rears back, the tail cocked high behind him and the claw up; a hold with a violet glint on the spike; then he bends into it
    and the tail whips over his shoulder (the whip smear draws the arc) and is slammed down on the floor in front of him (on the hero,
    a step in); it lies there, whips back up over his head and settles behind him as he steps home."""
    rear = _add(SCY_BACK, {"pelvis": (-30, 12, 6), "torso": (0, 0, 12), "head": (0, 0, -8), "jaw": (0, 0, -16),
                           "wing_front_inner": (0, 0, -16), "wing_front_outer": (0, 0, -10), "wing_back": (0, 0, 14),
                           "loincloth": (0, 0, -8)})
    peak = _add(rear, {"pelvis": (2, -2, 1), "torso": (0, 0, 3), "head": (0, 0, -2), "jaw": (0, 0, -6)})
    whip = _add(SCY_BACK, {"pelvis": (-50, 14, -3), "torso": (0, 0, -8), "head": (0, 0, 4), "jaw": (0, 0, -20),
                           "wing_front_inner": (0, 0, 4), "wing_front_outer": (0, 0, 4), "wing_back": (0, 0, -4), "loincloth": (0, 0, 8)})
    hit = _add(SCY_BACK, {"pelvis": (-68, 26, -6), "torso": (0, 0, -10), "head": (0, 0, 6), "jaw": (0, 0, -22),   # the far wing up, off the hero
                          "wing_front_inner": (0, 0, 16), "wing_front_outer": (0, 0, 14), "wing_back": (0, 0, 30), "loincloth": (0, 0, 16)})
    low = _add(hit, {"pelvis": (2, 2, 1), "torso": (0, 0, 2), "jaw": (0, 0, 8), "loincloth": (0, 0, -6)})
    up = {"pelvis": (-38, 10, -1), "torso": (0, 0, -4), "head": (0, 0, 2), "jaw": (0, 0, -6), "loincloth": (0, 0, 4)}
    up.update(SCY_BACK)
    k_rear = _sting(rig, _aim(rig, _stepped(rig, rear, STANCE, 0.0, warn), (-50, -40), -120, warn), (474, 360), warn)
    k_peak = _sting(rig, _aim(rig, _stepped(rig, peak, STANCE, 0.0, warn), (-56, -46), -126, warn), (476, 358), warn)
    k_tremble = _sting(rig, _aim(rig, _stepped(rig, peak, STANCE, 0.0, warn), (-57, -47), -128, warn), (477, 356), warn)
    k_whip = _sting(rig, _aim(rig, _stepped(rig, whip, (STANCE + LUNGE) * 0.5, 16.0, warn), (-20, 60), -20, warn), (284, 310), warn, bend=-1.0)
    k_hit = _sting(rig, _aim(rig, _stepped(rig, hit, LUNGE, 0.0, warn), (-40, 96), 30, warn), (158, 598), warn, bend=-1.0)
    k_bounce = _sting(rig, _aim(rig, _stepped(rig, hit, LUNGE, 0.0, warn), (-40, 96), 30, warn), (156, 588), warn, bend=-1.0)
    k_low = _sting(rig, _aim(rig, _stepped(rig, low, LUNGE, 0.0, warn), (-34, 98), 24, warn), (158, 598), warn, bend=-1.0)
    # the way home: the tail cannot be dragged back under him (it would go through the floor), so it whips back up over his head the way
    # it came and settles behind him
    k_lift = _sting(rig, _aim(rig, _stepped(rig, up, LUNGE, 0.0, warn), (-10, 96), 0, warn), (280, 318), warn, bend=-1.0)
    # then he steps home (the lunge's foot lifted on the way, so the feet do not slide back) and the tail settles behind him
    k_home = _sting(rig, _stepped(rig, _add(up, {"pelvis": (14, -2, 0)}), LUNGE * 0.45, 22.0, warn), (430, 340), warn)
    k_settle = _sting(rig, _planted(rig, _add(up, {"pelvis": (30, -4, 1)}), warn), (512, 446), warn)
    k_mid = _keep_up(rig, dict(_planted(rig, {"pelvis": (-4, 4, 0)}, warn), **SCY_MID), None, FLOOR - 6)   # the scythe home the same way
    k_via = _keep_up(rig, dict(_planted(rig, {"pelvis": (-2, 2, 0)}, warn), **SCY_VIA), None, FLOOR - 6)
    out = _clip2(rig, [(0.0, k_from, "s", {"eyes": 0.8, "tailrim": 0.0}, None), (0.24, k_rear, "o", {"eyes": 1.0, "tailrim": 1.0}, None),
                       (0.36, k_peak, "o", {"eyes": 1.0}, None), (0.46, k_tremble, "s", {"whip": 1.0}, None), (0.50, k_whip, "i", {}, None),
                       (HIT3, k_hit, "l", {"slam": 1.0}, None), (0.58, k_bounce, "o", {"whip": 0.0}, None),
                       (0.66, k_hit, "s", {"slam": 0.0, "eyes": 0.9}, None), (0.92, k_low, "s", {"eyes": 0.7, "tailrim": 0.0}, None),
                       (1.10, k_lift, "s", {}, None), (1.18, k_home, "s", {}, None), (1.26, k_settle, "o", {"eyes": 0.4}, None),
                       (1.32, k_mid, "s", {}, None), (1.39, k_via, "s", {}, None), (1.45, {}, "s", {"eyes": 0.0}, None)], 1.45, HIT3, warn)
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    c1, end1 = rake(rig, warn)
    c2, end2 = lash(rig, end1, warn)
    c3 = slam(rig, end2, warn)
    for c in (c2, c3):   # build_veyrath.py merges only smears, bursts and fx_points from META: the clips carry the tail's rim themselves
        c["rims"] = META["rims"]
    return {"atk_rend_1": c1, "atk_rend_2": c2, "atk_rend_3": c3}
