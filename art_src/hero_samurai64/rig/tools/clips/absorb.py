# Tàn Tro Hấp Thụ (motion "stay", impactMs 880, stayMs 1220): he sinks with the thumb on the tsuba (the scabbard turns with the hilt), draws level
# and throws the katana out on a straight arm at the enemy (0.155 - 0.23 s), the point on its chest; held there while the Nghiệp Hỏa flares up on
# it and is torn out (0.20 - 0.37) and runs in to the point and along the steel (make_absorb_fx.py: one stream per stack), he leans back hauling
# on it, the blade straining -> yanks it back (0.62 - 0.71): the hilt to his chest in both hands, the blade upright, all the fire gathered on it ->
# the fire runs down the steel into him (0.80 - 0.865), chest out and head up as the heal goes off (0.88, the impact) -> lowers the blade, flicks,
# sheathes (1.22).
_haul = {"l": (5, 0), "r": (-5, 0)}
_coil = {"sode_l": (0, 0, 5), "sode_r": (0, 0, 4), "tasset_c": (0, 0, 5), "tasset_r": (0, 0, -4), "tasset_l": (0, 0, 4), "scabbard": (0, 0, -7)}
_UP = -9   # the point at the enemy's chest: he is taller than the samurai
_SC = {"scabbard": (0, 0, -7)}   # once the draw has started the scabbard stays where the draw left it, until the blade goes back in
_out = merge(cut((4.0, 3.2, 0), 9, (0, 0), _UP, hair=-14, head=1, feet=_haul), {"reach": _UP}, _SC)


def _lean(px, torso, kat, head, hair, dy=3.2):
    """The straight arm still on the enemy while the body leans back, hauling."""
    return merge(cut((px, dy, 0), torso, (0, 0), kat, hair=hair, head=head, feet=_haul), {"reach": kat}, _SC)


# the hilt pulled in to the chest in both hands, the blade standing upright in front of his face
_up = merge(cut((-0.5, 1.5, 0), -6, (8, -7), -84, hair=6, two=True, head=-3, feet=wide), _SC)
A["skill_absorb"] = clip([
    (0, merge(READY, HID), "s"),
    (0.07, merge(_coil, cut((-1.5, 3.5, 0), 12, (0, 0), 0, hair=8, head=-6, feet={"l": (4, 0), "r": (-3, 0)}), {"slide": 3.0}, HID), "o"),
    (0.13, merge(_coil, {"pelvis": (-2.0, 4.5, 0), "torso": (0, 0, 16), "head": (0, 0, -9), "ponytail": (0, 0, 12), "slide": 3.5,
                         "feet": {"l": (4, 0), "r": (-3, 0)}}, HID), "s"),
    # the draw is level: the blade leaves the scabbard already pointing at the enemy and the arm throws it out straight
    (0.155, merge(cut((1.0, 4.0, 0), 16, (-1, 1), _UP + 4, hair=-6, head=-9, feet={"l": (5, 0), "r": (-4, 0)}), {"blade": (0.25, 0.25)}, _SC), "l"),
    (0.19, merge(cut((2.5, 3.6, 0), 12, (6, -1), _UP + 1, hair=-12, head=-4, feet=_haul), {"blade": (1.0, 1.0)}, _SC), "l"),
    (0.23, _out, "o"),
    (0.30, merge(_out, {"torso": (0, 0, 7)}), "s"),
    # hauling: the arm stays on the enemy, the body goes back and the blade strains as the fire comes in
    (0.40, _lean(2.6, 3, _UP - 1, -1, -6), "s"),
    (0.46, _lean(2.2, 2, _UP + 1, -2, -5), "s"),
    (0.52, _lean(1.6, 0, _UP - 2, -3, -3), "s"),
    (0.58, _lean(1.2, -2, _UP + 0.5, -4, -2), "s"),
    (0.62, _lean(0.8, -4, _UP - 2, -5, 0, 3.6), "s"),
    # the yank: the hilt comes in to his chest and the blade stands up, the fire gathered on it
    (0.67, merge(cut((-1.0, 2.5, 0), -10, (8, -6), -60, hair=10, head=-6, feet=wide), {"two": True}, _SC), "o"),
    (0.71, merge(_up, {"pelvis": (-1.0, 1.0, 0), "torso": (0, 0, -8)}), "o"),
    (0.78, _up, "s"),
    # the fire runs down into him: he draws the hilt closer, the chest swells, the head goes up as the heal flares
    (0.85, merge(_up, {"pelvis": (-0.5, 2.0, 0), "torso": (0, 0, -3), "head": (0, 0, 2), "hand": (6, -6)}), "s"),
    (0.89, merge(_up, {"pelvis": (-0.8, 0.5, 0), "torso": (0, 0, -9), "head": (0, 0, -9), "root": (0, -0.6), "ponytail": (0, 0, 10)}), "o"),
    (0.98, merge(_up, {"pelvis": (-0.6, 1.0, 0), "torso": (0, 0, -7), "head": (0, 0, -6)}), "s"),
    (1.05, merge(cut((2.5, 2, 0), 7, (10, 1), 48, hair=-4, feet=wide), _SC), "o"),
    (1.09, merge(cut((2.5, 2, 0), 7, (10, 0), 58, hair=-2, feet=wide), _SC), "s"),
    (1.15, merge({"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "slide": 4, "ponytail": (0, 0, -2)}, HID), "s"),
    (1.22, merge(REST, HID), "s"),
], 1.22, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.16, 0.4], [0.30, 0.6], [0.40, 1.1], [0.50, 1.5], [0.60, 1.8], [0.70, 2.0], [0.80, 1.6], [0.86, 0.3], [0.92, 0]],
        "sparks": [[0, 0], [0.19, 0.6], [0.26, 0.3], [0.40, 1.4], [0.46, 1.0], [0.50, 1.4], [0.62, 1.2], [0.70, 2.0], [0.80, 1.0], [0.90, 0.3], [1.1, 0]],
        "heat": [[0, 0], [0.19, 0.4], [0.40, 0.8], [0.62, 1.1], [0.78, 1.3], [0.90, 0.5], [1.1, 0.1]]})
