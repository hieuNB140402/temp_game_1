"""The Gargoyle Spearman's clips for rig.json, made from the kit's own animations (gargoyle_skeleton.json `animations`: per bone a list of
keys {"t", "pos": [x, y] art px, "rot": deg}, Godot's sign, the same thing CutoutRig keys hold), stretched in time for a turn-based duel
and given the game's state names, as the Gargoyle's (art_src/enemy_gargoyle/rig/tools/gargoyle_anims.py, approved):

  idle          the kit's idle x1.5 (2.4 s): a breath, wings and tail stirring, the spear swaying
  hurt          thrown back a step, wings open, the spear's butt struck down to stop himself (0.6 s); stone chips
  stagger       flung back, catches himself on the spear, the knee gives way (0.85 s), "next" stunned
  stunned       on one knee, hanging from the upright spear (2.4 s loop), the kit's stun ring and stars over the head
  hurt_stunned  a flinch there (0.42 s), "next" stunned
  recover       hauls himself up the spear, wings wide (0.9 s), "next" idle
  defeated      slides down the spear onto his knees, falls on his face, the spear topples, he breaks into rubble (2.8 s)
All but idle are key poses of 2026-12-23 (the owner's one by one review), with the feet and the spear solved in the world (baked, grip).
The kit's bones are mapped to the rig's parts (the pelvis bone carries the torso). Every pose is kept above the floor: the body (the
root's parts: torso and both legs) is raised by what sinks under it, the dropped spear on its own.
FX params: spark / stars / ring / dust (the kit's sheets, EnemyRigLoops), smoke + fade (the death dissolve).
"""

import spearman_pose as vp

KIT: dict = {}       # name -> the kit's animation (build() reads gargoyle_skeleton.json)
PART_OF: dict = {}   # kit bone -> rig part (build_spearman.py fills it)
FLOOR = 646.0        # the soles' last row ends here (rig y): nothing goes lower
ROOTS = ("pelvis",)   # the parts on the root
RIG: list = []


def _sample(keys: list, t: float, field: str, dims: int) -> list:
    ks = [k for k in keys if field in k]
    if not ks:
        return [0.0] * dims
    vals = [(float(k["t"]), [float(x) for x in (k[field] if isinstance(k[field], list) else [k[field]])]) for k in ks]
    if t <= vals[0][0]: return vals[0][1]
    for (t0, v0), (t1, v1) in zip(vals, vals[1:]):
        if t <= t1:
            u = 0.0 if t1 <= t0 else (t - t0) / (t1 - t0)
            return [a + (b - a) * u for a, b in zip(v0, v1)]
    return vals[-1][1]


WINGS = ("wing_left", "wing_right", "tail")   # parts that fold up rather than lift him (the kit sweeps them through the stones)


LAST_FOLD: dict = {}   # part -> the fold angle of the previous key in this clip (kit_clip resets it): folds stay continuous


def _turn_above(r, pose: dict, part: str) -> dict:
    """Turn one part at its joint, as close as it can to the previous key's fold, so that all of it stays above the floor (a wing or
    the tail folding up as he lies down). Searching around the last fold keeps it from flipping sides between keys."""
    base = pose.get(part, (0.0, 0.0, 0.0))
    last = LAST_FOLD.get(part, 0.0)
    if r.lowest(pose, part) <= FLOOR and abs(last) < 0.5:
        return pose
    for k in range(0, 720):
        for sgn in ((1,) if k == 0 else (-1, 1)):
            off = last + sgn * k * 0.5
            cand = dict(pose, **{part: (base[0], base[1], round(base[2] + off, 2))})
            if r.lowest(cand, part) <= FLOOR:
                LAST_FOLD[part] = off if abs(off) > 0.25 else 0.0
                return cand
    return pose


def _lift(pose: dict) -> dict:
    """Keep the pose above the floor: the body (the root's parts) is raised by what its own trunk, head, limbs and tail would sink;
    a wing that would still go under folds up at its root instead of lifting him (the kit's fall lies him low, wings through the
    stones); the dropped spear is raised on its own."""
    if not RIG: return pose
    r = RIG[0]
    pose = dict(pose)
    low = max(r.lowest(pose, n) for n in r.parts if n not in ("spear", "pelvis", "ground") and n not in WINGS)
    low = max([low] + [r.world(pose, w)[1] + 12.0 for w in WINGS])   # a folding part's own root must stay above to fold clear
    if low > FLOOR:
        for n in ROOTS:
            dx, dy, rot = pose.get(n, (0.0, 0.0, 0.0))
            pose[n] = (dx, round(dy - (low - FLOOR), 2), rot)
    for w in WINGS:
        pose = _turn_above(r, pose, w)
    sl = r.lowest(pose, "spear")
    if sl > FLOOR:   # move the spear up in world space: its offset is in its parent's frame
        import math
        a = math.radians(r.world(pose, r.parent["spear"])[2])
        d = sl - FLOOR
        dx, dy, rot = pose.get("spear", (0.0, 0.0, 0.0))
        pose["spear"] = (round(dx - d * math.sin(a), 2), round(dy - d * math.cos(a), 2), rot)
    return pose


def kit_pose(name: str, t: float, grid: int) -> dict:
    out = {}
    for bone, keys in KIT[name]["bones"].items():
        part = PART_OF.get(bone)
        if not part: continue
        dx, dy = _sample(keys, t, "pos", 2)
        rot = _sample(keys, t, "rot", 1)[0]
        out[part] = (dx * grid, dy * grid, rot)
    return out


def kit_clip(name: str, grid: int, stretch: float, ease: str = "s", step: float = 0.0) -> tuple:
    """The kit clip on its own key times (plus every `step` s of kit time when given, so a fall that is lifted off the floor key by key
    does not dip between keys), stretched and kept above the floor: (duration, [(t, pose, ease)])."""
    a = KIT[name]
    grid_t = {round(i * step, 4) for i in range(int(float(a["duration"]) / step) + 1)} if step > 0 else set()
    times = sorted({float(k["t"]) for keys in a["bones"].values() for k in keys} | {0.0, float(a["duration"])} | grid_t)
    LAST_FOLD.clear()
    return float(a["duration"]) * stretch, [(t * stretch, _lift(kit_pose(name, t, grid)), ease) for t in times]


def _clip(rig: vp.Rig, keys: list, dur: float, loop: bool, fx: dict = None, nxt: str = "") -> dict:
    out = {"duration": round(dur, 3), "loop": loop, "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx or {}}
    if nxt: out["next"] = nxt
    return out


def _add(*poses) -> dict:
    out = {}
    for p in poses:
        for n, v in p.items():
            a = out.get(n, (0.0, 0.0, 0.0))
            out[n] = (a[0] + v[0], a[1] + v[1], a[2] + v[2])
    return out


def _pulse(t: float, dur: float, width: float = 0.06) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [t + width, 0.0, "l"], [dur, 0.0, "l"]]


def _hold(on_at: float, dur: float) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, on_at - 0.005), 0.0, "l"], [on_at, 1.0, "l"], [dur, 1.0, "l"]]


def idle(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("idle", g, 1.5)
    return _clip(rig, keys, dur, True)


O = (0, 0)
REST = (382.0, 621.0, 0.0, 0.0)      # the spear's grip at rest


def _stand(rig: vp.Rig, pose: dict, back: tuple = (0, 0), front: tuple = (0, 0)) -> dict:
    """Plant both feet (each moved by an offset in rig px from its rest place) under this pose, no claw below the floor."""
    pose = dict(pose)
    for side, (ox, oy) in (("back", back), ("front", front)):
        x, y = vp.ANKLE[vp.LEGS[side][1]]
        for k in range(40):
            rig.plant(pose, side, (x + ox, y + oy - 0.5 * k))
            if rig.lowest(pose, vp.LEGS[side][1]) <= FLOOR + 0.2: break
    return pose


def _ease(u: float, e: str) -> float:
    return u if e == "l" else 1 - (1 - u) ** 3 if e == "o" else u ** 3 if e == "i" else u * u * (3 - 2 * u)


def _clear(rig: vp.Rig, pose: dict, n: str) -> dict:
    """Turn part n at its joint by the least that keeps it on the stones."""
    if rig.lowest(pose, n) <= FLOOR: return pose
    x, y, r = pose.get(n, (0.0, 0.0, 0.0))
    for k in range(1, 240):
        for sg in (1, -1):
            q = dict(pose, **{n: (x, y, r + sg * k * 0.25)})
            if rig.lowest(q, n) <= FLOOR: return q
    wx, wy, wa = rig.world(pose, n)      # no angle clears it (its root lies too low): raise it
    return vp.put(rig, dict(pose), n, wx, wy - (rig.lowest(pose, n) - FLOOR), wa)


def baked(rig: vp.Rig, keys: list, step: float = 1 / 30) -> list:
    """keys: [(t, pose, ease in, (back foot offset, front foot offset) or None, the spear's grip (spearman_pose.grip) or None)] -> linear keys every `step`, the legs solved on each of them so
    the feet neither slide nor sink between keys (None: the pose brings its own legs; the feet fade between the two)."""
    legs = [n for pair in vp.LEGS.values() for n in pair]
    ts = sorted({k[0] for k in keys} | {round(i * step, 4) for i in range(int(keys[-1][0] / step) + 1)})
    out = []
    for t in ts:
        j = next((i for i in range(1, len(keys)) if t <= keys[i][0] + 1e-6), len(keys) - 1)
        (t0, p0, _, f0, g0), (t1, p1, e, f1, g1) = keys[j - 1], keys[j]
        u = _ease(max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))), e)
        pose = {}
        for n in set(p0) | set(p1):
            a, b = p0.get(n, (0, 0, 0)), p1.get(n, (0, 0, 0))
            pose[n] = tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
        if f0 is not None and f1 is not None:
            for n in legs: pose.pop(n, None)
            f = [tuple(f0[s][i] + (f1[s][i] - f0[s][i]) * u for i in (0, 1)) for s in (0, 1)]
            still = all(abs(v) < 0.05 for q in pose.values() for v in q) and all(abs(v) < 0.05 for q in f for v in q)
            if not still:
                pose = _stand(rig, pose, *f)
                for _ in range(6):                # a knee pressed into the stones: raise the hips and solve again
                    d = max(rig.lowest(pose, th) for th, _s in vp.LEGS.values()) - FLOOR
                    if d <= 0.5: break
                    x, y, r = pose["pelvis"]
                    pose = _stand(rig, dict(pose, pelvis=(x, y - d, r)), *f)
        else:
            still = False
        for n in ("tail", "wing_left", "wing_right"): pose = _clear(rig, pose, n)
        if g0 is not None and g1 is not None and not still:
            lerp = [None if a is None or b is None else a + (b - a) * u for a, b in zip(g0, g1)]
            pose = vp.grip(rig, pose, tuple(lerp))
        out.append((t, pose, "l"))
    return out


def hurt(rig: vp.Rig, g: int) -> dict:
    """The blow lands: chest and skull snap back, the wings are thrown open, stone chips fly; he gives a step, strikes the spear's butt into the
    stones to stop himself, hunches on it and straightens up."""
    snap = {"pelvis": (20, 5, 4), "torso": (0, 0, 13), "scarf": (0, 0, -6), "head": (4, 0, 17), "wing_left": (0, 0, -26), "wing_right": (0, 0, 20),
            "arm_left_upper": (0, 0, -24), "arm_left_forearm": (0, 0, -18), "tail": (0, 0, 14), "loincloth": (0, 0, -14)}
    hold = _add(snap, {"pelvis": (4, 3, 0), "torso": (0, 0, 2), "head": (0, 0, -3), "wing_left": (0, 0, -4), "wing_right": (0, 0, 4)})
    lean = {"pelvis": (12, 15, -1), "torso": (0, 0, -9), "scarf": (0, 0, 5), "head": (0, 0, -9), "wing_left": (0, 0, 10), "wing_right": (0, 0, -9),
            "arm_left_upper": (0, 0, 10), "arm_left_forearm": (0, 0, 28), "tail": (0, 0, -8), "loincloth": (0, 0, 8)}
    step = {"pelvis": (4, 5, 0), "torso": (0, 0, -3), "head": (0, 0, 3), "wing_left": (0, 0, -4), "wing_right": (0, 0, 4), "arm_left_forearm": (0, 0, 8), "tail": (0, 0, 4)}
    keys = baked(rig, [(0.0, {}, "s", (O, O), REST), (0.06, snap, "o", (O, (12, -8)), (392, 606, 14, 0)), (0.14, hold, "s", (O, (18, 0)), (380, 622, 16, 4)),
                       (0.2, _add(hold, lean), "s", (O, (18, 0)), (366, 641, 13, 14)), (0.32, lean, "s", (O, (18, 0)), (366, 641, 10, 18)),
                       (0.44, step, "s", (O, (8, -6)), (374, 634, 4, 8)), (0.6, {}, "s", (O, O), REST)])
    return _clip(rig, keys, 0.6, False, {"spark": _pulse(0.02, 0.6)})


# stunned: down on the far knee, hanging by one hand from the upright spear
KNEEL = {"pelvis": (8, 42, -2), "torso": (0, 0, -13), "scarf": (0, 0, 5), "head": (0, 2, -14), "wing_left": (0, 0, 22), "wing_right": (0, 0, -14),
         "arm_left_upper": (0, 0, 12), "arm_left_forearm": (0, 0, 16), "tail": (0, 0, -10), "loincloth": (0, 0, 10)}
KNEEL_FEET = ((-10, 0), (22, 0))
KNEEL_GRIP = (346.0, 641.0, 13.0, 46.0)
ON = lambda dur: {"stars": [[0.0, 1.0, "l"], [dur, 1.0, "l"]], "ring": [[0.0, 1.0, "l"], [dur, 1.0, "l"]]}


def stagger(rig: vp.Rig, g: int) -> dict:
    """Break: flung back with the wings wide and the spear thrown up, he stabs its butt down to catch himself, the knee gives way and he slides
    down until he hangs from it."""
    reel = {"pelvis": (26, 4, 6), "torso": (0, 0, 17), "scarf": (0, 0, -8), "head": (4, 0, 23), "wing_left": (0, 0, -30), "wing_right": (0, 0, 24),
            "arm_left_upper": (0, 0, -36), "arm_left_forearm": (0, 0, -24), "tail": (0, 0, 16), "loincloth": (0, 0, -18)}
    lurch = {"pelvis": (12, 14, 0), "torso": (0, 0, -3), "head": (0, 0, 6), "wing_left": (0, 0, -8), "wing_right": (0, 0, 6), "arm_left_upper": (0, 0, -6), "loincloth": (0, 0, 6)}
    sink = _add(KNEEL, {"pelvis": (0, 4, 0), "torso": (0, 0, -4), "head": (0, 0, -7), "wing_left": (0, 0, 5), "wing_right": (0, 0, -4)})
    k = KNEEL_GRIP
    keys = baked(rig, [(0.0, {}, "s", (O, O), REST), (0.08, reel, "o", (O, (22, -10)), (404, 598, 26, 0)), (0.2, reel, "l", (O, (28, 0)), (396, 602, 28, 4)),
                       (0.38, lurch, "s", (O, (26, 0)), (k[0], k[1], 9, 26)), (0.62, sink, "i", KNEEL_FEET, (k[0], k[1], 15, k[3])),
                       (0.85, KNEEL, "s", KNEEL_FEET, k)])
    on = [[0.0, 0.0, "l"], [0.62, 0.0, "l"], [0.63, 1.0, "l"], [0.85, 1.0, "l"]]
    return _clip(rig, keys, 0.85, False, {"spark": _pulse(0.02, 0.85), "dust": _pulse(0.6, 0.85), "stars": on, "ring": on}, "stunned")


def stunned(rig: vp.Rig, g: int) -> dict:
    """Loop: he swings slowly on the spear, which gives with him; the skull lolls, the wings drag with a laboured breath."""
    import math
    dur, n, keys = 2.4, 24, []
    for i in range(n + 1):
        t = i / n
        w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append((t * dur, _add(KNEEL, {"pelvis": (3.0 * w(1, 0), 2.0 * w(2, 0), 0), "torso": (0, 0, 2.8 * w(1, 0.04)), "head": (0, 0, 6.0 * w(1, 0.14)),
                                           "wing_left": (0, 0, 4.0 * w(1, 0.12)), "wing_right": (0, 0, -3.0 * w(1, 0.12)), "arm_left_upper": (0, 0, 3.0 * w(1, 0.1)),
                                           "arm_left_forearm": (0, 0, 4.0 * w(1, 0.18)), "tail": (0, 0, -4.0 * w(1, 0.25)), "loincloth": (0, 0, 2.5 * w(1, 0.2))}),
                     "l", KNEEL_FEET, (KNEEL_GRIP[0], KNEEL_GRIP[1], KNEEL_GRIP[2] + 2.2 * w(1, 0.02), KNEEL_GRIP[3])))
    return _clip(rig, baked(rig, keys, 0.1), dur, True, ON(dur))


def hurt_stunned(rig: vp.Rig, g: int) -> dict:
    flinch = _add(KNEEL, {"pelvis": (9, -3, 2), "torso": (0, 0, 11), "head": (0, 0, 16), "wing_left": (0, 0, -22), "wing_right": (0, 0, 16),
                          "arm_left_upper": (0, 0, -14), "tail": (0, 0, 6)})
    k, k2 = KNEEL_GRIP, (KNEEL_GRIP[0], KNEEL_GRIP[1], KNEEL_GRIP[2] + 7, KNEEL_GRIP[3])
    keys = baked(rig, [(0.0, KNEEL, "s", KNEEL_FEET, k), (0.06, flinch, "o", KNEEL_FEET, k2), (0.14, flinch, "l", KNEEL_FEET, k2), (0.42, KNEEL, "s", KNEEL_FEET, k)])
    return _clip(rig, keys, 0.42, False, dict(ON(0.42), spark=_pulse(0.02, 0.42)), "stunned")


def recover(rig: vp.Rig, g: int) -> dict:
    """He hauls himself up the spear, throws the wings wide, shakes the skull and takes his stance."""
    pull = _add(KNEEL, {"pelvis": (-3, 3, 0), "torso": (0, 0, -4), "wing_left": (0, 0, 4)})
    up = {"pelvis": (-2, -3, 0), "torso": (0, 0, 6), "scarf": (0, 0, -4), "head": (-2, 0, 9), "wing_left": (0, 0, -28), "wing_right": (0, 0, 22),
          "arm_left_upper": (0, 0, -16), "arm_left_forearm": (0, 0, -14), "tail": (0, 0, -8)}
    shake = {"pelvis": (0, 7, 0), "torso": (0, 0, -4), "head": (0, 0, -9), "wing_left": (0, 0, 5), "wing_right": (0, 0, -4), "tail": (0, 0, 4)}
    k = KNEEL_GRIP
    keys = baked(rig, [(0.0, KNEEL, "s", KNEEL_FEET, k), (0.12, pull, "s", KNEEL_FEET, k), (0.36, up, "o", (O, (6, 0)), (356, 641, 10, 16)), (0.5, up, "l", (O, O), (360, 641, 10, 14)),
                       (0.7, shake, "s", (O, O), (378, 630, 2, 2)), (0.9, {}, "s", (O, O), REST)])
    off = [[0.0, 1.0, "l"], [0.12, 0.0, "l"], [0.9, 0.0, "l"]]
    return _clip(rig, keys, 0.9, False, {"stars": off, "ring": off}, "idle")


def defeated(rig: vp.Rig, g: int) -> dict:
    """The last blow: he reels, plants the spear and will not go down; the hand slides down the shaft as both knees give, he hangs there for a
    beat, then the hand opens: he pitches onto his face and the spear topples over after him. Cracks, and he falls apart into rubble."""
    reel = {"pelvis": (28, 2, 7), "torso": (0, 0, 18), "scarf": (0, 0, -9), "head": (4, 0, 27), "wing_left": (0, 0, -34), "wing_right": (0, 0, 28),
            "arm_left_upper": (0, 0, -38), "arm_left_forearm": (0, 0, -26), "tail": (0, 0, 16), "loincloth": (0, 0, -18)}
    cling = {"pelvis": (12, 12, 0), "torso": (0, 0, -5), "head": (0, 0, -4), "wing_left": (0, 0, 6), "wing_right": (0, 0, -6), "arm_left_upper": (0, 0, 6), "loincloth": (0, 0, 8)}
    knees = {"pelvis": (12, 50, -3), "torso": (0, 0, -12), "head": (0, 0, -12), "wing_left": (0, 0, 16), "wing_right": (0, 0, -8), "arm_left_upper": (0, 0, 12),
             "arm_left_forearm": (0, 0, 10), "tail": (0, 0, -14), "loincloth": (0, 0, 8)}
    down = {"pelvis": (-20, 76, -52), "torso": (0, 0, -34), "scarf": (0, 0, 4), "head": (0, 0, 44), "wing_left": (0, 0, 118), "wing_right": (0, 0, 176),
            "arm_right_upper": (0, 0, 138), "arm_right_forearm": (0, 0, -8), "arm_left_upper": (0, 0, 60), "arm_left_forearm": (0, 0, -30), "tail": (0, 0, 60), "loincloth": (0, 0, 40)}
    bounce = _add(down, {"pelvis": (0, -5, 0), "head": (0, 0, 6), "wing_left": (0, 0, -9), "wing_right": (0, 0, 6)})
    dur, kf, kd, bx, by = 2.8, ((14, 0), (30, 0)), ((78, 0), (104, 0)), 356.0, 641.0
    a = baked(rig, [(0.0, {}, "s", (O, O), REST), (0.09, reel, "o", (O, (24, -10)), (406, 596, 26, 0)), (0.22, reel, "l", (O, (30, 0)), (398, 600, 28, 6)),
                    (0.42, cling, "s", (O, (30, 0)), (bx, by, 12, 34)), (0.54, cling, "l", (O, (30, 0)), (bx, by, 12, 34)),
                    (0.76, knees, "i", kf, (bx, by, 15, 20)), (0.96, knees, "s", kf, (bx, by, 16, 12))])
    lying = -40.0        # turned until some of it touches: flat on the stones, the blade towards the hero
    while rig.lowest(vp.grip(rig, {}, (bx, by, lying - 0.5, None)), "spear") <= FLOOR: lying -= 0.5
    open_hand = dict(a[-1][1])
    b = baked(rig, [(0.96, dict(knees, arm_right_upper=open_hand["arm_right_upper"], arm_right_forearm=open_hand["arm_right_forearm"]), "s", kf, None), (1.2, down, "i", kd, None),
                    (1.27, bounce, "o", kd, None), (1.37, down, "s", kd, None), (dur, down, "l", kd, None)])
    out = []
    for t, pose, e in a + [k for k in b if k[0] > 0.97]:
        if t > 0.97:
            for n in ("arm_right_upper", "arm_right_forearm", "arm_left_forearm", "head"): pose = _clear(rig, pose, n)
            u = min(1.0, (t - 0.96) / 0.5)                       # the spear stands a blink longer, then goes over like a tree, and rings once
            v = max(0.0, min(1.0, (t - 1.46) / 0.2))
            ang = 16 + (lying - 16) * u ** 2.6 + 5 * 4 * v * (1 - v)
            pose = vp.grip(rig, dict(pose), (bx, by, ang, None))
        out.append((t, pose, e))
    fx = {"spark": _pulse(0.02, dur), "dust": _pulse(0.75, dur), "dust_fall": _pulse(1.2, dur), "rubble": _pulse(1.7, dur),
          "smoke": [[0.0, 0.0, "s"], [1.7, 0.0, "s"], [1.75, 1.0, "s"], [2.4, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.7, 0.0, "s"], [2.25, 1.0, "l"], [dur, 1.0, "l"]]}
    return _clip(rig, out, dur, False, fx)


EXTRA: list = []
V = "res://assets/sprites/vfx/enemy_spearman/"
META = {"fx_points": {"stones": ["ground", [-6.0, 4.0]], "stones_fall": ["ground", [-26.0, 4.0]]},   # "ground": a joint that never moves
        "loops": [{"param": "spark", "sheet": V + "stone_chips", "at": "chest", "loop": False},
                  {"param": "ring", "sheet": V + "stun_ring", "at": "head_top", "loop": True, "level": True},
                  {"param": "stars", "sheet": V + "stun_star", "at": "head_top", "loop": True, "level": True},
                  {"param": "dust", "sheet": V + "stone_dust", "at": "stones", "loop": False},
                  {"param": "dust_fall", "sheet": V + "stone_dust", "at": "stones_fall", "loop": False},
                  {"param": "rubble", "sheet": V + "stone_rubble", "at": "stones_fall", "loop": False}]}


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("SPEARMAN_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict, sizes: dict, grid: int) -> dict:
    import json
    import sys
    from pathlib import Path
    KIT.update(json.loads((Path(sys.argv[1]) / "gargoyle_skeleton.json").read_text())["animations"])
    rig, warn = vp.Rig(parts), []
    RIG.append(rig)
    anims = {"idle": idle(rig, grid), "hurt": hurt(rig, grid), "stagger": stagger(rig, grid), "stunned": stunned(rig, grid),
             "hurt_stunned": hurt_stunned(rig, grid), "recover": recover(rig, grid), "defeated": defeated(rig, grid)}
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
