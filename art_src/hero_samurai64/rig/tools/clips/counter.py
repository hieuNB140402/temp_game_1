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
