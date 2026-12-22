# The dodge (the owner's call, 2026-12-22: "Bật lùi để lại tàn ảnh"): off the toes and back in one bound, down low with the thumb on the guard, then two quick
# steps in. The body's road is UnitActor.play_parry_dodge's (-78 pt in 0.11 s, 0.2 s there, 0.2 s home); the feet are planted for it. Baked at 120 keys a second.
DG_DUR, DG_WAY = 0.51, 78.0 / (6 * 0.8271)
DG_CH = {
    "px": [(0, 0), (0.03, 2), (0.10, -2), (0.20, -2.5), (0.31, -1), (0.42, 1), (0.51, 0)],
    "py": [(0, 0), (0.03, -2), (0.06, -2.5), (0.11, 6), (0.16, 6.6), (0.28, 5), (0.36, 2.4), (0.43, 3), (0.51, 0)],
    "torso": [(0, 0), (0.035, -13), (0.07, -8), (0.13, 17), (0.20, 19), (0.30, 15), (0.42, 5), (0.51, 0)],
    "head": [(0, 0), (0.035, 7), (0.13, -10), (0.30, -9), (0.42, -3), (0.51, 0)],
    "hair": [(0, 0), (0.04, -20), (0.10, -30), (0.17, 14), (0.26, 4), (0.36, 14), (0.46, 5), (0.51, 0)],
    "slide": [(0, 0), (0.08, 1), (0.13, 5), (0.27, 5), (0.33, 0.5), (0.51, 0)],
}
DG_FOOT = {"l": [(-1, 0.012, 0.0, 0), (0.115, 0.31, -13.0, 4.0), (0.41, 9, 0.0, 4.0)], "r": [(-1, 0.02, 0.0, 0), (0.085, 0.385, -21.5, 6.0), (0.505, 9, 0.0, 4.0)]}


def dg_body(t):
    if t < 0.11:
        return -DG_WAY * (1 - 2 ** (-10 * t / 0.11)) if t > 0 else 0.0
    if t < 0.31:
        return -DG_WAY
    u = min(1.0, (t - 0.31) / 0.20)
    return -DG_WAY * (1 - (2 * u * u if u < 0.5 else 1 - (2 - 2 * u) ** 2 / 2))


def dg_foot(side, t):
    b, pl = dg_body(t), DG_FOOT[side]
    for i, (a, z, x, _) in enumerate(pl):
        if a <= t <= z:
            return x - b, 0.0
        if i + 1 < len(pl) and z < t < pl[i + 1][0]:
            u, n = (t - z) / (pl[i + 1][0] - z), pl[i + 1]
            return x + (n[2] - x) * u * (2 - u) - b, -n[3] * math.sin(math.pi * u)
    return pl[-1][2] - b, 0.0


def dg_pose(t):
    c = {k: smooth_at(v, t) for k, v in DG_CH.items()}
    h = c["hair"]
    return {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35),
            "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.25), "tasset_c": (0, 0, -h * 0.25), "slide": c["slide"], "blade": (0.0, 0.0),
            "feet": {s: dg_foot(s, t) for s in "lr"}}


DG_N = 61
A["parry_dodge"] = clip([(i * DG_DUR / DG_N, dg_pose(i * DG_DUR / DG_N), "l") for i in range(DG_N + 1)], DG_DUR, ramp="fire", blend=0.0)
A["parry_dodge"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["parry_dodge"]["tracks"]]
