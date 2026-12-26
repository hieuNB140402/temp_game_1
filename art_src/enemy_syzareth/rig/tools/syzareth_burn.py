"""His end at 5-5, when he is not the last (KingReveal): nothing swallows him. What he holds in his chest gets loose; he claws at it, is thrown open by the light, and burns to coal standing
like that. From STILL on he does not move: the picture of that pose is what art_src/enemy_auremont/fx/reveal.py turns to coal."""
import math

from syzareth_solve import clip
from syzareth_states import pulse, ramp

STILL, SEC = 1.3, 2.4


def burn(rig) -> dict:
    reel = {"pel": (20, 8, 5), "bel": 8, "tor": 16, "head": 26, "jaw": -28, "al": (84, 30, 24), "ar": (66, 26, 22), "shl": 12, "wing": -18, "wm": 8, "wt": 20, "tail": (-14, -20, -28, 18), "rf": (14, 0, 0)}
    grab = {"pel": (6, 26, 0), "bel": -8, "tor": -18, "head": -22, "jaw": -14, "al": (4, -112, -26), "ar": (-14, -106, -24), "wing": -16, "wm": -4, "wt": -16, "tail": (6, 8, 10, -10), "lf": (-14, 0, 0), "rf": (18, 0, 0)}
    torn = {"pel": (0, 0, 0), "bel": 5, "tor": 9, "head": 22, "jaw": -30, "al": (82, 14, 16), "ar": (78, 14, 14), "wing": 10, "wm": 2, "wt": 8, "tail": (-10, -16, -22, 14), "lf": (-14, 0, 0), "rf": (18, 0, 0), "core": 1.3}
    keys = [(0.0, {}, "s"), (0.07, dict(reel, head=8, tor=9), "o"), (0.14, reel, "o"), (0.24, dict(reel, head=28), "l"), (0.46, grab, "s"), (0.74, dict(grab, tor=-20), "l"), (0.84, dict(torn, tor=13, head=28, wing=16), "o"), (STILL, torn, "s"), (SEC, torn, "l")]

    def shake(t: float, s: dict) -> dict:
        if 0.44 < t < STILL:
            q = math.sin(t * 88) * (0.6 if t < 0.76 else 1.3 * (STILL - t) / (STILL - 0.76)); s = dict(s, tor=s["tor"] + 0.9 * q, head=s["head"] + 1.7 * q, wing=s["wing"] + 1.4 * q)
        return s
    fx = {"splash": pulse(SEC, (0.02, 0.09)), "eyes": ramp((0.0, 0.0), (0.46, 1.0), (0.84, 1.0), (1.2, 0.0), (SEC, 0.0)), "dark": ramp((0.0, 1.0), (0.12, 0.3), (0.6, 1.5), (0.84, 0.3), (1.2, 0.0), (SEC, 0.0))}
    return clip(rig, keys, fx, tweak=shake)


def build(rig, warn: list) -> dict: return {"burn": burn(rig)}
