"""The Gargoyle's two attacks (built in with GARGOYLE_EXTRA), key poses on the impact's clock (t = 0 is the blow), the feet planted on the ground
he leaves while the game carries him in ("march" in data/enemies.json, the same table as MARCH here).

  atk_gthrust_1   Blade Thrust: a low lope in, a coil, run through, a spring back (one hit)
  atk_gcombo_1    Twin Cut, hit 1: the same lope, the dagger ripped up from the hip
  atk_gcombo_2    Twin Cut, hit 2: from the high blade, leaning back under spread wings, a step and the chop down; the spring back
"""

import math

import gargoyle_anims as ga
import gargoyle_pose as vp


DISPLAY = 0.8271
WAY = (820.8 - 259.2 - 250.0) / DISPLAY     # rig px from his place to his reach of the hero
MARCH = [[-0.72, 0.0], [-0.64, 0.12], [-0.3, 0.93], [-0.22, 1.0]]   # the same table as the hits' "march" in data/enemies.json


def _way(t: float) -> float:
    """How far (rig px) the body has been carried at t s from the impact."""
    for (a, u), (b, v) in zip(MARCH, MARCH[1:]):
        if t <= b: return WAY * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
    return WAY


def _at(keys: list, t: float) -> dict:
    """The pose of [(t, pose, ease in)] at t."""
    j = next((i for i in range(1, len(keys)) if t <= keys[i][0] + 1e-6), len(keys) - 1)
    (t0, p0, _), (t1, p1, e) = keys[j - 1], keys[j]
    u = ga._ease(max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))), e)
    return {n: tuple(p0.get(n, (0, 0, 0))[i] + (p1.get(n, (0, 0, 0))[i] - p0.get(n, (0, 0, 0))[i]) * u for i in range(3)) for n in set(p0) | set(p1)}


def _foot(steps: list, t: float, way) -> tuple:
    """steps: [(from, to, x, y)]: the foot stands at x (px from its rest place, on the ground he left; negative = towards the hero) from `from`
    to `to`; between two stands it swings in an arc. Returns its offset in the rig (the body has moved on by way(t))."""
    for i, (a, b, x, y) in enumerate(steps):
        if t <= b or i == len(steps) - 1:
            if t >= a or i == 0: return x + way(t), y
            _, b0, x0, y0 = steps[i - 1]
            u = (t - b0) / (a - b0)
            su = u * u * (3 - 2 * u)
            return x0 + (x - x0) * su + way(t), y0 + (y - y0) * su - 40.0 * math.sin(math.pi * u)
    return 0.0, 0.0


def _run_clip(rig: vp.Rig, keys: list, near: list, far: list, hit: float, fx: dict = None, way=_way) -> dict:
    """keys on the impact's clock (t = 0 is the blow) -> a clip that starts at keys[0], legs solved every 1/60 s."""
    t0, t1 = keys[0][0], keys[-1][0]
    out, n = [], int(round((t1 - t0) * 60))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        pose = _at(keys, t)
        if any(abs(v) > 0.05 for q in pose.values() for v in q): pose = ga._stand(rig, pose, _foot(near, t, way), _foot(far, t, way))
        for part in ("dagger", "tail"): pose = ga._clear(rig, pose, part)
        out.append((t - t0, pose, "l"))
    return {"duration": round(t1 - t0, 3), "loop": False, "hit": round(-t0, 3), "tracks": vp.tracks(out, list(rig.parts)), "fx": fx or {}}


# low and long: chest down, skull up at the hero, the wings folded back along him, the dagger carried low
LOPE = {"torso": (0, 0, -26), "mantle": (0, 0, 5), "head": (0, 0, 22), "wing_left": (0, 0, 62), "wing_right": (0, 0, 52), "loincloth": (0, 0, 22),
        "arm_right_upper": (0, 0, -24), "arm_right_forearm": (0, 0, 12), "dagger": (0, 0, -20), "arm_left_upper": (0, 0, 20), "arm_left_forearm": (0, 0, 14)}
# coiled behind the point: blade level with the hero's chest, the free claw forward
COIL = {"pelvis": (22, 24, 4), "torso": (0, 0, 13), "mantle": (0, 0, -5), "head": (-3, 0, -6), "wing_left": (0, 0, -18), "wing_right": (0, 0, 12), "loincloth": (0, 0, -8),
        "arm_right_upper": (0, 0, -98), "arm_right_forearm": (0, 0, 94), "dagger": (0, 0, -70), "arm_left_upper": (0, 0, -16), "arm_left_forearm": (0, 0, 26), "tail": (0, 0, -12)}
# run through: the whole body behind a straight arm
LUNGE = {"pelvis": (-26, 24, -6), "torso": (0, 0, -20), "mantle": (0, 0, 6), "head": (-4, 0, 14), "wing_left": (0, 0, -30), "wing_right": (0, 0, 44), "loincloth": (0, 0, 20),
         "arm_right_upper": (0, 0, 100), "arm_right_forearm": (0, 0, -28), "dagger": (0, 0, -90), "arm_left_upper": (0, 0, -52), "arm_left_forearm": (0, 0, -20), "tail": (0, 0, 16)}


def _lope(dy: float, tail: float, **over) -> dict:
    return dict(LOPE, pelvis=(-8, dy, -4), tail=(0, 0, tail), **over)


def blade_thrust(rig: vp.Rig) -> dict:
    """He sinks into a crouch, lopes in on two long bounds, brakes into a coil (the tell: the blade level, a glint), runs the hero through with
    his whole weight, twists the blade out and springs back."""
    crouch = {"pelvis": (14, 30, 0), "torso": (0, 0, -14), "head": (0, 0, 10), "mantle": (0, 0, 4), "wing_left": (0, 0, 16), "wing_right": (0, 0, 12), "loincloth": (0, 0, 8),
              "arm_right_upper": (0, 0, -30), "arm_right_forearm": (0, 0, 4), "dagger": (0, 0, -10), "arm_left_upper": (0, 0, 14), "arm_left_forearm": (0, 0, 20), "tail": (0, 0, -16)}
    sink = ga._add(COIL, {"pelvis": (6, 3, 1), "torso": (0, 0, 3), "arm_right_upper": (0, 0, -5), "dagger": (0, 0, 2)})
    drive = ga._add(LUNGE, {"pelvis": (-5, 2, 0), "torso": (0, 0, -2)})
    pull = {"pelvis": (4, 18, 2), "torso": (0, 0, 2), "head": (0, 0, 2), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "arm_right_upper": (0, 0, 6),
            "arm_right_forearm": (0, 0, 10), "dagger": (0, 0, -40), "arm_left_upper": (0, 0, -6), "tail": (0, 0, -8)}
    hop = {"pelvis": (6, -20, 4), "torso": (0, 0, -6), "head": (0, 0, 4), "wing_left": (0, 0, -30), "wing_right": (0, 0, 24), "arm_right_upper": (0, 0, 10),
           "dagger": (0, 0, -14), "arm_left_upper": (0, 0, -10), "tail": (0, 0, 14), "loincloth": (0, 0, -14)}
    land = {"pelvis": (4, 20, 0), "torso": (0, 0, -7), "head": (0, 0, 4), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "arm_right_upper": (0, 0, -6), "tail": (0, 0, -8), "loincloth": (0, 0, 8)}
    keys = [(-1.08, {}, "s"), (-0.84, crouch, "s"), (-0.74, ga._add(crouch, {"pelvis": (4, 4, 0)}), "s"),
            (-0.62, _lope(-6, 12), "o"), (-0.52, _lope(20, -10), "s"), (-0.42, _lope(-8, 14), "s"), (-0.32, _lope(24, -6), "s"),
            (-0.2, COIL, "o"), (-0.07, sink, "s"), (0.0, LUNGE, "i"), (0.13, drive, "o"), (0.26, pull, "s"), (0.38, hop, "s"), (0.54, land, "i"), (0.8, {}, "s")]
    e = -WAY
    # near = the hero-side leg (leg_right_*), far = the other
    near = [(-2, -0.7, 0, 0), (-0.55, -0.46, -190, 0), (-0.27, -0.06, e - 6, 0), (0.0, 0.24, e - 52, 0), (0.33, 0.4, e + 8, -34), (0.52, 2, e, 0)]
    far = [(-2, -0.62, 0, 0), (-0.42, -0.32, e + 70, 0), (-0.21, 0.27, e + 30, 0), (0.35, 0.4, e + 10, -28), (0.54, 2, e, 0)]
    return _run_clip(rig, keys, near, far, 1.08, {"eyes": [[0.0, 0.0, "s"], [0.8, 0.0, "s"], [0.95, 1.0, "s"], [1.3, 0.0, "s"]]})


# the dagger ripped up and held high: where the first cut ends and the second begins
HIGH = {"pelvis": (-14, 10, -1), "torso": (0, 0, 7), "mantle": (0, 0, -4), "head": (-2, 0, 0), "wing_left": (0, 0, -24), "wing_right": (0, 0, 22), "loincloth": (0, 0, -12),
        "arm_right_upper": (0, 0, 100), "arm_right_forearm": (0, 0, -14), "dagger": (0, 0, -52), "arm_left_upper": (0, 0, -24), "arm_left_forearm": (0, 0, 6), "tail": (0, 0, 12)}
E = -WAY


def twin_rise(rig: vp.Rig) -> dict:
    """Hit 1: the same lope, the dagger low; he brakes with the arm wound back at the hip and rips it up through the hero."""
    crouch = {"pelvis": (14, 30, 0), "torso": (0, 0, -14), "head": (0, 0, 10), "mantle": (0, 0, 4), "wing_left": (0, 0, 16), "wing_right": (0, 0, 12), "loincloth": (0, 0, 8),
              "arm_right_upper": (0, 0, -30), "arm_right_forearm": (0, 0, 4), "dagger": (0, 0, -10), "arm_left_upper": (0, 0, 14), "arm_left_forearm": (0, 0, 20), "tail": (0, 0, -16)}
    wind = dict(COIL, pelvis=(20, 26, 3), torso=(0, 0, 9), arm_right_upper=(0, 0, -104), arm_right_forearm=(0, 0, 58), dagger=(0, 0, -58))
    cut = dict(LUNGE, pelvis=(-20, 16, -4), torso=(0, 0, -10), arm_right_upper=(0, 0, 70), arm_right_forearm=(0, 0, -10), dagger=(0, 0, -92), wing_left=(0, 0, 4), wing_right=(0, 0, 20))
    keys = [(-1.03, {}, "s"), (-0.82, crouch, "s"), (-0.74, ga._add(crouch, {"pelvis": (4, 4, 0)}), "s"),
            (-0.62, _lope(-6, 12), "o"), (-0.52, _lope(20, -10), "s"), (-0.42, _lope(-8, 14), "s"), (-0.32, _lope(24, -6), "s"),
            (-0.2, wind, "o"), (-0.075, ga._add(wind, {"pelvis": (5, 3, 0), "torso": (0, 0, 3), "arm_right_upper": (0, 0, -5)}), "s"), (0.0, cut, "i"),
            (0.075, HIGH, "o"), (0.21, ga._add(HIGH, {"pelvis": (2, 2, 0), "arm_right_upper": (0, 0, 4)}), "s")]
    near = [(-2, -0.7, 0, 0), (-0.55, -0.46, -190, 0), (-0.27, -0.06, E - 6, 0), (0.0, 2, E - 40, 0)]
    far = [(-2, -0.62, 0, 0), (-0.42, -0.32, E + 70, 0), (-0.21, 2, E + 30, 0)]
    return _run_clip(rig, keys, near, far, 1.03)


def twin_chop(rig: vp.Rig) -> dict:
    """Hit 2: from the high blade he leans back under spread wings (the tell), then steps in and brings it down through the hero to the stones."""
    first = ga._add(HIGH, {"pelvis": (2, 2, 0), "arm_right_upper": (0, 0, 4)})
    rear = {"pelvis": (22, 6, 5), "torso": (0, 0, 14), "mantle": (0, 0, -7), "head": (-4, 0, -8), "wing_left": (0, 0, -44), "wing_right": (0, 0, 30), "loincloth": (0, 0, -16),
            "arm_right_upper": (0, 0, 112), "arm_right_forearm": (0, 0, 0), "dagger": (0, 0, -76), "arm_left_upper": (0, 0, -34), "arm_left_forearm": (0, 0, 30), "tail": (0, 0, -16)}
    top = ga._add(rear, {"pelvis": (5, -3, 1), "torso": (0, 0, 3), "arm_right_upper": (0, 0, 5), "dagger": (0, 0, 6)})
    cut = {"pelvis": (-24, 18, -5), "torso": (0, 0, -14), "mantle": (0, 0, 6), "head": (-4, 0, 10), "wing_left": (0, 0, -6), "wing_right": (0, 0, 30), "loincloth": (0, 0, 14),
           "arm_right_upper": (0, 0, 78), "arm_right_forearm": (0, 0, -14), "dagger": (0, 0, -92), "arm_left_upper": (0, 0, -30), "arm_left_forearm": (0, 0, -6), "tail": (0, 0, 10)}
    low = {"pelvis": (-32, 34, -7), "torso": (0, 0, -26), "mantle": (0, 0, 8), "head": (-4, 0, 20), "wing_left": (0, 0, 26), "wing_right": (0, 0, 46), "loincloth": (0, 0, 22),
           "arm_right_upper": (0, 0, 34), "arm_right_forearm": (0, 0, -8), "dagger": (0, 0, -88), "arm_left_upper": (0, 0, -40), "arm_left_forearm": (0, 0, -14), "tail": (0, 0, 20)}
    pull = {"pelvis": (0, 24, 0), "torso": (0, 0, -8), "head": (0, 0, 6), "wing_left": (0, 0, 14), "wing_right": (0, 0, 4), "arm_right_upper": (0, 0, 4), "dagger": (0, 0, -44), "tail": (0, 0, -8)}
    hop = {"pelvis": (6, -20, 4), "torso": (0, 0, -6), "head": (0, 0, 4), "wing_left": (0, 0, -30), "wing_right": (0, 0, 24), "arm_right_upper": (0, 0, 10),
           "dagger": (0, 0, -14), "arm_left_upper": (0, 0, -10), "tail": (0, 0, 14), "loincloth": (0, 0, -14)}
    land = {"pelvis": (4, 20, 0), "torso": (0, 0, -7), "head": (0, 0, 4), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "arm_right_upper": (0, 0, -6), "tail": (0, 0, -8), "loincloth": (0, 0, 8)}
    keys = [(-0.72, first, "s"), (-0.36, rear, "s"), (-0.1, top, "s"), (0.0, cut, "i"), (0.06, low, "o"), (0.18, ga._add(low, {"pelvis": (0, 3, 0)}), "s"), (0.3, pull, "s"),
            (0.42, hop, "s"), (0.58, land, "i"), (0.84, {}, "s")]
    near = [(-2, -0.62, E - 40, 0), (-0.42, -0.09, E - 2, 0), (0.0, 0.27, E - 58, 0), (0.37, 0.44, E + 8, -34), (0.56, 2, E, 0)]
    far = [(-2, 0.3, E + 30, 0), (0.39, 0.44, E + 10, -28), (0.58, 2, E, 0)]
    return _run_clip(rig, keys, near, far, 0.72, None, lambda t: WAY)   # he is already there


def build(rig: vp.Rig, warn: list) -> dict:
    return {"atk_gthrust_1": blade_thrust(rig), "atk_gcombo_1": twin_rise(rig), "atk_gcombo_2": twin_chop(rig)}


META: dict = {}
