"""Tribute: he holds out an open hand and asks for what is owed him. His own gauntlet, as large as a man, does to the hero what his hand does: he shuts his fingers and it shuts, he pulls and it wrings the
light out of him, and the light runs back into the sun in his chest. Four times: drawn from the side, dragged down from above, snatched back-handed, and, after a long wait with the palm held low, wrung up
from below as he stamps. ONE run of time (0 = the first blow). The large hand is fx/tribute.py; feet by footwork.py; the weight, the overlap and the breathing by body.py; the hero is never touched by the king himself."""
import math

import body
import footwork
from king_solve import at, clip, ramp, reach

GAPS = (0.0, 0.75, 1.35, 2.95); B2, B3, B4 = GAPS[1:]
START, STOP = (-1.6, 0.25, 1.0, 1.6), (0.40, 1.15, 1.75, 4.3)
LINE, LATE, EARLY, SHOWN, HOME = 24.0, 0.045, 0.045, 0.7031 * footwork.BOSS, 561.0


def _p(hl, a, lean, head, **k) -> dict: return dict({"hl": hl, "al": (0, 0, LINE + a), "lean": lean, "head": head}, **k)


ASK = _p((-31, -29), 22, -6, 5, sl=(-3, 0.5), sr=(2.4, -1.4), pel=(-1.8, 1.0, 1.5), core=1.2)
ONE = _p((-12, -30), 6, 9, -4, sl=(3, -1.5), sr=(-1.0, -0.4), hr=(-11.5, -6), pel=(2.6, 1.6, -2), core=1.7, gust=4, wind=5)
HIGH = _p((-13, -61), 16, 5, 4, sl=(1, -3), sr=(1.6, 0.4), pel=(1.4, 0.2, -1.5), pad=9, core=1.3)
TWO = _p((-26, -12), -6, -11, 6, sl=(-3.5, 3), sr=(2.8, -2.2), pel=(-1.6, 3.2, 1.5), core=1.8, gust=6, wind=-3)
ACROSS = _p((4, -31), -8, 5, 1, sl=(3, 0.6), sr=(-1.4, -0.4), pel=(1.8, 1.8, -2), core=1.4)
THREE = _p((-37, -35), -10, -13, 8, sl=(-4.5, -0.4), sr=(3.4, -1.8), pel=(-2.8, 2.6, 2), core=1.9, gust=6, wind=6)
LOW = _p((-28, -7), 24, -9, 7, sl=(-3, 2.2), sr=(2.4, -1.8), pel=(-1.6, 2.4, 1), core=1.2)
SINK = _p((-29, -3), 26, -12, 9, sl=(-3.6, 3), sr=(2.8, -2.2), pel=(-2.4, 3.6, 1.5), core=0.9)
FOUR = _p((-6, -37), 8, 12, -7, sl=(3.6, -2.4), sr=(-1.4, 0.2), hr=(-11, -5), pad=10, pel=(3.0, 2.2, -2.5), core=2.4, gust=7, wind=8)
RUN = [(-1.6, {}, "s"), (-1.28, _p((-6, -14), -10, 4.5, -3, sl=(0.5, -1.5), pel=(1.0, 0.6, -1)), "s"), (-0.68, ASK, "s"), (-0.15, dict(ASK, hl=(-32.5, -30), lean=-8, pel=(-2.6, 1.6, 2)), "s"), (0.0, ONE, "i"), (0.26, dict(ONE, hl=(-13, -29), lean=7), "s"),
       (0.55, HIGH, "s"), (B2 - 0.13, dict(HIGH, hl=(-11, -63), lean=7), "s"), (B2 + 0.01, TWO, "i"), (B2 + 0.20, dict(TWO, hl=(-25, -12), lean=-9), "s"),
       (1.17, ACROSS, "s"), (B3 - 0.11, dict(ACROSS, hl=(6, -31), lean=7), "s"), (B3 + 0.01, THREE, "i"), (B3 + 0.26, dict(THREE, hl=(-36, -34), lean=-11), "s"),
       (2.02, LOW, "s"), (B4 - 0.36, SINK, "s"), (B4 - 0.15, dict(SINK, hl=(-30, -1), lean=-14, pel=(-2.8, 4.4, 2)), "s"), (B4 + 0.01, FOUR, "i"), (B4 + 0.62, dict(FOUR, hl=(-8, -34), lean=9, head=-5), "s"), (3.98, {}, "s")]
ROAD = [(-1.6, HOME), (-0.98, HOME), (-0.42, 508), (-0.14, 504), (0.0, 516), (0.10, 522), (0.45, 520), (B2 - 0.14, 522), (B2, 510), (1.16, 520), (B3 - 0.10, 520), (B3, 494), (B3 + 0.10, 488), (B3 + 0.26, 490), (1.95, 520), (B4 - 0.16, 512), (B4, 532), (B4 + 0.10, 540), (B4 + 0.62, 540), (4.0, HOME)]
# two quiet steps up to him; the hand from above comes down with a heel; the third blow on a lunge; the last with a stamp as he leans away and pulls
FEET = {"l": [(-0.92, -0.62, 462, 4), (0.56, B2 - 0.02, 452, 6), (1.12, B3 - 0.02, 426, 8, 470), (1.66, 1.90, 470, 4), (B4 - 0.30, B4 - 0.01, 480, 17, 500), (3.62, 3.84, HOME - 43.6, 4)],
        "r": [(-0.72, -0.40, 536, 4), (0.18, 0.36, 548, 2), (1.58, 1.82, 552, 4), (3.80, 4.00, HOME + 19.7, 3)]}
STANDS = {"l": HOME - 43.6 * footwork.BOSS, "r": HOME + 19.7 * footwork.BOSS}; REST = {"lf": (-3.5, -0.2, 0.0), "rf": (-6.5, 0.9, 0.0), "pel": (0.0, 0.0, 0.0)}


where = body.glide(ROAD, -1.8, 4.6); FEET = footwork.grown(FEET, where, where, EARLY)
_flow = body.flow(lambda t: at(RUN, t + 0.05), -1.8, 4.6)      # early, so that the pull is done as the large hand shuts


def path(k: int) -> list:
    """The glide on blow k's own clock, a point every 0.04 s."""
    g = GAPS[k]; a, b = (-1.6 if k == 0 else GAPS[k - 1] + 0.05), (GAPS[k + 1] if k < 3 else 4.2); n = round((b - a) / 0.04)
    return [[round(a + i * (b - a) / n - g, 3), round(where(a + i * (b - a) / n), 1)] for i in range(n + 1)]


def pose(t: float) -> dict:
    s = body.breath(_flow(t), t, 1.0 if t < 3.9 else max(0.0, 1 - (t - 3.9) / 0.3)); u = max(0.0, min(1.0, (t - 3.95) / 0.25)); u = u * u * (3 - 2 * u); e = min(1.0, max(0.0, (t + 1.6) / 0.3))
    p = s["pel"]; f = footwork.plan(FEET, STANDS, where(t + EARLY), t, (p[0], p[1] + body.bob(FEET, t), p[2]), SHOWN); s.update({k: tuple(a + (b - a) * u for a, b in zip(v, REST[k])) for k, v in f.items()})
    if u > 0 or e < 1:      # out of the stance and home into it, to the pixel
        n = at([(0.0, {}, "l")], 0.0); m = max(u, 1 - e); s = {k: (tuple(a + (b - a) * m for a, b in zip(v, n[k])) if isinstance(v, tuple) else v + (n[k] - v) * m if k not in ("el", "er") else v) if k not in ("lf", "rf", "pel") else v for k, v in s.items()}
    if t > 2.2 and t < B4 - 0.15: s["hl"] = (s["hl"][0], s["hl"][1] + 0.35 * math.sin(t * 46) * min(1.0, (t - 2.2) * 1.5))      # it costs him something to hold it
    return s


def chest(rig, solve, t: float) -> tuple: x, y = rig.point(solve(rig, pose(t)), "core", (0.0, 0.0)); return where(t + EARLY) + (x - 500) * SHOWN, (y - 860) * SHOWN


def build(rig, warn: list) -> dict:
    H, O, F = "hand_l", "hand_l_open", "hand_l_fist"; out = {}
    swaps = ([[0.0, H], [0.30, O], [1.56, F]], [[0.0, F], [0.14, O], [0.46, F]], [[0.0, F], [0.06, O], [0.31, F]], [[0.0, F], [0.16, O], [1.31, F], [2.06, O], [2.36, H]])
    eyes = (ramp((0.0, 0.0), (0.6, 0.7), (1.6, 1.0), (2.0, 0.8)), ramp((0.0, 0.8), (0.5, 1.0)), ramp((0.0, 0.8), (0.35, 1.0)), ramp((0.0, 0.7), (1.3, 1.0), (2.0, 1.0), (2.6, 0.0)))
    for k in range(4): t0 = START[k]; out["atk_tribute_%d" % (k + 1)] = clip(rig, [(0.0, {}, "l"), (round(STOP[k] - t0, 3), {}, "l")], {"eyes": eyes[k]}, nxt="idle", hit=round(GAPS[k] - t0, 3), swap=reach(swaps[k]), tweak=lambda t, s, t0=t0: pose(t + t0))
    return out
