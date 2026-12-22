# Hellfire Mark (the owner's call, 2026-12-22: "Rút chém hất ấn"), clip "skill_mark", motion "stay", impactMs 800, stayMs 1220. He sinks and turns away behind the
# scabbard with the thumb on the tsuba (to 0.22 s), steps in and draws into one round cut from below, the hips coming round with it: the burning brand is flung
# off the point as it comes up past the enemy's chest (0.30 s), the blade runs on over his shoulder and settles with the point on him while the brand sears in
# (0.40 s) and its fire climbs; then the blade turns under, the back runs along the scabbard's mouth and the steel slides home, his eyes down on it: the tsuba
# clicks at 0.80 s and the mark ignites (the impact); he straightens and looks up at it. Effects: fx/make_mark_fx.py (the brand leaves the point as this clip has it).
MK_DUR = 1.22
MK_CH = {
    "px": [(0, 0), (0.08, -2), (0.20, -4.5), (0.25, -1), (0.30, 7), (0.36, 8), (0.50, 7.5), (0.62, 4.5), (0.80, 1), (0.95, 0), (1.22, 0)],
    "py": [(0, 0), (0.08, 4), (0.20, 8.5), (0.25, 7.5), (0.30, 4.5), (0.36, 5.5), (0.50, 5), (0.62, 3.5), (0.77, 2.5), (0.81, 3.6), (0.95, 0.5), (1.08, 0), (1.22, 0)],
    "torso": [(0, 0), (0.08, 12), (0.20, 27), (0.25, 22), (0.30, 4), (0.36, -7), (0.50, -4), (0.62, 5), (0.78, 9), (0.82, 11), (0.95, -1), (1.08, -2), (1.22, 0)],
    "head": [(0, 0), (0.08, -7), (0.20, -18), (0.30, -8), (0.36, 0), (0.50, -1), (0.62, 3), (0.78, 7), (0.83, 7), (0.95, -5), (1.08, -5), (1.22, 0)],
    "hair": [(0, 0), (0.08, 10), (0.20, 14), (0.26, 24), (0.30, 8), (0.35, -28), (0.43, -8), (0.50, -12), (0.62, 6), (0.78, -3), (0.83, 6), (0.95, -6), (1.08, 2), (1.22, 0)],
    "handx": [(0.22, 0), (0.25, 7), (0.275, 12), (0.30, 13), (0.35, 9), (0.42, 12), (0.50, 12), (0.56, 12), (0.62, 8), (0.69, 2), (0.74, 0)],
    "handy": [(0.22, 0), (0.25, -3), (0.275, -4), (0.30, -8), (0.35, -15), (0.42, -10), (0.50, -10), (0.56, -4), (0.62, -4), (0.69, 0), (0.74, 0)],
    "kat": [(0.22, 154), (0.24, 140), (0.258, 98), (0.275, 44), (0.30, -20), (0.35, -62), (0.42, -16), (0.50, -13), (0.56, 36), (0.62, 104), (0.69, 150), (0.74, 154)],
    "len": [(0.22, 0.25), (0.25, 0.6), (0.275, 1.0), (0.62, 1.0), (0.69, 0.8), (0.735, 0.25), (0.745, 0)],
    "slide": [(0, 0), (0.08, 2), (0.20, 3.5), (0.22, 6), (0.745, 4.0), (0.775, 2.2), (0.80, 0), (1.22, 0)],
    "front": [(0, 0), (0.22, 0), (0.29, 12), (0.60, 12), (0.76, 2), (0.95, 0), (1.22, 0)],
    # the back foot comes after the step
    "back": [(0, 0), (0.08, -3), (0.80, -3), (0.93, 0), (1.22, 0)],
}


def mk_pose(t):
    c = {k: quick_at(v, t) for k, v in MK_CH.items()}
    h = c["hair"]
    lift = 3.5 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.22) / 0.07)))    # the front foot leaves the stones on the step in
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.25), "tasset_c": (0, 0, -h * 0.25), "feet": {"l": (c["front"], -lift - 2.5 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.60) / 0.16)))), "r": (c["back"], 0)}}
    if t < 0.22 or t > 0.745:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    p.update(hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(c["len"], 1.0 if c["len"] > 0.05 else 0.0))
    return p


MK_N = int(round(MK_DUR * 120))
A["skill_mark"] = clip([(i / 120, mk_pose(i / 120), "l") for i in range(MK_N + 1)], MK_DUR, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.08, 0.6], [0.2, 1.3], [0.26, 1.5], [0.31, 2.0], [0.42, 1.4], [0.56, 0.9], [0.7, 0.4], [0.78, 0]],
        "sparks": [[0, 0], [0.08, 0.6], [0.2, 1.2], [0.30, 2.4], [0.42, 1.0], [0.6, 0.3], [0.78, 0.4], [0.80, 1.4], [0.9, 0]],
        "heat": [[0, 0], [0.12, 0.6], [0.30, 1.2], [0.56, 0.8], [0.9, 0.2]]})
A["skill_mark"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_mark"]["tracks"]]
