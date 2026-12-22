# Reverse Scale Riposte (the owner's call, 2026-12-22: "Bật người theo nhát hất"), clip "skill_riposte", motion "march": he sinks deep behind the scabbard, fire leaking at its
# mouth (to 0.28 s), crosses in one bound just over the stones, draws under himself and leaves the ground with the reverse cut (0.44 s, the damage), the katana flung up
# over his head at the top (0.55); lands on a deep front knee (0.68), the blade swung down beside him, holds, flicks, then steps back home sheathing it. 1.36 s.
RP = {"WAY": 87.0, "BACK0": 0.92, "BACK1": 1.24, "GO1": 0.42, "go": [(0, 0), (0.28, 0), (0.31, 0.03), (0.34, 0.14), (0.37, 0.42), (0.40, 0.86), (0.42, 1.0), (9, 1.0)],
      "feet": {"l": [(-1, 0.315, 50.5), (0.415, 9, 139.5)], "r": [(-1, 0.335, 17.0), (0.43, 9, 103.0)]}}
RP_BACK = {"l": [(-1, 0.0, 139.5), (0.09, 0.17, 98.0), (0.28, 9, 46.5)], "r": [(-1, 0.07, 103.0), (0.17, 0.25, 48.0), (0.36, 9, 23.0)]}    # the steps home, from BACK0
RP_DUR = 1.36
RP_CH = {
    "px": [(0, 0), (0.06, -2), (0.14, -4.5), (0.28, -6), (0.33, 0), (0.41, 3), (0.45, 6), (0.55, 3), (0.68, 3), (0.86, 2.5), (1.0, 0), (1.36, 0)],
    "py": [(0, 0), (0.06, 5), (0.14, 9), (0.28, 11), (0.34, 9), (0.41, 9), (0.44, 1), (0.48, -1), (0.58, 0), (0.65, 3), (0.69, 12), (0.75, 9.5), (0.86, 9), (0.94, 4.5), (1.24, 1.5), (1.36, 0)],
    "torso": [(0, 0), (0.06, 14), (0.14, 28), (0.28, 34), (0.34, 48), (0.40, 42), (0.44, 8), (0.49, -14), (0.57, -12), (0.65, 6), (0.69, 26), (0.76, 20), (0.86, 18), (0.95, 5), (1.24, 3), (1.36, 0)],
    "head": [(0, 0), (0.06, -8), (0.14, -18), (0.28, -22), (0.34, -34), (0.40, -30), (0.44, -14), (0.49, -8), (0.57, 2), (0.69, -10), (0.76, -16), (0.86, -14), (0.95, -2), (1.1, 6), (1.24, 2), (1.36, 0)],
    "hair": [(0, 0), (0.06, 10), (0.16, 16), (0.28, 10), (0.36, 42), (0.42, 38), (0.47, -30), (0.55, -8), (0.62, 34), (0.68, 30), (0.73, -22), (0.80, 4), (0.92, 0), (1.02, -18), (1.18, -10), (1.36, 0)],
    "up": [(0, 0), (0.335, 0), (0.36, 2.5), (0.40, 2), (0.425, 0), (0.45, 6), (0.48, 13), (0.52, 17), (0.555, 18), (0.60, 14), (0.64, 7), (0.68, 0), (1.36, 0)],
    "handx": [(0.36, 0), (0.385, 4), (0.405, 8), (0.425, 11), (0.445, 11), (0.48, 8), (0.57, 6), (0.63, 11), (0.69, 12), (0.76, 9), (0.86, 9), (0.90, 13), (0.94, 11), (1.02, 7), (1.10, 0), (1.36, 0)],
    "handy": [(0.36, 0), (0.385, 1), (0.405, 1), (0.425, -3), (0.445, -11), (0.48, -20), (0.57, -20), (0.63, -13), (0.69, 0), (0.76, 1), (0.86, 1), (0.90, -4), (0.94, 1), (1.02, 1), (1.10, 0), (1.36, 0)],
    "kat": [(0.36, 154), (0.385, 146), (0.40, 118), (0.415, 42), (0.445, -58), (0.48, -88), (0.57, -94), (0.63, -48), (0.69, 34), (0.76, 44), (0.86, 42), (0.90, 4), (0.94, 58), (0.97, 54), (1.03, 116), (1.10, 154), (1.36, 154)],
    "slide": [(0, 0), (0.06, 2), (0.28, 3.5), (0.36, 6), (1.10, 3.5), (1.18, 0), (1.36, 0)],
}


def rp_road(t):
    """The share of the way at t: there on the bound (RP["go"]), home at an even walk."""
    u = max(0.0, min(1.0, (t - RP["BACK0"]) / (RP["BACK1"] - RP["BACK0"])))
    return road(RP, t)[0] if t < RP["BACK0"] else 1 - (0.55 * u + 0.45 * u * u * (3 - 2 * u))


def rp_foot(side, t):
    if t < RP["BACK0"]:
        return road_foot(RP, side, t)
    w, f = rp_road(t), t - RP["BACK0"]
    b, pl = w * RP["WAY"] + ANKLE[side][0], RP_BACK[side]
    for i, (a, z, x) in enumerate(pl):
        if a <= f <= z:
            return x - b, 0.0
        if i + 1 < len(pl) and z < f < pl[i + 1][0]:
            u = (f - z) / (pl[i + 1][0] - z)
            return x + (pl[i + 1][2] - x) * u * u * (3 - 2 * u) - b, -4.0 * math.sin(math.pi * u)
    return pl[-1][2] - b, 0.0


def rp_pose(t):
    c = {k: quick_at(v, t) for k, v in RP_CH.items()}
    h, air = c["hair"], max(0.0, min(1.0, c["up"] / 14)) if t > 0.43 else 0.0
    feet = {s: rp_foot(s, t) for s in "lr"}
    feet = {"l": (feet["l"][0] - 4 * air, feet["l"][1] - 9 * air), "r": (feet["r"][0] + 7 * air, feet["r"][1] + 1.0 * air)}     # in the air: the front knee drawn up, the back leg trailing
    p = {"root": (0, -c["up"]), "pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.25), "tasset_c": (0, 0, -h * 0.25), "feet": feet}
    if t < 0.36 or t > 1.10:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    ln = min(1.0, 0.3 + (t - 0.36) / 0.05) if t < 0.6 else max(0.0, min(1.0, 1 - (t - 1.03) / 0.07))
    if 0.39 < t < 0.42:
        ln = min(ln, 0.55)                                                    # round past us
    p.update(hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(ln, 1.0 if ln > 0.05 else 0.0))
    if 0.40 < t < 0.88:
        p["two"] = True
    return p


RP_N = int(round(RP_DUR * 120))
A["skill_riposte"] = clip([(i / 120, rp_pose(i / 120), "l") for i in range(RP_N + 1)], RP_DUR, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.06, 0.6], [0.28, 1.5], [0.38, 1.6], [0.445, 2.2], [0.6, 1.6], [0.76, 1.0], [0.92, 0.6], [1.05, 0]],
        "sparks": [[0, 0], [0.08, 0.6], [0.26, 1.2], [0.4, 1.4], [0.445, 2.4], [0.6, 1.0], [0.88, 0.4], [0.92, 1.4], [1.0, 0]],
        "heat": [[0, 0], [0.1, 0.6], [0.26, 1.2], [0.445, 1.4], [0.76, 1.0], [1.1, 0.3], [1.36, 0.2]]})
A["skill_riposte"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_riposte"]["tracks"]]
A["skill_riposte"]["march"] = [[round(i / 60, 4), round(rp_road(i / 60), 4)] for i in range(int(RP_DUR * 60) + 2)]
SMEARS.append(("skill_riposte", 0.40, 0.445, 95.0))
