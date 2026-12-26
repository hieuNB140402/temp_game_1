"""Phase 3 opens (KingReveal): the sun has got free of Syzareth and is rising. A hand comes out of the light, takes it, shuts, and brings it home to his chest; in the dark it beats
twice; then he lets the arm down and stands there. Clip time 0 = KingReveal.HAND."""
from king_solve import clip, ramp, reach as arms

SEC = 3.45


def unveil(rig) -> dict:
    # the arm comes out of the chest straight, like a blade (KingReveal slides him along it and shows only what is out); the elbow just off the line
    reach = {"hl": (-23.5, -34.2), "al": (0, 0, 32), "lean": 2, "head": -5}
    grab, tight = dict(reach, hl=(-24.3, -34.5), al=(0, 0, 40)), dict(reach, hl=(-22.0, -33.4), al=(0, 0, 26))
    home = {"hl": (14.5, -19.5), "al": (0, 0, 12), "lean": -6, "head": -9, "sl": (-1, 1), "pel": (0, 0.6, 0), "core": 0.85}
    deep = dict(home, hl=(15.5, -20.5), lean=-7.5, head=-13, pel=(0, 1.0, 0))
    burst = {"hl": (-7, -9), "al": (0, 0, 14), "lean": 5, "head": 7, "pad": 9, "core": 1.55, "gust": 9}
    keys = [(0.0, reach, "l"), (0.36, reach, "l"), (0.46, grab, "o"), (0.58, tight, "s"), (0.64, dict(tight, hl=(-22.4, -32.9)), "l"), (0.7, tight, "l"), (1.08, tight, "l"), (1.24, home, "i"), (1.32, deep, "o"), (1.5, deep, "l"), (1.58, dict(deep, core=1.25), "o"), (1.76, deep, "s"), (1.94, dict(deep, core=1.3), "o"), (2.1, dict(deep, head=-15), "s"),
            (2.36, dict(deep, lean=-9, head=-16, pel=(0, 1.6, 0)), "s"), (2.5, burst, "o"), (2.66, dict(burst, lean=4), "l"), (3.1, {"lean": 1, "head": -4, "hl": (-2, -2), "core": 1.1}, "s"), (SEC, {}, "s")]
    return clip(rig, keys, {"eyes": ramp((0.0, 0.0), (2.2, 0.0), (2.4, 1.0), (3.0, 1.0), (SEC, 0.0))}, nxt="idle", swap=arms([[0.0, "hand_l_fist"], [0.24, "hand_l_open"], [0.9, "hand_l_fist"], [2.44, "hand_l_open"], [2.86, "hand_l"]]))


def build(rig, warn) -> dict: return {"unveil": unveil(rig)}
