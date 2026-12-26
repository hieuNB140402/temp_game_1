"""The Pyre Eater's pose solver (after Bloodmail's). A clip is a list of keys (t, spec, ease); every frame (60 fps) is solved from the interpolated spec, so feet and claws stay where they are put.
A spec (all from rest; art px for places, degrees for turns, + = clockwise on the screen, he faces left):
  hip (dx, dy, turn)       the body on its two legs     tor, head, jaw   turns (jaw: + opens)
  al, ar (upper, fore, hand)   an arm by its turns      pl, pr (dx, dy, hand turn in the world) with wl, wr 0..1: the wrist put at a place of the world
  bl, br  1 or -1: the elbow bends as drawn, or the other way (with pl, pr)
  fl, fr (dx, dy, turn)    the feet                     kl, kr           -1: that knee bends the other way
  ta (a, b, c)             the tail's three turns       stiff 0..1       how much of the swinging is held back
  hot 0..3                 the cracks: as drawn, awake, burning, gone out (a drawn swap)"""
import math

G, FPS = 4, 60
KEYS = {"hip": 3, "al": 3, "ar": 3, "pl": 3, "pr": 3, "fl": 3, "fr": 3, "ta": 3}
SCALARS = ("tor", "head", "jaw", "wl", "wr", "stiff", "padl", "padr")
SIDES = ("kl", "kr", "bl", "br")
SWING = {"tail_a": (70.0, 9.0, 0.006, -0.004, 9.0), "tail_b": (60.0, 7.0, 0.010, -0.008, 14.0), "tail_c": (70.0, 6.5, 0.014, -0.012, 20.0), "pad_l": (260.0, 16.0, 0.003, 0.004, 5.0), "pad_r": (240.0, 15.0, 0.003, -0.004, 5.0)}   # stiffness, damping, push of sideways movement, of falling, limit
ARMS = {"l": ("arm_l", "forearm_l", "hand_l", (39.0, 50.0), (34.0, 66.0), (24.0, 79.5)), "r": ("arm_r", "forearm_r", "hand_r", (90.0, 50.0), (98.0, 65.0), (104.5, 81.0))}
LEGS = {"l": ("thigh_l", "shin_l", "foot_l", (54.0, 85.0), (44.0, 99.0), (48.0, 112.5)), "r": ("thigh_r", "shin_r", "foot_r", (79.0, 85.0), (83.5, 100.0), (86.0, 112.5))}


def _ease(u: float, e: str) -> float:
    if e == "l": return u
    if e == "i": return u * u * u
    if e == "q": return u * u
    if e == "o": return 1 - (1 - u) ** 3
    if e == "b": return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2      # past it and back
    return u * u * (3 - 2 * u)


def _get(s: dict, k: str): return s.get(k, (0.0,) * KEYS[k] if k in KEYS else 0.0)


def sample(keys: list, t: float) -> dict:
    """The ease of a key is how it is reached; hot and the sides of knees and elbows belong to a key from its time on."""
    a = b = keys[0]
    for k in keys:
        if k[0] <= t + 1e-6: a = b = k
        else: b = k; break
    u = 0.0 if b[0] <= a[0] else _ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "s"); o = {q: a[1].get(q, 1) for q in SIDES}; o["hot"] = a[1].get("hot", 0)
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


def side_of(a, k, b) -> float: return 1.0 if (b[0] - a[0]) * (k[1] - a[1]) - (b[1] - a[1]) * (k[0] - a[0]) < 0 else -1.0      # which side of a-b the joint k lies on, as drawn


def bones(a: tuple, a0: tuple, k0: tuple, b0: tuple, goal: tuple, side: float) -> tuple:
    """Two bones a0-k0-b0 (rest) from `a` to `goal`: the world turns of both, where the end is and how far it falls short."""
    l1, l2 = math.dist(a0, k0), math.dist(k0, b0); D = math.dist(a, goal); d = min(l1 + l2 - 0.02, max(abs(l1 - l2) + 0.05, D)); ang = math.atan2(goal[1] - a[1], goal[0] - a[0])
    q = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); u = ang - side * q; kx, ky = a[0] + l1 * math.cos(u), a[1] + l1 * math.sin(u); ex, ey = a[0] + d * math.cos(ang), a[1] + d * math.sin(ang)
    r1 = math.degrees(u - math.atan2(k0[1] - a0[1], k0[0] - a0[0])); r2 = math.degrees(math.atan2(ey - ky, ex - kx) - math.atan2(b0[1] - k0[1], b0[0] - k0[0])); return wrap(r1), wrap(r2), (ex, ey), max(0.0, D - l1 - l2)


def _arm(r: Rig, s: dict, p: dict, k: str) -> None:
    up, fo, ha, S, E, W = ARMS[k]; u, f, h = s["a" + k]; free = [(0.0, 0.0, u), (0.0, 0.0, f), (0.0, 0.0, h)]; w = s["w" + k]
    if w > 0.001:
        s0, e0, w0 = (r.at(*q) for q in (S, E, W)); gx, gy, gt = s["p" + k]; goal = (w0[0] + gx * G, w0[1] + gy * G); t = dict(p); t[up] = (0, 0, 0); sx, sy, par = r.world(t, up); give = 3.0 * G
        far = math.dist((sx, sy), goal) - math.dist(s0, e0) - math.dist(e0, w0); lx = ly = 0.0
        if far > 0: g = min(far + 0.1, give); an = math.atan2(goal[1] - sy, goal[0] - sx); lx, ly = rot(g * math.cos(an), g * math.sin(an), -par); t[up] = (lx, ly, 0); sx, sy, _ = r.world(t, up)
        r1, r2, _, miss = bones((sx, sy), s0, e0, w0, goal, side_of(s0, e0, w0) * s["b" + k]); held = [(lx, ly, wrap(r1 - par)), (0, 0, wrap(r2 - r1)), (0, 0, wrap(gt - r2))]
        if miss > 3 and w > 0.99: r.short["arm " + k] = max(r.short.get("arm " + k, 0), miss)
        free = [(a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, a[2] + wrap(b[2] - a[2]) * w) for a, b in zip(free, held)]
    p[up], p[fo], p[ha] = free


def solve(r: Rig, s: dict, sw: dict) -> dict:
    p = {"hip": (s["hip"][0] * G, s["hip"][1] * G, s["hip"][2]), "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"]), "jaw": (-0.03 * s["jaw"] * G, 0.055 * s["jaw"] * G, -s["jaw"] * 0.55)}
    for k in ("l", "r"):
        th, sh, ft, h0, k0, f0 = LEGS[k]; f = s["f" + k]; H, K, F = r.at(*h0), r.at(*k0), r.at(*f0); hx, hy, par = r.world(p, th); goal = [F[0] + f[0] * G, F[1] + f[1] * G]; L = math.dist(H, K) + math.dist(K, F) - 0.4; heel = 0.0
        if math.dist((hx, hy), goal) > L:                                  # too far: the heel lifts, and what that cannot give the foot slides in; no jump between the two
            gx = hx + (goal[0] - hx) * min(1.0, 0.97 * L / max(1e-6, abs(goal[0] - hx))); y = hy + math.sqrt(max(0.0, L * L - (gx - hx) ** 2)); heel = max(0.0, goal[1] - y); goal = [gx, y]
        r1, r2, _, miss = bones((hx, hy), H, K, F, tuple(goal), side_of(H, K, F) * s["k" + k]); p[th] = (0, 0, wrap(r1 - par)); p[sh] = (0, 0, wrap(r2 - r1)); p[ft] = (0, 0, wrap(f[2] - r2))
        if miss > 3 or heel > 3 * G: r.short["leg " + k] = max(r.short.get("leg " + k, 0), miss + heel)
    for k in ("l", "r"): _arm(r, s, p, k)
    for n, v in zip(("tail_a", "tail_b", "tail_c"), s["ta"]): p[n] = (0, 0, v + sw.get(n, 0.0) - (s["hip"][2] * 0.7 if n == "tail_a" else 0.0))
    for k in ("l", "r"): p["pad_" + k] = (0, 0, s["pad" + k] + sw.get("pad_" + k, 0.0) + max(-26.0, min(26.0, p["arm_" + k][2] * 0.24)))
    return p


def bake(r: Rig, keys: list, dur: float, loop: bool = False, post=None) -> list:
    n = int(round(dur * FPS)); dt = 1.0 / FPS; sw = {k: [0.0, 0.0] for k in SWING}; last: dict = {}; vel: dict = {}; out = []
    for i in range(n * 3 if loop else n + 1):
        t = (i % n) * dt if loop else i * dt; s = sample(keys, t); pose = solve(r, s, {k: v[0] for k, v in sw.items()})
        for k, (stiff, damp, side, fall, lim) in SWING.items():
            x, y, _ = r.world(pose, k); lx, ly = last.get(k, (x, y)); vx, vy = (x - lx) / dt, (y - ly) / dt; ox, oy = vel.get(k, (vx, vy)); ax, ay = (vx - ox) / dt, (vy - oy) / dt; last[k] = (x, y); vel[k] = (vx, vy); hold = 1.0 - s["stiff"]
            left = 1.0 if loop else min(1.0, max(0.0, (dur - t) / 0.18))     # at rest again when the clip ends, or the next one starts with a jump
            sw[k][1] += (-stiff * sw[k][0] - damp * sw[k][1] + (side * ax + fall * ay) * hold) * dt; sw[k][0] = max(-lim, min(lim, sw[k][0] + sw[k][1] * dt)) * (1.0 if hold > 0.02 else 0.9) * (0.8 + 0.2 * left)
        pose["_hot"] = s["hot"]
        if post: pose = post(t, pose) or pose
        if not loop or i >= n * 2: out.append((round((i - n * 2 if loop else i) * dt, 4), pose))
    if loop: out.append((dur, out[0][1]))
    return out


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


def swaps(frames: list, hots: list) -> dict:
    ks, now = [], 0
    for t, p in frames:
        if p["_hot"] != now: now = p["_hot"]; ks.append((t, now))
    return {n: [[t, n + ("", "_h1", "_h2", "_h3")[h]] for t, h in ks] for n in hots} if ks else {}


def span(dur: float, *iv) -> list:
    """1 inside the given spans, else 0"""
    k = [[0.0, 1.0 if any(a <= 0 for a, b in iv) else 0.0, "l"]]
    for a, b in iv:
        if a > 0: k += [[round(a - 0.005, 4), 0.0, "l"], [round(a, 4), 1.0, "l"]]
        if b < dur: k += [[round(b - 0.005, 4), 1.0, "l"], [round(b, 4), 0.0, "l"]]
    return k + [[round(dur, 4), k[-1][1], "l"]]


def pulse(t: float, d: float, w: float = 0.05) -> list: return span(d, (t, min(d, t + w)))


def plus(a: dict, **b) -> dict:
    """a with b added to it"""
    o = dict(a)
    for k, v in b.items(): o[k] = v if k == "hot" or k in SIDES else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def clip(r: Rig, keys: list, dur: float, loop: bool = False, fx: dict = None, post=None, **extra) -> dict:
    r.short = {}; f = bake(r, keys, dur, loop, post); s = swaps(f, r.hots)
    if r.short: print("   short:", {k: round(v / G, 1) for k, v in r.short.items()}, "px in a clip of", dur)
    return dict({"duration": round(dur, 4), "loop": loop, "tracks": tracks(f, r.names), "fx": dict(fx or {})}, **({"swap": s} if s else {}), **extra)
