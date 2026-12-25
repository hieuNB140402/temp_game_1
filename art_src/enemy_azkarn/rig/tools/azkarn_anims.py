"""Azkarn's clips. idle(): he hangs a hand above the stone and hardly moves; behind him the ring of fire is a clock that strives to tick over and
always falls back to the same hour."""
import importlib.util
import math
import os
import sys
from pathlib import Path

import azkarn_pose as vp
import azkarn_states

IDLE_SEC = 6.4
EXTRA = []
HERE = Path(__file__).parent
for f in filter(None, os.environ.get("AZKARN_EXTRA", "").split(":")):
    spec = importlib.util.spec_from_file_location(Path(f).stem, f)
    m = importlib.util.module_from_spec(spec); sys.modules[Path(f).stem] = m; spec.loader.exec_module(m); EXTRA.append(m)


def s3(x: float) -> float:
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def bump(u: float, a: float, b: float, c: float, d: float) -> float:
    return s3((u - a) / (b - a)) if u < b else 1.0 - s3((u - c) / (d - c))


# The ring's hours (seconds, picture): three strikes forward, each one overshoots and settles; then it is dragged back to the hour it can never leave.
CLOCK = [(2.50, 1), (2.54, 3), (2.60, 2), (3.14, 3), (3.18, 5), (3.24, 4), (3.78, 5), (3.82, 7), (3.88, 6), (4.62, 5), (4.76, 4), (4.88, 3), (4.98, 2), (5.06, 1), (5.12, 0)]


def idle_pose(u: float) -> dict:
    w = lambda n, ph=0.0: math.sin(math.tau * (n * u - ph))
    look, late = bump(u, 0.36, 0.48, 0.70, 0.84), w(2, 0.08)
    b = w(2)
    return {
        "hips": (0.0, 7.0 * w(1), 0.0), "torso": (0.0, -1.6 * b, 0.0), "core": (0.0, 0.0, 0.0, 1.0 + 0.05 * b, 1.0 + 0.05 * b),
        "head": (0.0, 1.6 * look, 1.0 - 6.0 * look + 0.6 * late), "halo": (0.0, 2.0 * w(1, 0.10), 0.0),
        "pad_l": (0.0, -0.8 * late, 1.4 * late), "pad_r": (0.0, -0.8 * late, -1.4 * late),
        "arm_l": (0.0, 0.0, 1.6 * w(1, 0.08) + 4.0 * look), "forearm_l": (0.0, 0.0, 2.2 * w(1, 0.16) + 7.0 * look), "hand_l": (0.0, 0.0, 3.0 * w(1, 0.24) + 5.0 * look),
        "arm_r": (0.0, 0.0, -1.0 * w(1, 0.08)), "forearm_r": (0.0, 0.0, -0.8 * w(1, 0.16)), "hand_r": (0.0, 0.0, 0.9 * w(1, 0.20)), "scythe": (0.0, 0.0, 0.8 * w(1, 0.26)),
        "leg_near": (0.0, 0.0, 1.2 * w(1, 0.14)), "leg_far": (0.0, 0.0, 2.2 * w(1, 0.20)),
        "robe_m": (0.0, 0.0, 2.6 * w(1, 0.22) + 0.9 * w(2, 0.30)), "robe_l": (0.0, 0.0, 3.6 * w(1, 0.26) + 1.4 * w(2, 0.36)), "robe_r": (0.0, 0.0, 3.4 * w(1, 0.31) + 1.4 * w(2, 0.42)),
    }


def idle(rig: vp.Rig) -> dict:
    n, T = 128, IDLE_SEC
    return {"duration": T, "loop": True, "tracks": vp.tracks([(i / n * T, idle_pose(i / n), "l") for i in range(n)], list(rig.parts)),
            "swap": {"halo": [[t, "halo_%d" % k if k else "halo"] for t, k in CLOCK]}, "fx": {"eyes": [[0.0, 0.0, "l"], [0.36 * T, 0.0, "s"], [0.48 * T, 1.0, "s"], [0.70 * T, 1.0, "s"], [0.86 * T, 0.0, "s"]]}}


def build(parts: dict) -> dict:
    rig, warn = vp.Rig(parts), []
    out = {"idle": idle(rig)}
    for m in [azkarn_states] + EXTRA: out.update(m.build(rig, warn))
    for w in sorted(set(warn)): print("  ", w)
    return out
