"""The Kobold Mage's clips for rig.json, made from the kit's own animations (data/kobold_mage_skeleton.json `animations`: per bone a list
of keys {"t", "x", "y" (art px offsets from rest), "rot" (deg, Godot's sign), "sx", "sy", "ease"}, a channel missing from a key keeps
its last value; the eye overlay and the staff flame are slot attachments keyed in time), stretched for a turn-based duel and given the
game's state names, as the Gargoyle Spearman's (art_src/enemy_spearman/rig/tools/spearman_anims.py, approved):

  idle          the kit's idle x1.5 (2.4 s): a breath, the tail, tabard and crest swaying, the flame flickering, a blink
  hurt          knocked off his feet a step back, clutches his chest, props himself on the staff (0.6 s)
  stagger       totters and drops onto his robe, hanging on to the staff (0.85 s), "next" stunned
  stunned       sat in a heap, rocking on the upright staff (2.4 s loop), the spiral eye, the kit's stars
  hurt_stunned  a jolt there (0.42 s), "next" stunned
  recover       climbs up the staff, shakes his head, thumps it: the flame flares (0.9 s), "next" idle
  defeated      the staff topples and goes out, he sinks down and his own fire burns him to ash (2.9 s)
All but idle are key poses of 2026-12-23 (the owner's one by one review): K, solve and bake below. In the kit's clips
every pose is kept above the floor: the body (the root's parts: both feet and the robe on the hip) is raised by what sinks under it,
the tail folds up at its root, the dropped staff is raised on its own. Eye expressions: scale tracks on the four overlay parts (one
shown at a time, switched on the frame). FX params: flame (the staff's flame sheet, on unless it is out), spark / stars / dust /
staff_smoke (the kit's sheets, EnemyRigLoops), smoke + fade (the death dissolve, EnemyRigFx).
"""

import kobold_pose as vp

KIT: dict = {}       # name -> the kit's animation (build() reads the skeleton json)
PART_OF: dict = {}   # kit bone -> rig part (build_kobold.py fills it)
FLOOR = 646.0        # the soles' last row ends here (rig y): nothing goes lower
EYES = ("eye_blink", "eye_hurt", "eye_stun", "eye_dead")
FOLDS = ("tail",)    # parts that fold up rather than lift him
RIG: list = []
LAST_FOLD: dict = {}


def _sample(keys: list, t: float, field: str, default: float) -> float:
    ks = [k for k in keys if field in k]
    if not ks:
        return default
    vals = [(float(k["t"]), float(k[field])) for k in ks]
    if t <= vals[0][0]: return vals[0][1]
    for (t0, v0), (t1, v1) in zip(vals, vals[1:]):
        if t <= t1:
            u = 0.0 if t1 <= t0 else (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)   # the kit's "smooth" ease
            return v0 + (v1 - v0) * u
    return vals[-1][1]


def _roots(r) -> list:
    return [n for n in r.parts if not r.parent[n]]


def _turn_above(r, pose: dict, part: str) -> dict:
    base = pose.get(part, (0.0, 0.0, 0.0))
    last = LAST_FOLD.get(part, 0.0)
    if r.lowest(pose, part) <= FLOOR and abs(last) < 0.5:
        return pose
    for k in range(0, 720):
        for sgn in ((1,) if k == 0 else (-1, 1)):
            off = last + sgn * k * 0.5
            cand = dict(pose, **{part: (base[0], base[1], round(base[2] + off, 2)) + tuple(base[3:])})
            if r.lowest(cand, part) <= FLOOR:
                LAST_FOLD[part] = off if abs(off) > 0.25 else 0.0
                return cand
    return pose


MARGIN: dict = {}   # fold part -> how far under its joint it must reach whatever its turn (its pivot sits inside its picture)


def _margin(part: str) -> float:
    if part not in MARGIN:
        import math
        pts = vp.PIXELS.get(part, [(0.0, 0.0)])
        MARGIN[part] = min(max(x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)) for x, y in pts) for a in range(0, 360, 3)) + 4.0
    return MARGIN[part]


def _lift(pose: dict) -> dict:
    """Keep the pose above the floor (see the module doc)."""
    if not RIG: return pose
    r = RIG[0]
    pose = dict(pose)
    low = max(r.lowest(pose, n) for n in r.parts if n != "staff" and n not in FOLDS and n not in EYES)
    low = max([low] + [r.world(pose, w)[1] + _margin(w) for w in FOLDS])
    if low > FLOOR:
        for n in _roots(r):
            v = pose.get(n, (0.0, 0.0, 0.0))
            pose[n] = (v[0], round(v[1] - (low - FLOOR), 2), v[2]) + tuple(v[3:])
    for w in FOLDS:
        pose = _turn_above(r, pose, w)
    sl = r.lowest(pose, "staff")
    if sl > FLOOR:   # move the staff up in world space: its offset is in its parent's frame
        import math
        a = math.radians(r.world(pose, r.parent["staff"])[2])
        d = sl - FLOOR
        v = pose.get("staff", (0.0, 0.0, 0.0))
        pose["staff"] = (round(v[0] - d * math.sin(a), 2), round(v[1] - d * math.cos(a), 2), v[2]) + tuple(v[3:])
    return pose


def kit_pose(name: str, t: float, grid: int) -> dict:
    out = {}
    for bone, keys in KIT[name]["bones"].items():
        part = PART_OF.get(bone)
        if not part: continue
        out[part] = (_sample(keys, t, "x", 0.0) * grid, _sample(keys, t, "y", 0.0) * grid, _sample(keys, t, "rot", 0.0),
                     _sample(keys, t, "sx", 1.0), _sample(keys, t, "sy", 1.0))
    return out


def kit_clip(name: str, grid: int, stretch: float, ease: str = "s", step: float = 0.0) -> tuple:
    """The kit clip on its own key times (plus every `step` s of kit time), stretched and kept above the floor."""
    a = KIT[name]
    grid_t = {round(i * step, 4) for i in range(int(float(a["duration"]) / step) + 1)} if step > 0 else set()
    times = sorted({float(k["t"]) for keys in a["bones"].values() for k in keys} | {0.0, float(a["duration"])} | grid_t)
    LAST_FOLD.clear()
    return float(a["duration"]) * stretch, [(t * stretch, _lift(kit_pose(name, t, grid)), ease) for t in times]


def _eye_tracks(spans: list, dur: float) -> list:
    """spans: [(t0, t1, eye)] -> scale tracks of the four overlay parts, each shown only inside its spans (switched on the frame)."""
    out = []
    for e in EYES:
        mine = sorted((a, b) for a, b, n in spans if n == e)
        if not mine:
            continue
        ks = [[0.0, 0, 0, 0, 0, 0, "l"]]
        for a, b in mine:
            if a > 0.0: ks.append([round(a - 0.001, 4), 0, 0, 0, 0, 0, "l"])
            else: ks = []
            ks.append([round(a, 4), 0, 0, 0, 1, 1, "l"])
            if b < dur:
                ks += [[round(b - 0.001, 4), 0, 0, 0, 1, 1, "l"], [round(b, 4), 0, 0, 0, 0, 0, "l"]]
        if ks[-1][0] < dur: ks.append([round(dur, 4)] + ks[-1][1:])
        out.append({"part": e, "keys": ks})
    return out


def _kit_eyes(name: str, stretch: float) -> list:
    """The kit's eye_overlay attachment keys as spans on the stretched time line."""
    ks = KIT[name].get("slots", {}).get("eye_overlay", [])
    dur = float(KIT[name]["duration"]) * stretch
    spans = []
    for i, k in enumerate(ks):
        att = k.get("attachment")
        if not att: continue
        end = float(ks[i + 1]["t"]) * stretch if i + 1 < len(ks) else dur
        spans.append((float(k["t"]) * stretch, end, str(att).split("/")[-1]))
    return spans


def _on(dur: float) -> list:
    return [[0.0, 1.0, "l"], [dur, 1.0, "l"]]


def _clip(rig: vp.Rig, keys: list, dur: float, loop: bool, fx: dict = None, nxt: str = "", eyes: list = None) -> dict:
    fx = dict(fx or {})
    fx.setdefault("flame", _on(dur))
    out = {"duration": round(dur, 3), "loop": loop, "tracks": vp.tracks(keys, list(rig.parts)) + _eye_tracks(eyes or [], dur), "fx": fx}
    if nxt: out["next"] = nxt
    return out


def _add(*poses) -> dict:
    out = {}
    for p in poses:
        for n, v in p.items():
            a = out.get(n, (0.0, 0.0, 0.0, 1.0, 1.0))
            v = tuple(v) + (1.0, 1.0) if len(v) == 3 else tuple(v)
            a = tuple(a) + (1.0, 1.0) if len(a) == 3 else tuple(a)
            out[n] = (a[0] + v[0], a[1] + v[1], a[2] + v[2], a[3] * v[3], a[4] * v[4])
    return out


def _mix(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n in set(a) | set(b):
        va = tuple(a.get(n, (0.0, 0.0, 0.0))) + ((1.0, 1.0) if len(a.get(n, (0, 0, 0))) == 3 else ())
        vb = tuple(b.get(n, (0.0, 0.0, 0.0))) + ((1.0, 1.0) if len(b.get(n, (0, 0, 0))) == 3 else ())
        u2 = u * u * (3 - 2 * u)
        out[n] = tuple(x + (y - x) * u2 for x, y in zip(va, vb))
    return out


def _pulse(t: float, dur: float, width: float = 0.06) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [t + width, 0.0, "l"], [dur, 0.0, "l"]]


def _hold(on_at: float, dur: float) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, on_at - 0.005), 0.0, "l"], [on_at, 1.0, "l"], [dur, 1.0, "l"]]


def idle(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("idle", g, 1.5)
    return _clip(rig, keys, dur, True, eyes=_kit_eyes("idle", 1.5))


def staff_up(rig: vp.Rig, ang: float) -> tuple:
    """(unit vector up the staff turned by ang from rest, its lower end from the hand)."""
    import math
    tx, ty = -15.0, -111.0
    pts = vp.PIXELS["staff"]
    fy = max(y for _x, y in pts)
    fx = sum(x for x, y in pts if y > fy - 4) / max(1, sum(1 for _x, y in pts if y > fy - 4))
    n = math.hypot(tx - fx, ty - fy)
    ux, uy = (tx - fx) / n, (ty - fy) / n
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return (ux * c - uy * s_, ux * s_ + uy * c), (fx * c - fy * s_, fx * s_ + fy * c)


def place(rig: vp.Rig, pose: dict, n: str, x: float, y: float, ang: float) -> dict:
    """Part n at a place and angle in the world, whatever carries it."""
    import math
    px, py, pa = rig.world(pose, rig.parent[n])
    c, s_ = math.cos(math.radians(-pa)), math.sin(math.radians(-pa))
    bx, by = rig.rest_local(n)
    pose[n] = ((x - px) * c - (y - py) * s_ - bx, (x - px) * s_ + (y - py) * c - by, ang - pa)
    return pose


def _clear(rig: vp.Rig, pose: dict, n: str) -> dict:
    """Turn part n at its joint by the least that keeps it on the stones."""
    if rig.lowest(pose, n) <= FLOOR: return pose
    x, y, r = pose.get(n, (0.0, 0.0, 0.0))[:3]
    for k in range(1, 480):
        for sg in (1, -1):
            q = dict(pose, **{n: (x, y, r + sg * k * 0.25)})
            if rig.lowest(q, n) <= FLOOR: return q
    return pose


def K(t: float, body: tuple = (0, 0, 0, 1), parts: dict = None, staff: tuple = (0, 0), feet: tuple = ((0, 0), (0, 0)), e: str = "s") -> tuple:
    """A key: body = (along, up, lean, how tall the robe stands: 1 = upright, less = sunk down with the hem on the stones), parts = turns of the
    rest, staff = (its angle in the world, 1 = its foot on the ground and the shaft slides in his hand / 0 = carried), feet = (hero side, far)
    offsets in rig px."""
    v = [float(x) for x in (*body, *staff, *feet[0], *feet[1])]
    return t, v, {n: float(a) for n, a in (parts or {}).items()}, e


def _ease(u: float, e: str) -> float:
    return u if e == "l" else 1 - (1 - u) ** 3 if e == "o" else u ** 3 if e == "i" else u * u * (3 - 2 * u)


def solve(rig: vp.Rig, v: list, turns: dict) -> dict:
    along, up, lean, tall, ang, plant, bx, by, fx, fy = v
    robe = max(y for _x, y in vp.PIXELS["robe_lower"])
    pose = {n: (0.0, 0.0, a) for n, a in turns.items()}
    pose["hip"] = (along, robe * (1 - tall) - up, lean)
    for n in ("robe_lower", "tabard"): pose[n] = (0.0, 0.0, turns.get(n, 0.0) - (0.0 if n == "tabard" else lean * 0.6), 1.0 + (1.0 - tall) * 0.35, tall)
    pose["tail"] = (0.0, -0.8 * robe * (1 - tall), turns.get("tail", 0.0))       # it lies on the ground, it does not sink with him
    pose["foot_back"], pose["foot_front"] = (bx, by, turns.get("foot_back", 0.0)), (fx, fy, turns.get("foot_front", 0.0))
    for n in ("tail", "arm_front", "hand_front"): pose = _clear(rig, pose, n)
    if ang is not None:
        hx, hy, _ = rig.world(pose, "hand_back_fingers")
        (ux, uy), (qx, qy) = staff_up(rig, ang)
        s_ = plant * (FLOOR - 4.0 - (hy + qy)) / uy if abs(uy) > 0.2 else 0.0
        pose = place(rig, pose, "staff", hx + ux * s_, hy + uy * s_, ang)
    return pose


def bake(rig: vp.Rig, keys: list, step: float = 1 / 30) -> list:
    ts = sorted({k[0] for k in keys} | {round(keys[0][0] + i * step, 4) for i in range(int((keys[-1][0] - keys[0][0]) / step) + 1)})
    out = []
    for t in ts:
        j = next((i for i in range(1, len(keys)) if t <= keys[i][0] + 1e-6), len(keys) - 1)
        (t0, v0, p0, _), (t1, v1, p1, e) = keys[j - 1], keys[j]
        u = _ease(max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))), e)
        v = [a + (b - a) * u for a, b in zip(v0, v1)]
        turns = {n: p0.get(n, 0.0) + (p1.get(n, 0.0) - p0.get(n, 0.0)) * u for n in set(p0) | set(p1)}
        still = all(abs(a - b) < 1e-3 for a, b in zip(v, [0, 0, 0, 1, 0, 0, 0, 0, 0, 0])) and all(abs(a) < 0.05 for a in turns.values())
        out.append((t, {} if still else solve(rig, v, turns), "l"))
    return out


def hurt(rig: vp.Rig, g: int) -> dict:
    """The blow knocks him off his feet for an instant: chest and snout thrown back, the staff flying up; he lands a step back, sinks and
    clutches his chest, props himself on the staff and straightens up."""
    snap = {"torso": 15, "head": 15, "head_crest": -10, "hood_collar": -5, "arm_back": 26, "arm_front": -38, "hand_front": -20, "tail": 16, "tabard": -14}
    fold = {"torso": -10, "head": -10, "head_crest": 8, "arm_back": 4, "arm_front": 52, "hand_front": 20, "tail": -10, "tabard": 6}
    keys = bake(rig, [K(0.0), K(0.06, (20, 14, 6, 1.0), snap, (22, 0), ((14, -12), (20, -16)), "o"), K(0.14, (30, 6, 7, 0.98), snap, (26, 0), ((22, -6), (28, -8)), "s"),
                      K(0.22, (30, 0, 2, 0.8), dict(fold, torso=0, head=2), (10, 1), ((24, 0), (30, 0)), "i"), K(0.34, (26, 0, -2, 0.84), fold, (6, 1), ((22, 0), (28, 0)), "s"),
                      K(0.47, (10, 0, 0, 0.96), {"torso": -3, "head": 3, "arm_front": 14}, (3, 1), ((8, -6), (10, -6)), "s"), K(0.6)])
    return _clip(rig, keys, 0.6, False, {"spark": _pulse(0.02, 0.6), "dust": _pulse(0.21, 0.6)}, eyes=[(0.0, 0.4, "eye_hurt")])


# stunned: sat down in a heap of robe, both hands' worth of weight on the upright staff
SIT = (10, 0, 0, 0.62)
SIT_P = {"torso": -12, "head": -12, "head_crest": 8, "arm_back": 34, "arm_front": 48, "hand_front": 14, "tail": -6, "tabard": 4}
SIT_S = (8, 1)
SIT_F = ((-12, 0), (16, 0))


def _plus(a: dict, b: dict) -> dict:
    return {n: a.get(n, 0.0) + b.get(n, 0.0) for n in set(a) | set(b)}


def stagger(rig: vp.Rig, g: int) -> dict:
    """Break: thrown back on his heels with the arms flung out, he totters, the legs give and he drops onto his robe, hanging on to the staff."""
    reel = {"torso": 19, "head": 20, "head_crest": -14, "hood_collar": -6, "arm_back": 40, "arm_front": -58, "hand_front": -24, "tail": 20, "tabard": -18}
    tot = {"torso": -5, "head": 8, "arm_back": 12, "arm_front": 30, "tail": -8, "tabard": 8}
    keys = bake(rig, [K(0.0), K(0.08, (24, 10, 8, 1.0), reel, (30, 0), ((16, -8), (26, -16)), "o"), K(0.2, (32, 0, 10, 0.98), reel, (34, 0), ((20, 0), (34, 0)), "s"),
                      K(0.42, (18, 0, -3, 0.94), tot, (4, 1), ((6, 0), (30, 0)), "s"), K(0.6, (12, 0, -1, 0.54), _plus(SIT_P, {"torso": -5, "head": -8, "arm_front": -20}), (10, 1), SIT_F, "i"),
                      K(0.7, (11, 0, 0, 0.66), _plus(SIT_P, {"head": 5}), (7, 1), SIT_F, "o"), K(0.85, SIT, SIT_P, SIT_S, SIT_F)])
    return _clip(rig, keys, 0.85, False, {"spark": _pulse(0.02, 0.85), "dust": _pulse(0.59, 0.85), "stars": _hold(0.62, 0.85)}, "stunned",
                 [(0.0, 0.6, "eye_hurt"), (0.6, 0.85, "eye_stun")])


def stunned(rig: vp.Rig, g: int) -> dict:
    """Loop: he rocks round on the staff, the head rolling after, the crest and tail behind that."""
    import math
    dur, n, keys = 2.4, 24, []
    for i in range(n + 1):
        t = i / n
        w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append(K(t * dur, (SIT[0] + 3.5 * w(1, 0), 0, SIT[2] + 2.0 * w(1, 0), SIT[3] + 0.018 * w(2, 0)),
                      _plus(SIT_P, {"torso": 3.0 * w(1, 0.05), "head": 7.0 * w(1, 0.15), "head_crest": 5.0 * w(1, 0.24), "arm_front": -4.0 * w(1, 0.1), "tail": 5.0 * w(1, 0.25),
                                    "tabard": 3.0 * w(1, 0.18)}), (SIT_S[0] + 3.5 * w(1, 0.03), 1), SIT_F, "l"))
    return _clip(rig, bake(rig, keys, 0.1), dur, True, {"stars": _on(dur)}, eyes=[(0.0, dur, "eye_stun")])


def hurt_stunned(rig: vp.Rig, g: int) -> dict:
    jolt = _plus(SIT_P, {"torso": 15, "head": 16, "head_crest": -12, "arm_front": -34, "tail": 10})
    keys = bake(rig, [K(0.0, SIT, SIT_P, SIT_S, SIT_F), K(0.06, (20, 0, 5, 0.68), jolt, (16, 1), SIT_F, "o"), K(0.14, (20, 0, 5, 0.68), jolt, (16, 1), SIT_F, "l"),
                      K(0.42, SIT, SIT_P, SIT_S, SIT_F)])
    return _clip(rig, keys, 0.42, False, {"spark": _pulse(0.02, 0.42), "stars": _on(0.42)}, "stunned", [(0.0, 0.24, "eye_hurt"), (0.24, 0.42, "eye_stun")])


def recover(rig: vp.Rig, g: int) -> dict:
    """He climbs up the staff, shakes the daze out of his snout and thumps the staff: the flame flares up again."""
    up = {"torso": 6, "head": 10, "head_crest": -8, "arm_back": 14, "arm_front": -14, "tail": 10}
    keys = bake(rig, [K(0.0, SIT, SIT_P, SIT_S, SIT_F), K(0.12, (9, 0, -2, 0.58), _plus(SIT_P, {"torso": -4}), SIT_S, SIT_F), K(0.36, (4, 0, 1, 1.0), up, (4, 1), ((0, 0), (6, 0)), "o"),
                      K(0.45, (3, 0, 0, 0.98), dict(up, head=-10, head_crest=10), (3, 0.5), e="s"), K(0.54, (2, 0, 0, 1.0), dict(up, head=9, arm_back=20), (4, 0), e="s"),
                      K(0.64, (0, 0, 0, 0.93), {"torso": -4, "head": -4, "arm_back": 0}, (0, 1), e="i"), K(0.9)])
    return _clip(rig, keys, 0.9, False, {"stars": [[0.0, 1.0, "l"], [0.12, 0.0, "l"], [0.9, 0.0, "l"]], "flame": [[0.0, 1.0, "l"], [0.63, 1.0, "l"], [0.64, 0.0, "l"], [0.86, 0.0, "l"], [0.87, 1.0, "l"], [0.9, 1.0, "l"]],
                                         "charge": [[0.0, 0.0, "l"], [0.63, 0.0, "l"], [0.64, 1.0, "l"], [0.86, 1.0, "l"], [0.87, 0.0, "l"], [0.9, 0.0, "l"]]}, "idle", [(0.0, 0.14, "eye_stun")])


def defeated(rig: vp.Rig, g: int) -> dict:
    """The last blow: he reels, the staff slips away, goes over and its flame dies in smoke; he sinks to the ground with his hands to his
    chest, and his own fire comes out from under the robe: it burns down over him to a heap of ash."""
    import math
    reel = {"torso": 20, "head": 22, "head_crest": -14, "hood_collar": -6, "arm_back": 44, "arm_front": -60, "hand_front": -24, "tail": 20, "tabard": -18}
    clutch = {"torso": -8, "head": -6, "head_crest": 6, "arm_back": -34, "arm_front": 56, "hand_front": 24, "tail": -8, "tabard": 6}
    kneel = {"torso": -14, "head": -16, "head_crest": 10, "arm_back": -40, "arm_front": 58, "hand_front": 24, "tail": -10, "tabard": 6}
    heap = {"torso": -34, "head": -20, "head_crest": 12, "arm_back": 44, "arm_front": 62, "hand_front": 10, "tail": -16, "tabard": 4}
    dur, f2 = 2.9, ((4, 0), (30, 0))
    keys = bake(rig, [K(0.0), K(0.09, (26, 12, 9, 1.0), reel, (30, 0), ((16, -10), (28, -18)), "o"), K(0.24, (34, 0, 11, 0.98), reel, (32, 0), ((22, 0), (36, 0)), "s"),
                      K(0.5, (22, 0, -2, 0.9), clutch, (30, 0), ((10, 0), (32, 0)), "s"), K(0.72, (18, 0, -2, 0.55), kneel, (30, 0), f2, "i"), K(0.8, (18, 0, -2, 0.6), kneel, (30, 0), f2, "o"),
                      K(1.1, (18, 0, -3, 0.57), _plus(kneel, {"head": 14}), (30, 0), f2, "s"), K(1.3, (18, 0, -3, 0.56), _plus(kneel, {"head": 12}), (30, 0), f2, "l"),
                      K(1.75, (12, 0, -5, 0.34), heap, (30, 0), f2, "i"), K(dur, (12, 0, -5, 0.26), heap, (30, 0), f2, "l")])
    # the staff leaves his hand at 0.2 s: its foot drops to the stones, it stands a blink and goes over towards the hero
    t0 = 0.2
    x0, y0, a0 = rig.world(next(p for t, p, _ in keys if t >= t0 - 1e-6), "staff")
    (_u, (q0x, q0y)) = staff_up(rig, a0)
    foot = (x0 + q0x, y0 + q0y)
    lying = -84.0
    out = []
    for t, pose, e in keys:
        if t > t0:
            u = min(1.0, (t - t0) / 0.18)
            v = max(0.0, min(1.0, (t - t0 - 0.12) / 0.52))
            w = max(0.0, min(1.0, (t - t0 - 0.64) / 0.2))
            a = a0 + (lying - a0) * v ** 2.2 + 5 * 4 * w * (1 - w)
            fx, fy = foot[0] + (330.0 - foot[0]) * u, foot[1] + (FLOOR - 4 - foot[1]) * u * u
            _n, (qx, qy) = staff_up(rig, a)
            pose = place(rig, dict(pose), "staff", fx - qx, fy - qy, a)
            d = rig.lowest(pose, "staff") - FLOOR
            if d > 0: pose = place(rig, pose, "staff", fx - qx, fy - qy - d, a)
        out.append((t, pose, e))
    fx = {"spark": _pulse(0.02, dur), "flame": [[0.0, 1.0, "l"], [0.835, 1.0, "l"], [0.84, 0.0, "l"], [dur, 0.0, "l"]], "staff_smoke": _pulse(0.84, dur, 0.1),
          "dust": _pulse(0.71, dur), "burn": _pulse(1.15, dur),
          "smoke": [[0.0, 0.0, "s"], [1.75, 0.0, "s"], [1.8, 1.0, "s"], [2.5, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.65, 0.0, "s"], [2.25, 1.0, "l"], [dur, 1.0, "l"]]}
    return _clip(rig, out, dur, False, fx, eyes=[(0.0, 0.5, "eye_hurt"), (0.5, dur, "eye_dead")])


# he comes in (UnitEntrance): out of the furnace under the floor. The hatch (fx/hatch.py) lies PIT px right of his place
PIT, OUT, SLAM, LIGHT = 66.0, 0.67, 0.84, 0.97     # he is over the edge, the lid is shut, the staff takes fire
EDGE = -8.0           # where the pit's near edge cuts him, px from the ground line
CLIMB = [(0.12, PIT, 262, "l"), (0.20, PIT, 200, "o"), (0.36, PIT, 116, "s"), (0.42, PIT, 136, "s"), (0.46, PIT, 136, "l"), (0.62, PIT - 5, 34, "s"), (OUT, PIT - 20, -4, "l"),
         (0.73, 22, -16, "l"), (0.78, 0, 0, "i")]     # s, px right of his place, px under it: a heave, his weight drags him back a little, a second one that gets him over


def _climb(t: float) -> tuple:
    if t <= CLIMB[0][0]: return CLIMB[0][1:3]
    for (t0, x0, y0, _), (t1, x1, y1, e) in zip(CLIMB, CLIMB[1:]):
        if t <= t1:
            u = _ease((t - t0) / (t1 - t0), e)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return 0.0, 0.0


def _grip(rig: vp.Rig, keys: list, on: float, off: float) -> list:
    """His free hand holds the edge of the hatch from `on` to `off`: the arm turns so that the hand stays on it while the body is hauled up past it."""
    out = []
    for t, pose, e in keys:
        w = min(1.0, max(0.0, (t - on) / 0.05)) * min(1.0, max(0.0, (off - t) / 0.06))
        if w > 0:
            edge = 640.0 + (EDGE - _climb(t)[1]) / 0.8271 + 6.0
            own = pose.get("arm_front", (0.0, 0.0, 0.0))[2]
            lo, hi = -165.0, 10.0                 # over his head .. hanging down
            for _ in range(24):
                mid = (lo + hi) / 2
                q = dict(pose, arm_front=(0.0, 0.0, mid), hand_front=(0.0, 0.0, -20.0))
                if rig.lowest(q, "hand_front") < edge: lo = mid
                else: hi = mid
            pose = dict(pose, arm_front=(0.0, 0.0, own + (lo - own) * w))
            h = pose.get("hand_front", (0.0, 0.0, 0.0))[2]
            pose["hand_front"] = (0.0, 0.0, h + (-20.0 - h) * w)
        out.append((t, pose, e))
    return out


def enter(rig: vp.Rig, g: int) -> dict:
    """The keeper of the furnace climbs out: a claw slaps down on the edge, he hauls himself up by it, sags, bends over it and drags his weight out, a hop
    off the hatch that falls shut behind him; he thumps the staff, the flame wakes in it, and he looks up at whoever might burn."""
    hang = {"torso": 4, "head": 14, "head_crest": -10, "arm_back": -26, "arm_front": -120, "tail": 10}
    pull = {"torso": -9, "head": -6, "head_crest": 8, "arm_back": -4, "arm_front": -60, "tail": -8, "tabard": 6}
    sag = {"torso": 3, "head": 6, "head_crest": -8, "arm_back": -14, "arm_front": -70, "tail": 8, "tabard": -4}
    drag = {"torso": -20, "head": -4, "head_crest": 10, "arm_back": 14, "arm_front": -20, "tail": -12, "tabard": 10}
    hop = {"torso": -8, "head": 8, "head_crest": -10, "arm_back": 10, "arm_front": -10, "hand_front": -10, "tail": 18, "tabard": -12}
    crouch = {"torso": -13, "head": -10, "head_crest": 12, "arm_back": 10, "arm_front": 34, "hand_front": 10, "tail": -12, "tabard": 6}
    look = {"torso": 4, "head": 9, "head_crest": -6, "arm_back": 6, "arm_front": -6, "tail": 6}
    keys = bake(rig, [K(0.0, (0, 0, -3, 1.0), hang, (17, 0)), K(0.2, (0, 0, -3, 1.0), hang, (17, 0)), K(0.34, (0, 0, -9, 0.92), pull, (12, 0)), K(0.43, (0, 0, 0, 1.0), sag, (14, 0)),
                      K(0.47, (0, 0, 0, 1.0), dict(sag, head=2), (14, 0)), K(0.60, (0, 0, -13, 0.84), drag, (0, 0), ((-10, -16), (0, -4))), K(OUT + 0.02, (0, 6, -4, 1.0), hop, (-6, 0), ((-12, -16), (4, -12)), "o"),
                      K(0.79, (0, 0, -3, 0.72), crouch, (5, 0.5), e="i"), K(0.90, (0, 0, 1, 1.0), look, (5, 0)), K(LIGHT, (0, 0, 0, 0.92), {"torso": -4, "head": -3}, (0, 1), e="i"),
                      K(1.10, (0, 0, 0, 1.0), look, (1, 0.6)), K(1.3)], 1 / 60)
    keys = _grip(rig, keys, 0.17, OUT)
    dur = 1.3
    off, on = [0.0, 0.0, "l"], [dur, 1.0, "l"]
    return _clip(rig, keys, dur, False, {"dust": _pulse(0.78, dur), "charge": [off, [LIGHT - 0.01, 0.0, "l"], [LIGHT, 1.0, "l"], [1.19, 1.0, "l"], [1.2, 0.0, "l"], [dur, 0.0, "l"]],
                                         "flame": [off, [1.19, 0.0, "l"], [1.2, 1.0, "l"], on]}, "idle", [(0.50, 0.62, "eye_hurt")])


EXTRA: list = []
V = "res://assets/sprites/vfx/enemy_kobold_mage/"
META = {"fx_points": {"stones": ["ground", [6.0, 4.0]]},      # "ground": a joint that never moves
        "loops": [{"param": "flame", "sheet": V + "staff_flame", "at": "staff_tip", "loop": True},
                  {"param": "spark", "sheet": V + "fire_hit", "at": "chest", "loop": False},
                  {"param": "stars", "sheet": V + "stun_star", "at": "head_top", "loop": True, "level": True},
                  {"param": "dust", "sheet": V + "dust_puff", "at": "stones", "loop": False},
                  {"param": "staff_smoke", "sheet": V + "staff_smoke", "at": "staff_tip", "loop": False},
                  {"param": "burn", "sheet": V + "burn_down", "at": "stones", "loop": False}],
        "enter": {"hidden": 0.12, "pit": EDGE, "still": [V + "hatch_waits", PIT, 0], "shakes": [[0.21, 2.0, 0.06], [SLAM, 8.0, 0.18]],
                  "path": [[round(0.12 + i / 60, 3), *(round(v, 1) for v in _climb(0.12 + i / 60))] for i in range(41)]}}


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("KOBOLD_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict, sizes: dict, grid: int) -> dict:
    import json
    import sys
    from pathlib import Path
    KIT.update(json.loads((Path(sys.argv[1]) / "data" / "kobold_mage_skeleton.json").read_text())["animations"])
    rig, warn = vp.Rig(parts), []
    RIG.append(rig)
    anims = {"idle": idle(rig, grid), "hurt": hurt(rig, grid), "stagger": stagger(rig, grid), "stunned": stunned(rig, grid),
             "hurt_stunned": hurt_stunned(rig, grid), "recover": recover(rig, grid), "defeated": defeated(rig, grid), "enter": enter(rig, grid)}
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
