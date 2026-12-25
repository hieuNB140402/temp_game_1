"""Iron Judgment of the Fallen (review round 3): three blows. The shield's point driven into the floor (PLANT, Mountain-Breaking Quake's: aldric_sunder); the edge
ripped up from the stones to over his helm (RISE, Armor-Rending Edge's: aldric_rip) and held up to the sky, his whole body shaking under the call; then the
sword is brought down and heaven with it (CUT, the landing of aldric_host's chop, without a leap). Clip "skill_judgment"; its cuts are traced as "hrip", "hcut"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_host as H
import aldric_rend as R
import aldric_rip as RI
import aldric_slam as S
import aldric_sunder as SU
import aldric_v3 as V

PLANT, RISE, CALL, CUT, DUR, SWAP = 0.56, 0.90, 1.00, 1.50, 2.32, (0.10, 0.755)
A0, A1, C0 = 0.69, 0.80, 1.425                                                                       # out of the plant; the sword comes down
W1 = [(0, 0), (0.70, 0.41), (0.80, 0.47), (0.86, 0.52), (RISE, 0.56), (0.97, 0.63), (1.42, 0.735), (9, 0.735)]      # this clip's time -> Armor-Rending Edge's
W2 = [(0, 1.29), (CUT, 1.29), (DUR, H.DUR), (9, H.DUR)]
PUSH = [[0.0, 0], [0.555, 0], [0.60, 24], [0.86, 28], [0.895, 34], [0.95, 66], [1.10, 80], [1.46, 82], [1.52, 74], [1.72, 74], [1.90, 96], [2.08, 104], [2.26, 0]]
SINK = [[0.0, 0], [0.57, 0], [0.61, -46], [0.66, -70], [0.72, -60], [0.88, -46], [0.91, -110], [0.97, -172], [1.05, -206], [1.14, -214], [1.24, -206], [1.34, -214], [1.45, -208], [1.475, -120], [CUT, 40], [1.54, 52], [1.62, 38], [1.72, 36], [1.76, -80], [1.82, -146], [1.89, -172], [1.96, -146], [2.02, -78], [2.075, 34], [2.12, 22], [2.18, 0], [2.26, 0]]
s = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, (t - a) / (b - a))))
down = lambda t: max(0.0, min(1.0, (t - C0) / (CUT - C0))) ** 1.7


def body(t):
    k, d = s(t, A0, A1), down(t); x = SU.body(min(t, 0.74)) * (1 - k) + RI.body(B._lin(W1, t)) * k
    return x * (1 - d) + (H.body(B._lin(W2, t)) - 9 * (1 - s(t, 1.7, 2.0))) * d


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def mix(o1, o2, k):
    out = {}
    for n in set(o1) | set(o2): a, b = o1.get(n, (0.0, 0.0, 0.0)), o2.get(n, (0.0, 0.0, 0.0)); out[n] = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + A._wrap(b[2] - a[2]) * k)
    return out


def pose(t):
    k, d = s(t, A0, A1), down(t)
    if k <= 0: return SU.pose(t)
    if d >= 1: return H.pose(B._lin(W2, t))
    o, ln = RI.pose(B._lin(W1, t)); o = dict(o)
    if 0.98 < t < 1.44:                                                                              # the sky answers: he shakes under it, then draws himself up
        q = min(1.0, (t - 0.98) / 0.12); up = s(t, 1.30, 1.42)
        for n, g, a in (("torso", 170, 0.9), ("head", 150, 1.6), ("blade", 140, 1.7)): v = o[n]; o[n] = (v[0], v[1], v[2] + a * q * math.sin(t * g))
        v = o["hips"]; o["hips"] = (v[0] - 2.0 * A.G * up, v[1], v[2]); v = o["torso"]; o["torso"] = (v[0], v[1], v[2] - 7 * up); v = o["blade"]; o["blade"] = (v[0], v[1], v[2] - 16 * up)
    if k < 1: o1, l1 = SU.pose(min(t, 0.74)); return mix(o1, o, k), (l1 + (ln - l1) * k) * (1 - 0.4 * math.sin(math.pi * k))
    if d > 0: o2, l2 = H.pose(B._lin(W2, t)); return mix(o, o2, d), 1.0
    return o, ln


def build():
    a, z = SWAP; V.trace("skill_judgment", pose, body, 0.86, 0.96, "hrip"); V.trace("skill_judgment", pose, body, 1.435, 1.52, "hcut")
    return R.baked(pose, DUR, S.faces([(0, 0.6), (0.10, 0.7), (0.16, 1), (0.69, 1), (0.75, 0.65), (DUR, 0.6)], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
