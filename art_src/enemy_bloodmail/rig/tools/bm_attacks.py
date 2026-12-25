"""Bloodmail's attacks. Times in the tables are seconds from the blow. The glaive is long: when it has to pass close to the floor or the body the shaft slides through the near hand (sl) and is let out again
as the blade arrives. The far hand is his other weapon: open, it feels for the body he wants; on the shaft it gives the blow its weight."""
import bm_pose as bp
from bm_pose import clip, span, tip


def _p(a: dict, **b) -> dict:
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in ("hot", "kl", "kr", "gl", "fg", "gd", "sl") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def blow(r, keys: list, hit: float, fx: dict = None, **extra) -> dict:
    ks = [(round(k[0] + hit, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys]; return clip(r, ks, ks[-1][0], False, fx or {}, hit=hit, **extra)


# ---- 1. The Loose Arm: it winds up and throws the arm itself, glaive and all; the shoulder pays out a cord of blood. The arm hangs behind the hero. Then the other hand takes the cord and tears it home ----
LET_GO, HOME = -0.14, 0.15       # s from the first blow / from the second: the arm leaves the shoulder, the arm is back in it


def loose_1(r, S: dict) -> tuple:
    feel = {"hip": (-1, 2, -3), "tor": -4, "head": -6, "gl": (4, -3, 26), "fu": 66, "ff": 14, "fh": -6, "lf": (-6, 0, 0), "rf": (4, 0, 0), "hot": 1}
    wind = {"hip": (4, 6.5, 8), "tor": 15, "head": -14, "gl": (13, -19, 128), "sl": 4, "fu": 78, "ff": 10, "fh": -14, "lf": (-5, 0, 0), "rf": (7, 0, 0), "hot": 1, "pn": 10, "tab": -12}
    held = _p(wind, tor=5, head=-4, gl=(16, -18, 142), hot=2, pn=14)                             # the legs stand like stone, only the upper body strains
    hurl = {"hip": (-7, 2, -10), "tor": -8, "head": 10, "gl": (-12, -20, 92), "fu": -20, "ff": -20, "lf": (-16, -3, -8), "rf": (3, 0, 30), "hot": 2, "tab": 18, "pn": -8}
    lean = {"hip": (-10, 7, -14), "tor": -20, "head": 22, "gl": (-20, -8, 40), "fu": -70, "ff": -34, "fh": -10, "lf": (-20, 0, 0), "rf": (0, 0, 36), "hot": 2, "tab": 34, "pn": -16}
    jerk = _p(lean, tor=-5, head=4, pn=20)                                     # the cord runs out and pulls at him
    stay = _p(lean, tor=2, head=-2, fu=30, ff=10, tab=-20, hot=2, pn=6)
    h = 1.1; return blow(r, [(-1.1, S), (-0.9, feel, "s"), (-0.64, wind, "s"), (-0.46, held, "o"), (-0.27, _p(held, tor=2, gl=(17, -17.5, 148)), "s"), (LET_GO, hurl, "q"), (-0.05, lean, "l"), (0.05, lean, "l"), (0.1, jerk, "o"), (0.24, stay, "s"), (0.5, stay, "l")], h, {"eyes": span(1.6, (0.4, 1.4))}, post=bp.gone("near_upper", h + LET_GO, 9.0)), stay


def loose_2(r, S: dict, stay: dict) -> dict:
    grab = {"hip": (-10, 7, -14), "tor": -10, "head": 8, "gl": (-12, -8, 40), "fu": -96, "ff": -62, "fh": -20, "lf": (-20, 0, 0), "rf": (0, 0, 36), "hot": 2, "tab": 6, "pn": -8}
    load = _p(grab, tor=-5, head=4, hot=2)
    tear = {"hip": (-2, 7, 10), "tor": 14, "head": -10, "gl": (4, -14, 86), "fu": 30, "ff": -40, "fh": -10, "lf": (-12, 0, 0), "rf": (3, 0, 0), "hot": 2, "tab": -22, "pn": 14}
    wait = _p(tear, tor=5, head=-4, fu=14)
    slam = {"hip": (0, 7, 12), "tor": 21, "head": 14, "gl": (12, -17, 104), "fu": -30, "ff": -30, "lf": (-10, 0, 0), "rf": (4, 0, 0), "hot": 2, "tab": 20, "pn": -14}
    ring = _p(slam, tor=-10, head=-22, gl=(12, -15, 122), hot=2, pn=20)
    back = {"hip": (1, -8, 2), "tor": 2, "head": 2, "gl": (3, -14, 70), "fu": -14, "ff": -20, "lf": (-5, -10, 12), "rf": (3, -8, 16), "hot": 1, "tab": -14}
    down = {"hip": (1, 5.5, -4), "tor": -10, "head": -2, "gl": (0, 1, 10), "fu": -8, "ff": -26, "lf": (-4, 0, 0), "rf": (4, 0, 0), "hot": 1, "tab": 8, "pn": 5}
    h = 0.55; return blow(r, [(-0.55, stay), (-0.34, grab, "s"), (-0.17, load, "s"), (-0.05, tear, "q"), (0.06, wait, "o"), (HOME, slam, "l"), (0.2, ring, "o"), (0.3, _p(ring, tor=-2, hot=1), "s"), (0.42, back, "s"), (0.58, down, "q"), (0.74, _p(S, hip=(0.4, 1.4, 0), tor=-2, lf=(-2, 0, 0), rf=(2, 0, 0)), "s"), (1.0, S, "s")], h, {"eyes": span(1.55, (0.1, 0.9))}, post=bp.gone("near_upper", -1.0, h + HOME + 0.05), blend=0.05)


# ---- 2. A Fitting: it plants the glaive, spreads its arms, and the armour leaves it piece by piece; what stood inside stays behind on its legs and closes its hand: the armour shuts round the hero ----
OPEN, SHUT = -0.72, 0.74         # s from the blow: the upper body is an effect sheet (fitting.py) from OPEN to SHUT, so the pose must not move between them


def fitting(r, S: dict) -> dict:
    lift = {"hip": (1, 2, 2), "tor": 3, "head": -4, "gl": tip(54, 50, -57, 0), "fu": 20, "ff": 0, "lf": (-3, 0, 0), "rf": (3, 0, 0), "hot": 1, "pn": 6}
    plant = {"hip": (-0.5, 3, -2), "tor": -4, "head": 0, "gl": tip(52, 63, -57, 0), "fu": 48, "ff": 12, "lf": (-4, 0, 0), "rf": (4, 0, 0), "hot": 2, "stiff": 1}
    give = {"hip": (0, 2, 1), "tor": 7, "head": -12, "gl": tip(52, 63, -57, 0), "fu": 74, "ff": 22, "fh": -12, "lf": (-4, 0, 0), "rf": (4, 0, 0), "hot": 2, "stiff": 1}
    roll = _p(give, tor=-9, head=16, fu=-50, ff=-30, hot=1)
    h = 1.25; return blow(r, [(-1.25, S), (-1.08, lift, "s"), (-0.96, plant, "q"), (-0.8, give, "s"), (SHUT + 0.03, give, "l"), (0.92, roll, "s"), (1.2, S, "s")], h, {"eyes": span(2.45, (0.2, 2.1))}, post=bp.gone("torso", h + OPEN, h + SHUT))


# ---- 3. Night of the Filling: it throws its head back and pours itself out. What is left hangs on its glaive like washing, and the knight that rises behind it does the rest (filled.py) ----
def filled(r, S: dict) -> list:
    brace = {"hip": (0, 3, -2), "tor": -4, "head": 4, "gl": tip(52, 63, -57, 0), "fu": 14, "ff": -10, "lf": (-4, 0, 0), "rf": (4, 0, 0), "hot": 2}
    burst = _p(brace, hip=(0, -1.5, 3), tor=15, head=-22, fu=70, ff=30, fh=20)
    empty = {"hip": (0, 5, -3), "tor": -20, "head": -24, "gl": tip(52, 63, -57, 0), "fu": 18, "ff": 6, "fh": 0, "lf": (-4, 0, 0), "rf": (4, 0, 0), "hot": 3, "stiff": 1}
    hang = lambda k: _p(empty, tor=1.2 * k, head=2.5 * k, fu=3 * k)
    refill = _p(burst, hip=(0, 0.5, 0), tor=-3, head=6, hot=2); a, b, c = 1.2, 0.36, 1.36
    return [blow(r, [(-1.2, S), (-1.0, brace, "q"), (-0.82, burst, "o"), (-0.66, _p(burst, tor=2, head=-3, hot=2), "s"), (-0.42, empty, "q"), (0.0, hang(-1), "s"), (0.4, hang(1), "s")], a, {"eyes": span(1.6, (0.3, 0.6))}),
            blow(r, [(-0.36, hang(0)), (0.0, hang(1), "s"), (0.5, hang(0), "s")], b),
            blow(r, [(-1.36, hang(0)), (-0.9, hang(-1), "s"), (-0.3, hang(1), "s"), (0.0, hang(0), "s"), (0.62, empty, "s"), (0.76, _p(empty, tor=5, head=6, hot=1), "s"), (0.9, refill, "o"), (1.05, _p(refill, tor=-3, head=2, hot=1), "s"), (1.35, S, "s")], c, {"eyes": span(2.71, (2.1, 2.6))})]


def build(r, S: dict) -> dict:
    a, stay = loose_1(r, S); f = filled(r, S)
    return {"atk_loose_1": a, "atk_loose_2": loose_2(r, S, stay), "atk_fitting": fitting(r, S), "atk_filled_1": f[0], "atk_filled_2": f[1], "atk_filled_3": f[2]}
