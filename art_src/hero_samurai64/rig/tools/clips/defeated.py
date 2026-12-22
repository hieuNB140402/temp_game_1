# Defeated (the owner's call, 2026-12-22: "Quỳ gối chống kiếm"): he reels, the back foot giving ground, drags the katana out and drives it into the stones as his
# knee slams down (0.42 s), both hands on the hilt; he holds, then the helmet sinks. The fire of the armour dies into ash. 1.3 s, held.
DF_KNEE = 0.42
DF = {
    "px": [(0, 0), (0.1, -4), (0.22, -5), (DF_KNEE, -1), (0.6, 0), (1.1, 1), (1.3, 1)],
    "py": [(0, 0), (0.1, 1.5), (0.22, 1), (0.31, 3), (DF_KNEE, 9.0), (0.47, 8.0), (0.55, 8.7), (0.8, 8.7), (1.12, 9.1), (1.3, 9.1)],
    "torso": [(0, 0), (0.1, -14), (0.22, -9), (DF_KNEE, 14), (0.49, 19), (0.6, 12), (0.8, 13), (1.12, 22), (1.3, 22)],
    "head": [(0, 0), (0.08, -16), (0.22, -6), (DF_KNEE, 4), (0.49, 14), (0.62, 0), (0.8, 2), (1.1, 20), (1.3, 19)],
    "hair": [(0, 0), (0.07, 20), (0.2, -8), (0.34, -24), (0.46, 18), (0.6, -4), (0.85, 0), (1.15, 8), (1.3, 7)],
    "gx": [(0, 0), (0.1, -5), (0.2, 0), (0.33, 8), (0.44, 9), (1.3, 9)],                  # the grip, on the screen
    "gy": [(0, 0), (0.1, 0), (0.2, -7), (0.33, -9), (0.44, 1.4), (0.49, 0.6), (0.55, 1.4), (1.3, 1.6)],
    "kat": [(0, 154), (0.1, 150), (0.2, 124), (0.33, 86), (0.44, 80), (1.3, 81)],
    "len": [(0, 0), (0.1, 0.3), (0.2, 1), (0.42, 1), (0.45, 0.93), (1.3, 0.93)],
}


def df_pose(t):
    c = {k: smooth_at(v, t) for k, v in DF.items()}
    h, u = c["hair"], max(0.0, min(1.0, (t - 0.26) / (DF_KNEE - 0.26)))
    step = max(0.0, min(1.0, (t - 0.03) / 0.14))
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.4), "sode_l": (0, 0, h * 0.4),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.2 - 8 * u), "tasset_c": (0, 0, -h * 0.2),
         "feet": {"r": (-7 * step, -2.5 * math.sin(math.pi * step)), "l": (0, 0)}, "knee": {"r": (u * u, 98, 187, 16)},
         "hand": (c["gx"] - c["px"], c["gy"] - c["py"]), "kat": c["kat"], "blade": (c["len"], 1.0 if t > 0.02 else 0.0)}
    if t > 0.3:
        p["two"] = True
    return p


A["defeated"] = clip([(i / 60, df_pose(i / 60), "l") for i in range(79)], 1.3, ramp="fire", z=BLADE_Z,
                     fx={"heat": [[0, 1], [0.42, 0.8], [1.1, 0.0]], "flame": [[0, 1.2], [0.2, 0.6], [0.42, 1.4], [0.8, 0.3], [1.1, 0]]})
A["defeated"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["defeated"]["tracks"]]
