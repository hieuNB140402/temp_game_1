"""The Gargoyle Spearman's two attacks (built in with SPEARMAN_EXTRA), from the kit's own attack_1_thrust / attack_2_combo with their timing
remapped for a turn-based duel like the Gargoyle's (approved): the wind-up drawn out, a short trembling hold at the peak (the tell, with a
glint in the hit data), then the kit's own fast strike, then its recovery.

  atk_sthrust_1   the kit's attack_1_thrust: the spear drawn back level, a long lunging thrust (one hit)
  atk_scombo_1    the kit's attack_2_combo up to the recoil after its thrust (hit 1)
  atk_scombo_2    the rest: the spear raised overhead, the diagonal downward cut (hit 2), the recovery to rest

A remap is [(kit t0, kit t1, new t0, new t1)] pieces in order; a hold [new t, length] repeats the pose there with a small tremble.
"""

import spearman_anims as sa
import spearman_pose as vp


def _remap(name: str, grid: int, pieces: list, holds: list, cut: tuple = None) -> list:
    a = sa.KIT[name]
    kt = sorted({float(k["t"]) for keys in a["bones"].values() for k in keys} | {0.0, float(a["duration"])})

    def new_t(t: float) -> float:
        for k0, k1, n0, n1 in pieces:
            if k0 - 1e-6 <= t <= k1 + 1e-6:
                return n0 + (t - k0) / max(1e-6, k1 - k0) * (n1 - n0)
        return pieces[-1][3]

    lo, hi = cut if cut else (0.0, float(a["duration"]))
    dense = {round(lo + i * 0.02, 4) for i in range(int((hi - lo) / 0.02) + 1)}   # so a part folded clear of the floor stays clear between keys
    ts = sorted({t for t in set(kt) | dense if lo - 1e-6 <= t <= hi + 1e-6} | {p[0] for p in pieces if lo <= p[0] <= hi}
                | {p[1] for p in pieces if lo <= p[1] <= hi} | {lo, hi})
    sa.LAST_FOLD.clear()
    keys = [[new_t(t), sa._lift(sa.kit_pose(name, t, grid)), "s"] for t in ts]
    for at, length in holds:   # hold the pose that is at `at`: two keys, the second a hair off (a tremble)
        pose = next((k[1] for k in keys if abs(k[0] - at) < 1e-4), None)
        if pose is None: continue
        for k in keys:
            if k[0] > at + 1e-4: k[0] += length
        tremble = sa._add(pose, {"torso": (0, 0, -1.2), "arm_right_upper": (0, 0, 1.5), "spear": (0, 0, 1.2)})
        keys += [[at + length * 0.5, sa._lift(tremble), "s"], [at + length, pose, "s"]]
    keys.sort(key=lambda k: k[0])
    base = keys[0][0]
    return [(round(k[0] - base, 3), k[1], k[2]) for k in keys]


def _clip(rig: vp.Rig, keys: list, hit: float, fx: dict = None) -> dict:
    return {"duration": round(keys[-1][0], 3), "loop": False, "hit": round(hit, 3), "tracks": vp.tracks(keys, list(rig.parts)), "fx": fx or {}}


def _ramp(t: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, rising to 1 at b, 1 until c, falling to 0 at d (smoothstep edges)."""
    def sm(u: float) -> float:
        u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
    if t <= a or t >= d: return 0.0
    if t < b: return sm((t - a) / (b - a))
    if t <= c: return 1.0
    return 1.0 - sm((t - c) / (d - c))


def _step_in(keys: list, lunge: float) -> list:
    """The kit's overhead cut lands just short of a spear's length: he steps into it (his trunk and both feet forward together, the
    root's three parts), so the blade comes down through the hero's chest from where he stands."""
    out = []
    sa.LAST_FOLD.clear()
    for t, pose, e in keys:
        w = _ramp(t, 0.3, 0.6, 0.95, 1.3)
        pose = dict(pose)
        for n in sa.ROOTS:
            x, y, r = pose.get(n, (0.0, 0.0, 0.0)); pose[n] = (x - lunge * w, y, r)
        out.append((t, sa._lift(pose), e))
    return out


def build(rig: vp.Rig, warn: list) -> dict:
    g = 6
    # attack_1: draw back 0..0.18 -> 0..0.55 (hold 0.12 at the peak), the thrust 0.18..0.27 -> 0.55..0.63, held out 0.27..0.42 ->
    # 0.63..0.85, recovery 0.42..0.8 -> 0.85..1.45
    th = _remap("attack_1_thrust", g, [(0.0, 0.18, 0.0, 0.55), (0.18, 0.27, 0.55, 0.63), (0.27, 0.42, 0.63, 0.85), (0.42, 0.8, 0.85, 1.45)],
                [(0.55, 0.12)])
    # attack_2 part 1: draw back 0..0.14 -> 0..0.5 (hold 0.12), the thrust 0.14..0.22 -> 0.5..0.58, its recoil 0.22..0.35 -> 0.58..0.85
    c1 = _remap("attack_2_combo", g, [(0.0, 0.14, 0.0, 0.5), (0.14, 0.22, 0.5, 0.58), (0.22, 0.35, 0.58, 0.85)], [(0.5, 0.12)],
                cut=(0.0, 0.35))
    # part 2: the spear raised overhead 0.35..0.54 -> 0..0.5 (hold 0.12), the cut 0.54..0.65 -> 0.5..0.61, recovery 0.65..1.28 -> 0.61..1.45
    c2 = _remap("attack_2_combo", g, [(0.35, 0.54, 0.0, 0.5), (0.54, 0.65, 0.5, 0.61), (0.65, 1.28, 0.61, 1.45)], [(0.5, 0.12)],
                cut=(0.35, 1.28))
    c2 = _step_in(c2, 4.0 * g)
    return {"atk_sthrust_1": _clip(rig, th, 0.75), "atk_scombo_1": _clip(rig, c1, 0.70), "atk_scombo_2": _clip(rig, c2, 0.69)}


META: dict = {}
