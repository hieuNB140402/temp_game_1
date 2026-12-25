"""Malvok's rig clips, authored as poses and solved into CutoutRig keyframe tracks.
A pose key names where things go, not how each block rotates:
  pel (dx, dy, rot)   pelvis offset / rotation (the root of the body; the feet stay planted by IK); rot is forward-positive
  tor, head           local rotations, forward-positive (+ leans toward the hero / nods down); tor_d (dx, dy) shifts the torso
  jaw, cape, loin, sp local rotations (deg, clockwise + on screen: a negative jaw opens the mouth, a negative cape flings it up and back)
  fw (dx, dy)         front wrist target, offset from its rest place in the torso's frame (IK through upper arm and forearm)
  fwa (x, y)          or an absolute wrist target in canvas px
  bw                  the cleaver's world angle, as a change from rest (it is rigid in the fist)
  ab (u, f, c)        back arm local rotations (upper, forearm, claw)
  ff / bf (dx, dy)    front / back ankle offset from rest in canvas px (default planted); ffr / bfr foot world rotation
  tail (b, m, t)      tail local rotations
  root (dx, dy)       whole-rig offset
  spin                the whole rig's x scale about the feet: 1 faces the hero, -1 has turned his back on it (a spin passes 0)
  fx {param: value}   FX parameters at this key (trail, impact, smoke, fade, eyes)
Keys: (t, pose) or (t, pose, ease). Rotation is clockwise-positive like Godot; Malvok faces left, so forward is -x."""
import math

FWD = -1.0   # tor, head and the pelvis rotation are authored forward-positive (a lean toward the hero); Malvok faces left, so that is CCW
ARM = ("arm_front", "fore_front", "claw_front")
LEGS = {"front": ("thigh_front", "shin_front", "foot_front"), "back": ("thigh_back", "shin_back", "foot_back")}
BACK_ARM = ("arm_back", "fore_back", "claw_back")
TAIL = ("tail_base", "tail_mid", "tail_tip")


def _rot(v, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _len(v):
    return math.hypot(v[0], v[1])


class Rig:
    def __init__(self, parts: dict, tip=(0.0, 0.0)):
        self.parts = parts
        self.tip = tuple(tip)   # cleaver tip relative to the grip (cleaver joint), rig px at rest
        self.piv = {n: tuple(p["pivot"]) for n, p in parts.items()}
        self.parent = {n: p["parent"] for n, p in parts.items()}
        self.off = {n: _sub(self.piv[n], self.piv[self.parent[n]]) if self.parent[n] else self.piv[n] for n in parts}

    def fk(self, local: dict, root=(0.0, 0.0)) -> dict:
        """local: {part: [dx, dy, rot]} -> {part: (world pos, world angle)}"""
        out = {}

        def get(n):
            if n in out:
                return out[n]
            d = local.get(n, [0.0, 0.0, 0.0])
            par = self.parent[n]
            if not par:
                pos = _add(_add(self.off[n], (d[0], d[1])), root)
                ang = d[2]
            else:
                pp, pa = get(par)
                pos = _add(pp, _rot(_add(self.off[n], (d[0], d[1])), pa))
                ang = pa + d[2]
            out[n] = (pos, ang)
            return out[n]
        for n in self.parts:
            get(n)
        return out

    def ik(self, local: dict, chain, target, end_world_angle, root=(0.0, 0.0)):
        """Two-bone IK: set the local rotations of chain[0] and chain[1] so chain[2]'s pivot lands on target (the bend keeps its rest side),
        then chain[2]'s local rotation so its world angle is end_world_angle. Returns the reach error (0 when reachable)."""
        a, b, c = chain
        w = self.fk(local, root)
        pa_world_ang = w[self.parent[a]][1] if self.parent[a] else 0.0
        A = w[a][0]
        l1, l2 = _len(self.off[b]), _len(self.off[c])
        d = _sub(target, A)
        dist = _len(d)
        err = 0.0
        lo, hi = abs(l1 - l2) + 0.5, l1 + l2 - 0.5
        if dist > hi:
            err = dist - hi
            dist = hi
        if dist < lo:
            err = lo - dist
            dist = lo
        cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
        alpha = math.degrees(math.acos(cos_a))
        # rest bend side
        rb = self.off[b]
        rc = _add(rb, self.off[c])
        side = 1.0 if (rb[0] * rc[1] - rb[1] * rc[0]) < 0 else -1.0
        dir_ab = _ang(d) + side * alpha
        ab = (math.cos(math.radians(dir_ab)) * l1, math.sin(math.radians(dir_ab)) * l1)
        B = _add(A, ab)
        theta_a = dir_ab - _ang(self.off[b])
        T = _add(A, _rot(d, 0))
        T = _add(A, (d[0] / _len(d) * dist, d[1] / _len(d) * dist)) if _len(d) > 0 else target
        theta_b = _ang(_sub(T, B)) - _ang(self.off[c])
        da = local.get(a, [0, 0, 0])
        db = local.get(b, [0, 0, 0])
        dc = local.get(c, [0, 0, 0])
        local[a] = [da[0], da[1], theta_a - pa_world_ang]
        local[b] = [db[0], db[1], theta_b - theta_a]
        local[c] = [dc[0], dc[1], end_world_angle - theta_b]
        return err


K = 1.0                  # pose positions are authored at the 354 px scale; build(k=) scales them about the feet for a bigger rig
ANCHOR = (340.0, 600.0)


def _scaled(pose: dict) -> dict:
    if K == 1.0:
        return pose
    p = dict(pose)
    for key in ("tor_d", "fw", "ff", "bf", "root"):
        if key in p:
            p[key] = (p[key][0] * K, p[key][1] * K)
    for key in ("pel", "cl"):
        if key in p:
            p[key] = (p[key][0] * K, p[key][1] * K, p[key][2])
    for key in ("fwa", "tip", "bk"):
        if key in p:
            p[key] = (ANCHOR[0] + (p[key][0] - ANCHOR[0]) * K, ANCHOR[1] + (p[key][1] - ANCHOR[1]) * K)
    return p


def solve_pose(rig: Rig, pose: dict, warn: str = "") -> dict:
    pose = _scaled(pose)
    loc = {}
    pel = pose.get("pel", (0, 0, 0))
    loc["pelvis"] = [pel[0], pel[1], FWD * pel[2]]
    td = pose.get("tor_d", (0, 0))
    loc["torso"] = [td[0], td[1], FWD * pose.get("tor", 0.0)]
    loc["head"] = [0.0, 0.0, FWD * pose.get("head", 0.0)]
    for k, part in (("jaw", "jaw"), ("cape", "cape"), ("loin", "loincloth")):
        loc[part] = [0.0, 0.0, pose.get(k, 0.0)]
    for i, s in enumerate(("spine_0", "spine_1", "spine_2")):
        loc[s] = [0.0, 0.0, pose.get("sp", 0.0) * (1.0 + 0.3 * i)]
    for part, r in zip(BACK_ARM, pose.get("ab", (0, 0, 0))):
        loc[part] = [0.0, 0.0, r]
    for part, r in zip(TAIL, pose.get("tail", (0, 0, 0))):
        loc[part] = [0.0, 0.0, r]
    for h in ("tail_root", "gap_torso", "gap_pelvis"): loc[h] = [0.0, 0.0, 0.0, float(pose.get("troot" if h == "tail_root" else "gap", 0.0))]   # the full tail base of the kneel (malvok_clean.py)
    root = pose.get("root", (0, 0))
    # legs: ankles planted at rest + offset, feet keep their world angle (+ ffr / bfr); "bk" puts the back knee on a point instead
    # (a kneel: the thigh points at bk, the shin lies at world angle bka, the foot at bfr)
    for side, chain in LEGS.items():
        key = "ff" if side == "front" else "bf"
        if side == "back" and "bk" in pose:
            th, sh, ft = chain
            w = rig.fk(loc, root)
            hip, par_ang = w[th][0], w[rig.parent[th]][1]
            thigh_w = _ang(_sub(pose["bk"], hip)) - _ang(rig.off[sh])
            loc[th] = [0.0, 0.0, thigh_w - par_ang]
            shin_w = pose.get("bka", 0.0) - _ang(rig.off[ft])
            loc[sh] = [0.0, 0.0, shin_w - thigh_w]
            loc[ft] = [0.0, 0.0, pose.get("bfr", 0.0) - shin_w]
            continue
        off = pose.get(key, (0, 0))
        tgt = _add(_add(rig.piv[chain[2]], off), root)
        e = rig.ik(loc, chain, tgt, pose.get(key + "r", 0.0), root)
        if e > 1.5 and warn:
            print(f"WARN {warn}: {side} leg short by {e:.1f} px")
    # front arm: wrist target in the torso frame (or absolute), the cleaver at its world angle
    w = rig.fk(loc, root)
    tpos, tang = w["torso"]
    if "tip" in pose:   # put the cleaver's tip here (canvas px) at angle bw: wrist = tip - R(bw)(grip offset + tip offset)
        bw = pose.get("bw", 0.0)
        tgt = _sub(pose["tip"], _rot(_add(rig.off["cleaver"], rig.tip), bw))
    elif "fwa" in pose:
        tgt = pose["fwa"]
    else:
        rest_rel = _sub(rig.piv["claw_front"], rig.piv["torso"])
        tgt = _add(tpos, _rot(_add(rest_rel, pose.get("fw", (0, 0))), tang))
    e = rig.ik(loc, ARM, tgt, pose.get("bw", 0.0), root)
    if e > 1.5 and warn:
        print(f"WARN {warn}: arm short by {e:.1f} px")
    loc["cleaver"] = list(pose.get("cl", (0.0, 0.0, 0.0)))
    spin = float(pose.get("spin", 1.0))   # the root is the canvas origin: shift it so the flip turns him about his feet
    loc[""] = [root[0] + ANCHOR[0] * (1.0 - spin), root[1], 0.0, spin]
    return loc


BOUNDS = {}   # part -> (x0, y0, x1, y1) of its texture in rig px, relative to its pivot (filled by build)
GROUND = 600.0


def ground_check(rig: Rig, loc: dict, label: str):
    w = rig.fk(loc, tuple(loc.get("", [0, 0])[:2]))
    worst = []
    for n, (x0, y0, x1, y1) in BOUNDS.items():
        pos, ang = w[n]
        for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            y = _add(pos, _rot(c, ang))[1]
            if y > GROUND + 8:
                worst.append((round(y - GROUND), n))
    if worst:
        print("GROUND", label, sorted(set(worst), reverse=True)[:4])


def _lerp_loc(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n, v in b.items():
        p = list(a.get(n, [0.0, 0.0, 0.0])) + [1.0] * (4 - len(a.get(n, [0, 0, 0])))
        q = list(v) + [1.0] * (4 - len(v))
        q[2] = _unwrap(p[2], q[2])
        out[n] = [x + (y - x) * u for x, y in zip(p, q)]
    return out


def _unwrap(prev, cur):
    while cur - prev > 180:
        cur -= 360
    while cur - prev < -180:
        cur += 360
    return cur


def clip(rig: Rig, name: str, keys, duration: float, loop=False, waves=None, extra=None) -> dict:
    """keys: [(t, pose[, ease])]. Produces tracks for every part that moves, plus fx tracks."""
    solved = []
    for k in keys:
        t, pose = k[0], k[1]
        ease = k[2] if len(k) > 2 else "s"
        loc = solve_pose(rig, pose, f"{name}@{t}")
        ground_check(rig, loc, f"{name}@{t}")
        if solved and ease != "b":   # between keys the runtime lerps every local value: check the floor along the way too
            for u in (0.25, 0.5, 0.75):
                ground_check(rig, _lerp_loc(solved[-1][1], loc, u), f"{name}@{solved[-1][0]}~{t}")
        solved.append((t, loc, ease, pose.get("fx", {})))
    tracks = []
    parts = [""] + list(rig.parts) + ["gap_torso", "gap_pelvis"]
    for part in parts:
        seq = []
        prev = None
        for t, loc, ease, _ in solved:
            v = loc.get(part, [0.0, 0.0, 0.0])
            r = v[2] if prev is None else _unwrap(prev, v[2])
            prev = r
            sx = v[3] if len(v) > 3 else 1
            seq.append([round(t, 3), round(v[0], 2), round(v[1], 2), round(r, 2), round(sx, 3), 1, ease])
        if any(abs(s[1]) > 0.01 or abs(s[2]) > 0.01 or abs(s[3]) > 0.01 or abs(s[4] - 1) > 0.001 for s in seq) or (part in ("tail_root", "gap_torso", "gap_pelvis") and any(q[4] > 0 for q in seq)):
            tracks.append({"part": part, "keys": seq})
    for w in (waves or []):
        tracks.append(w)
    fx = {}
    names = sorted({p for _, _, _, f in solved for p in f})
    for p in names:
        last = 0.0
        ks = []
        for t, _, ease, f in solved:
            last = f.get(p, last)
            ks.append([round(t, 3), last, ease])
        fx[p] = ks
    a = {"duration": duration, "loop": loop, "tracks": tracks}
    if fx:
        a["fx"] = fx
    if extra:
        a.update(extra)
    return a


REST = {}


def tip_world(rig: Rig, pose: dict):
    w = rig.fk(solve_pose(rig, pose), pose.get("root", (0, 0)))
    gp, ga = w["cleaver"]
    return tuple(round(v, 1) for v in _add(gp, _rot(rig.tip, ga)))


def build(parts: dict, grid: int, tip=(0.0, 0.0), sizes=None, k: float = 1.0) -> dict:
    global K
    K = k
    rig = Rig(parts, tip)
    for n, p in parts.items():
        if sizes and n in sizes:
            ox, oy = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]
            BOUNDS[n] = (ox + 4, oy + 4, ox + sizes[n][0] - 4, oy + sizes[n][1] - 4)
    anims = {}
    # idle: the reference picture breathing. Slow and small (about one art pixel), so he keeps the drawn pose: the torso rises over a still pelvis,
    # the head and arms follow a beat later, cape, loincloth and tail trail behind.
    anims["idle"] = {"duration": 3.0, "loop": True, "tracks": [
        {"part": "torso", "wave": {"dy": 4.0 * K, "rot": 0.6, "phase": 0.0}},
        {"part": "head", "wave": {"rot": 0.9, "dy": 1.0 * K, "phase": 0.10}},
        {"part": "jaw", "wave": {"rot": -1.6, "phase": 0.18}},
        {"part": "arm_front", "wave": {"rot": -0.8, "phase": 0.12}},
        {"part": "fore_front", "wave": {"rot": 0.6, "phase": 0.2}},
        {"part": "arm_back", "wave": {"rot": 1.0, "phase": 0.15}},
        {"part": "fore_back", "wave": {"rot": 0.8, "phase": 0.24}},
        {"part": "cape", "wave": {"rot": -1.6, "phase": 0.22}},
        {"part": "loincloth", "wave": {"rot": 1.0, "phase": 0.3}},
        {"part": "tail_base", "wave": {"rot": 1.2, "phase": 0.05}},
        {"part": "tail_mid", "wave": {"rot": 2.0, "phase": 0.2}},
        {"part": "tail_tip", "wave": {"rot": 3.0, "phase": 0.35}},
    ]}

    # Overhead Cleave (Trọng Trảm Huyết Sẹo): t=0 is the start of the enemy's telegraph state; the impact lands at 1.85 s
    # (450 ms telegraph hold + impactTimeMs 1400). A heavy body moving a heavy blade:
    #   crouch and look at the target -> heave the cleaver up, the body stretching tall and back (the jaw opens in a roar) -> hold, the blade
    #   creeping further back, trembling -> a dip (the last anticipation) -> one chop over the top, the front foot stamping forward ->
    #   the body sinks under the blow, cape and tail whip forward -> a jerk, then the blade is wrenched out of the floor -> he settles back.
    rest = {}
    crouch = {"pel": (6, 12, 3), "tor": 10, "head": -6, "fw": (20, -12), "bw": -10, "ab": (10, 6, 2), "cape": 4, "tail": (-4, -2, -2), "jaw": -6}
    heave = {"pel": (10, -2, -4), "tor": -6, "head": -10, "fwa": (330, 330), "bw": 112, "ab": (-10, -6, 0), "cape": 10, "loin": -4,
             "tail": (-14, -8, -6), "jaw": -12, "sp": -3}
    high = {"pel": (10, -3, -6), "tor": -18, "head": -6, "fwa": (350, 282), "bw": 200, "ab": (-24, -14, -6), "cape": 14, "loin": -6,
            "tail": (-24, -14, -12), "jaw": -18, "sp": -6, "fx": {"eyes": 1.0}}
    creep = dict(high, tor=-19.5, head=-7, fwa=(354, 280), bw=204, jaw=-20)
    dip = {"pel": (10, 2, -5), "tor": -20, "head": -12, "fwa": (356, 288), "bw": 208, "ab": (-26, -16, -8), "cape": 16, "loin": -6,
           "tail": (-26, -16, -14), "jaw": -16, "sp": -7, "fx": {"eyes": 1.0}}
    over = {"pel": (2, 8, 1), "tor": 6, "head": -2, "fwa": (266, 316), "bw": 66, "ab": (6, 2, 0), "cape": 4, "loin": 4, "tail": (-18, -12, -10),
            "jaw": -20, "ff": (-12, -6), "fx": {"trail": 1.0, "eyes": 1.0}}
    hit = {"pel": (-18, 26, 9), "tor": 26, "head": -14, "tip": (140, 604), "bw": -26, "ab": (30, 18, 10), "cape": -36, "loin": 16,
           "tail": (-16, -26, -34), "jaw": -10, "sp": 12, "ff": (-22, 0), "fx": {"trail": 1.0, "impact": 1.0, "eyes": 1.0}}
    sink = dict(hit, pel=(-18, 30, 10), tor=28, head=-16, tip=(138, 608), bw=-29, cape=-24, loin=10, tail=(-10, -18, -24),
                fx={"trail": 0.0, "impact": 0.0, "eyes": 0.7})
    jerk = dict(sink, pel=(-14, 24, 7), tor=22, head=-10, tip=(144, 604), bw=-22, cape=-14, loin=4, fx={"eyes": 0.5})
    yank = {"pel": (-6, 12, 3), "tor": 10, "head": -6, "fw": (-8, 4), "bw": 14, "ab": (10, 6, 2), "cape": 6, "loin": -6, "tail": (-4, -6, -8),
            "jaw": -6, "ff": (-22, 0), "fx": {"eyes": 0.2}}
    settle = {"pel": (-2, 4, 0), "tor": 4, "head": 0, "fw": (0, 0), "bw": -4, "cape": 2, "tail": (-4, -2, -2), "ff": (-12, 0), "fx": {"eyes": 0.0}}
    anims["atk_cleave"] = clip(rig, "atk_cleave", [
        (0.0, rest), (0.30, crouch, "o"), (0.62, heave, "i"), (0.92, high, "o"), (1.22, creep, "s"), (1.46, high, "s"), (1.64, dip, "s"),
        (1.76, over, "i"), (1.85, hit, "l"), (1.95, sink, "o"), (2.08, jerk, "o"), (2.24, yank, "o"), (2.58, settle, "s"), (2.90, rest, "s"),
    ], 2.9, extra={"blend": 0.12, "hit": 1.85})
    anims["atk_cleave"]["fx"]["impact"] = [[0.0, 0.0, "l"], [1.849, 0.0, "l"], [1.85, 1.0, "l"], [1.98, 0.0, "l"]]   # one frame-exact bite

    # Generic telegraph / strike / hurt (used by moves without their own clip yet, and by the battle's recoil on a parry)
    anims["telegraph"] = clip(rig, "telegraph", [(0.0, rest), (0.35, {"pel": (4, 8, 2), "tor": 8, "fw": (16, -10), "bw": 30, "ab": (-8, -4, 0),
                                                                       "cape": 4, "tail": (-10, -6, -6), "jaw": -10}, "o")], 0.35)
    anims["strike"] = clip(rig, "strike", [(0.0, {"pel": (4, 8, 2), "tor": 8, "fw": (16, -10), "bw": 30}),
                                           (0.10, {"pel": (-10, 12, 5), "tor": 16, "fw": (-16, 0), "bw": 4, "ab": (16, 8, 0), "cape": -16,
                                                   "tail": (-8, -10, -14), "jaw": -6}, "o"),
                                           (0.40, {"pel": (-4, 6, 2), "tor": 8, "fw": (-10, 6), "bw": -10}, "s")], 0.4)
    anims["hurt"] = clip(rig, "hurt", [(0.0, rest), (0.08, {"pel": (10, -2, -5), "tor": -12, "head": -14, "jaw": -16, "fw": (10, -6), "bw": 12,
                                                            "ab": (-10, -6, 0), "cape": 10, "tail": (-14, -8, -8)}, "o"),
                                       (0.40, rest, "s")], 0.4)
    anims["parry_dodge"] = anims["hurt"]

    import malvok_states   # hurt, the Break states (stagger, stunned, hurt_stunned, recover) and the death
    anims.update(malvok_states.states(rig, clip, death_clip))
    import malvok_moves   # the other attacks (claw, combo, dash, horn and stomp, tail whip, roar)
    anims.update(malvok_moves.moves(rig, clip, {"heave": heave, "high": high, "creep": creep, "dip": dip, "over": over, "hit": hit,
                                                "sink": sink, "jerk": jerk, "yank": yank, "settle": settle}))
    import malvok_attacks   # the reworked ones, over the old
    anims.update(malvok_attacks.build(rig, {"heave": heave, "high": high, "creep": creep, "dip": dip, "over": over, "hit": hit, "sink": sink, "jerk": jerk,
                                            "yank": yank, "settle": settle}))
    import malvok_enter   # how he comes into a fight
    anims["enter"] = malvok_enter.enter(rig, {"high": high, "creep": creep, "dip": dip, "over": over, "hit": hit, "sink": sink, "jerk": jerk})
    return anims


def _ease(u, kind):
    if kind == "l":
        return u
    if kind == "i":
        return u * u * u
    if kind == "o":
        return 1.0 - (1.0 - u) ** 3
    if kind == "b":
        c1 = 1.70158
        return 1.0 + (c1 + 1.0) * (u - 1.0) ** 3 + c1 * (u - 1.0) ** 2
    return u * u * (3.0 - 2.0 * u)


def sample_tracks(a: dict, t: float) -> dict:
    """Mirrors CutoutRig._sample for key tracks (non-looping): {part: [dx, dy, rot]}."""
    out = {}
    for tr in a["tracks"]:
        if "keys" not in tr:
            continue
        ks = tr["keys"]
        i = 0
        while i < len(ks) - 1 and t >= ks[i + 1][0]:
            i += 1
        k0 = ks[i]
        if i >= len(ks) - 1:
            out[tr["part"]] = list(k0[1:4])
            continue
        k1 = ks[i + 1]
        u = max(0.0, min(1.0, (t - k0[0]) / max(1e-4, k1[0] - k0[0])))
        u = _ease(u, k1[6])
        out[tr["part"]] = [k0[c] + (k1[c] - k0[c]) * u for c in (1, 2, 3)]
    return out


def death_clip(rig: Rig, reel: dict, totter: dict, drop: dict, sink: dict) -> dict:
    """Down on the knee, one try to rise on the planted cleaver, then the arm gives. From the moment he lets go the cleaver's local
    transform counters the hand, so it stays stuck in the floor."""
    dur, t_release = 3.1, 1.42
    kneel = dict(sink, pel=(9, 60, 1), tor=4, head=8, jaw=-14, fx={"eyes": 0.8})
    strain = dict(kneel, pel=(7, 50, -2), tor=-6, head=-14, jaw=-34, cape=-8, sp=-8, ab=(-24, -14, -6), fx={"eyes": 1.0})
    tremble = dict(strain, pel=(8, 48, -2), tor=-8, head=-17, jaw=-38)
    fail = dict(kneel, pel=(9, 63, 3), tor=9, head=13, jaw=-6, ab=(30, 22, 12), cape=22, loin=30, fx={"eyes": 0.3})
    slump = {"pel": (8, 65, 4), "tor": 11, "head": 20, "jaw": -10, "fw": (4, 6), "bw": -30, "ab": (34, 22, 12), "cape": 26, "loin": 30, "ff": (-26, 0),
             "bk": (386, 568), "bka": -8, "bfr": -126, "tail": (-29, 2, 2), "troot": 1.0, "gap": 1.0, "sp": 10, "fx": {"eyes": 0.0}}
    keys = [(0.0, {}), (0.09, reel, "o"), (0.24, dict(reel, pel=(26, -2, -10)), "l"), (0.42, totter, "s"), (0.54, drop, "i"), (0.62, sink, "l"),
            (0.80, kneel, "s"), (1.02, strain, "s"), (1.10, tremble, "s"), (1.18, strain, "s"), (1.26, tremble, "s"), (t_release, fail, "i"),
            (1.72, slump, "o"), (2.05, dict(slump, fx={"smoke": 1.0, "fade": 0.0}), "s"), (2.85, dict(slump, fx={"smoke": 1.0, "fade": 1.0}), "l"),
            (dur, dict(slump, fx={"smoke": 0.0, "fade": 1.0}), "l")]
    a = clip(rig, "defeated", keys, dur)

    def world_at(t):
        loc = sample_tracks(a, t)
        return loc, rig.fk(loc, tuple(loc.get("", [0, 0, 0])[:2]))
    gpos, gang = world_at(t_release)[1]["cleaver"]
    cl_keys = [[0.0, 0, 0, 0, 1, 1, "s"], [t_release, 0, 0, 0, 1, 1, "s"]]
    prev = 0.0
    for i in range(1, int((dur - t_release) * 60) + 1):
        t = round(t_release + i / 60.0, 4)
        loc = sample_tracks(a, t)
        loc["cleaver"] = [0.0, 0.0, 0.0]
        hp, ha = rig.fk(loc, tuple(loc.get("", [0, 0, 0])[:2]))["claw_front"]
        off = _sub(_rot(_sub(gpos, hp), -ha), rig.off["cleaver"])
        prev = _unwrap(prev, gang - ha)
        cl_keys.append([t, round(off[0], 2), round(off[1], 2), round(prev, 2), 1, 1, "l"])
    a["tracks"] = [tr for tr in a["tracks"] if tr["part"] != "cleaver"] + [{"part": "cleaver", "keys": cl_keys}]
    return a
