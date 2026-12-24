"""Syzareth's clips. idle(): he stands like stone and the dark lives around him (DreadShroud; the clip leads it with "dark" and "reach")."""
import importlib.util
import math
import os
import sys
from pathlib import Path

import syzareth_pose as vp
import syzareth_states

IDLE_SEC = 6.4
EXTRA = []
for f in filter(None, os.environ.get("SYZARETH_EXTRA", "").split(":")):
    spec = importlib.util.spec_from_file_location(Path(f).stem, f)
    m = importlib.util.module_from_spec(spec); sys.modules[Path(f).stem] = m; spec.loader.exec_module(m); EXTRA.append(m)


def bump(u: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, up to 1 at b, held to c, 0 again at d."""
    s = lambda x: x * x * (3 - 2 * x)
    if u <= a or u >= d: return 0.0
    if u < b: return s((u - a) / (b - a))
    return 1.0 if u <= c else s((d - u) / (d - c))


STARE = (0.40, 0.56, 0.74, 0.90)      # the head comes down to the hero, holds, goes back


def idle_pose(u: float) -> dict:
    """Dead still but for the ribs; once a loop the head sinks towards the hero, stays, and tilts all at once. The wings hang and only their fingers settle."""
    w = lambda n, ph=0.0: math.sin(math.tau * (n * u - ph))
    b, late = w(2, 0.0), w(2, 0.07)
    look = bump(u, *STARE); tilt = bump(u, 0.625, 0.64, 0.74, 0.83); claw = bump(u, 0.66, 0.69, 0.75, 0.86)
    p = {
        "belly": (0.0, -0.5 * b, 0.0), "torso": (0.0, -1.5 * b, 0.0),
        "head": (0.0, 1.0 * look, -3.0 - 6.0 * look + 13.0 * tilt), "jaw": (0.0, 0.0, -1.0 + 1.0 * late - 8.0 * tilt),
        "arm_l": (0.0, -0.7 * late, 5.0 + 0.8 * late), "forearm_l": (0.0, 0.0, 9.0 + 0.8 * w(2, 0.12)), "hand_l": (0.0, 0.0, 4.0 + 12.0 * claw),
        "arm_r": (0.0, -0.7 * late, -5.0 - 0.8 * late), "forearm_r": (0.0, 0.0, -6.0 - 0.8 * w(2, 0.13)), "hand_r": (0.0, 0.0, -3.0 - 9.0 * claw),
        "tail_a": (0.0, 0.0, 1.6 * w(1, 0.05)), "tail_b": (0.0, 0.0, 3.0 * w(1, 0.2)), "tail_c": (0.0, 0.0, 4.6 * w(1, 0.34)), "flame_tail": (0.0, 0.0, -5.0 * w(1, 0.30)),
    }
    for s, k in (("l", 1.0), ("r", -1.0)):
        p["wing_%s_arm" % s] = (0.0, 0.0, k * (-4.0 + 0.7 * w(2, 0.05) - 3.0 * look))
        p["wing_%s_mid" % s] = (0.0, 0.0, k * (-3.0 - 0.9 * w(2, 0.13)))
        p["wing_%s_tip" % s] = (0.0, 0.0, k * (-5.0 - 1.4 * w(2, 0.17) + 5.0 * claw))
    return p


def idle(rig: vp.Rig, warn: list) -> dict:
    n = 84; T = IDLE_SEC
    keys = [(i / n * T, idle_pose(i / n), "l") for i in range(n)]
    return {"duration": T, "loop": True, "tracks": vp.tracks(keys, list(rig.parts)),
            "fx": {"eyes": [[0.0, 0.0, "l"], [0.40 * T, 0.0, "s"], [0.56 * T, 1.0, "s"], [0.78 * T, 1.0, "s"], [0.92 * T, 0.0, "s"]],
                   "dark": [[0.0, 0.85, "s"], [0.125 * T, 1.0, "s"], [0.375 * T, 0.75, "s"], [0.62 * T, 1.45, "s"], [0.78 * T, 1.3, "s"], [T, 0.85, "s"]],
                   "reach": [[0.0, 0.0, "l"], [0.36 * T, 0.0, "s"], [0.62 * T, 0.8, "s"], [0.76 * T, 0.7, "s"], [0.95 * T, 0.0, "s"]]}}


def build(parts: dict) -> dict:
    rig, warn = vp.Rig(parts), []
    out = {"idle": idle(rig, warn)}
    for m in [syzareth_states] + EXTRA: out.update(m.build(rig, warn))
    for w in sorted(set(warn)): print("  ", w)
    return out
