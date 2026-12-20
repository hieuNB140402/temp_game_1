"""Shared helpers for Vaelor's attack clips (the skills themselves live in rig/tools/wip/skill<N>.py, built in with VAELOR_EXTRA).
Same language as Veyrath's (art_src/enemy_veyrath/rig/tools/veyrath_moves.py, the approved model): pose dicts {part: (dx, dy, rot)}
absolute from rest in parent space, keys (t, pose, ease, fx) with ease s / i / o / l, every clip with "hit" (s, when its blow lands).

Rig px: 4 rig px = 1 art px; the ground is y 600 (the soles' last row ends at 604); he faces left (the hero's side); the greatsword is in
the hero-side hand (arm_back_upper > arm_back_forearm > sword; the grip is the sword joint, the blade runs down-left to the tip).
"""

import vaelor_pose as vp

SWORD_TIP = (-168.0, 128.0)   # the blade's tip in sword-joint space (art (5, 106) from the grip at (47, 74), x4)
STEP = 40.0                   # a usual step toward the hero (rig px)
REAR = 0.4                    # the rear foot follows a step by this share of it


def _stepped(rig: vp.Rig, pose: dict, step: float, lift: float, warn: list) -> dict:
    """Both feet planted, the hero-side (back) foot moved `step` px forward and lifted `lift` px; the other follows REAR of it."""
    pose = {n: v for n, v in pose.items() if not n.startswith("leg_")}
    ax, ay = rig.pivot["leg_back_foot"]
    rig.plant(pose, "back", ankle=(ax - step, ay - lift), foot_rot=-6.0 if lift > 0 else 0.0, warn=warn)
    bx, by = rig.pivot["leg_front_foot"]
    rig.plant(pose, "front", ankle=(bx - step * REAR, by), warn=warn)
    return pose


def _keep_up(rig: vp.Rig, pose: dict, warn: list = None, y: float = 603.0) -> dict:
    """Turn the sword at the grip by the least amount that keeps every pixel of it above the floor line y."""
    base = pose.get("sword", (0.0, 0.0, 0.0))

    def low(r: float) -> float:
        return rig.lowest(dict(pose, sword=(base[0], base[1], r)), "sword")
    if low(base[2]) <= y:
        return pose
    for k in range(1, 900):
        for r in (base[2] + k * 0.1, base[2] - k * 0.1):
            if low(r) <= y:
                pose["sword"] = (base[0], base[1], round(r, 2))
                if warn is not None and k > 60:
                    warn.append("sword turned %.1f deg to stay above the floor" % (r - base[2]))
                return pose
    return pose


def _tip_down(rig: vp.Rig, pose: dict, warn: list, y: float = 598.0, span: float = 35.0) -> dict:
    """Turn the sword (at most `span` deg either way) until the blade's tip touches the floor line y; then nothing of it goes lower."""
    base = pose.get("sword", (0.0, 0.0, 0.0))
    for k in range(0, int(span * 10)):
        for r in (base[2] + k * 0.1, base[2] - k * 0.1):
            if abs(rig.point(dict(pose, sword=(base[0], base[1], r)), "sword", SWORD_TIP)[1] - y) < 0.6:
                pose["sword"] = (base[0], base[1], round(r, 2))
                return _keep_up(rig, pose, warn)
    warn.append("sword tip cannot reach the floor within %d deg" % span)
    return _keep_up(rig, pose, warn)


def _clip(rig: vp.Rig, keys: list, dur: float, hit: float) -> dict:
    """keys: [(t, pose, ease, fx)]; fx = {param: value} at that key (params missing from a key hold their last value)."""
    tracks = vp.tracks([(t, p, e) for t, p, e, _ in keys], list(rig.parts))
    params = sorted({k for *_, fx in keys for k in fx})
    fx, last = {}, {}
    for t, _p, e, f in keys:
        for k in params:
            last[k] = f.get(k, last.get(k, 0.0))
            fx.setdefault(k, []).append([round(t, 3), last[k], e])
    out = {"duration": dur, "loop": False, "tracks": tracks, "fx": fx}
    if hit is not None:
        out["hit"] = hit
    return out
