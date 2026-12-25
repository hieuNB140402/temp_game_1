"""He comes into the fight (PLAN: the entrances): two of the fallen stand before him with their great shields and part (OPEN); he walks out between them, two heavy
steps from the depth of the field to his place (STEP1, STEP2), lifts the shield and pounds it into the stones with the whole rank (POUND); while they come home to
his plate as ash he straightens up into his guard, the sword low beside him all the way. Clip "enter"; his way over the field is path(), rig.json "enter"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_idle as I
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

OPEN, STEP1, STEP2, POUND, DUR, HIDDEN = 0.44, 0.84, 1.20, 1.46, 2.12, 0.32
SWAP = (0.002, 2.08)
X = [(0, -31), (0.50, -31), (0.66, -26), (STEP1, -15), (0.93, -12.5), (1.06, -7), (STEP2, 0.5), (1.30, 1), (1.40, -1.5), (POUND, 1), (1.6, 1), (1.9, 0), (DUR, 0)]      # his way (art px from his place)
Y = [(0, 6), (0.52, 6), (STEP1, 3.0), (0.92, 2.8), (STEP2, 0), (DUR, 0)]                                                                                                 # how deep in the field he is
FOOT = {"r": ((0.54, STEP1, -10.5, 23.5, 6, 3.0), (1.56, 1.74, 23.5, 20.5, 3.0, 0)), "l": ((0.93, STEP2, 7.5, 40.5, 6, 0), (1.94, 2.08, 40.5, 38.5, 0, 0))}               # from, to (s), from, to (art px), depth
CH = {
    "hx": [(0, 0), (0.5, 0), (0.62, 2), (STEP1, 2), (0.96, 0), (1.08, 2), (STEP2, 2), (1.38, -3), (POUND, 5), (1.66, 4), (1.94, 0), (DUR, 0)],
    "hy": [(0, 3), (0.46, 3), (0.56, 1), (0.70, 0), (STEP1, 5.5), (0.89, 6), (1.02, 0.5), (1.10, 0), (STEP2, 6), (1.25, 6.4), (1.38, -1), (POUND, 8.5), (1.52, 9), (1.66, 6.5), (1.80, 2), (1.94, 0.5), (DUR, 0)],
    "torso": [(0, 5), (0.44, 5), (0.60, 9), (0.72, 6), (STEP1, 12), (0.90, 12), (1.05, 6), (STEP2, 12), (1.26, 11), (1.39, -11), (POUND, 16), (1.53, 16), (1.70, 4), (1.84, -5), (2.0, -2), (DUR, 0)],
    "head": [(0, 17), (0.34, 17), (0.50, -2), (0.66, -4), (STEP1, -7), (1.05, -4), (STEP2, -8), (1.39, 5), (POUND, -11), (1.54, -11), (1.70, -2), (1.84, 4), (2.0, 1), (DUR, 0)],
    "turn": [(0, -0.6), (0.6, -0.6), (STEP1, -0.3), (1.05, -0.8), (STEP2, -0.5), (1.39, -1.2), (POUND, -0.6), (1.7, -0.5), (2.0, 0), (DUR, 0)],
    "handx": [(0, 13), (0.5, 13), (0.66, 10), (STEP1, 12), (1.05, 14), (STEP2, 12), (1.38, 13), (POUND, 12), (1.56, 12), (1.76, 14), (1.96, 17.5), (DUR, 17.5)],
    "handy": [(0, 38), (0.5, 38), (STEP1, 37), (1.05, 38), (STEP2, 37), (1.38, 40), (POUND, 36), (1.56, 36), (1.76, 38.5), (1.96, 39.4), (DUR, 39)],
    "tabard": [(0, 0), (0.5, 0), (0.64, 9), (STEP1, -9), (0.98, 6), (1.10, 10), (STEP2, -10), (1.34, 5), (1.40, 9), (POUND, -16), (1.56, 9), (1.68, -6), (1.84, 4), (2.0, -2), (DUR, 0)],
    "sx": [(0, 47), (0.5, 47), (STEP1, 49), (1.05, 47), (STEP2, 49), (1.39, 50), (POUND, 51), (1.72, 50), (2.0, 46), (DUR, 45.5)],
    "sy": [(0, 31), (0.5, 31), (0.70, 30), (STEP1, 33), (1.05, 30), (STEP2, 33), (1.28, 29), (1.39, 14), (1.41, 14), (POUND, 43), (1.72, 42.5), (2.0, 34.5), (DUR, 34.5)],
    "srot": [(0, 0), (0.5, 0), (STEP1, 5), (1.05, -3), (STEP2, 5), (1.39, -13), (POUND, 1), (1.72, 0), (DUR, 0)],
    "wide": [(0, 1), (1.84, 1), (2.07, 0.6), (DUR, 0.6)],
}
ANG = [(0, 64), (0.5, 64), (STEP1, 72), (1.05, 58), (STEP2, 66), (1.38, 64), (POUND, 58), (1.56, 57), (1.78, 40), (1.96, 27), (DUR, 25.9)]      # held low beside him all the way: the arm never goes round


def sm(t, a, b): u = max(0.0, min(1.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def place(t): return B._ease(X, t), B._ease(Y, t)


def path():
    """[[s, dx, dy], ...] on the screen (an art px is 4.963): the clip's feet are set against it."""
    out = [[round(i / 60, 4), round(place(i / 60)[0] * 4.963, 2), round(-place(i / 60)[1] * 4.963, 2)] for i in range(int(round(DUR * 60)) + 1)]
    return [k for i, k in enumerate(out) if i in (0, len(out) - 1) or out[i - 1][1:] != k[1:] or out[i + 1][1:] != k[1:]]


def march(): return [[round(i / 60, 4), round(place(i / 60)[0] / 70.4, 4)] for i in range(int(round(DUR * 60)) + 1)]   # for the cloth (aldric_dress)


def foot(side, t):
    bx, by = place(t); (a, b, x0, x1, d0, d1), (a2, b2, _x, x2, _d, d2) = FOOT[side]
    if t < a2: u = sm(t, a, b); x, d, up = x0 + (x1 - x0) * u, d0 + (d1 - d0) * u, 7.5 * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a)))) ** 0.8
    else: u = sm(t, a2, b2); x, d, up = x1 + (x2 - x1) * u, d1 + (d2 - d1) * u, 1.6 * math.sin(math.pi * max(0.0, min(1.0, (t - a2) / (b2 - a2))))
    return x - bx, up + d - by, 13.0 * up / 7.5


def pose(t):
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; r = V.whip(t, 1.0, POUND + 0.005, 0.05, 14)
    for s in (STEP1, STEP2): q = V.whip(t, 1.0, s, 0.06, 16); c["torso"] += 0.9 * q; c["srot"] += 2.0 * q
    c["torso"] += 1.8 * r; c["srot"] += 5 * r; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k)); feet = {s: foot(s, t) for s in "lr"}
    x, y, ang = c["handx"] + c["hx"], c["handy"] + c["hy"], B._ease(ANG, t)
    out = V.body(c, feet, (x, y), ang, 0.0); S.shield(c, out)
    u = sm(t, 1.88, DUR - 0.02)
    if u > 0:                                                                                        # into the first frame of his rest: nothing is left to turn as the clips change
        rest = I.pose(0.0)[0]; z = (0.0, 0.0, 0.0); out = {p: tuple(a + ((A._wrap(b - a) if i == 2 else b - a) * u) for i, (a, b) in enumerate(zip(out.get(p, z), rest.get(p, z)))) for p in {**out, **rest}}
    return out, 1.0


def build():
    a, z = SWAP
    return R.baked(pose, DUR, S.faces(CH["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
