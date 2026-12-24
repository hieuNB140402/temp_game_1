"""Bastion Verdict, the ultimate (review round 3): four blows under the eclipse. The knight's salute; the charge behind the shield (RAM, Tempo Ram's); the
level cut (SWEEP, Iron Cut's); the edge ripped up from the stones (RISE, Armor-Rending Edge's), the enemy thrown up over them; he holds the sword to the
sky while the bastion stands up and its giant knight behind the walls, sword raised like his; then he leaps and brings his blade down (CUT, Battlefield
Warcry's), the giant's with it. Clip "skill_ultimate": the approved clips, run into each other. Its cuts are traced as "vrip" and "vcut"."""
import math

import aldric_anims as A
import aldric_basic as B
import aldric_charge as C
import aldric_heaven as HV
import aldric_host as H
import aldric_iron as I
import aldric_rend as R
import aldric_rip as RI
import aldric_slam as S
import aldric_v3 as V
import aldric_verdict as VD

RAM, SWEEP, RISE, CITY, CUT, DUR, SWAP = 0.96, 1.24, 1.62, 1.86, 2.55, 3.46, (0.54, 1.11)
WR = [(0, 0.47), (1.50, 0.47), (1.56, 0.51), (RISE, 0.56), (1.70, 0.63), (2.36, 0.735), (9, 0.735)]
WH = [(0, 1.10), (2.34, 1.10), (2.48, 1.205), (2.52, 1.232), (CUT, 1.26), (2.62, 1.31), (3.00, 1.44), (3.42, H.DUR), (9, H.DUR)]
SEG = [(0.0, 0.0, lambda t: VD.pose(t), lambda t: VD.body(t)),                                              # from, whole at, pose, way
       (0.47, 0.60, lambda t: C.pose(t - 0.50), lambda t: C.body(t - 0.50)),
       (1.04, 1.16, lambda t: I.pose(t - 0.74), lambda t: I.body(t - 0.74)),
       (1.35, 1.49, lambda t: RI.pose(B._lin(WR, t)), lambda t: RI.body(B._lin(WR, t))),
       (2.28, 2.42, lambda t: H.pose(B._lin(WH, t)), lambda t: H.body(B._lin(WH, t)) - 9 * (1 - HV.s(t, 2.95, 3.3)))]
PUSH = [[0.0, 0], [0.955, 0], [0.975, 40], [1.02, 70], [1.10, 80], [1.235, 74], [1.26, 92], [1.32, 98], [1.60, 88], [1.66, 98], [1.80, 98], [2.50, 88], [2.58, 74], [2.92, 74], [3.10, 96], [3.22, 96], [3.42, 0]]
SINK = [[0.0, 0], [0.96, 0], [0.99, -20], [1.04, 0], [1.24, 0], [1.27, -26], [1.33, 0], [1.605, 0], [1.63, -80], [1.69, -142], [1.76, -150], [1.84, -112], [1.88, -170], [1.95, -236], [2.05, -262], [2.20, -252], [2.34, -262], [2.48, -258],
        [2.52, -150], [CUT, 44], [2.59, 58], [2.68, 42], [2.88, 40], [2.92, -70], [2.98, -128], [3.05, -146], [3.12, -112], [3.185, 34], [3.23, 20], [3.29, 0], [3.42, 0]]


def seg(t):
    n = max(i for i, q in enumerate(SEG) if t >= q[0] or i == 0); k = HV.s(t, SEG[n][0], SEG[n][1]) if n else 1.0
    return n, k


def body(t):
    n, k = seg(t); return SEG[n][3](t) * k + (SEG[n - 1][3](t) * (1 - k) if k < 1 else 0.0)


def march(): return [[round(i / 60, 4), round(body(i / 60) / B.WAY, 4)] for i in range(int(round(DUR * 60)) + 1)]


def pose(t):
    n, k = seg(t); o, ln = SEG[n][2](t); o = dict(o)
    if 1.72 < t < 2.34:                                                                                # the call: his whole frame shakes under it
        q = min(1.0, (t - 1.72) / 0.12) * min(1.0, (2.34 - t) / 0.06)
        for m, g, a in (("torso", 170, 0.9), ("head", 150, 1.6), ("blade", 140, 1.7)): v = o[m]; o[m] = (v[0], v[1], v[2] + a * q * math.sin(t * g))
    if k < 1: o1, l1 = SEG[n - 1][2](t); return HV.mix(o1, o, k), (l1 + (ln - l1) * k) * (1 - 0.35 * math.sin(math.pi * k))
    return o, ln


def build():
    a, z = SWAP; V.trace("skill_ultimate", pose, body, 1.555, 1.68, "vrip"); V.trace("skill_ultimate", pose, body, 2.49, 2.60, "vcut")
    return R.baked(pose, DUR, S.faces([(0, 1), (DUR, 1)], SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))})
