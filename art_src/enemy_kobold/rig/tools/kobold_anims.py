"""The Kobold Mage's clips for rig.json, made from the kit's own animations (data/kobold_mage_skeleton.json `animations`: per bone a list
of keys {"t", "x", "y" (art px offsets from rest), "rot" (deg, Godot's sign), "sx", "sy", "ease"}, a channel missing from a key keeps
its last value; the eye overlay and the staff flame are slot attachments keyed in time), stretched for a turn-based duel and given the
game's state names, as the Gargoyle Spearman's (art_src/enemy_spearman/rig/tools/spearman_anims.py, approved):

  idle          the kit's idle x1.5 (2.4 s): a breath, the tail, tabard and crest swaying, the flame flickering, a blink
  hurt          the kit's hit, a touch slower (0.5 s): the recoil, the wince, a spark at the chest, dust at the feet
  stagger       the kit's hit jolt then a sag into the kit's stun pose (0.7 s), "next" stunned
  stunned       the kit's stun x1.7 (2.04 s loop): the woozy sway, the spiral eye, the kit's stars over the head
  hurt_stunned  a flinch inside the stun pose (0.4 s), "next" stunned
  recover       from the stun pose back to rest (0.6 s), "next" idle
  defeated      the kit's die x1.6 (staggers back, the staff drops and its flame goes out in smoke, he falls flat on his back),
                then he burns away to ash (2.8 s)
Every pose is kept above the floor: the body (the root's parts: both feet and the robe on the hip) is raised by what sinks under it,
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


def hurt(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("hit", g, 1.05)
    return _clip(rig, keys, dur, False, {"spark": _pulse(0.02, dur), "dust": _pulse(0.03, dur)}, eyes=_kit_eyes("hit", 1.05))


def stagger(rig: vp.Rig, g: int) -> dict:
    jolt = _lift(kit_pose("hit", 0.12, g))
    stun0 = _lift(kit_pose("stun", 0.0, g))
    sag = _lift(_add(jolt, {"torso": (0, 6, 0), "head": (0, 0, 6)}))
    keys = [(0.0, {}, "s"), (0.1, jolt, "o"), (0.34, sag, "s")]
    for i in range(1, 6):   # the sag into the stun pose, lifted every 0.06 s (the staff's foot would dip between two far keys)
        keys.append((round(0.34 + 0.06 * i, 3), _lift(_mix(sag, stun0, i / 6.0)), "l"))
    return _clip(rig, keys, 0.7, False, {"spark": _pulse(0.02, 0.7), "stars": _hold(0.56, 0.7)}, "stunned",
                 [(0.0, 0.56, "eye_hurt"), (0.56, 0.7, "eye_stun")])


def stunned(rig: vp.Rig, g: int) -> dict:
    dur, keys = kit_clip("stun", g, 1.7, "s", 0.04)
    return _clip(rig, keys, dur, True, {"stars": _on(dur)}, eyes=[(0.0, dur, "eye_stun")])


def hurt_stunned(rig: vp.Rig, g: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, g))
    flinch = _lift(_add(s0, {"torso": (g * 2.0, 0, 8), "head": (0, 0, 12), "tail": (0, 0, -10)}))
    keys = [(0.0, s0, "s"), (0.06, flinch, "o"), (0.4, s0, "s")]
    return _clip(rig, keys, 0.4, False, {"spark": _pulse(0.02, 0.4), "stars": _on(0.4)}, "stunned",
                 [(0.0, 0.24, "eye_hurt"), (0.24, 0.4, "eye_stun")])


def recover(rig: vp.Rig, g: int) -> dict:
    s0 = _lift(kit_pose("stun", 0.0, g))
    keys = [(0.0, s0, "s"), (0.3, {"torso": (0, -g, 0), "head": (0, 0, -8), "staff": (0, 0, -6)}, "o"), (0.45, {"head": (0, 0, 5)}, "s"),
            (0.6, {}, "s")]
    off = [[0.0, 1.0, "l"], [0.1, 0.0, "l"], [0.6, 0.0, "l"]]
    return _clip(rig, keys, 0.6, False, {"stars": off}, "idle", [(0.0, 0.1, "eye_stun")])


def defeated(rig: vp.Rig, g: int) -> dict:
    k = 1.6
    _, keys = kit_clip("die", g, k, "l", 0.04)
    dur = 2.8
    keys = keys + [(dur, keys[-1][1], "l")]
    out_at = 0.46 * k
    fx = {"spark": _pulse(0.03, dur), "flame": [[0.0, 1.0, "l"], [out_at - 0.005, 1.0, "l"], [out_at, 0.0, "l"], [dur, 0.0, "l"]],
          "staff_smoke": _pulse(out_at, dur, 0.1),
          "dust": [[0.0, 0.0, "l"], [0.56 * k - 0.005, 0.0, "l"], [0.56 * k, 1.0, "l"], [0.56 * k + 0.08, 0.0, "l"], [dur, 0.0, "l"]],
          "smoke": [[0.0, 0.0, "s"], [1.8, 0.0, "s"], [1.85, 1.0, "s"], [2.6, 1.0, "l"], [dur, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [2.6, 1.0, "l"], [dur, 1.0, "l"]]}
    spans = _kit_eyes("die", k)
    spans = [(a, dur if n == "eye_dead" else b, n) for a, b, n in spans]
    return _clip(rig, keys, dur, False, fx, eyes=spans)


EXTRA: list = []
V = "res://assets/sprites/vfx/enemy_kobold_mage/"
META = {"loops": [{"param": "flame", "sheet": V + "staff_flame", "at": "staff_tip", "loop": True},
                  {"param": "spark", "sheet": V + "hit_spark", "at": "chest", "loop": False},
                  {"param": "stars", "sheet": V + "stun_star", "at": "head_top", "loop": True},
                  {"param": "dust", "sheet": V + "dust_puff", "at": "ground_mid", "loop": False},
                  {"param": "staff_smoke", "sheet": V + "staff_smoke", "at": "staff_tip", "loop": False}]}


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
             "hurt_stunned": hurt_stunned(rig, grid), "recover": recover(rig, grid), "defeated": defeated(rig, grid)}
    EXTRA.append(sys.modules[__name__])
    _extra(rig, warn, anims)
    for w in warn:
        print("WARN", w)
    return anims
