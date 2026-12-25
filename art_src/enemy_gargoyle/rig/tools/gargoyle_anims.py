"""The Gargoyle's clips for rig.json, made from the kit's own animations (skeleton.json `animations`: per bone "pos" [[t, [x, y]]] in art
px and "rot" [[t, deg]], Godot's sign: + = clockwise, y down; the same thing CutoutRig keys hold). Each kit clip is stretched in time
(the kit plays at a demo's pace; a turn-based duel needs readable tells) and given the game's state names:

  idle          the kit's idle x2 (2.4 s): a heavy breath, wings and tail stirring
  hurt          thrown back a step, wings flung open, then hunched over the wound (0.6 s); stone chips fly off the chest (fx/stone.py)
  stagger       the kit's hit then a sag into the kit's stun pose (0.7 s), "next" stunned
  stunned       the kit's stun x2 (2.0 s loop): swaying, head lolling, the kit's stun stars circling the head
  hurt_stunned  a flinch inside the stun pose (0.4 s), "next" stunned
  recover       from the stun pose back to rest with a shake of the head (0.6 s), "next" idle
  enter         the statue breaks and he stands there (1.2 s)
  defeated      the kit's die x1.6 (falls forward onto the stones, the dust puff), then he crumbles to stone dust (2.6 s)
FX params (EnemyRigFx): spark / stars / dust (the kit's sheets, EnemyRigLoops), smoke + fade (the death dissolve).
"""

import gargoyle_pose as vp

KIT: dict = {}   # name -> the kit's animation (build() reads skeleton.json)


def _sample(keys: list, t: float, dims: int) -> list:
    """Linear value of a kit track at time t (keys [[t, v]] with v a number or [x, y])."""
    if not keys:
        return [0.0] * dims
    vals = [(float(k[0]), [float(x) for x in (k[1] if isinstance(k[1], list) else [k[1]])]) for k in keys]
    if t <= vals[0][0]: return vals[0][1]
    for (t0, v0), (t1, v1) in zip(vals, vals[1:]):
        if t <= t1:
            u = 0.0 if t1 <= t0 else (t - t0) / (t1 - t0)
            return [a + (b - a) * u for a, b in zip(v0, v1)]
    return vals[-1][1]


def kit_pose(name: str, t: float, grid: int) -> dict:
    """The kit clip `name` at its own time t, as a pose {part: (dx, dy, rot)} in rig px."""
    out = {}
    for part, tr in KIT[name]["bones"].items():
        dx, dy = _sample(tr.get("pos", []), t, 2)
        rot = _sample(tr.get("rot", []), t, 1)[0]
        out[part] = (dx * grid, dy * grid, rot)
    return out


FLOOR = 646.0   # the soles' last row ends here (rig y): nothing goes lower
RIG: list = []   # the Rig, for _lift


def _lift(pose: dict) -> dict:
    """Raise the whole body (the pelvis, the root joint) by what any of its pixels would go under the floor (the kit's own fall sinks
    into the stones)."""
    if not RIG: return pose
    r = RIG[0]
    low = max(r.lowest(pose, n) for n in r.parts if n != "pelvis")
    if low <= FLOOR: return pose
    dx, dy, rot = pose.get("pelvis", (0.0, 0.0, 0.0))
    return dict(pose, pelvis=(dx, round(dy - (low - FLOOR), 2), rot))


def kit_clip(name: str, grid: int, stretch: float, ease: str = "s") -> tuple:
    """The kit clip's own key times (union over bones), stretched and kept above the floor: (duration, [(t, pose, ease)])."""
    a = KIT[name]
    times = sorted({float(k[0]) for tr in a["bones"].values() for ch in tr.values() for k in ch} | {0.0, float(a["duration"])})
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


def idle(rig: vp.Rig, grid: int) -> dict:
    dur, keys = kit_clip("idle", grid, 2.0)
    return _clip(rig, keys, dur, True)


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
    return pose


def baked(rig: vp.Rig, keys: list, step: float = 1 / 30) -> list:
    """keys: [(t, pose, ease in, (back foot offset, front foot offset) or None)] -> linear keys every `step`, the legs solved on each of them so
    the feet neither slide nor sink between keys (None: the pose brings its own legs; the feet fade between the two)."""
    legs = [n for pair in vp.LEGS.values() for n in pair]
    ts = sorted({k[0] for k in keys} | {round(i * step, 4) for i in range(int(keys[-1][0] / step) + 1)})
    out = []
    for t in ts:
        j = next((i for i in range(1, len(keys)) if t <= keys[i][0] + 1e-6), len(keys) - 1)
        (t0, p0, _, f0), (t1, p1, e, f1) = keys[j - 1], keys[j]
        u = _ease(max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))), e)
        pose = {}
        for n in set(p0) | set(p1):
            a, b = p0.get(n, (0, 0, 0)), p1.get(n, (0, 0, 0))
            pose[n] = tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
        if f0 is not None and f1 is not None:
            for n in legs: pose.pop(n, None)
            f = [tuple(f0[s][i] + (f1[s][i] - f0[s][i]) * u for i in (0, 1)) for s in (0, 1)]
            still = all(abs(v) < 0.05 for q in pose.values() for v in q) and all(abs(v) < 0.05 for q in f for v in q)
            if not still: pose = _stand(rig, pose, *f)
        else:
            pose = _lift(pose)
        for n in ("dagger", "tail"): pose = _clear(rig, pose, n)
        out.append((t, pose, "l"))
    return out


def hurt(rig: vp.Rig, grid: int) -> dict:
    """The blow lands: chest and skull snap back, the wings are thrown open, the dagger arm flies wide, stone chips fly off; the far foot
    catches him a step back, he hunches over the wound and comes back up."""
    snap = {"pelvis": (22, 5, 5), "torso": (0, 0, 15), "mantle": (0, 0, -8), "head": (4, 0, 18), "wing_left": (0, 0, -30), "wing_right": (0, 0, 20),
            "arm_right_upper": (0, 0, 24), "arm_right_forearm": (0, 0, -22), "dagger": (0, 0, -18), "arm_left_upper": (0, 0, -20), "arm_left_forearm": (0, 0, -16),
            "tail": (0, 0, 18), "loincloth": (0, 0, -14)}
    hold = _add(snap, {"pelvis": (4, 3, 0), "torso": (0, 0, 2), "head": (0, 0, -3), "wing_left": (0, 0, -5), "wing_right": (0, 0, 5)})
    hunch = {"pelvis": (12, 15, -2), "torso": (0, 0, -9), "mantle": (0, 0, 5), "head": (0, 0, -9), "wing_left": (0, 0, 9), "wing_right": (0, 0, -9),
             "arm_right_upper": (0, 0, -6), "arm_right_forearm": (0, 0, 6), "dagger": (0, 0, 8), "arm_left_upper": (0, 0, 12), "arm_left_forearm": (0, 0, 26),
             "tail": (0, 0, -12), "loincloth": (0, 0, 8)}
    step = {"pelvis": (4, 5, 0), "torso": (0, 0, -3), "head": (0, 0, 3), "wing_left": (0, 0, -4), "wing_right": (0, 0, 4), "arm_left_forearm": (0, 0, 8), "tail": (0, 0, 5)}
    o = (0, 0)
    keys = baked(rig, [(0.0, {}, "s", (o, o)), (0.06, snap, "o", (o, (12, -8))), (0.14, hold, "s", (o, (18, 0))), (0.31, hunch, "s", (o, (18, 0))),
                       (0.46, step, "s", (o, (8, -6))), (0.6, {}, "s", (o, o))])
    return _clip(rig, keys, 0.6, False, {"spark": _pulse(0.02, 0.6)})


O = (0, 0)
# stunned: down on the far knee, the chest hanging over the dagger he has driven into the stones to hold himself up
KNEEL = {"pelvis": (6, 40, -3), "torso": (0, 0, -16), "mantle": (0, 0, 5), "head": (0, 2, -14), "wing_left": (0, 0, 24), "wing_right": (0, 0, -16),
         "arm_right_upper": (0, 0, 8), "arm_right_forearm": (0, 0, 14), "dagger": (0, 0, -92), "arm_left_upper": (0, 0, 14), "arm_left_forearm": (0, 0, 18),
         "tail": (0, 0, 14), "loincloth": (0, 0, 12)}
KNEEL_FEET = ((-10, 0), (22, 0))


def stagger(rig: vp.Rig, grid: int) -> dict:
    """Break: flung back with the wings wide and the dagger arm up, a step to catch himself that gives way, then down on one knee, the
    dagger's point struck into the stones."""
    reel = {"pelvis": (26, 4, 7), "torso": (0, 0, 19), "mantle": (0, 0, -10), "head": (4, 0, 24), "wing_left": (0, 0, -34), "wing_right": (0, 0, 24),
            "arm_right_upper": (0, 0, 46), "arm_right_forearm": (0, 0, 10), "dagger": (0, 0, -30), "arm_left_upper": (0, 0, -34), "arm_left_forearm": (0, 0, -24),
            "tail": (0, 0, 22), "loincloth": (0, 0, -18)}
    lurch = {"pelvis": (14, 16, 0), "torso": (0, 0, -3), "head": (0, 0, 6), "wing_left": (0, 0, -8), "wing_right": (0, 0, 6), "arm_right_upper": (0, 0, 30),
             "arm_right_forearm": (0, 0, 10), "dagger": (0, 0, -60), "arm_left_upper": (0, 0, -4), "tail": (0, 0, 4), "loincloth": (0, 0, 6)}
    sink = _add(KNEEL, {"pelvis": (0, 4, 0), "torso": (0, 0, -4), "head": (0, 0, -7), "wing_left": (0, 0, 5), "wing_right": (0, 0, -4)})
    keys = baked(rig, [(0.0, {}, "s", (O, O)), (0.08, reel, "o", (O, (22, -10))), (0.2, reel, "l", (O, (28, 0))), (0.42, lurch, "s", (O, (26, 0))),
                       (0.62, sink, "i", KNEEL_FEET), (0.85, KNEEL, "s", KNEEL_FEET)])
    return _clip(rig, keys, 0.85, False, {"spark": _pulse(0.02, 0.85), "dust": _pulse(0.6, 0.85), "stars": [[0.0, 0.0, "l"], [0.62, 0.0, "l"], [0.63, 1.0, "l"], [0.85, 1.0, "l"]]}, "stunned")


def stunned(rig: vp.Rig, grid: int) -> dict:
    """Loop: his weight sways on the dagger, the skull lolls, the wings drag open and closed with a laboured breath."""
    import math
    dur, n, keys = 2.4, 24, []
    for i in range(n + 1):
        t = i / n
        w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append((t * dur, _add(KNEEL, {"pelvis": (2.5 * w(1, 0), 2.0 * w(2, 0), 0), "torso": (0, 0, 2.6 * w(1, 0.04)), "head": (0, 0, 6.0 * w(1, 0.14)),
                                           "wing_left": (0, 0, 4.0 * w(1, 0.12)), "wing_right": (0, 0, -3.0 * w(1, 0.12)), "arm_right_upper": (0, 0, -2.6 * w(1, 0.04)),
                                           "arm_left_upper": (0, 0, 3.0 * w(1, 0.1)), "arm_left_forearm": (0, 0, 4.0 * w(1, 0.18)), "tail": (0, 0, 5.0 * w(1, 0.25)),
                                           "loincloth": (0, 0, 2.5 * w(1, 0.2))}), "l", KNEEL_FEET))
    return _clip(rig, baked(rig, keys, 0.1), dur, True, {"stars": [[0.0, 1.0, "l"], [dur, 1.0, "l"]]})


def hurt_stunned(rig: vp.Rig, grid: int) -> dict:
    flinch = _add(KNEEL, {"pelvis": (8, -3, 2), "torso": (0, 0, 12), "head": (0, 0, 16), "wing_left": (0, 0, -22), "wing_right": (0, 0, 16),
                          "arm_right_upper": (0, 0, -9), "arm_left_upper": (0, 0, -14), "tail": (0, 0, 8)})
    keys = baked(rig, [(0.0, KNEEL, "s", KNEEL_FEET), (0.06, flinch, "o", KNEEL_FEET), (0.14, flinch, "l", KNEEL_FEET), (0.42, KNEEL, "s", KNEEL_FEET)])
    return _clip(rig, keys, 0.42, False, {"spark": _pulse(0.02, 0.42), "stars": [[0.0, 1.0, "l"], [0.42, 1.0, "l"]]}, "stunned")


def recover(rig: vp.Rig, grid: int) -> dict:
    """He pushes up off the dagger, throws the wings wide with a snarl, shakes the skull and settles."""
    push = _add(KNEEL, {"pelvis": (-2, 3, 0), "torso": (0, 0, -4), "wing_left": (0, 0, 4)})
    up = {"pelvis": (2, -3, 1), "torso": (0, 0, 7), "mantle": (0, 0, -4), "head": (-2, 0, 9), "wing_left": (0, 0, -30), "wing_right": (0, 0, 22),
          "arm_right_upper": (0, 0, 12), "dagger": (0, 0, 10), "arm_left_upper": (0, 0, -14), "arm_left_forearm": (0, 0, -14), "tail": (0, 0, -14)}
    shake = {"pelvis": (0, 7, 0), "torso": (0, 0, -4), "head": (0, 0, -9), "wing_left": (0, 0, 5), "wing_right": (0, 0, -4), "tail": (0, 0, 6)}
    keys = baked(rig, [(0.0, KNEEL, "s", KNEEL_FEET), (0.12, push, "s", KNEEL_FEET), (0.36, up, "o", (O, (6, 0))), (0.48, up, "l", (O, O)), (0.68, shake, "s", (O, O)), (0.9, {}, "s", (O, O))])
    return _clip(rig, keys, 0.9, False, {"stars": [[0.0, 1.0, "l"], [0.12, 0.0, "l"], [0.9, 0.0, "l"]]}, "idle")


def defeated(rig: vp.Rig, grid: int) -> dict:
    """The last blow: flung back, the dagger slips out of his hand and clatters down, one broken beat of the wings, both knees hit the stones,
    he pitches onto his chest with the wings folding over him; cracks, and he falls apart into rubble."""
    reel = {"pelvis": (28, 2, 8), "torso": (0, 0, 20), "mantle": (0, 0, -10), "head": (4, 0, 28), "wing_left": (0, 0, -38), "wing_right": (0, 0, 28),
            "arm_right_upper": (0, 0, 40), "arm_right_forearm": (0, 0, 6), "dagger": (0, 0, -10), "arm_left_upper": (0, 0, -36), "arm_left_forearm": (0, 0, -26),
            "tail": (0, 0, 22), "loincloth": (0, 0, -18)}
    beat = {"pelvis": (20, 14, 1), "torso": (0, 0, 4), "head": (0, 0, 10), "wing_left": (0, 0, 14), "wing_right": (0, 0, -12), "arm_right_upper": (0, 0, 4),
            "arm_right_forearm": (0, 0, -20), "arm_left_upper": (0, 0, -8), "tail": (0, 0, 4), "loincloth": (0, 0, 8)}
    knees = {"pelvis": (12, 50, -4), "torso": (0, 0, -8), "head": (0, 0, 4), "wing_left": (0, 0, -14), "wing_right": (0, 0, 10), "arm_right_upper": (0, 0, -12),
             "arm_right_forearm": (0, 0, -34), "arm_left_upper": (0, 0, 10), "arm_left_forearm": (0, 0, 10), "tail": (0, 0, -8), "loincloth": (0, 0, 6)}
    down = {"pelvis": (-6, 58, -44), "torso": (0, 0, -34), "mantle": (0, 0, 4), "head": (0, 0, 34), "wing_left": (0, 0, 88), "wing_right": (0, 0, 80),
            "arm_right_upper": (0, 0, 116), "arm_right_forearm": (0, 0, -26), "arm_left_upper": (0, 0, 72), "arm_left_forearm": (0, 0, -40), "tail": (0, 0, 40), "loincloth": (0, 0, 40)}
    bounce = _add(down, {"pelvis": (0, -5, 0), "head": (0, 0, 6), "wing_left": (0, 0, -9), "wing_right": (0, 0, 6)})
    dur = 2.7
    kf = ((14, 0), (30, 0))
    keys = baked(rig, [(0.0, {}, "s", (O, O)), (0.09, reel, "o", (O, (24, -10))), (0.24, reel, "l", (O, (30, 0))), (0.46, beat, "s", (O, (30, 0))),
                       (0.68, knees, "i", kf), (0.84, knees, "l", kf), (1.08, down, "i", kf), (1.15, bounce, "o", kf), (1.25, down, "s", kf), (dur, down, "l", kf)])
    keys = [(t, _clear(rig, _clear(rig, p, "arm_right_forearm"), "wing_right"), e) for t, p, e in keys]
    keys = _drop_dagger(rig, keys, 0.2)
    fx = {"spark": _pulse(0.02, dur), "dust": _pulse(0.67, dur), "dust_fall": _pulse(1.08, dur), "rubble": _pulse(1.6, dur),
          "smoke": [[0.0, 0.0, "s"], [1.6, 0.0, "s"], [1.65, 1.0, "s"], [2.3, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.6, 0.0, "s"], [2.15, 1.0, "l"], [dur, 1.0, "l"]]}
    return _clip(rig, keys, dur, False, fx)


def _drop_dagger(rig: vp.Rig, keys: list, t0: float) -> list:
    """From t0 on the dagger is out of his hand: it flies up a little, turns over once, bounces and lies on the stones in front of him
    (its place is worked out in the world, then put back into the hand's space, so the arm no longer carries it)."""
    import math
    start = next(k for k in keys if k[0] >= t0 - 1e-6)
    x0, y0, a0 = rig.world(start[1], "dagger")
    ts0, flight, x1, a1 = start[0], 0.5, 236.0, -52.0 - 360.0
    probe = {"dagger": (0, 0, a1)}
    rx, ry, _ = rig.world(probe, "dagger")
    y1 = ry + (FLOOR - rig.lowest(probe, "dagger"))     # where the hilt lies when the blade is flat on the floor
    out = []
    for t, pose, e in keys:
        if t < ts0 - 1e-6:
            out.append((t, pose, e)); continue
        u = min(1.0, (t - ts0) / flight)
        v = max(0.0, min(1.0, (t - ts0 - flight) / 0.22))
        x = x0 + (x1 - x0) * u - 12 * v
        y = y0 + (y1 - y0) * u * u - 70 * u * (1 - u) - 14 * 4 * v * (1 - v)
        a = a0 + (a1 - a0) * u + 10 * math.sin(math.pi * v)
        px, py, pa = rig.world(pose, "arm_right_forearm")
        c, s = math.cos(math.radians(-pa)), math.sin(math.radians(-pa))
        lx, ly = (x - px) * c - (y - py) * s, (x - px) * s + (y - py) * c
        bx, by = rig.rest_local("dagger")
        out.append((t, dict(pose, dagger=(lx - bx, ly - by, a - pa)), e))
    return out


# he comes in (UnitEntrance): the statue on its block, wings folded, the blade's point down, the skull bowed
STATUE = {"pelvis": (2, 14, 0), "torso": (0, 0, -9), "mantle": (0, 0, 3), "head": (0, 2, -13), "wing_left": (0, 0, 38), "wing_right": (0, 0, -32), "arm_right_upper": (0, 0, -10),
          "arm_right_forearm": (0, 0, -20), "dagger": (0, 0, -60), "arm_left_upper": (0, 0, 22), "arm_left_forearm": (0, 0, 36), "tail": (0, 0, 14), "loincloth": (0, 0, 4)}
WAKES = 0.52     # the shell breaks (fx/waking.py draws the statue until then; he is not seen before)


def enter(rig: vp.Rig, grid: int) -> dict:
    """Out of his own statue: in its pose until the shell bursts, then wings, chest and skull are thrown open at once, the blade swept wide; he sinks
    into his weight and stands."""
    burst = {"pelvis": (6, -4, 3), "torso": (0, 0, 14), "mantle": (0, 0, -7), "head": (3, 0, 20), "wing_left": (0, 0, -36), "wing_right": (0, 0, 28), "arm_right_upper": (0, 0, 26),
             "arm_right_forearm": (0, 0, -8), "dagger": (0, 0, -6), "arm_left_upper": (0, 0, -26), "arm_left_forearm": (0, 0, -22), "tail": (0, 0, -16), "loincloth": (0, 0, -12)}
    hang = _add(burst, {"pelvis": (2, 2, 0), "torso": (0, 0, 2), "head": (0, 0, 4), "wing_left": (0, 0, -4), "wing_right": (0, 0, 4), "arm_right_upper": (0, 0, 4)})
    sink = {"pelvis": (-2, 12, -1), "torso": (0, 0, -7), "mantle": (0, 0, 3), "head": (0, 0, -7), "wing_left": (0, 0, 9), "wing_right": (0, 0, -8), "arm_right_upper": (0, 0, -5),
            "arm_right_forearm": (0, 0, 5), "arm_left_upper": (0, 0, 7), "arm_left_forearm": (0, 0, 9), "tail": (0, 0, 7), "loincloth": (0, 0, 5)}
    keys = baked(rig, [(0.0, STATUE, "s", (O, O)), (WAKES, STATUE, "l", (O, O)), (WAKES + 0.09, burst, "o", (O, O)), (WAKES + 0.24, hang, "s", (O, O)), (WAKES + 0.45, sink, "s", (O, O)),
                       (WAKES + 0.7, {}, "s", (O, O))], 1 / 60)
    return _clip(rig, keys, WAKES + 0.7, False, {}, "idle")


EXTRA: list = []   # modules whose META joins rig.json (this one's sheets, and GARGOYLE_EXTRA's)
V = "res://assets/sprites/vfx/enemy_gargoyle/"
META = {"fx_points": {"stones": ["ground", [-6.0, 4.0]], "stones_fall": ["ground", [-26.0, 4.0]]},   # "ground": a joint that never moves
        "loops": [{"param": "spark", "sheet": V + "stone_chips", "at": "chest", "loop": False},
                  {"param": "stars", "sheet": V + "stun_star", "at": "head_top", "loop": True},
                  {"param": "dust", "sheet": V + "stone_dust", "at": "stones", "loop": False},
                  {"param": "dust_fall", "sheet": V + "stone_dust", "at": "stones_fall", "loop": False},
                  {"param": "rubble", "sheet": V + "stone_rubble", "at": "stones_fall", "loop": False}],
        "enter": {"hidden": WAKES, "still": [V + "statue", 0, 0], "shakes": [[0.12, 3.0, 0.08], [0.32, 4.0, 0.1], [WAKES, 9.0, 0.2]]}}


def _extra(rig: vp.Rig, warn: list, anims: dict) -> None:
    import importlib.util
    import os
    from pathlib import Path
    for path in filter(None, os.environ.get("GARGOYLE_EXTRA", "").split(os.pathsep)):
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        anims.update(mod.build(rig, warn))
        EXTRA.append(mod)


def build(parts: dict, sizes: dict, grid: int) -> dict:
    import json
    import sys
    from pathlib import Path
    src = Path(sys.argv[1])
    KIT.update(json.loads((src / "skeleton.json").read_text())["animations"])
    rig, warn = vp.Rig(parts), []
    RIG.append(rig)
    anims = {"idle": idle(rig, grid), "hurt": hurt(rig, grid), "stagger": stagger(rig, grid), "stunned": stunned(rig, grid),
             "hurt_stunned": hurt_stunned(rig, grid), "recover": recover(rig, grid), "defeated": defeated(rig, grid), "enter": enter(rig, grid)}
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
