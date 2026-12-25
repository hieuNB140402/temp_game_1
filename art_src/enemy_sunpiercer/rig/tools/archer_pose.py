"""The Sunpiercer's body solver. A clip is a list of whole-body specs at a few moments; clip() turns every frame (60 fps) into joint turns, so the soles never slide and the hands stay on bow and string.
A spec (all optional; rig px, 4 = 1 art px; + rot = clockwise; he faces left):
  set "s" (the standing picture) or "d" (the one at full draw): a drawn swap, no blend. Swap in the middle of a fast step. The other set is hidden by its pelvis (a hidden joint hides all that hangs from it).
  pel (x, y, rot), tor, lift (x, y) the chest on the hips, head (x, y, rot), lf / rf (x, y, rot) the feet from their rest places in that set, kl / kr -1: that knee bends the other way, flap: the cloth
  fol 1: the hands' rest places ride on the chest instead of standing in the world (for blows and falls); flat, mir: see string_arm(); cl 1 (set d): the free hand is pressed under the ring in his chest
  bh (x, y) the bow hand from its rest place, bw the bow's world turn
  set s: rh (x, y) the free hand, rw its world turn
  set d: pull 0..1 the string; on 1..0 how far the pulling hand is on the string, else it is at sh (x, y) from its place at full draw, shw its turn; arr 1: an arrow lies on the string; gone 1: nothing of him is drawn (a sheet has taken his place); es -1: the elbow of the pulling arm hangs down (off the string); el 1..-1 swings that elbow from one side to the other through the folded arm (only while the hand is near the shoulder)"""
import math

FPS = 60.0
G, FEET, ANCHOR = 4, (66.0, 124.0), (480.0, 760.0)
SHIFT = {"s": 0.0, "d": 5.0}   # the second picture is laid 5 px to the right: there both pictures have the front foot on the same stones
LEGS = {k: {"l": (k + "_thigh_l", k + "_shin_l", k + "_foot_l"), "r": (k + "_thigh_r", k + "_shin_r", k + "_foot_r")} for k in "sd"}
ZERO = {"pel": (0., 0., 0.), "tor": 0., "lift": (0., 0.), "head": (0., 0., 0.), "lf": (0., 0., 0.), "rf": (0., 0., 0.), "flap": 0., "bh": (0., 0.), "bw": 0., "rh": (0., 0.), "rw": 0., "pull": 1., "on": 1., "sh": (0., 0.), "shw": 0., "pau": 0., "fol": 0., "cl": 0., "el": 1., "flat": 0., "mir": 0., "aim": 0., "grab": 0.}
STEP = ("set", "gone", "kl", "kr", "arr", "eb", "es")
EASE = {"l": lambda u: u, "s": lambda u: u * u * (3 - 2 * u), "i": lambda u: u * u * u, "o": lambda u: 1 - (1 - u) ** 3, "q": lambda u: u * u}
NOCK0, NOCK1, PULLS = 44.5, 64.5, 9


def to_rig(x: float, y: float, k: str = "s") -> tuple: return ANCHOR[0] + (x + SHIFT[k] - FEET[0]) * G, ANCHOR[1] + (y - FEET[1]) * G


def wrap(a: float) -> float: return (a + 180.0) % 360.0 - 180.0


def turn(v: tuple, a: float) -> tuple: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def mix(a, b, u: float): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


class Rig:
    def __init__(self, parts: dict): self.parts = parts; self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}; self.parent = {n: p["parent"] for n, p in parts.items()}

    def world(self, pose: dict, n: str) -> tuple:
        par = self.parent[n]; dx, dy, rot = pose.get(n, (0., 0., 0.))[:3]; px, py = self.pivot[par] if par else (0., 0.); lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        if not par: return lx, ly, rot
        x, y, a = self.world(pose, par); v = turn((lx, ly), a); return x + v[0], y + v[1], a + rot

    def point(self, pose: dict, n: str, local: tuple) -> tuple: x, y, a = self.world(pose, n); v = turn(local, a); return x + v[0], y + v[1]


def bones(rig: Rig, pose: dict, names: tuple, goal: tuple, bend: float, warn: list, what: str) -> float:
    """Turns the first two joints of `names` so that the third sits at goal; returns the world turn the second one ends with."""
    a, b, c = names; sx, sy, par = rig.world(dict(pose, **{a: (*pose.get(a, (0., 0., 0.))[:2], 0.)}), a); P = rig.pivot; v1 = (P[b][0] - P[a][0], P[b][1] - P[a][1]); v2 = (P[c][0] - P[b][0], P[c][1] - P[b][1]); l1, l2 = math.hypot(*v1), math.hypot(*v2); d = math.dist((sx, sy), goal)
    if d > l1 + l2 + 5: warn.append("%s short %.0f" % (what, d - l1 - l2))
    d = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.1, d)); base = math.atan2(goal[1] - sy, goal[0] - sx); a1 = base + math.pi - bend * (math.pi - math.acos(max(-1., min(1., (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))); ex, ey = sx + l1 * math.cos(a1), sy + l1 * math.sin(a1)
    a2 = math.atan2(sy + d * math.sin(base) - ey, sx + d * math.cos(base) - ex); w1, w2 = math.degrees(a1 - math.atan2(v1[1], v1[0])), math.degrees(a2 - math.atan2(v2[1], v2[0])); o = pose.get(a, (0., 0., 0.)); pose[a], pose[b] = (o[0], o[1], wrap(w1 - par)), (0., 0., wrap(w2 - w1)); return w2


def string_arm(rig: Rig, pose: dict, s: dict, H: tuple, sg: float) -> None:
    """The arm that draws the string: its three parts hang from the chest one by one, so that it can turn towards us and look shorter. flat 1: the elbow travels level with the arrow, straight back past the shoulder, as an archer's does (the
    forearm lies along the arrow all the way); let go, the hand swings on outwards round the elbow. flat 0: the plain two-bone arm (es, el say where the elbow points). mir 1: the forearm's other side is seen (the hand is behind him)."""
    P = rig.pivot; A, B, C = P["d_upper_s"], P["d_fore_s"], P["d_hand_s"]; T = rig.world(pose, "d_torso"); v = turn((A[0] - P["d_torso"][0], A[1] - P["d_torso"][1]), T[2]); S = (T[0] + v[0], T[1] + v[1]); r1, r2 = (B[0] - A[0], B[1] - A[1]), (C[0] - B[0], C[1] - B[1]); l1, l2 = math.hypot(*r1), math.hypot(*r2)
    d = max(abs(l1 - l2) + 0.4, min(l1 + l2 - 0.1, math.dist(S, H))); base = math.atan2(H[1] - S[1], H[0] - S[0]); a1 = base + math.pi - sg * s.get("es", 1.0) * s["el"] * (math.pi - math.acos(max(-1., min(1., (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))); E = (S[0] + l1 * math.cos(a1), S[1] + l1 * math.sin(a1)); f = s["flat"]; up = s["aim"] * f   # aim: how far the arrow points up; the arm is worked out as if it were level, then turned with it
    if up: H, E = [(S[0] + q[0], S[1] + q[1]) for q in (turn((p[0] - S[0], p[1] - S[1]), -up) for p in (H, E))]
    if f > 0:
        q = 1.0 - s["pull"] * s["on"]; x = min(H[0] - r2[0] * (1 - 0.1 * q), S[0] + r1[0]); E = mix(E, (x, S[1] + (H[1] - r2[1] - 12.0 * q - S[1]) * (1.0 if s["on"] > 0.5 else 0.5)), f)
    v1, v2 = (E[0] - S[0], E[1] - S[1]), (H[0] - E[0], H[1] - E[1])
    def limb(v: tuple, r: tuple, free: float, neg: float) -> tuple:   # its turn and its signed length for a part whose rest is r
        k = math.hypot(*v) / math.hypot(*r); sx = max(0.22, min(1.12, k)) * (neg if free < 0.5 else math.copysign(1.0, v[0] * r[0])); w = wrap(math.degrees(math.atan2(v[1], v[0]) - math.atan2(r[1], r[0] * math.copysign(1.0, sx)))); return (max(-38., min(38., w)), sx) if free >= 0.5 else (w, sx)
    w1, k1 = limb(v1, r1, f, 1.0); w2, k2 = limb(v2, r2, f, -1.0 if s["mir"] > 0.5 else 1.0)
    if f <= 0: k1, k2 = 1.0, math.copysign(1.0, k2); u = turn((r2[0] * k2, r2[1]), w2); H = (E[0] + u[0], E[1] + u[1])
    if up: H, E = [(S[0] + q[0], S[1] + q[1]) for q in (turn((p[0] - S[0], p[1] - S[1]), up) for p in (H, E))]; w1, w2 = w1 + up, w2 + up
    def put(n: str, X: tuple, w: float, k: float) -> None: q = turn((X[0] - T[0], X[1] - T[1]), -T[2]); pose[n] = (q[0] - P[n][0] + P["d_torso"][0], q[1] - P[n][1] + P["d_torso"][1], wrap(w - T[2]), k)
    put("d_upper_s", S, w1, k1); put("d_fore_s", E, w2, k2); m = math.copysign(1.0, k2); put("d_hand_s", H, w2 if m < 0 else mix(s["shw"], s["bw"], s["on"]), m)


def side(rig: Rig, n: tuple) -> float: a, b, c = (rig.pivot[k] for k in n); return 1.0 if (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0]) >= 0 else -1.0


def solve(rig: Rig, s: dict, warn: list) -> dict:
    s = dict(ZERO, **s); k = s.get("set", "s"); pose = {k + "_pelvis": s["pel"], k + "_torso": (*s["lift"], s["tor"]), k + "_head": s["head"]}; P = rig.pivot
    for i, f in enumerate(("l", "r", "c")): pose["%s_flap_%s" % (k, f)] = (0., 0., s["flap"] * (1.0, 1.25, 0.8)[i] - s["pel"][2] * 0.6)
    def home(j: str, off: tuple) -> tuple: c = rig.point(pose, k + "_torso", (P[j][0] - P[k + "_torso"][0], P[j][1] - P[k + "_torso"][1])); q = mix(P[j], c, s["fol"]); return q[0] + off[0], q[1] + off[1]
    if k == "s":
        n = ("s_upper_l", "s_fore_l", "s_hand_l"); w = bones(rig, pose, n, home(n[2], s["bh"]), s.get("eb", side(rig, n)), warn, "bow arm"); pose[n[2]] = (0., 0., wrap(s["bw"] - w))
        n = ("s_upper_r", "s_fore_r", "s_hand_r"); w = bones(rig, pose, n, home(n[2], s["rh"]), s.get("es", side(rig, n)), warn, "free arm"); pose[n[2]] = (0., 0., wrap(s["rw"] - w))
        pose["s_paul_l"] = (0., 0., s["pau"] + max(-24., min(24., pose["s_upper_l"][2] * 0.25))); pose["s_paul_r"] = (0., 0., s["pau"] + max(-24., min(24., pose["s_upper_r"][2] * 0.25)))
    else:
        n = ("d_upper_b", "d_fore_b", "d_hand_b"); w = bones(rig, pose, n, home(n[2], s["bh"]), s.get("eb", side(rig, n)), warn, "bow arm"); pose[n[2]] = (0., 0., wrap(s["bw"] - w)); pull = s["pull"]
        gx = (NOCK0 + (NOCK1 - NOCK0) * pull + 10.0, 41.5); q = to_rig(*gx, "d"); on = rig.point(pose, "d_bow", (q[0] - P["d_bow"][0], q[1] - P["d_bow"][1])); n = ("d_upper_s", "d_fore_s", "d_hand_s"); free = home(n[2], s["sh"]); r = mix(to_rig(81, 64, "d"), to_rig(74.5, 54, "d"), s["grab"]); free = mix(free, rig.point(pose, "d_torso", (r[0] - P["d_torso"][0], r[1] - P["d_torso"][1])), s["cl"])
        string_arm(rig, pose, s, mix(free, on, s["on"]), side(rig, n)); q_ = pose["d_upper_s"][2]; pose["d_paul_s"] = (0., 0., 0.3 * q_ if abs(q_) < 150 else 0.3 * math.copysign(300 - 0. - abs(q_), q_)); pose["d_arrow"] = (-(1.0 - pull) * (NOCK1 - NOCK0) * G, 0., 0.)
    for f, off in (("l", s["lf"]), ("r", s["rf"])):
        n = LEGS[k][f]; ax, ay = P[n[2]][0] + off[0], P[n[2]][1] + off[1]; hx, hy, _ = rig.world(pose, n[0]); L = math.dist(P[n[0]], P[n[1]]) + math.dist(P[n[1]], P[n[2]]) - 0.3; heel = 0.0
        if math.dist((hx, hy), (ax, ay)) > L and abs(ax - hx) < L * 0.98: y = hy + math.sqrt(L * L - (ax - hx) ** 2); heel, ay = ay - y, y   # out of reach: the heel lifts
        if heel > 16: warn.append("%s heel %.0f" % (f, heel))
        w = bones(rig, pose, n, (ax, ay), side(rig, n) * s.get("k" + f, 1.0), warn, "leg " + f); pose["%s_knee_%s" % (k, f)] = (0., 0., 0.5 * pose[n[1]][2]); pose[n[2]] = (0., 0., wrap(off[2] - heel * 0.4 - w))
    return pose


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return dict(ZERO, **keys[0][1])
    if t >= keys[-1][0]: return dict(ZERO, **keys[-1][1])
    i = next(i for i in range(1, len(keys)) if keys[i][0] >= t); a, b = keys[i - 1], keys[i]; u = EASE[b[2]]((t - a[0]) / max(1e-6, b[0] - a[0])); A, B = dict(ZERO, **a[1]), dict(ZERO, **b[1]); out = {}
    if u < 1 and A.get("set", "s") != B.get("set", "s"): return A   # the other picture takes over at its own key, never half way
    for k in set(A) | set(B):
        if k in STEP: v = A.get(k) if u < 1 and (k in ("arr", "set", "gone") or A.get("set", "s") != B.get("set", "s")) else B.get(k); out.update({k: v} if v is not None else {})
        else: out[k] = mix(A[k], B[k], u)
    return out


def clip(rig: Rig, name: str, keys: list, fx: dict, loop: bool = False, nxt: str = "", hit: float = None, tweak=None, **extra) -> dict:
    """A key with another "set" than the one before it takes over right after that one: write the last pose of the old set, then, 1/60 s later, the first of the new."""
    end = keys[-1][0]; n = int(round(end * FPS)); ts = [end * i / n for i in range(n + 1)]; warn: list = []; poses, sets, arr, pulls = [], [], [], []
    for t in ts:
        s = at(keys, t); s = (tweak(t, s) or s) if tweak else s; k = s.get("set", "s"); sets.append("" if s.get("gone") else k); arr.append(1 if k == "d" and s.get("arr") else 0); pulls.append(int(round(max(0., min(1., s["pull"])) * (PULLS - 1))) if k == "d" else 0); poses.append(solve(rig, s, warn))
    for k in sorted({w.rsplit(" ", 1)[0] for w in warn}): print("WARN", name, k, "up to", max(float(w.rsplit(" ", 1)[1]) for w in warn if w.startswith(k)))
    tr = []
    for p in rig.parts:
        ks, prev = [], 0.0
        for t, q, k, a in zip(ts, poses, sets, arr):
            dx, dy, r, k_ = (*q.get(p, (0., 0., 0.)), 1.0)[:4]; r = prev + wrap(r - prev); prev = r; on = float(k == p[0]) if p in ("s_pelvis", "d_pelvis") else float(a) if p == "d_arrow" else 1.0
            if ks and ks[-1][5] != on: ks.append([round(t - 0.001, 4), *ks[-1][1:6], "l"])
            ks.append([round(t, 4), round(dx, 2), round(dy, 2), round(r, 2), round(on * k_, 3), on, "l"])
        if p in ("s_pelvis", "d_pelvis", "d_arrow") or any(abs(v) > 0.01 for k in ks for v in (*k[1:4], k[4] - 1.0)): tr.append({"part": p, "keys": ks})
    out = {"duration": round(end, 4), "loop": loop, "tracks": tr, "fx": {**burn(end, ts, sets), **fx}, **extra}
    if "d" in sets: st = [[0.0, "d_str_%d" % pulls[0]]]; [st.append([round(t, 4), "d_str_%d" % p]) for t, p in zip(ts, pulls) if st[-1][1] != "d_str_%d" % p]; out["swap"] = {"d_str_0": st}
    if hit is not None: out["hit"] = hit
    if nxt: out["next"] = nxt
    return out


def burn(end: float, ts: list, sets: list) -> dict:
    """The standing fires (the ring in the chest, the bow): one looped sheet each for either set."""
    out = {}
    for k in "sd":
        v = [[round(t, 4), float(q == k), "l"] for t, q in zip(ts, sets)]; keep = [v[0]] + [w for i in range(1, len(v)) for w in ([[round(v[i][0] - 0.001, 4), v[i - 1][1], "l"], v[i]] if v[i][1] != v[i - 1][1] else [])] + [[round(end, 4), v[-1][1], "l"]]; out["ring_" + k] = out["bow_" + k] = keep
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
