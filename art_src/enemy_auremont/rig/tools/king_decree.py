"""Royal Decree: he does not move from his place and does not look angry. His open hand goes up and takes the sun out of the sky, draws it down over the hero and leans on it: once, and again, lower.
Then he lifts it as high as he can reach, shuts his hand on it and drags it through the floor. ONE run of time for the three clips (0 = the first blow), so no clip begins where the last was not;
sun(t) is where the sun hangs: read off the height of that hand, so hand and sun can never disagree (fx/decree.py draws it)."""
from king_solve import at, clip, ramp, reach, solve

HIT = {"atk_decree_1": 1.5, "atk_decree_2": 0.45, "atk_decree_3": 1.40}
GAPS = (0.0, 0.60, 2.05)      # the blows after the first
B2, B3 = GAPS[1], GAPS[2]
LINE = 24.0      # this much turn lays the hand in one line with the forearm; a pose says how far the wrist is bent from there: + back (the palm pushes), - forward (it hangs)
LATE = 0.05      # and the hand follows the arm this much later, as a loose wrist does


def _p(hl, a, lean=0.0, head=0.0, **k) -> dict: return dict({"hl": hl, "al": (0, 0, LINE + a), "lean": lean, "head": head}, **k)


REACH = _p((-10, -61), 12, 3, 9, sl=(0, -1.5), pad=5)
OVER = _p((-22, -46), 16, 1, 0, sl=(-1, -1), pad=2)
ONE = _p((-25.5, -30), 26, -4, 3, sl=(-2, 0.5), pel=(0, 0.1, 0), core=1.35, gust=4)
LIFT = _p((-23.5, -42), -20, -1, 0, sl=(-1.5, -0.5))
TWO = _p((-24.5, -23), 28, -6, 5, sl=(-2.5, 1), pel=(-0.3, 0.4, 0), core=1.45, gust=6)
HIGH = _p((-9, -62), -10, 4, 9, sl=(0, -2), pad=8, core=1.2)
GRIP = dict(HIGH, al=(0, 0, LINE + 4), lean=5.5, head=10, pad=10, core=1.7, gust=4, wind=-3)
DRAG = _p((-17, -3), 8, -12, 4, sl=(-3, 2.5), pel=(-0.6, 1.6, -1), pad=3, core=1.9, gust=4.5, wind=-5)
RUN = [(-1.5, {}, "s"), (-0.92, REACH, "s"), (-0.76, dict(REACH, hl=(-10, -62)), "s"), (-0.30, OVER, "s"), (-0.13, dict(OVER, hl=(-21, -48), lean=2.5), "s"), (-0.01, ONE, "i"), (0.07, dict(ONE, hl=(-25, -27.5), lean=-5), "o"), (0.15, dict(ONE, hl=(-25, -28), al=(0, 0, LINE + 14)), "s"),
       (0.40, LIFT, "s"), (0.47, dict(LIFT, hl=(-23.2, -43)), "s"), (B2 - 0.01, TWO, "i"), (B2 + 0.08, dict(TWO, hl=(-24, -20), lean=-7.5), "o"), (B2 + 0.30, dict(TWO, hl=(-24, -21), al=(0, 0, LINE + 14)), "s"),
       (1.62, HIGH, "s"), (1.76, GRIP, "s"), (B3 - 0.14, dict(GRIP, hl=(-9, -63)), "l"), (B3 - 0.01, DRAG, "i"), (B3 + 0.09, dict(DRAG, hl=(-16, 1), lean=-14, pel=(-0.6, 2.4, -1)), "o"), (B3 + 0.45, dict(DRAG, hl=(-16, 0), lean=-10), "s"), (B3 + 1.0, {}, "s")]
HANG = [(-61.5, -113.0), (-47.0, -99.0), (-27.0, -76.0), (-16.0, -70.0), (5.0, -14.0), (9.0, 27.0)]      # the wrist's height (art px from its place at his side) -> the sun's (sheet px from the floor)


def wrist(rig, t: float) -> float: p = solve(rig, at(RUN, t)); return (rig.point(p, "hand_l")[1] - rig.pivot["hand_l"][1]) / 4


def sun(rig, t: float) -> float:
    if t > B3 + 0.09: return HANG[-1][1]
    h = max(HANG[0][0], min(HANG[-1][0], wrist(rig, t))); y = HANG[-1][1]
    for (a, u), (b, v) in zip(HANG, HANG[1:]):
        if h <= b: y = u + (v - u) * (h - a) / (b - a); break
    w = max(0.0, min(1.0, (t + 1.0) / 0.55)); w = 1 - (1 - w) ** 2      # it comes down out of the sky into the hand's reach
    return -235 + (y + 235) * w


def build(rig, warn: list) -> dict:
    def cut(name, gap, tail, eyes, swap):
        t0 = gap - HIT[name]; end = HIT[name] + tail
        return clip(rig, [(0.0, {}, "l"), (end, {}, "l")], {"eyes": eyes}, nxt="idle", hit=HIT[name], swap=reach(swap), tweak=lambda t, s: dict(at(RUN, t + t0), al=at(RUN, t + t0 - LATE)["al"]))
    h = HIT["atk_decree_3"]
    return {"atk_decree_1": cut("atk_decree_1", 0.0, 0.15, ramp((0.0, 0.0), (0.5, 0.7), (1.5, 1.0), (1.65, 0.6)), [[0.0, "hand_l"], [0.24, "hand_l_open"]]),
            "atk_decree_2": cut("atk_decree_2", B2, 0.05, ramp((0.0, 0.6), (0.45, 1.0), (0.5, 0.8)), [[0.0, "hand_l_open"]]),
            "atk_decree_3": cut("atk_decree_3", B3, 1.0, ramp((0.0, 0.8), (0.9, 1.0), (h + 0.3, 1.0), (h + 1.0, 0.0)), [[0.0, "hand_l_open"], [h - 0.33, "hand_l_fist"], [h + 0.62, "hand_l"]])}
