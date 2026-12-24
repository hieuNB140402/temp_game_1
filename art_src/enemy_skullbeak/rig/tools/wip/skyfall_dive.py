"""Skyfall Dive (atk_skullbeak_dive), three hits in one flight, built in with SKULLBEAK_EXTRA. The owner's round of 2026-12-24: it takes off, swoops
and rakes with the near claw, wheels back and rakes with both, backs up into the top right corner of the screen (below the row of its buffs),
hangs there in sight and stabs down at the hero on the slant, beak first.

  atk_dive_1   crouch, three beats up, the glide, the rake at `hit`
  atk_dive_2   starts as the first rake ends: beats back and up, glides in again, both claws
  atk_dive_3   starts as the second rake ends: backs off to the corner on two beats, treads the air, tips over, the plunge along the line of its body, the beak in the stones, wrenched free, a hop back
The height is the hips' (rig px); the way across is X (battle pt from the hero's place, by s from the wind-up): `path(k)` writes it for the hit
data (EnemyMoveDirector approach "path"), and the effects read it as well. Wings: feather_fan.py says why they are always straight."""
import math

import skullbeak_bake as bk
import skullbeak_pose as vp
from skullbeak_states import body, wing

IMPACT = (1.30, 2.04, 3.10)      # s, as in data/enemies.json
START = (0.0, 1.32, 2.06)        # each clip begins here
END = (1.50, 0.86, 1.66)
HIT = tuple(round(i - s, 3) for i, s in zip(IMPACT, START))
CUE = (0.0, 1.56, 2.50)          # when the director takes up the next path
R1, R2, R3 = 146.0, 144.0, 206.0     # pt from the hero at the three blows: the claw and the beak touch him there
# the beak is held up for three pictures when it meets him, so the blow lands from the same place at any frame rate;
# an unanswered blow is settled 0.18 s after its impact: the claws stay on him, dragging down, until then
X = [(0.0, 561.6, "l"), (0.34, 566, "s"), (0.50, 575, "s"), (0.72, 592, "s"), (0.92, 600, "s"), (1.00, 584, "i"), (1.10, 470, "l"), (1.20, 292, "l"), (1.30, R1, "o"), (1.38, R1 - 8, "o"),
     (1.50, R1 + 2, "s"), (1.56, 176, "i"), (1.68, 300, "l"), (1.78, 356, "o"), (1.83, 350, "i"), (1.92, 268, "l"), (1.98, 188, "l"), (2.04, R2, "o"), (2.12, R2 - 8, "o"),
     (2.22, R2 + 4, "s"), (2.40, 330, "i"), (2.58, 604, "l"), (2.70, 648, "o"), (2.92, 652, "s"), (3.085, R3 + 2, "l"), (3.10, R3, "l"), (3.142, R3 - 3, "l"), (3.18, 122, "l"), (3.35, 124, "l"), (3.52, 262, "s"), (3.72, 268, "s")]


def cross(t: float) -> float:
    for (t0, a, _), (t1, b, e) in zip(X, X[1:]):
        if t < t1: return a + (b - a) * vp.ease((t - t0) / (t1 - t0), e)
    return X[-1][1]


def path(k: int) -> list:
    """[[s from the impact, px from the hero], ...] of hit k, from its cue until the next one's."""
    a, b = CUE[k], (CUE + (3.72,))[k + 1]
    return [[round(a + i / 30 - IMPACT[k], 3), round(cross(a + i / 30), 1)] for i in range(int(round((b - a) * 30)) + 1)]


def w(l: tuple, r: tuple) -> dict: return {**wing("l", *l), **wing("r", *r)}


HIGH, LEVEL, LOW, LIFT = w((-4, 116, 8), (8, 102, 8)), w((-18, 100, 10), (2, 66, 10)), w((-34, 64, 0), (-12, 14, 0)), w((18, 34, -22), (24, 26, -22))
GLIDE, SWEPT, BRAKE = w((18, 96, 0), (0, 70, 0)), w((34, 92, 0), (-2, 50, 0)), w((-10, 102, 10), (6, 84, 10))
FLAT, Y0 = 14.0, -500.0     # the stoop is laid flatter, onto the line from the corner to the hero; the height it starts from
# the owner's stoop: the whole bird drawn out into one line behind its beak, both wings tight against it
STOOP = {"pelvis": (0, 0, -111 + FLAT, .88, 1.12), "neck": (0, -6, 50), "head": (0, 0, 51), "jaw": (0, 0, 24), "tail": (0, 0, 21),
         "thigh_l": (-14, -6, -46, .8, .9), "tarsus_l": (0, 0, -17), "foot_l": (0, 0, -61), "thigh_r": (0, 0, -6, .8, .95), "tarsus_r": (0, 0, -20), "foot_r": (0, 0, -3),
         "wing_r_inner": (-14, 22, 60, .4, .4), "wing_r_outer": (0, 0, -48, 1.6, 2.3), "wing_r_tips": (0, 0, -8), "wing_l_inner": (20, 30, -70, .3, .3), "wing_l_outer": (0, 0, 24, 2.4, 3.0)}
AIR = {"air": (1, 0, 0)}


def feet(l: tuple, r: tuple) -> dict: return {"@l": l, "@r": r, **AIR}


HANG, TUCK = feet((6, 14, 26), (4, 18, 30)), feet((50, -30, -20), (56, -20, -10))


def fly(dx: float, dy: float, tilt: float, wings: dict, legs: dict, jaw: float = 6, tail: float = 6, head: float = None) -> dict:
    """In the air: the hips' height and tilt; the neck and the head make up for the tilt, so it keeps looking at him."""
    h = -tilt * 0.72 if head is None else head
    return {**body(dx, dy, tilt, tilt * 0.12, h * 0.35, h * 0.65, jaw, tail), **wings, **legs}


def build(rig: vp.Rig, warn: list) -> dict:
    P = vp.add
    # the three moments of a rake, by the claw that makes it
    near = [feet((-40, -120, 46), (24, 6, 26)), feet((-112, -64, 26), (24, 8, 28)), feet((-46, 6, -10), (20, 10, 30))]
    far = [feet((-30, -112, 46), (-90, -120, 46)), feet((-120, -56, 22), (-168, -66, 26)), feet((-50, 12, -10), (-90, 10, -10))]

    squat = {**body(16, 36, 5, 8, -6, -7, 2, -12), **HIGH}
    k1 = [(0.0, {}, "s"), (0.14, {**body(6, 18, 2, 4, -3, -3, 0, -6), **LIFT}, "s"), (0.27, squat, "s"), (0.34, P(squat, {"pelvis": (2, 5, 0)}, wing("l", 2, 4, 5), wing("r", 3, 4, 5)), "s"),
          (0.41, {**body(0, -26, 4, 8, -3, -5, 24, 4), **LEVEL}, "i"), (0.49, fly(0, -100, 8, LOW, HANG, 30, 16), "l"), (0.59, fly(0, -148, 5, LIFT, HANG), "o"), (0.67, fly(0, -172, 4, HIGH, HANG), "s"),
          (0.78, fly(0, -272, 8, LOW, HANG, 14, 14), "s"), (0.89, fly(0, -318, 0, LIFT, HANG), "o"), (0.99, fly(0, -322, -15, GLIDE, TUCK), "s"), (1.09, fly(0, -290, -26, SWEPT, TUCK, 14), "i"),
          (1.18, fly(0, -190, -6, GLIDE, feet((10, -60, 20), (40, -20, 10)), 24), "l"), (1.25, fly(0, -134, 22, BRAKE, near[0], 34, 14), "l"), (1.30, fly(0, -104, 30, BRAKE, near[1], 34, 18), "l"),
          (1.44, fly(0, -98, 28, HIGH, near[2], 26, 16), "o"), (END[0], fly(0, -106, 24, HIGH, HANG, 18, 12), "s")]
    k2 = [(0.0, fly(0, -103, 30, BRAKE, near[1], 34, 18), "s"), (0.17, fly(0, -96, 26, HIGH, near[2], 24, 14), "s"), (0.26, fly(0, -204, 16, LOW, HANG, 16, 18), "l"), (0.35, fly(0, -274, 6, LIFT, HANG), "o"),
          (0.42, fly(0, -306, -4, HIGH, HANG), "s"), (0.50, fly(0, -322, -16, GLIDE, TUCK), "s"), (0.585, fly(0, -286, -25, SWEPT, TUCK, 14), "i"), (0.645, fly(0, -200, -4, GLIDE, feet((6, -60, 16), (-20, -70, 20)), 24), "l"),
          (0.69, fly(0, -140, 24, BRAKE, far[0], 34, 14), "l"), (HIT[1], fly(0, -106, 32, HIGH, far[1], 36, 18), "l"), (END[1], fly(0, -98, 29, HIGH, far[2], 26, 16), "s")]
    stoop = {**STOOP, "free": (1, 0, 0), "air": (1, 0, 0)}
    st = lambda dy: P(stoop, {"pelvis": (0, dy, 0)})
    beak = lambda pose: rig.point(pose, "head", ((18.0 - 37.0) * 4, (48.0 - 32.0) * 4))
    y_hit = 650.0 - beak({n: v for n, v in st(0).items() if n[0] != "@" and n not in ("air", "free")})[1]      # its beak on his chest (rig y 650) at the blow
    stuck = {**body(-10, 66, -34, -10, 6, 6, 0, 22), **w((58, 108, 4), (4, 62, 0)), "@l": (-20, 0, 0), "@r": (12, 0, 0)}
    # backs off up into the corner, treads the air there in full sight, one more beat lifts it as it tips over, and it stabs down the slant
    k3 = [(0.0, fly(0, -104, 32, HIGH, far[1], 36, 18), "s"), (0.15, fly(0, -96, 28, HIGH, far[2], 30, 14), "s"), (0.25, fly(0, -190, 24, LOW, HANG, 34, 20), "l"), (0.33, fly(0, -236, 18, LIFT, HANG, 20), "o"), (0.40, fly(0, -254, 14, HIGH, HANG, 16), "s"),
          (0.49, fly(0, -300, 10, LOW, HANG, 14, 18), "l"), (0.565, fly(0, -312, 6, LIFT, HANG), "o"), (0.63, fly(0, -306, 6, HIGH, HANG, 22), "s"), (0.71, fly(0, -350, 0, LOW, TUCK, 34, 16), "l"), (0.78, fly(0, -425, -32, LIFT, TUCK, 28), "l"),
          (0.86, st(Y0), "s"),
          (1.025, st(y_hit - 3), "l"), (HIT[2], st(y_hit), "l"), (1.08, st(y_hit + 5), "l"), (1.115, stuck, "l"), (1.14, P(stuck, {"pelvis": (0, 8, 0)}, wing("l", 0, -10, -8), wing("r", 0, -12, -8)), "o"), (1.24, stuck, "s"),
          (1.32, {**body(8, 6, -10, 4, 6, 10, 26, 10), **HIGH, "@l": (-10, 0, 0), "@r": (12, 0, 0)}, "s"), (1.40, fly(4, -60, 6, LOW, HANG, 24, 14), "i"), (1.47, fly(4, -44, 4, w((8, 60, 0), (18, 50, 0)), HANG, 12), "o"),
          (1.54, {**body(2, 28, -1, -6, 3, 5, 8, -10), **w((12, 40, 4), (18, 34, 4))}, "i"), (END[2], {}, "s")]
    for n, (c, k, s) in enumerate(((k1, 0, 1), (k2, 1, 1), (k3, 2, 0))):
        q = dict(next(p for t, p, _ in c if abs(t - HIT[k]) < 0.01))
        bk.legs(rig, q, [])
        a = rig.point(q, "foot_l", (-44.0, 14.0)) if s else beak(q)
        print("dive blow %d: %s at %.0f pt from him, %.0f pt over the stones" % (k + 1, "claw" if s else "beak", (R1, R2, R3)[k] + (a[0] - 480) * 0.8271, (886 - a[1]) * 0.8271))
    quake = lambda t: {"head": (0, 0, 2.5 * math.sin(math.tau * 15 * t)), "tail": (0, 0, 5 * math.sin(math.tau * 12 * t))} if 1.12 < t < 1.26 else {}
    eyes = lambda on, off, end: [[0.0, 0.0, "l"], [on, 0.0, "l"], [on + 0.1, 1.0, "s"], [off, 1.0, "l"], [end, 0.0, "s"]]
    fx = ({"eyes": eyes(0.85, 1.3, END[0])}, {"eyes": eyes(0.40, 0.76, END[1])}, {"eyes": eyes(0.56, 1.2, END[2])})
    return {"atk_dive_%d" % (i + 1): {"duration": END[i], "loop": False, "hit": HIT[i], "tracks": bk.bake(rig, k, END[i], warn, sway=quake if i == 2 else None), "fx": fx[i]} for i, k in enumerate((k1, k2, k3))}
