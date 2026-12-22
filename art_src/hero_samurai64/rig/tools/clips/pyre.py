# Heavenfire Pyre (the owner's call, 2026-12-22: "Cắm hai tay, thúc từng cột"), clip "skill_pyre", motion "stay" (impactMs 1080, stayMs 1840). He dips, draws and lifts the
# katana to the sky in both hands on his toes (0.20 - 0.33 s, the torch sheet stands on the blade), stamps in and drives it into the stones (0.40), then leans on it once for
# every pillar (0.54 0.66 0.78 0.90), rises for a breath and wrenches the hilt down for the big one (1.08), the heat blowing his hair and plates back; he pulls it out, flicks the
# fire off and sheathes it. The effect (vfx_karma_pyre) is the approved one.
import math as _m
import numpy as _np

PY_BEATS, PY_OUT, PY_DUR = (0.54, 0.66, 0.78, 0.90), 1.36, 1.84
_TIP = _np.array([60.0, 61.2])   # where the point goes into the stones (art px; the floor is y 61.5)
PYR = {
    "px": [(0, 0), (0.08, -1.5), (0.20, 1.5), (0.33, 0.5), (0.39, 5.5), (0.95, 5.5), (1.02, 4), (1.07, 6.5), (1.24, 6.5), (PY_OUT, 3.5), (1.46, 3), (1.84, 0)],
    "py": [(0, 0), (0.08, 5), (0.20, -0.5), (0.33, -1), (0.40, 8.5), (0.48, 6), (0.95, 6), (1.02, 3.5), (1.07, 10.5), (1.24, 8.5), (PY_OUT, 3), (1.46, 3.5), (1.66, 2), (1.84, 0)],
    "torso": [(0, 0), (0.08, 12), (0.20, -8), (0.33, -13), (0.40, 29), (0.48, 20), (0.95, 20), (1.02, 10), (1.07, 36), (1.24, 28), (PY_OUT, 4), (1.42, -5), (1.50, 9), (1.66, 3), (1.84, 0)],
    "head": [(0, 0), (0.08, -6), (0.20, -10), (0.33, -13), (0.40, 4), (0.48, -4), (0.95, -6), (1.02, -10), (1.08, 2), (1.18, -12), (1.28, -10), (PY_OUT, 0), (1.62, 9), (1.72, 7), (1.84, 0)],
    "hair": [(0, 0), (0.08, 8), (0.16, -10), (0.26, 10), (0.33, 14), (0.41, -24), (0.50, 4), (0.95, 6), (1.02, 0), (1.08, -20), (1.15, 32), (1.21, 22), (1.27, 30), (1.38, 6), (1.44, -8), (1.6, 0), (1.84, 0)],
    "kat": [(0.09, 154), (0.12, 120), (0.20, -80), (0.33, -88), (0.375, 62), (0.40, 76), (1.02, 74), (1.07, 82), (1.24, 80), (PY_OUT, 70), (1.41, -6), (1.46, 58), (1.50, 55), (1.58, 118), (1.66, 154), (1.84, 154)],
    "sink": [(0, 0.86), (0.40, 0.86), (0.95, 0.80), (1.02, 0.80), (1.07, 0.70), (1.30, 0.70), (1.42, 1.0)],
    # the grip (offset from its place on the scabbard, on the screen) when the point is not in the stones
    "gx": [(0.09, 0), (0.13, 3), (0.20, 5), (0.33, 4), (0.40, 14)],
    "gy": [(0.09, 0), (0.13, -4), (0.20, -18), (0.33, -20), (0.40, 0)],
    "ox": [(PY_OUT, 13), (1.41, 14), (1.46, 12), (1.50, 11), (1.58, 6), (1.66, 0), (1.84, 0)],
    "oy": [(PY_OUT, -4), (1.41, -4), (1.46, 3), (1.50, 3), (1.58, 1), (1.66, 0), (1.84, 0)],
    "slide": [(0, 0), (0.09, 5), (1.66, 4), (1.74, 0), (1.84, 0)],
}
PY_FOOT = {"l": [(0, 0, 0), (0.10, 3, 0), (0.20, 1, 0), (0.33, 2, 0), (0.345, 2, -7), (0.395, 4, 0), (1.03, 4, 0), (1.05, 4, -3), (1.075, 4, 0), (1.62, 4, 0), (1.70, 2, -2), (1.78, 0, 0), (1.84, 0, 0)],
           "r": [(0, 0, 0), (0.10, -4, 0), (0.33, -4, 0), (0.40, -9, 0), (1.70, -9, 0), (1.76, -3, -2), (1.82, 0, 0), (1.84, 0, 0)]}


def _grip_for(kat, s):
    """The grip's offset that puts the (scaled) blade's point on _TIP at angle `kat`."""
    r = _m.radians(kat - A0)
    R = _np.array([[_m.cos(r), -_m.sin(r)], [_m.sin(r), _m.cos(r)]])
    return _TIP - s * (R @ (TIP - TSUBA)) + R @ (GRIP - TSUBA) - GRIP


def py_pose(t):
    c = {k: quick_at(v, t) for k, v in PYR.items()}
    push = sum(_m.exp(-((t - b) / (0.022 if t < b else 0.05)) ** 2) for b in PY_BEATS)      # he leans on it as each pillar bursts
    toes = 4.5 * max(0.0, min(1.0, (t - 0.12) / 0.08)) * max(0.0, min(1.0, (0.375 - t) / 0.04))
    tremble = 0.6 * _m.sin(t * 190) if 1.08 < t < 1.26 else 0.0
    px, py = c["px"] + 1.2 * push + tremble, c["py"] + 4.0 * push
    h = c["hair"] + 15 * sum(_m.exp(-((t - b - 0.05) / 0.035) ** 2) for b in PY_BEATS)
    p = {"root": (0, -toes), "pelvis": (px, py, 0), "torso": (0, 0, c["torso"] + 9 * push), "head": (0, 0, c["head"] + 5 * push), "ponytail": (0, 0, h),
         "sode_r": (0, 0, h * 0.4), "sode_l": (0, 0, h * 0.4), "tasset_r": (0, 0, h * 0.3), "tasset_l": (0, 0, -h * 0.2), "tasset_c": (0, 0, -h * 0.2),
         "feet": {s: tuple(quick_at([(k[0], k[i]) for k in PY_FOOT[s]], t) for i in (1, 2)) for s in "lr"}}
    if t < 0.09 or t > 1.66:
        return dict(p, slide=c["slide"], blade=(0.0, 0.0))
    if 0.40 <= t <= 1.30:
        kat, s = c["kat"] + 3 * push, c["sink"] - 0.03 * push
        g = _grip_for(kat, s)
    else:
        kat, s = c["kat"], 1.0 if t < 0.37 or t > 1.42 else c["sink"]
        g = _np.array([c["gx"], c["gy"]]) if t < 0.40 else _np.array([c["ox"], c["oy"]])
        if 1.30 < t < PY_OUT:
            u = (t - 1.30) / (PY_OUT - 1.30)
            g = _grip_for(kat, s) * (1 - u) + _np.array([PYR["ox"][0][1], PYR["oy"][0][1]]) * u
        s *= min(1.0, 0.2 + (t - 0.09) / 0.05) * (max(0.0, min(1.0, 1 - (t - 1.58) / 0.08)))
    p.update(hand=(g[0] - px, g[1] - py + (toes if t < 0.40 else 0)), kat=kat, blade=(s, s if 0.37 < t < 1.42 else (1.0 if s > 0.05 else 0.0)))
    if 0.15 < t < 1.34:
        p["two"] = True
    return p


A["skill_pyre"] = clip([(i / 120, py_pose(i / 120), "l") for i in range(int(PY_DUR * 120) + 1)], PY_DUR, ramp="fire", z=BLADE_Z,
    fx={"flame": [[0, 0], [0.12, 0.6], [0.20, 1.4], [0.33, 2.0], [0.37, 2.0], [0.48, 1.1], [1.0, 1.0], [1.01, 1.8], [1.3, 1.0], [1.42, 1.2], [1.5, 0.3], [1.6, 0]],
        "sparks": [[0, 0], [0.12, 0.8], [0.33, 1.6], [0.39, 2.2], [0.48, 0.7], [1.0, 0.6], [1.01, 1.8], [1.26, 0.4], [1.44, 1.4], [1.55, 0]],
        "heat": [[0, 0], [0.12, 0.6], [0.27, 1.0], [1.36, 1.0], [1.84, 0.2]]})
A["skill_pyre"]["tracks"] = [dict(k, keys=thin(k["keys"])) for k in A["skill_pyre"]["tracks"]]
SMEARS.append(("skill_pyre", 0.33, 0.37, 120.0))
