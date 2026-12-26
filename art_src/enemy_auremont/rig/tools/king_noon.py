"""The Sun That Never Sets, for when less than half his life is left. A king does it with one hand, the other behind his back. The palm turned up lifts a sun out of the stone; the field is day, and he hangs in the
air before it. The hand comes down, whips up, slams down: three ropes of its fire; then the other hand comes out and he throws himself open: noon. He shuts his fist on his chest and the sun goes black. Silence. Four
more, of black fire, left and right, each sooner than the last. Then he reaches out, takes hold of the sun itself, strains, and hauls it down with his whole weight as he lands. ONE run of time (0 = the first
blow); the arms by their joints (king_solve.joints), his weight: body.py, the sun: fx/noon.py."""
import math

import body
from king_solve import at, clip, grips, ramp, reach

GAPS = (0.0, 0.55, 1.35, 2.45, 4.25, 4.70, 5.08, 5.42, 7.35); B2, B3, B4, B5, B6, B7, B8, B9 = GAPS[1:]
START, STOP = (-3.0, 0.20, 0.85, 1.75, 2.85, 4.42, 4.86, 5.22, 5.62), (0.45, 1.10, 2.00, 3.10, 4.65, 5.05, 5.42, 5.85, 9.1)
EARLY, HOME, SHOWN = 0.0, 561.0, 0.7031 * 1.16; PX = 4.963; UP = 9.0
where = lambda t: HOME


def _p(l, r, lean, head, **k) -> dict: return dict({"fk": 1.0, "lu": l[0], "lx": l[1], "lw": (l[2] if len(l) > 2 else 4) + 14, "ru": r[0], "rx": r[1], "rw": r[2] if len(r) > 2 else 4, "lean": lean, "head": head}, **k)


AIR = dict(lf=(-4, 0.6, 14), rf=(-5.5, 1.6, 10)); BACK = dict(lf=(-1.0, 0.0, 22), rf=(-2.5, 0.8, 19)); FALL = dict(lf=(-14, -0.2, 0), rf=(-3.5, 0.9, 0))      # his toes hang, and swing back as he throws himself forward; he comes down on a wide step
HOMER = (7, -57, 0)      # the right hand behind his back
OFF = dict(fk=0.0, lu=13, lx=2, lw=14, ru=7, rx=-57)
LOW = _p((16, 52, 6), HOMER, 1, 6, core=1.6, pel=(0.6, 1.8, 0))
HALF = _p((44, 48, 10), HOMER, 3, 0, sl=(-1, 0), pad=5, core=1.6, pel=(0.4, 1.0, 0))
RISEN = _p((78, 30, 12), HOMER, 7, -8, sl=(-2, -2), pad=7, core=1.6, **AIR)
UP1 = _p((88, 62, 8), HOMER, 8, -5, sl=(1, -2), pad=8, core=1.5, pel=(1.5, 0, -1), **AIR)
ONE = _p((58, 4, -14), HOMER, -10, 9, sl=(-5, 1), pad=3, core=2.3, gust=5, pel=(-2, 1.0, 2), **BACK)
COCK = _p((18, 34, -6), HOMER, -5, 6, sl=(0, 2), pad=3, core=1.6, pel=(0, 1.4, 1), **BACK)
TWO = _p((98, 26, 14), HOMER, 7, -7, sl=(-3, -3), pad=9, core=2.3, gust=5, pel=(-1, -0.6, -1), **AIR)
UP3 = _p((136, 30, 8), HOMER, 12, -9, sl=(2, -4), pad=12, core=1.3, pel=(2.2, -0.6, -2), **AIR)
THREE = _p((44, 2, -14), HOMER, -14, 13, sl=(-5, 3), pad=1, core=2.5, gust=8, wind=2, pel=(-3, 2.0, 3), **BACK)
IN = _p((22, 106, 0), (26, 74, 0), -6, 11, sl=(1, 1), sr=(-1, 1), pad=2, core=0.7, pel=(0.8, 1.4, 1), **BACK)
NOON = _p((84, 8, 4), (74, 18, 4), 12, -11, sl=(-3, -1), sr=(4, -1), pad=11, core=3.0, gust=11, pel=(1.0, -0.8, -2), **AIR)
FIST = _p((66, 44, 6), (24, -20, 0), 3, 3, sl=(-2, 0), sr=(1, 0), pad=5, core=1.2, **AIR)
SHUT = _p((30, 104, 4), HOMER, -4, 12, sl=(0, 0.5), pad=2, core=0.4, **AIR)
FIVE = _p((78, 4, -8), (12, -40, 0), -11, 8, sl=(-5, 0), pad=4, core=1.7, gust=4, pel=(-1.5, 0.6, 1), **BACK)
SIX = _p((34, 88, 0), (-62, -14, 0), -9, 8, sl=(2, 0), sr=(-7, 0), pad=4, core=1.7, gust=5, pel=(-2, 0.6, 1), **BACK)
SEV = _p((72, 4, -8), (-4, -72, 0), -10, 8, sl=(-5, 0), sr=(0, 0), pad=4, core=1.8, gust=4, pel=(-1.5, 0.8, 1), **BACK)
EIG = _p((52, 6, -10), (-50, -16, 0), -14, 12, sl=(-4, 2), sr=(-6, 2), pad=2, core=2.2, gust=8, pel=(-3, 1.6, 2), **BACK)
REACH = _p((116, 18, 8), (34, 26, 4), 11, -12, sl=(-2, -4), sr=(2, 0), pad=13, core=0.7, pel=(1.6, -0.6, -2), **AIR)
GRIP = _p((110, 26, 2), (40, 30, 6), 13, -13, sl=(0, -4), sr=(3, 0), pad=12, core=0.5, pel=(2.4, -0.6, -3), **AIR)
PULL = _p((26, 12, -8), (58, 14, 0), -19, 17, sl=(-4, 4), sr=(4, 0), pel=(-4, 8.0, 3), pad=1, core=3.0, gust=12, wind=4, **FALL)
KEEP = _p((22, 20, -2), (44, 16, 0), -14, 15, pel=(-3.5, 7.0, 2), core=2.4, **FALL)
TAKE = _p((28, 76, 0), (14, -30, 0), 1, 4, pel=(-0.6, 1.6, 0), core=2.4, lf=(-8, -0.2, 0))
SAFE = dict(OFF, fk=1.0)
RUN = [(-3.0, OFF, "s"), (-2.55, LOW, "s"), (-2.25, LOW, "s"), (-1.45, HALF, "s"), (-0.50, RISEN, "s"), (-0.17, UP1, "s"), (-0.09, dict(UP1, lu=92), "l"), (0.0, ONE, "i"), (0.10, dict(ONE, lu=54), "o"), (B2 - 0.13, COCK, "s"), (B2, TWO, "i"), (B2 + 0.16, dict(TWO, lu=102, lean=8), "o"),
       (B3 - 0.26, UP3, "s"), (B3 - 0.12, dict(UP3, lu=141, lean=13), "l"), (B3, THREE, "i"), (B3 + 0.18, dict(THREE, lu=39), "o"), (B4 - 0.46, IN, "s"), (B4 - 0.12, dict(IN, lean=-8, core=0.5), "l"), (B4, NOON, "i"), (B4 + 0.28, dict(NOON, lu=87, lean=13), "o"),
       (3.05, FIST, "s"), (3.62, SHUT, "s"), (B5 - 0.16, dict(SHUT, lean=-1), "l"), (B5, FIVE, "i"), (B6 - 0.15, dict(FIVE, ru=22, rx=-86, lean=-8), "l"), (B6, SIX, "i"), (B7 - 0.14, dict(SIX, lu=24, lx=100), "l"), (B7, SEV, "i"), (B8 - 0.14, dict(SEV, lu=66, lx=58, ru=14, rx=-88, lean=-4), "l"), (B8, EIG, "i"), (B8 + 0.16, dict(EIG, lu=47), "o"),
       (6.15, REACH, "s"), (6.45, dict(REACH, lu=119), "s"), (6.75, GRIP, "s"), (B9 - 0.24, dict(GRIP, lean=15, lu=113), "l"), (B9, PULL, "i"), (B9 + 0.40, dict(PULL, lean=-17), "o"), (B9 + 0.75, KEEP, "s"), (8.45, TAKE, "s"), (8.90, OFF, "s")]
LIFT = [(-2.3, 0.0), (-0.4, UP), (B8, UP), (6.2, UP + 5), (B9 - 0.26, UP + 6), (B9, 0.0), (9.9, 0.0)]
_flow = body.flow(lambda t: at(RUN, t + 0.045), -3.0, 9.3)
RIGHT = [(-9.0, 0), (1.68, 1), (1.77, 3), (3.30, 1), (3.42, 0), (4.24, 1), (4.34, 3), (8.62, 0)]


def lift(t: float) -> float:
    for (a, x), (b, y) in zip(LIFT, LIFT[1:]):
        if a <= t <= b: u = (t - a) / (b - a); u = u * u if b == B9 else u * u * (3 - 2 * u); return x + (y - x) * u + (0.8 * math.sin(t * 2.1) * min(1.0, x / UP) if y > 0 else 0.0)
    return 0.0


def pose(t: float) -> dict:
    s = body.breath(_flow(t), t, 1.0 if t < 8.6 else max(0.0, 1 - (t - 8.6) / 0.3)); e = max(max(0.0, min(1.0, (t - 8.62) / 0.35)), 1 - min(1.0, max(0.0, (t + 3.0) / 0.3))); e = e * e * (3 - 2 * e); s["ty"] = lift(t)
    air = max(0.0, min(1.0, s["ty"] / 5)); hold = max(0.0, min(1.0, (t - 6.7) / 0.3)) * (t < B9 - 0.24)      # it is heavy: his arms shake under it
    s["lf"] = tuple(a * (air if i else 1) for i, a in enumerate(s["lf"])) if t < B9 - 0.3 else s["lf"]; s["rf"] = tuple(a * (air if i else 1) for i, a in enumerate(s["rf"])) if t < B9 - 0.3 else s["rf"]
    s["lu"] += 1.7 * math.sin(t * 57) * hold; s["lx"] += 1.5 * math.sin(t * 43 + 1) * hold
    if t > 8.1: q = max(0.0, 1 - abs(t - 8.35) / 0.18); s["lf"] = (s["lf"][0], s["lf"][1] - 2.5 * q, s["lf"][2] - 4 * q)
    if e > 0: n = at([(0.0, OFF, "l")], 0.0); s = {k: (tuple(a + (b - a) * e for a, b in zip(v, n[k])) if isinstance(v, tuple) else v + (n[k] - v) * e if k not in ("el", "er") else v) for k, v in s.items()}
    return s


def build(rig, warn: list) -> dict:
    H, O, F = "hand_l", "hand_l_open", "hand_l_fist"; out = {}; hand = [(-9.0, H), (-2.72, O), (3.18, F), (4.21, O), (4.60, F), (5.03, O), (6.62, F), (8.40, O), (8.62, H)]; cut = lambda L, t0, t1: [[0.0, [n for t, n in L if t <= t0 + 1e-6][-1]]] + [[round(t - t0, 3), n] for t, n in L if t0 < t < t1]
    eyes = {0: ramp((0.0, 0.0), (1.0, 0.8), (2.6, 1.0)), 4: ramp((0.0, 1.0), (0.6, 0.0), (1.2, 0.0), (1.38, 1.0)), 8: ramp((0.0, 1.0), (2.2, 1.0), (3.2, 0.0))}
    for k in range(9):
        t0 = START[k]; q = reach(cut(hand, t0, STOP[k])); q.update({n: cut([(a, b) for a, b in v], t0, STOP[k]) for n, v in grips(*RIGHT).items()})
        out["atk_noon_%d" % (k + 1)] = clip(rig, [(0.0, {}, "l"), (round(STOP[k] - t0, 3), {}, "l")], {"eyes": eyes.get(k, ramp((0.0, 1.0), (0.4, 1.0)))}, nxt="idle", hit=round(GAPS[k] - t0, 3), swap=q, tweak=lambda t, s, t0=t0: pose(t + t0))
    return out
