# The counter (the owner's call, 2026-12-22: "Lướt qua chém xuyên"): from the guard the parry leaves (the blade behind his head) he sinks, bounds to the enemy (rig.json
# "counter_step": 0.09 s, 0.15 s long) and the blade falls slantwise through it at 0.26 s (BattleFSM.COUNTER_IMPACT_MS), deep on the front knee; held, flicked, and home
# on two quick steps with the katana going back into the scabbard (UnitActor.return_to_home, 0.54 to 0.76 s).
CT_WAY = 36.0
CT = {
    "px": [(0, -0.5), (0.08, -4), (0.16, 3), (0.26, 7), (0.46, 7), (0.54, 5), (0.66, 0), (0.80, 0)],
    "py": [(0, 0.5), (0.08, 6.5), (0.15, 0), (0.21, 2), (0.26, 10), (0.32, 10.6), (0.46, 9.6), (0.54, 5), (0.64, 2.4), (0.80, 0)],
    "torso": [(0, -6), (0.08, -2), (0.15, 14), (0.20, 6), (0.26, 24), (0.32, 27), (0.46, 24), (0.54, 14), (0.66, 5), (0.80, 0)],
    "head": [(0, -6), (0.08, -6), (0.15, -9), (0.26, -12), (0.46, -12), (0.54, -7), (0.66, -3), (0.80, 0)],
    "hair": [(0, 4), (0.08, 16), (0.16, 34), (0.23, 20), (0.29, -26), (0.40, 4), (0.50, 0), (0.60, -18), (0.70, -8), (0.80, 0)],
    "handx": [(0, 2), (0.08, -2), (0.16, 0), (0.20, 4), (0.235, 12), (0.26, 14), (0.46, 13), (0.50, 11), (0.54, 10), (0.62, 5), (0.69, 0), (0.80, 0)],
    "handy": [(0, -16), (0.08, -18), (0.16, -18), (0.20, -17), (0.235, -8), (0.26, 0), (0.46, 0), (0.50, -4), (0.54, 0), (0.62, -1), (0.69, 0), (0.80, 0)],
    "kat": [(0, -150), (0.08, -172), (0.17, -164), (0.20, -140), (0.235, -30), (0.26, 30), (0.30, 42), (0.46, 40), (0.50, 8), (0.545, 64), (0.62, 116), (0.69, 154), (0.80, 154)],
}
CT_FOOT = {"l": [(-1, 0.09, 0.0, 0), (0.235, 0.58, 12.0, 6.0), (0.68, 9, -CT_WAY, 4.5)], "r": [(-1, 0.12, 0.0, 0), (0.26, 0.545, -12.0, 5.0), (0.63, 0.67, -CT_WAY + 3, 4.5), (0.76, 9, -CT_WAY, 3.0)]}


def ct_foot(side, t):
    """Its place from its rest under him: with the bound it flies with the body, on the way home the body leaves it and it steps after."""
    u = max(0.0, min(1.0, (t - 0.54) / 0.22))
    b, pl = -CT_WAY * (2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2), CT_FOOT[side]
    for i, (a, z, x, _) in enumerate(pl):
        if a <= t <= z:
            return x - b, 0.0
        if i + 1 < len(pl) and z < t < pl[i + 1][0]:
            v, n = (t - z) / (pl[i + 1][0] - z), pl[i + 1]
            return x + (n[2] - x) * v * v * (3 - 2 * v) - b, -n[3] * math.sin(math.pi * v)
    return pl[-1][2] - b, 0.0


def ct_pose(t):
    c = {k: smooth_at(v, t) for k, v in CT.items()}
    h = c["hair"]
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.3), "sode_l": (0, 0, h * 0.3),
         "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2), "feet": {s: ct_foot(s, t) for s in "lr"}}
    if t > 0.69:
        return dict(p, slide=max(0.0, 3 * (0.8 - t) / 0.11), blade=(0.0, 0.0))
    ln = 1.0 if t < 0.62 else max(0.0, 1 - (t - 0.62) / 0.07)
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(ln, 1.0 if ln > 0.05 else 0.0), **({"two": True} if 0.0 < t < 0.47 else {}))


A["counter"] = clip([(i / 120, ct_pose(i / 120), "l") for i in range(97)], 0.80, ramp="fire", z=BLADE_Z, blend=0.06,
                    fx={"flame": [[0, 0.6], [0.1, 1.4], [0.2, 2.0], [0.3, 2.0], [0.5, 0.6], [0.69, 0]], "sparks": [[0, 0.4], [0.18, 0.8], [0.26, 2.2], [0.5, 0.2], [0.69, 0]]})
A["counter"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["counter"]["tracks"]]

# The counter from the air (the owner's call, 2026-12-25: the last dodge took him off the ground, so he answers from above, moved like Soulsever), clip "counter_air".
# It starts with the press of the dodge, not after the parry's beat; AirCounter carries the body. 0.00-0.20 he springs up with the katana in the scabbard; to 0.42 he
# hangs leaning down at the enemy, the thumb draws two tenths of the steel; 0.42-0.48 the blade is out and over his head; 0.49-0.56 he drops and it falls slantwise
# through the enemy (the impact, COUNTER_LEAD_MS + COUNTER_IMPACT_MS); from there it is the counter above, 0.30 s later.
CA_LEAD, CA_OUT, CA_HIT = 0.30, 0.42, 0.56
CA_LEN = float(np.linalg.norm(TIP - TSUBA))
CA = {
    "px": [(0, -3), (0.05, -1), (0.12, 0), (0.42, 1), (0.49, -2), (0.56, 7)],
    "py": [(0, 5), (0.05, 2), (0.12, 0), (0.49, 0), (0.56, 10)],
    "prot": [(0, 0), (0.05, 3), (0.12, 6), (0.26, 28), (0.42, 32), (0.49, 24), (0.56, 0)],
    "torso": [(0, 10), (0.05, 12), (0.12, 4), (0.26, 12), (0.36, 16), (0.42, 6), (0.48, -10), (0.56, 24)],
    "head": [(0, -4), (0.05, -14), (0.14, -8), (0.26, -20), (0.42, -22), (0.49, -10), (0.56, -12)],
    "hair": [(0, 0), (0.05, 34), (0.16, 26), (0.24, -10), (0.32, 4), (0.42, 0), (0.50, 20), (0.56, 38)],
    "slide": [(0, 1.5), (0.30, 1.5), (0.38, CA_LEN * 0.2), (0.42, CA_LEN * 0.2)],
    "handx": [(0.42, 6), (0.45, 2), (0.49, -2), (0.535, 11), (0.56, 14)],
    "handy": [(0.42, -8), (0.45, -16), (0.49, -19), (0.535, -10), (0.56, 0)],
    "kat": [(0.42, -70), (0.45, -130), (0.49, -166), (0.53, -70), (0.56, 30)],
    "fx": [(0, 4), (0.05, 3), (0.16, 0), (0.28, -11), (0.48, -13), (0.56, 12)],
    "fy": [(0, 0), (0.05, 3), (0.16, 9), (0.28, 14), (0.48, 15), (0.56, 0)],
    "bx": [(0, -6), (0.05, -6), (0.16, -5), (0.28, -17), (0.48, -19), (0.56, -12)],
    "by": [(0, 0), (0.05, 1), (0.16, 5), (0.28, 9), (0.48, 11), (0.56, 0)],
}


def ca_pose(t):
    if t >= CA_HIT:
        return ct_pose(t - CA_LEAD)
    c = {k: quick_at(v, t) for k, v in CA.items()}
    h = c["hair"]
    p = {"pelvis": (c["px"], c["py"], c["prot"]), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.3), "sode_l": (0, 0, h * 0.3),
         "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2), "feet": {"l": (c["fx"], -c["fy"]), "r": (c["bx"], -c["by"])}}
    if t < CA_OUT:
        k = c["slide"] / CA_LEN if t > 0.30 else 0.0
        return dict(p, slide=c["slide"], blade=(k, k))
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(1.0, 1.0), two=True)


A["counter_air"] = clip([(i / 120, ca_pose(i / 120), "l") for i in range(133)], 1.10, ramp="fire", z=BLADE_Z, blend=0.03,
                        fx={"flame": [[0, 0], [0.42, 0], [0.45, 1.4], [0.5, 2.0], [0.6, 2.0], [0.8, 0.6], [0.99, 0]], "sparks": [[0, 0], [0.42, 0], [0.48, 0.8], [0.56, 2.2], [0.8, 0.2], [0.99, 0]]})
A["counter_air"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["counter_air"]["tracks"]]
