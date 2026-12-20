"""The Gargoyle's clips for rig.json, made from the kit's own animations (skeleton.json `animations`: per bone "pos" [[t, [x, y]]] in art
px and "rot" [[t, deg]], Godot's sign: + = clockwise, y down; the same thing CutoutRig keys hold). Each kit clip is stretched in time
(the kit plays at a demo's pace; a turn-based duel needs readable tells) and given the game's state names:

  idle          the kit's idle x2 (2.4 s): a heavy breath, wings and tail stirring
  hurt          the kit's hit, a touch slower (0.45 s), a spark at the chest (the kit's vfx_hit_spark)
  stagger       the kit's hit then a sag into the kit's stun pose (0.7 s), "next" stunned
  stunned       the kit's stun x2 (2.0 s loop): swaying, head lolling, the kit's stun stars circling the head
  hurt_stunned  a flinch inside the stun pose (0.4 s), "next" stunned
  recover       from the stun pose back to rest with a shake of the head (0.6 s), "next" idle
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


def hurt(rig: vp.Rig, grid: int) -> dict:
    dur, keys = kit_clip("hit", grid, 1.12)
    return _clip(rig, keys, dur, False, {"spark": _pulse(0.02, dur)})


def stagger(rig: vp.Rig, grid: int) -> dict:
    jolt = _lift(kit_pose("hit", 0.16, grid))     # thrown back, as a hit but held
    stun0 = _lift(kit_pose("stun", 0.0, grid))
    keys = [(0.0, {}, "s"), (0.1, jolt, "o"), (0.34, _lift(_add(jolt, {"pelvis": (0, 6, 0), "head": (0, 0, 6)})), "s"), (0.7, stun0, "s")]
    return _clip(rig, keys, 0.7, False, {"spark": _pulse(0.02, 0.7), "stars": [[0.0, 0.0, "l"], [0.55, 0.0, "l"], [0.56, 1.0, "l"], [0.7, 1.0, "l"]]}, "stunned")


def stunned(rig: vp.Rig, grid: int) -> dict:
    dur, keys = kit_clip("stun", grid, 2.0)
    return _clip(rig, keys, dur, True, {"stars": [[0.0, 1.0, "l"], [dur, 1.0, "l"]]})


def hurt_stunned(rig: vp.Rig, grid: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, grid))
    flinch = _lift(_add(s0, {"pelvis": (grid * 2.5, 0, 0), "torso": (0, 0, 9), "head": (0, 0, 12), "wing_left": (0, 0, -8), "wing_right": (0, 0, -8)}))
    keys = [(0.0, s0, "s"), (0.06, flinch, "o"), (0.4, s0, "s")]
    return _clip(rig, keys, 0.4, False, {"spark": _pulse(0.02, 0.4), "stars": [[0.0, 1.0, "l"], [0.4, 1.0, "l"]]}, "stunned")


def recover(rig: vp.Rig, grid: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, grid))
    keys = [(0.0, s0, "s"), (0.3, {"pelvis": (0, -grid, 0), "head": (0, 0, -8), "wing_left": (0, 0, -10), "wing_right": (0, 0, -10)}, "o"),
            (0.45, {"head": (0, 0, 6)}, "s"), (0.6, {}, "s")]
    return _clip(rig, keys, 0.6, False, {"stars": [[0.0, 1.0, "l"], [0.1, 0.0, "l"], [0.6, 0.0, "l"]]}, "idle")


def defeated(rig: vp.Rig, grid: int) -> dict:
    k = 1.6
    dur0, keys = kit_clip("die", grid, k)
    end = keys[-1][1]
    dur = 2.6
    keys = keys + [(dur, end, "l")]
    dust_t = 0.72 * k
    fx = {"spark": _pulse(0.02, dur), "dust": _pulse(dust_t, dur, 0.1),
          "smoke": [[0.0, 0.0, "s"], [1.6, 0.0, "s"], [1.65, 1.0, "s"], [2.4, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.65, 0.0, "s"], [2.4, 1.0, "l"], [dur, 1.0, "l"]]}
    return _clip(rig, keys, dur, False, fx)


EXTRA: list = []   # modules whose META joins rig.json (this one's sheets, and GARGOYLE_EXTRA's)
META = {"loops": [{"param": "spark", "sheet": "res://assets/sprites/vfx/enemy_gargoyle/hit_spark", "at": "chest", "loop": False},
                  {"param": "stars", "sheet": "res://assets/sprites/vfx/enemy_gargoyle/stun_star", "at": "head_top", "loop": True},
                  {"param": "dust", "sheet": "res://assets/sprites/vfx/enemy_gargoyle/die_dust", "at": "ground_mid", "loop": False}]}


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
             "hurt_stunned": hurt_stunned(rig, grid), "recover": recover(rig, grid), "defeated": defeated(rig, grid)}
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
