# Thiên Hỏa Phần Thành (motion "stay", impactMs 1080, stayMs 1560): he dips, draws the katana up out of the scabbard and raises it to the sky in both
# hands as he springs off the stones, held there while the fire gathers on it (0.20 - 0.33 s) -> drops, chops it down in front of him and drives the
# point into the floor (0.37 - 0.40 s) -> stays bowed over the planted sword while the fire he sent through the stones erupts under the enemy five
# times (FxLayers / data/karma_fx.json): 0.54, then he presses it deeper before each beat (0.66 0.78 0.90; a breath, then the biggest at 1.08) ->
# pulls it out (1.34), flicks, sheathes.
import math as _m
import numpy as _np

_FEET = {"l": (6, 0), "r": (-5, 0)}
_TIP = _np.array([60.0, 61.2])   # where the point goes into the stones (art px; the floor is y 61.5)


def _hand_for(tip, kat, s, body):
    """The "hand" offset that puts the (scaled) blade's point on `tip` at angle `kat`, for a body offset (root + pelvis)."""
    r = _m.radians(kat - A0)
    R = _np.array([[_m.cos(r), -_m.sin(r)], [_m.sin(r), _m.cos(r)]])
    ts = _np.asarray(tip, float) - s * (R @ (TIP - TSUBA))
    return tuple(float(c) for c in (ts + R @ (GRIP - TSUBA) - GRIP - _np.asarray(body, float)))


def _plant(dip=0.0, sink=0.84, hair=-6.0, head=9.0, torso=20.0, kat=90.0, tip=None):
    pel = (3.0, 4.5 + dip, 0)
    p = cut(pel, torso, _hand_for(_TIP if tip is None else tip, kat, sink, pel[:2]), kat, hair=hair, two=True, head=head, feet=_FEET)
    p["blade"] = (sink, sink)
    return p


_sky = merge(cut((-0.5, 0.0, 0), -12, (8, -19), -84, hair=12, two=True, head=-10, feet={"l": (1, 0), "r": (-1, 0)}), {"root": (0, -3)})
A["skill_pyre"] = clip([
    (0, merge(READY, HID), "s"),
    (0.07, merge(READY, {"pelvis": (-1, 3.5, 0), "torso": (0, 0, 10), "head": (0, 0, -5), "slide": 3.5, "ponytail": (0, 0, 7), "feet": wide}, HID), "o"),
    (0.12, merge(cut((1.5, 1.5, 0), 2, (0, 0), -40, hair=-8, head=-2, feet=wide), {"reach": -40}), "o"),
    (0.20, _sky, "o"),
    # held at the top of the spring, the blade to the sky, while the fire gathers on it (the torch sheet, make_pyre_fx.py, stands on the blade)
    (0.27, merge(_sky, {"root": (0, -4.0), "torso": (0, 0, -13), "head": (0, 0, -11)}), "s"),
    (0.33, merge(_sky, {"root": (0, -4.5), "torso": (0, 0, -14), "head": (0, 0, -12), "ponytail": (0, 0, 14)}), "s"),
    (0.37, merge(_plant(0.6, 1.0, hair=-16, head=6, torso=16, kat=64), {"root": (0, 0)}), "i"),
    (0.40, _plant(1.6, 0.84, hair=-14, head=11, torso=24), "o"),
    (0.48, _plant(0.0, 0.84, hair=-5), "s"),
    (0.54, _plant(0.4, 0.83, hair=-7, head=10, torso=21), "o"),
    (0.60, _plant(1.0, 0.82, hair=-10, head=10, torso=22), "o"),
    (0.66, _plant(0.0, 0.82, hair=-5), "s"),
    (0.72, _plant(1.0, 0.80, hair=-10, head=10, torso=22), "o"),
    (0.78, _plant(0.0, 0.80, hair=-5), "s"),
    (0.84, _plant(1.1, 0.78, hair=-11, head=11, torso=22), "o"),
    (0.90, _plant(0.2, 0.78, hair=-6), "s"),
    (0.97, _plant(-0.6, 0.78, hair=-2, head=6, torso=17), "s"),
    (1.01, _plant(2.0, 0.72, hair=-20, head=12, torso=27), "i"),
    (1.09, _plant(1.4, 0.72, hair=-15, head=12, torso=25), "o"),
    (1.18, _plant(0.6, 0.72, hair=-8), "s"),
    (1.26, _plant(0.3, 0.72, hair=-5), "s"),
    (1.34, merge(cut((1.5, 2.5, 0), 10, _hand_for((60.5, 57.5), 88, 1.0, (1.5, 2.5)), 88, hair=4, two=True, head=0, feet=wide), {"blade": (1.0, 1.0)}), "o"),
    (1.41, cut((2.5, 2, 0), 7, (10, 1), 50, hair=-4, feet=wide), "o"),
    (1.45, cut((2.5, 2, 0), 7, (10, 0), 58, hair=-2, feet=wide), "s"),
    (1.51, merge({"pelvis": (1, 1.5, 0), "torso": (0, 0, 3), "slide": 4, "ponytail": (0, 0, -2)}, HID), "s"),
    (1.56, merge(REST, HID), "s"),
], 1.56, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.12, 0.6], [0.20, 1.4], [0.33, 2.0], [0.37, 2.0], [0.48, 1.1], [1.0, 1.0], [1.01, 1.8], [1.3, 0.8], [1.40, 0.4], [1.45, 0]],
        "sparks": [[0, 0], [0.12, 0.8], [0.33, 1.6], [0.39, 2.2], [0.48, 0.7], [1.0, 0.6], [1.01, 1.8], [1.26, 0.4], [1.42, 0]],
        "heat": [[0, 0], [0.12, 0.6], [0.27, 1.0], [1.36, 1.0], [1.56, 0.2]]})
SMEARS.append(("skill_pyre", 0.33, 0.37, 120.0))
