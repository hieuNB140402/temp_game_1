"""The Black Tide Caller's pose solver. A clip is a list of keys (t, spec, ease); every frame (60 fps) is solved from the interpolated spec, so the feet and the foot of the
staff stay where they are put. A spec (all from rest; art px for places, degrees for turns, + = clockwise on the screen, he faces left):
  hip (dx, dy, turn)      the body on its two legs          tor, head     turns of the chest on the hip and of the head on the chest
  st (dx, dy, turn)       the staff, held at the grip: a place in the world; the arm that holds it is solved to reach it (when it cannot, the staff comes to the hand)
  fu, ff, fh              the free arm: upper, fore, hand   arm           "free" (hanging, legs.png) or "cast" (held out, robe.png): a drawn swap, change it in a fast moment
  cl, cr                  the two wings of the cape         rl, rm, rr    the robe's left, middle and right panel
  lf, rf (dx, dy, turn)   the feet                          stiff         0..1: how much of the swinging is held back
When the hip sinks the robe is squashed so that its hem stays on its height. Cape, robe and the hanging arm are springs driven by how their joints move; a looping clip is
run three times and the last one kept."""
import math

G = 6
FPS = 60
KEYS = {"hip": 3, "st": 3, "lf": 3, "rf": 3}
SCALARS = ("tor", "head", "fu", "ff", "fh", "cl", "cr", "rl", "rm", "rr", "stiff")
# swinger: (stiffness, damping, push of the joint's sideways movement, of its falling, limit deg)
SWING = {"cape_l": (62.0, 6.5, 0.026, 0.016, 20.0), "cape_r": (52.0, 6.0, 0.03, -0.018, 22.0), "robe_l": (95.0, 9.0, 0.018, 0.01, 14.0), "robe_m": (110.0, 10.0, 0.016, 0.0, 10.0),
         "robe_r": (90.0, 9.0, 0.018, -0.01, 14.0), "free_fore": (120.0, 10.0, 0.012, 0.006, 12.0)}
GRIP, WRIST, ELBOW, SHOULDER = (12.3, 30.5), (15.5, 30.5), (21.5, 31.4), (27.0, 28.5)
LEGS = {"l": ("thigh_l", "shin_l", "foot_l", (31.0, 40.0), (30.0, 51.0), (30.0, 58.5)), "r": ("thigh_r", "shin_r", "foot_r", (37.5, 40.0), (42.0, 51.0), (42.5, 59.5))}


def _ease(u: float, e: str) -> float:
    if e == "l": return u
    if e == "i": return u * u
    if e == "o": return 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)


def _get(s: dict, k: str): return s.get(k, (0.0,) * KEYS[k] if k in KEYS else 0.0)


def sample(keys: list, t: float) -> dict:
    """The ease of a key is how it is reached; the arm of a key shows from its time on."""
    a = b = keys[0]; arm = keys[0][1].get("arm", "free")
    for k in keys:
        if k[0] <= t + 1e-6: a = b = k; arm = k[1].get("arm", "free")
        else: b = k; break
    u = 0.0 if b[0] <= a[0] else _ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "s"); o = {"arm": arm}
    same = a[1].get("arm", "free") == b[1].get("arm", "free")
    for k in list(KEYS) + list(SCALARS):
        x, y = _get(a[1], k), _get(b[1], k)
        if k in ("fu", "ff", "fh") and not same: o[k] = x; continue        # the two arms do not share their angles
        o[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if k in KEYS else x + (y - x) * u
    return o


def plant(a: float, slide: float = 0.0, up: float = 0.0, **_) -> tuple:
    """The staff leaning by `a` degrees (+ = its head towards him) round its foot, which stands `slide` px further right and `up` px above the ground: a value for "st"."""
    fx, fy = 17.0, 60.5; x, y = rot(GRIP[0] - fx, GRIP[1] - fy, a); return (round(fx + x - GRIP[0] + slide, 3), round(fy + y - GRIP[1] - up, 3), a)


def rot(x: float, y: float, a: float) -> tuple: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return x * c - y * s, x * s + y * c


def wrap(a: float) -> float: return (a + 180.0) % 360.0 - 180.0


class Rig:
    at = None                                                              # art px -> rig px (build_cantor.to_rig)

    def __init__(self, parts: dict):
        self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}; self.parent = {n: p["parent"] for n, p in parts.items()}; self.names = list(parts)

    def world(self, pose: dict, n: str) -> tuple:
        par = self.parent[n]; dx, dy, r = pose.get(n, (0.0, 0.0, 0.0))[:3]; px, py = self.pivot[par] if par else (0.0, 0.0)
        lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        if not par: return lx, ly, r
        x, y, a = self.world(pose, par); vx, vy = rot(lx, ly, a); return x + vx, y + vy, a + r


def bones(a: tuple, k0: tuple, b0: tuple, a0: tuple, goal: tuple) -> tuple:
    """Two bones a0-k0-b0 (rest) from `a` to `goal`: the turns of both in the world, and where the end is. The joint bends to the side it bends to at rest."""
    l1, l2 = math.dist(a0, k0), math.dist(k0, b0); d = min(l1 + l2 - 0.02, max(abs(l1 - l2) + 0.05, math.dist(a, goal))); ang = math.atan2(goal[1] - a[1], goal[0] - a[0])
    side = 1.0 if (k0[0] - a0[0]) * (b0[1] - a0[1]) - (k0[1] - a0[1]) * (b0[0] - a0[0]) >= 0 else -1.0
    q = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); u = ang - side * q; kx, ky = a[0] + l1 * math.cos(u), a[1] + l1 * math.sin(u); ex, ey = a[0] + d * math.cos(ang), a[1] + d * math.sin(ang)
    r1 = math.degrees(u - math.atan2(k0[1] - a0[1], k0[0] - a0[0])); r2 = math.degrees(math.atan2(ey - ky, ex - kx) - math.atan2(b0[1] - k0[1], b0[0] - k0[0])); return wrap(r1), wrap(r2), (ex, ey)


def solve(r: Rig, s: dict, sw: dict) -> dict:
    bow = min(3.0, max(0.0, -9.0 - s["head"]) * 0.32)                      # past 9 degrees the helm also sinks onto the chest: seen from the front that is what a bowed head does
    p = {"hip": (s["hip"][0] * G, s["hip"][1] * G, s["hip"][2]), "torso": (0, 0, s["tor"]), "head": (-bow * 0.35 * G, bow * G, s["head"])}; ha = s["hip"][2]
    p["cape_l"] = (0, 0, s["cl"] + sw.get("cape_l", 0.0) - (ha + s["tor"]) * 0.7); p["cape_r"] = (0, 0, s["cr"] + sw.get("cape_r", 0.0) - (ha + s["tor"]) * 0.7)
    drop = max(0.0, s["hip"][1] - 0.6) / 20.0                               # cloth: its hem stays on its height
    for n, k in (("robe_l", "rl"), ("robe_m", "rm"), ("robe_r", "rr")): p[n] = (0, 0, s[k] + sw.get(n, 0.0) - ha * 0.7, 1 + drop * 0.35, 1 - drop)
    for n in ("cape_l", "cape_r"): p[n] = (*p[n][:3], 1 + drop * 0.12, 1 - drop * 0.6)
    for k in ("l", "r"):
        # he is seen from the front: a knee that bends comes towards us, so the leg gets shorter instead of pointing out sideways
        th, sh, ft, h0, k0, f0 = LEGS[k]; f = s[k + "f"]; H, K, F = r.at(*h0), r.at(*k0), r.at(*f0); hx, hy, a = r.world(p, "hip"); vx, vy = rot(H[0] - r.pivot["hip"][0], H[1] - r.pivot["hip"][1], a); hx += vx; hy += vy
        tx, ty = F[0] + f[0] * G, F[1] + f[1] * G; lean = wrap(math.degrees(math.atan2(ty - hy, tx - hx) - math.atan2(F[1] - H[1], F[0] - H[0]))); q = math.dist((hx, hy), (tx, ty)) / math.dist(H, F); w = 1 + max(0.0, 1 - q) * 0.25
        vx, vy = rot((K[0] - H[0]) * q, (K[1] - H[1]) * q, lean); p[th] = (0, 0, lean - a, w, q); bx, by = rot(hx + vx - r.world(p, "hip")[0], hy + vy - r.world(p, "hip")[1], -a)
        p[sh] = (bx - (K[0] - r.pivot["hip"][0]), by - (K[1] - r.pivot["hip"][1]), lean - a, w, q); p[ft] = (f[0] * G, f[1] * G, f[2])
    dx, dy, sa = s["st"]; g0, w0, e0, s0 = (r.at(*q) for q in (GRIP, WRIST, ELBOW, SHOULDER)); goal = (g0[0] + dx * G + rot(w0[0] - g0[0], 0, sa * 0.5)[0], g0[1] + dy * G + rot(w0[0] - g0[0], 0, sa * 0.5)[1])
    sx, sy, ta = r.world(p, "arm_upper"); far = math.dist((sx, sy), goal) - math.dist(s0, e0) - math.dist(e0, w0)
    if far > 0:                                                            # the shoulder gives up to 2 px under its plate before the staff has to come
        give = min(far + 0.1, 2.0 * G); u = math.atan2(goal[1] - sy, goal[0] - sx); lx, ly = rot(give * math.cos(u), give * math.sin(u), -ta); p["arm_upper"] = (lx, ly, 0.0); sx, sy, _ = r.world(p, "arm_upper")
    r1, r2, _ = bones((sx, sy), e0, w0, s0, goal); b = p.get("arm_upper", (0.0, 0.0, 0.0)); p["arm_upper"] = (b[0], b[1], wrap(r1 - ta)); p["arm_fore"] = (0, 0, wrap(r2 - r1)); p["arm_hand"] = (0, 0, wrap(sa * 0.5 - r2)); p["staff"] = (0, 0, sa * 0.5)
    for a, on in (("free", s["arm"] == "free"), ("cast", s["arm"] == "cast")):
        rise = max(0.0, -math.sin(math.radians(s["fu"]))) * 3.6 if on and a == "cast" else 0.0      # the shoulder goes up with a raised arm
        p[a + "_upper"] = (-rise * 0.3 * G, -rise * G, s["fu"] if on else 0.0); p[a + "_fore"] = (0, 0, (s["ff"] + (sw.get("free_fore", 0.0) if a == "free" else 0.0)) if on else 0.0); p[a + "_hand"] = (0, 0, s["fh"] if on else 0.0)
    p["pad_l"] = (0, 0, max(-14.0, min(14.0, p["arm_upper"][2] * 0.18))); p["pad_r"] = (0, 0, max(-16.0, min(12.0, s["fu"] * (0.2 if s["arm"] == "cast" else 0.12))))
    return p


def bake(r: Rig, keys: list, dur: float, loop: bool = False, post=None) -> list:
    n = int(round(dur * FPS)); dt = 1.0 / FPS; sw = {k: [0.0, 0.0] for k in SWING}; last: dict = {}; vel: dict = {}; out = []
    for i in range(n * 3 if loop else n + 1):
        t = (i % n) * dt if loop else i * dt; s = sample(keys, t); pose = solve(r, s, {k: v[0] for k, v in sw.items()})
        for k, (stiff, damp, side, fall, lim) in SWING.items():
            x, y, _ = r.world(pose, k); lx, ly = last.get(k, (x, y)); vx, vy = (x - lx) / dt, (y - ly) / dt; ox, oy = vel.get(k, (vx, vy))
            ax, ay = (vx - ox) / dt, (vy - oy) / dt; last[k] = (x, y); vel[k] = (vx, vy); hold = 1.0 - s["stiff"]
            sw[k][1] += (-stiff * sw[k][0] - damp * sw[k][1] + (side * ax + fall * ay) * hold) * dt; sw[k][0] = max(-lim, min(lim, sw[k][0] + sw[k][1] * dt)) * (1.0 if hold > 0.02 else 0.9)
        pose["_arm"] = s["arm"]
        if post: pose = post(t, pose)
        if not loop or i >= n * 2: out.append((round((i - n * 2 if loop else i) * dt, 4), pose))
    if loop: out.append((dur, out[0][1]))
    return out


def tracks(frames: list, names: list) -> list:
    out = []
    for n in names:
        ks = [[t, round(p[n][0], 2), round(p[n][1], 2), round(p[n][2], 2), *([round(v, 3) for v in p[n][3:5]] or [1.0, 1.0]), "l"] for t, p in frames if n in p]
        if any(abs(v) > 0.01 for k in ks for v in k[1:4]) or any(abs(v - 1) > 0.002 for k in ks for v in k[4:6]): out.append({"part": n, "keys": ks})
    return out


def swaps(frames: list) -> dict:
    ks, now = [], "free"
    for t, p in frames:
        if p["_arm"] != now: now = p["_arm"]; ks.append((t, now))
    return {"free_" + b: [[t, a + "_" + b] for t, a in ks] for b in ("upper", "fore", "hand")} if ks else {}


def pulse(t: float, dur: float, w: float = 0.06) -> list: return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [t + w, 0.0, "l"], [dur, 0.0, "l"]]


def span(a: float, b: float, dur: float) -> list:
    """1 from a to b, else 0"""
    k = [[0.0, 0.0 if a > 0 else 1.0, "l"]]
    if a > 0: k += [[a - 0.005, 0.0, "l"], [a, 1.0, "l"]]
    return k + ([[b - 0.005, 1.0, "l"], [b, 0.0, "l"], [dur, 0.0, "l"]] if b < dur else [[dur, 1.0, "l"]])


def on(dur: float, v: float = 1.0) -> list: return [[0.0, v, "l"], [round(dur, 4), v, "l"]]


def clip(r: Rig, keys: list, dur: float, loop: bool = False, fx: dict = None, post=None, **extra) -> dict:
    f = bake(r, keys, dur, loop, post); s = swaps(f)
    return dict({"duration": round(dur, 4), "loop": loop, "tracks": tracks(f, r.names), "fx": dict({"moon": on(dur)}, **(fx or {}))}, **({"swap": s} if s else {}), **extra)
