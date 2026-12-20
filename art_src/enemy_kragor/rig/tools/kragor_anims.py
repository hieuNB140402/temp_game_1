"""Kragor's rig clips, authored as poses and solved into CutoutRig keyframe tracks (the way malvok_anims.py does it).
A pose key names where things go:
  pel (dx, dy, rot)   pelvis offset / rotation, forward-positive (+ leans toward the hero); the feet stay planted by IK
  bel, tor, head      local rotations, forward-positive; tor_d (dx, dy) shifts the torso
  jaw, ridge, loin    local rotations, clockwise + on screen (a negative jaw opens the mouth, a positive loin flicks the cloth forward)
  fw (dx, dy)         near (front) wrist target: offset from its rest place in the torso's frame (IK through upper arm and forearm)
  fwa (x, y)          or an absolute near wrist target in rig px; fwp (angle, share): or polar from the shoulder (screen degrees: 180 forward,
                      270 up, 90 down; share of the arm's full reach); fwr: the near fist's world angle (0 = as drawn; its claws point
                      131 deg at rest, the far claws 76); cf: the near claws (local); fsh / bsh (dx, dy): a shoulder shifted in the torso frame
  bw / bwa / bwr / cb the same for the far (back) arm; strap, mount: local rotations of its buckle strap and claw mount
  ff / bf (dx, dy)    near / far ankle offset from rest (default planted); ffr / bfr: foot world angle
  fk / bk (x, y)      instead, put that knee here (a kneel): the thigh points at it, the shin at world angle fka / bka, the foot at ffr / bfr
  root (dx, dy)       whole-rig offset
  fx {param: value}   FX parameters at this key (rake_f, rake_b, eyes, glint_f, glint_b, xmark, pebbles, cross, daze, fall, smoke, fade, breath)
Keys: (t, pose) or (t, pose, ease). Rotation is clockwise-positive like Godot; Kragor faces left, so forward is -x.
Rig px: ground y 600, his feet x 230-470; at reach the hero's chest is about x 70-110."""
import math

FWD = -1.0
FRONT_ARM = ("arm_front", "fore_front", "fist_front")
BACK_ARM = ("arm_back", "fore_back", "fist_back")
LEGS = {"front": ("thigh_front", "shin_front", "foot_front"), "back": ("thigh_back", "shin_back", "foot_back")}
ANCHOR = (340.0, 600.0)
GROUND = 600.0
BOUNDS = {}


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
    def __init__(self, parts: dict):
        self.parts = parts
        self.piv = {n: tuple(p["pivot"]) for n, p in parts.items()}
        self.parent = {n: p["parent"] for n, p in parts.items()}
        self.off = {n: _sub(self.piv[n], self.piv[self.parent[n]]) if self.parent[n] else self.piv[n] for n in parts}

    def fk(self, local: dict, root=(0.0, 0.0)) -> dict:
        out = {}

        def get(n):
            if n in out:
                return out[n]
            d = local.get(n, [0.0, 0.0, 0.0])
            par = self.parent[n]
            if not par:
                pos, ang = _add(_add(self.off[n], (d[0], d[1])), root), d[2]
            else:
                pp, pa = get(par)
                pos, ang = _add(pp, _rot(_add(self.off[n], (d[0], d[1])), pa)), pa + d[2]
            out[n] = (pos, ang)
            return out[n]
        for n in self.parts:
            get(n)
        return out

    def ik(self, local: dict, chain, target, end_world_angle, root=(0.0, 0.0)):
        """Two-bone IK: chain[2]'s pivot onto target (the bend keeps its rest side), then chain[2] at end_world_angle. Returns the reach error."""
        a, b, c = chain
        w = self.fk(local, root)
        pa_world = w[self.parent[a]][1] if self.parent[a] else 0.0
        A = w[a][0]
        l1, l2 = _len(self.off[b]), _len(self.off[c])
        d = _sub(target, A)
        dist = _len(d)
        err = 0.0
        lo, hi = abs(l1 - l2) + 0.5, l1 + l2 - 0.5
        if dist > hi:
            err, dist = dist - hi, hi
        if dist < lo:
            err, dist = lo - dist, lo
        cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
        alpha = math.degrees(math.acos(cos_a))
        rb = self.off[b]
        rc = _add(rb, self.off[c])
        side = 1.0 if (rb[0] * rc[1] - rb[1] * rc[0]) < 0 else -1.0
        dir_ab = _ang(d) + side * alpha
        B = _add(A, (math.cos(math.radians(dir_ab)) * l1, math.sin(math.radians(dir_ab)) * l1))
        T = _add(A, (d[0] / _len(d) * dist, d[1] / _len(d) * dist)) if _len(d) > 0 else target
        theta_a = dir_ab - _ang(self.off[b])
        theta_b = _ang(_sub(T, B)) - _ang(self.off[c])
        for n, r in ((a, theta_a - pa_world), (b, theta_b - theta_a), (c, end_world_angle - theta_b)):
            v = local.get(n, [0.0, 0.0, 0.0])
            local[n] = [v[0], v[1], r]
        return err


def solve_pose(rig: Rig, pose: dict, warn: str = "") -> dict:
    loc = {}
    pel = pose.get("pel", (0, 0, 0))
    loc["pelvis"] = [pel[0], pel[1], FWD * pel[2]]
    loc["belly"] = [0.0, 0.0, FWD * pose.get("bel", 0.0)]
    td = pose.get("tor_d", (0, 0))
    loc["torso"] = [td[0], td[1], FWD * pose.get("tor", 0.0)]
    loc["head"] = [0.0, 0.0, FWD * pose.get("head", 0.0)]
    for key, part in (("jaw", "jaw"), ("ridge", "ridge"), ("loin", "loincloth"), ("strap", "strap_back"), ("mount", "mount_back"),
                      ("cf", "claws_front"), ("cb", "claws_back")):
        loc[part] = [0.0, 0.0, pose.get(key, 0.0)]
    loc["maw"] = [0.0, 0.0, 0.0]
    root = pose.get("root", (0, 0))
    for side, chain in LEGS.items():
        k = "f" if side == "front" else "b"
        th, sh, ft = chain
        if k + "k" in pose:   # a knee put on a point (kneeling): thigh at the knee, the shin and the foot at their world angles
            w = rig.fk(loc, root)
            hip, par_ang = w[th][0], w[rig.parent[th]][1]
            thigh_w = _ang(_sub(pose[k + "k"], hip)) - _ang(rig.off[sh])
            loc[th] = [0.0, 0.0, thigh_w - par_ang]
            shin_w = pose.get(k + "ka", 0.0) - _ang(rig.off[ft])
            loc[sh] = [0.0, 0.0, shin_w - thigh_w]
            loc[ft] = [0.0, 0.0, pose.get(k + "fr", 0.0) - shin_w]
            continue
        tgt = _add(_add(rig.piv[ft], pose.get(k + "f", (0, 0))), root)
        e = rig.ik(loc, chain, tgt, pose.get(k + "fr", 0.0), root)
        if e > 1.5 and warn:
            print(f"WARN {warn}: {side} leg short by {e:.1f} px")
    for k, part in (("f", "arm_front"), ("b", "arm_back")):   # a shoulder shifted in the torso's frame (the far one forward: a twist)
        sh = pose.get(k + "sh", (0, 0))
        loc[part] = [sh[0], sh[1], 0.0]
    w = rig.fk(loc, root)
    tpos, tang = w["torso"]
    for k, chain in (("f", FRONT_ARM), ("b", BACK_ARM)):
        if k + "wp" in pose:   # polar: (screen angle, share of the arm's full reach) from the shoulder
            a_, e_ = pose[k + "wp"]
            reach = _len(rig.off[chain[1]]) + _len(rig.off[chain[2]]) - 0.5
            sp = w[chain[0]][0]
            tgt = (sp[0] + math.cos(math.radians(a_)) * reach * e_, sp[1] + math.sin(math.radians(a_)) * reach * e_)
        elif k + "wa" in pose:
            tgt = pose[k + "wa"]
        else:
            rest_rel = _sub(rig.piv[chain[2]], rig.piv["torso"])
            tgt = _add(tpos, _rot(_add(rest_rel, pose.get(k + "w", (0, 0))), tang))
        e = rig.ik(loc, chain, tgt, pose.get(k + "wr", 0.0), root)
        if e > 1.5 and warn:
            print(f"WARN {warn}: {'near' if k == 'f' else 'far'} arm short by {e:.1f} px")
    loc[""] = [root[0], root[1], 0.0, 1.0]
    return loc


def ground_check(rig: Rig, loc: dict, label: str, allow=()):
    w = rig.fk(loc, tuple(loc.get("", [0, 0])[:2]))
    worst, out = [], []
    for n, (x0, y0, x1, y1) in BOUNDS.items():
        if n in allow:
            continue
        pos, ang = w[n]
        for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            x, y = _add(pos, _rot(c, ang))
            if y > GROUND + 8:
                worst.append((round(y - GROUND), n))
            if x < -78 or x > 638 or y < -38:   # the 720 viewport, authored 80 px in and 40 down
                out.append((n, round(x), round(y)))
    if worst:
        print("GROUND", label, sorted(set(worst), reverse=True)[:4])
    if out:
        print("CANVAS", label, out[:4])


def _unwrap(prev, cur):
    while cur - prev > 180:
        cur -= 360
    while cur - prev < -180:
        cur += 360
    return cur


def _lerp_loc(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n, v in b.items():
        p = list(a.get(n, [0.0, 0.0, 0.0])) + [1.0] * (4 - len(a.get(n, [0, 0, 0])))
        q = list(v) + [1.0] * (4 - len(v))
        q[2] = _unwrap(p[2], q[2])
        out[n] = [x + (y - x) * u for x, y in zip(p, q)]
    return out


def clip(rig: Rig, name: str, keys, duration: float, loop=False, waves=None, extra=None, allow=()) -> dict:
    solved = []
    for k in keys:
        t, pose = k[0], k[1]
        ease = k[2] if len(k) > 2 else "s"
        loc = solve_pose(rig, pose, f"{name}@{t}")
        ground_check(rig, loc, f"{name}@{t}", allow)
        if solved and ease != "b":
            for u in (0.25, 0.5, 0.75):
                ground_check(rig, _lerp_loc(solved[-1][1], loc, u), f"{name}@{solved[-1][0]}~{t}", allow)
        solved.append((t, loc, ease, pose.get("fx", {})))
    tracks = []
    for part in [""] + list(rig.parts):
        seq, prev = [], None
        for t, loc, ease, _ in solved:
            v = loc.get(part, [0.0, 0.0, 0.0])
            r = v[2] if prev is None else _unwrap(prev, v[2])
            prev = r
            sx = v[3] if len(v) > 3 else 1
            seq.append([round(t, 3), round(v[0], 2), round(v[1], 2), round(r, 2), round(sx, 3), 1, ease])
        if any(abs(s[1]) > 0.01 or abs(s[2]) > 0.01 or abs(s[3]) > 0.01 or abs(s[4] - 1) > 0.001 for s in seq):
            tracks.append({"part": part, "keys": seq})
    tracks += waves or []
    fx = {}
    for p in sorted({p for _, _, _, f in solved for p in f}):
        last, ks = 0.0, []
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


def pulse(a: dict, param: str, t: float, width: float = 0.06) -> None:
    """A frame-exact one-shot fx key (a burst fires when its param rises past 0.5)."""
    a.setdefault("fx", {})[param] = [[0.0, 0.0, "l"], [max(0.0, t - 0.001), 0.0, "l"], [t, 1.0, "l"], [t + width, 0.0, "l"]]


BACK_FRONT_Z = {"fore_back": 24, "strap_back": 25, "fist_back": 26, "mount_back": 27, "claws_back": 23}   # the far arm drawn over the body


def build(parts: dict, sizes: dict) -> dict:
    rig = Rig(parts)
    for n, p in parts.items():
        if n in sizes:
            ox, oy = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]
            BOUNDS[n] = (ox + 4, oy + 4, ox + sizes[n][0] - 4, oy + sizes[n][1] - 4)
    anims = {}
    rest = {}

    # Idle (1.8 s): heavy breathing; the chest and the belly heave a few frames apart, the jaw parts and closes with each breath (a puff of
    # warm breath off it), the loincloth sways, the claws hang by the floor and tremble.
    idle = {"duration": 1.8, "loop": True, "tracks": [
        {"part": "torso", "wave": {"dy": 3.0, "rot": 0.7, "phase": 0.0}},
        {"part": "belly", "wave": {"dy": 2.0, "rot": 0.4, "phase": 0.07}},
        {"part": "head", "wave": {"rot": 1.0, "dy": 1.0, "phase": 0.12}},
        {"part": "ridge", "wave": {"rot": 0.5, "phase": 0.05}},
        {"part": "jaw", "keys": [[0.0, 0, 0, 0, 1, 1, "s"], [0.55, 0, 0, -5, 1, 1, "s"], [1.0, 0, 0, -1, 1, 1, "s"], [1.8, 0, 0, 0, 1, 1, "s"]]},
        {"part": "arm_front", "wave": {"rot": 0.7, "phase": 0.1}},
        {"part": "fore_front", "wave": {"rot": -0.6, "phase": 0.18}},
        {"part": "claws_front", "wave": {"rot": 0.6, "harm": 6, "phase": 0.0}},
        {"part": "arm_back", "wave": {"rot": -0.6, "phase": 0.12}},
        {"part": "fore_back", "wave": {"rot": 0.6, "phase": 0.22}},
        {"part": "claws_back", "wave": {"rot": 0.6, "harm": 7, "phase": 0.3}},
        {"part": "loincloth", "wave": {"rot": 1.4, "phase": 0.3}},
    ], "fx": {"breath": [[0.0, 0.0, "l"], [0.58, 0.0, "l"], [0.6, 1.0, "l"], [0.7, 0.0, "l"]]}}
    anims["idle"] = idle

    # Hit (flinch, 0.4 s): the chest and head snap back, the hips give a step, the loincloth flicks forward, strap and mount rattle.
    jolt = {"pel": (6, -1, -2), "tor": -8, "head": -9, "jaw": -10, "fw": (6, -4), "bw": (4, -4), "loin": 9, "strap": 6, "mount": -6, "cf": -6, "cb": 6}
    anims["hurt"] = clip(rig, "hurt", [(0.0, rest), (0.07, jolt, "o"), (0.14, dict(jolt, strap=-5, mount=5, loin=4), "s"),
                                       (0.22, dict(jolt, tor=-4, head=-4, strap=3, mount=-2, loin=-2), "s"), (0.40, rest, "s")], 0.4)
    anims["parry_dodge"] = anims["hurt"]
    anims["telegraph"] = clip(rig, "telegraph", [(0.0, rest), (0.35, {"pel": (4, 4, -2), "tor": -4, "head": 2, "jaw": -8, "fw": (12, -10), "bw": (8, -6),
                                                                       "fx": {"eyes": 1.0}}, "o")], 0.35)
    anims["strike"] = clip(rig, "strike", [(0.0, {"pel": (4, 4, -2), "tor": -4, "fw": (12, -10), "bw": (8, -6)}),
                                           (0.10, {"pel": (-10, 6, 4), "tor": 10, "head": -2, "fw": (-30, -6), "fwr": 30, "jaw": -12}, "o"),
                                           (0.40, {"pel": (-4, 3, 2), "tor": 4, "fw": (-8, 0)}, "s")], 0.4)

    # Stagger (a perfect parry or a full Break): thrown back, the jaw hanging open, both arms flung wide (the scarred chest bared), knees
    # buckling; a bone-white cross flare at the chest. "stunned" sways weakly in that pose while the hero acts (bone dust falling round the
    # head), "recover" jerks back into the guard when he gets up.
    reel = {"pel": (12, 12, -6), "bel": -4, "tor": -14, "head": -16, "jaw": -26, "fwp": (206, 0.95), "fwr": -40, "bsh": (6, 0), "bwp": (296, 0.68),
            "bwr": -60, "cf": -10, "cb": 10, "loin": 10, "ridge": -4, "fx": {"eyes": 0.3}}
    sag = dict(reel, pel=(10, 20, -4), tor=-10, head=-12, jaw=-24, fwp=(194, 0.93), bwp=(302, 0.66), loin=4, fx={"eyes": 0.2, "daze": 1.0})
    a = clip(rig, "stagger", [(0.0, rest), (0.10, dict(reel, pel=(14, 10, -7), tor=-17, head=-20), "o"), (0.30, reel, "s"), (0.60, sag, "s")], 0.6,
             extra={"next": "stunned", "blend": 0.04})
    pulse(a, "cross", 0.02, 0.1)
    anims["stagger"] = a
    anims["stunned"] = clip(rig, "stunned", [(0.0, sag), (0.6, dict(sag, pel=(9, 22, -3), tor=-8, head=-9, jaw=-20, fwp=(188, 0.92), bwp=(306, 0.66))),
                                             (1.2, sag)], 1.2, loop=True)
    anims["recover"] = clip(rig, "recover", [(0.0, sag), (0.12, dict(rest, pel=(-4, 4, 3), tor=6, head=4, jaw=-6, fx={"eyes": 1.0}), "o"),
                                             (0.45, dict(rest, fx={"eyes": 0.0}), "s")], 0.45, extra={"next": "idle"})

    # Death (2.8 s): stands stunned (chest back, belly hollowed, arms limp), the knees fold to the floor, then hips, belly and chest topple
    # forward and the claws slam the floor (a dust burst); the loincloth settles last, the eyes and the spines go dark, then he burns to ash.
    stand = {"pel": (8, 4, -4), "bel": 6, "tor": -12, "head": -14, "jaw": -22, "fwp": (104, 1.0), "fwr": -10, "bwp": (92, 1.0), "bwr": 8, "loin": 6,
             "fx": {"eyes": 1.0}}
    knees = {"pel": (-4, 78, 6), "bel": 6, "tor": 10, "head": 22, "jaw": -14, "fk": (226, 562), "fka": 4, "ffr": -146, "bk": (380, 566), "bka": 2,
             "bfr": -146, "fwp": (100, 1.0), "fwr": 0, "bwp": (94, 1.0), "bwr": 4, "loin": 10, "root": (20, 0), "fx": {"eyes": 0.6}}
    topple = dict(knees, pel=(-8, 92, 30), bel=10, tor=24, head=-8, jaw=-16, fwa=(176, 548), fwr=50, bwa=(262, 552), bwr=80, cf=-6, cb=-6,
                  loin=-30, root=(46, 0), fx={"eyes": 0.3})
    bounce = dict(topple, pel=(-8, 86, 28), fwa=(172, 540), bwa=(258, 544), cf=0, cb=0, loin=-38, fx={"eyes": 0.1})
    lie = dict(topple, loin=-26, fx={"eyes": 0.0})
    a = clip(rig, "defeated", [(0.0, rest), (0.16, stand, "o"), (0.40, dict(stand, pel=(6, 10, -2)), "s"), (0.78, knees, "i"),
                               (0.86, dict(knees, pel=(-4, 74, 6)), "o"), (1.12, topple, "i"), (1.20, bounce, "o"), (1.30, lie, "s"), (1.60, lie, "s"),
                               (1.90, dict(lie, fx={"smoke": 1.0, "fade": 0.0}), "s"), (2.60, dict(lie, fx={"smoke": 1.0, "fade": 1.0}), "l"),
                               (2.80, dict(lie, fx={"smoke": 0.0, "fade": 1.0}), "l")], 2.8, allow=("claws_front", "claws_back", "loincloth"))
    pulse(a, "fall", 1.12, 0.1)
    anims["defeated"] = a

    # Tam Trảo Xé Thịt (3 hits). The claw mount is on the far arm in the art, and that arm cannot reach past his own chest, so the near arm
    # carries the first two rakes and both arms the X. Telegraph: the near arm drawn back level across the chest, the eyes flash.
    # 1: a level rake with the near claws (three parallel streaks). 2 (right after): the near arm thrown up over the head and ripped straight
    # down the front, the claw tips sparking pebbles off the floor. 3 (a beat late): the hips pulled back, both arms raised high (a V), the six
    # claw tips glint, then he lunges, the near claws come down across the target and the far ones on his own side; an X tears open there.
    # Clip 1 starts 0.9 s into the attack (blow at 0.55), 2 at 1.7 (blow 0.30), 3 at 2.3 (blow 0.75): each starts as the last ends.
    cock1 = {"pel": (8, 6, -4), "tor": -8, "head": 2, "jaw": -6, "fwa": (364, 334), "fwr": 30, "bw": (6, -4), "loin": -4, "fx": {"eyes": 1.0}}
    sweep1 = {"pel": (-14, 8, 6), "tor": 12, "head": -4, "jaw": -16, "fwp": (178, 0.97), "fwr": 49, "bw": (-6, 0), "loin": 8, "ff": (-8, 0),
              "fx": {"rake_f": 1.0, "eyes": 1.0}}
    through1 = dict(sweep1, pel=(-16, 8, 8), tor=16, fwp=(170, 0.97), fwr=44)
    lift2 = {"pel": (-6, 2, 0), "tor": -4, "head": -8, "jaw": -12, "fwp": (252, 0.95), "fwr": 139, "bw": (4, -6), "loin": 2, "ff": (-8, 0),
             "fx": {"rake_f": 0.0, "eyes": 1.0}}
    anims["atk_tam_1"] = clip(rig, "atk_tam_1", [(0.0, rest), (0.30, cock1, "o"), (0.47, dict(cock1, fwa=(370, 330)), "s"), (0.52, sweep1, "i"),
                                                 (0.55, through1, "l"), (0.64, dict(through1, fx={"rake_f": 0.0, "eyes": 1.0}), "o"),
                                                 (0.80, dict(lift2, fwp=(220, 0.95), fwr=110), "s")], 0.8, extra={"hit": 0.55})
    rip2 = {"pel": (-16, 12, 8), "tor": 16, "head": -2, "jaw": -18, "fwp": (160, 0.97), "fwr": 10, "bw": (-4, 2), "loin": 10, "ff": (-12, 0),
            "fx": {"rake_f": 1.0, "eyes": 1.0}}
    down2 = dict(rip2, pel=(-18, 22, 12), tor=26, head=0, fwp=(124, 0.97), fwr=-14, fx={"rake_f": 1.0, "pebbles": 1.0, "eyes": 1.0})
    after2 = dict(down2, pel=(-12, 14, 6), tor=14, fwp=(128, 0.9), fwr=-6, fx={"eyes": 0.8})
    anims["atk_tam_2"] = clip(rig, "atk_tam_2", [(0.0, dict(lift2, fwp=(220, 0.95), fwr=110)), (0.20, lift2, "o"), (0.27, dict(rip2, fwp=(200, 0.97), fwr=70), "i"),
                                                 (0.30, rip2, "l"), (0.36, down2, "o"), (0.42, dict(down2, fx={"rake_f": 0.0, "eyes": 1.0}), "s"),
                                                 (0.60, after2, "s")], 0.6, extra={"hit": 0.30}, allow=("claws_front",))
    gather = {"pel": (16, 10, -8), "tor": -14, "head": -10, "jaw": -20, "fwp": (282, 0.9), "fwr": 139, "cf": -8, "bwp": (284, 0.95), "bwr": 194,
              "cb": 6, "loin": -6, "ff": (6, 0), "fx": {"eyes": 1.0}}
    x3 = {"pel": (-30, 16, 12), "tor": 22, "head": -2, "jaw": -24, "fwp": (160, 0.97), "fwr": 50, "cf": 10, "bsh": (-26, 0), "bwp": (150, 0.95),
          "bwr": 50, "cb": 10, "loin": 14, "ff": (-26, 0), "root": (-20, 0), "fx": {"rake_f": 1.0, "rake_b": 1.0, "eyes": 1.0}}
    past3 = dict(x3, pel=(-32, 18, 13), fwp=(132, 0.97), fwr=24, bwp=(118, 0.95), bwr=20)
    a = clip(rig, "atk_tam_3", [(0.0, after2), (0.40, gather, "o"), (0.62, dict(gather, pel=(18, 12, -9), fwp=(284, 0.92), bwp=(286, 0.96)), "s"),
                                (0.71, dict(x3, fwp=(212, 0.97), fwr=100, bwp=(214, 0.95), bwr=120), "i"), (0.75, x3, "l"), (0.82, past3, "o"),
                                (0.86, dict(past3, fx={"rake_f": 0.0, "rake_b": 0.0, "eyes": 1.0}), "s"),
                                (1.10, dict(past3, pel=(-20, 10, 6), tor=12, root=(-10, 0), bsh=(-10, 0), fwp=(132, 0.9), bwp=(104, 0.95), fx={"eyes": 0.6}), "s"),
                                (1.40, dict(rest, fx={"eyes": 0.0}), "s")], 1.4, extra={"hit": 0.75}, allow=("claws_back", "claws_front"))
    pulse(a, "glint_f", 0.58, 0.05)
    pulse(a, "glint_b", 0.58, 0.05)
    pulse(a, "xmark", 0.75, 0.08)
    anims["atk_tam_3"] = a

    # Hàm Xé Rung Trời (2 hits), after the owner's reference GIF (30 frames at 10 fps). 1 Sóng Gầm (the roar, dodge only): the eyes flash,
    # sand dust gathers round the neck and shoulders, he rears back (chest up, head thrown back, the jaw dropping wide, the spines raised),
    # then snaps the whole upper body forward and roars at the hero (a sand burst off the mouth, the shockwave crosses the arena), the spines
    # shaking. Clip 1 starts 0.6 s into the attack (the roar at 0.9). 2 Táp (right after, at 2.3 s): he coils low, the near claws dragged back
    # by the floor, dashes in and sweeps them up and forward into a full-reach lunge (a solid brown crescent behind them), holds it, pulls the
    # claws back level to the waist and stands. Clip 2 starts as clip 1 ends (1.8 s; the blow at 0.5).
    flash = {"pel": (2, 0, -1), "tor": -2, "head": -2, "jaw": -6, "fx": {"eyes": 1.0, "gather": 1.0}}
    inhale = {"pel": (8, 2, -5), "tor": -10, "tor_d": (2, -6), "head": -14, "jaw": -30, "ridge": -5, "fw": (10, -6), "bw": (6, -6), "loin": -3,
              "fx": {"eyes": 1.0, "gather": 1.0}}
    rear = dict(inhale, pel=(10, 2, -7), tor=-14, tor_d=(2, -8), head=-20, jaw=-42, ridge=-8, fw=(14, -10), bw=(8, -8), loin=-5)
    snap = {"pel": (-14, 10, 8), "tor": 18, "head": 14, "jaw": -46, "ridge": 4, "fwp": (118, 0.97), "fwr": -6, "bw": (-6, 4), "loin": 8,
            "fx": {"eyes": 1.0, "gather": 0.0}}
    roar = dict(snap, pel=(-18, 14, 10), tor=22, head=6, jaw=-50, ridge=2, fwp=(104, 0.97), fwr=-14, loin=10)
    a = clip(rig, "atk_ham_1", [(0.0, rest), (0.10, flash, "o"), (0.45, inhale, "s"), (0.70, rear, "s"), (0.84, snap, "i"), (0.90, roar, "o"),
                                (0.96, dict(roar, head=8, ridge=4, jaw=-48)), (1.02, dict(roar, head=4, ridge=0, jaw=-50)),
                                (1.08, dict(roar, head=7, ridge=3, jaw=-47)), (1.20, dict(roar, head=5, ridge=1, jaw=-44, fx={"eyes": 1.0}))],
             1.2, extra={"hit": 0.9}, allow=("claws_front",))
    pulse(a, "roar", 0.9, 0.06)
    anims["atk_ham_1"] = a
    roar_end = dict(roar, head=5, ridge=1, jaw=-44, fx={"eyes": 1.0})
    coil = {"pel": (-8, 26, 12), "tor": 20, "head": 8, "jaw": -36, "ridge": 2, "fwp": (66, 0.9), "fwr": -40, "bwp": (84, 0.9), "bwr": 20, "loin": 6,
            "ff": (-10, 0), "fx": {"eyes": 1.0}}
    rise = dict(coil, pel=(-22, 26, 14), tor=24, fwp=(124, 0.97), fwr=0, ff=(-34, 0), fx={"eyes": 1.0, "crescent": 1.0})
    lunge = {"pel": (-34, 30, 16), "tor": 26, "head": 10, "jaw": -30, "ridge": 4, "fwp": (184, 0.98), "fwr": 53, "bsh": (-8, 4), "bwp": (88, 0.9),
             "bwr": 30, "loin": -14, "ff": (-46, 0), "bf": (-8, 0), "root": (-10, 0), "fx": {"eyes": 1.0, "crescent": 1.0}}
    through = dict(lunge, fwp=(190, 0.98), fwr=58, loin=-18)
    hold = dict(lunge, pel=(-32, 28, 15), fwp=(186, 0.97), fwr=54, loin=-10, fx={"eyes": 1.0})
    pull = {"pel": (-20, 22, 10), "tor": 16, "head": 6, "jaw": -14, "fwa": (236, 404), "fwr": 49, "bwp": (88, 0.92), "bwr": 20, "loin": 2,
            "ff": (-30, 0), "bf": (-4, 0), "root": (-6, 0), "fx": {"eyes": 0.8}}
    stand = dict(rest, pel=(-6, 8, 3), tor=4, jaw=-6, fw=(4, -4), ff=(-10, 0), fx={"eyes": 0.4})
    anims["atk_ham_2"] = clip(rig, "atk_ham_2", [(0.0, roar_end), (0.26, coil, "o"), (0.40, rise, "i"), (0.50, lunge, "o"), (0.56, through, "o"),
                                                 (0.62, dict(through, fx={"eyes": 1.0, "crescent": 0.0}), "s"), (0.86, hold, "s"), (1.06, pull, "s"),
                                                 (1.24, stand, "s"), (1.40, dict(rest, fx={"eyes": 0.0}), "s")], 1.4, extra={"hit": 0.5},
                              allow=("claws_front",))
    return anims
