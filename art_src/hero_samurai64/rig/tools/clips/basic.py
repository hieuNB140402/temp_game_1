# Twin Slash (the owner's call, 2026-12-22: "Rút kiếm chém đôi"), clip "basic_twin", motion "march": a low run with the katana sheathed, the draw is a level cut
# (0.40 s, on the damage), the blade rides on up behind his head and falls in a diagonal second cut (0.62 s), chiburi, and it is home again on the steps back.
# Baked at 60 keys a second from channels (art px, degrees); the feet stay planted on the stones: WAY is the road they are planned for.
TWIN = dict(DUR=1.14, WAY=73.7, BACK0=0.82, BACK1=1.12, GO1=0.36)
TWIN_GO = [(0, 0), (0.055, 0), (0.10, 0.07), (0.15, 0.24), (0.24, 0.62), (0.31, 0.90), (0.36, 1.0), (9, 1.0)]
TWIN_FOOT = {"l": [(-1, 0.05, 46.5), (0.13, 0.19, 66.0), (0.31, 9, 125.0)], "r": [(-1, 0.10, 23.0), (0.21, 0.27, 88.0), (0.36, 9, 92.0)]}
TWIN_SWEEP = [(0.345, 172), (0.36, 150), (0.374, 105), (0.387, 48), (0.40, 6), (0.44, -14), (0.47, -18)]     # the draw cut round him, seen from a little above
TWIN_CH = {
    "px": [(0, 0), (0.05, -2.5), (0.14, 1), (0.30, -1), (0.36, -2), (0.40, 4), (0.46, 5), (0.54, 0), (0.62, 6), (0.70, 6), (0.80, 3), (0.94, 0), (1.14, 0)],
    "py": [(0, 0.5), (0.05, 5), (0.13, 4), (0.17, 5.4), (0.23, 4), (0.28, 5.6), (0.34, 4.6), (0.40, 4.8), (0.47, 4), (0.54, 1.5), (0.62, 5.6), (0.70, 5), (0.80, 2.4), (0.96, 1.4), (1.14, 0)],
    "torso": [(0, 1), (0.05, 14), (0.14, 24), (0.30, 25), (0.345, 20), (0.40, 9), (0.47, 6), (0.54, -9), (0.62, 17), (0.70, 15), (0.80, 6), (0.96, 3), (1.14, 0)],
    "head": [(0, 0), (0.05, -8), (0.14, -15), (0.30, -16), (0.40, -4), (0.47, -2), (0.54, 6), (0.62, -9), (0.70, -8), (0.80, -3), (1.14, 0)],
    "hair": [(0, 0), (0.06, 10), (0.15, 26), (0.30, 32), (0.38, 8), (0.42, -22), (0.50, 2), (0.56, 14), (0.63, -20), (0.72, -4), (0.86, -14), (1.0, -6), (1.14, 0)],
    "handx": [(0.33, 0), (0.35, 1), (0.375, 5), (0.40, 13), (0.45, 14), (0.49, 9), (0.54, -3), (0.58, 4), (0.62, 12), (0.70, 11), (0.76, 9), (0.82, 8), (0.90, 4), (0.97, 0), (1.14, 0)],
    "handy": [(0.33, 0), (0.35, 0), (0.375, 1), (0.40, -3), (0.45, -5), (0.49, -14), (0.54, -20), (0.58, -13), (0.62, 0), (0.70, 1), (0.76, -2), (0.82, 1), (0.90, -1), (0.97, 0), (1.14, 0)],
    "kat": [(0.47, -18), (0.50, -70), (0.545, -148), (0.57, -110), (0.595, -40), (0.62, 38), (0.655, 52), (0.70, 50), (0.735, 18), (0.77, 66), (0.82, 62), (0.90, 118), (0.97, 154), (1.14, 154)],
    "slide": [(0, 0), (0.05, 1.5), (0.30, 3.5), (0.34, 6), (0.97, 3), (1.05, 0), (1.14, 0)],
}


def twin_at(keys, t, lin=False):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            u = u if lin or b - a < 0.045 else u * u * (3 - 2 * u)
            return va + (vb - va) * u
    return keys[-1][1]


def twin_step(t):
    """The moment of the way there that body and feet show: on the way back it runs in reverse."""
    return t if t <= TWIN["BACK0"] else max(0.0, TWIN["GO1"] * (1 - (t - TWIN["BACK0"]) / (TWIN["BACK1"] - TWIN["BACK0"])))


def twin_way(t):
    return twin_at(TWIN_GO, twin_step(t), True)


def twin_foot(side, t):
    f, b, pl = twin_step(t), twin_way(t) * TWIN["WAY"], TWIN_FOOT[side]
    for i, (a, z, x) in enumerate(pl):
        if a <= f <= z:
            return x - b - ANKLE[side][0], 0.0
        if i + 1 < len(pl) and z < f < pl[i + 1][0]:
            u = (f - z) / (pl[i + 1][0] - z)
            return x + (pl[i + 1][2] - x) * u * u * (3 - 2 * u) - b - ANKLE[side][0], -5.5 * math.sin(math.pi * u)
    return pl[-1][2] - b - ANKLE[side][0], 0.0


def twin_pose(t):
    c = {k: twin_at(v, t) for k, v in TWIN_CH.items()}
    h = c["hair"]
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.3), "sode_l": (0, 0, h * 0.3),
         "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2), "feet": {s: twin_foot(s, t) for s in "lr"}}
    if t < 0.345 or t > 0.97:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    ln = 1.0
    if t <= 0.47:
        phi = math.radians(twin_at(TWIN_SWEEP, t, True))
        x, y = math.cos(phi), 0.3 * math.sin(phi) + 0.04
        c["kat"], ln = math.degrees(math.atan2(y, x)), max(0.4, math.hypot(x, y)) * min(1.0, 0.35 + (t - 0.345) / 0.03)
    elif t < 0.50:
        a = math.degrees(math.atan2(0.3 * math.sin(math.radians(-18)) + 0.04, math.cos(math.radians(-18))))
        c["kat"] = a + (-70 - a) * (t - 0.47) / 0.03
    if t > 0.90:
        ln = max(0.0, 1 - (t - 0.90) / 0.07)
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(ln, 1.0 if ln > 0.05 else 0.0))


TWIN_N = int(round(TWIN["DUR"] * 60))
A["basic_twin"] = clip([(i / 60, twin_pose(i / 60), "l") for i in range(TWIN_N + 1)], TWIN["DUR"], ramp="fire", z=BLADE_Z,
                       fx={"flame": [[0, 0], [0.33, 0.3], [0.38, 1.6], [0.48, 0.7], [0.56, 0.9], [0.62, 2.0], [0.76, 0.5], [0.95, 0]], "sparks": [[0, 0], [0.34, 0.6], [0.4, 2.0], [0.5, 0.6], [0.62, 2.2], [0.8, 0.3], [0.95, 0]]})
A["basic_twin"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["basic_twin"]["tracks"]]
A["basic_twin"]["march"] = [[round(i / 60, 4), round(twin_way(i / 60), 4)] for i in range(TWIN_N + 1)]
