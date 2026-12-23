"""Vaelor's reworked clips are written as whole-body specs at a few moments; this solves them at every frame (60 fps), so the soles never slide and
the point of the greatsword can stay stuck in the floor. slim_rig drops the keys a straight line gives anyway.

A spec (all optional): pel (x, y, rot) of the pelvis; tor, head rotations (- = towards the hero); hand (x, y) of the sword hand from its rest place;
bw the blade's world rotation from rest (0 = down-left as drawn, -53 = straight down, +37 = level towards the hero, +127 = straight up);
tip (x, y) = the point of the blade held at this place of the rig instead of `hand`; fa (upper, fore, hand) of the free arm; cape, loin;
claw (x, y, rot) + cw 0..1: the free hand's joint carried to this place of the rig, the hand turned to this world angle (the shoulder plate stays up);
lf / rf (x, y, rot): the hero-side / the far foot from its rest place (y up is negative); rb = +1 folds the far knee towards the hero (kneeling)."""
import math

import vaelor_pose as vp
from vaelor_moves import SWORD_TIP, _keep_up

FPS = 60.0
ZERO = {"pel": (0.0, 0.0, 0.0), "tor": 0.0, "head": 0.0, "hand": (0.0, 0.0), "bw": 0.0, "fa": (0.0, 0.0, 0.0), "cape": 0.0, "loin": 0.0,
        "lf": (0.0, 0.0, 0.0), "rf": (0.0, 0.0, 0.0), "pau": 0.0, "claw": (440.0, 408.0, 0.0), "cw": 0.0}
FREE = ("arm_front_upper", "arm_front_forearm", "hand_front")
UP, FORE, SWORD = "arm_back_upper", "arm_back_forearm", "sword"
EASE = {"l": lambda u: u, "s": lambda u: u * u * (3 - 2 * u), "i": lambda u: u * u * u, "o": lambda u: 1 - (1 - u) ** 3}


def _turn(v: tuple, a: float) -> tuple:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def _mix(a, b, u: float):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def _hand_of(rig, spec: dict) -> tuple:
    """Where the hand has to be for the blade's point to sit at spec["tip"]."""
    v = _turn(SWORD_TIP, spec.get("bw", 0.0))
    return spec["tip"][0] - v[0] - rig.pivot[SWORD][0], spec["tip"][1] - v[1] - rig.pivot[SWORD][1]


def _leg(rig, pose: dict, side: str, off: tuple, bend: float, warn: list) -> None:
    th, sh, ft = vp.LEGS[side]
    hx, hy, par = rig.world(dict(pose, **{th: (0, 0, 0)}), th)
    ax, ay = rig.pivot[ft][0] + off[0], rig.pivot[ft][1] + off[1]
    v1 = (rig.pivot[sh][0] - rig.pivot[th][0], rig.pivot[sh][1] - rig.pivot[th][1])
    v2 = (rig.pivot[ft][0] - rig.pivot[sh][0], rig.pivot[ft][1] - rig.pivot[sh][1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2)
    d, heel = math.dist((hx, hy), (ax, ay)), 0.0
    if d > l1 + l2 - 0.4:   # too far behind: the heel comes up, the toes stay
        reach = l1 + l2 - 0.4
        if abs(ax - hx) < reach * 0.97:
            y = hy + math.sqrt(reach * reach - (ax - hx) ** 2)
            heel, ay = ay - y, y
            if heel > 40: warn.append("%s heel %.0f" % (side, heel))
        else: warn.append("%s leg short %.0f" % (side, d - reach))
        d = reach
    d = max(d, abs(l1 - l2) + 0.4)
    base = math.atan2(ay - hy, ax - hx)
    a1 = base + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    kx, ky = hx + l1 * math.cos(a1), hy + l1 * math.sin(a1)
    a2 = math.atan2(ay - ky, ax - kx)
    r1 = math.degrees(a1 - math.atan2(v1[1], v1[0])) - par
    r2 = math.degrees(a2 - math.atan2(v2[1], v2[0])) - math.degrees(a1 - math.atan2(v1[1], v1[0]))
    pose[th], pose[sh] = (0.0, 0.0, vp._wrap(r1)), (0.0, 0.0, vp._wrap(r2))
    pose[ft] = (0.0, 0.0, vp._wrap(off[2] - heel * 0.5 - (par + r1 + r2)))


ROLL = (44.0, 10.0)


def _claw(rig, pose: dict, to: tuple, w: float) -> None:
    up, fo, ha = FREE
    own = rig.world(pose, ha)
    x, y = own[0] + (to[0] - own[0]) * w, own[1] + (to[1] - own[1]) * w
    ang = vp._wrap(own[2]) + (to[2] - vp._wrap(own[2])) * w
    roll = (-ROLL[0] * w, -ROLL[1] * w)        # the shoulder rolls forward behind the claw
    sx, sy, par = rig.world(dict(pose, **{up: (*roll, 0)}), up)
    v1 = (rig.pivot[fo][0] - rig.pivot[up][0], rig.pivot[fo][1] - rig.pivot[up][1])
    v2 = (rig.pivot[ha][0] - rig.pivot[fo][0], rig.pivot[ha][1] - rig.pivot[fo][1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2)
    d = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.4, math.dist((sx, sy), (x, y))))
    base = math.atan2(y - sy, x - sx)
    a1 = base - math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
    a2 = math.atan2(sy + d * math.sin(base) - ey, sx + d * math.cos(base) - ex)
    w1, w2 = math.degrees(a1 - math.atan2(v1[1], v1[0])), math.degrees(a2 - math.atan2(v2[1], v2[0]))
    r = vp._wrap(w1 - par)
    if r < -100: r += 360       # it goes up through the front
    pose[up], pose[fo], pose[ha] = (*roll, r), (0, 0, vp._wrap(w2 - w1)), (0, 0, vp._wrap(ang - w2))
    pose["pauldron_front"] = (0, 0, pose["pauldron_front"][2] - r * 0.86 * w)


def solve(rig, s: dict, warn: list, free: bool = True) -> dict:
    s = dict(ZERO, **s)
    if "tip" in s: s["hand"] = _hand_of(rig, s)
    pose = {"pelvis": s["pel"], "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"]), "cape": (0, 0, s["cape"]), "loincloth": (0, 0, s["loin"]),
            "arm_front_upper": (0, 0, s["fa"][0]), "arm_front_forearm": (0, 0, s["fa"][1]), "hand_front": (0, 0, s["fa"][2]), "pauldron_front": (0, 0, s["pau"])}
    if s["cw"] > 0.001: _claw(rig, pose, s["claw"], s["cw"])
    sx, sy, par = rig.world(dict(pose, **{UP: (0, 0, 0)}), UP)
    hx, hy = rig.pivot[SWORD][0] + s["hand"][0], rig.pivot[SWORD][1] + s["hand"][1]
    v1 = (rig.pivot[FORE][0] - rig.pivot[UP][0], rig.pivot[FORE][1] - rig.pivot[UP][1])
    v2 = (rig.pivot[SWORD][0] - rig.pivot[FORE][0], rig.pivot[SWORD][1] - rig.pivot[FORE][1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2)
    d = math.dist((sx, sy), (hx, hy))
    if d > l1 + l2 + 7: warn.append("arm short %.0f" % (d - l1 - l2))
    d = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.4, d))
    base = math.atan2(hy - sy, hx - sx)
    a1 = base - s.get("elbow", -1.0) * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
    a2 = math.atan2(sy + d * math.sin(base) - ey, sx + d * math.cos(base) - ex)
    w1 = math.degrees(a1 - math.atan2(v1[1], v1[0])); w2 = math.degrees(a2 - math.atan2(v2[1], v2[0]))
    pose[UP], pose[FORE] = (0, 0, vp._wrap(w1 - par)), (0, 0, vp._wrap(w2 - w1))
    pose[SWORD] = (0, 0, vp._wrap(s["bw"] - w2))
    if free: _keep_up(rig, pose)
    _lift(rig, pose, "cape", -1.0)
    _lift(rig, pose, "loincloth", 1.0)
    _leg(rig, pose, "back", s["lf"], 1.0 if _side(rig, "back") else -1.0, warn)
    _leg(rig, pose, "front", s["rf"], s.get("rb", 1.0 if _side(rig, "front") else -1.0), warn)
    return pose


def _lift(rig, pose: dict, part: str, way: float) -> None:
    """Cloth lies on the floor instead of hanging through it: turned up until it clears (way: the side it folds to)."""
    r = pose[part][2]
    for k in range(120):
        q = dict(pose, **{part: (0, 0, r + way * k * 0.75)})
        if rig.lowest(q, part) <= 604.0: break
    pose[part] = q[part]


def _side(rig, side: str) -> bool:
    th, sh, ft = (rig.pivot[n] for n in vp.LEGS[side])
    return (ft[0] - th[0]) * (sh[1] - th[1]) - (ft[1] - th[1]) * (sh[0] - th[0]) >= 0


def at(rig, keys: list, t: float) -> tuple:
    """(the spec at time t, whether the blade is free). keys: [(t, spec, ease into it)]."""
    if t <= keys[0][0]: a = b = keys[0]; u = 0.0
    elif t >= keys[-1][0]: a = b = keys[-1]; u = 0.0
    else:
        i = next(i for i in range(1, len(keys)) if keys[i][0] >= t)
        a, b = keys[i - 1], keys[i]
        u = EASE[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0]))
    A, B = dict(ZERO, **a[1]), dict(ZERO, **b[1])
    out = {}
    stuck = "tip" in A and "tip" in B
    if not stuck:
        for s in (A, B):
            if "tip" in s: s["hand"] = _hand_of(rig, s); s.pop("tip")
    for k in A:
        if k in ("rb", "elbow"): continue
        if k in B: out[k] = _mix(A[k], B[k], u)
    for k in ("rb", "elbow"):
        v = A.get(k) if u < 1 and k in A else B.get(k)
        if k in B and k not in A and u > 0: v = B[k]
        if v is not None: out[k] = v
    return out, not stuck


def clip(rig, name: str, keys: list, fx: dict, loop: bool = False, hit: float = None, nxt: str = "", tweak=None, swap: list = (), **extra) -> dict:
    """swap: [(from, to, part, [(t, world angle)])]: a drawn hand (vaelor_hand.py) shown in place of hand_front. tweak(t, spec) may change the spec of a frame (steps, a shiver)."""
    end, n = keys[-1][0], int(round(keys[-1][0] * FPS))
    warn: list = []
    ts = [end * i / n for i in range(n + 1)]
    poses = []
    for t in ts:
        s, free = at(rig, keys, t)
        if tweak: s = tweak(t, s) or s
        poses.append(solve(rig, s, warn, free))
    for k in sorted(set(w.rsplit(" ", 1)[0] for w in warn)):
        print("WARN", name, k, "up to", max(float(w.rsplit(" ", 1)[1]) for w in warn if w.startswith(k)))
    shown = {}
    for a, b, part, turn in swap:
        for t, q in zip(ts, poses):
            if a <= t < b:
                g = next((_mix(g0, g1, (t - t0) / (t1 - t0)) for (t0, g0), (t1, g1) in zip(turn, turn[1:]) if t0 <= t <= t1), turn[-1][1] if t > turn[0][0] else turn[0][1])
                q[part] = (0, 0, vp._wrap(g - rig.world(q, FREE[1])[2]))
                shown[t] = part
    drawn = {s[2] for s in swap}
    tr = []
    for p in rig.parts:
        ks, prev = [], 0.0
        for t, q in zip(ts, poses):
            dx, dy, r = q.get(p, (0, 0, 0))
            r = prev + vp._wrap(r - prev); prev = r
            on = 1
            if swap and (p == FREE[2] or p in drawn): on = int(shown.get(t, FREE[2]) == p)
            if ks and ks[-1][4] != on: ks.append([round(t - 0.001, 4), *ks[-1][1:4], ks[-1][4], ks[-1][5], "l"])
            ks.append([round(t, 4), round(dx, 2), round(dy, 2), round(r, 2), on, on, "l"])
        if p in drawn or any(abs(v) > 0.01 for k in ks for v in k[1:4]): tr.append({"part": p, "keys": ks})
    out = {"duration": round(end, 4), "loop": loop, "tracks": tr, "fx": fx, **extra}
    if hit is not None: out["hit"] = hit
    if nxt: out["next"] = nxt
    return out


def pulse(end: float, *spans) -> list:
    """An fx param that is 1 in each (from, to)."""
    out = [[0.0, 0.0, "l"]]
    for a, b in spans:
        if a > 0.002: out += [[round(a - 0.001, 4), 0.0, "l"]]
        else: out = []
        out += [[round(a, 4), 1.0, "l"], [round(b, 4), 1.0, "l"]]
        if b < end - 0.002: out += [[round(b + 0.001, 4), 0.0, "l"]]
    if out[-1][0] < end: out.append([end, out[-1][1], "l"])
    return out
