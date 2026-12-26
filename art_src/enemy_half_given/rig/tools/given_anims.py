"""The Half-Given's clips (given_pose.py has the words of a spec)."""
import importlib.util
import os
from pathlib import Path

import given_pose as pp
from given_pose import clip

# How he stands: a beast that has been hurt. Low, the back leg driven into the stone, the sword's point resting on the floor, the claw open behind him, the head down and the eyes up.
STAND = {"hip": (-2.0, 12.0, -11), "tor": -28, "head": 28, "wl": 1, "pl": (-7.0, 16.0, -47), "sw": -40, "wr": 1, "pr": (5.0, 5.0, -38), "fl": (-10.0, 0, 0), "fr": (13.0, -1.5, 44), "kr": -1, "padl": 4, "padr": 6}


def idle(r) -> dict:
    """4.8 s. He pants, short and fast, the claw opening and closing with it; the feet never move. Once a round the cut pulls: it takes him by the chest towards the altar, the head is dragged after it, the point of the sword grates
    along the floor; he sets the claw against nothing and hauls himself back, and looks up."""
    S = STAND; O = pp.plus(S, hip=(0, 0.9, 0), tor=-1.8, head=1.6, pr=(0.4, 1.4, -5), padl=2, padr=-2); I = pp.plus(S, hip=(0, -0.8, 0), tor=1.8, head=-1.0, pr=(-0.4, -1.2, 7), padl=-3, padr=4); k = []
    for i in range(3): k += [(i * 0.72, O, "s"), (i * 0.72 + 0.27, I, "s"), (i * 0.72 + 0.36, pp.plus(I, tor=-0.3), "l")]
    pull = pp.plus(S, hip=(-3.6, 3.2, -4), tor=-9, head=-14, pl=(-5.0, 1.0, -5), sw=-1, pr=(7.0, -8.0, -34), padl=-6, padr=-7, hot=2); hold = pp.plus(pull, hip=(0.8, 0.6, 1), tor=-1, head=-3, hot=2)
    back = pp.plus(S, hip=(1.8, 1.6, 1), tor=3, head=-9, pl=(1.0, 0, 1), pr=(-2.0, 3.0, 22), padr=6, hot=1); up = pp.plus(S, hip=(0.6, -1.2, 1), tor=4, head=5, pl=(0.4, 0, 0), pr=(1.0, -2.0, -12), padl=-3, padr=4, hot=1)
    k += [(2.16, O, "s"), (2.24, dict(O, hot=1), "l"), (2.36, pull, "o")] + [(2.44 + 0.06 * i, pp.plus(hold, hip=(0.5 * (-1) ** i, 0, 0), tor=0.9 * (-1) ** i, pr=(0.8 * (-1) ** i, 0, 0), hot=2), "l") for i in range(8)] + [(3.12, back, "s"), (3.34, pp.plus(back, tor=-1, hot=1), "l"), (3.6, up, "s"), (3.9, pp.plus(up, tor=-1, head=1, hot=0), "s"), (4.3, dict(I, hot=0), "s"), (4.8, O, "s")]
    return clip(r, k, 4.8, loop=True, fx={"drip": pp.span(4.8, (0.0, 4.8))})


def _load(p: str):
    s = importlib.util.spec_from_file_location(Path(p).stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


EXTRA = [_load(p) for p in os.environ.get("GIVEN_EXTRA", "").split(":") if p]


def build(r) -> dict:
    o = {"idle": idle(r)}
    for m in EXTRA: o.update(m.build(r, STAND))
    return o
