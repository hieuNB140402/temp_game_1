# Hell Rush (the owner's calls: 2026-12-22 "Lao sát đất, phanh, tra kiếm", 2026-12-24 "Kiếm tra vào bao chỉ khi về vị trí cũ"), clip "skill_rush2", motion
# "pierce" (away at 0.14 s, through the enemy at 0.34 s; at 1.12 s the pit opens, at 1.40 the hands have hold of him and at 1.52 they draw him down through the gate, HeroStateFx.gate_home). He drops onto his front
# leg, flies in stretched out just over the stones with the katana ripping level through the enemy, brakes on his heels with his back to it, stands with the
# thin cut hanging behind him and the sword still out, lifts it and flicks it down: at the flick (0.87 s, the damage) the cut tears open. He keeps the sword
# in his hand through the gate and sheathes it at home (the clip "skill_step_home").
RS_BLINK, RS_DUR = 1.71, 1.86                                    # moved while he is not seen
RS = {
    "px": [(0, 0), (0.08, -4), (0.14, -5), (0.22, 2), (0.30, 5), (0.34, 6), (0.40, -3), (0.52, -2), (0.66, 0), (1.30, 0), (1.38, -1.5), (1.44, 1), (1.50, -1), (1.70, 0), (1.86, 0)],
    "py": [(0, 0), (0.08, 8), (0.14, 10), (0.22, 9), (0.30, 9), (0.34, 9), (0.40, 6), (0.52, 4.5), (0.66, 2.5), (0.80, 1.5), (0.87, 4.5), (1.0, 3.5), (1.26, 3), (1.34, 3.5), (1.40, 7), (1.50, 6), (1.56, 9), (1.86, 9)],
    "torso": [(0, 0), (0.08, 22), (0.14, 28), (0.20, 50), (0.30, 54), (0.34, 46), (0.40, -12), (0.52, -5), (0.66, 3), (0.80, -4), (0.87, 9), (0.95, 6), (1.26, 4), (1.34, 3), (1.40, 15), (1.50, 9), (1.56, 16), (1.86, 16)],
    "head": [(0, 0), (0.08, -14), (0.14, -18), (0.20, -36), (0.30, -40), (0.34, -34), (0.40, 6), (0.52, 6), (0.62, 10), (0.80, 8), (0.87, -2), (1.26, 0), (1.34, 1), (1.40, -10), (1.50, -4), (1.86, -4)],
    "hair": [(0, 0), (0.08, 14), (0.14, 8), (0.20, 40), (0.32, 44), (0.39, -34), (0.48, 6), (0.58, -8), (0.70, 0), (0.80, 6), (0.88, -20), (0.98, 6), (1.26, 2), (1.34, 0), (1.40, -22), (1.50, 8), (1.60, -26), (1.86, -26)],
    "handx": [(0.23, 0), (0.27, 5), (0.30, 9), (0.34, 13), (0.42, 14), (0.52, 13), (0.68, 11), (0.80, 9), (0.87, 14), (0.96, 12), (1.86, 12)],
    "handy": [(0.23, 0), (0.27, -1), (0.30, -2), (0.34, -3), (0.42, -3), (0.52, 0), (0.68, 1), (0.80, -9), (0.87, 1), (0.96, 1), (1.86, 1)],
    "kat": [(0.23, 0), (0.30, 0), (0.34, -5), (0.42, -8), (0.52, 24), (0.68, 34), (0.80, -38), (0.87, 60), (0.91, 50), (0.98, 54), (1.86, 54)],
    "slide": [(0, 0), (0.14, 3), (0.23, 6), (0.60, 4), (1.86, 3)],
    "rx": [(0, 0), (0.34, 0), (0.44, 5), (0.48, 5.5), (9, 5.5)],                                      # the skid past the enemy
}
RS_FOOT = {                                                       # (t, dx, dy)
    "l": [(0, 0, 0), (0.08, 7, 0), (0.14, 9, 0), (0.20, 10, -6), (0.31, 13, -7), (0.36, 11, 0), (1.86, 11, 0)],
    "r": [(0, 0, 0), (0.08, -4, 0), (0.15, -6, 0), (0.20, -14, -5), (0.31, -17, -8), (0.37, -5, 0), (1.86, -5, 0)]}


def rs_pose(t):
    c = {k: quick_at(v, t) for k, v in RS.items()}
    h = c["hair"]
    fl = max(0.0, min(1.0, (t - 0.15) / 0.05)) * max(0.0, min(1.0, (0.36 - t) / 0.03))
    p = {"root": (c["rx"] if t < RS_BLINK else 0.0, -2.5 * fl), "pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h),
         "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35), "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2),
         "feet": {s: tuple(quick_at([(k[0], k[i]) for k in RS_FOOT[s]], t) for i in (1, 2)) for s in "lr"}}
    if t < 0.23:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    ln = min(1.0, 0.2 + (t - 0.23) / 0.05)
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(ln, 1.0 if ln > 0.05 else 0.0))


A["skill_rush2"] = clip([(i / 120, rs_pose(i / 120), "l") for i in range(int(RS_DUR * 120) + 1)], RS_DUR, ramp="fire", z=BLADE_Z,
                        fx={"flame": [[0, 0.2], [0.12, 1.0], [0.26, 1.6], [0.34, 2.0], [0.5, 0.9], [0.75, 0.6], [0.84, 1.4], [0.9, 1.8], [1.1, 0.7]], "sparks": [[0, 0], [0.24, 0.8], [0.34, 2.0], [0.5, 0.4], [0.82, 0.3], [0.87, 1.8], [1.0, 0.2]],
                            "heat": [[0, 0.3], [0.14, 1.0], [0.4, 1.0], [1.0, 0.2]]})
A["skill_rush2"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_rush2"]["tracks"]]
