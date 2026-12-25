"""The Eclipsed Knight's body solver. Clips are whole-body specs at a few moments; solve() turns each frame (60 fps) into joint turns, so the soles never slide.
A spec (all optional, rig px, 4 = 1 art px, + rot = clockwise; he faces left):
  pel (x, y, rot) pelvis; tor torso; sun (x, y, rot) the eclipse from its place on the collar; hand (x, y) the sword fist from its rest place; bw the blade's world turn
  (0 = down-left as drawn, +41 = level towards the hero, +131 = straight up, -49 = straight down); tip (x, y): the blade's point held there instead of `hand`; elbow +-1
  fa (shoulder, arm, hand) of the claw; set "a" (the hanging arm) or "b" (the raised one): a drawn swap, no blend; lf / rf (x, y, rot) feet from their rest places; kl / kr -1: that knee bends the other way (kneeling; change it only where the leg is straight); short 1: the gathered loincloth; legs "w": the legs seen from the side, for a run, a leap, a lunge (a drawn swap: change it while a foot is in the air)
  cape, rags, talon, tab, pau: cloth and shoulder plate; w: how much the shoulder flames stream; ss: how large the sun is (1 = as drawn)"""
import math

FPS = 60.0
SIDE = {"l": ("thigh_f", "shin_f", "foot_f"), "r": ("thigh_n", "shin_n", "foot_n")}   # the legs of the stride (spec legs "w"): his sword-side leg is the far one
WALK, STAND = sum(SIDE.values(), ()) + ("hip_w", "tab_w"), ("thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r", "tabard", "cape_in")   # never the pelvis: a hidden joint hides all that hangs from it
SOLE = (-14.0, 9.0, 36.0)   # the drawn foot lands on its heel: the turn that lays it flat, and how high its ankle then stands over the floor of the far / near foot (rig px)
LEGS = {"l": ("thigh_l", "shin_l", "foot_l"), "r": ("thigh_r", "shin_r", "foot_r")}
SET_A, SET_B = ("shoulder_a", "arm_a", "hand_a", "wisp_1", "wisp_2", "wisp_3"), ("shoulder_b", "upper_b", "arm_b", "hand_b")
ZERO = {"pel": (0., 0., 0.), "tor": 0., "sun": (0., 0., 0.), "hand": (0., 0.), "bw": 0., "fa": (0., 0., 0.), "lf": (0., 0., 0.), "rf": (0., 0., 0.), "cape": 0., "rags": 0., "talon": 0., "tab": 0., "pau": 0., "w": 0., "ss": 1.}
EASE = {"l": lambda u: u, "s": lambda u: u * u * (3 - 2 * u), "i": lambda u: u * u * u, "o": lambda u: 1 - (1 - u) ** 3, "q": lambda u: u * u}
TIP = (-172.8, 148.8)   # the point of the sword from the fist's joint, at rest
PIXELS: dict = {}


def wrap(a: float) -> float: return (a + 180.0) % 360.0 - 180.0


def turn(v: tuple, a: float) -> tuple:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def mix(a, b, u: float): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


class Rig:
    def __init__(self, parts: dict): self.parts = parts; self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}; self.parent = {n: p["parent"] for n, p in parts.items()}

    def world(self, pose: dict, n: str) -> tuple:
        par = self.parent[n]; dx, dy, rot = pose.get(n, (0., 0., 0.))[:3]; px, py = self.pivot[par] if par else (0., 0.)
        lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        if not par: return lx, ly, rot
        x, y, a = self.world(pose, par); v = turn((lx, ly), a); return x + v[0], y + v[1], a + rot

    def point(self, pose: dict, n: str, local: tuple = (0., 0.)) -> tuple: x, y, a = self.world(pose, n); v = turn(local, a); return x + v[0], y + v[1]

    def lowest(self, pose: dict, n: str) -> float:
        x, y, a = self.world(pose, n); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return max((y + px * s + py * c for px, py in PIXELS.get(n, [(0., 0.)])), default=y)


def _two_bones(rig: Rig, pose: dict, names: tuple, goal: tuple, bend: float, warn: list, what: str) -> float:
    """Turns the first two joints of `names` so the third sits at goal; returns the world turn the second one ends with."""
    a, b, c = names; sx, sy, par = rig.world(dict(pose, **{a: (*pose.get(a, (0., 0., 0.))[:2], 0.)}), a)
    v1 = (rig.pivot[b][0] - rig.pivot[a][0], rig.pivot[b][1] - rig.pivot[a][1]); v2 = (rig.pivot[c][0] - rig.pivot[b][0], rig.pivot[c][1] - rig.pivot[b][1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2); d = math.dist((sx, sy), goal)
    if d > l1 + l2 + 5: warn.append("%s short %.0f" % (what, d - l1 - l2))
    d = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.3, d)); base = math.atan2(goal[1] - sy, goal[0] - sx)
    a1 = base + bend * math.acos(max(-1., min(1., (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
    a2 = math.atan2(sy + d * math.sin(base) - ey, sx + d * math.cos(base) - ex)
    w1, w2 = math.degrees(a1 - math.atan2(v1[1], v1[0])), math.degrees(a2 - math.atan2(v2[1], v2[0])); o = pose.get(a, (0., 0., 0.))
    pose[a], pose[b] = (o[0], o[1], wrap(w1 - par)), (0., 0., wrap(w2 - w1)); return w2


def _side(rig: Rig, n: tuple) -> float:
    a, b, c = (rig.pivot[k] for k in n); return 1.0 if (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0]) >= 0 else -1.0


def solve(rig: Rig, s: dict, warn: list) -> dict:
    s = dict(ZERO, **s); w = s["w"]
    pose = {"pelvis": s["pel"], "torso": (0., 0., s["tor"]), "sun": s["sun"], "pauldron_l": (0., 0., s["pau"]), "cape": (0., 0., s["cape"]), "rags": (0., 0., s["rags"]), "talon": (0., 0., s["talon"]),
            "cape_l": (0., 0., s["cape"] * 0.5), "cape_in": (0., 0., s["cape"] * 0.7), "tabard": (0., 0., s["tab"] - s["pel"][2]), "tabard_k": (0., 0., s["tab"] - s["pel"][2])}
    sh, ar, ha = s["fa"]
    pose.update({"shoulder_a": (0., 0., sh), "arm_a": (0., 0., ar), "hand_a": (0., 0., ha), "shoulder_b": (0., 0., sh * 0.5), "upper_b": (0., 0., sh * 0.5), "arm_b": (0., 0., ar), "hand_b": (0., 0., ha),
                 "wisp_1": (0., 0., s.get("w1", w)), "wisp_2": (0., 0., s.get("w2", w)), "wisp_3": (0., 0., s.get("w3", w))})
    if "tip" in s: v = turn(TIP, s["bw"]); goal = (s["tip"][0] - v[0], s["tip"][1] - v[1])
    else: goal = (rig.pivot["hand"][0] + s["hand"][0], rig.pivot["hand"][1] + s["hand"][1])
    quiet: list = [] if s.get("legs") == "w" else warn; names = ("arm_upper", "arm_fore", "hand"); w2 = _two_bones(rig, pose, names, goal, s.get("elbow", _side(rig, names)), warn, "arm"); pose["hand"] = (0., 0., wrap(s["bw"] - w2))
    pose["pauldron_l"] = (0., 0., s["pau"] + max(-28., min(28., pose["arm_upper"][2] * 0.22)))
    for side, off in (("l", s["lf"]), ("r", s["rf"])):
        n = LEGS[side]; ax, ay = rig.pivot[n[2]][0] + off[0], rig.pivot[n[2]][1] + off[1]; hx, hy, _ = rig.world(pose, n[0]); L = math.dist(rig.pivot[n[0]], rig.pivot[n[1]]) + math.dist(rig.pivot[n[1]], rig.pivot[n[2]]) - 0.5
        heel = 0.0
        if math.dist((hx, hy), (ax, ay)) > L and abs(ax - hx) < L * 0.97: y = hy + math.sqrt(L * L - (ax - hx) ** 2); heel, ay = ay - y, y   # too far: the heel lifts
        if heel > 34: quiet.append("%s heel %.0f" % (side, heel))
        w2 = _two_bones(rig, pose, n, (ax, ay), _side(rig, n) * s.get("k" + side, 1.0), quiet, "leg " + side); pose[n[2]] = (0., 0., wrap(off[2] - heel * 0.45 - w2))
    if s.get("legs") == "w":
        pose["tab_w"] = (0., 0., s["tab"] - s["pel"][2])
        for side, off in (("l", s["lf"]), ("r", s["rf"])):
            n = SIDE[side]; gx, gy = rig.pivot[LEGS[side][2]][0] + off[0], FLOOR[side] - SOLE[2] + off[1]; hx, hy, _ = rig.world(pose, n[0]); L = math.dist(rig.pivot["thigh_n"], rig.pivot["shin_n"]) + math.dist(rig.pivot["shin_n"], rig.pivot["foot_n"]) - 1.0
            roll = off[2]
            for _ in range(24):   # out of reach: he goes up on the ball of the foot, which stays where it is
                v = turn((TOE[0], TOE[1]), roll); ax, ay = gx + TOE[0] - v[0], gy + TOE[1] - v[1]
                if math.dist((hx, hy), (ax, ay)) <= L or gx < hx: break
                roll -= 3.0
            if math.dist((hx, hy), (ax, ay)) > L + 6: warn.append("%s stride short %.0f" % (side, math.dist((hx, hy), (ax, ay)) - L))
            w2 = _two_bones(rig, pose, n, (ax, ay), _side(rig, SIDE["r"]), warn, "leg " + side); pose[n[2]] = (0., 0., wrap(SOLE[0] + roll - w2))
    return pose


FLOOR = {"l": 762.0, "r": 770.0}
TOE = (-44.0, 34.0)   # the ball of the foot from the ankle, foot flat


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return dict(ZERO, **keys[0][1])
    if t >= keys[-1][0]: return dict(ZERO, **keys[-1][1])
    i = next(i for i in range(1, len(keys)) if keys[i][0] >= t); a, b = keys[i - 1], keys[i]; u = EASE[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0])); A, B = dict(ZERO, **a[1]), dict(ZERO, **b[1]); out = {}
    for k in set(A) | set(B):
        if k in ("set", "elbow", "kl", "kr", "nosun", "short", "legs"): v = B.get(k) if u > 0 else A.get(k); out.update({k: v} if v is not None else {}); continue
        if k in A and k in B: out[k] = mix(A[k], B[k], u)
        elif k == "tip": continue   # a held point is only held between two keys that both hold it
        else: out[k] = A.get(k, B.get(k))
    if "tip" in A and "tip" not in B or "tip" in B and "tip" not in A:
        f = lambda s: s["hand"] if "tip" not in s else tuple(p - q - r for p, q, r in zip(s["tip"], turn(TIP, s["bw"]), HAND)); out["hand"] = mix(f(A), f(B), u)
    return out


HAND = [0., 0.]   # the fist's rest joint (build sets it)


def clip(rig: Rig, name: str, keys: list, fx: dict, loop: bool = False, nxt: str = "", hit: float = None, tweak=None, **extra) -> dict:
    end = keys[-1][0]; n = int(round(end * FPS)); ts = [end * i / n for i in range(n + 1)]; warn: list = []; poses = []; sets = []; dark = []; suns = []
    for t in ts:
        s = at(keys, t); s = (tweak(t, s) or s) if tweak else s; sets.append(s.get("set", "a")); suns.append(s.get("ss", 1.)); dark.append((s.get("nosun", 0) or s.get("ss", 1.) < 0.02, s.get("short", 0), s.get("legs", ""), s.get("gone", 0))); poses.append(solve(rig, s, warn))
    for k in sorted({w.rsplit(" ", 1)[0] for w in warn}): print("WARN", name, k, "up to", max(float(w.rsplit(" ", 1)[1]) for w in warn if w.startswith(k)))
    tr = []
    for p in rig.parts:
        ks, prev = [], -120.0 if p == "hand" else 0.0   # the wrist turns on through -190 degrees when he hangs on the sword: every clip counts it from -300 to 60, or the game spins it round between two clips (check_joins.py)
        for t, q, st, no, ss in zip(ts, poses, sets, dark, suns):
            dx, dy, r = q.get(p, (0., 0., 0.)); r = prev + wrap(r - prev); prev = r; on = 0 if (p in SET_A and st == "b") or (p in SET_B and st == "a") or (p == "sun" and no[0]) or (p in ("tabard", "cape_in") and no[1]) or (p == "tabard_k" and not no[1]) or (p in WALK and no[2] != "w") or (p in STAND and no[2] == "w") or (no[3] and p != "ground") else 1
            on = on if p != "sun" else round(on * ss, 3)
            if ks and (ks[-1][4] == 0) != (on == 0): ks.append([round(t - 0.001, 4), *ks[-1][1:4], ks[-1][4], ks[-1][4], "l"])
            ks.append([round(t, 4), round(dx, 2), round(dy, 2), round(r, 2), on, on, "l"])
        mid = -120.0 if p == "hand" else 0.0; off = round((ks[-1][3] - mid) / 360.0) * 360.0
        if off and len(ks) > 2:   # an arm that went all the way round: count the turn off again in its fastest frame, as a hard step, so that the next clip starts from the same number
            j = max(range(1, len(ks)), key=lambda q: abs(ks[q][3] - ks[q - 1][3])); ks = ks[:j] + [[round(ks[j][0] - 0.001, 4), *ks[j][1:6], "l"]] + [[k[0], k[1], k[2], round(k[3] - off, 2), *k[4:]] for k in ks[j:]]
        if p in SET_B and "b" not in sets or p == "tabard_k" and not any(q[1] for q in dark) or p in WALK and not any(q[2] for q in dark): continue   # rig.json "hidden"
        if any(abs(v) > 0.01 for k in ks for v in k[1:4]) or any(k[4] != 1 for k in ks) or p in SET_B or p in WALK: tr.append({"part": p, "keys": ks})
    out = {"duration": round(end, 4), "loop": loop, "tracks": tr, "fx": {**{k: [[0.0, 1.0, "l"], [end, 1.0, "l"]] for k in ("corona", "blaze")}, **fx}, **extra}
    if hit is not None: out["hit"] = hit
    if nxt: out["next"] = nxt
    return out


def pulse(end: float, *spans) -> list:
    out = [[0.0, 0.0, "l"]]
    for a, b in spans:
        if a > 0.002: out.append([round(a - 0.001, 4), 0.0, "l"])
        else: out = []
        out += [[round(a, 4), 1.0, "l"], [round(b, 4), 1.0, "l"]]
        if b < end - 0.002: out.append([round(b + 0.001, 4), 0.0, "l"])
    if out[-1][0] < end: out.append([end, out[-1][1], "l"])
    return out
