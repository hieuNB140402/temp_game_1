# The parry (the owner's call, 2026-12-22: "Gạt kiếm đúng lưỡi địch"): the katana leaves the scabbard in half a circle and hangs across the enemy's blade at 0.085 s
# (UnitActor.CLASH_LEAD_SEC; ClashFx puts the flash on the blade at 0.4 of its length), the rear foot braces and skids, the blade is flung up and carried on
# over the head into the guard the counter starts from. UnitActor carries him 26 pt in and back (0.285 to 0.485 s): the feet step for it.
PR = {
    "px": [(0, 0), (0.06, 3), (0.085, 3), (0.13, -2), (0.2, 0.5), (0.3, 0), (0.62, -0.5)],
    "py": [(0, 0), (0.06, 3), (0.085, 3.6), (0.13, 5), (0.2, 2), (0.3, 2.2), (0.45, 1), (0.62, 0.5)],
    "torso": [(0, 0), (0.06, 8), (0.085, 9), (0.13, -5), (0.2, -9), (0.3, -7), (0.62, -6)],
    "head": [(0, 0), (0.06, -4), (0.13, 5), (0.2, 3), (0.3, -4), (0.62, -6)],
    "hair": [(0, 0), (0.05, 12), (0.09, 8), (0.15, -20), (0.23, 12), (0.34, 2), (0.62, 4)],
    "handx": [(0, 0), (0.03, 3), (0.06, 6), (0.085, 7), (0.12, 5), (0.17, 11), (0.22, 8), (0.28, 3), (0.34, 2), (0.62, 2)],
    "handy": [(0, 0), (0.03, -5), (0.06, -11), (0.085, -12), (0.12, -11), (0.17, -15), (0.22, -19), (0.28, -17), (0.34, -16), (0.62, -16)],
    "kat": [(0, 150), (0.03, 112), (0.06, 66), (0.085, 60), (0.115, 64), (0.17, -28), (0.22, -92), (0.28, -146), (0.34, -153), (0.42, -150), (0.62, -150)],
    "len": [(0, 0.55), (0.03, 0.8), (0.06, 1), (0.62, 1)],
}
PR_FOOT = {"l": [(0, 0, 0), (0.03, 3, -3), (0.06, 6, 0), (0.29, 6, 0), (0.34, 4, -3), (0.40, 0, 0), (0.62, 0, 0)], "r": [(0, 0, 0), (0.05, -2, 0), (0.085, -3, 0), (0.18, -8, 0), (0.36, -7, 0), (0.42, -3, -3), (0.49, 0, 0), (0.62, 0, 0)]}


def pr_pose(t):
    c = {k: smooth_at(v, t) for k, v in PR.items()}
    h = c["hair"]
    feet = {s: (smooth_at([(a, x) for a, x, _ in v], t), smooth_at([(a, y) for a, _, y in v], t)) for s, v in PR_FOOT.items()}
    return {"pelvis": (c["px"], c["py"], 0), "torso": (0, 0, c["torso"]), "head": (0, 0, c["head"]), "ponytail": (0, 0, h), "sode_r": (0, 0, h * 0.3), "sode_l": (0, 0, h * 0.3),
            "tasset_r": (0, 0, -h * 0.25), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2), "feet": feet, "hand": (c["handx"], c["handy"]), "kat": c["kat"], "blade": (c["len"], c["len"])}


A["parry"] = clip([(i / 120, pr_pose(i / 120), "l") for i in range(75)], 0.62, ramp="spark", blend=0.0, z=BLADE_Z,
                  fx={"sparks": [[0, 0], [0.08, 0], [0.09, 2.4], [0.24, 0]]})
A["parry"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["parry"]["tracks"]]
