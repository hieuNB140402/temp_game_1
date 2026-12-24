"""Defeated (review round 3): a bastion does not fall over. The last blow rocks him back; he swings the shield round and sets it on the stones (SET), and his
own weight comes down on it. He heaves himself up once and drives the sword into the floor right in front of him (PLANT); the other hand lets the shield stand and
closes on the hilt too; then the strength goes out of him: the knees sag, the helm sinks over his hands, and the sword holds him up. He stays on his feet. Clip "defeated"; the buried sword is the
picture "blade_plant" (aldric_dress.py)."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

SET, PLANT, LEAVE, CLASP, DUR, SWAP = 0.42, 0.84, 0.90, 1.06, 1.8, (0.24, 9.0)
GRIP, LEAN = (33.0, 36.5), 90.0                                     # where the hand holds the planted sword (screen, art px), and its angle
K = {
    "hx": [(0, 0), (0.06, -5.0), (0.18, -5.5), (0.32, -3), (SET, 1.0), (0.50, 4.0), (0.60, 3.0), (0.76, 0.0), (PLANT, 1.6), (1.16, 2.0), (DUR, 2.2)],
    "hy": [(0, 0), (0.06, 2.0), (0.18, 1.2), (0.32, 1.0), (SET, 3.4), (0.50, 4.6), (0.60, 3.8), (0.76, 1.4), (PLANT, 3.4), (0.92, 2.8), (1.16, 5.4), (1.26, 5.0), (DUR, 5.4)],
    "torso": [(0, 0), (0.06, -15), (0.18, -12), (0.32, -9), (SET, 10), (0.50, 17), (0.60, 13), (0.76, -3), (PLANT, 9), (0.94, 6), (1.16, 13), (1.26, 12), (DUR, 14)],
    "head": [(0, 0), (0.03, 4), (0.09, -14), (0.20, -8), (0.32, -5), (SET, 3), (0.52, 11), (0.62, 5), (0.76, -6), (PLANT, 2), (1.00, -3), (1.24, 22), (1.34, 19), (DUR, 23)],
    "turn": [(0, 0), (0.32, 0.5), (SET, -0.6), (DUR, -0.6)],
    "sx": [(0, 45.5), (0.10, 42), (0.24, 42), (0.34, 49), (SET, 54), (DUR, 54)], "sy": [(0, 34.5), (0.10, 31), (0.24, 27), (0.34, 25), (SET, 43.5), (0.47, 42.6), (0.52, 43.5), (DUR, 43.5)],
    "srot": [(0, 0), (0.10, -10), (0.24, -4), (0.34, 5), (SET, 0), (0.52, 4), (0.62, 2), (0.80, 0), (0.92, 0), (1.02, 3), (1.12, 1), (1.20, 2), (DUR, 2)], "wide": [(0, 0.6), (0.24, 0.6), (0.31, 1), (DUR, 1)],
    "handx": [(0, 17.5), (0.07, 11), (0.18, 10), (SET, 13), (0.52, 16), (0.64, 24), (0.74, 32), (PLANT, GRIP[0]), (DUR, GRIP[0])], "handy": [(0, 39), (0.07, 36), (0.18, 37), (SET, 40), (0.52, 41), (0.64, 29), (0.74, 21), (0.77, 21), (PLANT, GRIP[1]), (DUR, GRIP[1])],
    "ang": [(0, 25.9), (0.07, 40), (0.18, 44), (SET, 32), (0.52, 32), (0.64, 62), (0.74, LEAN), (DUR, LEAN)],
}


def clasp(out, x, y, w):
    """The left hand goes from the shield to (x, y); the shield stays where it stood on the screen."""
    r, G = A.RIG[0], A.G; sx, sy, sa = r.world(out, "shield"); u0, f0 = out["upper_arm_l"], out["forearm_l"]; tx, ty = sx + (B.A_X(x) - sx) * w, sy + (B.A_Y(y) - sy) * w
    out["shield"] = (0.0, 0.0, 0.0); B._ik(r, out, ("upper_arm_l", "forearm_l", "shield"), (tx, ty), "down")
    wx, wy, a = r.world(out, "shield"); q = math.radians(r.world(out, "forearm_l")[2]); dx, dy = sx - wx, sy - wy
    out["shield"] = (dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q), A._wrap(sa - a))


def pose(t):
    c = {k: V.ease(v, t) for k, v in K.items()}; ring = V.whip(t, 1.0, SET, 0.055, 14) + 0.6 * V.whip(t, 1.0, PLANT, 0.055, 14)
    c["torso"] += 1.6 * ring; c["srot"] += 2.2 * ring
    c["tabard"] = V.whip(t, 14, 0.0, 0.4, 5) + V.whip(t, -14, SET, 0.4, 5) + V.whip(t, 8, PLANT, 0.4, 5)
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a)))); hop = lambda a, b, h: h * math.sin(math.pi * max(0.0, min(1.0, (t - a) / (b - a))))
    up = hop(0.03, 0.15, 2.6); lift = hop(0.28, SET, 3.0)
    out = V.body(c, {"l": (38.5 + 3.0 * s(0.28, SET), lift, -2.0 * lift), "r": (20.5 - 6.0 * s(0.03, 0.15), up, 2.0 * up)}, (c["handx"], c["handy"]), c["ang"] + 3.0 * V.whip(t, 1.0, PLANT, 0.05, 14), None if t > 0.6 else 0.0)
    k = dict(c); k["sx"] -= c["hx"] * s(0.24, SET); k["sy"] -= c["hy"] * s(0.24, SET); S.shield(k, out)                 # once it is set it stands on the floor, not on him
    w = s(LEAVE, CLASP)
    if w > 0: clasp(out, GRIP[0] + 1.5, GRIP[1] - 5.0, w)
    return out, 1.0


def build() -> dict:
    a, z = SWAP
    clip = R.baked(pose, DUR, S.faces(K["wide"], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}, blend=0.02)
    clip["plant"] = PLANT - 0.012
    return clip
