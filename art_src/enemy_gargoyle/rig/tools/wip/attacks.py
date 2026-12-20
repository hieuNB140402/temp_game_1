"""The Gargoyle's two attacks (built in with GARGOYLE_EXTRA), from the kit's own attack_1 / attack_2 with their timing remapped for a
turn-based duel: the wind-up is drawn out, a short trembling hold at the peak (the tell, with a glint in the hit data), then the kit's
own fast strike, then its recovery.

  atk_gthrust_1   the kit's attack_1, a straight dagger thrust (one hit)
  atk_gcombo_1    the kit's attack_2 up to the recoil after its thrust (hit 1)
  atk_gcombo_2    the rest: the wind-up to the diagonal slash, the slash (hit 2), the recovery to rest

A remap is [(kit t0, kit t1, new t0, new t1)] pieces in order; a hold [new t, length] repeats the pose there with a small tremble.
"""

import gargoyle_anims as ga
import gargoyle_pose as vp


def _remap(name: str, grid: int, pieces: list, holds: list, cut: tuple = None) -> tuple:
    """Keys of kit clip `name` on the new time line (kit keys inside each piece plus its ends), the holds inserted. `cut` = (kit t0,
    kit t1) keeps only that part of the kit clip, shifted to start at new time of t0."""
    a = ga.KIT[name]
    kt = sorted({float(k[0]) for tr in a["bones"].values() for ch in tr.values() for k in ch} | {0.0, float(a["duration"])})
    keys = []

    def new_t(t: float) -> float:
        for k0, k1, n0, n1 in pieces:
            if k0 - 1e-6 <= t <= k1 + 1e-6:
                return n0 + (t - k0) / max(1e-6, k1 - k0) * (n1 - n0)
        return pieces[-1][3]

    lo, hi = cut if cut else (0.0, float(a["duration"]))
    ts = sorted({t for t in kt if lo - 1e-6 <= t <= hi + 1e-6} | {p[0] for p in pieces if lo <= p[0] <= hi} | {p[1] for p in pieces if lo <= p[1] <= hi} | {lo, hi})
    for t in ts:
        keys.append([new_t(t), ga._lift(ga.kit_pose(name, t, grid)), "s"])
    for at, length in holds:   # hold the pose that is at `at`: two keys, the second a hair off (a tremble)
        pose = next((k[1] for k in keys if abs(k[0] - at) < 1e-4), None)
        if pose is None: continue
        shift = length
        for k in keys:
            if k[0] > at + 1e-4: k[0] += shift
        tremble = ga._add(pose, {"torso": (0, 0, -1.2), "arm_right_upper": (0, 0, 1.5), "dagger": (0, 0, 2.0)})
        keys += [[at + length * 0.5, ga._lift(tremble), "s"], [at + length, pose, "s"]]
    keys.sort(key=lambda k: k[0])
    base = keys[0][0]
    return [(round(k[0] - base, 3), k[1], k[2]) for k in keys]


def _keep_up(keys: list) -> list:
    """Turn the dagger at the wrist by the least that keeps it above the floor (the kit's slash ends with the blade in the stones)."""
    r = ga.RIG[0]
    out = []
    for t, pose, e in keys:
        base = pose.get("dagger", (0.0, 0.0, 0.0))
        if r.lowest(pose, "dagger") > ga.FLOOR - 1.0:
            for k in range(1, 600):
                cand = [dict(pose, dagger=(base[0], base[1], base[2] + sgn * k * 0.1)) for sgn in (-1, 1)]
                ok = [c for c in cand if r.lowest(c, "dagger") <= ga.FLOOR - 1.0]
                if ok: pose = ok[0]; break
        out.append((t, pose, e))
    return out


def _clip(rig: vp.Rig, keys: list, hit: float, fx: dict = None) -> dict:
    keys = _keep_up(keys)
    dur = keys[-1][0]
    return {"duration": round(dur, 3), "loop": False, "hit": round(hit, 3), "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx or {}}


def _ramp(t: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, rising to 1 at b, 1 until c, falling to 0 at d (smoothstep edges)."""
    def sm(u: float) -> float:
        u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
    if t <= a or t >= d: return 0.0
    if t < b: return sm((t - a) / (b - a))
    if t <= c: return 1.0
    return 1.0 - sm((t - c) / (d - c))


def _reach_slash(keys: list) -> list:
    """The kit's slash is cut close to his own body: here he steps into it (pelvis forward, the leading foot sliding with it), the arm
    reaches out further on the cut, and the near wing (wing_right, the hero's side) swings forward only half as far, so the blade
    crosses the hero's chest at the game's reach while his body stays clear of the hero."""
    out = []
    for t, pose, e in keys:
        w = _ramp(t, 0.42, 0.6, 0.85, 1.15)
        cut = _ramp(t, 0.55, 0.66, 0.7, 0.85)
        pose = dict(pose)
        px, py, pr = pose.get("pelvis", (0.0, 0.0, 0.0)); pose["pelvis"] = (px - 18.0 * w, py, pr)
        ax, ay, ar = pose.get("arm_right_upper", (0.0, 0.0, 0.0)); pose["arm_right_upper"] = (ax, ay, ar - 28.0 * cut)
        wx, wy, wr = pose.get("wing_right", (0.0, 0.0, 0.0)); pose["wing_right"] = (wx, wy, wr * 0.5 + 34.0 * _ramp(t, 0.58, 0.7, 0.9, 1.1))
        out.append((t, ga._lift(pose), e))
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    g = 6
    # attack_1: wind-up 0..0.16 -> 0..0.55 (hold 0.12 at the peak), the thrust 0.16..0.23 -> 0.55..0.62, recovery 0.23..0.65 -> 0.62..1.3
    th = _remap("attack_1", g, [(0.0, 0.16, 0.0, 0.55), (0.16, 0.23, 0.55, 0.62), (0.23, 0.65, 0.62, 1.30)], [(0.55, 0.12)])
    thrust = _clip(rig, th, 0.73, {"eyes": [[0.0, 0.0, "s"], [0.5, 1.0, "s"], [0.9, 0.0, "s"]]})
    # attack_2 part 1: wind-up 0..0.14 -> 0..0.5 (hold 0.12), the thrust 0.14..0.21 -> 0.5..0.57, its recoil 0.21..0.32 -> 0.57..0.85
    c1 = _remap("attack_2", g, [(0.0, 0.14, 0.0, 0.5), (0.14, 0.21, 0.5, 0.57), (0.21, 0.32, 0.57, 0.85)], [(0.5, 0.12)], cut=(0.0, 0.32))
    # part 2: the wind-up to the slash 0.32..0.52 -> 0..0.5 (hold 0.12), the slash 0.52..0.62 -> 0.5..0.6, recovery 0.62..1.15 -> 0.6..1.4
    c2 = _remap("attack_2", g, [(0.32, 0.52, 0.0, 0.5), (0.52, 0.62, 0.5, 0.6), (0.62, 1.15, 0.6, 1.4)], [(0.5, 0.12)], cut=(0.32, 1.15))
    c2 = _reach_slash(c2)
    return {"atk_gthrust_1": thrust, "atk_gcombo_1": _clip(rig, c1, 0.69), "atk_gcombo_2": _clip(rig, c2, 0.667)}


META: dict = {}
