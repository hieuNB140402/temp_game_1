# Soulsever (motion "leap" with a "gate"; the owner's call, 2026-12-24: "nhảy lên trên không, splash từ trên không, chéo xuống kẻ địch"), clip "skill_sever", impactMs 1040.
#   the owner again: "Nhảy lên, kiếm vẫn ở trong bao. Trên không (người hơi chéo theo hướng địch) rút kiếm 2/10 xong lóe sáng hòa làm 1 với hiệu ứng chém xanh. Lướt cực nhanh xuống kẻ địch"
#   0.00-0.30  he sinks low behind the scabbard, the hand on the hilt
#   0.30-0.52  springs straight up off a burst of soul fire, the katana in the scabbard (SkillMotion carries him, data/skills.json "leapArc" with "wind")
#   0.52-0.97  hangs leaning down towards the enemy; 0.75-0.85 draws two tenths of the steel: blue light breaks out of the mouth, flares, and he is gone in it
#   0.97-1.02  the cut itself crosses the whole way in a flash (art_src sever.py "wind"); 1.04 it opens on the enemy, the impact
#   1.14-1.40  he is there again, down on a deep front knee behind it, the blade held out low; the hands draw him down through the blue gate (HeroStateFx.gate_home)
#   he sheathes at home (the clip "skill_sever_home": Netherworld Step's with the cold flame, clips/step.py)
SV_DUR, SV_OUT = 1.50, 1.01                                       # out of the scabbard only while he is not seen
SV_LEN = float(np.linalg.norm(TIP - TSUBA))
SV_CH = {
    "px": [(0, 0), (0.08, -3), (0.16, -5.5), (0.28, -6), (0.33, -1), (0.42, 0), (0.56, 1), (0.75, 1), (0.85, -1), (0.97, 0), (1.01, 4), (1.50, 4)],
    "py": [(0, 0), (0.08, 6), (0.16, 10.5), (0.28, 11.5), (0.33, 2), (0.42, 0), (0.97, 0), (1.01, 12), (1.50, 12)],
    "prot": [(0, 0), (0.30, 0), (0.42, 5), (0.58, 28), (0.85, 34), (0.97, 36), (1.01, 0), (1.50, 0)],
    "torso": [(0, 0), (0.08, 16), (0.16, 31), (0.28, 34), (0.33, 12), (0.42, 4), (0.58, 12), (0.75, 16), (0.85, 11), (0.97, 14), (1.01, 30), (1.50, 29)],
    "head": [(0, 0), (0.16, 7), (0.26, 4), (0.33, -14), (0.44, -8), (0.58, -20), (0.97, -24), (1.01, -8), (1.50, -8)],
    "hair": [(0, 0), (0.08, 12), (0.18, 6), (0.29, 8), (0.35, 34), (0.46, 26), (0.56, -10), (0.66, 4), (0.83, 0), (0.89, 14), (0.97, 20), (1.01, -36), (1.13, -36), (1.24, 14), (1.33, -5), (1.42, 0), (1.50, 0)],
    "slide": [(0, 0), (0.16, 1.5), (0.75, 1.5), (0.85, SV_LEN * 0.2), (0.97, SV_LEN * 0.2)],
    "fx": [(0, 0), (0.16, 6), (0.29, 6), (0.35, 3), (0.46, 0), (0.60, -11), (0.97, -13), (1.01, 12), (1.50, 12)],
    "fy": [(0, 0), (0.29, 0), (0.35, 3), (0.46, 9), (0.60, 14), (0.97, 15), (1.01, 0), (1.50, 0)],
    "bx": [(0, 0), (0.16, -7), (0.29, -7), (0.35, -6), (0.46, -5), (0.60, -17), (0.97, -19), (1.01, -11), (1.50, -11)],
    "by": [(0, 0), (0.29, 0), (0.35, 1), (0.46, 5), (0.60, 9), (0.97, 11), (1.01, 0), (1.50, 0)],
}


def sv_pose(t):
    c = {k: quick_at(v, t) for k, v in SV_CH.items()}
    h = c["hair"]
    p = {"pelvis": (c["px"], c["py"], c["prot"]), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.35), "sode_l": (0, 0, h * 0.35),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.25), "tasset_c": (0, 0, -h * 0.25), "feet": {"l": (c["fx"], -c["fy"]), "r": (c["bx"], -c["by"])}}
    if t < SV_OUT:
        k = c["slide"] / SV_LEN if t > 0.75 else 0.0
        return dict(p, slide=c["slide"], blade=(k, k))
    return dict(p, hand=(4, -8), kat=42, blade=(1.0, 1.0))


A["skill_sever"] = clip([(i / 120, sv_pose(i / 120), "l") for i in range(int(SV_DUR * 120) + 1)], SV_DUR, ramp="spark", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.94, 0], [1.00, 0.6], [1.14, 1.0], [1.50, 0.5]],
        "sparks": [[0, 0], [0.94, 0], [1.14, 0], [1.18, 0.6], [1.35, 0]],
        "heat": [[0, 0], [0.24, 0.4], [0.80, 0.6], [1.14, 0.8], [1.50, 0.3]]})
A["skill_sever"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_sever"]["tracks"]]
