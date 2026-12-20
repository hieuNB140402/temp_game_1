"""The Kobold Mage's two attacks (built in with KOBOLD_EXTRA), from the kit's own attack_1hit / attack_3hit, retimed for a turn-based
duel: the charge drawn out with a short trembling hold at its peak (the tell), the cast, the recovery. He stays where he is
(enemies.json "approach": "none"); the fireballs are projectiles in the hit data (EnemyMoveDirector "to" / "travel"), each clip's
"hit" is the moment the first fireball reaches the hero (the FSM's impact).

  atk_kfire_1     the kit's attack_1hit: the staff raised, the fire gathered (charge aura), the thrust that throws one fireball (0.62 s),
                  it lands at 0.95 s
  atk_kvolley_1   the kit's attack_3hit: the staff raised to the sky, a big fireball launched straight up into a hovering orb (0.55 s,
                  the orb from 0.85 s), then three shots from the orb, each landing 0.45 s after the last (1.5, 1.95, 2.45 s)

A remap is [(kit t0, kit t1, new t0, new t1)] pieces in order; a hold [new t, length] repeats the pose there with a small tremble.
"""

import kobold_anims as ka
import kobold_pose as vp


def _remap(name: str, grid: int, pieces: list, holds: list) -> tuple:
    a = ka.KIT[name]
    kt = sorted({float(k["t"]) for keys in a["bones"].values() for k in keys} | {0.0, float(a["duration"])})

    def new_t(t: float) -> float:
        for k0, k1, n0, n1 in pieces:
            if k0 - 1e-6 <= t <= k1 + 1e-6:
                return n0 + (t - k0) / max(1e-6, k1 - k0) * (n1 - n0)
        return pieces[-1][3]

    ts = sorted(set(kt) | {p[0] for p in pieces} | {p[1] for p in pieces})
    ka.LAST_FOLD.clear()
    keys = [[new_t(t), ka._lift(ka.kit_pose(name, t, grid)), "s"] for t in ts]
    for at, length in holds:   # hold the pose that is at `at` (a tremble half way), everything after it later by `length`
        pose = next((k[1] for k in keys if abs(k[0] - at) < 1e-4), None)
        if pose is None: continue
        for k in keys:
            if k[0] > at + 1e-4: k[0] += length
        tremble = ka._add(pose, {"torso": (0, 0, -1.0), "arm_back": (0, 0, 1.5), "staff": (0, 0, 1.8)})
        keys += [[at + length * 0.5, ka._lift(tremble), "s"], [at + length, pose, "s"]]
    keys.sort(key=lambda k: k[0])
    return [(round(k[0], 3), k[1], k[2]) for k in keys]


def _flame_fx(dur: float, charge: list) -> dict:
    """The staff's flame (the plain loop) and its charged look (the kit's staff_flame_charge) inside `charge` [t0, t1]."""
    t0, t1 = charge
    return {"flame": [[0.0, 1.0, "l"], [t0 - 0.005, 1.0, "l"], [t0, 0.0, "l"], [t1 - 0.005, 0.0, "l"], [t1, 1.0, "l"], [dur, 1.0, "l"]],
            "charge": [[0.0, 0.0, "l"], [t0 - 0.005, 0.0, "l"], [t0, 1.0, "l"], [t1 - 0.005, 1.0, "l"], [t1, 0.0, "l"], [dur, 0.0, "l"]]}


def build(rig: vp.Rig, warn: list) -> dict:
    g = 6
    out = {}
    # the single fireball: the charge (kit 0 .. 0.32 s) -> 0 .. 0.42 s, held 0.12 s, the thrust (kit 0.39 s) at 0.62 s, the kit's 0.28 s
    # flight -> 0.33 s (lands at 0.95 s), the recovery to 1.4 s
    keys = _remap("attack_1hit", g, [(0.0, 0.32, 0.0, 0.42), (0.32, 0.39, 0.42, 0.5), (0.39, 0.67, 0.5, 0.83), (0.67, 1.05, 0.83, 1.28)],
                  [(0.42, 0.12)])
    dur = keys[-1][0]
    out["atk_kfire_1"] = {"duration": round(dur, 3), "loop": False, "hit": 0.95, "tracks": vp.tracks(keys, list(rig.parts)),
                          "fx": _flame_fx(dur, [0.12, 0.72])}
    # the volley: the sky launch kit 0.4 -> 0.55 s, the orb kit 0.68 -> 0.85 s, the three shots kit 0.96 / 1.24 / 1.52 -> 1.2 / 1.65 / 2.1 s
    keys = _remap("attack_3hit", g, [(0.0, 0.4, 0.0, 0.55), (0.4, 0.68, 0.55, 0.85), (0.68, 0.96, 0.85, 1.2), (0.96, 1.24, 1.2, 1.65),
                                     (1.24, 1.52, 1.65, 2.1), (1.52, 1.78, 2.1, 2.45), (1.78, 2.35, 2.45, 3.05)], [])
    dur = keys[-1][0]
    out["atk_kvolley_1"] = {"duration": round(dur, 3), "loop": False, "hit": 1.5, "tracks": vp.tracks(keys, list(rig.parts)),
                            "fx": _flame_fx(dur, [0.12, 2.2])}
    return out


V = "res://assets/sprites/vfx/enemy_kobold_mage/"
META = {"loops": [{"param": "charge", "sheet": V + "staff_flame_charge", "at": "staff_tip", "loop": True}],
        # the orb hangs above him and a little forward (the kit's sky point, lowered so it stays under the battle HUD)
        "fx_points": {"sky": ["robe_lower", [-90.0, -420.0]]}}
