"""The Gargoyle Spearman's clips for rig.json, made from the kit's own animations (gargoyle_skeleton.json `animations`: per bone a list of
keys {"t", "pos": [x, y] art px, "rot": deg}, Godot's sign, the same thing CutoutRig keys hold), stretched in time for a turn-based duel
and given the game's state names, as the Gargoyle's (art_src/enemy_gargoyle/rig/tools/gargoyle_anims.py, approved):

  idle          the kit's idle x1.5 (2.4 s): a breath, wings and tail stirring, the spear swaying
  hurt          the kit's hit, a touch slower (0.5 s), a spark at the chest
  stagger       the kit's hit then a sag into the kit's stun pose (0.7 s), "next" stunned
  stunned       the kit's stun x1.7 (2.04 s loop): swaying, the spear drooping, the kit's stun ring and stars over the head
  hurt_stunned  a flinch inside the stun pose (0.4 s), "next" stunned
  recover       from the stun pose back to rest (0.6 s), "next" idle
  defeated      the kit's die x1.6 (the spear slips from his hand onto the stones, he falls), then he crumbles to stone dust (2.8 s)
The kit's bones are mapped to the rig's parts (the pelvis bone carries the torso). Every pose is kept above the floor: the body (the
root's parts: torso and both legs) is raised by what sinks under it, the dropped spear on its own.
FX params: spark / stars / ring / dust (the kit's sheets, EnemyRigLoops), smoke + fade (the death dissolve).
"""

import spearman_pose as vp

KIT: dict = {}       # name -> the kit's animation (build() reads gargoyle_skeleton.json)
PART_OF: dict = {}   # kit bone -> rig part (build_spearman.py fills it)
FLOOR = 646.0        # the soles' last row ends here (rig y): nothing goes lower
ROOTS = ("torso", "leg_right", "leg_left")   # the parts on the root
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
    low = max(r.lowest(pose, n) for n in r.parts if n != "spear" and n not in WINGS)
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


def hurt(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("hit", g, 1.05)
    return _clip(rig, keys, dur, False, {"spark": _pulse(0.02, dur)})


def stagger(rig: vp.Rig, g: int) -> dict:
    jolt = _lift(kit_pose("hit", 0.12, g))
    stun0 = _lift(kit_pose("stun", 0.0, g))
    keys = [(0.0, {}, "s"), (0.1, jolt, "o"), (0.34, _lift(_add(jolt, {"torso": (0, 6, 0), "head": (0, 0, 6)})), "s"), (0.7, stun0, "s")]
    return _clip(rig, keys, 0.7, False, {"spark": _pulse(0.02, 0.7), "stars": _hold(0.56, 0.7), "ring": _hold(0.56, 0.7)}, "stunned")


def stunned(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("stun", g, 1.7)
    return _clip(rig, keys, dur, True, {"stars": [[0.0, 1.0, "l"], [dur, 1.0, "l"]], "ring": [[0.0, 1.0, "l"], [dur, 1.0, "l"]]})


def hurt_stunned(rig: vp.Rig, g: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, g))
    flinch = _lift(_add(s0, {"torso": (g * 2.5, 0, 9), "head": (0, 0, 12), "wing_left": (0, 0, -8), "wing_right": (0, 0, -8)}))
    keys = [(0.0, s0, "s"), (0.06, flinch, "o"), (0.4, s0, "s")]
    on = [[0.0, 1.0, "l"], [0.4, 1.0, "l"]]
    return _clip(rig, keys, 0.4, False, {"spark": _pulse(0.02, 0.4), "stars": on, "ring": on}, "stunned")


def recover(rig: vp.Rig, g: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, g))
    keys = [(0.0, s0, "s"), (0.3, {"torso": (0, -g, 0), "head": (0, 0, -8), "wing_left": (0, 0, -10), "wing_right": (0, 0, -10)}, "o"),
            (0.45, {"head": (0, 0, 6)}, "s"), (0.6, {}, "s")]
    off = [[0.0, 1.0, "l"], [0.1, 0.0, "l"], [0.6, 0.0, "l"]]
    return _clip(rig, keys, 0.6, False, {"stars": off, "ring": off}, "idle")


def defeated(rig: vp.Rig, g: int) -> dict:
    k = 1.6
    _, keys = kit_clip("die", g, k, "l", 0.04)
    dur = 2.8
    keys = keys + [(dur, keys[-1][1], "l")]
    fx = {"spark": _pulse(0.03, dur), "dust": [[0.0, 0.0, "l"], [0.58 * k - 0.005, 0.0, "l"], [0.58 * k, 1.0, "l"], [0.58 * k + 0.08, 0.0, "l"],
                                              [0.76 * k - 0.005, 0.0, "l"], [0.76 * k, 1.0, "l"], [0.76 * k + 0.08, 0.0, "l"], [dur, 0.0, "l"]],
          "smoke": [[0.0, 0.0, "s"], [1.8, 0.0, "s"], [1.85, 1.0, "s"], [2.6, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [2.6, 1.0, "l"], [dur, 1.0, "l"]]}
    return _clip(rig, keys, dur, False, fx)


EXTRA: list = []
META = {"loops": [{"param": "spark", "sheet": "res://assets/sprites/vfx/enemy_spearman/hit_spark", "at": "chest", "loop": False},
                  {"param": "ring", "sheet": "res://assets/sprites/vfx/enemy_spearman/stun_ring", "at": "head_top", "loop": True},
                  {"param": "stars", "sheet": "res://assets/sprites/vfx/enemy_spearman/stun_star", "at": "head_top", "loop": True},
                  {"param": "dust", "sheet": "res://assets/sprites/vfx/enemy_spearman/dust", "at": "ground_mid", "loop": False}]}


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
