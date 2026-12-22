# Hell Rush (the owner's call, 2026-12-22: "Lao sát đất, phanh, tra kiếm"), clip "skill_rush2", motion "pierce" (away at 0.14 s, through the enemy at 0.34 s, at
# 1.12 s he is gone from there and back at home, HeroStateFx.blink_home). He drops onto his front leg, flies in stretched out just over the stones with the katana ripping level through the enemy, brakes on his heels with his
# back to it, stands with the thin cut hanging behind him, flicks the blade and sheathes it: at the click (0.87 s, the damage) the cut falls apart in two.
RS_BLINK, RS_DUR = 1.20, 1.46                                    # moved while he is not seen
RS = {
    "px": [(0, 0), (0.08, -4), (0.14, -5), (0.22, 2), (0.30, 5), (0.34, 6), (0.40, -3), (0.52, -2), (0.66, 0), (1.46, 0)],
    "py": [(0, 0), (0.08, 8), (0.14, 10), (0.22, 9), (0.30, 9), (0.34, 9), (0.40, 6), (0.52, 4.5), (0.66, 2.5), (0.88, 1.5), (1.0, 0), (1.20, 0), (1.26, 4), (1.46, 0)],
    "torso": [(0, 0), (0.08, 22), (0.14, 28), (0.20, 50), (0.30, 54), (0.34, 46), (0.40, -12), (0.52, -5), (0.66, 3), (0.86, 2), (1.0, 0), (1.20, 0), (1.27, 8), (1.46, 0)],
    "head": [(0, 0), (0.08, -14), (0.14, -18), (0.20, -36), (0.30, -40), (0.34, -34), (0.40, 6), (0.52, 6), (0.62, 10), (0.80, 10), (0.90, 2), (1.0, 0), (1.27, -4), (1.46, 0)],
    "hair": [(0, 0), (0.08, 14), (0.14, 8), (0.20, 40), (0.32, 44), (0.39, -34), (0.48, 6), (0.58, -8), (0.70, 0), (0.88, -8), (1.02, 0), (1.20, 0), (1.27, 20), (1.36, -8), (1.46, 0)],
    "handx": [(0.23, 0), (0.27, 5), (0.30, 9), (0.34, 13), (0.42, 14), (0.52, 13), (0.64, 11), (0.68, 12), (0.72, 10), (0.80, 4), (0.87, 0), (1.46, 0)],
    "handy": [(0.23, 0), (0.27, -1), (0.30, -2), (0.34, -3), (0.42, -3), (0.52, 0), (0.64, 1), (0.68, -4), (0.72, 1), (0.80, -1), (0.87, 0), (1.46, 0)],
    "kat": [(0.23, 0), (0.30, 0), (0.34, -5), (0.42, -8), (0.52, 24), (0.64, 34), (0.68, 2), (0.72, 58), (0.75, 56), (0.80, 118), (0.87, 154), (1.46, 154)],
    "slide": [(0, 0), (0.14, 3), (0.23, 6), (0.87, 4), (0.93, 0), (1.46, 0)],
    "rx": [(0, 0), (0.34, 0), (0.44, 5), (0.48, 5.5), (9, 5.5)],                                      # the skid past the enemy
}
RS_FOOT = {                                                       # (t, dx, dy)
    "l": [(0, 0, 0), (0.08, 7, 0), (0.14, 9, 0), (0.20, 10, -6), (0.31, 13, -7), (0.36, 11, 0), (0.74, 11, 0), (0.80, 6, -3), (0.86, 1, 0), (1.0, 0, 0), (1.46, 0, 0)],
    "r": [(0, 0, 0), (0.08, -4, 0), (0.15, -6, 0), (0.20, -14, -5), (0.31, -17, -8), (0.37, -5, 0), (0.88, -5, 0), (0.93, 0, -2), (1.46, 0, 0)]}


def rs_pose(t):
    c = {k: quick_at(v, t) for k, v in RS.items()}
    h = c["hair"]
    fl = max(0.0, min(1.0, (t - 0.15) / 0.05)) * max(0.0, min(1.0, (0.36 - t) / 0.03))
    p = {"root": (c["rx"] if t < RS_BLINK else 0.0, -2.5 * fl), "pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h),
         "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35), "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2),
         "feet": {s: tuple(quick_at([(k[0], k[i]) for k in RS_FOOT[s]], t) for i in (1, 2)) for s in "lr"}}
    if t < 0.23 or t > 0.87:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    ln = min(1.0, 0.2 + (t - 0.23) / 0.05) if t < 0.6 else max(0.0, min(1.0, 1 - (t - 0.80) / 0.07))
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(ln, 1.0 if ln > 0.05 else 0.0))


A["skill_rush2"] = clip([(i / 120, rs_pose(i / 120), "l") for i in range(int(RS_DUR * 120) + 1)], RS_DUR, ramp="fire", z=BLADE_Z,
                        fx={"flame": [[0, 0.2], [0.12, 1.0], [0.26, 1.6], [0.34, 2.0], [0.5, 0.9], [0.75, 0.3], [0.86, 0]], "sparks": [[0, 0], [0.24, 0.8], [0.34, 2.0], [0.5, 0.4], [0.86, 0]],
                            "heat": [[0, 0.3], [0.14, 1.0], [0.4, 1.0], [1.0, 0.2]]})
A["skill_rush2"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_rush2"]["tracks"]]
