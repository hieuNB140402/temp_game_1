# He comes into the fight (the owner, 2026-12-25: "Tu mat dat, 1 vet cat toac tao ra 1 ho dia nguc, samurai nhay len tu long dat roi tiep dat"), clip "enter" (UnitEntrance;
# fx/ink/enter.py). The stones are cut open from below (0.02 s) and torn into a pit; he shoots up out of it stretched behind his blade (0.44 s, rig.json "enter": "rise" and
# "path" carry him), draws his knees up at the top (0.78), and comes down with the falling cut on his front foot (1.03). He stays down on it, shakes the fire off and
# sheathes: the guard meets the mouth at 1.96 s (NOTO), and what is left of the pit's fire is back in him.
EN_DUR, EN_LAND, EN_LATE = 2.36, 1.03, 0.10     # EN_LATE: the pit gapes that long before he comes (the tables below count from there)
EN = {
    "px": [(0, 1), (0.42, 1.5), (0.62, -1), (0.80, -2), (0.90, 3), (0.93, 5), (1.00, 7), (1.20, 7), (1.34, 5), (1.52, 1.6), (1.86, 0.6), (1.94, 0.8), (2.26, 0)],
    "py": [(0, -1.5), (0.42, -1.5), (0.62, 0.5), (0.80, 0), (0.90, 1), (0.93, 6.5), (0.965, 12.5), (1.05, 11.4), (1.20, 10.4), (1.34, 7), (1.52, 3.4), (1.84, 2.2), (1.89, 3.6), (2.04, 1.6), (2.26, 0)],
    "torso": [(0, 4), (0.44, 2), (0.62, -9), (0.80, -15), (0.87, 0), (0.93, 27), (0.975, 39), (1.06, 35), (1.20, 30), (1.34, 17), (1.52, 7), (1.84, 6), (1.89, 9), (2.06, 2), (2.26, 0)],
    "head": [(0, -10), (0.44, -11), (0.62, 0), (0.80, 5), (0.93, -10), (0.99, -18), (1.20, -15), (1.34, -8), (1.52, -1), (1.84, 1), (1.90, 4), (2.08, -2), (2.26, 0)],
    "hair": [(0, 30), (0.44, 34), (0.60, 14), (0.74, -20), (0.90, -40), (0.96, -30), (1.03, 14), (1.14, -6), (1.26, -4), (1.31, 2), (1.38, -20), (1.52, 3), (1.72, -5), (1.86, -2), (1.94, 12), (2.10, -4), (2.26, 0)],
    "handx": [(0, 3), (0.46, 3), (0.62, 0), (0.80, -4), (0.87, 5), (0.925, 14), (1.20, 14.5), (1.29, 11), (1.34, 13), (1.50, 11), (1.68, 0), (2.26, 0)],
    "handy": [(0, -17), (0.46, -17), (0.62, -20), (0.80, -21), (0.87, -13), (0.925, 0), (1.20, 1.5), (1.29, -4), (1.34, 1), (1.50, 0), (1.68, 0), (2.26, 0)],
    "kat": [(0, -84), (0.46, -86), (0.62, -118), (0.80, -158), (0.85, -128), (0.89, -46), (0.925, 34), (0.96, 48), (1.02, 42), (1.20, 44), (1.285, 2), (1.33, 62), (1.38, 55), (1.54, 60), (1.70, 154), (2.26, 154)],
}
# the feet from their places (art px): trailing behind him, drawn up, reaching for the floor
EN_FEET = {"lx": [(0, -1), (0.46, -1), (0.64, 5), (0.80, 6), (0.90, 9), (0.93, 10), (1.38, 10), (1.54, 0), (2.26, 0)], "ly": [(0, 1.5), (0.46, 1.5), (0.64, -12), (0.80, -11), (0.90, -1), (0.93, 0), (2.26, 0)],
           "rx": [(0, -4), (0.46, -5), (0.64, -3), (0.80, -5), (0.93, -8), (1.52, -8), (1.68, 0), (2.26, 0)], "ry": [(0, 2.5), (0.46, 2), (0.64, -9), (0.80, -12), (0.90, -4), (0.94, 0), (2.26, 0)]}


def en_pose(t):
    t = max(0.0, t - EN_LATE)
    c = {k: quick_at(v, t) for k, v in EN.items()}
    f = {k: quick_at(v, t) for k, v in EN_FEET.items()}
    h = c["hair"]
    a, b = max(0.0, min(1.0, (t - 1.38) / 0.16)), max(0.0, min(1.0, (t - 1.52) / 0.16))
    air = max(0.0, 1 - abs(t - 0.86) / 0.16)                    # the skirts lift as he falls
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.3), "sode_l": (0, 0, h * 0.3),
         "tasset_r": (0, 0, -h * 0.25 + 8 * air), "tasset_l": (0, 0, -h * 0.2 - 8 * air), "tasset_c": (0, 0, -h * 0.2),
         "feet": {"l": (f["lx"], f["ly"] - 3 * math.sin(math.pi * a)), "r": (f["rx"], f["ry"] - 2.5 * math.sin(math.pi * b))}}
    if t > 1.70:
        return dict(p, slide=0.0, blade=(0.0, 0.0))
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(1.0, 1.0), **({"two": True} if 0.60 < t < 1.22 else {}))


_late = lambda ks: [[round(k + EN_LATE, 3) if k else 0, v] for k, v in ks]
A["enter"] = clip([(i / 120, en_pose(i / 120), "l") for i in range(int(round(EN_DUR * 120)) + 1)], EN_DUR, ramp="fire", z=BLADE_Z,
                  fx={"flame": _late([[0, 1.8], [0.60, 2.2], [0.93, 2.6], [1.10, 1.6], [1.27, 1.4], [1.37, 0.5], [1.7, 0.2], [1.84, 0]]),
                      "sparks": _late([[0, 1.4], [0.60, 1.4], [0.93, 2.8], [1.10, 0.6], [1.28, 0.8], [1.33, 2.4], [1.44, 0.3], [1.84, 0.4], [1.86, 1.8], [1.98, 0]]),
                      "heat": _late([[0, 1.4], [0.93, 1.5], [1.5, 0.8], [1.84, 1.3], [1.92, 0.6], [2.26, 0.2]])})
# the way of his feet, screen px from his place: up out of the pit, over its lip, down
EN_PIT, EN_UP, EN_TOP = -96.0, 0.52, 0.775


def en_path():
    out = [[0.0, EN_PIT, 0]]
    for i in range(18):
        t = EN_UP + (EN_LAND - EN_UP) * i / 17
        u = (t - EN_UP) / (EN_LAND - EN_UP)
        up = 1 - ((EN_TOP - t) / (EN_TOP - EN_UP)) ** 2 if t < EN_TOP else 1 - ((t - EN_TOP) / (EN_LAND - EN_TOP)) ** 2.3
        out.append([round(t, 3), round(EN_PIT * (1 - u) ** 1.15, 1), round(-275.0 * up, 1)])
    return out


A["enter"]["way"] = {"path": en_path(), "hidden": 0.44, "rise": [0.44, 0.08], "shakes": [[0.03, 7, 0.12], [0.42, 9, 0.16], [1.03, 22, 0.3]]}
