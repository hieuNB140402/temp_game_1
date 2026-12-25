"""Valeria's clips: each is (seconds, loop, pose at time t); build_valeria.py solves and bakes them at 60 keys a second."""
import math

from cells64 import U
from edits import HANDS_UP
from sword import LONG
from valeria_pose import JOINTS, solve

(GX, GY), (TX, TY), (HX, HY) = JOINTS["blade"][1], JOINTS["torso"][1], U(*HANDS_UP)   # grip, waist, and the grip with both arms up


def wave(t, period, lag=0.0):
    return math.sin(2 * math.pi * (t / period - lag))


IDLE = 4.8


def idle(t):
    """The guard, two breaths long. A breath starts in the hips, lifts the chest, then the shoulders, then the hands; the head stays on the enemy.
    The second breath is deeper and the weight shifts a little to the front foot. The wind runs down hair and skirt as a wave: each lock and
    each end is later and wider than what it hangs from, and a gust comes once a loop."""
    T = 2.4; deep = 1.0 + 0.22 * wave(t, IDLE, 0.45); gust = 1.0 + 0.45 * wave(t, IDLE, 0.30)
    up = lambda lag: 0.5 - 0.5 * math.cos(2 * math.pi * (t / T - lag))
    b, c, s = up(0.0) * deep, up(0.06) * deep, up(0.12) * deep      # hips, chest, shoulders
    w = lambda amp, lag, k=2, more=0.35: gust * amp * (wave(t, IDLE / k, lag) + more * wave(t, IDLE / (k + 3), lag * 1.7 + 0.2))
    sway = wave(t, IDLE, 0.1)
    return {
        "hips": (0.45 * sway, 0.75 - 0.95 * b, 0.0), "torso": 0.9 - 2.1 * c, "head": -0.6 + 1.7 * s, "shrug_n": (0.0, 0.15 - 0.55 * s), "shrug_f": (0.0, 0.12 - 0.45 * s),
        "blade": (0.25 * sway, 0.75 - 1.25 * s, 1.3 - 2.6 * up(0.17) * deep),
        "hair_back": w(1.5, 0.10), "hair_tips": w(3.0, 0.24), "hair_a": w(5.0, 0.34), "hair_b": w(6.5, 0.42), "hair_c": w(7.0, 0.50), "hair_d": w(3.2, 0.28),
        "skirt_n": w(1.4, 0.06), "skirt_tip": w(3.4, 0.22), "skirt_up": w(5.5, 0.30), "skirt_end": w(8.0, 0.42), "skirt_c": w(1.2, 0.2), "skirt_f": w(1.8, 0.16), "skirt_fend": w(6.0, 0.34),
        "tabard": w(1.3, 0.12), "tabard_end": w(3.6, 0.28), "tasset_n": -0.4 + 1.3 * c, "tasset_f": 0.3 - 1.0 * c,
    }


def ease(u, kind):
    if kind == "out": return 1 - (1 - u) ** 3
    if kind == "in": return u ** 3
    if kind == "line": return u
    return u * u * (3 - 2 * u)


def keyed(keys, extra=None):
    """[(t, pose, ease into it)]: a pose names only what moves, the rest is the guard. extra(t) adds shakes and the like."""
    def at(t):
        if t <= keys[0][0]: p = dict(keys[0][1])
        elif t >= keys[-1][0]: p = dict(keys[-1][1])
        else:
            i = next(k for k in range(1, len(keys)) if t <= keys[k][0])
            (t0, a, _), (t1, b, e) = keys[i - 1], keys[i]
            u = ease((t - t0) / (t1 - t0), e); p = {}
            for n in set(a) | set(b):
                va, vb = a.get(n), b.get(n)
                z = (0.0,) * len(va if va is not None else vb) if isinstance(va if va is not None else vb, tuple) else 0.0
                va, vb = z if va is None else va, z if vb is None else vb
                p[n] = tuple(x + (y - x) * u for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * u
        for n, v in (extra(t) if extra else {}).items():
            q = p.get(n)
            p[n] = v if q is None else tuple(x + y for x, y in zip(q, v)) if isinstance(v, tuple) else q + v
        return p
    return at


# Struck: the hips are driven back and down and the front foot is dragged along; the chest snaps after them, the head a moment later still.
# The sword drops with the grip and shivers. Hair and skirt keep going where they were, fly up, whip over and settle, end after end.
HURT = 0.50
_DRIVE = {"hips": (-3.0, 1.6, -4.0), "torso": -12.0, "blade": (-7.6, 1.4, 22.0), "shrug_n": (0.3, -1.0), "shrug_f": (0.5, -0.7), "foot_f": (-1.3, 0.0, 0.0), "tasset_n": -5.0, "tasset_f": 3.0}
_SUNK = {"hips": (-3.4, 2.4, -4.0), "torso": -14.0, "blade": (-9.0, 2.6, 33.0), "shrug_n": (0.2, -0.5), "shrug_f": (0.4, -0.3), "foot_f": (-1.9, 0.0, 0.0), "tasset_n": -3.0, "tasset_f": 2.0}
_RISE = {"hips": (-1.2, 0.5, 0.0), "torso": 1.5, "blade": (-1.4, 0.2, -3.0), "shrug_n": (0.0, -0.4), "shrug_f": (0.0, -0.3), "foot_f": (-1.9, 0.0, 0.0), "tasset_n": 2.0}
_NEAR = {"hips": (-0.3, 0.1, 0.0), "torso": 0.4, "blade": (-0.3, 0.1, 1.5), "foot_f": (-0.5, -0.5, 0.0)}


def _loose(t):
    end = 1.0 - (t / HURT) ** 6
    def whip(amp, lag, beat=0.36, die=4.2):
        s = t - lag
        return 0.0 if s <= 0 else 1.7 * amp * end * math.exp(-die * s) * math.sin(2 * math.pi * s / beat)
    neck = 7.0 * math.exp(-((t - 0.035) / 0.022) ** 2) - 13.0 * math.exp(-((t - 0.115) / 0.055) ** 2) + 3.0 * math.exp(-((t - 0.30) / 0.05) ** 2)
    shake = 3.2 * math.sin(t * 92) * math.exp(-9 * t) if t > 0.05 else 0.0
    return {
        "head": neck * end, "blade": (0.0, 0.0, shake * end),
        "hair_back": whip(17, 0.0), "hair_tips": whip(20, 0.03), "hair_a": whip(24, 0.05), "hair_b": whip(30, 0.07), "hair_c": whip(28, 0.08), "hair_d": whip(16, 0.04),
        "skirt_n": whip(14, 0.01), "skirt_tip": whip(20, 0.035), "skirt_up": whip(26, 0.05), "skirt_end": whip(34, 0.075), "skirt_c": whip(-8, 0.02),
        "skirt_f": whip(-13, 0.02), "skirt_fend": whip(-30, 0.055), "tabard": whip(-13, 0.015), "tabard_end": whip(-22, 0.05),
    }


hurt = keyed([(0.0, {}, ""), (0.05, _DRIVE, "out"), (0.12, _SUNK, "out"), (0.19, _SUNK, ""), (0.33, _RISE, ""), (0.42, _NEAR, ""), (HURT, {}, "")], _loose)

# The dodge. UnitActor.play_parry_dodge throws the body BACK units in 0.11 s, holds it 0.2 s and brings it home in 0.2 s; the feet are placed
# on the floor against that. Her knees dip, the right foot springs and lands behind her, the left heel drags over the stones after it;
# she stays low behind the sword, eyes on the enemy, then steps back in, left foot first.
DODGE, BACK = 0.51, 78.0 / 4.254 * 60 / 70


def _body(t):
    if t < 0.11: return -BACK * (1 - 2 ** (-10 * t / 0.11)) if t > 0 else 0.0
    if t < 0.31: return -BACK
    u = min(1.0, (t - 0.31) / 0.20)
    return -BACK * (1 - (2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2))


def _step(t, legs):
    """Where a foot stands: legs = (from, to, x0, x1, lift)."""
    x, up = legs[0][2], 0.0
    for a, b, x0, x1, lift in legs:
        if t >= b: x = x1
        elif t > a:
            u = (t - a) / (b - a); x = x0 + (x1 - x0) * u * u * (3 - 2 * u); up = lift * math.sin(math.pi * u)
    return x, up


def _glide(t):
    end = max(0.0, 1.0 - (t / DODGE) ** 8); b = _body(t)
    nx, nu = _step(t, ((0.0, 0.085, 0.0, -BACK - 1.6, 2.6), (0.37, 0.485, -BACK - 1.6, 0.0, 1.6)))
    fx, fu = _step(t, ((0.012, 0.19, 0.0, -BACK - 0.6, 0.0), (0.31, 0.43, -BACK - 0.6, 0.0, 2.2)))
    def whip(amp, lag, beat=0.40, die=3.6):
        s = t - lag
        return 0.0 if s <= 0 else amp * end * math.exp(-die * s) * math.sin(2 * math.pi * s / beat)
    lift = lambda peak, at, wide: peak * end * math.exp(-((t - at) / wide) ** 2)
    drag = max(0.0, 1.0 - t / 0.22) if t > 0.012 else 0.0
    return {
        "foot_n": (nx - b, -nu, 7.0 * nu / 2.6), "foot_f": (min(fx - b, 5.2), -fu, -13.0 * drag + 4.0 * fu),
        "head": lift(-6, 0.04, 0.03) + lift(4, 0.16, 0.06),
        "hair_back": lift(10, 0.10, 0.08) + whip(8, 0.10), "hair_tips": lift(13, 0.13, 0.09) + whip(11, 0.13), "hair_a": lift(15, 0.14, 0.09) + whip(14, 0.15),
        "hair_b": lift(20, 0.16, 0.10) + whip(18, 0.17), "hair_c": lift(18, 0.17, 0.10) + whip(17, 0.18), "hair_d": lift(9, 0.12, 0.08) + whip(9, 0.13),
        "skirt_n": lift(17, 0.10, 0.10) + whip(7, 0.12), "skirt_tip": lift(24, 0.13, 0.11) + whip(12, 0.15), "skirt_up": lift(20, 0.13, 0.10) + whip(16, 0.16),
        "skirt_end": lift(34, 0.16, 0.11) + whip(22, 0.19), "skirt_c": lift(9, 0.12, 0.10), "skirt_f": lift(15, 0.12, 0.10) + whip(6, 0.14),
        "skirt_fend": lift(34, 0.15, 0.11) + whip(18, 0.18), "tabard": lift(14, 0.11, 0.09) + whip(7, 0.13), "tabard_end": lift(22, 0.14, 0.10) + whip(13, 0.17),
    }


_DIP = {"hips": (1.2, 3.0, 2.0), "torso": 7.0, "blade": (-1.0, 3.2, 10.0), "shrug_n": (0.2, -0.4), "shrug_f": (0.2, -0.4), "tasset_n": 3.0}
_LOW = {"hips": (-0.6, 5.0, 2.0), "torso": 9.0, "blade": (-4.0, 4.6, 17.0), "shrug_n": (0.3, -0.7), "shrug_f": (0.3, -0.6), "tasset_n": 4.0, "tasset_f": -3.0}
_HELD = {"hips": (-0.2, 4.0, 1.0), "torso": 7.0, "blade": (-3.2, 3.6, 13.0), "shrug_n": (0.2, -0.4), "shrug_f": (0.2, -0.4), "tasset_n": 3.0, "tasset_f": -2.0}
_IN = {"hips": (0.6, 1.8, 0.0), "torso": 3.0, "blade": (-0.6, 1.4, 4.0)}
dodge = keyed([(0.0, {}, ""), (0.035, _DIP, "out"), (0.12, _LOW, "out"), (0.29, _HELD, ""), (0.42, _IN, ""), (DODGE, {}, "")], _glide)

# The parry. UnitActor.play_parry_dodge steps her STEP units into the blow in 0.085 s (when the blades meet, ClashFx freezes the picture there),
# holds 0.2 s and brings her home in 0.2 s. The sword is swung up across her chest in both hands, the left foot stamps down with it and the right
# one stays rooted; the blow drives her down behind the blade, then she throws it off with a flick of the point toward the enemy.
PARRY, STEP = 0.50, 26.0 / 4.254 * 60 / 70


def _press(t):
    if t < 0.085: return STEP * (1 - 2 ** (-10 * t / 0.085)) if t > 0 else 0.0
    if t < 0.285: return STEP
    u = min(1.0, (t - 0.285) / 0.20)
    return STEP * (1 - (2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2))


def _clash(t):
    end = max(0.0, 1.0 - (t / PARRY) ** 8); b = _press(t)
    fx, fu = _step(t, ((0.0, 0.08, 0.0, STEP + 1.4, 1.8), (0.32, 0.46, STEP + 1.4, 0.0, 1.4)))
    def whip(amp, lag, beat=0.34, die=4.4):
        s = t - lag
        return 0.0 if s <= 0 else amp * end * math.exp(-die * s) * math.sin(2 * math.pi * s / beat)
    hit = t - 0.085
    shake = 2.6 * math.sin(hit * 110) * math.exp(-13 * hit) if hit > 0 else 0.0
    return {
        "foot_n": (-0.75 * b, 0.0, 0.0), "foot_f": (fx - b, -fu, 5.0 * fu), "blade": (0.35 * shake * end, 0.0, shake * end),
        "head": whip(-7, 0.085, 0.30, 7),
        "hair_back": whip(-7, 0.0) + whip(12, 0.09), "hair_tips": whip(-9, 0.02) + whip(16, 0.11), "hair_a": whip(-10, 0.03) + whip(20, 0.12), "hair_b": whip(-13, 0.04) + whip(26, 0.14),
        "hair_c": whip(-12, 0.05) + whip(24, 0.15), "hair_d": whip(-7, 0.02) + whip(13, 0.11),
        "skirt_n": whip(-6, 0.0) + whip(13, 0.09), "skirt_tip": whip(-8, 0.02) + whip(19, 0.11), "skirt_up": whip(-8, 0.03) + whip(23, 0.12), "skirt_end": whip(-12, 0.04) + whip(32, 0.14),
        "skirt_c": whip(-7, 0.09), "skirt_f": whip(-11, 0.09), "skirt_fend": whip(-26, 0.12), "tabard": whip(6, 0.0) + whip(-13, 0.09), "tabard_end": whip(8, 0.02) + whip(-21, 0.12),
    }


_GATHER = {"hips": (-0.4, 1.0, 0.0), "torso": -4.0, "blade": (-1.6, 1.0, -16.0), "shrug_n": (0.0, -0.3)}
_CROSS = {"hips": (0.6, 1.6, 2.0), "torso": 5.0, "blade": (2.6, -1.6, -46.0), "shrug_n": (0.4, -0.6), "shrug_f": (0.3, -0.6), "tasset_f": -4.0}
_BORNE = {"hips": (-1.4, 3.0, -1.0), "torso": -3.0, "blade": (0.2, -0.4, -55.0), "shrug_n": (0.0, -1.0), "shrug_f": (0.0, -0.9), "tasset_n": -3.0, "tasset_f": -3.0}
_THROW = {"hips": (1.0, 1.8, 2.0), "torso": 7.0, "blade": (4.6, -0.6, 9.0), "shrug_n": (0.6, -0.2), "shrug_f": (0.5, -0.2), "tasset_f": -4.0}
_BACK = {"hips": (0.2, 0.7, 0.0), "torso": 2.0, "blade": (1.0, 0.3, 4.0)}
parry = keyed([(0.0, {}, ""), (0.025, _GATHER, "out"), (0.085, _CROSS, "out"), (0.125, _BORNE, "out"), (0.205, _BORNE, ""), (0.275, _THROW, "out"), (0.33, _THROW, ""), (0.43, _BACK, ""), (PARRY, {}, "")], _clash)

# The end: struck, she swings the point down and plants it, hangs on to the sword for a breath, then the right knee gives way and her head sinks;
# from the feet up she comes apart into red embers (rig.json "ash", clip "fade"). The point never leaves the stone once it is in: the grip follows it.
END, PLANT, KNEEL, ASH = 1.75, 0.34, 0.82, (1.0, 1.66)
_R = 70 / 60


def _smooth(t, a, b):
    u = max(0.0, min(1.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def _track(t, keys):
    """(time, value) pairs, eased between."""
    v = keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t >= a: v = x + (y - x) * _smooth(t, a, b)
    return v


def _planted(t):
    lean = _track(t, ((PLANT, 50.0), (0.42, 47.0), (0.58, 48.5), (KNEEL, 27.0), (0.92, 29.0), (END, 28.0)))
    q = math.radians(lean); grip = (94.0 - LONG * math.cos(q), 78.6 - LONG * math.sin(q))
    if t < PLANT:   # the swing: from the guard, thrown back by the blow, over the front and down
        u = _smooth(t, 0.09, PLANT) ** 1.5; jolt = math.sin(math.pi * min(1.0, t / 0.2))
        start = (GX - 6.0 * jolt * (1 - u), GY + 1.0 * jolt * (1 - u)); lift = 5.0 * math.sin(math.pi * u)
        return ((start[0] + (grip[0] - start[0]) * u - GX) / _R, (start[1] + (grip[1] - start[1]) * u - lift - GY) / _R, 16.0 * jolt * (1 - u) + (lean + 49.9) * u)
    s = t - PLANT; shake = 2.2 * math.sin(s * 95) * math.exp(-12 * s)
    return ((grip[0] - GX) / _R, (grip[1] - GY) / _R, lean + 49.9 + shake)


def _fall(t):
    k = _smooth(t, 0.60, KNEEL) ; turn = _smooth(t, 0.12, PLANT)
    def whip(amp, lag, beat=0.42, die=3.8):
        s = t - lag
        return 0.0 if s <= 0 else amp * math.exp(-die * s) * math.sin(2 * math.pi * s / beat)
    w = lambda amp, d: whip(amp, d) + whip(-0.7 * amp, 0.62 + d, 0.5, 3.4)
    breath = 1.6 * math.sin((t - PLANT) * 9.0) * _smooth(t, PLANT, 0.45) * (1 - k)
    return {
        "blade": _planted(t), "hand_n": -78.0 * turn, "hand_f": -78.0 * turn, "torso": breath,
        "foot_n": (-7.6 * k, 2.2 * k, 62.0 * k), "foot_f": (-1.6 * _smooth(t, 0.0, 0.1) + 3.0 * k, 0.0, 0.0),
        "hair_back": w(14, 0.0) - 10 * k, "hair_tips": w(18, 0.03) - 10 * k, "hair_a": w(20, 0.05) - 12 * k, "hair_b": w(26, 0.07) - 14 * k, "hair_c": w(24, 0.08) - 12 * k, "hair_d": w(14, 0.04) - 8 * k,
        "skirt_n": w(12, 0.01) + 12 * k, "skirt_tip": w(18, 0.035) + 14 * k, "skirt_up": w(22, 0.05), "skirt_end": w(30, 0.075) + 30 * k, "skirt_c": w(-8, 0.02) + 30 * k,
        "skirt_f": w(-12, 0.02) - 52 * k, "skirt_fend": w(-24, 0.055) - 34 * k, "tabard": w(-12, 0.015) - 6 * k, "tabard_end": w(-20, 0.05) - 8 * k,
    }


_HANG = {"hips": (1.2, 3.2, 3.0), "torso": 12.0, "head": 6.0, "shrug_n": (0.8, 0.4), "shrug_f": (0.8, 0.3)}
_KNEE = {"hips": (0.4, 17.4, 0.0), "torso": 9.0, "head": 12.0, "shrug_n": (0.6, 0.2), "shrug_f": (0.6, 0.2), "tasset_n": 8.0, "tasset_f": -14.0}
_BOWED = {**_KNEE, "torso": 14.0, "head": 24.0}
defeat = keyed([(0.0, {}, ""), (0.05, {"hips": (-2.8, 1.4, -3.0), "torso": -10.0, "head": -10.0}, "out"), (0.13, {"hips": (-3.0, 2.0, -2.0), "torso": -9.0, "head": -4.0}, ""),
                (PLANT, _HANG, ""), (0.60, {**_HANG, "hips": (0.8, 4.0, 3.0), "head": 9.0}, ""), (KNEEL, _KNEE, "in"), (1.02, _BOWED, ""), (END, {**_BOWED, "torso": 15.0, "head": 26.0}, "")], _fall)

# Close attacks: she dashes in low, strikes, and springs back facing the enemy. The game carries the body along road() (skills.json "march", stopPx in
# front of an enemy at home); the clip places the feet on the floor against it. Lengths are clip units; WAY(stop) is the whole run.
def WAY(stop): return (560.0 - stop) / 4.254 / _R


def road(t, go, there, leave, home):
    """Share of the way at t: she is off at go, stands at there, leaves at leave, is home at home."""
    if t <= go: return 0.0
    if t < there: u = (t - go) / (there - go); return u * u * (3 - 2 * u) * 0.35 + 0.65 * (1 - (1 - u) ** 2.2) * min(1.0, u * 4)
    if t <= leave: return 1.0
    if t < home: u = (t - leave) / (home - leave); return (1 - u) ** 2.4
    return 0.0


def march(times, step=1 / 60):
    n = int(math.ceil((times[3] + 0.0001) / step)); return [[round(i * step, 4), round(road(i * step, *times), 4)] for i in range(n + 1)]


def _dash_feet(t, times, way, plant=(1.6, 0.0)):
    """The left foot strides out and stamps down on arrival, the right one pushes off and closes in; springing back the right foot lands first.
    plant: where (left, right) stand against the guard while she strikes. In the air a foot trails the body, never farther than a leg."""
    go, there, leave, home = times; b = road(t, *times) * way; lim = lambda v: max(-8.5, min(8.0, v))
    fx, fu = _step(t, ((go - 0.02, there, 0.0, way + plant[0], 4.0), (leave + 0.01, home + 0.05, way + plant[0], 0.0, 2.4)))
    nx, nu = _step(t, ((go + 0.05, there + 0.05, 0.0, way + plant[1], 3.0), (leave - 0.03, home - 0.01, way + plant[1], 0.0, 3.0)))
    return {"foot_f": (lim(fx - b), -fu, -4.0 * fu), "foot_n": (min(1.5, lim(nx - b)), -nu, 9.0 * nu)}   # farther ahead, the right knee folds away behind the tabard


def _wave(t, beats, end):
    """Hair and cloth: beats = (time, kick); each kick swings them (positive = up and back), end after end, and dies out by the clip's end."""
    fade = max(0.0, 1.0 - (t / end) ** 8); out = {}
    for n, amp, lag in (("hair_back", 0.6, 0.0), ("hair_tips", 0.8, 0.03), ("hair_a", 0.95, 0.045), ("hair_b", 1.2, 0.065), ("hair_c", 1.15, 0.08), ("hair_d", 0.65, 0.035),
                        ("skirt_n", 0.7, 0.01), ("skirt_tip", 0.95, 0.035), ("skirt_up", 1.1, 0.05), ("skirt_end", 1.5, 0.075), ("skirt_c", -0.35, 0.02),
                        ("skirt_f", -0.6, 0.02), ("skirt_fend", -1.25, 0.055), ("tabard", -0.55, 0.015), ("tabard_end", -0.95, 0.05)):
        v = 0.0
        for at, kick, *hold in beats:
            q = t - at - lag
            if q > 0:
                v += amp * kick * math.exp(-4.6 * q) * math.sin(2 * math.pi * q / 0.42) * 1.5
                if hold: v += amp * kick * 0.6 * _smooth(q, 0.0, 0.08) * (1 - _smooth(q, hold[0], hold[0] + 0.16))   # held out by the wind of a dash
        out[n] = v * fade
    return out


# Veyr Strike, the basic attack: half a step in, a two-handed cut from high over the right shoulder down across the front, and back to the guard.
STRIKE, STRIKE_RUN, STRIKE_STOP = 0.98, (0.07, 0.29, 0.53, 0.74), 222.0


def _strike_loose(t):
    turn = _track(t, ((0.0, 0.0), (0.24, 1.0), (0.31, 1.0), (0.38, -1.0), (0.50, -1.0), (0.72, 0.0)))
    return {**_dash_feet(t, STRIKE_RUN, WAY(STRIKE_STOP)), **_wave(t, ((0.08, 14, 0.18), (0.34, -13), (0.54, 13, 0.16), (0.76, -7)), STRIKE),
            "hand_n": 30.0 * turn, "hand_f": 30.0 * turn}


_COIL = {"hips": (-0.8, 1.4, 2.0), "torso": 5.0, "blade": (-2.0, 1.0, -12.0)}
_RUSH = {"hips": (1.4, 1.4, 4.0), "torso": 9.0, "head": -5.0, "blade": (3.8, -7.4, -54.0), "shrug_n": (-0.4, -1.0), "shrug_f": (0.3, -1.0), "tasset_n": 6.0, "tasset_f": -8.0}
_HIGH = {"hips": (0.4, 0.4, 2.0), "torso": -1.5, "head": 2.0, "blade": (4.4, -12.4, -80.0), "shrug_n": (-0.6, -1.8), "shrug_f": (0.2, -1.8), "tasset_f": -6.0}
_LAND = {"hips": (1.6, 1.8, 5.0), "torso": 13.0, "head": -4.0, "blade": (7.4, -0.6, 48.0), "shrug_n": (1.2, 0.2), "shrug_f": (1.2, 0.2), "tasset_f": -10.0, "tasset_n": 4.0}
_THRU = {"hips": (1.8, 2.6, 6.0), "torso": 17.0, "head": -6.0, "blade": (5.2, 6.2, 92.0), "shrug_n": (1.4, 0.8), "shrug_f": (1.2, 0.8), "tasset_f": -10.0, "tasset_n": 4.0}
_AWAY = {"hips": (-0.6, 2.0, 0.0), "torso": 4.0, "blade": (-1.8, 4.6, 38.0), "tasset_n": 4.0, "tasset_f": -3.0}
_SET = {"hips": (-0.4, 1.6, 0.0), "torso": 0.0, "blade": (-0.8, 1.0, 5.0)}
strike = keyed([(0.0, {}, ""), (0.07, _COIL, "out"), (0.20, _RUSH, ""), (0.30, _HIGH, "out"), (0.36, _LAND, "in"), (0.40, _THRU, "out"), (0.50, {**_THRU, "blade": (5.0, 6.6, 96.0)}, ""),
                (0.64, _AWAY, ""), (0.78, _SET, "out"), (STRIKE, {}, "")], _strike_loose)

# The counter, right after a parry: the sword is already thrown out, she draws it flat to her right shoulder, steps in and cuts across.
# BattleThemeHelper._rig_counter moves the body: COUNTER_STEP = (start, secs, how far from the enemy she stops), then 0.30 s, then home in 0.22 s.
COUNTER, COUNTER_STEP, COUNTER_WAY = 0.80, (0.07, 0.14, 230.0), 139.0 / 4.254 * 60 / 70


def _inroad(t):
    a, d = COUNTER_STEP[:2]; u = max(0.0, min(1.0, (t - a) / d)); go = 2 * u * u if u < 0.5 else 1 - 2 * (1 - u) ** 2
    v = max(0.0, min(1.0, (t - a - d - 0.30) / 0.22)); back = 2 * v * v if v < 0.5 else 1 - 2 * (1 - v) ** 2
    return COUNTER_WAY * go - (COUNTER_WAY + STEP) * back


ACROSS = (0.05, 0.20)   # the left forearm lies across the belly while the hilt is at the right hip


def _counter_loose(t):
    b = _inroad(t); w = COUNTER_WAY
    fx, fu = _step(t, ((0.07, 0.205, 0.0, w + 3.6, 3.0), (0.55, 0.75, w + 3.6, -STEP, 2.2)))
    nx, nu = _step(t, ((0.12, 0.27, 0.0, w + 0.6, 1.6), (0.52, 0.72, w + 0.6, -STEP, 2.0)))
    lim = lambda v: max(-8.5, min(8.0, v)); wrist = _track(t, ((0.0, 0.0), (0.12, 1.0), (0.19, 1.0), (0.235, -0.6), (0.50, -0.6), (0.68, 0.0)))
    return {"foot_f": (lim(fx - b), -fu, -4.0 * fu), "foot_n": (min(1.5, lim(nx - b)), -nu, 7.0 * nu), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "reach_f": 15.5 if ACROSS[0] <= t < ACROSS[1] else 0.0, "elbow_f": 1.0 if ACROSS[0] <= t < ACROSS[1] else 0.0,
            **_wave(t, ((0.02, -7), (0.10, 12, 0.10), (0.25, -17), (0.54, 11, 0.12), (0.74, -5)), COUNTER)}


_DRAWN = {"hips": (-0.8, 0.8, 0.0), "torso": 3.0, "head": -2.0, "cap_n": 1.0, "blade": (-20.4, 7.0, 221.0), "shrug_n": (-0.6, 0.2), "shrug_f": (-1.6, 0.4), "tasset_n": 3.0, "tasset_f": -4.0}
_DRAWN_IN = {**_DRAWN, "hips": (0.6, 1.0, 1.0), "torso": 5.0, "head": -3.0, "blade": (-18.4, 7.4, 226.0)}
_ACROSS = {"hips": (1.6, 1.0, 2.0), "torso": 6.0, "head": -3.0, "cap_n": 1.0, "blade": (12.6, -3.2, 52.0), "shrug_n": (2.4, 0.2), "shrug_f": (0.8, 0.0), "tasset_f": -7.0, "tasset_n": 4.0}
_PAST = {"hips": (1.8, 1.3, 2.0), "torso": 8.0, "head": -4.0, "cap_n": 1.0, "blade": (13.0, -2.0, 45.0), "shrug_n": (2.8, 0.2), "shrug_f": (0.8, 0.0), "tasset_f": -7.0, "tasset_n": 4.0}
counter = keyed([(0.0, _THROW, ""), (0.10, _DRAWN, "out"), (0.185, _DRAWN_IN, ""), (0.225, _ACROSS, "in"), (0.29, _PAST, "out"), (0.47, _PAST, ""), (0.62, _AWAY, ""), (0.72, _SET, "out"), (COUNTER, {}, "")], _counter_loose)


# Crimson Nib, 1 AP: from where she stands she draws the point back level with her ribs and drives it home, the right foot staying behind.
NIB, NIB_RUN, NIB_STOP = 0.82, (0.13, 0.25, 0.46, 0.66), 490.0


def _nib_loose(t):
    way = WAY(NIB_STOP); b = road(t, *NIB_RUN) * way; lim = lambda v: max(-8.5, min(8.0, v))
    fx, fu = _step(t, ((0.12, 0.25, 0.0, way + 3.4, 2.4), (0.47, 0.68, way + 3.4, 0.0, 2.0)))
    q = t - 0.265; jar = math.sin(q * 80) * math.exp(-13 * q) if q > 0 else 0.0   # the blow comes back through the steel
    nx, nu = _step(t, ((0.17, 0.30, 0.0, way - 2.0, 1.0), (0.45, 0.64, way - 2.0, 0.0, 1.4)))
    return {"foot_f": (lim(fx - b), -fu, -4.0 * fu), "foot_n": (min(1.5, lim(nx - b)), -nu, 7.0 * nu),
            "blade": (-1.5 * jar, 0.5 * jar, 1.6 * jar), **_wave(t, ((0.05, -7), (0.19, 17, 0.12), (0.27, -18), (0.48, 9, 0.12), (0.68, -5)), NIB)}


_AIM = {"hips": (-1.6, 1.0, -1.0), "torso": -3.0, "head": 2.0, "cap_n": 1.0, "blade": (-9.0, -0.6, 48.0), "shrug_n": (-1.4, -0.6), "shrug_f": (-1.0, -0.4), "tasset_n": 3.0}
_DRIVE_IN = {"hips": (1.8, 1.2, 2.0), "torso": 8.0, "head": -5.0, "cap_n": 1.0, "blade": (12.4, -4.4, 49.9), "shrug_n": (2.4, 0.0), "shrug_f": (1.0, -0.2), "tasset_f": -7.0, "tasset_n": 4.0}
_DROVE = {**_DRIVE_IN, "hips": (2.2, 1.5, 2.0), "torso": 9.5, "blade": (13.0, -4.0, 50.6)}
nib = keyed([(0.0, {}, ""), (0.13, _AIM, "out"), (0.19, {**_AIM, "hips": (-2.4, 1.6, -1.0), "torso": -5.0, "blade": (-11.4, 0.0, 48.6)}, ""), (0.245, _DRIVE_IN, "in"), (0.31, _DROVE, "out"), (0.44, _DROVE, ""), (0.60, _AWAY, ""), (0.72, _SET, "out"), (NIB, {}, "")], _nib_loose)


# Riposte Cut, 1 AP: the sword laid back over the right shoulder while she darts in, then one flat cut too quick to see, the skirts thrown behind her.
RIPOSTE, RIPOSTE_RUN, RIPOSTE_STOP = 0.88, (0.06, 0.24, 0.48, 0.70), 226.0
RIPOSTE_FOLD = (0.09, 0.225)   # the left forearm lies across the chest while the hilt is at the right shoulder


def _riposte_loose(t):
    fold = RIPOSTE_FOLD[0] <= t < RIPOSTE_FOLD[1]; q = t - 0.27; jar = math.sin(q * 80) * math.exp(-13 * q) if q > 0 else 0.0
    wrist = _track(t, ((0.0, 0.0), (0.10, 1.0), (0.22, 1.0), (0.26, -0.6), (0.50, -0.6), (0.70, 0.0)))
    return {**_dash_feet(t, RIPOSTE_RUN, WAY(RIPOSTE_STOP), (3.0, 0.4)), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "blade": (-1.2 * jar, 0.4 * jar, 2.0 * jar),
            "reach_f": 15.5 if fold else 0.0, "elbow_f": 1.0 if fold else 0.0, **_wave(t, ((0.03, -7), (0.09, 14, 0.14), (0.25, 20, 0.12), (0.50, 11, 0.12), (0.72, -6)), RIPOSTE)}


_SLUNG = {"hips": (-1.0, 1.0, -1.0), "torso": -2.0, "head": 1.0, "cap_n": 1.0, "blade": (-15.0, -3.4, -98.0), "shrug_n": (-1.0, -0.4), "shrug_f": (-1.4, 0.2), "tasset_n": 3.0}
_SLUNG_IN = {**_SLUNG, "hips": (0.8, 1.2, 1.0), "torso": 3.0, "head": -2.0, "blade": (-13.6, -3.0, -104.0)}
_SHEAR = {"hips": (1.8, 1.2, 2.0), "torso": 8.0, "head": -4.0, "cap_n": 1.0, "blade": (12.8, -2.2, 58.0), "shrug_n": (2.4, 0.2), "shrug_f": (0.9, 0.0), "tasset_f": -7.0, "tasset_n": 4.0}
_SHORN = {**_SHEAR, "hips": (2.0, 1.6, 2.0), "torso": 9.0, "blade": (13.0, -0.4, 68.0)}
riposte = keyed([(0.0, {}, ""), (0.11, _SLUNG, "out"), (0.215, _SLUNG_IN, ""), (0.265, _SHEAR, "line"), (0.32, _SHORN, "out"), (0.47, _SHORN, ""), (0.64, _AWAY, ""), (0.78, _SET, "out"), (RIPOSTE, {}, "")], _riposte_loose)


# Scarlet Wave, 2 AP: she stays where she is, sinks with the sword trailing low behind her right hip, and rips it up across the front; the light flies on.
WAVE, WAVE_RUN, WAVE_STOP = 1.02, (0.20, 0.31, 0.60, 0.84), 520.0
WAVE_FOLD = (0.08, 0.262)


def _rip(t):
    fold = WAVE_FOLD[0] <= t < WAVE_FOLD[1]; q = t - 0.31; jar = math.sin(q * 70) * math.exp(-11 * q) if q > 0 else 0.0
    way = WAY(WAVE_STOP); b = road(t, *WAVE_RUN) * way; lim = lambda v: max(-8.5, min(8.0, v))
    fx, fu = _step(t, ((0.18, 0.30, 0.0, way + 2.6, 3.0), (0.62, 0.84, way + 2.6, 0.0, 2.0)))
    nx, nu = _step(t, ((0.24, 0.36, 0.0, way - 0.6, 1.2), (0.60, 0.80, way - 0.6, 0.0, 1.4)))
    wrist = _track(t, ((0.0, 0.0), (0.12, 1.0), (0.24, 1.0), (0.31, -0.8), (0.58, -0.8), (0.82, 0.0)))
    return {"foot_f": (lim(fx - b), -fu, -4.0 * fu), "foot_n": (min(1.5, lim(nx - b)), -nu, 7.0 * nu), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "blade": (0.4 * jar, -1.0 * jar, 2.2 * jar),
            "reach_f": 15.5 if fold else 0.0, "elbow_f": 1.0 if fold else 0.0, **_wave(t, ((0.04, -9), (0.22, 12, 0.08), (0.30, 20, 0.16), (0.62, 9), (0.86, -4)), WAVE)}


_TRAIL = {"hips": (-1.8, 2.4, -1.0), "torso": 4.0, "head": -4.0, "cap_n": 1.0, "blade": (-19.0, 5.6, 205.0), "shrug_n": (-0.8, 0.4), "shrug_f": (-1.6, 0.6), "tasset_n": 4.0, "tasset_f": -4.0}
_TRAIL_IN = {**_TRAIL, "hips": (-2.4, 3.0, -1.0), "torso": 5.0, "blade": (-20.4, 6.0, 198.0)}
_RIPPED = {"hips": (1.0, 0.2, 1.0), "torso": -2.0, "head": -1.0, "cap_n": 1.0, "blade": (11.0, -9.4, -2.0), "shrug_n": (2.0, -1.0), "shrug_f": (0.8, -0.8), "tasset_f": -4.0}
_RISEN = {**_RIPPED, "hips": (1.2, 0.0, 1.0), "torso": -4.0, "blade": (10.0, -11.6, -14.0)}
scarlet = keyed([(0.0, {}, ""), (0.15, _TRAIL, "out"), (0.245, _TRAIL_IN, ""), (0.31, _RIPPED, "line"), (0.38, _RISEN, "out"), (0.58, _RISEN, ""), (0.78, {"hips": (-0.2, 0.8, 0.0), "blade": (1.6, -1.6, -3.0)}, ""), (WAVE, {}, "")], _rip)


# Tendon Slice, 2 AP: a low dash to the enemy's feet, the sword trailing; one graze up from the stones, then the edge is hooked and dragged home as she
# springs away. The second cut is the blow (impactMs).
TENDON, TENDON_RUN, TENDON_STOP = 1.12, (0.06, 0.24, 0.60, 0.83), 230.0
TENDON_FOLD = (0.08, 0.232)


def _tendon_loose(t):
    fold = TENDON_FOLD[0] <= t < TENDON_FOLD[1]; q = t - 0.28; r = t - 0.575; jar = (math.sin(q * 90) * math.exp(-18 * q) if q > 0 else 0.0) + (1.5 * math.sin(r * 80) * math.exp(-13 * r) if r > 0 else 0.0)
    wrist = _track(t, ((0.0, 0.0), (0.12, 1.0), (0.22, 1.0), (0.28, -0.3), (0.42, 0.0), (0.84, 0.0)))
    return {**_dash_feet(t, TENDON_RUN, WAY(TENDON_STOP), (2.4, 0.2)), "hand_n": 24.0 * wrist, "hand_f": 24.0 * wrist, "blade": (-0.9 * jar, 0.4 * jar, 1.8 * jar),
            "reach_f": 15.5 if fold else 10.3 if TENDON_FOLD[1] <= t < 0.76 else 0.0, "elbow_f": 1.0 if fold else 0.0, **_wave(t, ((0.03, -8), (0.10, 16, 0.12), (0.28, 12), (0.54, -18), (0.62, 16, 0.12), (0.85, -6)), TENDON)}


_SKULK = {"hips": (-0.4, 2.4, 1.0), "torso": 9.0, "head": -7.0, "cap_n": 1.0, "blade": (-18.0, 7.4, 204.0), "shrug_n": (-0.4, 0.8), "shrug_f": (-1.4, 0.9), "tasset_n": 4.0, "tasset_f": -5.0}
_SKULK_IN = {**_SKULK, "hips": (1.0, 2.6, 2.0), "torso": 11.0, "head": -8.0, "blade": (-16.4, 7.8, 198.0)}
GROWN = 70 / 60   # build_valeria.REACH: poses are written for a 60 cell figure


def _solved(base): return solve({k: (v[0] * GROWN, v[1] * GROWN, *v[2:]) if isinstance(v, tuple) else v for k, v in base.items() if k != "blade"}).w


def reached(base, arm, blade=None, out=23.3):
    """`base` with her right arm held straight at `arm` degrees on the screen (0 = level toward the enemy, + = down) and the sword at `blade` degrees;
    no `blade` = the sword goes on in the arm's own line."""
    x, y, _ = _solved(base)["upper_n"]; a = math.radians(arm)
    return {**base, "blade": ((x + math.cos(a) * out - GX) / GROWN, (y + math.sin(a) * out - GY) / GROWN, (arm if blade is None else blade) + 49.9)}


def overhead(base, blade):
    """`base` with both hands over her head, where the pictures raise_n_up / raise_f_up end."""
    x, y, a = _solved(base)["torso"]; a = math.radians(a); u, v = HX - TX, HY - TY
    return {**base, "blade": ((x + u * math.cos(a) - v * math.sin(a) - GX) / GROWN, (y + u * math.sin(a) + v * math.cos(a) - GY) / GROWN, blade + 49.9)}


# the graze goes on up until the sword stands high over the enemy, then arm and sword come down together as one straight line
_RISE_IN = {"hips": (1.6, 1.8, 2.0), "torso": 7.0, "head": -4.0, "cap_n": 1.0, "shrug_n": (2.0, 0.3), "shrug_f": (0.8, 0.2), "tasset_f": -6.0, "tasset_n": 4.0}
_ALOFT = {"hips": (0.6, 0.0, 1.0), "torso": -4.0, "head": -1.0, "cap_n": 1.0, "shrug_n": (2.0, 0.0), "shrug_f": (0.6, 0.0), "tasset_f": -4.0}
_CHOP = {"hips": (2.0, 2.4, 2.0), "torso": 11.0, "head": -7.0, "cap_n": 1.0, "shrug_n": (2.4, 0.6), "shrug_f": (1.0, 0.5), "tasset_f": -7.0, "tasset_n": 4.0}


def _between(a, b, u):
    f = lambda p, q: tuple(m + (n - m) * u for m, n in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * u
    zero = lambda v: (0.0,) * len(v) if isinstance(v, tuple) else 0.0
    return {k: f(a.get(k, zero(b.get(k, 0.0))), b.get(k, zero(a.get(k, 0.0)))) for k in {**a, **b}}


_fall = lambda arm: reached(_between(_ALOFT, _CHOP, (arm + 24) / 66), arm)
TENDON_UP = (0.3085, 0.5085)   # the two raised arms show between these
tendon = keyed([(0.0, {}, ""), (0.12, _SKULK, "out"), (0.215, _SKULK_IN, ""), (0.25, reached(_RISE_IN, 46.0, 62.0), "in"), (0.275, reached(_RISE_IN, 14.0, 6.0), "line"),
                (0.30, reached(_between(_RISE_IN, _ALOFT, 0.6), -14.0, -34.0), "line"), (0.309, overhead(_ALOFT, -56.0), "line"), (0.345, overhead({**_ALOFT, "torso": -5.0}, -80.0), "out"),
                (0.45, overhead({**_ALOFT, "torso": -7.0}, -86.0), ""), (0.505, overhead(_ALOFT, -70.0), "in"), (0.5095, _fall(-24.0), "line"), (0.525, _fall(-14.0), "line"),
                (0.54, _fall(4.0), "line"), (0.553, _fall(23.0), "line"), (0.57, _fall(42.0), "line"), (0.67, reached({**_CHOP, "torso": 12.0}, 44.0), ""),
                (0.90, _SET, ""), (TENDON, {}, "")], _tendon_loose)


def lifted(up, a, b, start=0.0, end=0.0):
    """The swaps of a clip whose arms go over her head at the times `up` [(from, to), ...]; straight arms take the long left forearm from `a` to `b`."""
    def track(normal, high):
        k = [[0.0, normal[0]]] + ([[max(start, 0.02), normal[1]]] if normal[1] != normal[0] else [])
        for q, r in up: k += [[q, high], [r, normal[1]]]
        return k + ([[end, normal[0]]] if end and normal[1] != normal[0] else [])
    out = {n: track((n, n), n + "_none") for n in ("fore_n", "pauldron_n", "upper_f", "pauldron_f")}
    out.update({n: track((n, n), n + "_up") for n in ("raise_n", "raise_f")}); out["upper_n"] = track(("upper_n", "upper_n_w"), "upper_n_none"); out["torso"] = track(("torso", "torso_w"), "torso_up")
    fore = [[0.0, "fore_f"]] + ([[a, "fore_f_long"]] if a < up[0][0] else [])
    for q, r in up: fore += [[q, "fore_f_none"], [r, "fore_f_long"]]
    return {**out, "fore_f": fore + [[b, "fore_f"]]}


# Twin Fang, 3 AP: she runs in with the sword over her head, brings it down across the enemy and, before it is drawn back, whips the point up again on the
# other slant. The rising cut is the blow (impactMs).
FANG, FANG_RUN, FANG_STOP = 1.10, (0.06, 0.25, 0.68, 0.90), 234.0
FANG_UP, FANG_LONG = ((0.075, 0.2645), (0.5425, 0.66)), 0.78


def _fang_loose(t):
    q, r = t - 0.315, t - 0.535; jar = (math.sin(q * 90) * math.exp(-18 * q) if q > 0 else 0.0) + (1.3 * math.sin(r * 80) * math.exp(-14 * r) if r > 0 else 0.0)
    return {**_dash_feet(t, FANG_RUN, WAY(FANG_STOP), (2.4, 0.2)), "blade": (-0.6 * jar, 0.6 * jar, 1.8 * jar), "reach_f": 10.3 if 0.26 <= t < FANG_LONG else 0.0,
            **_wave(t, ((0.03, -6), (0.10, 16, 0.12), (0.30, -16), (0.36, 10), (0.52, 18, 0.12), (0.70, -10)), FANG)}


_LOFT = {**_ALOFT, "hips": (0.4, 0.8, 1.0), "torso": 2.0, "head": -4.0}
_LASH = {"hips": (2.2, 1.0, 2.0), "torso": 4.0, "head": -4.0, "cap_n": 1.0, "shrug_n": (2.4, -0.2), "shrug_f": (1.0, -0.2), "tasset_f": -6.0, "tasset_n": 3.0}
_lash = lambda arm: reached(_between(_ALOFT, _LASH, min(1.0, (arm + 24) / 50)), arm)
twin = keyed([(0.0, {}, ""), (0.074, {"hips": (0.0, 1.2, 0.0), "torso": 2.0, "blade": (-1.0, -5.0, -20.0)}, "in"), (0.079, overhead(_LOFT, -78.0), "line"), (0.15, overhead(_LOFT, -96.0), "out"), (0.245, overhead({**_LOFT, "torso": -2.0}, -100.0), ""),
              (0.262, overhead(_ALOFT, -72.0), "in"), (0.2655, _fall(-24.0), "line"), (0.28, _fall(-8.0), "line"), (0.295, _fall(16.0), "line"), (0.312, _fall(42.0), "line"), (0.40, reached({**_CHOP, "torso": 12.0}, 47.0), "out"),
              (0.475, reached({**_CHOP, "hips": (1.4, 3.0, 2.0), "torso": 13.0}, 50.0, 64.0), ""), (0.505, _lash(34.0), "in"), (0.52, _lash(10.0), "line"), (0.532, _lash(-10.0), "line"), (0.5415, _lash(-24.0), "line"),
              (0.5435, overhead(_ALOFT, -62.0), "line"), (0.58, overhead({**_ALOFT, "torso": -7.0}, -88.0), "out"), (0.655, overhead({**_ALOFT, "torso": -6.0}, -84.0), ""),
              (0.665, reached(_ALOFT, -22.0, -46.0), "line"), (0.86, _SET, ""), (FANG, {}, "")], _fang_loose)


# Iron Breaker, 3 AP: the hilt gripped over her head while the blade takes light, half a breath of stillness, then a lunge and one heavy chop straight
# down in front of her; the sword stays in the stones before she pulls it free.
IRON, IRON_RUN, IRON_STOP = 1.20, (0.33, 0.45, 0.82, 1.04), 234.0
IRON_UP, IRON_LONG = ((0.0855, 0.4685),), 0.94


def _iron_loose(t):
    r = t - 0.515; shiver = 0.35 * math.sin(t * 150) if 0.18 < t < 0.33 else 0.0; jar = 0.7 * math.sin(r * 76) * math.exp(-11 * r) if r > 0 else 0.0
    k = _track(t, ((0.0, 0.0), (0.468, 0.0), (0.512, 1.0), (0.79, 1.0), (0.89, 0.0))); feet = _dash_feet(t, IRON_RUN, WAY(IRON_STOP), (3.0, 0.2)); a, b = feet["foot_n"], feet["foot_f"]
    feet["foot_n"], feet["foot_f"] = (a[0] - 7.6 * k, a[1] + 2.2 * k, a[2] + 62.0 * k), (b[0] + 2.0 * k, b[1], b[2])
    cloth = _wave(t, ((0.04, -8), (0.20, 8), (0.36, 20, 0.12), (0.52, -20), (0.60, 14), (0.84, -8)), IRON)
    for n, v in (("hair_back", -8), ("hair_tips", -8), ("hair_a", -10), ("hair_b", -12), ("hair_c", -10), ("skirt_n", 14), ("skirt_tip", 16), ("skirt_up", 8), ("skirt_end", 30), ("skirt_c", 30), ("skirt_f", -52), ("skirt_fend", -34), ("tabard", -8), ("tabard_end", -10)):
        cloth[n] = cloth.get(n, 0.0) + v * k   # on one knee the cloth lies out along the floor
    return {**feet, "blade": (-0.5 * jar + shiver * 0.3, 0.7 * jar, 1.6 * jar + shiver), "reach_f": 10.3 if 0.46 <= t < IRON_LONG else 0.0,
            **cloth}


_HEAVE = {**_ALOFT, "hips": (-1.0, 1.6, -1.0), "torso": -5.0, "head": 1.0}
_DOWN = {"hips": (2.6, 18.8, 0.0), "torso": 38.0, "head": -26.0, "cap_n": 1.0, "shrug_n": (1.8, 1.6), "shrug_f": (1.4, 1.2), "tasset_n": 8.0, "tasset_f": -14.0}


def laid(base, slope, out=24.6, floor=78.2):
    """`base` with the whole sword down on the stones, sloping `slope` degrees from the hilt to the point, her right arm straight to it."""
    x, y, _ = _solved(base)["upper_n"]; a = math.radians(slope); gy = floor - LONG * math.sin(a); dy = min(out - 1.0, gy - y)
    return {**base, "blade": ((x + math.sqrt(out * out - dy * dy) - GX) / GROWN, (gy - GY) / GROWN, slope + 49.9)}


iron = keyed([(0.0, {}, ""), (0.084, {"hips": (0.0, 1.4, 0.0), "torso": 2.0, "blade": (-1.0, -5.0, -22.0)}, "in"), (0.088, overhead(_HEAVE, -72.0), "line"), (0.17, overhead(_HEAVE, -98.0), "out"),
              (0.33, overhead({**_HEAVE, "hips": (-1.6, 2.6, -1.0), "torso": -7.0}, -104.0), ""), (0.44, overhead(_ALOFT, -106.0), "in"), (0.467, overhead(_ALOFT, -74.0), "in"), (0.4695, reached(_ALOFT, -24.0), "line"),
              (0.483, reached(_between(_ALOFT, _DOWN, 0.28), 2.0), "line"), (0.497, reached(_between(_ALOFT, _DOWN, 0.66), 34.0), "line"), (0.512, laid(_DOWN, 7.0), "line"), (0.56, laid({**_DOWN, "hips": (2.6, 19.4, 0.0), "torso": 40.0}, 6.0), "out"),
              (0.78, laid({**_DOWN, "hips": (2.6, 19.0, 0.0)}, 6.0), ""), (0.90, {**_SET, "hips": (-0.4, 4.0, 0.0), "torso": 6.0, "blade": (-1.0, 4.0, 26.0)}, ""), (1.04, _SET, ""), (IRON, {}, "")], _iron_loose)


# Bleeding Barrage, 4 AP: she sinks back, shoots in and drives the stab home with her whole weight; tears the sword out to the hip and rips it round level; stretches
# up over her head and brings the third down so hard that the cut leaves the blade. Long gathers, strikes of two or three pictures, and a dead stop after each.
BARRAGE, BARRAGE_RUN, BARRAGE_STOP = 1.42, (0.115, 0.235, 1.05, 1.27), 272.0
BARRAGE_FOLD, BARRAGE_UP, BARRAGE_LONG = (0.395, 0.513), ((0.673, 0.8045),), 1.12


def _barrage_loose(t):
    jar = sum(k * math.sin((t - at) * 84) * math.exp(-17 * (t - at)) for at, k in ((0.25, 1.0), (0.54, 0.9), (0.85, 1.2)) if t > at)
    fold = BARRAGE_FOLD[0] <= t < BARRAGE_FOLD[1]; wrist = _track(t, ((0.36, 0.0), (0.43, 1.0), (0.50, 1.0), (0.53, 0.0)))
    return {**_dash_feet(t, BARRAGE_RUN, WAY(BARRAGE_STOP), (4.0, -1.4)), "blade": (-0.9 * jar, 0.4 * jar, 1.0 * jar), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist,
            "reach_f": 15.5 if fold else 10.3 if BARRAGE_FOLD[1] <= t < BARRAGE_LONG else 0.0, "elbow_f": 1.0 if fold else 0.0,
            **_wave(t, ((0.03, -8), (0.14, 22, 0.10), (0.25, -22), (0.42, 12), (0.53, -23), (0.69, 16), (0.84, -26), (1.07, 12, 0.10)), BARRAGE)}


def _line(base, arm): return reached(base, arm, arm + max(1.0, min(6.0, 1.0 + 0.13 * arm)))   # the arm as it is drawn slopes a little more than its bones: so the sword goes on in its line


_SINK = {**_AIM, "hips": (-3.0, 3.4, -2.0), "torso": -4.0, "head": 3.0, "blade": (-12.4, 1.6, 47.0)}
_LUNGE = {**_DRIVE_IN, "hips": (4.0, 4.6, 3.0), "torso": 12.0, "head": -8.0, "blade": (15.0, -0.2, 50.4), "tasset_f": -9.0}
_TORN = {**_DRAWN, "hips": (-1.6, 3.4, -1.0), "torso": 0.0, "head": 1.0, "blade": (-21.6, 8.0, 217.0)}
_RIP = {"hips": (3.4, 5.4, 3.0), "torso": 12.0, "head": -8.0, "cap_n": 1.0, "shrug_n": (2.6, 0.6), "shrug_f": (1.0, 0.5), "tasset_f": -9.0, "tasset_n": 5.0}
_STRETCH = {**_ALOFT, "hips": (-1.0, -0.8, -1.0), "torso": -9.0, "head": 2.0}
_CRUSH = {**_CHOP, "hips": (3.6, 6.4, 3.0), "torso": 17.0, "head": -12.0, "tasset_f": -10.0, "tasset_n": 6.0}
_hew = lambda arm: _line(_between(_ALOFT, _CRUSH, (arm + 24) / 64), arm)
barrage = keyed([(0.0, {}, ""), (0.075, _SINK, "out"), (0.13, {**_SINK, "hips": (-3.4, 3.8, -2.0), "torso": -5.0}, ""), (0.205, {**_AIM, "hips": (1.6, 3.4, 2.0), "torso": 6.0, "head": -5.0, "blade": (-9.4, 1.6, 48.6)}, ""),
                 (0.238, _LUNGE, "in"), (0.27, {**_LUNGE, "torso": 13.0}, "out"), (0.365, {**_LUNGE, "torso": 13.0}, ""),
                 (0.42, _TORN, "out"), (0.505, {**_TORN, "hips": (-2.0, 4.0, -1.0), "torso": -1.0}, ""), (0.532, _line(_RIP, 12.0), "in"), (0.565, _line({**_RIP, "torso": 13.5}, 6.0), "out"), (0.63, _line({**_RIP, "torso": 13.5}, 5.0), ""),
                 (0.655, _lash(-4.0), "in"), (0.672, _lash(-24.0), "line"), (0.674, overhead(_ALOFT, -62.0), "line"), (0.71, overhead(_STRETCH, -98.0), "out"),
                 (0.785, overhead({**_STRETCH, "torso": -10.0}, -106.0), ""), (0.803, overhead(_ALOFT, -72.0), "in"), (0.805, _hew(-24.0), "line"), (0.818, _hew(-4.0), "line"), (0.829, _hew(18.0), "line"), (0.84, _hew(40.0), "line"),
                 (1.02, _line({**_CRUSH, "hips": (3.6, 6.8, 3.0), "torso": 18.0}, 41.0), "out"), (1.22, _SET, ""), (BARRAGE, {}, "")], _barrage_loose)


# Crimson Lance, 4 AP: on the spot. The sword is drawn back level at the hip and drinks light; then her whole body goes behind one thrust that sends the light off the
# point as a lance. She holds it there against the kick until it bursts at the enemy's back.
LANCE, LANCE_RUN, LANCE_STOP = 1.24, (0.385, 0.435, 0.90, 1.08), 512.0


def _lance_loose(t):
    r, q = t - 0.44, t - 0.72; grow = _track(t, ((0.12, 0.0), (0.36, 1.0), (0.40, 0.0))); strain = _track(t, ((0.46, 0.0), (0.50, 1.0), (0.70, 1.3), (0.74, 0.0)))
    jar = (1.4 * math.sin(r * 84) * math.exp(-15 * r) if r > 0 else 0.0) + (1.2 * math.sin(q * 78) * math.exp(-13 * q) if q > 0 else 0.0); shake = 0.45 * grow * math.sin(t * 150) + 0.40 * strain * math.sin(t * 170)
    return {**_dash_feet(t, LANCE_RUN, WAY(LANCE_STOP), (4.0, -3.4)), "blade": (-1.3 * jar + 0.5 * shake, 0.3 * jar, 0.9 * jar + shake), "torso": -0.8 * jar,
            **_wave(t, ((0.03, -8), (0.14, 9, 0.18), (0.42, 26, 0.24), (0.73, 20, 0.10), (0.93, -9)), LANCE)}


_CHARGE = {**_AIM, "hips": (-3.4, 4.2, -2.0), "torso": -3.0, "head": 2.0, "blade": (-14.0, 3.6, 49.0)}
_CAST = {**_LUNGE, "hips": (3.0, 4.4, 3.0), "torso": 13.0, "head": -9.0, "blade": (14.6, -0.6, 50.2)}
lance = keyed([(0.0, {}, ""), (0.11, _CHARGE, "out"), (0.36, {**_CHARGE, "hips": (-4.2, 5.0, -3.0), "torso": -5.0, "blade": (-15.4, 4.2, 48.6)}, ""), (0.40, {**_CHARGE, "hips": (-4.4, 5.2, -3.0), "torso": -5.5, "blade": (-15.8, 4.4, 48.6)}, ""),
               (0.434, _CAST, "in"), (0.48, {**_CAST, "hips": (2.0, 4.6, 2.0), "torso": 11.0, "blade": (13.4, -0.8, 49.8)}, "out"), (0.70, {**_CAST, "hips": (2.6, 4.6, 3.0), "torso": 12.5}, ""),
               (0.75, {**_CAST, "hips": (1.0, 3.6, 1.0), "torso": 8.0, "blade": (11.4, -1.6, 46.0)}, "out"), (0.88, {**_CAST, "hips": (1.0, 3.2, 1.0), "torso": 7.0, "blade": (10.8, -1.0, 50.0)}, ""), (1.06, _SET, ""), (LANCE, {}, "")], _lance_loose)


# Blood Harvest, 5 AP: up against the enemy one wide cut from over her head to the stones, the sword laid out past him like a scythe, then hauled back to her hip
# through his body as she springs away. At home the red light she has reaped comes to the raised blade.
REAP, REAP_RUN, REAP_STOP = 1.50, (0.07, 0.25, 0.655, 0.85), 240.0
REAP_UP, REAP_LONG = ((0.0855, 0.3645),), 0.612


def _reap_loose(t):
    r, q = t - 0.41, t - 0.632; jar = (1.2 * math.sin(r * 84) * math.exp(-17 * r) if r > 0 else 0.0) + (0.9 * math.sin(q * 80) * math.exp(-16 * q) if q > 0 else 0.0)
    return {**_dash_feet(t, REAP_RUN, WAY(REAP_STOP), (3.4, -1.2)), "blade": (-0.6 * jar, 0.4 * jar, 1.0 * jar), "reach_f": 10.3 if 0.36 <= t < REAP_LONG else 0.0,
            **_wave(t, ((0.03, -7), (0.10, 20, 0.14), (0.26, -14), (0.40, -24), (0.52, 14), (0.63, 26, 0.14), (0.84, -12), (1.00, 10, 0.26)), REAP)}


_HAUL = {**_AIM, "hips": (-3.4, 4.0, -3.0), "torso": -9.0, "head": 6.0, "blade": (-14.6, 4.0, 45.0), "tasset_n": 5.0}
_SCYTHE = {**_RIP, "hips": (4.2, 5.8, 3.0), "torso": 15.0, "head": -10.0}
_GLEAM = {"hips": (0.0, 0.4, 0.0), "torso": -2.0, "head": -2.0, "blade": (-0.6, -4.4, -18.0), "shrug_n": (-0.2, -0.8), "shrug_f": (0.0, -0.8)}
reap = keyed([(0.0, {}, ""), (0.084, {"hips": (0.0, 1.6, 0.0), "torso": 2.0, "blade": (-1.0, -5.0, -20.0)}, "in"), (0.087, overhead(_LOFT, -74.0), "line"), (0.16, overhead(_LOFT, -100.0), "out"), (0.25, overhead(_STRETCH, -104.0), ""),
              (0.335, overhead({**_STRETCH, "torso": -11.0}, -110.0), ""), (0.363, overhead(_ALOFT, -72.0), "in"), (0.365, _hew(-24.0), "line"), (0.378, _hew(-4.0), "line"), (0.389, _hew(18.0), "line"), (0.40, _hew(40.0), "line"),
              (0.49, _line({**_CRUSH, "hips": (3.6, 6.8, 3.0), "torso": 18.0}, 41.0), "out"), (0.545, _line(_SCYTHE, 12.0), ""), (0.60, _line({**_SCYTHE, "hips": (4.8, 6.0, 3.0)}, 9.0), "out"),
              (0.632, _HAUL, "in"), (0.68, {**_HAUL, "hips": (-3.8, 4.0, -3.0), "torso": -8.0, "blade": (-15.4, 4.6, 44.0)}, "out"), (0.76, {**_HAUL, "hips": (-1.6, 3.0, -1.0), "torso": -2.0, "head": 0.0, "blade": (-9.0, 3.0, 38.0)}, ""),
              (0.88, _SET, ""), (1.00, _GLEAM, "out"), (1.25, {**_GLEAM, "hips": (0.0, 0.2, 0.0), "torso": -2.6}, ""), (REAP, {}, "")], _reap_loose)


# Guillotine Edge, 5 AP: close in, a deep crouch, then straight up off the ground before the enemy, sword over her head; she hangs there while the edge catches fire,
# and comes down with everything, on one knee, the whole blade on the stones.
GUILL, GUILL_RUN, GUILL_STOP = 1.46, (0.06, 0.22, 1.08, 1.29), 240.0
GUILL_UP, GUILL_LONG, GUILL_HIGH = ((0.2655, 0.6325),), 1.16, 22.0 / GROWN


def _soar(t):
    """How high she is over the stones: off at 0.315, a long hang at the top, then down faster than she went up."""
    if t <= 0.315 or t >= 0.672: return 0.0
    if t < 0.47: u = (t - 0.315) / 0.155; return GUILL_HIGH * (1 - (1 - u) ** 2.4)
    if t < 0.60: return GUILL_HIGH * (1 + 0.05 * math.sin(math.pi * (t - 0.47) / 0.13))
    return GUILL_HIGH * (1 - ((t - 0.60) / 0.072) ** 1.7)


def _guill_loose(t):
    r = t - 0.676; jar = 0.7 * math.sin(r * 76) * math.exp(-11 * r) if r > 0 else 0.0; up = _soar(t); a = up / GUILL_HIGH; k = _track(t, ((0.0, 0.0), (0.636, 0.0), (0.672, 1.0), (1.03, 1.0), (1.14, 0.0)))
    feet = _dash_feet(t, GUILL_RUN, WAY(GUILL_STOP), (3.0, 0.2)); n, f = feet["foot_n"], feet["foot_f"]
    feet["foot_n"] = (n[0] - 7.6 * k - 3.0 * a, n[1] + 2.2 * k - up - 7.5 * a, n[2] + 62.0 * k + 48.0 * a); feet["foot_f"] = (f[0] + 2.0 * k - 5.0 * a, f[1] - up + 1.5 * a, f[2] + 30.0 * a)   # in the air the left leg hangs straight, the right one is drawn up behind
    cloth = _wave(t, ((0.03, -6), (0.09, 17, 0.12), (0.24, -12), (0.33, -26, 0.10), (0.62, 30, 0.05), (0.68, -24), (0.78, 13), (1.10, -9)), GUILL); shiver = 0.4 * math.sin(t * 150) if 0.46 < t < 0.60 else 0.0
    for m, v in (("hair_back", -8), ("hair_tips", -8), ("hair_a", -10), ("hair_b", -12), ("hair_c", -10), ("skirt_n", 14), ("skirt_tip", 16), ("skirt_up", 8), ("skirt_end", 30), ("skirt_c", 30), ("skirt_f", -52), ("skirt_fend", -34), ("tabard", -8), ("tabard_end", -10)):
        cloth[m] = cloth.get(m, 0.0) + v * k
    return {**feet, "hips": (0.0, -up, 0.0), "blade": (-0.5 * jar, 0.7 * jar - up, 1.6 * jar + shiver), "reach_f": 10.3 if 0.632 <= t < GUILL_LONG else 0.0, **cloth}


_CROUCH = {**_ALOFT, "hips": (-0.6, 7.6, 0.0), "torso": 9.0, "head": -7.0}
_SPRING = {**_ALOFT, "hips": (0.6, -1.4, 1.0), "torso": -6.0, "head": -2.0}
_HANGING = {**_ALOFT, "hips": (-0.6, 0.0, -2.0), "torso": -12.0, "head": 5.0}
guill = keyed([(0.0, {}, ""), (0.08, _SKULK, "out"), (0.20, {**_SKULK, "hips": (1.0, 3.0, 2.0), "torso": 10.0, "blade": (-1.0, 4.0, 30.0)}, ""), (0.264, {"hips": (0.0, 5.6, 0.0), "torso": 6.0, "head": -5.0, "blade": (-1.0, -1.0, -20.0)}, "in"),
               (0.267, overhead(_CROUCH, -74.0), "line"), (0.312, overhead({**_CROUCH, "hips": (-0.8, 8.6, 0.0), "torso": 10.0}, -80.0), "out"), (0.36, overhead(_SPRING, -84.0), "out"), (0.47, overhead(_HANGING, -106.0), ""),
               (0.60, overhead({**_HANGING, "torso": -14.0}, -118.0), ""), (0.631, overhead(_ALOFT, -72.0), "in"), (0.633, reached(_ALOFT, -24.0), "line"), (0.645, reached(_between(_ALOFT, _DOWN, 0.25), 4.0), "line"),
               (0.658, reached(_between(_ALOFT, _DOWN, 0.66), 36.0), "line"), (0.672, laid(_DOWN, 7.0), "line"), (0.73, laid({**_DOWN, "hips": (2.6, 19.4, 0.0), "torso": 41.0}, 6.0), "out"),
               (1.02, laid({**_DOWN, "hips": (2.6, 19.0, 0.0)}, 6.0), ""), (1.15, {**_SET, "hips": (-0.4, 4.0, 0.0), "torso": 6.0, "blade": (-1.0, 4.0, 26.0)}, ""), (1.29, _SET, ""), (GUILL, {}, "")], _guill_loose)


# The counter from the air (the owner, 2026-12-25): a leaping dodge ended the combo, so she answers from above, moved like Guillotine Edge. The clip starts at the press; AirCounter
# carries her (up to 0.20 s, down 0.475-0.54): the sword goes over her head as she rises, she hangs looking down at the enemy, arches back and falls into one straight chop, the
# blow at 0.56; deep on the front foot, then home on the counter's own steps (AIR_LATE after it).
AIR, AIR_LATE, AIR_UP, AIR_LONG = 1.12, 0.33, ((0.0485, 0.5065),), 0.91
AIR_KNEEL = (0.549, 0.86)   # the pictures of the kneeling legs
_LOOK = {**_ALOFT, "hips": (0.4, 0.0, 6.0), "torso": 5.0, "head": 7.0}


def _air_loose(t):
    a = _smooth(t, 0.02, 0.17) * (1 - _smooth(t, 0.47, 0.55)); q = max(0.0, t - 0.56); jar = 0.7 * math.sin(q * 76) * math.exp(-11 * q); k = _track(t, ((0.0, 0.0), (0.52, 0.0), (0.556, 1.0), (0.79, 1.0), (0.89, 0.0)))
    on = _smooth(t, 0.47, 0.55); late = _counter_loose(max(0.28, t - AIR_LATE)); n, f = late["foot_n"], late["foot_f"]
    cloth = _wave(t, ((0.02, -26, 0.10), (0.48, 28, 0.05), (0.56, -24), (0.66, 13), (0.86, 11, 0.12), (1.05, -5)), AIR)
    for m, v in (("hair_back", -8), ("hair_tips", -8), ("hair_a", -10), ("hair_b", -12), ("hair_c", -10), ("skirt_n", 14), ("skirt_tip", 16), ("skirt_up", 8), ("skirt_end", 30), ("skirt_c", 30), ("skirt_f", -52), ("skirt_fend", -34), ("tabard", -8), ("tabard_end", -10)):
        cloth[m] = cloth.get(m, 0.0) + v * k   # as in Guillotine Edge
    return {"foot_n": (n[0] * on - 3.4 * a - 7.6 * k, n[1] * on - 7.8 * a + 2.2 * k, n[2] * on + 50.0 * a + 62.0 * k), "foot_f": (f[0] * on - 4.6 * a + 1.4 * k, f[1] * on + 1.2 * a, f[2] * on + 28.0 * a),   # in the air the left leg hangs straight, the right one is drawn up behind
            "blade": (-0.5 * jar, 0.7 * jar, 1.6 * jar), "reach_f": 10.3 if 0.506 <= t < AIR_LONG else 0.0, **cloth}


# she lands on one knee, the whole blade on the stones (the owner: "Đáp quỳ một gối")
counter_air = keyed([(0.0, {}, ""), (0.045, {"hips": (0.0, 1.2, 0.0), "torso": 2.0, "blade": (-1.0, -5.0, -20.0)}, "in"), (0.049, overhead(_SPRING, -70.0), "line"), (0.13, overhead(_SPRING, -112.0), "out"),
                     (0.26, overhead(_LOOK, -134.0), ""), (0.35, overhead(_LOOK, -140.0), ""), (0.46, overhead({**_HANGING, "torso": -14.0}, -158.0), ""), (0.505, overhead(_ALOFT, -72.0), "in"),
                     (0.507, reached(_ALOFT, -24.0), "line"), (0.522, reached(_between(_ALOFT, _DOWN, 0.22), 2.0), "line"), (0.539, reached(_between(_ALOFT, _DOWN, 0.62), 34.0), "line"),
                     (0.556, laid(_DOWN, 7.0), "line"), (0.61, laid({**_DOWN, "hips": (2.6, 19.4, 0.0), "torso": 41.0}, 6.0), "out"), (0.78, laid({**_DOWN, "hips": (2.6, 19.0, 0.0)}, 6.0), ""),
                     (0.90, {**_SET, "hips": (-0.4, 4.0, 0.0), "torso": 6.0, "blade": (-1.0, 4.0, 26.0)}, ""), (1.02, _SET, ""), (AIR, {}, "")], _air_loose)


# Scarlet Storm, 6 AP: she shoots in and never lets go: two stabs, one high and one low; sinks and tears the sword up through the enemy until it stands over her head;
# lets it fall behind her hip, where it drinks light, and rips it round level so hard that the ring leaves the blade.
STORM, STORM_RUN, STORM_STOP = 1.35, (0.08, 0.195, 0.98, 1.2), 266.0
STORM_FOLDS, STORM_UP, STORM_LONG = ((0.394, 0.482), (0.651, 0.747)), ((0.538, 0.651),), 1.04


def _storm_loose(t):
    jar = sum(k * math.sin((t - at) * 84) * math.exp(-17 * (t - at)) for at, k in ((0.205, 0.9), (0.315, 1.0), (0.525, 0.9), (0.78, 1.3)) if t > at)
    fold = any(a <= t < b for a, b in STORM_FOLDS); wrist = _track(t, ((0.3737, 0.0), (0.4143, 1.0), (0.47, 1.0), (0.5, 0.0), (0.65, 0.0), (0.6916, 1.0), (0.74, 1.0), (0.765, 0.0)))
    return {**_dash_feet(t, STORM_RUN, WAY(STORM_STOP), (4.0, -1.0)), "blade": (-0.9 * jar, 0.4 * jar, 1.0 * jar), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist,
            "reach_f": 15.5 if fold else 10.3 if 0.482 <= t < STORM_LONG else 0.0, "elbow_f": 1.0 if fold else 0.0,
            **_wave(t, ((0.03, -8), (0.11, 22, 0.10), (0.205, -18), (0.2737, 10), (0.315, -16), (0.4075, 12), (0.51, 44, 0.07), (0.6069, 14), (0.6779, -14), (0.77, -28), (1.01, 14, 0.10)), STORM)}


_STAB_HI = {**_LUNGE, "blade": (15.0, -2.8, 48.8)}
_STAB_LO = {**_LUNGE, "hips": (5.0, 5.6, 3.0), "torso": 14.0, "head": -9.0, "blade": (15.6, 2.4, 52.0)}
_COIL = {**_SKULK_IN, "hips": (-0.6, 6.4, 1.0), "torso": 10.0, "blade": (-17.0, 7.0, 206.0)}
_BANNER = {**_ALOFT, "hips": (1.6, -1.6, 1.0), "torso": -9.0, "head": 2.0}
storm = keyed([(0., {}, ""), (0.06, _SINK, "out"), (0.09, {**_SINK, "torso": -5.0}, ""), (0.165, {**_AIM, "hips": (1.6, 3.4, 2.0), "torso": 6.0, "head": -5.0, "blade": (-9.4, -0.6, 47.6)}, ""),
               (0.197, _STAB_HI, "in"), (0.225, {**_STAB_HI, "torso": 13.0}, "out"), (0.2465, {**_STAB_HI, "torso": 13.0}, ""), (0.277, {**_AIM, "hips": (-1.0, 4.4, 0.0), "torso": 1.0, "head": -1.0, "blade": (-11.6, 2.4, 50.0)}, "out"),
               (0.29, {**_AIM, "hips": (-1.0, 4.6, 0.0), "torso": 1.0, "head": -1.0, "blade": (-12.0, 2.6, 50.0)}, ""), (0.314, _STAB_LO, "in"), (0.345, {**_STAB_LO, "torso": 15.0}, "out"), (0.3737, {**_STAB_LO, "torso": 15.0}, ""),
               (0.4176, _COIL, "out"), (0.465, {**_COIL, "hips": (-1.0, 7.2, 1.0), "torso": 11.0}, ""), (0.488, reached({**_RISE_IN, "hips": (2.4, 4.6, 2.0)}, 46.0, 62.0), "in"), (0.508, reached({**_RISE_IN, "hips": (2.2, 2.4, 2.0)}, 14.0, 6.0), "line"),
               (0.53, reached(_between(_RISE_IN, _ALOFT, 0.6), -14.0, -34.0), "line"), (0.539, overhead(_ALOFT, -56.0), "line"), (0.578, overhead(_BANNER, -88.0), "out"), (0.6258, overhead({**_BANNER, "torso": -10.0}, -93.0), ""),
               (0.65, overhead({**_ALOFT, "hips": (0.0, 1.0, 0.0)}, -124.0), "in"), (0.652, {**_TORN, "hips": (-0.8, 1.8, 0.0), "blade": (-15.0, -2.0, 252.0)}, "line"), (0.6882, {**_TORN, "hips": (-2.0, 5.0, -1.0)}, "out"),
               (0.738, {**_TORN, "hips": (-2.8, 6.0, -1.0), "torso": -2.0, "blade": (-22.2, 7.6, 215.0)}, ""), (0.764, _line({**_RIP, "hips": (4.6, 6.4, 3.0)}, 12.0), "in"), (0.795, _line({**_RIP, "hips": (4.6, 6.4, 3.0), "torso": 14.0}, 6.0), "out"),
               (0.9557, _line({**_RIP, "hips": (4.4, 6.4, 3.0), "torso": 14.0}, 5.0), ""), (1.15, _SET, ""), (STORM, {}, "")], _storm_loose)


# Veyr's Judgment, 7 AP: on the spot she draws the sword behind her hip until it flashes red and gold; one shot forward ends in the level cut; half a step back
# with the second, from over her head; then home, the sword upright before her, and only there do the cuts go off.
JUDGE, JUDGE_RUN, JUDGE_STOP = 1.66, (0.335, 0.408, 0.85, 1.01), 266.0
JUDGE_FOLD, JUDGE_UP, JUDGE_LONG, JUDGE_AT = (0.08, 0.385), ((0.549, 0.6585),), 0.90, 1.20


def _judge_loose(t):
    jar = sum(k * math.sin((t - at) * 84) * math.exp(-17 * (t - at)) for at, k in ((0.42, 1.1), (0.70, 1.1)) if t > at); fold = JUDGE_FOLD[0] <= t < JUDGE_FOLD[1]
    wrist = _track(t, ((0.0, 0.0), (0.10, 1.0), (0.37, 1.0), (0.405, 0.0))); k = _track(t, ((0.0, 0.0), (0.565, 0.0), (0.64, 1.0), (0.87, 1.0), (0.98, 0.0))); hop = 1.8 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.565) / 0.075))); back = -5.5 * k
    feet = _dash_feet(t, JUDGE_RUN, WAY(JUDGE_STOP), (4.0, -1.0)); feet = {n: (v[0] + back, v[1] - hop, *v[2:]) for n, v in feet.items()}
    return {**feet, "hips": (back, -hop, 0.0), "blade": (back - 0.9 * jar, 0.4 * jar - hop, 1.0 * jar), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "reach_f": 15.5 if fold else 10.3 if JUDGE_FOLD[1] <= t < JUDGE_LONG else 0.0, "elbow_f": 1.0 if fold else 0.0,
            **_wave(t, ((0.04, -9), (0.16, 7, 0.14), (0.34, 26, 0.09), (0.42, -26), (0.57, -14), (0.69, -24), (0.88, 16, 0.10), (1.05, -8), (1.215, 26, 0.16)), JUDGE)}


_WAIT = {**_TORN, "hips": (-2.6, 5.6, -1.0), "torso": 2.0, "head": -1.0, "blade": (-21.6, 8.0, 214.0)}
_VERDICT = {"hips": (0.0, -0.4, 0.0), "torso": -2.0, "head": 2.0, "blade": (-2.0, -3.0, -40.0), "shrug_n": (0.0, -0.4), "shrug_f": (0.0, -0.4)}
judge = keyed([(0.0, {}, ""), (0.13, _WAIT, "out"), (0.325, {**_WAIT, "hips": (-3.2, 6.4, -1.0), "torso": 0.0, "head": 0.0, "blade": (-22.4, 7.6, 212.0)}, ""), (0.378, {**_TORN, "hips": (2.0, 4.6, 3.0), "torso": 9.0, "head": -6.0}, "in"),
               (0.404, _line({**_RIP, "hips": (4.6, 6.4, 3.0)}, 12.0), "in"), (0.435, _line({**_RIP, "hips": (4.6, 6.4, 3.0), "torso": 14.0}, 6.0), "out"), (0.505, _line({**_RIP, "hips": (4.6, 6.4, 3.0), "torso": 14.0}, 5.0), ""),
               (0.532, _lash(-4.0), "in"), (0.548, _lash(-24.0), "line"), (0.550, overhead(_ALOFT, -62.0), "line"), (0.595, overhead(_STRETCH, -98.0), "out"), (0.638, overhead({**_STRETCH, "torso": -10.0}, -106.0), ""),
               (0.657, overhead(_ALOFT, -72.0), "in"), (0.659, _hew(-24.0), "line"), (0.672, _hew(-4.0), "line"), (0.683, _hew(18.0), "line"), (0.694, _hew(40.0), "line"), (0.83, _line({**_CRUSH, "hips": (3.6, 6.8, 3.0), "torso": 18.0}, 41.0), "out"),
               (0.99, _SET, ""), (1.10, _VERDICT, "out"), (1.18, {**_VERDICT, "blade": (-2.0, -3.4, -40.0)}, ""), (1.215, {**_VERDICT, "hips": (0.0, 0.6, 0.0), "blade": (-2.0, -1.8, -40.0)}, "in"), (1.47, _VERDICT, ""), (JUDGE, {}, "")], _judge_loose)


# Sovereign Execution, the ultimate: she sinks and shoots through on one level line; tears the sword up until it stands over her head; goes up after it and brings the
# sky down with it; then far back home, the point set lightly into the air and jerked aside: every Mark on the enemy goes off.
REIGN, REIGN_RUN, REIGN_STOP = 4.02, (0.375, 0.445, 1.66, 1.88), 254.0
REIGN_FOLDS, REIGN_UP, REIGN_LONG, REIGN_AT, REIGN_LAG = ((0.605, 0.727), (3.229, 3.84)), ((0.783, 1.3125), (1.9515, 2.6615)), ((0.727, 1.86), (2.6615, 3.06)), 3.24, 0.68   # LAG: the leap is Guillotine Edge's, that much later


def _reign_loose(t):
    g = t - REIGN_LAG; r = g - 0.676; jar = (0.7 * math.sin(r * 76) * math.exp(-11 * r) if r > 0 else 0.0) + sum(k * math.sin((t - at) * 84) * math.exp(-17 * (t - at)) for at, k in ((0.45, 1.2), (0.77, 0.9), (2.755, 2.0), (3.245, 1.3)) if t > at) + (0.9 * math.sin(t * 150) * (t - 2.0) / 0.6 if 2.0 < t < 2.62 else 0.0)
    up = 0.8 * _soar(g); a = up / GUILL_HIGH; k = _track(g, ((0.0, 0.0), (0.636, 0.0), (0.672, 1.0), (0.98, 1.0), (1.12, 0.0), (1.995, 0.0), (2.065, 1.0), (2.29, 1.0), (2.40, 0.0))); fold = any(q <= t < w for q, w in REIGN_FOLDS)
    wrist = _track(t, ((0.57, 0.0), (0.63, 1.0), (0.71, 1.0), (0.745, 0.0), (3.21, 0.0), (3.245, 1.0), (3.74, 1.0), (3.88, 0.0)))
    feet = _dash_feet(t, REIGN_RUN, WAY(REIGN_STOP), (4.0, -1.0)); n, f = feet["foot_n"], feet["foot_f"]
    feet["foot_n"] = (n[0] - 7.0 * k - 3.0 * a, n[1] + 2.8 * k - up - 7.5 * a, n[2] + 62.0 * k + 48.0 * a); feet["foot_f"] = (f[0] + 1.0 * k - 5.0 * a, f[1] - up + 1.5 * a, f[2] + 30.0 * a)
    cloth = _wave(t, ((0.05, -9), (0.20, 8, 0.14), (0.38, 28, 0.09), (0.45, -26), (0.63, 12), (0.755, 46, 0.07), (0.92, -12), (1.01, -26, 0.10), (1.30, 30, 0.05), (1.36, -24), (1.48, 12), (1.70, 20, 0.12), (1.93, -12), (2.04, 26, 0.16), (2.22, 24, 0.16), (2.40, 28, 0.16), (2.56, 24, 0.12), (2.73, -34), (2.90, 16), (3.23, -30), (3.40, 14)), REIGN)
    for m, v in (("hair_back", -8), ("hair_tips", -8), ("hair_a", -10), ("hair_b", -12), ("hair_c", -10), ("skirt_n", 14), ("skirt_tip", 16), ("skirt_up", 8), ("skirt_end", 30), ("skirt_c", 30), ("skirt_f", -52), ("skirt_fend", -34), ("tabard", -8), ("tabard_end", -10)):
        cloth[m] = cloth.get(m, 0.0) + v * k
    return {**feet, "hips": (0.0, -up, 0.0), "blade": (-0.9 * jar, 0.5 * jar - up, 1.1 * jar), "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "reach_f": 15.5 if fold else 10.3 if any(q <= t < w for q, w in REIGN_LONG) else 0.0, "elbow_f": 1.0 if fold else 0.0, **cloth}


_BROOD = {**_SINK, "hips": (-3.4, 6.0, -2.0), "torso": 4.0, "head": -3.0, "blade": (-13.0, 3.6, 48.0)}
_BOW = {**_ALOFT, "hips": (1.8, 0.4, 2.0), "torso": -14.0, "head": 5.0}
_SET_IN = {**_AIM, "hips": (0.6, 1.2, 1.0), "torso": 2.0, "head": -2.0, "blade": (5.0, -2.4, 47.0)}
_g = lambda t: round(t + REIGN_LAG, 4)
reign = keyed([(0.0, {}, ""), (0.16, _BROOD, "out"), (0.36, {**_BROOD, "hips": (-4.0, 7.0, -2.0), "torso": 3.0, "blade": (-14.0, 4.0, 48.4)}, ""), (0.415, {**_AIM, "hips": (1.6, 4.2, 2.0), "torso": 7.0, "head": -5.0, "blade": (-9.4, 1.2, 48.6)}, "in"),
               (0.447, _LUNGE, "in"), (0.48, {**_LUNGE, "hips": (5.0, 5.6, 3.0), "torso": 14.0, "head": -9.0}, "out"), (0.565, {**_LUNGE, "hips": (5.0, 5.6, 3.0), "torso": 14.0, "head": -9.0}, ""),
               (0.64, _COIL, "out"), (0.71, {**_COIL, "hips": (-1.0, 7.2, 1.0), "torso": 11.0}, ""), (0.733, reached({**_RISE_IN, "hips": (2.4, 4.6, 2.0)}, 46.0, 62.0), "in"), (0.753, reached({**_RISE_IN, "hips": (2.2, 2.4, 2.0)}, 14.0, 6.0), "line"),
               (0.775, reached(_between(_RISE_IN, _ALOFT, 0.6), -14.0, -34.0), "line"), (0.784, overhead(_ALOFT, -56.0), "line"), (0.823, overhead(_BANNER, -88.0), "out"), (0.915, overhead({**_BANNER, "torso": -10.0}, -92.0), ""),
               (0.985, overhead({**_CROUCH, "hips": (-0.8, 8.6, 0.0), "torso": 10.0}, -80.0), ""), (_g(0.36), overhead(_SPRING, -84.0), "out"), (_g(0.47), overhead(_HANGING, -106.0), ""),
               (_g(0.60), overhead({**_HANGING, "torso": -14.0}, -118.0), ""), (_g(0.631), overhead(_ALOFT, -72.0), "in"), (_g(0.633), reached(_ALOFT, -24.0), "line"), (_g(0.645), reached(_between(_ALOFT, _DOWN, 0.25), 4.0), "line"),
               (_g(0.658), reached(_between(_ALOFT, _DOWN, 0.66), 36.0), "line"), (_g(0.672), laid(_DOWN, 7.0), "line"), (_g(0.73), laid({**_DOWN, "hips": (2.6, 19.4, 0.0), "torso": 41.0}, 6.0), "out"), (_g(0.96), laid({**_DOWN, "hips": (2.6, 19.0, 0.0)}, 6.0), ""),
               (1.75, {**_SET, "hips": (-0.6, 4.4, 0.0), "torso": 5.0, "blade": (-1.0, 4.0, 22.0)}, ""), (1.89, {**_SET, "hips": (-0.6, 3.0, 0.0)}, ""), (1.95, {"hips": (0.0, 1.8, 0.0), "torso": 2.0, "blade": (-1.0, -5.0, -20.0)}, "in"),
               (1.953, overhead(_LOFT, -74.0), "line"), (2.06, overhead(_STRETCH, -90.0), "out"), (2.32, overhead(_BOW, -106.0), ""), (2.55, overhead({**_BOW, "hips": (2.6, 1.6, 2.0), "torso": -18.0, "head": 7.0}, -118.0), ""), (2.615, overhead({**_BOW, "hips": (2.8, 2.0, 2.0), "torso": -19.0, "head": 7.0}, -121.0), ""),   # bent back like a bow
               (2.660, overhead(_ALOFT, -104.0), "in"), (2.663, reached(_ALOFT, -26.0, -102.0), "line"), (2.690, reached(_between(_ALOFT, _DOWN, 0.30), 6.0, -72.0), "line"), (2.718, reached(_between(_ALOFT, _DOWN, 0.74), 40.0, -24.0), "line"), (2.745, laid(_DOWN, 7.0), "line"),   # the arms go first, the blade is dragged after them and whips over
               (2.81, laid({**_DOWN, "hips": (2.6, 19.4, 0.0), "torso": 42.0}, 6.0), "out"), (2.97, laid({**_DOWN, "hips": (2.6, 19.0, 0.0)}, 6.0), ""), (3.10, _SET_IN, ""), (3.175, {**_SET_IN, "blade": (5.8, -2.4, 47.4)}, ""),
               (3.24, {**_TORN, "hips": (-2.4, 4.2, -1.0), "torso": -4.0, "head": 3.0, "blade": (-23.6, 6.4, 224.0)}, "in"), (3.30, {**_TORN, "hips": (-2.6, 4.8, -1.0), "torso": -5.0, "head": 4.0, "blade": (-24.0, 6.0, 226.0)}, "out"),
               (3.70, {**_TORN, "hips": (-2.4, 4.4, -1.0), "torso": -4.0, "head": 3.0, "blade": (-23.6, 6.4, 224.0)}, ""), (3.88, _SET, ""), (REIGN, {}, "")], _reign_loose)


# Ashen Awakening, the fall into the dark form: she drives the sword into the stones and goes down on her knee over it (the way she dies), what lies in the Ashen Pit climbs
# up the steel into her, she shakes under it; in the pillar of black fire she stands up as the other one, tears the sword out over her head and whips it down.
AWAKE, TURN, AWAKE_UP = 2.10, 1.14, (1.14, 1.5745)
_AWAKE_CLOCK = ((0.0, 0.0), (0.34, 0.34), (0.66, 0.70), (0.80, 0.84), (1.14, 0.98))


def _clock(t):
    for (a, x), (b, y) in zip(_AWAKE_CLOCK, _AWAKE_CLOCK[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return _AWAKE_CLOCK[-1][1]


def _awake_loose(t):
    s = t - 1.625; jar = 0.8 * math.sin(s * 80) * math.exp(-14 * s) if s > 0 else 0.0; roar = 0.7 * math.sin(t * 140) if 1.22 < t < 1.50 else 0.0
    return {"blade": (-0.8 * jar + 0.4 * roar, 0.5 * jar, 1.0 * jar + roar), "reach_f": 10.3 if AWAKE_UP[1] <= t < 1.80 else 0.0, **_wave(t, ((1.14, 44, 0.12), (1.28, 24, 0.16), (1.42, 30, 0.14), (1.585, -30), (1.72, 16, 0.10)), AWAKE)}


_wake = keyed([(1.14, overhead(_CROUCH, -78.0), "line"), (1.22, overhead(_BANNER, -90.0), "out"), (1.36, overhead({**_BANNER, "torso": -12.0, "head": 5.0}, -95.0), ""), (1.50, overhead({**_BANNER, "torso": -13.0, "head": 5.0}, -99.0), ""),
               (1.573, overhead(_ALOFT, -70.0), "in"), (1.576, reached(_ALOFT, -24.0), "line"), (1.598, reached(_between(_ALOFT, _CHOP, 0.6), 8.0, -4.0), "line"), (1.622, reached(_CHOP, 40.0), "line"),
               (1.68, reached({**_CHOP, "hips": (2.2, 3.4, 2.0)}, 42.0), "out"), (1.80, {**_SET, "hips": (-0.4, 3.4, 0.0), "torso": 6.0, "blade": (-1.0, 3.6, 24.0)}, ""), (1.94, _SET, ""), (AWAKE, {}, "")], _awake_loose)


def awake(t):
    if t >= TURN: return _wake(t)
    p = dict(defeat(_clock(t))); k = _track(t, ((0.0, 0.0), (0.70, 0.0), (1.12, 1.0))); s = 1.2 * k * math.sin(t * 118)
    for n, v in (("torso", s), ("head", -0.8 * s)): p[n] = (p.get(n, 0.0) + v)
    for n, v in (("hair_back", 10), ("hair_tips", 16), ("hair_a", 20), ("hair_b", 26), ("hair_c", 26), ("hair_d", 14), ("skirt_n", 8), ("skirt_tip", 14), ("skirt_up", 18), ("skirt_end", 24)): p[n] = p.get(n, 0.0) + k * (v + 5 * math.sin(t * 21 + v))
    return p


# The entrance (scenes/battle/UnitEntrance.gd): the Pit of Ash. The Order has thrown her over the edge: she falls out of the dark, limp, her sword trailing after her, and breaks on
# the stones. The black swords of her brothers come down after her (fx/states.py enter_swords). She pushes herself up, sags, pushes again, lifts her head, and rises into one cut
# that breaks every sword round her. The game carries the body down ENTER_ROAD (rig.json "enter").
ENTER, ENTER_HIT, ENTER_PUSH, ENTER_LOOK, ENTER_CUT = 2.60, 0.46, 1.10, 1.62, 1.93
ENTER_FOLD, ENTER_KNEEL = (0.0, ENTER_CUT + 0.012), (ENTER_HIT, 1.72)
ENTER_ROAD = ((0.0, -118.0, -790.0), (0.10, -98.0, -668.0), (0.20, -74.0, -508.0), (0.30, -47.0, -324.0), (0.40, -17.0, -118.0), (ENTER_HIT, 0.0, 0.0))   # s, px from her place: faster and faster

ENTER_SHAKES = [[ENTER_HIT, 30, 0.34], *[[at, 4 + k // 2, 0.07] for k, at in enumerate((0.66, 0.75, 0.83, 0.90, 0.96, 1.02))], [ENTER_CUT + 0.04, 18, 0.30]]   # s, px, secs: she lands, the six swords (fx/states.py ORDER), the cut

def enter_path(): return [list(k) for k in ENTER_ROAD]


def _dragged(p, bump=0.0):
    """`p` with the point of the sword lying on the stones behind her."""
    bx, by = p["blade"][:2]; gy = GY + by * _R; q = math.asin(max(-1.0, min(1.0, (79.4 - gy) / LONG)))
    return {**p, "blade": (bx, by, 180.0 - math.degrees(q) + 49.9 + bump)}


def _enter_loose(t):
    air = 1.0 if t < ENTER_HIT else 0.0; k = 0.0 if air else 1.0 - _smooth(t, 1.66, 1.84)   # k: down on her knee
    q = t - ENTER_HIT; hit = math.sin(q * 60) * math.exp(-13 * q) if q > 0 else 0.0
    r = t - ENTER_CUT - 0.05; jar = math.sin(r * 70) * math.exp(-11 * r) if r > 0 else 0.0
    shake = (_smooth(t, ENTER_PUSH, ENTER_PUSH + 0.1) * (1 - _smooth(t, 1.48, 1.58))) * (0.5 * math.sin(t * 83) + 0.35 * math.sin(t * 131))   # her arms give
    wrist = _track(t, ((0.0, 1.0), (ENTER_CUT - 0.02, 1.0), (ENTER_CUT + 0.05, -0.8), (ENTER_CUT + 0.26, -0.8), (ENTER_CUT + 0.54, 0.0)))
    cloth = _wave(t, ((ENTER_HIT, -26), (1.18, 7), (1.40, 8), (ENTER_LOOK, -9), (ENTER_CUT - 0.12, 10), (ENTER_CUT + 0.02, 24, 0.14), (ENTER_CUT + 0.36, -8)), ENTER)
    for m, v in (("hair_back", -8), ("hair_tips", -8), ("hair_a", -10), ("hair_b", -12), ("hair_c", -10), ("skirt_n", 14), ("skirt_tip", 16), ("skirt_up", 8), ("skirt_end", 30), ("skirt_c", 30), ("skirt_f", -52), ("skirt_fend", -34), ("tabard", -8), ("tabard_end", -10)):
        cloth[m] = cloth.get(m, 0.0) + v * k   # as in Guillotine Edge
    if air:   # the wind of the fall tears at everything
        for m, a, lag in (("hair_back", 6, 0.0), ("hair_tips", 9, 0.6), ("hair_a", 11, 1.0), ("hair_b", 14, 1.5), ("hair_c", 14, 1.9), ("skirt_n", 7, 0.3), ("skirt_tip", 11, 0.9), ("skirt_end", 16, 1.6), ("skirt_f", 10, 0.7), ("skirt_fend", 15, 1.4), ("tabard", 9, 0.5), ("tabard_end", 14, 1.2)):
            cloth[m] = cloth.get(m, 0.0) + a * math.sin(t * 38 - lag)
    feet = {"foot_n": (-9.0, -25.0, 78.0), "foot_f": (-29.0, -13.0, 66.0)} if air else {"foot_n": (-7.6 * k, 2.2 * k, 62.0 * k), "foot_f": (1.4 * k, 0.0, 0.0)}
    out = {**cloth, **feet, "hips": (0.3 * shake, 0.9 * hit + 0.5 * shake, 0.0), "torso": 2.5 * hit + 1.1 * shake, "head": 1.0 * shake,
           "hand_n": 26.0 * wrist, "hand_f": 26.0 * wrist, "reach_f": 15.5 if t < ENTER_FOLD[1] else 0.0, "elbow_f": 1.0 if t < ENTER_FOLD[1] else 0.0}
    out["blade"] = (0.4 * jar, -1.0 * jar, 2.2 * jar) if t > ENTER_CUT else (0.0, 0.0, 0.0)
    return out


_FALLS = {"hips": (0.0, -6.0, 62.0), "torso": 14.0, "head": 12.0, "cap_n": 1.0, "blade": (-9.0, -13.0, 262.0), "shrug_n": (0.0, 0.0), "shrug_f": (0.0, 0.0)}
_SPENT = {"hips": (0.6, 19.6, 0.0), "torso": 52.0, "head": 16.0, "cap_n": 1.0, "blade": (-13.0, 19.0, 0.0), "shrug_n": (0.6, 1.6), "shrug_f": (0.2, 1.2), "tasset_n": 8.0, "tasset_f": -14.0}
_PUSHES = {**_SPENT, "hips": (0.4, 18.9, 0.0), "torso": 27.0, "head": 20.0, "blade": (-15.0, 16.4, 0.0)}
_SAGS = {**_SPENT, "hips": (0.5, 19.4, 0.0), "torso": 41.0, "head": 22.0, "blade": (-14.0, 18.0, 0.0)}
_KNEELS = {**_SPENT, "hips": (0.2, 18.4, 0.0), "torso": 15.0, "head": 17.0, "blade": (-16.6, 13.6, 0.0)}
_STARES = {**_KNEELS, "torso": 12.0, "head": -9.0}
_RISING = _dragged({**_TRAIL, "hips": (-1.6, 6.6, -1.0), "torso": 11.0, "head": -9.0, "blade": (-19.0, 8.4, 0.0)})
_MEASURE = _dragged({**_TRAIL, "hips": (-2.2, 3.8, -1.0), "torso": 6.0, "head": -7.0, "blade": (-19.6, 7.2, 0.0)})
_SPENT, _PUSHES, _SAGS, _KNEELS, _STARES = (_dragged(q) for q in (_SPENT, _PUSHES, _SAGS, _KNEELS, _STARES))
enter = keyed([(0.0, {**_FALLS, "hips": (0.0, -6.0, 34.0), "torso": 4.0, "head": -6.0}, ""), (ENTER_HIT - 0.004, {**_FALLS, "hips": (0.0, -6.0, 74.0)}, "line"), (ENTER_HIT, _SPENT, "line"), (ENTER_PUSH, _SPENT, ""), (ENTER_PUSH + 0.17, _PUSHES, "out"), (ENTER_PUSH + 0.27, _SAGS, "in"),
               (1.54, _KNEELS, ""), (ENTER_LOOK - 0.02, _KNEELS, ""), (ENTER_LOOK + 0.05, _STARES, "out"), (1.72, _STARES, ""), (1.82, _RISING, ""), (ENTER_CUT - 0.03, _MEASURE, "out"), (ENTER_CUT, _MEASURE, ""),
               (ENTER_CUT + 0.06, _RIPPED, "line"), (ENTER_CUT + 0.13, _RISEN, "out"), (ENTER_CUT + 0.32, _RISEN, ""), (ENTER_CUT + 0.54, {"hips": (-0.2, 0.9, 0.0), "blade": (0.8, -0.4, 0.0)}, ""), (ENTER, {}, "")], _enter_loose)


def whole(a, b, **more):
    """The whole pictures (edits.py) from a to b; more = other slots, or None to leave one out."""
    w = {n: [[0.0, n], [a, n + "_w"], [b, n]] for n in ("torso", "hips", "upper_n", "thigh_n", "shin_n", "thigh_f")}
    w.update(more)
    return {k: v for k, v in w.items() if v}


CLIPS = {
    "idle": (IDLE, True, idle, {"swap": {
        "head": [[0.0, "head"], [1.50, "head_shut"], [1.60, "head"], [3.90, "head_shut"], [3.98, "head"], [4.10, "head_shut"], [4.20, "head"]],
        "blade": [[0.0, "blade"], *[[round(2.55 + 0.045 * i, 3), "blade_%d" % i] for i in range(9)], [2.955, "blade"]]}}),
    "hurt": (HURT, False, hurt, {"blend": 0.02, "swap": whole(0.02, 0.42, head=[[0.0, "head_hurt"], [0.24, "head_shut"], [0.30, "head"]])}),
    "parry_dodge": (DODGE, False, dodge, {"blend": 0.0, "swap": whole(0.02, 0.44)}),
    "parry": (PARRY, False, parry, {"blend": 0.0, "swap": whole(0.02, 0.43)}),
    "defeated": (END, False, defeat, {"blend": 0.03, "swap": {**{n: [[0.0, n], [0.02, n + "_w"]] for n in ("torso", "hips", "upper_n")}, "head": [[0.0, "head_hurt"], [0.62, "head_shut"]], "thigh_f": [[0.0, "thigh_f"], [0.02, "thigh_f_w"], [0.775, "thigh_f_up"]], "shin_f": [[0.0, "shin_f"], [0.775, "shin_f_up"]],
                                               "thigh_n": [[0.0, "thigh_n"], [0.02, "thigh_n_w"], [0.68, "thigh_n_down"]], "shin_n": [[0.0, "shin_n"], [0.02, "shin_n_w"], [0.68, "shin_n_down"]]}, "upright": {},
                                      "fx": {"fade": [[0.0, 0.0, "l"], [ASH[0], 0.0, "l"], [ASH[1], 1.0, "l"]]}}),
    "counter": (COUNTER, False, counter, {"blend": 0.0, "swap": whole(0.0, 0.72, fore_f=[[0.0, "fore_f"], [ACROSS[0], "fore_f_across"], [ACROSS[1], "fore_f"]])}),
    "counter_air": (AIR, False, counter_air, {"blend": 0.03, "swap": whole(0.02, 1.04,
        **{n: [[0.0, n], [0.02, n + "_w"], [AIR_KNEEL[0], up], [AIR_KNEEL[1], n + "_w"], [1.04, n]] for n, up in (("thigh_f", "thigh_f_up"), ("thigh_n", "thigh_n_down"), ("shin_n", "shin_n_down"))},
        shin_f=[[0.0, "shin_f"], [AIR_KNEEL[0], "shin_f_up"], [AIR_KNEEL[1], "shin_f"]], **lifted(AIR_UP, 0.506, AIR_LONG, 0.02, 1.04)), "upright": {}}),
    "enter": (ENTER, False, enter, {"blend": 0.0, "swap": whole(0.0, ENTER - 0.10, fore_f=[[0.0, "fore_f_across"], [ENTER_FOLD[1], "fore_f"]], head=[[0.0, "head_shut"], [ENTER_LOOK, "head"]],
        **{n: [[0.0, n + "_w"], [ENTER_KNEEL[0], up], [ENTER_KNEEL[1], n + "_w"], [ENTER - 0.10, n]] for n, up in (("thigh_f", "thigh_f_up"), ("thigh_n", "thigh_n_down"), ("shin_n", "shin_n_down"))},
        shin_f=[[0.0, "shin_f"], [ENTER_KNEEL[0], "shin_f_up"], [ENTER_KNEEL[1], "shin_f"]])}),
    "veyr_strike": (STRIKE, False, strike, {"blend": 0.03, "swap": whole(0.04, 0.84)}),
    "crimson_nib": (NIB, False, nib, {"blend": 0.03, "swap": whole(0.04, 0.72)}),
    "riposte_cut": (RIPOSTE, False, riposte, {"blend": 0.03, "swap": whole(0.04, 0.78, fore_f=[[0.0, "fore_f"], [RIPOSTE_FOLD[0], "fore_f_across"], [RIPOSTE_FOLD[1], "fore_f"]])}),
    "scarlet_wave": (WAVE, False, scarlet, {"blend": 0.03, "swap": whole(0.04, 0.90, fore_f=[[0.0, "fore_f"], [WAVE_FOLD[0], "fore_f_across"], [WAVE_FOLD[1], "fore_f"]])}),
    "tendon_slice": (TENDON, False, tendon, {"blend": 0.03, "swap": whole(0.04, 1.00, fore_f=[[0.0, "fore_f"], [TENDON_FOLD[0], "fore_f_across"], [TENDON_FOLD[1], "fore_f_long"], [TENDON_UP[0], "fore_f_none"], [TENDON_UP[1], "fore_f_long"], [0.76, "fore_f"]],
        torso=[[0.0, "torso"], [0.04, "torso_w"], [TENDON_UP[0], "torso_up"], [TENDON_UP[1], "torso_w"], [1.00, "torso"]],
        upper_n=[[0.0, "upper_n"], [0.04, "upper_n_w"], [TENDON_UP[0], "upper_n_none"], [TENDON_UP[1], "upper_n_w"], [1.00, "upper_n"]],
        **{n: [[0.0, n], [TENDON_UP[0], n + "_none"], [TENDON_UP[1], n]] for n in ("fore_n", "pauldron_n", "upper_f", "pauldron_f")}, **{n: [[0.0, n], [TENDON_UP[0], n + "_up"], [TENDON_UP[1], n]] for n in ("raise_n", "raise_f")})}),
    "twin_fang": (FANG, False, twin, {"blend": 0.03, "swap": whole(0.04, 0.98, **lifted(FANG_UP, 0.26, FANG_LONG, 0.04, 0.98))}),
    "iron_breaker": (IRON, False, iron, {"blend": 0.03, "swap": whole(0.04, 1.10, blade=[[0.0, "blade"], [0.12, "blade_heat1"], [0.16, "blade_heat2"], [0.20, "blade_heat3"], [0.24, "blade_heat4"], [0.28, "blade_heat5"], [0.31, "blade_heat6"], [0.34, "blade_gold"], [0.37, "blade_heat5"], [0.40, "blade_heat6"], [0.43, "blade_gold"], [0.70, "blade_heat4"], [0.75, "blade_heat2"], [0.79, "blade"]], **{n: [[0.0, n], [0.04, n + "_w"], [0.5075, up], [0.85, n + "_w"], [1.10, n]] for n, up in (("thigh_f", "thigh_f_up"), ("thigh_n", "thigh_n_down"), ("shin_n", "shin_n_down"))}, shin_f=[[0.0, "shin_f"], [0.5075, "shin_f_up"], [0.85, "shin_f"]], **lifted(IRON_UP, 0.47, IRON_LONG, 0.04, 1.10)), "upright": {}}),
    "crimson_lance": (LANCE, False, lance, {"blend": 0.03, "swap": whole(0.04, 1.12, blade=[[0.0, "blade"], [0.12, "blade_lit1"], [0.17, "blade_lit2"], [0.22, "blade_lit3"], [0.27, "blade_lit4"], [0.31, "blade_lit5"], [0.34, "blade_lit6"], [0.37, "blade_red"],
        [0.40, "blade_lit6"], [0.455, "blade_red"], [0.52, "blade_lit3"], [0.60, "blade_lit2"], [0.70, "blade_lit1"], [0.76, "blade"]])}),
    "blood_harvest": (REAP, False, reap, {"blend": 0.03, "swap": whole(0.04, 0.93, **lifted(REAP_UP, 0.36, REAP_LONG, 0.04, 0.93), blade=[[0.0, "blade"], [0.93, "blade_lit1"], [0.97, "blade_lit2"], [1.01, "blade_lit3"], [1.05, "blade_lit4"],
        [1.09, "blade_lit5"], [1.13, "blade_red"], [1.18, "blade_lit6"], [1.22, "blade_red"], [1.28, "blade_lit3"], [1.33, "blade_lit2"], [1.38, "blade_lit1"], [1.43, "blade"]])}),
    "guillotine_edge": (GUILL, False, guill, {"blend": 0.03, "swap": whole(0.04, 1.34, blade=[[0.0, "blade"], [0.36, "blade_lit1"], [0.39, "blade_lit2"], [0.42, "blade_lit3"], [0.45, "blade_lit4"], [0.48, "blade_lit5"], [0.51, "blade_lit6"], [0.54, "blade_red"], [0.57, "blade_lit6"],
        [0.60, "blade_red"], [0.90, "blade_lit4"], [0.96, "blade_lit2"], [1.02, "blade"]], **{n: [[0.0, n], [0.04, n + "_w"], [0.665, up], [1.10, n + "_w"], [1.34, n]] for n, up in (("thigh_f", "thigh_f_up"), ("thigh_n", "thigh_n_down"), ("shin_n", "shin_n_down"))},
        shin_f=[[0.0, "shin_f"], [0.665, "shin_f_up"], [1.10, "shin_f"]], **lifted(GUILL_UP, 0.632, GUILL_LONG, 0.04, 1.34)), "upright": {}}),
    "scarlet_storm": (STORM, False, storm, {"blend": 0.03, "swap": whole(0.04, 1.21, blade=[[0.0, "blade"], [0.6677, "blade_lit1"], [0.6813, "blade_lit2"], [0.695, "blade_lit3"], [0.7087, "blade_lit4"], [0.7223, "blade_lit5"], [0.736, "blade_red"], [0.8, "blade_lit4"], [0.8343, "blade_lit2"], [0.8748, "blade"]],
        **{**lifted(STORM_UP, 0.482, STORM_LONG, 0.04, 1.21), "fore_f": [[0.0, "fore_f"], [STORM_FOLDS[0][0], "fore_f_across"], [STORM_FOLDS[0][1], "fore_f_long"], [STORM_UP[0][0], "fore_f_none"], [STORM_FOLDS[1][0], "fore_f_across"], [STORM_FOLDS[1][1], "fore_f_long"], [STORM_LONG, "fore_f"]]})}),
    "veyrs_judgment": (JUDGE, False, judge, {"blend": 0.03, "swap": whole(0.04, 1.03, blade=[[0.0, "blade"], [0.13, "blade_lit1"], [0.152, "blade_lit2"], [0.174, "blade_lit3"], [0.196, "blade_lit4"], [0.218, "blade_lit5"], [0.24, "blade_red"], [0.262, "blade_gold"], [0.284, "blade_red"], [0.306, "blade_gold"], [0.328, "blade_red"],
        [0.74, "blade_lit4"], [0.78, "blade_lit2"], [0.82, "blade"], [1.12, "blade_lit1"], [1.135, "blade_lit3"], [1.15, "blade_lit5"], [1.165, "blade_red"], [1.20, "blade_gold"], [1.26, "blade_red"], [1.34, "blade_lit4"], [1.38, "blade_lit2"], [1.42, "blade"]],
        **{**lifted(JUDGE_UP, 0.385, JUDGE_LONG, 0.04, 1.03), "fore_f": [[0.0, "fore_f"], [JUDGE_FOLD[0], "fore_f_across"], [JUDGE_FOLD[1], "fore_f_long"], [JUDGE_UP[0][0], "fore_f_none"], [JUDGE_UP[0][1], "fore_f_long"], [JUDGE_LONG, "fore_f"]]})}),
    "sovereign_execution": (REIGN, False, reign, {"blend": 0.03, "swap": whole(0.04, 3.92, blade=[[0.0, "blade"], [0.12, "blade_lit1"], [0.155, "blade_lit2"], [0.19, "blade_lit3"], [0.225, "blade_lit4"], [0.26, "blade_lit5"], [0.295, "blade_red"], [0.325, "blade_lit6"], [0.355, "blade_red"],
        [1.17, "blade_gold"], [1.20, "blade_red"], [1.23, "blade_gold"], [1.26, "blade_red"], [1.28, "blade_gold"], [1.42, "blade_red"], [1.60, "blade_lit4"], [1.66, "blade_lit2"], [1.72, "blade"], [1.97, "blade_lit1"], [2.00, "blade_lit2"], [2.03, "blade_lit3"], [2.06, "blade_lit4"], [2.09, "blade_lit5"], [2.12, "blade_red"], [3.48, "blade_lit4"], [3.56, "blade_lit2"], [3.64, "blade"]],
        **{n: [[0.0, n], [0.04, n + "_w"], [_g(0.665), up], [_g(1.08), n + "_w"], [2.735, up], [3.04, n + "_w"], [3.92, n]] for n, up in (("thigh_f", "thigh_f_up"), ("thigh_n", "thigh_n_down"), ("shin_n", "shin_n_down"))}, shin_f=[[0.0, "shin_f"], [_g(0.665), "shin_f_up"], [_g(1.08), "shin_f"], [2.735, "shin_f_up"], [3.04, "shin_f"]],
        **{**lifted(REIGN_UP, 0.727, REIGN_LONG[1][1], 0.04, 3.92), "fore_f": [[0.0, "fore_f"], [REIGN_FOLDS[0][0], "fore_f_across"], [REIGN_FOLDS[0][1], "fore_f_long"], [REIGN_UP[0][0], "fore_f_none"], [REIGN_UP[0][1], "fore_f_long"], [REIGN_LONG[0][1], "fore_f"], [REIGN_UP[1][0], "fore_f_none"], [REIGN_UP[1][1], "fore_f_long"], [REIGN_LONG[1][1], "fore_f"], [REIGN_FOLDS[1][0], "fore_f_across"], [REIGN_FOLDS[1][1], "fore_f"]]}), "upright": {}}),
    "ashen_awakening": (AWAKE, False, awake, {"blend": 0.03, "creep": [[0.52, 864], [0.66, 771], [0.84, 686], [1.02, 534]], "form": [[TURN, "dark"]], "upright": {}, "swap": whole(0.02, 1.96, **lifted((AWAKE_UP,), 1.5745, 1.80, 0.02, 1.96), head=[[0.0, "head"], [0.62, "head_shut"], [TURN, "head_hurt"], [1.34, "head"]],
        blade=[[0.0, "blade"], [0.50, "blade_lit1"], [0.60, "blade_lit2"], [0.70, "blade_lit3"], [0.80, "blade_lit4"], [0.90, "blade_lit5"], [1.00, "blade_lit6"], [1.06, "blade_red"], [1.70, "blade_lit4"], [1.80, "blade_lit2"], [1.90, "blade"]],
        thigh_f=[[0.0, "thigh_f"], [0.02, "thigh_f_w"], [0.735, "thigh_f_up"], [TURN, "thigh_f_w"], [1.96, "thigh_f"]], shin_f=[[0.0, "shin_f"], [0.735, "shin_f_up"], [TURN, "shin_f"]],
        thigh_n=[[0.0, "thigh_n"], [0.02, "thigh_n_w"], [0.645, "thigh_n_down"], [TURN, "thigh_n_w"], [1.96, "thigh_n"]], shin_n=[[0.0, "shin_n"], [0.02, "shin_n_w"], [0.645, "shin_n_down"], [TURN, "shin_n_w"], [1.96, "shin_n"]])}),
    "bleeding_barrage": (BARRAGE, False, barrage, {"blend": 0.03, "swap": whole(0.04, 1.28, **{**lifted(BARRAGE_UP, 0.513, BARRAGE_LONG, 0.04, 1.28),
        "fore_f": [[0.0, "fore_f"], [BARRAGE_FOLD[0], "fore_f_across"], [BARRAGE_FOLD[1], "fore_f_long"], [BARRAGE_UP[0][0], "fore_f_none"], [BARRAGE_UP[0][1], "fore_f_long"], [BARRAGE_LONG, "fore_f"]]})}),
}
