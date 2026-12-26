"""The Half-Given's pose solver (after the Pyre Eater's). A clip is a list of keys (t, spec, ease); every frame (60 fps) is solved from the interpolated spec, so feet and hands stay where they are put.
A spec (all from rest; art px for places, degrees for turns, + = clockwise on the screen, he faces left):
  hip (dx, dy, turn)       the body on its two legs     tor, head   turns
  al, ar (upper, fore, hand)   an arm by its turns      pl, pr (dx, dy, hand turn in the world) with wl, wr 0..1: the wrist put at a place of the world (l is the sword hand)
  bl, br  1 or -1: the elbow bends as drawn, or the other way (with pl, pr)      sw   the sword turned in the hand
  fl, fr (dx, dy, turn)    the feet; the ankle finds its own bend (foot()), turn is added to it (+ = toes up)      kl, kr      -1: that knee bends the other way
  fly 0..1                 off the ground: 0 the toes hold the stone, 1 they hang and point on along the shin
  stiff 0..1               how much of the hair's swinging is held back          front 1: the sword arm is drawn in front of him (else behind)
  hot 0..3                 brand, scars, eyes, horns: as drawn, awake, burning, gone out (a drawn swap)      heat 0..3   the blade: black steel, dull red, orange, white
At rest the blade points up and to the left, 114.5 degrees from level (from the grip: -26.5, -58)."""
import math

G, FPS = 4, 60
KEYS = {"hip": 3, "al": 3, "ar": 3, "pl": 3, "pr": 3, "fl": 3, "fr": 3}
SCALARS = ("tor", "head", "sw", "wl", "wr", "stiff", "padl", "padr", "fly")
SIDES = ("kl", "kr", "bl", "br")
STEPS = ("hot", "heat", "front")
SWING = {"hair_a": (70.0, 9.0, -0.007, 0.006, 11.0), "hair_b": (60.0, 6.5, -0.013, 0.012, 22.0), "pad_l": (260.0, 16.0, 0.003, 0.004, 5.0), "pad_r": (240.0, 15.0, 0.003, -0.004, 5.0)}   # stiffness, damping, push of sideways movement, of falling, limit
ARMS = {"l": ("arm_l", "forearm_l", "hand_l", (47.0, 51.0), (46.5, 65.0), (34.0, 73.0)), "r": ("arm_r", "forearm_r", "hand_r", (79.0, 50.0), (84.5, 61.0), (87.0, 75.0))}
LEGS = {"l": ("thigh_l", "shin_l", "foot_l", (55.0, 79.0), (49.5, 94.0), (50.5, 110.0)), "r": ("thigh_r", "shin_r", "foot_r", (68.5, 79.0), (74.5, 95.0), (80.0, 111.0))}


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
    u = 0.0 if b[0] <= a[0] else _ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "s"); o = {q: a[1].get(q, 1) for q in SIDES}; o.update({q: a[1].get(q, 0) for q in STEPS})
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


BALL = (-5.5, 7.0)                                                          # from the ankle to the ball of the foot, flat on the ground
TIGHT, HANGS = 82.0, 134.0                                                 # between shin and foot: as far as an ankle closes, and how it hangs in the air


def foot(shin: float, fly: float) -> tuple:
    """How a foot stands under a shin that rises towards `shin` (degrees over the horizon, 0 = ahead to the hero, 90 = upright, 180 = behind him): (turn of the foot, turn of the toes in the world, how far the ankle is lifted by it).
    Flat while the ankle can close that far; past it the heel comes up and the toes stay on the stone."""
    down = min(0.0, shin - TIGHT); hang = min(0.0, shin - HANGS); t = down + (hang - down) * fly; a = math.radians(-t)
    return t, t * fly, BALL[1] * (math.cos(a) - 1) - BALL[0] * math.sin(a)


def solve(r: Rig, s: dict, sw: dict) -> dict:
    p = {"hip": (s["hip"][0] * G, s["hip"][1] * G, s["hip"][2]), "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"]), "sword": (0, 0, s["sw"])}
    for k in ("l", "r"):
        th, sh, ft, h0, k0, f0 = LEGS[k]; f = s["f" + k]; H, K, F = r.at(*h0), r.at(*k0), r.at(*f0); hx, hy, par = r.world(p, th); L = math.dist(H, K) + math.dist(K, F) - 0.4; up = 0.0; slid = 0.0
        for _ in range(12):                                                # the bend of the ankle lifts it, and that turns the shin again
            y = F[1] + (f[1] - up * (1 - s["fly"])) * G; x = F[0] + f[0] * G; tuck = hy + math.sqrt(max(0.0, L * L - min(abs(x - hx), 0.97 * L) ** 2)); y += (min(y, tuck) - y) * s["fly"]; far = math.sqrt(max(0.0, L * L - (y - hy) ** 2)); gx = hx + max(-far, min(far, x - hx)); slid = abs(x - gx)      # out of reach: in the air the leg is drawn up, on the ground the foot slides in
            r1, r2, _, miss = bones((hx, hy), H, K, F, (gx, y), side_of(H, K, F) * s["k" + k]); vx, vy = rot(K[0] - F[0], K[1] - F[1], r2); t, toe, lift = foot((math.degrees(math.atan2(-vy, -vx)) + 90.0) % 360.0 - 90.0, s["fly"]); up += (lift - up) * 0.5
        p[th] = (0, 0, wrap(r1 - par)); p[sh] = (0, 0, wrap(r2 - r1)); p["knee_" + k] = (0, 0, wrap(r2 - r1) * 0.5); p[ft] = (0, 0, wrap(t + f[2] - r2)); p["toe_" + k] = (0, 0, toe - t)
        if miss > 3 or slid > 3 * G: r.short["leg " + k] = max(r.short.get("leg " + k, 0), miss + slid)
    for k in ("l", "r"): _arm(r, s, p, k)
    for n in ("hair_a", "hair_b"): p[n] = (0, 0, sw.get(n, 0.0) - (s["head"] * 0.6 if n == "hair_a" else 0.0))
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
        pose["_st"] = tuple(s[q] for q in STEPS)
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


def swaps(frames: list, r) -> dict:
    """Which drawing of a part is shown from when: the glowing ones by `hot`, the sword by `heat`, and the whole sword arm once more in front of him."""
    def pic(n: str, st: tuple) -> str:
        hot, heat, front = st; o = n + (f"_h{hot}" if n in r.hots and hot else "") + (f"_t{heat}" if n == "sword" and heat else ""); return o + ("_f" if n in r.fronts and front else "")
    out = {}
    for n in dict.fromkeys(list(r.hots) + list(r.fronts)):
        ks, now = [], n
        for t, p in frames:
            q = pic(n, p["_st"])
            if q != now: now = q; ks.append([t, q])
        if ks: out[n] = ks
    return out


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
    for k, v in b.items(): o[k] = v if k in STEPS or k in SIDES else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def clip(r: Rig, keys: list, dur: float, loop: bool = False, fx: dict = None, post=None, **extra) -> dict:
    r.short = {}; f = bake(r, keys, dur, loop, post); s = swaps(f, r)
    if r.short: print("   short:", {k: round(v / G, 1) for k, v in r.short.items()}, "px in a clip of", dur)
    return dict({"duration": round(dur, 4), "loop": loop, "tracks": tracks(f, r.names), "fx": dict(fx or {})}, **({"swap": s} if s else {}), **extra)


def out(r: Rig, s: dict, ang: float, share: float = 0.97, turn: float = 0.0, k: str = "r") -> dict:
    """s with one arm stretched from its shoulder towards `ang` (degrees, 180 = to the hero, 270 = up, 90 = down), `share` of its length; turn: how the hand hangs."""
    up, _, _, A, E, W = ARMS[k]; p = solve(r, dict(sample([(0.0, s)], 0.0), **{"w" + k: 0.0}), {}); x, y, _ = r.world(p, up); a, e, w = (r.at(*n) for n in (A, E, W)); L = share * (math.dist(a, e) + math.dist(e, w)); c = math.radians(ang)
    return dict(s, **{"w" + k: 1, "p" + k: ((x + L * math.cos(c) - w[0]) / G, (y + L * math.sin(c) - w[1]) / G, turn)})
