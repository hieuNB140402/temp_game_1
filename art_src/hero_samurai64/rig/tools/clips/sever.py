# Soulsever (motion "pierce" with "vanish" and "blink"; the owner's call, 2026-12-22: "Tịch mịch rồi một nhát"), clip "skill_sever", impactMs 1040, 1.50 s.
#   0.00-0.14  he sinks very low behind the scabbard, head bowed
#   0.14-0.33  dead still; only the thumb moves: it pushes the tsuba out of the mouth (koiguchi, 0.26) and the steel gives a cold glint
#   0.33-0.44  the head comes up, the steel starts out of the mouth, and he is gone (SkillMotion hides him for the pass)
#   0.49-0.72  behind the enemy, his back to it: down on a deep front knee, the cut finished, the blade held out low, not a movement but the hair settling
#   0.72-0.92  he rises slowly, a turn of the wrist, the point to the mouth; 0.92-1.02 the steel slides home: the tsuba clicks
#   1.04       the impact: only now the cut opens on the enemy (make_sever_fx.py); he does not look back; 1.28 he is gone and stands at home (1.40)
SV_DUR, SV_GONE = 1.50, 1.33
SV_CH = {
    "px": [(0, 0), (0.07, -3), (0.14, -5.5), (0.36, -6), (0.42, -1), (0.46, 4), (0.72, 4), (0.86, 3), (0.94, 1.5), (1.28, 1.5), (SV_GONE, 1.5), (SV_GONE + 0.01, 0), (1.50, 0)],
    "py": [(0, 0), (0.07, 6), (0.14, 10.5), (0.36, 11.5), (0.42, 10), (0.46, 13.5), (0.56, 12), (0.72, 12), (0.88, 4), (0.98, 3), (1.02, 3.8), (1.10, 3), (SV_GONE, 3), (SV_GONE + 0.01, 1.5), (1.50, 0)],
    "torso": [(0, 0), (0.07, 16), (0.14, 31), (0.36, 33), (0.42, 44), (0.46, 33), (0.56, 29), (0.72, 29), (0.88, 7), (0.98, 8), (1.02, 10), (1.12, 4), (SV_GONE, 3), (SV_GONE + 0.01, 2), (1.50, 0)],
    "head": [(0, 0), (0.07, 0), (0.14, 7), (0.32, 8), (0.36, -22), (0.42, -30), (0.46, -12), (0.72, -8), (0.88, 4), (1.02, 7), (1.12, 6), (1.24, 0), (SV_GONE, 0), (1.50, 0)],
    "hair": [(0, 0), (0.07, 12), (0.16, 6), (0.30, 7), (0.40, 30), (0.46, -34), (0.56, 10), (0.66, -4), (0.74, 0), (0.90, -6), (1.02, 2), (1.07, 16), (1.18, 2), (SV_GONE, -3), (1.50, 0)],
    "handx": [(0.45, 4), (0.72, 4), (0.78, 8), (0.86, 5), (0.93, 1), (0.98, 0)],
    "handy": [(0.45, -8), (0.72, -8), (0.78, -8), (0.82, -8), (0.86, -5), (0.93, -1), (0.98, 0)],
    "kat": [(0.45, 38), (0.56, 43), (0.72, 43), (0.78, 54), (0.86, 116), (0.93, 151), (0.98, 154)],
    "len": [(0.45, 1.0), (0.86, 1.0), (0.93, 0.8), (0.975, 0.25), (0.985, 0)],
    "slide": [(0, 0), (0.14, 1.5), (0.24, 1.5), (0.27, 3.8), (0.36, 4.5), (0.44, 9), (0.985, 4), (1.02, 0), (1.50, 0)],
    "fx": [(0, 0), (0.14, 6), (0.42, 6), (0.46, 12), (0.76, 12), (0.88, 4), (SV_GONE, 3), (SV_GONE + 0.01, 0), (1.50, 0)],
    "bx": [(0, 0), (0.14, -7), (0.42, -7), (0.46, -11), (0.76, -11), (0.90, -4), (SV_GONE, -4), (SV_GONE + 0.01, 0), (1.50, 0)],
}


def sv_pose(t):
    c = {k: quick_at(v, t) for k, v in SV_CH.items()}
    h = c["hair"]
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.25), "tasset_c": (0, 0, -h * 0.25), "feet": {"l": (c["fx"], 0), "r": (c["bx"], 0)}}
    if t < 0.45 or t > 0.985:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    return dict(p, hand=(c["handx"], c["handy"]), kat=c["kat"], blade=(c["len"], 1.0 if c["len"] > 0.05 else 0.0))


A["skill_sever"] = clip([(i / 120, sv_pose(i / 120), "l") for i in range(int(SV_DUR * 120) + 1)], SV_DUR, ramp="spark", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.24, 0.1], [0.30, 0.5], [0.43, 1.0], [0.49, 0.8], [0.72, 0.5], [0.92, 0.2], [1.0, 0]],
        "sparks": [[0, 0], [0.25, 0.1], [0.27, 1.0], [0.34, 0.2], [0.43, 1.2], [0.49, 1.4], [0.62, 0.2], [1.0, 0.2], [1.02, 1.2], [1.08, 0]],
        "heat": [[0, 0], [0.24, 0.4], [0.43, 1.0], [0.86, 0.8], [1.02, 0.4], [1.24, 0]]})
A["skill_sever"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_sever"]["tracks"]]
