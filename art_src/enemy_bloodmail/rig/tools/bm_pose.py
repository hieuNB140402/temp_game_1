"""Bloodmail's pose solver. A clip is a list of keys (t, spec, ease); every frame (60 fps) is solved from the interpolated spec, so feet and hands stay where they are put.
A spec (all from rest; art px for places, degrees for turns, + = clockwise on the screen, he faces left):
  hip (dx, dy, turn)     the body on its two legs        tor, head    turns of the chest on the hip and of the head on the chest
  gl (dx, dy, turn)      the glaive, held at the near fist: a place in the world and its turn (0 as drawn, +33 level towards the hero, +123 straight up, -57 straight down)
  sl                     how far the shaft has slid through the near hand (px): the blade is that much nearer to it
  fg 0..1, gd            the far hand on the shaft (1) `gd` px ahead of the near fist (towards the blade), or free (0) at fu, ff, fh (upper arm, forearm, hand)
  lf, rf (dx, dy, turn)  the far and the near foot       kl, kr       -1: that knee bends the other way
  tab                    the tabard                      stiff        0..1: how much of the swinging is held back
  hot 0 / 1 / 2 / 3      the cracks: as drawn, awake, burning, run dry (a drawn swap)"""
import math

G = 6
FPS = 60
KEYS = {"hip": 3, "gl": 3, "lf": 3, "rf": 3}
SCALARS = ("sl", "tor", "head", "fg", "gd", "fu", "ff", "fh", "tab", "stiff", "pn", "pf")
REST = {"gd": 13.0}
SWING = {"tab": (90.0, 8.0, 0.02, 0.0, 24.0), "pad_near": (260.0, 16.0, 0.004, 0.006, 7.0), "pad_far": (240.0, 15.0, 0.004, -0.006, 7.0)}   # stiffness, damping, push of sideways movement, of falling, limit
GRIP, NEAR = (43.6, 40.4), ("near_upper", "near_fore", "near_hand", (40.5, 26.0), (44.2, 31.2), (44.0, 38.6))
FAR = ("far_upper", "far_fore", "far_hand", (24.0, 25.5), (22.2, 31.6), (21.3, 37.6))
LEGS = {"l": ("thigh_far", "shin_far", "foot_far", (27.5, 40.5), (26.3, 49.3), (26.2, 56.3)), "r": ("thigh_near", "shin_near", "foot_near", (37.5, 40.5), (38.8, 49.3), (40.2, 57.2))}
AXIS = (-0.836, 0.548)       # along the shaft, towards the blade, as drawn
TIP, HEAD = (17.0, 57.6), (30.5, 48.0)
HOTS = ("far_fore", "pad_far", "shin_far", "shin_near", "hips", "torso", "head", "pad_near", "near_fore", "glaive")


def tip(x: float, y: float, a: float, sl: float = 0.0) -> tuple:
    """gl for a glaive whose point is at (x, y) of the cell, turned by a."""
    vx, vy = rot(TIP[0] - GRIP[0] - AXIS[0] * sl, TIP[1] - GRIP[1] - AXIS[1] * sl, a); return x - vx - GRIP[0], y - vy - GRIP[1], a


def _ease(u: float, e: str) -> float:
    if e == "l": return u
    if e == "i": return u * u * u
    if e == "q": return u * u
    if e == "o": return 1 - (1 - u) ** 3
    if e == "b": return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2      # past it and back
    return u * u * (3 - 2 * u)


def _get(s: dict, k: str): return s.get(k, (0.0,) * KEYS[k] if k in KEYS else REST.get(k, 0.0))


def sample(keys: list, t: float) -> dict:
    """The ease of a key is how it is reached; hot, kl, kr, hide belong to a key from its time on."""
    a = b = keys[0]
    for k in keys:
        if k[0] <= t + 1e-6: a = b = k
        else: b = k; break
    u = 0.0 if b[0] <= a[0] else _ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "s"); o = {q: a[1].get(q, 1 if q[0] == "k" else 0) for q in ("hot", "kl", "kr")}
    for k in list(KEYS) + list(SCALARS):
        x, y = _get(a[1], k), _get(b[1], k); o[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if k in KEYS else x + (y - x) * u
    return o


def rot(x: float, y: float, a: float) -> tuple: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return x * c - y * s, x * s + y * c


def wrap(a: float) -> float: return (a + 180.0) % 360.0 - 180.0


class Rig:
    at = None                                                              # art px -> rig px (build.to_rig)

    def __init__(self, parts: dict):
        self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}; self.parent = {n: p["parent"] for n, p in parts.items()}; self.names = list(parts); self.short: dict = {}

    def world(self, pose: dict, n: str) -> tuple:
        par = self.parent[n]; dx, dy, r = pose.get(n, (0.0, 0.0, 0.0))[:3]; px, py = self.pivot[par] if par else (0.0, 0.0)
        lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        if not par: return lx, ly, r
        x, y, a = self.world(pose, par); vx, vy = rot(lx, ly, a); return x + vx, y + vy, a + r


def bones(a: tuple, a0: tuple, k0: tuple, b0: tuple, goal: tuple, side: float) -> tuple:
    """Two bones a0-k0-b0 (rest) from `a` to `goal`: the world turns of both, where the end is and how far it falls short."""
    l1, l2 = math.dist(a0, k0), math.dist(k0, b0); D = math.dist(a, goal); d = min(l1 + l2 - 0.02, max(abs(l1 - l2) + 0.05, D)); ang = math.atan2(goal[1] - a[1], goal[0] - a[0])
    q = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); u = ang - side * q; kx, ky = a[0] + l1 * math.cos(u), a[1] + l1 * math.sin(u); ex, ey = a[0] + d * math.cos(ang), a[1] + d * math.sin(ang)
    r1 = math.degrees(u - math.atan2(k0[1] - a0[1], k0[0] - a0[0])); r2 = math.degrees(math.atan2(ey - ky, ex - kx) - math.atan2(b0[1] - k0[1], b0[0] - k0[0])); return wrap(r1), wrap(r2), (ex, ey), max(0.0, D - l1 - l2)


def _arm(r: Rig, p: dict, arm: tuple, goal: tuple, side: float, give: float) -> tuple:
    """Turns an arm so that its wrist reaches `goal` (rig px); the shoulder gives up to `give` px. Returns the forearm's world turn and what is missing (rig px)."""
    up, fo, ha, S, E, W = arm; s0, e0, w0 = (r.at(*q) for q in (S, E, W)); p[up] = (0, 0, 0); sx, sy, par = r.world(p, up); far = math.dist((sx, sy), goal) - math.dist(s0, e0) - math.dist(e0, w0)
    if far > 0:
        g = min(far + 0.1, give * G); u = math.atan2(goal[1] - sy, goal[0] - sx); lx, ly = rot(g * math.cos(u), g * math.sin(u), -par); p[up] = (lx, ly, 0.0); sx, sy, _ = r.world(p, up)
    r1, r2, end, miss = bones((sx, sy), s0, e0, w0, goal, side); p[up] = (*p[up][:2], wrap(r1 - par)); p[fo] = (0, 0, wrap(r2 - r1)); return r2, end, miss


def solve(r: Rig, s: dict, sw: dict) -> dict:
    p = {"hip": (s["hip"][0] * G, s["hip"][1] * G, s["hip"][2]), "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"])}; ha = s["hip"][2]
    p["tab"] = (0, 0, s["tab"] + sw.get("tab", 0.0) - ha * 0.8)
    for k in ("l", "r"):
        th, sh, ft, h0, k0, f0 = LEGS[k]; f = s[k + "f"]; H, K, F = r.at(*h0), r.at(*k0), r.at(*f0); hx, hy, par = r.world(p, th); goal = [F[0] + f[0] * G, F[1] + f[1] * G]; L = math.dist(H, K) + math.dist(K, F) - 0.4; heel = 0.0
        far = math.dist((hx, hy), goal)
        if far > L:                                                        # too far: the heel lifts, and what that cannot give the foot slides in; no jump between the two
            gx = hx + (goal[0] - hx) * min(1.0, 0.97 * L / max(1e-6, abs(goal[0] - hx))); y = hy + math.sqrt(max(0.0, L * L - (gx - hx) ** 2)); heel = max(0.0, goal[1] - y); goal = [gx, y]
        r1, r2, _, miss = bones((hx, hy), H, K, F, tuple(goal), -s["k" + k]); p[th] = (0, 0, wrap(r1 - par)); p[sh] = (0, 0, wrap(r2 - r1)); p[ft] = (0, 0, wrap(f[2] - 40.0 * math.tanh(heel / 36.0) - r2))
        if miss > 3 or heel > 40: r.short["leg " + k] = max(r.short.get("leg " + k, 0), miss + heel)
    dx, dy, ga = s["gl"]; ga = (ga + 150.0) % 360.0 - 150.0; g0, w0 = r.at(*GRIP), r.at(*NEAR[5]); grip = (g0[0] + dx * G, g0[1] + dy * G); hand = 0.35 * ga; off = rot(w0[0] - g0[0], w0[1] - g0[1], hand); goal = (grip[0] + off[0], grip[1] + off[1])
    r2, end, miss = _arm(r, p, NEAR, goal, 1.0, 2.0); grip = (end[0] - off[0], end[1] - off[1]); p["near_hand"] = (0, 0, wrap(hand - r2)); sx, sy = rot(-AXIS[0] * s["sl"] * G, -AXIS[1] * s["sl"] * G, ga - hand); p["glaive"] = (sx, sy, wrap(ga - hand))
    if miss > 3: r.short["near arm"] = max(r.short.get("near arm", 0), miss)
    ta = r.world(p, "torso")[2]; free = {"far_upper": (0, 0, s["fu"]), "far_fore": (0, 0, s["ff"]), "far_hand": (0, 0, s["fh"])}
    if s["fg"] > 0.001:
        ax, ay = rot(*AXIS, ga); q = (grip[0] + ax * s["gd"] * G, grip[1] + ay * s["gd"] * G); w1 = r.at(*FAR[5]); h1 = r.at(20.8, 39.8); hang = ga * 0.6 + 60.0; o = rot(w1[0] - h1[0], w1[1] - h1[1], hang); t = dict(p); r2, _, miss = _arm(r, t, FAR, (q[0] + o[0], q[1] + o[1]), 1.0, 2.5)
        held = {"far_upper": t["far_upper"], "far_fore": t["far_fore"], "far_hand": (0, 0, wrap(hang - r2))}; u = s["fg"]
        if miss > 4 and u > 0.99: r.short["far arm"] = max(r.short.get("far arm", 0), miss)
        for n in free: a, b = free[n], held[n]; free[n] = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + wrap(b[2] - a[2]) * u)
    p.update(free)
    p["pad_near"] = (0, 0, s["pn"] + sw.get("pad_near", 0.0) + max(-24.0, min(24.0, p["near_upper"][2] * 0.2))); p["pad_far"] = (0, 0, s["pf"] + sw.get("pad_far", 0.0) + max(-20.0, min(20.0, p["far_upper"][2] * 0.2)))
    return p


def bake(r: Rig, keys: list, dur: float, loop: bool = False, post=None) -> list:
    n = int(round(dur * FPS)); dt = 1.0 / FPS; sw = {k: [0.0, 0.0] for k in SWING}; last: dict = {}; vel: dict = {}; out = []
    for i in range(n * 3 if loop else n + 1):
        t = (i % n) * dt if loop else i * dt; s = sample(keys, t); pose = solve(r, s, {k: v[0] for k, v in sw.items()})
        for k, (stiff, damp, side, fall, lim) in SWING.items():
            x, y, _ = r.world(pose, k); lx, ly = last.get(k, (x, y)); vx, vy = (x - lx) / dt, (y - ly) / dt; ox, oy = vel.get(k, (vx, vy)); ax, ay = (vx - ox) / dt, (vy - oy) / dt; last[k] = (x, y); vel[k] = (vx, vy); hold = 1.0 - s["stiff"]
            sw[k][1] += (-stiff * sw[k][0] - damp * sw[k][1] + (side * ax + fall * ay) * hold) * dt; sw[k][0] = max(-lim, min(lim, sw[k][0] + sw[k][1] * dt)) * (1.0 if hold > 0.02 else 0.9)
        pose["_hot"] = s["hot"]
        if post: pose = post(t, pose) or pose
        if not loop or i >= n * 2: out.append((round((i - n * 2 if loop else i) * dt, 4), pose))
    if loop: out.append((dur, out[0][1]))
    return out


def local(r: Rig, pose: dict, n: str, x: float, y: float, a: float) -> tuple:
    """The joint values that put part n at a place and turn of the world, whatever its parent does."""
    par = r.parent[n]; px, py, pa = r.world(pose, par) if par else (0.0, 0.0, 0.0); vx, vy = rot(x - px, y - py, -pa); ox, oy = r.pivot[par] if par else (0.0, 0.0)
    return vx - (r.pivot[n][0] - ox), vy - (r.pivot[n][1] - oy), wrap(a - pa)


def collapse(r: Rig, drops: dict, G0: float = 2300.0):
    """A `post` for bake(): the armour comes apart. drops: {part: (let go at, vx, vy, spin, how it comes to lie, how high the heap is there)} in rig px, s, degrees; every part that is not
    named goes with its parent. A piece falls, strikes the floor, hops once and lies down."""
    st: dict = {}; floor = r.at(0, 61.6)[1]
    def post(t: float, pose: dict) -> dict:
        for n in r.names:
            if n not in drops: continue
            t0, vx, vy, w, lie, up = drops[n]
            pose.setdefault(n, (0.0, 0.0, 0.0))
            if t < t0: st[n] = [*r.world(pose, n), vx, vy, w, 0, t]; continue
            s = st.get(n) or [*r.world(pose, n), vx, vy, w, 0, t]; dt = t - s[7]; s[7] = t; s[4] += G0 * dt; s[0] += s[3] * dt; s[1] += s[4] * dt; s[2] += s[5] * dt
            c, q = math.cos(math.radians(s[2])), math.sin(math.radians(s[2])); low = s[1] + max(px * q + py * c for px, py in r.points[n]); base = floor - up * G
            if low > base:
                s[1] -= low - base; s[6] += 1
                if s[4] > 150 and s[6] < 3: s[4] *= -0.24; s[3] *= 0.45; s[5] *= -0.35
                else: s[4] = 0.0; s[3] *= 0.75; s[5] = 0.0
            if s[6]: s[2] += wrap(lie - s[2]) * min(1.0, dt * 13)
            st[n] = s; pose[n] = local(r, pose, n, s[0], s[1], s[2])
        return pose
    return post


def gone(n: str, a: float, b: float):
    """A `post` for bake(): part n and all it carries is not there from a to b s (an effect sheet shows it somewhere else)."""
    def post(t: float, pose: dict) -> dict:
        q = pose.get(n, (0.0, 0.0, 0.0)); k = 0.001 if a - 1e-6 <= t < b - 1e-6 else 1.0; pose[n] = (*q[:3], k, k); return pose
    return post


def tracks(frames: list, names: list) -> list:
    out = []
    for n in names:
        prev = 0.0; ks = []
        for t, p in frames:
            if n not in p: continue
            a = prev + wrap(p[n][2] - prev); prev = a; ks.append([t, round(p[n][0], 2), round(p[n][1], 2), round(a, 2), *([round(v, 3) for v in p[n][3:5]] or [1.0, 1.0]), "l"])
        ks = [q for a, k in zip([None] + ks[:-1], ks) for q in ([[round(k[0] - 0.001, 4), *a[1:]], k] if a and abs(a[4] - k[4]) > 0.5 else [k])]   # gone or back at one stroke
        off = round(ks[-1][3] / 360.0) * 360.0 if ks else 0.0
        if off and len(ks) > 2:   # it went all the way round: the turn is counted off in its fastest frame, as a hard step, or the next clip spins it back
            j = max(range(1, len(ks)), key=lambda q: abs(ks[q][3] - ks[q - 1][3])); ks = ks[:j] + [[round(ks[j][0] - 0.001, 4), *ks[j][1:]]] + [[*k[:3], round(k[3] - off, 2), *k[4:]] for k in ks[j:]]
        if any(abs(v) > 0.01 for k in ks for v in k[1:4]) or any(abs(v - 1) > 0.002 for k in ks for v in k[4:6]): out.append({"part": n, "keys": ks})
    return out


def swaps(frames: list) -> dict:
    ks, now = [], 0
    for t, p in frames:
        if p["_hot"] != now: now = p["_hot"]; ks.append((t, now))
    return {n: [[t, n + ("", "_h1", "_h2", "_h3")[h]] for t, h in ks] for n in HOTS} if ks else {}


def span(dur: float, *iv) -> list:
    """1 inside the given spans, else 0"""
    k = [[0.0, 1.0 if any(a <= 0 for a, b in iv) else 0.0, "l"]]
    for a, b in iv:
        if a > 0: k += [[round(a - 0.005, 4), 0.0, "l"], [round(a, 4), 1.0, "l"]]
        if b < dur: k += [[round(b - 0.005, 4), 1.0, "l"], [round(b, 4), 0.0, "l"]]
    return k + [[round(dur, 4), k[-1][1], "l"]]


def clip(r: Rig, keys: list, dur: float, loop: bool = False, fx: dict = None, post=None, **extra) -> dict:
    r.short = {}; f = bake(r, keys, dur, loop, post); s = swaps(f)
    if r.short: print("   short:", {k: round(v / G, 1) for k, v in r.short.items()}, "px in a clip of", dur)
    return dict({"duration": round(dur, 4), "loop": loop, "tracks": tracks(f, r.names), "fx": dict(fx or {})}, **({"swap": s} if s else {}), **extra)
