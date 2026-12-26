# The end of the campaign (the owner, 2026-12-26: he must not go from his knee to his feet in one frame), clip "morning", played by the ending cutscene only (data/cutscenes.json).
# He kneels against his planted sword and breathes; the light touches him and the helmet comes up (1.2 s); his weight goes forward over the hilt, he pushes himself up on it, first
# slowly, then all of him (1.9 - 3.1), draws the back foot under him, pulls the point out of the stones (3.5) and sheathes without haste (the guard meets the mouth at 4.9).
MO_DUR, MO_CLICK = 5.6, 4.9
MO = {
    "px": [(0, 1), (1.5, 1), (2.05, 3.6), (2.7, 3.2), (3.2, 1.6), (3.6, 1.2), (4.2, 1.0), (5.0, 0.8), (5.6, 0)],
    "py": [(0, 9.1), (0.75, 8.5), (1.45, 9.0), (1.9, 9.5), (2.35, 7.6), (2.95, 3.0), (3.3, 1.7), (3.7, 2.2), (4.3, 1.6), (4.92, 2.3), (5.6, 0)],
    "torso": [(0, 22), (0.75, 19), (1.45, 20), (2.0, 27), (2.45, 24), (3.05, 9), (3.5, 5), (4.2, 4), (4.9, 6), (5.6, 0)],
    "head": [(0, 19), (0.7, 17), (1.0, 17), (1.6, -8), (2.0, -2), (2.5, -6), (3.1, -10), (3.7, -7), (4.3, 5), (4.95, 7), (5.6, 0)],
    "hair": [(0, 7), (0.7, 3), (1.2, 6), (1.7, 14), (2.1, -2), (2.6, 9), (3.15, -6), (3.6, 3), (4.2, -3), (4.8, 2), (5.6, 0)],
    "gx": [(0, 9), (3.15, 9), (3.6, 8), (4.1, 7), (5.6, 7)],                 # the grip, on the screen: the point stays in the stones until he is up
    "gy": [(0, 1.6), (3.15, 1.4), (3.6, -7), (4.1, -4), (5.6, -4)],
    "kat": [(0, 81), (3.15, 80), (3.6, 72), (4.1, 62), (5.6, 62)],
    "knee": [(0, 1), (1.9, 1), (2.75, 0), (5.6, 0)],
    "foot": [(0, -7), (2.85, -7), (3.4, 0), (5.6, 0)],
}


def mo_pose(t):
    c = {k: smooth_at(v, t) for k, v in MO.items()}
    h, u, f = c["hair"], c["knee"], c["foot"]
    p = {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.4), "sode_l": (0, 0, h * 0.4),
         "tasset_r": (0, 0, -h * 0.3), "tasset_l": (0, 0, -h * 0.2 - 8 * u), "tasset_c": (0, 0, -h * 0.2),
         "feet": {"r": (f, -3.0 * math.sin(math.pi * -f / 7.0)), "l": (0, 0)}, "knee": {"r": (u, 98, 187, 16)}}
    if t > MO_CLICK - 0.3:
        return dict(p, slide=0.0, blade=(0.0, 0.0))
    k = 0.93 + 0.07 * max(0.0, min(1.0, (t - 3.2) / 0.3))
    p.update({"hand": (c["gx"] - c["px"], c["gy"] - c["py"]), "kat": c["kat"], "blade": (k, k)})
    u = max(0.0, min(1.0, (t - 3.15) / 0.6)); u = u * u * (3 - 2 * u)      # the free hand lets go of the hilt and comes down to the scabbard
    if u < 1.0:
        both = dict(p, two=True)
        if u <= 0.0:
            return both
        a, b = solve(both, {}), solve(p, {})
        p.update({m: (0, 0, a[m][2] + (near(b[m][2], a[m][2]) - a[m][2]) * u) for m in ("upper_arm_r", "forearm_r")})
    return p


A["morning"] = clip([(i / 60, mo_pose(i / 60), "l") for i in range(int(round(MO_DUR * 60)) + 1)], MO_DUR, ramp="fire", z=BLADE_Z,
                    fx={"heat": [[0, 0.3], [2.4, 0.5], [3.5, 0.5], [4.9, 0.2]], "flame": [[0, 0.25], [3.2, 0.3], [3.6, 0.5], [4.3, 0.2], [4.8, 0]]})
A["morning"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["morning"]["tracks"]]
