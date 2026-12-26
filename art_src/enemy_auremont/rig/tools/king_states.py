"""King Auremont's state clips. He carries the sun and does not show the weight: his feet never move while he stands. Only a full Break makes a king kneel, one fist on the
stone, the other hand shut over the fire in his chest."""
import math

from king_solve import clip, grips, pulse, ramp, reach

IDLE_SEC, HURT_SEC, STUNNED_SEC = 6.4, 0.6, 3.0
arms = lambda l, r: {"fk": 1.0, "lu": l[0], "lx": l[1], "lw": l[2] + 14, "ru": r[0], "rx": r[1], "rw": r[2]}      # by their joints (king_solve.joints)
HOME = dict(arms((13, 2, 0), (7, -57, 0)), fk=0.0)
KNEEL = dict(arms((22, -128, -4), (-10, -6, -6)), pel=(2, 27, 0), lean=-23, head=-3, lf=(-9, 0, 0), rf=(15, 3, 62), core=1.1, pad=-4)
def fists(l, r) -> dict: q = reach([[t, "hand_l" + n] for t, n in l]); q.update(grips(*r)); return q


def idle(rig) -> dict:
    def live(t, s):
        q = math.tau * t / IDLE_SEC; w = lambda n, ph=0.0: math.sin(n * q - ph); b = w(2); u = t / IDLE_SEC
        k = lambda a, b2, c, d: max(0.0, min(1.0, (u - a) / (b2 - a))) if u < b2 else 1 - max(0.0, min(1.0, (u - c) / (d - c)))
        look = k(0.34, 0.44, 0.70, 0.84); look = look * look * (3 - 2 * look)
        return dict(s, pel=(0, 0.28 * b, 0), bel=0.5 * b, tor=-0.5 * b - 1.0 * look, head=-2.5 - 2.5 * look + 0.8 * w(2, 0.7), hl=(-0.4 * look, -0.55 * w(2, 0.35) - 0.8 * look), al=(0, 0, 1.6 * w(2, 0.9) + 5 * look), pad=4 + 1.4 * w(2, 0.45), core=1.0)
    return clip(rig, [(0.0, {}, "l"), (IDLE_SEC, {}, "l")], {"eyes": ramp((0.0, 0.0), (0.36 * IDLE_SEC, 0.0), (0.46 * IDLE_SEC, 1.0), (0.70 * IDLE_SEC, 1.0), (0.84 * IDLE_SEC, 0.0))}, loop=True, tweak=live)


def hurt(rig) -> dict:
    """The blow turns his shoulder and his face; the feet stay. Then he looks back at the one who struck him."""
    a = dict(arms((17, 8, 0), (8, -56, 0)), pel=(1, 0.4, 0), lean=5, head=6, sl=(1, 0))
    b = dict(arms((30, 24, 4), (10, -52, 0)), pel=(2.6, 0.8, 1), lean=11, head=17, sl=(2, -0.5), pad=8, gust=5, wind=-4, core=1.3)
    c = dict(arms((10, 14, 0), (6, -58, 0)), pel=(0.6, 1.4, 0), lean=-5, head=6, pad=1); d = dict(arms((12, 6, 0), (7, -57, 0)), lean=-2.5, head=-7); T = HURT_SEC
    return clip(rig, [(0.0, HOME, "s"), (0.035, a, "o"), (0.09, b, "o"), (0.16, dict(b, head=19), "l"), (0.29, c, "s"), (0.42, d, "s"), (T, HOME, "s")], {"sparks": pulse(T, (0.02, 0.09)), "eyes": ramp((0.0, 0.0), (0.24, 0.0), (0.36, 1.0), (0.48, 1.0), (T, 0.0))})


def stagger(rig) -> dict:
    """The fire in him slips. He takes one step that does not hold, and goes down."""
    a = dict(arms((58, 26, 6), (44, 20, 6)), pel=(4, 1, 3), lean=17, head=24, sl=(2, -1), pad=10, core=1.6); b = dict(arms((30, -74, 0), (26, -10, 0)), pel=(6, 5, 2), lean=4, head=2, rf=(7, 1.0, 10), core=1.4, pad=2)
    c = dict(KNEEL, pel=(2, 28.5, 0), lean=-31, head=-14, ru=-4)
    keys = [(0.0, HOME, "s"), (0.05, dict(arms((26, 10, 0), (14, -34, 0)), pel=(2, 0.5, 1), lean=9, head=11, sl=(2, 0), core=1.3), "l"), (0.16, a, "o"), (0.24, dict(a, head=20, lu=54), "l"), (0.44, b, "s"), (0.60, dict(KNEEL, pel=(2, 25, 0), head=2), "i"), (0.67, c, "o"), (0.84, dict(KNEEL, pel=(2, 26.4, 0)), "s"), (1.0, KNEEL, "s")]
    return clip(rig, keys, {"sparks": pulse(1.0, (0.02, 0.09)), "eyes": ramp((0.0, 0.0), (0.1, 1.0), (0.3, 1.0), (0.5, 0.0), (1.0, 0.0))}, nxt="stunned", swap=fists([[0.0, ""], [0.05, "_open"], [0.5, "_fist"]], [(0.0, 0), (0.03, 1), (0.07, 3), (0.5, 2)]))


def _kneel(t: float, s: dict) -> dict:
    """Heavy breath through the back; the hand on his chest works at the fire, the head sinks and is caught again."""
    q = math.tau * t / STUNNED_SEC; w = lambda n, ph=0.0: math.sin(n * q - ph); b = w(2)
    return dict(KNEEL, pel=(2, 27 - 0.7 * b, 0), lean=-23 + 2.4 * b, head=-3 - 5 * w(1, 0.4) + 1.6 * w(2, 0.8), lu=22 + 1.5 * w(2, 0.5), lx=-128 + 3 * w(3), ru=-10 - 2.4 * b, core=1.1 + 0.16 * w(3, 0.2), pad=-4 + 3 * w(2, 0.3))


DOWN = fists([[0.0, "_fist"]], [(0.0, 2)])


def stunned(rig) -> dict: return clip(rig, [(0.0, KNEEL, "l"), (STUNNED_SEC, KNEEL, "l")], {"eyes": [[0.0, 0.0, "l"], [STUNNED_SEC, 0.0, "l"]]}, loop=True, tweak=_kneel, swap=DOWN)


def hurt_stunned(rig) -> dict:
    s = _kneel(0.0, {}); a = dict(s, pel=(4, 26, 2), lean=-10, head=6, lu=30, lx=-118, ru=4, core=1.5, pad=5); b = dict(s, lean=-30, head=-12, pel=(1.6, 28, 0))
    return clip(rig, [(0.0, s, "s"), (0.05, dict(a, head=-2), "o"), (0.1, a, "o"), (0.16, a, "l"), (0.3, b, "s"), (0.44, s, "s")], {"sparks": pulse(0.44, (0.02, 0.09)), "eyes": [[0.0, 0.0, "l"], [0.44, 0.0, "l"]]}, nxt="stunned", swap=DOWN)


def recover(rig) -> dict:
    """The eyes first, then the head, then the man: he gets up as if he had chosen to kneel."""
    s = _kneel(0.0, {}); a = dict(s, head=9, core=1.0, lean=-24); b = dict(arms((26, -84, 0), (6, -14, 0)), pel=(-1, 15, 0), lean=-20, head=4, lf=(-9, 0, 0), rf=(9, 1, 22), core=1.2)
    c = dict(arms((36, 14, 0), (22, -22, 0)), pel=(-0.6, 2, 0), lean=-3, head=5, lf=(-4, -1.4, -6), core=1.5, pad=7, gust=6); d = dict(arms((20, 8, 0), (12, -44, 0)), lean=4, head=1, core=1.15, pad=6)
    return clip(rig, [(0.0, s, "s"), (0.24, a, "s"), (0.5, b, "s"), (0.74, c, "s"), (0.88, d, "s"), (1.1, HOME, "s")], {"eyes": ramp((0.0, 0.0), (0.12, 1.0), (0.8, 1.0), (1.1, 0.0))}, nxt="idle", swap=fists([[0.0, "_fist"], [0.52, "_open"], [0.9, ""]], [(0.0, 2), (0.56, 3), (0.86, 1), (0.94, 0)]))


SPENT = dict(KNEEL, **dict(arms((8, -6, 0), (-6, -8, 0)), pel=(2, 28, 0), lean=-17, head=-15, core=0.0, pad=-6))
SPENT_AT = 2.5      # from here on KingDawn shows art_src/enemy_auremont/fx/dawn.py in his place


def defeated(rig) -> dict:
    """He goes down with both hands shut over the sun; it comes out between his fingers, whatever he does; then it is gone and there is nothing left to hold up the armour."""
    hold = dict(KNEEL, **arms((24, -132, -4), (22, -122, 0))); bow = dict(hold, pel=(2, 29, 0), lean=-32, head=-16, core=1.5, lu=20, ru=17)
    pull = dict(bow, pel=(1, 28.4, 0), lean=-27, head=-6, core=1.9); free = dict(KNEEL, **dict(arms((58, 30, 6), (46, 26, 6)), pel=(4, 25.4, 2), lean=9, head=20, core=0.9, pad=9, gust=7)); fall = dict(SPENT, **arms((14, 6, 0), (6, -4, 0)))
    keys = [(0.0, HOME, "s"), (0.05, dict(arms((30, 24, 4), (14, -30, 0)), pel=(3, 0.8, 1), lean=12, head=18, sl=(2, -0.5), pad=8, core=1.6), "o"), (0.16, dict(arms((36, 10, 0), (30, -20, 0)), pel=(4, 2, 2), lean=9, head=14, core=1.6), "s"), (0.46, dict(hold, pel=(2, 25, 0), head=2), "i"), (0.54, dict(hold, pel=(2, 28.5, 0), lean=-29, head=-12), "o"),
            (0.8, hold, "s"), (1.0, bow, "s"), (1.12, pull, "s"), (1.26, dict(bow, head=-18), "s"), (1.42, dict(pull, lean=-24, head=0, core=2.2), "s"), (1.5, dict(pull, lean=-22, head=4, core=2.2), "l"), (1.6, free, "o"), (1.78, dict(free, lean=7, head=17, core=0.0), "s"), (2.12, fall, "s"), (2.36, dict(SPENT, lean=-19, head=-18), "s"), (SPENT_AT, SPENT, "s"), (3.0, SPENT, "l")]
    return clip(rig, keys, {"sparks": pulse(3.0, (0.02, 0.09)), "eyes": ramp((0.0, 0.0), (0.1, 1.0), (1.45, 1.0), (1.7, 0.0), (3.0, 0.0))}, swap=fists([[0.0, ""], [0.04, "_open"], [0.4, "_fist"], [1.53, "_open"], [2.1, ""]], [(0.0, 0), (0.05, 1), (0.1, 3), (0.42, 2), (1.53, 3), (2.14, 1)]))


def build(rig, warn) -> dict: return {f.__name__: f(rig) for f in (idle, hurt, stagger, stunned, hurt_stunned, recover, defeated)}
