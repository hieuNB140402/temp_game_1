"""The Gargoyle Spearman's two attacks (built in with SPEARMAN_EXTRA), key poses on the impact's clock (t = 0 is the blow), the feet planted on
the ground he leaves while the game carries him in ("march" in data/enemies.json, the same table as MARCH here), the spear held in the world.

  atk_sthrust_1   Spear Thrust: the spear levelled, a lancer's charge in long strides, drawn back, run through at arm's length (one hit)
  atk_scombo_1    Twin Spear, hit 1: the same charge and a quick rising stab
  atk_scombo_2    Twin Spear, hit 2: the spear whirled up over his head, a step and the blade brought down to the stones
"""

import math

import spearman_anims as sa
import spearman_pose as vp


DISPLAY = 0.8271
WAY = (820.8 - 259.2 - 320.0) / DISPLAY     # rig px from his place to his reach of the hero
MARCH = [[-0.72, 0.0], [-0.64, 0.12], [-0.3, 0.93], [-0.22, 1.0]]   # the same table as the hits' "march" in data/enemies.json


def _way(t: float) -> float:
    """How far (rig px) the body has been carried at t s from the impact."""
    for (a, u), (b, v) in zip(MARCH, MARCH[1:]):
        if t <= b: return WAY * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
    return WAY


def _at(keys: list, t: float) -> tuple:
    """The pose of [(t, pose, ease in, spear grip)] at t, and the grip there."""
    j = next((i for i in range(1, len(keys)) if t <= keys[i][0] + 1e-6), len(keys) - 1)
    (t0, p0, _, g0), (t1, p1, e, g1) = keys[j - 1], keys[j]
    u = sa._ease(max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))), e)
    pose = {n: tuple(p0.get(n, (0, 0, 0))[i] + (p1.get(n, (0, 0, 0))[i] - p0.get(n, (0, 0, 0))[i]) * u for i in range(3)) for n in set(p0) | set(p1)}
    return pose, tuple(a + (b - a) * u for a, b in zip(g0, g1))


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
        pose, held = _at(keys, t)
        if any(abs(v) > 0.05 for q in pose.values() for v in q):
            pose = sa._stand(rig, pose, _foot(near, t, way), _foot(far, t, way))
            pose = vp.grip(rig, sa._clear(rig, pose, "tail"), hold(*held))
        out.append((t - t0, pose, "l"))
    return {"duration": round(t1 - t0, 3), "loop": False, "hit": round(-t0, 3), "tracks": vp.tracks(out, list(rig.parts)), "fx": fx or {}}


def hold(hx: float, hy: float, ang: float, slide: float) -> tuple:
    """A grip given by the hand's place instead of the butt's."""
    ux, uy = vp.shaft(ang)
    n = math.hypot(*vp.BUTT) + slide
    return hx - ux * n, hy - uy * n, ang, slide


def H(hx: float, hy: float, ang: float, slide: float = 0.0) -> tuple:
    """A key's grip: the hand's place, the spear's angle, how far up the shaft he holds it (hold() turns it into the butt's place)."""
    return hx, hy, ang, slide


REST = H(340.0, 481.0, 0.0)
E = -WAY
# running upright behind the levelled spear, the wings laid back
RUN = {"torso": (0, 0, -15), "scarf": (0, 0, 6), "head": (0, 0, 11), "wing_left": (0, 0, 46), "wing_right": (0, 0, -20), "loincloth": (0, 0, 20)}
AIM = {"pelvis": (24, 20, 3), "torso": (0, 0, 10), "scarf": (0, 0, -5), "head": (-3, 0, -5), "wing_left": (0, 0, -16), "wing_right": (0, 0, 12), "loincloth": (0, 0, -8),
       "arm_left_upper": (0, 0, 34), "arm_left_forearm": (0, 0, 34), "tail": (0, 0, -6)}
LUNGE = {"pelvis": (-30, 26, -5), "torso": (0, 0, -17), "scarf": (0, 0, 6), "head": (-4, 0, 12), "wing_left": (0, 0, -26), "wing_right": (0, 0, 34), "loincloth": (0, 0, 20),
         "arm_left_upper": (0, 0, -50), "arm_left_forearm": (0, 0, -20), "tail": (0, 0, 10)}
HOP = {"pelvis": (6, -20, 3), "torso": (0, 0, -5), "head": (0, 0, 4), "wing_left": (0, 0, -30), "wing_right": (0, 0, 26), "arm_left_upper": (0, 0, -10), "tail": (0, 0, 8), "loincloth": (0, 0, -14)}
LAND = {"pelvis": (4, 18, 0), "torso": (0, 0, -6), "head": (0, 0, 4), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "tail": (0, 0, -4), "loincloth": (0, 0, 8)}


def _run(dy: float, arm: float, tail: float) -> dict:
    return dict(RUN, pelvis=(-6, dy, -3), arm_left_upper=(0, 0, arm), arm_left_forearm=(0, 0, 10 - arm * 0.4), tail=(0, 0, tail))


def _charge(t0: float) -> list:
    """From rest to the last stride: he sinks, the spear comes down level, then three strides."""
    low = {"pelvis": (12, 22, 0), "torso": (0, 0, -8), "head": (0, 0, 6), "scarf": (0, 0, 3), "wing_left": (0, 0, 14), "wing_right": (0, 0, -8), "loincloth": (0, 0, 6),
           "arm_left_upper": (0, 0, 18), "arm_left_forearm": (0, 0, 16), "tail": (0, 0, -8)}
    lv = -64.0
    return [(t0, {}, "s", REST), (-0.8, low, "s", H(368, 486, -52, -6)), (-0.73, sa._add(low, {"pelvis": (4, 4, 0)}), "s", H(374, 488, lv, -10)),
            (-0.62, _run(-4, -30, 6), "o", H(362, 476, lv, -14)), (-0.53, _run(15, 6, -4), "s", H(362, 490, lv, -14)), (-0.44, _run(-5, 40, 6), "s", H(362, 474, lv, -14)),
            (-0.35, _run(15, 4, -4), "s", H(364, 490, lv, -14))]


NEAR = [(-2, -0.7, 0, 0), (-0.57, -0.49, -128, 0), (-0.3, -0.06, E - 4, 0)]
FAR = [(-2, -0.63, 0, 0), (-0.45, -0.37, E + 86, 0), (-0.23, 2, E + 30, 0)]


def spear_thrust(rig: vp.Rig) -> dict:
    """He levels the spear and charges, brakes with it drawn back along his side (the tell, a glint), then a long lunge, the shaft running
    through his hand; he tears it out and springs back."""
    sink = sa._add(AIM, {"pelvis": (6, 3, 1), "torso": (0, 0, 3)})
    drive = sa._add(LUNGE, {"pelvis": (-6, 2, 0), "torso": (0, 0, -2)})
    pull = {"pelvis": (4, 18, 2), "torso": (0, 0, 2), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "arm_left_upper": (0, 0, 4), "tail": (0, 0, -4)}
    keys = _charge(-1.08) + [(-0.2, AIM, "o", H(414, 474, -72, 24)), (-0.07, sink, "s", H(420, 474, -73, 30)), (0.0, LUNGE, "i", H(302, 470, -74, -34)),
                            (0.13, drive, "o", H(296, 471, -74, -36)), (0.26, pull, "s", H(372, 474, -62, -8)), (0.38, HOP, "s", H(350, 462, -26)),
                            (0.54, LAND, "i", H(346, 494, -6)), (0.8, {}, "s", REST)]
    near = NEAR + [(0.0, 0.24, E - 56, 0), (0.33, 0.4, E + 8, -34), (0.52, 2, E, 0)]
    far = FAR[:-1] + [(-0.23, 0.27, E + 30, 0), (0.35, 0.4, E + 10, -28), (0.54, 2, E, 0)]
    return _run_clip(rig, keys, near, far, 1.08)


HIGH = {"pelvis": (10, 12, 2), "torso": (0, 0, 4), "head": (-2, 0, 0), "scarf": (0, 0, -3), "wing_left": (0, 0, -6), "wing_right": (0, 0, 8), "arm_left_upper": (0, 0, 20),
        "arm_left_forearm": (0, 0, 24), "loincloth": (0, 0, -6), "tail": (0, 0, -4)}
HIGH_H = H(352, 452, -40, -6)


def twin_stab(rig: vp.Rig) -> dict:
    """Hit 1: the charge, a short check with the hand low at the hip, a quick stab rising to the chest, and the spear already coming back."""
    aim = sa._add(AIM, {"pelvis": (-4, 6, 0), "torso": (0, 0, -4)})
    stab = sa._add(LUNGE, {"pelvis": (10, -6, 1), "torso": (0, 0, 5), "wing_left": (0, 0, 14), "arm_left_upper": (0, 0, 24)})
    keys = _charge(-1.03) + [(-0.2, aim, "o", H(406, 496, -62, 20)), (-0.07, aim, "s", H(410, 498, -62, 26)), (0.0, stab, "i", H(306, 462, -66, -26)),
                            (0.08, stab, "o", H(303, 460, -66, -28)), (0.21, HIGH, "s", HIGH_H)]
    return _run_clip(rig, keys, NEAR + [(0.0, 2, E - 40, 0)], FAR, 1.03)


def twin_chop(rig: vp.Rig) -> dict:
    """Hit 2: the spear goes up and back over his head, the wings spread (the tell), then a step and the blade comes down through the hero to the
    stones; he wrenches it free and springs back."""
    rear = {"pelvis": (24, 4, 4), "torso": (0, 0, 12), "scarf": (0, 0, -6), "head": (-4, 0, -6), "wing_left": (0, 0, -36), "wing_right": (0, 0, 30), "loincloth": (0, 0, -14),
            "arm_left_upper": (0, 0, -30), "arm_left_forearm": (0, 0, 30), "tail": (0, 0, -10)}
    top = sa._add(rear, {"pelvis": (5, -3, 1), "torso": (0, 0, 3)})
    cut = {"pelvis": (-26, 18, -4), "torso": (0, 0, -14), "scarf": (0, 0, 6), "head": (-4, 0, 9), "wing_left": (0, 0, -6), "wing_right": (0, 0, 24), "loincloth": (0, 0, 14),
           "arm_left_upper": (0, 0, -30), "arm_left_forearm": (0, 0, -6), "tail": (0, 0, 8)}
    low = {"pelvis": (-34, 34, -6), "torso": (0, 0, -24), "scarf": (0, 0, 8), "head": (-4, 0, 18), "wing_left": (0, 0, 24), "wing_right": (0, 0, 30), "loincloth": (0, 0, 20),
           "arm_left_upper": (0, 0, -40), "arm_left_forearm": (0, 0, -14), "tail": (0, 0, 14)}
    pull = {"pelvis": (0, 22, 0), "torso": (0, 0, -7), "head": (0, 0, 6), "wing_left": (0, 0, 14), "wing_right": (0, 0, 2), "tail": (0, 0, -4)}
    lowh = H(316, 512, -108, -24)
    keys = [(-0.72, HIGH, "s", HIGH_H), (-0.52, sa._add(HIGH, {"torso": (0, 0, 4)}), "s", H(366, 408, 10, -10)), (-0.34, rear, "s", H(386, 372, 58, -14)),
            (-0.1, top, "s", H(394, 368, 66, -14)), (0.0, cut, "i", H(314, 440, -66, -26)), (0.06, low, "o", lowh), (0.18, sa._add(low, {"pelvis": (0, 3, 0)}), "s", lowh),
            (0.3, pull, "s", H(356, 486, -70, -8)), (0.42, HOP, "s", H(350, 462, -26)), (0.58, LAND, "i", H(346, 494, -6)), (0.84, {}, "s", REST)]
    near = [(-2, -0.62, E - 40, 0), (-0.42, -0.09, E - 2, 0), (0.0, 0.27, E - 62, 0), (0.37, 0.44, E + 8, -34), (0.56, 2, E, 0)]
    far = [(-2, 0.3, E + 30, 0), (0.39, 0.44, E + 10, -28), (0.58, 2, E, 0)]
    return _run_clip(rig, keys, near, far, 0.72, None, lambda t: WAY)   # he is already there


# He comes in (UnitEntrance): out of the gate he guards. The gate stands behind his place (GATE px right of it, fx/gate.py), its bars up.
GATE = 100.0          # rig px he walks: two heavy steps
WALK = [[0.08, 0.0], [0.14, 0.06], [0.32, 0.46], [0.40, 0.52], [0.58, 0.96], [0.64, 1.0]]
SLAM = 0.70           # the bars hit the threshold behind him


def _out(t: float) -> float:
    for (a, u), (b, v) in zip(WALK, WALK[1:]):
        if t <= b: return GATE * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
    return GATE


def enter(rig: vp.Rig) -> dict:
    """The guard of the gate: two heavy steps out of the dark, spear upright, wings held close; the bars fall behind him and he does not turn round, he
    only plants himself and levels the spear at whoever wants to leave; then he stands."""
    close = {"torso": (0, 0, -5), "head": (0, 0, 3), "wing_left": (0, 0, 24), "wing_right": (0, 0, -22), "arm_left_upper": (0, 0, 8), "tail": (0, 0, 5)}
    def walk(x, y, lean, arm): return sa._add(close, {"pelvis": (x, y, 0), "torso": (0, 0, lean), "arm_left_upper": (0, 0, arm), "arm_left_forearm": (0, 0, -arm * 0.4), "loincloth": (0, 0, 5)})
    plant = {"pelvis": (6, 16, 0), "torso": (0, 0, -5), "head": (0, 0, 5), "wing_left": (0, 0, 10), "wing_right": (0, 0, -8), "arm_left_upper": (0, 0, 10), "arm_left_forearm": (0, 0, 8),
             "tail": (0, 0, -5), "loincloth": (0, 0, 7)}
    bar = {"pelvis": (-6, 20, -2), "torso": (0, 0, -9), "scarf": (0, 0, 4), "head": (-3, 0, 6), "wing_left": (0, 0, -22), "wing_right": (0, 0, 18), "arm_left_upper": (0, 0, -20),
           "arm_left_forearm": (0, 0, -8), "tail": (0, 0, 8), "loincloth": (0, 0, 9)}
    keys = [(0.0, walk(0, 6, 0, 0), "s", H(342, 484, -3)), (0.2, walk(-4, -2, -2, -14), "s", H(340, 474, -5)), (0.33, walk(0, 14, -2, 0), "i", H(342, 493, -2)),
            (0.46, walk(-4, -1, -2, 14), "s", H(340, 475, -5)), (0.6, walk(0, 15, -2, 4), "i", H(342, 494, -2)), (SLAM + 0.02, plant, "s", H(350, 490, -14, -4)),
            (SLAM + 0.16, bar, "o", H(334, 484, -68, -16)), (SLAM + 0.32, sa._add(bar, {"pelvis": (0, 2, 0)}), "s", H(332, 485, -69, -16)), (1.3, {}, "s", REST)]
    near = [(-2, 0.1, 0, 0), (0.33, 2, -GATE, 0)]
    far = [(-2, 0.37, 0, 0), (0.6, 2, -GATE, 0)]
    clip = dict(_run_clip(rig, keys, near, far, 0.0, None, _out), next="idle")
    del clip["hit"]
    return clip


def build(rig: vp.Rig, warn: list) -> dict:
    return {"atk_sthrust_1": spear_thrust(rig), "atk_scombo_1": twin_stab(rig), "atk_scombo_2": twin_chop(rig), "enter": enter(rig)}


_D = GATE * DISPLAY
META: dict = {"enter": {"hidden": 0.1, "walks": True, "path": [[t, round(_D * (1 - u), 1), 0] for t, u in [[0.0, 0.0]] + WALK], "shakes": [[0.33, 3.0, 0.1], [0.6, 3.0, 0.1], [SLAM, 8.0, 0.2]],
                        "still": ["res://assets/sprites/vfx/enemy_spearman/gate_waits", round(_D, 1), 0]}}
