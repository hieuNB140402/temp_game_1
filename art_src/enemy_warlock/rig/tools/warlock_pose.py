"""The Lantern Warlock's pose solver. A clip is a list of keys (t, spec, ease); every frame (60 fps) is solved from the interpolated spec, so the feet stay on the
stones and the lantern hangs. A spec (all from rest; art px for places, degrees for turns, + = clockwise, he faces left):
  hip (dx, dy, turn)   the body on its two legs            tor, head      turns of the chest on the hip and of the head on the chest
  lu, lf, lh           the lantern arm: upper, fore, hand  lamp           extra turn of the lantern (else it hangs straight down and swings)
  fu, fl               the free arm: upper, lower          sf, sm, sb     the robe's front, middle and back panel
  ff, fb (dx, dy, turn)  the front and the back foot       stiff          0..1: how much of the swinging is held back
  set   0..1: the lantern stands on the stones, the arm reaches for it (lu is solved)
When the hip sinks the robe's panels are squashed so that the hem stays on its height.
The swinging (lantern, free sleeve, robe) is simulated: springs driven by how their joints move. A looping clip is run three times and the last one kept."""
import math

G = 6
FPS = 60
KEYS = {"hip": 3, "ff": 3, "fb": 3}
SCALARS = ("tor", "head", "lu", "lf", "lh", "lamp", "fu", "fl", "sf", "sm", "sb", "stiff", "set")
# swinger: (joint it hangs on, stiffness, damping, push of the joint's sideways movement, of its falling, limit deg)
SWING = {"lantern": (60.0, 3.2, 0.055, 0.0, 40.0), "arm_free_lower": (110.0, 9.0, 0.035, 0.012, 24.0), "skirt_front": (95.0, 9.0, 0.022, 0.012, 16.0),
         "skirt_mid": (120.0, 11.0, 0.014, 0.0, 9.0), "skirt_back": (75.0, 7.5, 0.03, -0.016, 20.0)}
PIXELS: dict = {}


def _ease(u: float, e: str) -> float:
    if e == "l": return u
    if e == "i": return u * u
    if e == "o": return 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)


def _get(s: dict, k: str): return s.get(k, (0.0,) * KEYS[k] if k in KEYS else 0.0)


def sample(keys: list, t: float) -> dict:
    """The ease of a key is how it is reached."""
    a = b = keys[0]
    for k in keys:
        if k[0] <= t: a = b = k
        else: b = k; break
    u = 0.0 if b[0] <= a[0] else _ease((t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "s"); o = {}
    for k in list(KEYS) + list(SCALARS):
        x, y = _get(a[1], k), _get(b[1], k)
        o[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if k in KEYS else x + (y - x) * u
    return o


class Rig:
    def __init__(self, parts: dict):
        self.pivot = {n: tuple(p["pivot"]) for n, p in parts.items()}; self.parent = {n: p["parent"] for n, p in parts.items()}; self.names = list(parts)

    def world(self, pose: dict, n: str) -> tuple:
        par = self.parent[n]; dx, dy, rot = pose.get(n, (0.0, 0.0, 0.0))[:3]; px, py = self.pivot[par] if par else (0.0, 0.0)
        lx, ly = self.pivot[n][0] - px + dx, self.pivot[n][1] - py + dy
        if not par: return lx, ly, rot
        x, y, a = self.world(pose, par); c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return x + lx * c - ly * s, y + lx * s + ly * c, a + rot


LAMP_FOOT = 20.0 * G      # from the lantern's joint to its foot
FLOOR = 661.0


def solve(r: Rig, s: dict, sw: dict) -> dict:
    if s["set"] > 0.0:
        lo, hi = -75.0, 60.0                                  # lu up = the hand rises (the lantern hangs straight under it)
        for _ in range(22):
            mid = (lo + hi) / 2; y = r.world(_solve(r, dict(s, lu=mid), sw), "lantern")[1]
            if y + LAMP_FOOT > FLOOR: lo = mid
            else: hi = mid
        s = dict(s, lu=s["lu"] + (hi - s["lu"]) * s["set"]); sw = dict(sw, lantern=sw.get("lantern", 0.0) * (1 - s["set"]))
    return _solve(r, s, sw)


def _solve(r: Rig, s: dict, sw: dict) -> dict:
    p = {"hip": (s["hip"][0] * G, s["hip"][1] * G, s["hip"][2]), "torso": (0, 0, s["tor"]), "head": (0, 0, s["head"]),
         "arm_lamp_upper": (0, 0, s["lu"]), "arm_lamp_fore": (0, 0, s["lf"]), "hand_lamp": (0, 0, s["lh"]),
         "arm_free_upper": (0, 0, s["fu"]), "arm_free_lower": (0, 0, s["fl"] + sw.get("arm_free_lower", 0.0)),
         "skirt_front": (0, 0, s["sf"] + sw.get("skirt_front", 0.0)), "skirt_mid": (0, 0, s["sm"] + sw.get("skirt_mid", 0.0)), "skirt_back": (0, 0, s["sb"] + sw.get("skirt_back", 0.0))}
    q = max(0.0, s["hip"][1] - 1.0) / 21.0
    for n in ("skirt_front", "skirt_mid", "skirt_back"): p[n] = (0, 0, p[n][2] - s["hip"][2] * 0.6, 1 + q * 0.35, 1 - q)          # cloth hangs, it does not turn with the hip
    p["lantern"] = (0, 0, s["lamp"] + sw.get("lantern", 0.0) - r.world(p, "hand_lamp")[2])
    for n, k, socket in (("leg_front", "ff", (32.0, 44.0)), ("leg_back", "fb", (42.0, 44.0))):                 # one bone: it leans from the sole to its place under the robe
        x, y, a = r.world(p, "hip"); hx, hy = r.pivot["hip"]; dx, dy = r.at(*socket)[0] - hx, r.at(*socket)[1] - hy
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); tx, ty = x + dx * c - dy * q, y + dx * q + dy * c
        fx, fy = r.pivot[n][0] + s[k][0] * G, r.pivot[n][1] + s[k][1] * G; rx, ry = r.at(*socket)[0] - r.pivot[n][0], r.at(*socket)[1] - r.pivot[n][1]
        lean = math.degrees(math.atan2(tx - fx, max(30.0, fy - ty)) - math.atan2(rx, -ry))
        p[n] = (s[k][0] * G, s[k][1] * G, max(-38.0, min(38.0, lean)) * (0.0 if s[k][2] else 1.0) + s[k][2])
    return p


def bake(r: Rig, keys: list, dur: float, loop: bool = False, post=None) -> list:
    n = int(round(dur * FPS)); dt = 1.0 / FPS; sw = {k: [0.0, 0.0] for k in SWING}; last = {}; vel = {}; out = []
    for i in range(n * 3 if loop else n + 1):
        t = (i % n) * dt if loop else i * dt; s = sample(keys, t); pose = solve(r, s, {k: v[0] for k, v in sw.items()})
        for k, (stiff, damp, side, fall, lim) in SWING.items():
            x, y, _ = r.world(pose, k); lx, ly = last.get(k, (x, y)); vx, vy = (x - lx) / dt, (y - ly) / dt; ox, oy = vel.get(k, (vx, vy))
            ax, ay = (vx - ox) / dt, (vy - oy) / dt; last[k] = (x, y); vel[k] = (vx, vy); hold = 1.0 - s["stiff"]
            acc = -stiff * sw[k][0] - damp * sw[k][1] + (side * ax + fall * ay) * hold
            sw[k][1] += acc * dt; sw[k][0] = max(-lim, min(lim, sw[k][0] + sw[k][1] * dt)) * (1.0 if hold > 0.02 else 0.9)
        if post: pose = post(t, pose)
        if not loop or i >= n * 2: out.append((round((i - n * 2 if loop else i) * dt, 4), pose))
    if loop: out.append((dur, out[0][1]))
    return out


def tracks(frames: list, names: list, scale: dict = None) -> list:
    out = []
    for n in names:
        ks = [[t, round(p[n][0], 2), round(p[n][1], 2), round(p[n][2], 2), *([round(v, 3) for v in p[n][3:5]] or [1.0, 1.0]), "l"] for t, p in frames if n in p]
        if any(abs(v) > 0.01 for k in ks for v in k[1:4]): out.append({"part": n, "keys": ks})
    return out


def place(r: Rig, pose: dict, n: str, x: float, y: float, ang: float) -> dict:
    """Part n at a place and an angle in the world, whatever carries it."""
    px, py, pa = r.world(pose, r.parent[n]); c, q = math.cos(math.radians(-pa)), math.sin(math.radians(-pa)); bx, by = r.pivot[n][0] - r.pivot[r.parent[n]][0], r.pivot[n][1] - r.pivot[r.parent[n]][1]
    return dict(pose, **{n: ((x - px) * c - (y - py) * q - bx, (x - px) * q + (y - py) * c - by, ang - pa)})


def pulse(t: float, dur: float, w: float = 0.06) -> list: return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [t + w, 0.0, "l"], [dur, 0.0, "l"]]


def span(a: float, b: float, dur: float) -> list:
    """1 from a to b, else 0"""
    k = [[0.0, 0.0 if a > 0 else 1.0, "l"]]
    if a > 0: k += [[a - 0.005, 0.0, "l"], [a, 1.0, "l"]]
    if b < dur: k += [[b - 0.005, 1.0, "l"], [b, 0.0, "l"], [dur, 0.0, "l"]]
    else: k += [[dur, 1.0, "l"]]
    return k


def on(dur: float, v: float = 1.0) -> list: return [[0.0, v, "l"], [round(dur, 4), v, "l"]]


def clip(r: Rig, keys: list, dur: float, loop: bool = False, fx: dict = None, post=None, **extra) -> dict:
    return dict({"duration": round(dur, 4), "loop": loop, "tracks": tracks(bake(r, keys, dur, loop, post), r.names), "fx": dict({"fire": on(dur)}, **(fx or {}))}, **extra)
