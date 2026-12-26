"""Rising Tide and the two small waves of Moontide: python -I waves.py <out dir> [names]   (60 fps, a cell = 4.96 pt, pivot = the ground under the hero)
  wave_N        out of his pool, over the hero (0.45 s before the blow to just after it)
  wave_crash_N  a hit: it comes down on him, a crown of water goes up, the rest washes off the field
  wave_split_N  a parry: thrown back to where it came from     wave_pass_N  a dodge: it falls where he stood (drawn behind him)"""
import sys
from pathlib import Path

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); import fxkit as fk  # noqa: E402
from breaker import Wave  # noqa: E402
from sea import Ink  # noqa: E402

OUT = Path(sys.argv[1]); INK = lambda: Ink((250, 124), (98, 116), -98); BLOW = .06


class F:
    def __init__(self, a): self.a = a


def save(name, fr, pv=(98, 116)): fk.save(OUT, name, [F(a) for a in fr], 60, pv)


def mk(n, who="stands"): return Wave({1: 44, 2: 57}[n], -.45, .0, from_x=92., L={1: 29., 2: 34.}[n], who=who, seed=n, top_v=(-240, -190), box=(-98, 150, 116), fade=42)


def roll(n): save(f"wave_{n}", mk(n).run(.12, INK(), 0))
def crash(n): save(f"wave_crash_{n}", mk(n).run(1.05, INK(), {1: 1., 2: 1.35}[n], first=BLOW))
def split(n): save(f"wave_split_{n}", mk(n, "shield").run(.95, INK(), {1: 1.1, 2: 1.4}[n], first=BLOW, lean=.42, at_x=9))
def passing(n): save(f"wave_pass_{n}", mk(n, "gone").run(.95, INK(), {1: .7, 2: .9}[n], first=BLOW, lean=-.5, at_x=-20))


ALL = {f"{a}_{n}": (lambda g=g, n=n: g(n)) for a, g in (("wave", roll), ("wave_crash", crash), ("wave_split", split), ("wave_pass", passing)) for n in (1, 2)}
if __name__ == "__main__":
    for k in sys.argv[2:] or ALL: ALL[k]()
