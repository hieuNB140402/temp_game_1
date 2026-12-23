"""Veyrath's reworked clips are written as whole-body specs at a few moments; this solves them at every frame (60 fps), so planted soles never slide and the
point of the scythe can stay hooked in the floor.

A spec (all optional): pel (x, y, rot) of the pelvis; tor, head rotations (- = towards the hero), jaw (- opens); hand (x, y) of the scythe hand from its rest
place; bw the scythe's world rotation from rest (0 = the blade hangs as drawn, + = clockwise: the blade rises towards the hero's side and over);
arm (x, y) = the hand from the shoulder instead of `hand` (the arm is 89 long);
tip (x, y) = the point of the blade held at this place of the rig instead of `hand`; elbow -1 / +1 the way it folds; fa (upper, fore, hand) of the free arm;
claw (x, y, rot) + cw 0..1: the free hand's joint carried to this place, turned to this world angle; wing = how far both wings are lifted (deg), wt = the outer
half's extra; tail (base, tip) world rotations (- lifts); loin; lf / rf (x, y, rot): the hero-side / the near foot from its rest place (y up is negative);
rb / lb = +1 folds that knee towards the hero (kneeling, flying); whip: the drawn tail's curve (veyrath_tail.py), in every key of a clip that shows it."""
import math

import veyrath_pose as vp
import veyrath_tail as vt

FPS = 60.0
ZERO = {"pel": (0.0, 0.0, 0.0), "tor": 0.0, "head": 0.0, "jaw": 0.0, "hand": (0.0, 0.0), "bw": 0.0, "fa": (0.0, 0.0, 0.0), "wing": 0.0, "wt": 0.0, "tail": (0.0, 0.0),
        "loin": 0.0, "lf": (0.0, 0.0, 0.0), "rf": (0.0, 0.0, 0.0), "claw": (410.0, 400.0, 0.0), "cw": 0.0}
UP, FORE, HAND = "arm_back_upper", "arm_back_forearm", "hand_back"     # the scythe turns with this hand
FREE = ("arm_front_upper", "arm_front_forearm", "hand_front")
TIP = (-82.0, 126.0)                                                   # the blade's point from the hand's joint
FLOOR = 604.0
EASE = {"l": lambda u: u, "s": lambda u: u * u * (3 - 2 * u), "i": lambda u: u * u * u, "o": lambda u: 1 - (1 - u) ** 3}


def turn(v: tuple, a: float) -> tuple:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def _mix(a, b, u: float):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def _hand_of(rig, spec: dict) -> tuple:
    v = turn(TIP, spec.get("bw", 0.0))
    return spec["tip"][0] - v[0] - rig.pivot[HAND][0], spec["tip"][1] - v[1] - rig.pivot[HAND][1]


def _shoulder(rig, s: dict) -> tuple:
    q = dict(ZERO, **s)
    return rig.world({"pelvis": q["pel"], "torso": (0, 0, q["tor"])}, UP)[:2]


def _as(rig, s: dict, kind: str) -> None:
    """The hand's place told another way: "hand" (from its rest place) or "arm" (from the shoulder)."""
    if "tip" in s: s["hand"] = _hand_of(rig, s); s.pop("tip")
    x, y = _shoulder(rig, s)
    if kind == "arm" and "arm" not in s: s["arm"] = (rig.pivot[HAND][0] + s["hand"][0] - x, rig.pivot[HAND][1] + s["hand"][1] - y)
    if kind == "hand" and "arm" in s: s["hand"] = (x + s["arm"][0] - rig.pivot[HAND][0], y + s["arm"][1] - rig.pivot[HAND][1]); s.pop("arm")


def _two(p0: tuple, to: tuple, l1: float, l2: float, side: float) -> tuple:
    """Two bones from p0 to `to`: (angle of the first, angle of the second, how far it falls short)."""
    d = math.dist(p0, to)
    e = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.4, d))
    base = math.atan2(to[1] - p0[1], to[0] - p0[0])
    a1 = base + side * math.acos(max(-1.0, min(1.0, (l1 * l1 + e * e - l2 * l2) / (2 * l1 * e))))
    x, y = p0[0] + l1 * math.cos(a1), p0[1] + l1 * math.sin(a1)
    return a1, math.atan2(p0[1] + e * math.sin(base) - y, p0[0] + e * math.cos(base) - x), d - l1 - l2


def _bone(rig, a: str, b: str) -> tuple:
    v = (rig.pivot[b][0] - rig.pivot[a][0], rig.pivot[b][1] - rig.pivot[a][1])
    return math.hypot(*v), math.atan2(v[1], v[0])


def _leg(rig, pose: dict, side: str, off: tuple, bend: float, warn: list) -> None:
    th, sh, ft = vp.LEGS[side]
    hx, hy, par = rig.world(dict(pose, **{th: (0, 0, 0)}), th)
    ax, ay = rig.pivot[ft][0] + off[0], rig.pivot[ft][1] + off[1]
    (l1, r1), (l2, r2) = _bone(rig, th, sh), _bone(rig, sh, ft)
    d, heel = math.dist((hx, hy), (ax, ay)), 0.0
    if d > l1 + l2 - 0.4 and off[1] > -4:      # too far: the heel comes up, the toes stay
        reach = l1 + l2 - 0.4
        if abs(ax - hx) < reach * 0.97:
            y = hy + math.sqrt(reach * reach - (ax - hx) ** 2)
            heel, ay = ay - y, y
            if heel > 26: warn.append("%s heel %.0f" % (side, heel))
        else: warn.append("%s leg short %.0f" % (side, d - reach))
    a1, a2, _ = _two((hx, hy), (ax, ay), l1, l2, bend)
    w1, w2 = math.degrees(a1 - r1), math.degrees(a2 - r2)
    pose[th], pose[sh] = (0.0, 0.0, vp._wrap(w1 - par)), (0.0, 0.0, vp._wrap(w2 - w1))
    pose[ft] = (0.0, 0.0, vp._wrap(off[2] - heel * 0.5 - w2))


def _side(rig, side: str) -> float:
    th, sh, ft = (rig.pivot[n] for n in vp.LEGS[side])
    return 1.0 if (ft[0] - th[0]) * (sh[1] - th[1]) - (ft[1] - th[1]) * (sh[0] - th[0]) >= 0 else -1.0


def _clear(rig, pose: dict, part: str, way: float) -> None:
    """Cloth, a tail or a wing lies on the floor instead of hanging through it: turned until it clears (way: the side it folds to)."""
    x, y, r = pose[part]
    for k in range(140):
        q = dict(pose, **{part: (x, y, r + way * k * 0.75)})
        if rig.lowest(q, part) <= FLOOR: break
    pose[part] = q[part]


def solve(rig, s: dict, warn: list) -> dict:
    s = dict(ZERO, **s)
    if "tip" in s: s["hand"] = _hand_of(rig, s)
    elif "arm" in s: _as(rig, s, "hand")
    w, wt = s["wing"], s["wt"]
    pose = {"pelvis": s["pel"], "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"]), "jaw": (0, 0, s["jaw"]), "loincloth": (0, 0, s["loin"]),
            "wing_front_inner": (0, 0, -w), "wing_front_outer": (0, 0, -w * 0.45 - wt), "wing_back": (0, 0, w * 0.95 + wt * 0.4),
            FREE[0]: (0, 0, s["fa"][0]), FREE[1]: (0, 0, s["fa"][1]), FREE[2]: (0, 0, s["fa"][2])}
    pose["tail_base"] = (0, 0, s["tail"][0] - s["pel"][2])
    pose["tail_tip"] = (0, 0, s["tail"][1] - s["tail"][0])
    if s["cw"] > 0.001:
        own = rig.world(pose, FREE[2])
        to = (own[0] + (s["claw"][0] - own[0]) * s["cw"], own[1] + (s["claw"][1] - own[1]) * s["cw"])
        ang = vp._wrap(own[2]) + (s["claw"][2] - vp._wrap(own[2])) * s["cw"]
        sx, sy, par = rig.world(dict(pose, **{FREE[0]: (0, 0, 0)}), FREE[0])
        (l1, r1), (l2, r2) = _bone(rig, FREE[0], FREE[1]), _bone(rig, FREE[1], FREE[2])
        a1, a2, short = _two((sx, sy), to, l1, l2, s.get("cside", -1.0))
        if short > 7: warn.append("claw short %.0f" % short)
        w1, w2 = math.degrees(a1 - r1), math.degrees(a2 - r2)
        pose[FREE[0]], pose[FREE[1]], pose[FREE[2]] = (0, 0, vp._wrap(w1 - par)), (0, 0, vp._wrap(w2 - w1)), (0, 0, vp._wrap(ang - w2))
    sx, sy, par = rig.world(dict(pose, **{UP: (0, 0, 0)}), UP)
    (l1, r1), (l2, r2) = _bone(rig, UP, FORE), _bone(rig, FORE, HAND)
    a1, a2, short = _two((sx, sy), (rig.pivot[HAND][0] + s["hand"][0], rig.pivot[HAND][1] + s["hand"][1]), l1, l2, s.get("elbow", 1.0 if _elbow(rig) else -1.0))
    if short > 7: warn.append("arm short %.0f" % short)
    w1, w2 = math.degrees(a1 - r1), math.degrees(a2 - r2)
    pose[UP], pose[FORE], pose[HAND] = (0, 0, vp._wrap(w1 - par)), (0, 0, vp._wrap(w2 - w1)), (0, 0, vp._wrap(s["bw"] - w2))
    _clear(rig, pose, "loincloth", 1.0)
    _clear(rig, pose, "tail_base", -1.0); _clear(rig, pose, "tail_tip", -1.0)
    _clear(rig, pose, "wing_front_outer", -1.0)
    for side, key, bend in (("back", "lf", "lb"), ("front", "rf", "rb")):
        off = s[key]
        for _ in range(4):      # a turned foot or a kneeling shin rests ON the stones
            _leg(rig, pose, side, off, s.get(bend, _side(rig, side)), warn)
            deep = max(rig.lowest(pose, n) for n in vp.LEGS[side][1:]) - FLOOR
            if deep <= 0.5: break
            off = (off[0], off[1] - deep, off[2])
    if "whip" in s: pose.update(vt.lay(rig.world(pose, "tail_base")[:2], s["whip"], (340.0, 600.0)))
    return pose


def _elbow(rig) -> bool:
    a, b, c = (rig.pivot[n] for n in (UP, FORE, HAND))
    return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0]) >= 0


def at(rig, keys: list, t: float) -> dict:
    """The spec at time t. keys: [(t, spec, ease into it)]. The point stays stuck only between two keys that both name `tip`."""
    if t <= keys[0][0]: a = b = keys[0]; u = 0.0
    elif t >= keys[-1][0]: a = b = keys[-1]; u = 0.0
    else:
        i = next(i for i in range(1, len(keys)) if keys[i][0] >= t)
        a, b = keys[i - 1], keys[i]
        u = EASE[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0]))
    A, B = dict(ZERO, **a[1]), dict(ZERO, **b[1])
    if not ("tip" in A and "tip" in B):
        for s in (A, B): _as(rig, s, "arm" if "arm" in A or "arm" in B else "hand")
    out = {k: _mix(A[k], B[k], u) for k in A if k in B and k not in ("rb", "lb", "elbow", "cside")}
    for k in ("rb", "lb", "elbow", "cside"):
        v = B[k] if k in B and (k not in A or u >= 1) and u > 0 else A.get(k)
        if v is not None: out[k] = v
    return out


def clip(rig, name: str, keys: list, fx: dict, loop: bool = False, hit: float = None, nxt: str = "", tweak=None, swap: list = (), whip: tuple = None, **extra) -> dict:
    """tweak(t, spec) may change the spec of a frame (steps, a shiver). swap: [(from, to, drawn part shown in place of hand_front, [(t, its world angle)])].
    whip (from, to): the drawn tail is shown in place of the kit's."""
    end, n = keys[-1][0], int(round(keys[-1][0] * FPS))
    warn: list = []
    ts = [end * i / n for i in range(n + 1)]
    poses = []
    for t in ts:
        s = at(rig, keys, t)
        if tweak: s = tweak(t, s) or s
        poses.append(solve(rig, s, warn))
    for k in sorted(set(w.rsplit(" ", 1)[0] for w in warn)):
        print("WARN", name, k, "up to", max(float(w.rsplit(" ", 1)[1]) for w in warn if w.startswith(k)))
    shown = {t: part for a, b, part, _ in swap for t in ts if a <= t < b}
    for a, b, part, turns in swap:
        for t, q in zip(ts, poses):
            if a <= t < b: q[part] = (0, 0, vp._wrap(_between(turns, t) - rig.world(q, FREE[1])[2]))
    drawn = {s[2] for s in swap}
    tr = []
    for p in rig.parts:
        ks, prev = [], 0.0
        for t, q in zip(ts, poses):
            dx, dy, r = q.get(p, (0, 0, 0))
            r = prev + vp._wrap(r - prev); prev = r
            on = int(shown.get(t, FREE[2]) == p) if swap and (p == FREE[2] or p in drawn) else 1
            if whip and (p in vt.NAMES or p in vt.TAIL): on = int((whip[0] <= t < whip[1]) == (p in vt.NAMES))
            if ks and ks[-1][4] != on: ks.append([round(t - 0.001, 4), *ks[-1][1:4], ks[-1][4], ks[-1][5], "l"])
            ks.append([round(t, 4), round(dx, 2), round(dy, 2), round(r, 2), on, on, "l"])
        if p in vt.NAMES and not whip or p in ("claw_up", "claw_hit") and p not in drawn: continue
        if p in drawn or whip and p in vt.NAMES + list(vt.TAIL) or any(abs(v) > 0.01 for k in ks for v in k[1:4]): tr.append({"part": p, "keys": _slim(ks)})
    out = {"duration": round(end, 4), "loop": loop, "tracks": tr, "fx": fx, **extra}
    if hit is not None: out["hit"] = hit
    if nxt: out["next"] = nxt
    return out


def _between(ks: list, t: float) -> float:
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t <= b: return u + (v - u) * max(0.0, min(1.0, (t - a) / max(1e-6, b - a)))
    return ks[-1][1]


def _slim(ks: list) -> list:
    """Drops the keys a straight line gives anyway (0.12 px, 0.12 deg)."""
    out, i = [ks[0]], 0
    while i < len(ks) - 1:
        j = i + 1
        while j + 1 < len(ks) and ks[j + 1][4] == ks[i][4] and all(
                abs(ks[i][c] + (ks[j + 1][c] - ks[i][c]) * (ks[m][0] - ks[i][0]) / (ks[j + 1][0] - ks[i][0]) - ks[m][c]) < 0.12 for m in range(i + 1, j + 1) for c in (1, 2, 3)): j += 1
        out.append(ks[j]); i = j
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
