"""The Pyre Eater's clips (pyre_pose.py has the words of a spec)."""
import importlib.util
import os
from pathlib import Path

import pyre_pose as pp
from pyre_pose import clip

STAND = {"hip": (0, 0, 0)}


def idle(r) -> dict:
    """A furnace that breathes (4.8 s): the great chest fills slowly and the cracks wake with it, the shoulders rise, the claws open; on the way out they close again. Legs dead still.
    Once a round the screams push up: he clenches, the jaw is forced open a little, light comes up the throat, and he shuts his mouth on it."""
    OUT = {"hip": (0, 1.2, 0), "tor": -2.0, "head": 2.0, "al": (3, -4, 3), "ar": (-3, 4, -4), "ta": (0, 1, 2), "padl": 2, "padr": -2}
    IN = {"hip": (0, -0.6, 0), "tor": 1.6, "head": -1.4, "al": (-4, 5, -6), "ar": (5, -5, 6), "ta": (1, -3, -6), "padl": -4, "padr": 4, "hot": 1}
    FULL = pp.plus(IN, hip=(-0.4, 0.4, -0.5), tor=1.2, head=-3.0, al=(-3, -6, 8), ar=(3, 6, -9), jaw=2.0, hot=1)
    PUSH = pp.plus(IN, hip=(-1.0, 1.4, -1.5), tor=-3.4, head=5.0, al=(4, -12, 16), ar=(-4, 12, -16), jaw=16.0, hot=2)
    SHUT = pp.plus(OUT, hip=(-0.6, 0.6, -0.8), tor=-1.6, head=7.0, al=(3, -9, 12), ar=(-3, 9, -12), hot=1)
    k = [(0.0, OUT), (1.05, IN), (2.2, OUT), (3.05, FULL), (3.3, PUSH, "q"), (3.62, pp.plus(PUSH, jaw=-3.0, head=-1.0, hot=2), "l"), (3.78, SHUT, "q"), (4.05, pp.plus(SHUT, head=-1.0, hot=1), "s"), (4.8, OUT)]
    return clip(r, [(a[0], dict(a[1], hot=0) if a[0] in (0.0, 2.2, 4.8) else a[1], *a[2:]) for a in k[:1] + [(0.55, pp.sample(k, 0.55) | {"hot": 1}, "s")] + k[1:2] + [(1.65, pp.sample(k, 1.65) | {"hot": 0}, "s")] + k[2:3] + [(2.62, pp.sample(k, 2.62) | {"hot": 1}, "s")] + k[3:]], 4.8, True)


def _load(p: str):
    s = importlib.util.spec_from_file_location(Path(p).stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


EXTRA = [_load(p) for p in os.environ.get("PYRE_EXTRA", "").split(":") if p]


def build(r) -> dict:
    o = {"idle": idle(r)}
    for m in EXTRA: o.update(m.build(r, STAND))
    return o
