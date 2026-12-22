# Ash Absorption (the owner's call, 2026-12-22: "Kéo co với ngọn lửa"), clip "skill_absorb", motion "stay" (impactMs 880, stayMs 1400): he sinks with the thumb on the
# tsuba, steps in long and throws the katana out at the enemy (0.155 - 0.23 s), the point on its chest; the Nghiệp Hỏa is torn out and bites on the steel (0.37), which jerks him
# forward; he takes the hilt in both hands and hauls, going back over a sliding back foot, the blade straining (to 0.62) -> the hips turn and rip it loose (0.62 - 0.71): the
# blade upright before his face, all the fire on it -> he folds over it as the fire runs down the steel into him (0.80 - 0.865) and opens up, chest out, head back, on his toes,
# as the heal goes off (0.88, the impact) -> flicks, sheathes (1.24), REST 1.40. make_absorb_fx.py draws the fire on this clip.
_coil = {"sode_l": (0, 0, 5), "sode_r": (0, 0, 4), "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4), "scabbard": (0, 0, -7)}
_UP = -9   # the point at the enemy's chest: he is taller than the samurai
_SC = {"scabbard": (0, 0, -7)}   # once the draw has started the scabbard stays where the draw left it, until the blade goes back in


def _ft(l, r, lu=0.0, ru=0.0):
    return {"l": (l, -lu), "r": (r, -ru)}


_out = merge(cut((7.5, 5.5, 0), 17, (0, 0), _UP, hair=-18, head=-7, feet=_ft(10, -5)), {"reach": _UP}, _SC)
# the hilt pulled in to the chest in both hands, the blade standing upright in front of his face
_up = merge(cut((-1.5, 2.5, 0), -6, (8, -7), -84, hair=6, two=True, head=-3, feet=_ft(5, -9)), _SC)


def _haul_keys():
    """0.41 - 0.62: both hands on the hilt, going back a little at a time; every other key the fire pulls him in again."""
    out, n = [], 8
    for i in range(n):
        u = i / (n - 1)
        give = 1.0 if i % 2 else 0.0
        px, torso = 5.0 - 10.0 * u + 1.3 * give, 12 - 29 * u + 4 * give
        out.append((round(0.41 + 0.21 * u, 3), merge(cut((px, 5.5 + 2.0 * u, 0), torso, (9.5 + 1.5 * u, -5 + 1.5 * u), _UP + 6 * u + (3 if give else -3), hair=-10 + 22 * u + 6 * give, two=True,
                                                     head=-6 + 3 * u - 2 * give, feet=_ft(10 - 3 * u, -5 - 8 * u)), _SC), "s"))
    return out


A["skill_absorb"] = clip([
    (0, merge(READY, HID), "s"),
    (0.07, merge(_coil, cut((-1.5, 3.5, 0), 12, (0, 0), 0, hair=8, head=-6, feet=_ft(4, -3)), {"slide": 3.0}, HID), "o"),
    (0.13, merge(_coil, {"pelvis": (-2.0, 5.0, 0), "torso": (0, 0, 17), "head": (0, 0, -9), "ponytail": (0, 0, 12), "slide": 3.5, "feet": _ft(4, -3)}, HID), "s"),
    # the draw is level: the blade leaves the scabbard already pointing at the enemy and the arm throws it out straight over a long step
    (0.155, merge(cut((1.5, 5.0, 0), 18, (-1, 1), _UP + 4, hair=-6, head=-9, feet=_ft(6, -4, 4)), {"blade": (0.25, 0.25)}, _SC), "l"),
    (0.19, merge(cut((5.0, 5.0, 0), 18, (6, -1), _UP + 1, hair=-14, head=-8, feet=_ft(9, -5, 2.5)), {"blade": (1.0, 1.0)}, _SC), "l"),
    (0.23, _out, "o"),
    (0.32, merge(_out, {"pelvis": (6.8, 5.0, 0), "torso": (0, 0, 14), "head": (0, 0, -5), "ponytail": (0, 0, -4)}), "s"),
    # the fire bites: it drags him in
    (0.37, merge(_out, {"pelvis": (9.0, 6.0, 0), "torso": (0, 0, 22), "head": (0, 0, -14), "ponytail": (0, 0, 14)}), "o"),
] + _haul_keys() + [
    # the yank: the hips turn, the hilt comes in to his chest and the blade stands up, the fire gathered on it
    (0.67, merge(cut((-3.5, 5.0, 0), -14, (8, -6), -58, hair=-16, two=True, head=-2, feet=_ft(6, -11)), _SC), "o"),
    (0.71, merge(_up, {"pelvis": (-1.0, 1.0, 0), "torso": (0, 0, -9), "ponytail": (0, 0, -20)}), "o"),
    (0.78, merge(_up, {"pelvis": (-1.0, 3.0, 0), "torso": (0, 0, -2), "ponytail": (0, 0, 8)}), "s"),
    # the fire runs down into him: he folds over the hilt, then opens up as the heal flares
    (0.85, merge(_up, {"pelvis": (-0.5, 6.0, 0), "torso": (0, 0, 5), "head": (0, 0, 9), "hand": (11.5, -4), "ponytail": (0, 0, 14)}), "s"),
    (0.89, merge(_up, {"pelvis": (0.5, -0.5, 0), "torso": (0, 0, -15), "head": (0, 0, -15), "root": (0, -2.5), "hand": (7, -5), "ponytail": (0, 0, -22), "sode_l": (0, 0, -10), "sode_r": (0, 0, 10)}), "o"),
    (0.94, merge(_up, {"pelvis": (0.5, 0.0, 0), "torso": (0, 0, -16), "head": (0, 0, -17), "root": (0, -2.5), "hand": (7, -5), "ponytail": (0, 0, 16), "sode_l": (0, 0, -7), "sode_r": (0, 0, 8)}), "s"),
    (1.03, merge(_up, {"pelvis": (0.0, 1.0, 0), "torso": (0, 0, -9), "head": (0, 0, -9), "ponytail": (0, 0, 4)}), "s"),
    (1.08, merge(cut((2.0, 3, 0), 9, (12, 0), 26, hair=-8, feet=_ft(5, -8)), _SC), "o"),
    (1.12, merge(cut((2.0, 3.2, 0), 8, (11, 1), 54, hair=2, feet=_ft(5, -8)), _SC), "s"),
    (1.17, merge(cut((1.5, 2.6, 0), 6, (6, 0), 112, hair=-2, feet=_ft(5, -7)), {"blade": (0.95, 0.95)}, _SC), "s"),
    (1.24, merge(cut((1.0, 2.0, 0), 5, (0, 0), 152, hair=-2, head=5, feet=_ft(4, -6)), {"blade": (0.12, 0.12)}), "s"),
    (1.29, merge({"pelvis": (0.8, 2.2, 0), "torso": (0, 0, 5), "head": (0, 0, 6), "slide": 0.5, "ponytail": (0, 0, -2), "feet": _ft(3, -3, 0, 1.5)}, HID), "s"),
    (1.40, merge(REST, HID), "s"),
], 1.40, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.16, 0.4], [0.30, 0.6], [0.40, 1.1], [0.50, 1.5], [0.60, 1.8], [0.70, 2.0], [0.80, 1.6], [0.86, 0.3], [0.92, 0]],
        "sparks": [[0, 0], [0.19, 0.6], [0.26, 0.3], [0.40, 1.4], [0.46, 1.0], [0.50, 1.4], [0.62, 1.2], [0.70, 2.0], [0.80, 1.0], [0.90, 0.3], [1.1, 0.8], [1.2, 0]],
        "heat": [[0, 0], [0.19, 0.4], [0.40, 0.8], [0.62, 1.1], [0.78, 1.3], [0.90, 0.5], [1.2, 0.1]]})
