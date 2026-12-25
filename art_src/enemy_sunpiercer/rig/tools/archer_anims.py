"""The Sunpiercer's clips for rig.json. Here: the idle; the states and the attacks are modules of their own (MODULES)."""
import importlib
import math

import archer_pose as ap

IDLE_SEC = 3.6
MODULES = ("archer_states", "archer_attacks", "archer_enter")
META: list = []


def wave(t: float, late: float = 0.0, harm: int = 1) -> float: return math.sin(2 * math.pi * (harm * t / IDLE_SEC - late))


def bump(t: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, up to 1 at b, held to c, 0 from d."""
    f = lambda u: u * u * (3 - 2 * u); return 0.0 if t <= a or t >= d else f((t - a) / (b - a)) if t < b else 1.0 if t <= c else f((d - t) / (d - c))


def breathe(t: float, s: dict) -> dict:
    """He does not breathe, he burns: the ring swells and the chest is lifted by it. Hips and legs stand dead still (the owner), the bow hangs from a loose arm and swings after it; once a round the head
    comes up and he looks for a light in the sky, and the bow hand closes."""
    look = bump(t, 1.5, 1.95, 2.55, 3.15); b = wave(t); s["lift"] = (0.0, 2.0 - 2.0 * b); s["tor"] = -0.6 + 1.5 * wave(t, 0.05) + 3.0 * look; s["head"] = (1.2 * wave(t, 0.2) + 2.0 * look, -1.6 * wave(t, 0.15) - 1.0 * look, -2.0 + 1.6 * wave(t, 0.25) + 11.0 * look)
    s["bh"] = (3.0 * wave(t, 0.2) - 5.0 * look, 4.0 - 4.0 * wave(t, 0.08) - 7.0 * look); s["bw"] = 2.6 * wave(t, 0.3) + 5.0 * look; s["rh"] = (3.4 * wave(t, 0.22), -1.5 - 3.4 * wave(t, 0.1)); s["rw"] = 5.0 * wave(t, 0.36); s["pau"] = -2.6 * wave(t, 0.08); s["flap"] = 2.4 * wave(t, 0.3) + 1.2 * wave(t, 0.1, 2); return s


def idle(rig) -> dict: return ap.clip(rig, "idle", [(0.0, {}, "l"), (IDLE_SEC, {}, "l")], {}, loop=True, tweak=breathe)


def build(rig) -> dict:
    out = {"idle": idle(rig)}
    for n in MODULES:
        try: m = importlib.import_module(n)
        except ModuleNotFoundError: continue
        out.update(m.build(rig)); META.append(getattr(m, "META", {}))
    return out
