"""The Eclipsed Knight's clips for rig.json. Here: the idle; the states and the attacks are modules of their own (MODULES)."""
import importlib
import math

import knight_pose as kp

IDLE_SEC = 3.6
PLANT = (480.0 + (-2.2 - 68.0) * 4, 760.0 + 1.0)   # where the sword's point stands (rig px): on the stones, before his front foot
MODULES = ("knight_states", "knight_attacks", "knight_enter")
META: list = []


def wave(t: float, late: float = 0.0, harm: int = 1) -> float: return math.sin(2 * math.pi * (harm * t / IDLE_SEC - late))


def breathe(t: float, s: dict) -> dict:
    """A heavy, slow breath in dead armour. The greatsword is too heavy to hold up: its point stands on the stones and the fist leans on it. The hips sink and roll from leg to leg, the chest lifts,
    the eclipse floats a beat behind and lags as he sinks, the claw's fingers close and open, rags and shoulder flames stream."""
    b = wave(t); s["pel"] = (3.2 * wave(t, 0.12), 5.0 - 5.0 * b, 0.9 * wave(t, 0.2)); s["tor"] = 2.2 * wave(t, 0.04) - 0.6; s["sun"] = (2.0 * wave(t, 0.34), -3.4 * wave(t, 0.2), 0.0); s["pau"] = -3.0 * wave(t, 0.08)
    s["bw"] = -3.0 + 1.5 * wave(t, 0.1); s["tip"] = PLANT; s["fa"] = (2.2 * wave(t, 0.1), -4.0 * wave(t, 0.2), 9.0 * wave(t, 0.34) + 3.0 * wave(t, 0.1, 2))
    s["cape"] = 2.6 * wave(t, 0.18); s["rags"] = 4.6 * wave(t, 0.32) + 1.6 * wave(t, 0.1, 2); s["talon"] = 5.0 * wave(t, 0.4) + 1.8 * wave(t, 0.2, 2); s["tab"] = 3.0 * wave(t, 0.28)
    s["w1"] = 8.0 * wave(t, 0.1, 2); s["w2"] = 7.0 * wave(t, 0.35, 2); s["w3"] = 6.0 * wave(t, 0.6, 2)
    return s


def idle(rig) -> dict: return kp.clip(rig, "idle", [(0.0, {}, "l"), (IDLE_SEC, {}, "l")], {}, loop=True, tweak=breathe)


def build(rig) -> dict:
    out = {"idle": idle(rig)}
    for n in MODULES:
        try: m = importlib.import_module(n)
        except ModuleNotFoundError: continue
        out.update(m.build(rig)); META.append(getattr(m, "META", {}))
    return out
