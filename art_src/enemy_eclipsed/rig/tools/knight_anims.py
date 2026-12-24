"""The Eclipsed Knight's clips for rig.json. Here: the idle; the states and the attacks are modules of their own (MODULES)."""
import importlib
import math

import knight_pose as kp

IDLE_SEC = 3.2
MODULES = ("knight_states", "knight_attacks")
META: list = []


def wave(t: float, late: float = 0.0, harm: int = 1) -> float: return math.sin(2 * math.pi * (harm * t / IDLE_SEC - late))


def breathe(t: float, s: dict) -> dict:
    """A heavy, slow breath in dead armour: the hips sink, the chest lifts, the eclipse floats a beat behind it, the claw hangs and sways, rags and shoulder flames stream."""
    b = wave(t)
    s["pel"] = (0.8 * wave(t, 0.1), 3.0 - 3.0 * b, 0.0); s["tor"] = 1.3 * wave(t, 0.03); s["sun"] = (1.2 * wave(t, 0.3), -1.6 * wave(t, 0.16), 0.0); s["pau"] = -1.8 * wave(t, 0.06)
    s["hand"] = (1.6 * wave(t, 0.12), 2.0 - 3.0 * wave(t, 0.1)); s["bw"] = 2.2 * wave(t, 0.2); s["fa"] = (1.4 * wave(t, 0.08), -2.4 * wave(t, 0.18), 5.0 * wave(t, 0.3))
    s["cape"] = 1.8 * wave(t, 0.15); s["rags"] = 3.2 * wave(t, 0.3) + 1.2 * wave(t, 0.1, 2); s["talon"] = 3.6 * wave(t, 0.38) + 1.4 * wave(t, 0.2, 2); s["tab"] = 2.2 * wave(t, 0.25)
    s["w1"] = 7.0 * wave(t, 0.1, 2); s["w2"] = 6.0 * wave(t, 0.35, 2); s["w3"] = 5.0 * wave(t, 0.6, 2)
    return s


def idle(rig) -> dict: return kp.clip(rig, "idle", [(0.0, {}, "l"), (IDLE_SEC, {}, "l")], {}, loop=True, tweak=breathe)


def build(rig) -> dict:
    out = {"idle": idle(rig)}
    for n in MODULES:
        try: m = importlib.import_module(n)
        except ModuleNotFoundError: continue
        out.update(m.build(rig)); META.append(getattr(m, "META", {}))
    return out
