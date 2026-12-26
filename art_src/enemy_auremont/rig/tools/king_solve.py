"""Clips from specs (art px, degrees; + = clockwise, y down). Everything defaults to the owner's picture. He faces left, the hero's side.
  pel (dx, dy, rot) the hips; bel, tor, head; lean: bel and tor together (minus = towards the hero)
  hl, hr (x, y): where each wrist goes, from its place on the body in the picture (two-bone reach, the elbows bend back); al, ar (upper arm, forearm, hand) degrees on top
  gp (x, y): where on the picture the sword is held (the torso carries it); gl (0..1): the left arm goes there, the hand in line with its forearm; two (0..1): the right hand holds the grip HAND2 further down
  fk (0..1): the arms by their joints instead of by where the wrist goes: lu, ru the upper arm (0 hangs down, 90 straight out to that arm's own side, 180 up; the right arm below 0 reaches across, towards the hero),
     lx, rx the bend of the elbow on top of it (+ lifts the forearm on that side, so the elbow is always the low point), lw, rw the wrist
  kn (0..1): the right knee falls outwards instead of forward: how a man sits on a throne
  wl, wr (0..1): how far that hand is held to the world instead of following the forearm, then al[2] is its own angle; sl, sr (dx, dy) a shoulder thrown forward or back
  lf, rf (dx, dy, rot): the feet from their places; ty: the whole body lifted, feet and all; pad: both shoulder plates raised; core: the size of the sun in his chest
clip() bakes 60 poses a second and lets the skirt plates trail after the hips (a damped spring)."""
import math

import cape
import king_pose as vp

G = 4
N = {"gp": 2, "pel": 3, "hl": 2, "hr": 2, "al": 3, "ar": 3, "sl": 2, "sr": 2, "lf": 3, "rf": 3}
S = ("fk", "lu", "lx", "lw", "ru", "rx", "rw", "kn", "gl", "two", "bl", "bel", "tor", "head", "lean", "ty", "pad", "wl", "wr", "skl", "skr", "wind", "gust") + tuple("cape_%s%d" % (a, b) for a in "lr" for b in (1, 2, 3))


BACK = ("hand_r", "wrist_r", "forearm_r", "elbow_r")
# how a king stands (the owner's choice): legs straight under him, chest out, the head bent only to look down at the hero, one hand behind his back
STAND = {"rf": (-6.5, 0.9, 0.0), "lf": (-3.5, -0.2, 0.0), "hr": (-13.0, -7.0), "sl": (-1.0, -1.0), "sr": (1.2, -1.0), "lean": 2.5, "head": -2.5, "pad": 4.0}


def norm(s: dict) -> dict:
    o = {k: tuple(s.get(k, STAND.get(k, (0.0,) * n))) for k, n in N.items()}; o.update({k: float(s.get(k, STAND.get(k, 0.0))) for k in S})
    o["core"] = float(s.get("core", 1.0)); o["el"], o["er"] = float(s.get("el", -1)), float(s.get("er", -1)); return o


def blend(a: dict, b: dict, u: float) -> dict:
    a, b = norm(a), norm(b); f = lambda x, y: x + (y - x) * u
    return {k: tuple(f(x, y) for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else f(a[k], b[k]) if k not in ("el", "er") else (a[k] if u < 0.5 else b[k]) for k in a}


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return norm(keys[0][1])
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1: return blend(a, b, vp.ease((t - t0) / (t1 - t0), e))
    return norm(keys[-1][1])


def two_bone(o: tuple, to: tuple, l1: float, l2: float, bend: float) -> tuple:
    """-> (angle of the first bone, angle of the second), radians in the world; too far = straight at it"""
    d = min(max(math.dist(o, to), abs(l1 - l2) + 0.5), l1 + l2 - 0.02); a = math.atan2(to[1] - o[1], to[0] - o[0])
    t = a + bend * math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); kx, ky = o[0] + l1 * math.cos(t), o[1] + l1 * math.sin(t)
    return t, math.atan2(o[1] + d * math.sin(a) - ky, o[0] + d * math.cos(a) - kx)


def chain(rig: vp.Rig, p: dict, names: tuple, to: tuple, bend: float, shift: tuple = (0.0, 0.0)) -> None:
    A, F, H = names; p[A] = (shift[0] * G, shift[1] * G, 0.0); base = rig.angle(p, rig.parent[A]); a, f, h = rig.pivot[A], rig.pivot[F], rig.pivot[H]
    t, s = two_bone(rig.point(p, A), to, math.dist(a, f), math.dist(f, h), bend); r1 = vp.wrap(math.degrees(t - math.atan2(f[1] - a[1], f[0] - a[0])) - base)
    p[A] = p[A][:2] + (r1,); p[F] = (0.0, 0.0, vp.wrap(math.degrees(s - math.atan2(h[1] - f[1], h[0] - f[0])) - base - r1))


def joints(rig: vp.Rig, p: dict, side: str, up: float, bend: float, wrist: float, w: float) -> None:
    names = ("arm_" + side, "forearm_" + side, "hand_" + side); sg = -1 if side == "l" else 1; q = dict(p); base = rig.angle(p, rig.parent[names[0]]); a, f, h = (rig.pivot[n] for n in names); was = base
    for n, (b, c), g, k in zip(names, ((a, f), (f, h), (f, h)), (up, up + bend, up + bend + wrist), range(3)):
        th = math.degrees(math.atan2(math.cos(math.radians(g)), sg * math.sin(math.radians(g)))); r = vp.wrap(th - math.degrees(math.atan2(c[1] - b[1], c[0] - b[0])) - was); was += r; o = q[n]; p[n] = (o[0], o[1], o[2] + vp.wrap(r - o[2]) * w)


HAND, HAND2 = 11.0, 9.5      # from a wrist to what its fist holds; between the two fists on the grip (art px)


def hold(rig: vp.Rig, p: dict, side: str, to: tuple, bend: float, shift: tuple, w: float, low: float = 0.0) -> None:
    """The arm to a thing it holds: forearm and hand one bone, so the wrist never breaks; w blends it with where the arm was; low (0..1) lets the elbow down (an arm across the body: raised, it would hide his face)."""
    names = ("arm_" + side, "forearm_" + side, "hand_" + side); was = {n: p.get(n, (0.0, 0.0, 0.0)) for n in names}; q = dict(p); A, F, H = names; q[A] = (shift[0] * G, shift[1] * G, 0.0); base = rig.angle(q, rig.parent[A]); a, f, h = (rig.pivot[n] for n in names)
    l1, l2 = math.dist(a, f), math.dist(f, h) + HAND * G; t, s = two_bone(rig.point(q, A), to, l1, l2, bend)
    if low > 0: t2, s2 = two_bone(rig.point(q, A), to, l1, l2, -bend); t += math.radians(vp.wrap(math.degrees(t2 - t))) * low; s += math.radians(vp.wrap(math.degrees(s2 - s))) * low
    r1 = vp.wrap(math.degrees(t - math.atan2(f[1] - a[1], f[0] - a[0])) - base); r2 = vp.wrap(math.degrees(s - math.atan2(h[1] - f[1], h[0] - f[0])) - base - r1); r3 = math.degrees(math.atan2(h[1] - f[1], h[0] - f[0]) - math.pi / 2)
    for n, r in zip(names, (r1, r2, r3)): o = was[n]; p[n] = (o[0], o[1], o[2] + vp.wrap(r - o[2]) * w)


def solve(rig: vp.Rig, spec: dict) -> dict:
    s = norm(spec); x, y, r = s["pel"]; p = {"hips": (x * G, (y - s["ty"]) * G, r), "belly": (0.0, 0.0, s["bel"] + s["lean"] * 0.4), "torso": (0.0, 0.0, s["tor"] + s["lean"] * 0.6), "head": (0.0, 0.0, s["head"]), "core": (0.0, 0.0, 0.0, s["core"], s["core"])}
    t, tp = rig.matrix(p, "torso"), rig.pivot["torso"]
    for side in "lr":
        w, off = rig.pivot["hand_" + side], s["h" + side]; u, v = w[0] - tp[0], w[1] - tp[1]
        chain(rig, p, ("arm_" + side, "forearm_" + side, "hand_" + side), (t[0] * u + t[1] * v + t[4] + off[0] * G, t[2] * u + t[3] * v + t[5] + off[1] * G), s["e" + side], s["s" + side])
        for n, d in zip(("arm_", "forearm_", "hand_"), s["a" + side]): o = p.get(n + side, (0.0, 0.0, 0.0)); p[n + side] = (o[0], o[1], o[2] + d)
        if s["fk"] > 0: joints(rig, p, side, s[side + "u"], s[side + "x"], s[side + "w"], s["fk"])
        if s["w" + side] > 0: o = p["hand_" + side]; p["hand_" + side] = (0.0, 0.0, o[2] - rig.angle(p, "forearm_" + side) * s["w" + side])
        if s["gl"] > 0 or s["two"] > 0:
            gx, gy = (s["gp"][0] - 65) * G + 500 - tp[0], (s["gp"][1] - 123.5) * G + 860 - tp[1]; g = (t[0] * gx + t[1] * gy + t[4], t[2] * gx + t[3] * gy + t[5]); b = math.radians(s["bl"])
            if side == "l" and s["gl"] > 0: u = max(0.0, min(1.0, (s["gp"][0] - 40) / 22)); hold(rig, p, side, g, s["el"], s["sl"], s["gl"], u * u * (3 - 2 * u))
            if side == "r" and s["two"] > 0 and "blade" in rig.pivot: g = rig.point(p, "blade"); hold(rig, p, side, (g[0] + HAND2 * G * math.cos(b), g[1] + HAND2 * G * math.sin(b)), s["er"], s["sr"], s["two"])
        if side == "l" and "blade" in rig.pivot: p["blade"] = (0.0, 0.0, s["bl"] - rig.angle(p, "hand_l") if s["bl"] else 0.0)      # bl: where the sword points, in the world: 0 at the hero, 90 up, 180 behind him
        p["elbow_" + side] = (0.0, 0.0, p["forearm_" + side][2] * 0.5); p["wrist_" + side] = (0.0, 0.0, p["hand_" + side][2] * 0.5)
        lift = max(-60.0, min(60.0, p["arm_" + side][2])); p["pad_" + side] = (s["s" + side][0] * G * 0.8, s["s" + side][1] * G * 0.8, lift * 0.3 + (s["pad"] if side == "l" else -s["pad"]))
        f, foot = s[side + "f"], "foot_" + side; j = rig.pivot[foot]; to = (j[0] + f[0] * G, j[1] + (f[1] - s["ty"]) * G); chain(rig, p, vp.LEGS[side], to, 1.0)
        if side == "r" and s["kn"] > 0:
            q = dict(p); chain(rig, q, vp.LEGS[side], to, -1.0)
            for n in vp.LEGS[side][:2]: p[n] = (p[n][0], p[n][1], p[n][2] + vp.wrap(q[n][2] - p[n][2]) * s["kn"])
        p[foot] = (0.0, 0.0, vp.wrap(f[2] - rig.angle(p, "shin_" + side)))
    p["skirt_l"], p["skirt_r"] = (0.0, 0.0, s["skl"] - 0.6 * r), (0.0, 0.0, s["skr"] - 0.6 * r)
    for side in "lr":      # a thigh that comes up carries its plate with it
        up = vp.wrap(rig.angle(p, "thigh_" + side)); k = "skirt_" + side; p[k] = (0.0, 0.0, p[k][2] + max(0.0, up) * 0.55 + (min(0.0, up) * 0.45 * s["kn"] if side == "r" else 0.0))
    for h in "lr":      # the cape: each length turned by sway(); it never goes through the floor, it gathers
        for i in (1, 2, 3): p["cape_%s%d" % (h, i)] = (0.0, 0.0, s["cape_%s%d" % (h, i)] - (rig.angle(p, "torso") * 0.8 if i == 1 else 0.0))
        top = rig.point(p, "cape_%s1" % h)[1]; room = rig.pivot["ground"][1] - 1.5 * G - top; k = min(1.0, room / (89 * G)); p["cape_%s1" % h] += (1.0 + 0.3 * (1 - k), k)
    span(rig, p); return p


def span(rig: vp.Rig, p: dict) -> None:
    """The back of the cape: every length hangs to the middle between the two halves and is drawn out as wide as they have parted (cape.py)."""
    wide = 1.0; tall = p["cape_l1"][4]
    for i, (_, y) in enumerate(cape.CUTS):
        n = "cape_m%d" % (i + 1); y -= 2; e = {h: rig.point(p, "cape_%s%d" % (h, i + 1), ((x - cape.JOINT[h][i][0]) * G, (y - cape.JOINT[h][i][1]) * G)) for h, x in (("l", 68.0), ("r", 62.0))}
        p[n] = (0.0, 0.0, 0.0); j = rig.point(p, n); mx, my = (e["l"][0] + e["r"][0]) / 2, (e["l"][1] + e["r"][1]) / 2; part = max(0.0, e["r"][0] - e["l"][0]) / G; want = max(1.0, min(2.6, (part + 12) / (2 * cape.BACK)))
        p[n] = (0.0, 0.0, vp.wrap(math.degrees(math.atan2(j[0] - mx, max(1.0, my - j[1]))) - rig.angle(p, rig.parent[n])), want / wide, tall if i == 0 else 1.0); wide = want
        if i == 2: have = rig.point(p, n, (0.0, (y - cape.JOINT["m"][i][1]) * G))[1] - j[1]; p[n] = p[n][:4] + (max(1.0, min(1.3, (max(e["l"][1], e["r"][1]) - 2 * G - j[1]) / max(1.0, have))),)      # as long as the halves at its two sides


def sway(spec, rig: vp.Rig, dur: float, loop: bool, h: float = 1 / 120) -> list:
    """The turn of every length of the cape at each step: heavy cloth on springs, dragged by the shoulders, moved by "wind" (all of it, + = towards the hero) and "gust" (both halves apart), breathing slowly."""
    names = [(a, b) for a in "lr" for b in (1, 2, 3)]; pos = {n: 0.0 for n in names}; vel = dict(pos); steps = round(dur / h); out = []; last = None; neck = rig.pivot["torso"]
    for run in range(2 if loop else 1):
        for i in range(steps + 1):
            t = min(i * h, dur); s = norm(spec(t)); a = math.radians(s["lean"] + s["tor"] + s["bel"]); x = s["pel"][0] + 22 * math.sin(a); y = s["pel"][1] - s["ty"]; last = last or (x, y); vx, vy = (x - last[0]) / h, (y - last[1]) / h; last = (x, y); q = math.tau * t / 3.2
            for a_, b in names:
                side = 1 if a_ == "l" else -1; w = (0.35, 0.8, 1.5)[b - 1]; want = (0.10 * vx * w + s["wind"] * w + side * (s["gust"] * w + 0.05 * max(0.0, vy) * w) + w * 1.9 * math.sin(q - 0.9 * b + (0.0 if side > 0 else 1.1))); want = max(-30.0, min(30.0, want)); K, D = (90, 11) if b == 1 else (62, 8.5) if b == 2 else (44, 6.5)
                vel[a_, b] += ((want - pos[a_, b]) * K - vel[a_, b] * D) * h; pos[a_, b] += vel[a_, b] * h
            if run == (1 if loop else 0): out.append({"cape_%s%d" % n: pos[n] for n in names})
    return out


def clip(rig: vp.Rig, keys: list, fx: dict = None, nxt: str = "", loop: bool = False, tweak=None, **extra) -> dict:
    dur = keys[-1][0]; n = max(2, round(dur * (60 if dur < 3.1 else 30))); times = sorted(set([round(i * dur / n, 3) for i in range(n + (0 if loop else 1))] + [round(k[0], 3) for k in keys if not (loop and k[0] >= dur)]))

    def spec(t):
        s = at(keys, t); return norm(tweak(t, s)) if tweak else s
    lag, h = {}, 1 / 120; pos = vel = 0.0; sp = spec(0.0); px = sp["pel"][0]; steps = round(dur / h); runs = 2 if loop else 1
    for run in range(runs):
        for i in range(steps + 1):
            x = spec(min(i * h, dur))["pel"][0]; want = max(-26.0, min(26.0, (x - px) / h * -0.16)); px = x; vel += ((want - pos) * 190 - vel * 17) * h; pos += vel * h
            if run == runs - 1: lag[i] = pos
    out = []; cloth = sway(spec, rig, dur, loop)
    for t in times:
        s = dict(spec(t)); s.update(cloth[min(steps, round(t / h))]); q = lag[min(steps, round(t / h))]; s["skl"] += q; s["skr"] += q; out.append((t, solve(rig, s), "l"))
    for part in out[0][1]:      # no joint jumps a turn between two keys, and each ends within half a turn of rest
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


def ramp(*k) -> list: return [[t, v, "s"] for t, v in k]


def pulse(dur: float, *spans) -> list:
    k = [[0.0, 1.0 if spans and spans[0][0] <= 0 else 0.0, "l"]]
    for a, b in spans:
        if a > 0: k += [[round(a - 0.001, 3), 0.0, "l"], [a, 1.0, "l"]]
        k.append([b, 1.0, "l"])
        if b < dur: k.append([round(b + 0.001, 3), 0.0, "l"])
    if k[-1][0] < dur: k.append([dur, 0.0, "l"])
    return k


def fore(*k) -> dict: return {n: [[t, n + "_fore" if on else n] for t, on in k] for n in BACK}      # the right hand out from behind his back (1) or home again (0)


def grips(*k) -> dict:      # the right arm drawn for the sword, in front of him (2; 3 = the hand open), out from behind his back (1), or home (0)
    f = lambda n: [[t, n + ("_out" if on >= 2 and n in ("arm_r", "forearm_r", "wrist_r") else ("_open" if on == 3 else "_grip") if on >= 2 and n == "hand_r" else "_fore" if on and n != "arm_r" else "")] for t, on in k]; return {n: f(n) for n in BACK + ("arm_r",)}


def reach(hand: list) -> dict:
    """The swaps of a clip: whenever the left hand is not the picture's own, the arm is the one drawn for reaching."""
    out = lambda n: [[t, n if h == "hand_l" else n + "_out"] for t, h in hand]
    return {"hand_l": hand, "arm_l": out("arm_l"), "forearm_l": out("forearm_l"), "wrist_l": out("wrist_l")}
