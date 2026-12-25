"""Syzareth comes into a fight: "through his own eclipse, twice" (2026-12-25; the beats are the owner's). The light is drawn off the field into one point (PULL to GONE). The eclipse he wears behind his skull
burns shut in the dark, as large as a door (RING), and he bursts out of it (BURST), head bare, over the hero and off the screen (AWAY), and the dark is torn off with him. The field lies empty.
Then the eclipse opens in the floor where he is to stand (PIT). He shoots up out of it (RISE), his wings stop him in the air (TOP), the eclipse comes up after him and locks behind his skull (JOIN: from there
it is the rig's own "corona"), and he drops on the stones with all his weight (LAND). He bends over and gathers all he has (GATHER), and screams it out (SCREAM). fx/enter.py draws all that is not him.
The owner refused: grown from small to large, a step through the door, a door that is not his own eclipse."""
import math

from syzareth_solve import clip

PULL, GONE, RING, BREATH, BURST, AWAY, PIT, RISE, TOP, JOIN, DROP, LAND, GATHER, SCREAM, SPENT, SEC = 0.02, 0.50, 0.56, 0.84, 0.98, 1.17, 1.62, 1.98, 2.20, 2.42, 2.50, 2.62, 2.84, 3.46, 4.30, 4.80
CELL = 4.963
DOOR, OFF, UP_ = (14.0, -57.5), (-215.0, -64.0), -25.0      # the middle of the door; where he is gone; how high he hangs (cells of the hero's pixel, from his place)
EDGE = 14.0      # px under his ground line: the edge of the pit


def road(t: float) -> tuple:
    """Where he is, in cells from his place."""
    if t < BURST: return 44.0, 0.0
    if AWAY < t < RISE - .002: return OFF[0] - 1400 * (t - AWAY), OFF[1]      # on past the edge of the widest screen
    if t < RISE - .002: u = min(1.0, (t - BURST) / (AWAY - BURST)); return 44 + (OFF[0] - 44) * u ** 1.15, OFF[1] * u ** 1.5
    if t < TOP: u = max(0.0, (t - RISE) / (TOP - RISE)); return 0.0, 112 + (UP_ - 112) * (1 - (1 - u) ** 2.2)
    if t < DROP: u = (t - TOP) / (DROP - TOP); return 0.0, UP_ - 5.0 * math.sin(math.pi * min(1.0, u * .8))
    y = road(DROP - .0001)[1]; u = min(1.0, (t - DROP) / (LAND - DROP)); return 0.0, y * (1 - u ** 1.8)


FLY = {"ty": 14, "pel": (0, 10, -30), "bel": -14, "tor": -30, "head": 34, "jaw": -34, "al": (128, 8, 6), "ar": (60, -20, -10), "wing": -64, "wm": -22, "wt": -44, "tail": (-30, -26, -20, 10), "lf": (118, -44, 74), "rf": (128, -66, 84)}
UPW = {"pel": (0, -10, 2), "bel": 4, "tor": 6, "head": 10, "jaw": -30, "al": (164, 16, 10), "ar": (160, 16, 10), "wing": -58, "wm": -20, "wt": -36, "tail": (20, 26, 30, -10), "lf": (6, -10, -24), "rf": (0, -6, -28), "ty": 20}
STOP = {"ty": 6, "pel": (8, -4, 5), "bel": 8, "tor": 15, "head": -4, "jaw": -36, "al": (132, 32, 30), "ar": (128, 34, 30), "wing": 14, "wm": 4, "wt": 12, "tail": (-14, -22, -28, 18), "lf": (-16, -40, 16), "rf": (24, -30, -8)}
FALLP = dict(STOP, tor=2, bel=0, head=-10, al=(150, 20, 20), ar=(146, 20, 20), wing=52, wm=14, wt=30, lf=(-26, -46, 14), rf=(34, -40, -4), tail=(-24, -30, -34, 14))
CROUCH = {"pel": (0, 100, -3), "bel": -13, "tor": -24, "head": -14, "jaw": -20, "al": (26, -8, -8), "ar": (30, -4, -4), "wing": 30, "wm": 12, "wt": 34, "tail": (12, 18, 22, -14), "lf": (-34, 0, 0), "rf": (44, 0, 8), "core": 1.3}
BENT = {"pel": (3, 58, -3), "bel": -13, "tor": -21, "head": -24, "jaw": -5, "al": (44, -96, -36), "ar": (44, -96, -36), "wing": -40, "wm": -10, "wt": -34, "tail": (14, 20, 26, -16), "lf": (-30, 0, 0), "rf": (38, 0, 6), "core": .8}
TIGHT = dict(BENT, pel=(4, 72, -4), tor=-29, bel=-17, head=-30, al=(30, -112, -42), ar=(30, -112, -42), wing=-66, wm=-18, wt=-46, core=.62)
OUT_ = {"pel": (4, 10, 3), "bel": 10, "tor": 17, "head": 10, "jaw": -44, "al": (104, 34, 36), "ar": (104, 34, 36), "wing": 4, "wm": 2, "wt": 10, "tail": (-18, -26, -34, 22), "lf": (-34, 0, 0), "rf": (42, 0, 6), "core": 2.0}
FORE = dict(OUT_, pel=(-6, 24, -3), bel=2, tor=-2, head=-12, al=(92, 36, 38), ar=(92, 36, 38), wing=8, wt=6)
SPENTP = {"pel": (0, 20, -1), "bel": -4, "tor": -9, "head": -14, "jaw": -12, "al": (24, 14, 12), "ar": (24, 14, 12), "wing": -6, "wt": -14, "tail": (4, 8, 12, -8), "lf": (-34, 0, 0), "rf": (42, 0, 6), "core": 1.1}
KEYS = [(0.0, FLY, "l"), (RISE - .02, FLY, "l"), (RISE - .01, UPW, "l"), (TOP - .06, UPW, "l"), (TOP + .03, STOP, "i"), (TOP + .10, dict(STOP, tor=19, wing=24, wt=20), "o"), (JOIN, dict(STOP, tor=12, wing=10), "s"), (DROP, FALLP, "s"), (LAND, dict(FALLP, wing=66, lf=(-34, 0, 0), rf=(44, 0, 8), ty=0), "l"),
        (LAND + .05, CROUCH, "i"), (LAND + .11, dict(CROUCH, pel=(0, 108, -3), tor=-28), "o"), (GATHER, dict(CROUCH, pel=(1, 98, -3)), "l"), (GATHER + .22, BENT, "s"), (SCREAM - .08, TIGHT, "s"), (SCREAM - .04, dict(TIGHT, pel=(4, 76, -4)), "l"),
        (SCREAM + .04, OUT_, "i"), (SCREAM + .11, dict(OUT_, tor=21, head=15, wing=15, wt=18), "o"), (SCREAM + .30, FORE, "s"), (SPENT - .10, dict(FORE, pel=(-7, 30, -3), tor=-5), "l"), (SPENT + .14, SPENTP, "s"), (SEC, {}, "s")]


def shake(t: float, s: dict) -> dict:
    a = 1.5 * min(1.0, max(0.0, (t - GATHER - .1) / .4)) if t < SCREAM - .03 else 2.0 * min(1.0, max(0.0, (SPENT + .05 - t) / .25)) if t > SCREAM + .06 else 0.0
    if GATHER < t < SPENT and a > 0:      # every sinew: first what he holds down, then what tears out of him
        q, w = math.sin(t * 97), math.sin(t * 71 + 1); s = dict(s, tor=s["tor"] + a * q, head=s["head"] + 1.5 * a * w, wing=s["wing"] + 1.6 * a * w, jaw=s["jaw"] + 1.5 * a * q, al=(s["al"][0] + 1.4 * a * w, *s["al"][1:]), ar=(s["ar"][0] - 1.4 * a * q, *s["ar"][1:]))
    return s


def build(rig, warn: list) -> dict:
    fx = {"veil": [[0.0, .25, "l"], [AWAY, .25, "l"], [RISE, .35, "l"], [TOP + .1, 0.0, "s"], [SEC, 0.0, "l"]], "dark": [[0.0, 0.0, "l"], [LAND, 0.0, "l"], [LAND + .1, .9, "o"], [SCREAM - .1, 1.7, "s"], [SCREAM + .1, .4, "l"], [SPENT, .6, "l"], [SEC, 0.85, "s"]],
          "aloft": [[0.0, 1.0, "l"], [LAND - .05, 1.0, "l"], [LAND + .03, 0.0, "l"], [SEC, 0.0, "l"]], "eyes": [[0.0, 0.0, "l"], [BURST, 1.0, "l"], [SPENT, 1.0, "l"], [SEC, 0.0, "s"]]}
    c = clip(rig, KEYS, fx, nxt="idle", warn=warn, tweak=shake)
    c["tracks"].append({"part": "corona", "keys": [[0.0, 0.0, 0.0, 0.0, 0.00001, 0.00001, "l"], [JOIN - .001, 0.0, 0.0, 0.0, 0.00001, 0.00001, "l"], [JOIN, 0.0, 0.0, 0.0, 1.0, 1.0, "l"], [SEC, 0.0, 0.0, 0.0, 1.0, 1.0, "l"]]})
    return {"enter": c}


def path() -> list:
    out = []
    for a, b in ((BURST, AWAY), (RISE, LAND)): n = round((b - a) * 60); out += [(a + i * (b - a) / n) for i in range(n + 1)] + ([AWAY + .25, RISE - .003] if b == AWAY else [])
    return [[round(t, 3), round(x * CELL, 1), round(y * CELL, 1)] for t, (x, y) in ((t, road(t)) for t in out)]


META = {"enter": {"path": path(), "hidden": BURST, "pit": EDGE, "shakes": [[BURST, 12, 0.2], [PIT + .1, 4, 0.3], [RISE, 12, 0.2], [LAND, 22, 0.36], [SCREAM - .4, 4, 0.36], [SCREAM, 24, 0.5], [SCREAM + .5, 12, 0.36]], "dim": [0.8, 0.42, 0.62, 0.3]}}
