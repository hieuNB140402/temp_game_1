"""Triple Ironbreaker (review round 3): three blows on one piece of iron. The thrust with his whole weight (THRUST, Flesh-Splitting Point's: aldric_spit); the
blade torn out and the shield swung up under the enemy like a maul (RISE, Twin Collapse's: aldric_ruin), throwing it into the air; then he leaps, turns the sword
point down over his helm and drives it in as the enemy lands on the anvil (PIN). Clip "skill_triple"; the shield's way is traced as "rise"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_rend as R
import aldric_ruin as RU
import aldric_slam as S
import aldric_spit as SP
import aldric_v3 as V

THRUST, RISE, PIN, DUR, SWAP = 0.55, 0.85, 1.30, 2.05, (0.76, 1.075)
A0, A1 = 0.655, 0.755                                                                                # out of the thrust, into the maul swing
WARP = [(0, -0.31), (1.02, 0.71), (1.085, 1.03), (PIN, RU.CUT), (DUR, RU.DUR), (9, 9 - DUR + RU.DUR)]       # this clip's time -> Twin Collapse's
SH = [(1.0, (-15, 2)), (1.10, (-6, -14)), (1.17, (1, -16.4)), (1.245, (4, -16)), (1.275, (13, -7)), (PIN, (16.4, -1.5)), (1.34, (16.2, 1.5)), (1.50, (16, 2)), (1.62, (4, 14)), (3, (4, 14))]      # the hand from the shoulder
TURN = [(1.0, 190), (1.08, 150), (1.17, 82), (1.245, 74), (1.275, 70), (PIN, 56), (1.34, 54), (1.50, 54), (1.62, 28), (3, 26)]
PUSH = [[0.0, 0], [0.545, 0], [0.575, 34], [0.62, 48], [0.70, 44], [0.76, 30], [0.845, 34], [0.88, 62], [1.0, 82], [1.29, 86], [1.44, 86], [1.52, 108], [1.68, 128], [1.76, 118], [1.98, 0]]
SINK = [[0.0, 0], [0.845, 0], [0.87, -62], [0.93, -128], [1.0, -168], [1.08, -184], [1.18, -178], [1.25, -146], [PIN, -36], [1.33, -20], [1.36, -30], [1.44, -30], [1.48, -86], [1.54, -118], [1.59, -106], [1.66, -30], [1.69, 20], [1.74, 8], [1.80, 0], [1.98, 0]]
s = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))


def body(t):
    k = s(t, A0, A1); return (SP.body(min(t, 0.72)) * (1 - k) if k < 1 else 0) + (RU.body(B._lin(WARP, t)) * k if k > 0 else 0)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def aim(out, t, w):
    """The sword arm from the shoulder to SH, the blade at TURN, by the share w."""
    r, G = A.RIG[0], A.G; sx, sy, _ = r.world(out, "upper_arm_r"); bx, by, _ = r.world(out, "blade"); a0 = A._wrap(out["blade"][2] + 25.92 + r.world(out, "forearm_r")[2])
    k = [(q, p[0]) for q, p in SH], [(q, p[1]) for q, p in SH]; x, y = sx + B._ease(k[0], t) * G, sy + B._ease(k[1], t) * G; ang = B._ease(TURN, t); d = A._wrap(ang - a0)
    B._ik(r, out, ("upper_arm_r", "forearm_r", "blade"), (bx + (x - bx) * w, by + (y - by) * w), "down"); out["blade"] = (0.0, 0.0, A._wrap(a0 + d * w - 25.92 - r.world(out, "forearm_r")[2]))


def pose(t):
    k = s(t, A0, A1)
    if k <= 0: return SP.pose(t)
    o2, l2 = RU.pose(B._lin(WARP, t)); w = s(t, 1.0, 1.09) * (1 - s(t, 1.52, 1.66))
    if w > 0: aim(o2, t, w)
    if k >= 1: return o2, l2 if w <= 0 else 1.0
    o1, l1 = SP.pose(min(t, 0.72)); out = {}
    for n in set(o1) | set(o2): a, b = o1.get(n, (0.0, 0.0, 0.0)), o2.get(n, (0.0, 0.0, 0.0)); out[n] = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + A._wrap(b[2] - a[2]) * k)
    return out, (l1 + (l2 - l1) * k) * (1 - 0.42 * math.sin(math.pi * k))


def build():
    a, z = SWAP; V.trace("skill_triple", pose, body, 0.795, 0.91, "rise", "shield", (6.0, 14.0)); V.trace("skill_triple", pose, body, 1.24, 1.31, "pin")
    wide = [(0, 0.6), (0.74, 0.8), (0.80, 1), (1.03, 1), (1.08, 0.7), (DUR, 0.6)]
    clip = R.baked(pose, DUR, S.faces(wide, SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}); clip["cuts"] = [[THRUST - 0.006, 0.665, "blade_in"]]
    return clip
