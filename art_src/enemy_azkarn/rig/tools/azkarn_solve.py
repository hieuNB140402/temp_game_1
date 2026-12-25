"""Clips from specs (art px, degrees; + = clockwise, y down). Everything defaults to the owner's picture. He faces left: "l" is the empty hand, "r" the hand with the scythe.
  hip (dx, dy, rot), tor, head: the body; hl / hr (x, y): where each wrist goes, from its place in the picture (two-bone reach; None: the arm follows al / ar);
  el / er: +1 or -1, the side the elbow bends to; al, ar (upper arm, forearm, hand) degrees on top; scy: the scythe's own angle in the world, 0 = the picture;
  slip: how far the scythe is pushed out through his fist (art px, its head away from him); two (0..1), grip: the left hand on the shaft, grip px from the right one towards the head;
  leg (thigh, shin), far: the legs; robe: all the cloth, + to the right; ring (dx, dy, rot), size: the ring of fire; hook (0..1): the ring hangs on the black sun of the scythe instead; pin (0..1): the scythe has left his hand and turns about the middle of the ring, a clock's hand; core: the size of the black sun
clip() bakes 30 poses a second and lets the cloth and the legs trail after the hips (a damped spring)."""
import math

import azkarn_pose as vp

G = 4
N = {"hip": 3, "al": 3, "ar": 3, "leg": 2, "ring": 3, "hl": 2, "hr": 2}
S = ("tor", "head", "scy", "far", "robe", "rob_l", "rob_r", "pad", "slip", "two", "grip", "hook", "pin")


def norm(s: dict) -> dict:
    o = {k: tuple(s.get(k, (0.0,) * n)) for k, n in N.items()}
    o.update({k: float(s.get(k, 0.0)) for k in S}); o["core"] = float(s.get("core", 1.0)); o["size"] = float(s.get("size", 1.0)); o["el"], o["er"] = float(s.get("el", -1)), float(s.get("er", 1)); o["sq"] = float(s.get("sq", 1.0))
    return o


SHAFT = 42.4      # the way the shaft points in the picture, from his fist to the head


def q0(s: dict, rig: vp.Rig, p: dict) -> float: return math.radians(SHAFT + s["scy"] - rig.angle(p, "hand_r"))


def blend(a: dict, b: dict, u: float) -> dict:
    a, b = norm(a), norm(b); f = lambda x, y: x + (y - x) * u
    o = {k: tuple(f(x, y) for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else f(a[k], b[k]) for k in a}
    for k in ("el", "er"): o[k] = a[k] if u < 0.5 else b[k]
    return o


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return norm(keys[0][1])
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1: return blend(a, b, vp.ease((t - t0) / (t1 - t0), e))
    return norm(keys[-1][1])


def reach(rig: vp.Rig, p: dict, side: str, to: tuple, bend: float) -> None:
    """Upper arm and forearm so that the wrist stands at to (rig px in the world); an arm that is too short stretches straight at it."""
    A, F, H = "arm_" + side, "forearm_" + side, "hand_" + side; p[A] = (0.0, 0.0, 0.0); sx, sy = rig.point(p, A); base = rig.angle(p, "torso")
    a, f, h = rig.pivot[A], rig.pivot[F], rig.pivot[H]; l1, l2 = math.dist(a, f), math.dist(f, h); d = min(max(math.dist((sx, sy), to), abs(l1 - l2) + 0.5), l1 + l2 - 0.05)
    t = math.atan2(to[1] - sy, to[0] - sx) + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    kx, ky = sx + l1 * math.cos(t), sy + l1 * math.sin(t); ex, ey = sx + d * math.cos(math.atan2(to[1] - sy, to[0] - sx)), sy + d * math.sin(math.atan2(to[1] - sy, to[0] - sx))
    r1 = vp.wrap(math.degrees(t - math.atan2(f[1] - a[1], f[0] - a[0])) - base); r2 = vp.wrap(math.degrees(math.atan2(ey - ky, ex - kx) - math.atan2(h[1] - f[1], h[0] - f[0])) - base - r1)
    p[A], p[F] = (0.0, 0.0, r1), (0.0, 0.0, r2)


def solve(rig: vp.Rig, spec: dict) -> dict:
    s = norm(spec); hx, hy, hr = s["hip"]; p = {"hips": (hx * G, hy * G, hr), "torso": (0.0, 0.0, s["tor"]), "head": (0.0, 0.0, s["head"]), "core": (0.0, 0.0, 0.0, s["core"], s["core"]), "pad_l": (0.0, 0.0, s["pad"]), "pad_r": (0.0, 0.0, -s["pad"])}
    for side in "rl":
        off = s["h" + side]; w = rig.pivot["hand_" + side]
        to = (w[0] + off[0] * G, w[1] + off[1] * G)
        if side == "l" and s["two"] > 0.001:      # on the shaft
            q = math.radians(SHAFT + s["scy"]); g = rig.point(p, "hand_r", (4.0, 18.0)); u = s["two"]; e = (g[0] + s["grip"] * G * math.cos(q), g[1] + s["grip"] * G * math.sin(q)); to = (to[0] + (e[0] - to[0]) * u, to[1] + (e[1] - to[1]) * u)
        reach(rig, p, side, to, s["e" + side])
        for n, v in zip(("arm_", "forearm_", "hand_"), s["a" + side]): o = p.get(n + side, (0.0, 0.0, 0.0)); p[n + side] = (o[0], o[1], o[2] + v)
    p["scythe"] = (s["slip"] * G * math.cos(q0(s, rig, p)), s["slip"] * G * math.sin(q0(s, rig, p)), s["scy"] - rig.angle(p, "hand_r"))
    lift = rig.angle(p, "hips")      # legs and cloth hang by their own weight, not with the hips
    p["leg_near"], p["shin_near"], p["leg_far"] = (0.0, 0.0, s["leg"][0] - 0.7 * lift), (0.0, 0.0, s["leg"][1]), (0.0, 0.0, s["far"] - 0.7 * lift)
    for n, k, x in (("robe_l", 1.0, s["rob_l"]), ("robe_m", 0.75, 0.0), ("robe_r", 1.0, s["rob_r"])): p[n] = (0.0, 0.0, s["robe"] * k + x - 0.8 * lift, 1.0, s["sq"])
    x, y, r = s["ring"]
    if s["hook"] > 0.001:      # where the scythe's own black sun is, seen from his chest
        ex, ey = rig.point(p, "scythe", (92.0, 84.0)); a, b, c, d, ox, oy = rig.matrix(p, "torso"); u, v = ex - ox, ey - oy; j, t = rig.pivot["halo"], rig.pivot["torso"]
        lx, ly = (a * u + c * v) - (j[0] - t[0]), (b * u + d * v) - (j[1] - t[1]); x, y = x + (lx / G - x) * s["hook"], y + (ly / G - y) * s["hook"]
    p["halo"] = (x * G, y * G, r - 0.6 * rig.angle(p, "torso"), s["size"], s["size"])
    if s["pin"] > 0.001:
        hx, hy = rig.point(p, "halo"); a, b, c, d, ox, oy = rig.matrix(p, "hand_r"); j, t = rig.pivot["scythe"], rig.pivot["hand_r"]; u, v = hx - ox, hy - oy
        lx, ly = a * u + c * v - (j[0] - t[0]), b * u + d * v - (j[1] - t[1]); o = p["scythe"]; k = s["pin"]; p["scythe"] = (o[0] + (lx - o[0]) * k, o[1] + (ly - o[1]) * k, o[2])
    return p


def clip(rig: vp.Rig, keys: list, fx: dict = None, nxt: str = "", loop: bool = False, tweak=None, wind: float = 1.0, dense: bool = False, **extra) -> dict:
    dur = keys[-1][0]; n = max(2, round(dur * (60 if dur < 2.6 or dense else 30))); times = sorted(set([round(i * dur / n, 3) for i in range(n + (0 if loop else 1))] + [round(k[0], 3) for k in keys if not (loop and k[0] >= dur)]))

    def spec(t):
        s = at(keys, t); return norm(tweak(t, s)) if tweak else s
    lag, h = {}, 1 / 120; pos = vel = pv = 0.0; sp = spec(0.0); px, py = sp["hip"][0] + sp["robe"] * 0.0, sp["hip"][1]; runs = 2 if loop else 1; steps = round(dur / h)
    for run in range(runs):      # the cloth: pulled by the hips' speed, given back by its own weight
        for i in range(steps + 1):
            t = i * h; s = spec(min(t, dur)); vx, vy = (s["hip"][0] - px) / h, (s["hip"][1] - py) / h; px, py = s["hip"][0], s["hip"][1]
            want = max(-46.0, min(46.0, -vx * 0.30 * wind)); vel += ((want - pos) * 130 - vel * 15) * h; pos += vel * h; up = max(-14.0, min(22.0, vy * 0.16 * wind)); pv += (up - pv) * 9 * h
            if run == runs - 1: lag[i] = (pos, pv)
    out = []
    for t in times:
        s = dict(spec(t)); q, u = lag[min(steps, round(t / h))]; s["robe"] += q; s["rob_l"] += u; s["rob_r"] -= u; s["leg"] = (s["leg"][0] + 0.5 * q, s["leg"][1] + 0.25 * abs(q)); s["far"] += 0.7 * q
        out.append((t, solve(rig, s), "l"))
    for part in out[0][1]:      # no joint may jump a whole turn between two keys; and each ends within half a turn of rest, or the way into the next clip would spin it
        last, off, rots = None, 0.0, []
        for _, p, _ in out:
            v = p[part][2] + off
            while last is not None and v - last > 180: v -= 360; off -= 360
            while last is not None and v - last < -180: v += 360; off += 360
            rots.append(v); last = v
        k = 0.0 if loop else 360.0 * round(last / 360.0)
        for (_, p, _), v in zip(out, rots): p[part] = p[part][:2] + (v - k,) + p[part][3:]
    c = {"duration": dur, "loop": loop, "tracks": vp.tracks(out, list(rig.parts)), "fx": fx or {}}
    if nxt: c["next"] = nxt
    c.update(extra); return c


def from_hit(keys: list) -> tuple:
    """Keys on the blow's own clock (0 = it lands) -> (clip keys, seconds from the clip's start to the blow)."""
    a = keys[0][0]; return [(round(k[0] - a, 3), k[1], k[2] if len(k) > 2 else "s") for k in keys], -a


def track(t0: float, *k) -> list: return [[round(t - t0, 3), v, "s"] for t, v in k]


def pulse(dur: float, *spans) -> list:
    k = [[0.0, 1.0 if spans and spans[0][0] <= 0 else 0.0, "l"]]
    for a, b in spans:
        if a > 0: k += [[round(a - 0.001, 3), 0.0, "l"], [a, 1.0, "l"]]
        k.append([b, 1.0, "l"])
        if b < dur: k.append([round(b + 0.001, 3), 0.0, "l"])
    if k[-1][0] < dur: k.append([dur, 0.0 if spans and spans[-1][1] < dur else 1.0, "l"])
    return k


def ramp(*k) -> list: return [[t, v, "s"] for t, v in k]


def hours(*k) -> dict:
    """The ring's picture over time: (t, step), a step is 3.75 degrees; twelve steps bring it back to the same face."""
    return {"halo": [[round(t, 3), "halo_%d" % (int(n) % 12) if int(n) % 12 else "halo"] for t, n in k]}


def spin(t0: float, t1: float, rate) -> list:
    """(t, step) while the ring runs: rate(u) steps a second."""
    out, t, n = [], t0, 0.0
    while t < t1:
        n += rate((t - t0) / (t1 - t0)) / 30; t += 1 / 30
        if not out or int(n) != out[-1][1]: out.append((t, int(n)))
    return out
