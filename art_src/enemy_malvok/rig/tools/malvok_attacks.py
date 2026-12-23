"""Malvok's reworked attacks (2026-12): he walks in on his own feet, dragging the cleaver through the stones. See malvok_walk.py for the clock."""
import malvok_walk as mw
from malvok_moves import blade

HEAD_OVER = {"jaw": 24, "head": 23}     # the arm that swings the cleaver passes behind his head (the owner)
# the blade trails behind him, its tip in the floor
DRAG = {"pel": (-6, 14, 5), "tor": 16, "head": -10, "tip": (424, 602), "bw": blade(48) - 0, "ab": (-16, 10, 6), "cape": -6, "loin": 6, "tail": (-10, -6, -4), "jaw": -6}


def _stride(dy: float, sway: float, **over) -> dict:
    """One half of a heavy step: the body falls onto the foot (dy) and rolls with it (sway)."""
    return dict(DRAG, pel=(-6, 14 + dy, 5 + 0.5 * sway), tor=16 + sway, head=-10 - 0.8 * sway, ab=(-16 - 3 * sway, 10 - 2 * sway, 6), cape=-6 - 2 * sway,
                tail=(-10 - sway, -6 - sway, -4 - 2 * sway), **over)


CLEAVE_MARCH = [[-1.58, 0.0], [-1.46, 0.10], [-1.30, 0.34], [-1.18, 0.42], [-1.02, 0.70], [-0.92, 0.77], [-0.76, 1.0]]


def cleave(rig, c: dict) -> dict:
    """Heavy Cleave: three heavy steps with the cleaver ploughing sparks behind him, a stop, the blade heaved up out of the floor and held over his
    head (the tell), a dip, one chop over the top that buries it at the hero's feet; he sinks, wrenches it out and leaps back."""
    way = mw.way_of(CLEAVE_MARCH, 240.0)
    E = -way.far
    turn = {"pel": (4, 12, 2), "tor": 10, "head": -8, "fwa": (326, 446), "bw": blade(84), "ab": (6, 6, 2), "cape": 4, "tail": (-4, -2, -2), "jaw": -8}
    plant = dict(DRAG, pel=(10, 26, -2), tor=6, head=-6, jaw=-14, cape=8, ab=(-8, 0, 0), fx={"eyes": 0.6})
    heave = dict(c["high"], pel=(14, 6, -4), tor=-8, head=-8, fwa=(352, 330), bw=blade(8), jaw=-18)
    high = dict(c["high"], bw=blade(-8), jaw=-22)
    creep = dict(c["creep"], bw=blade(-3), jaw=-26)
    dip = dict(c["dip"], bw=blade(2), jaw=-30)
    leap = {"pel": (6, -8, -2), "tor": 6, "head": -8, "jaw": -14, "fw": (-6, -10), "bw": 8, "ab": (-20, -10, -4), "cape": -24, "loin": 12, "tail": (-16, -10, -10)}
    land = {"pel": (4, 24, 4), "tor": 14, "head": -4, "jaw": -8, "fw": (4, 2), "bw": -4, "ab": (12, 8, 2), "cape": 14, "loin": -8, "tail": (-4, 0, 2)}
    keys = [(-1.85, {}), (-1.70, turn, "s"), (-1.56, _stride(4, 3), "s"), (-1.42, _stride(-6, -2), "s"), (-1.29, _stride(10, 4), "s"), (-1.15, _stride(-6, -2), "s"),
            (-1.01, _stride(10, 4), "s"), (-0.88, _stride(-4, -2), "s"), (-0.74, plant, "o"), (-0.64, dict(plant, pel=(12, 28, -3)), "s"), (-0.44, heave, "s"),
            (-0.34, high, "o"), (-0.19, creep, "s"), (-0.12, dip, "s"), (-0.05, c["over"], "i"), (0.0, c["hit"], "l"), (0.09, c["sink"], "o"), (0.2, c["jerk"], "s"),
            (0.32, c["yank"], "o"), (0.42, leap, "s"), (0.58, land, "i"), (0.72, dict(land, pel=(3, 18, 3)), "s"), (1.05, {}, "s")]
    front = [(-9, -1.56, 0, 0), (-1.30, -1.02, -205, 0), (-0.76, -0.11, E + 4, 0), (-0.005, 0.32, E - 26, 0), (0.46, 0.46, E - 8, -30), (0.58, 9, E, 0)]
    back = [(-9, -1.29, 0, 0), (-1.03, -0.70, E + 80, 0), (-0.52, 0.34, E + 6, 0), (0.44, 0.46, E + 6, -26), (0.60, 9, E, 0)]
    t0, t1 = -1.85, 1.05
    P = lambda *s: mw.pulses(t0, t1, *s)
    fx = {"drag": P((-1.56, -0.66)), "eyes": [[0.0, 0.0, "s"], [1.1, 0.4, "s"], [1.5, 1.0, "s"], [2.0, 1.0, "s"], [2.4, 0.0, "s"], [2.9, 0.0, "s"]],
          "impact": P((0.0, 0.12))}
    return mw.walk_clip(rig, "atk_cleave", keys, front, back, way, fx, extra={"blend": 0.12, "z": HEAD_OVER})


# ---- the claw: Quick Claw and the Ripper Combo ----
CLAW_MARCH = [[-1.12, 0.0], [-1.0, 0.12], [-0.86, 0.45], [-0.76, 0.53], [-0.60, 0.92], [-0.48, 1.0]]
RIPPER_MARCH = [[-1.36, 0.0], [-1.22, 0.12], [-1.04, 0.45], [-0.92, 0.53], [-0.72, 0.92], [-0.58, 1.0]]
# the free claw goes straight up beside his head, stays there (the tell), and comes straight down through the hero: no circling swing
COIL = {"pel": (16, 20, -3), "tor": -4, "head": 0, "tip": (430, 602), "bw": blade(56), "ab": (-16, 10, 6), "cape": 8, "loin": -6, "tail": (-14, -8, -6), "jaw": -10, "fx": {}}
COCK = dict(COIL, pel=(20, 14, -6), tor=-13, head=4, cape=12, jaw=-18)
SWIPE = {"pel": (-8, 18, 5), "tor": 14, "head": -2, "tip": (424, 602), "bw": blade(48), "ab": (10, 10, 0), "cape": -14, "loin": 10, "tail": (-10, -10, -12), "jaw": -22}
RAKE = dict(SWIPE, pel=(-26, 22, 7), tor=20, head=-6, cape=-26, loin=14, tail=(-10, -14, -18), jaw=-26)
RAKED = dict(RAKE, pel=(-28, 28, 9), tor=25, head=-10, cape=-16)


def _hand(m5: float, end: float) -> list:
    """The way of the free wrist: from his side forward and up past his face, held high over his brow, straight down through the hero, back by `end`."""
    return [(m5 - 0.16, 0, 0, 0, "s"), (m5 - 0.04, 300, 420, 40, "i"), (m5 + 0.06, 258, 330, 110, "l"), (m5 + 0.17, 292, 232, 112, "o"), (m5 + 0.24, 306, 222, 114, "s"), (-0.09, 312, 218, 116, "s"),
            (-0.045, 252, 268, 74, "i"), (0.0, 200, 376, 28, "l"), (0.08, 206, 418, 8, "o"), (0.17, 214, 424, 4, "s"), (end, 0, 0, 0, "s")]


# the free arm in front of everything while it is up (the owner's order), the drawn hands on top of it
ARM_OVER = {"arm_back": 25, "fore_back": 26, "claw_back": 27, "claw_up": 27, "claw_hit": 27}


# bent low after the rake, the cleaver behind him with its tip in the floor: where hit 1 ends and the rip begins
LOW = dict(DRAG, pel=(-14, 26, 8), tor=22, head=-12, tip=(430, 602), bw=blade(50), ab=(14, 14, 4), cape=-6, jaw=-12, tail=(-10, -8, -8))


def _way_in(rig, name: str, march: list, t0: float, tail_keys: list, t1: float, front_end: list, back_end: list) -> dict:
    """Three heavy steps, the free claw rising behind the shoulder on the last one, the rake; then `tail_keys`."""
    way = mw.way_of(march, 190.0)
    E = -way.far
    m = [a for a, _ in march]
    keys = [(t0, {}), (m[0] + 0.02, _stride(4, 3), "s"), ((m[1] + m[2]) / 2, _stride(-6, -2), "s"), (m[2] + 0.01, _stride(10, 4), "s"), ((m[3] + m[4]) / 2, _stride(-6, -2), "s"),
            (m[4] + 0.01, _stride(10, 4), "s"), (m[5] + 0.02, _stride(0, -2), "s"),
            (m[5] + 0.14, COIL, "s"), (-0.17, COCK, "s"), (-0.09, dict(COCK, pel=(22, 12, -7), tor=-15), "s"), (-0.04, SWIPE, "i"), (0.0, RAKE, "l"), (0.09, RAKED, "o")] + tail_keys
    front = [(-9, m[0] + 0.04, 0, 0), (m[2], m[4] - 0.03, -250, 0), (m[5] + 0.12, -0.10, E - 2, 0)] + [(a, b, E + x, y) for a, b, x, y in front_end]
    back = [(-9, m[2] + 0.01, 0, 0), (m[4], m[5] + 0.13, E + 62, 0)] + [(a, b, E + x, y) for a, b, x, y in back_end]
    fx = {"drag": mw.pulses(t0, t1, (m[0] + 0.02, m[5] + 0.1)), "eyes": [[0.0, 0.0, "s"], [round(-t0 - 0.4, 3), 0.5, "s"], [round(-t0 - 0.1, 3), 1.0, "s"], [round(t1 - t0, 3), 0.3, "s"]]}
    return mw.walk_clip(rig, name, keys, front, back, way, fx, extra={"blend": 0.12, "z": {**HEAD_OVER, **ARM_OVER}}, hand=_hand(m[5], 0.33), wrap=0.09,
                        swap=[(m[5] - 0.07, -0.05, "claw_up", [(m[5] - 0.07, -130), (m[5] + 0.06, -72), (m[5] + 0.17, -14), (m[5] + 0.24, -4), (-0.09, 4), (-0.05, -40)]),
                              (-0.05, 0.24, "claw_hit", [(-0.05, 46), (0.0, 0), (0.08, -16), (0.24, -20)])])


def claw(rig) -> dict:
    leap = {"pel": (6, -8, -2), "tor": 6, "head": -8, "jaw": -12, "fw": (0, -10), "bw": 6, "ab": (-24, -10, -4), "cape": -22, "loin": 12, "tail": (-16, -10, -10)}
    land = {"pel": (4, 22, 4), "tor": 13, "head": -4, "jaw": -8, "fw": (6, -4), "bw": -2, "ab": (12, 8, 2), "cape": 12, "loin": -8, "tail": (-4, 0, 2)}
    return _way_in(rig, "atk_claw", CLAW_MARCH, -1.24, [(0.2, dict(RAKED, pel=(-20, 24, 7), tor=22, cape=-4), "s"), (0.27, dict(RAKED, pel=(-8, 10, 3), tor=14, cape=-10, tip=(336, 588), bw=blade(88)), "s"), (0.34, leap, "s"), (0.5, land, "i"), (0.84, {}, "s")], 0.84,
                   [(-0.01, 0.24, -34, 0), (0.38, 0.38, -8, -30), (0.5, 9, 0, 0)], [(-0.24, 0.26, 8, 0), (0.38, 0.38, 8, -26), (0.52, 9, 0, 0)])


def ripper(rig, c: dict) -> dict:
    out = {"atk_ripper_1": _way_in(rig, "atk_ripper_1", RIPPER_MARCH, -1.50, [(0.34, LOW, "s")], 0.34, [(-0.01, 9, -34, 0)], [(-0.24, 9, 8, 0)])}
    # 2: he winds the cleaver further back, the tip grinding, then rips it along the floor and up through the hero, over his own head
    wound = dict(LOW, pel=(0, 34, 10), tor=28, head=-18, tip=(442, 602), bw=blade(42), cape=2, jaw=-20, tail=(-14, -10, -10))
    scoop = dict(LOW, pel=(-16, 28, 8), tor=18, head=-8, tip=(262, 606), bw=blade(112), cape=-14, jaw=-24, tail=(-14, -12, -12))
    rip = {"pel": (-26, 12, 1), "tor": 6, "head": -8, "fwa": (226, 398), "bw": blade(188), "ab": (-22, 10, 0), "cape": -26, "loin": 12, "tail": (-18, -14, -14), "jaw": -28}
    over = dict(rip, pel=(-18, 2, -5), tor=-12, head=-10, fwa=(256, 292), bw=blade(258), cape=-12, loin=-6)
    held = dict(over, pel=(-12, 4, -7), tor=-14, head=-6, fwa=(276, 288), bw=blade(292), cape=10, loin=-8, tail=(-34, -14, -10), jaw=-20)
    still = lambda t: 0.0
    still.far = 0.0
    keys = [(-0.62, LOW), (-0.26, wound, "s"), (-0.12, dict(wound, pel=(2, 36, 11)), "s"), (-0.05, scoop, "i"), (0.0, rip, "l"), (0.07, over, "o"), (0.27, held, "s")]
    out["atk_ripper_2"] = mw.walk_clip(rig, "atk_ripper_2", keys, [(-9, -0.14, -34, 0), (-0.02, 9, -52, 0)], [(-9, -0.2, 8, 0), (0.1, 9, -6, 0)], still,
                                       {"drag": mw.pulses(-0.62, 0.27, (-0.56, -0.04)), "eyes": [[0.0, 0.6, "s"], [0.4, 1.0, "s"], [0.89, 0.8, "s"]]}, extra={"z": HEAD_OVER})
    # 3: the cleaver is already up: he gathers under it, springs, and comes down on the hero with the blade and his whole weight
    gather = dict(held, pel=(12, 26, -5), tor=-14, head=-6, fwa=(266, 282), bw=blade(288), jaw=-22, ab=(-20, -8, -6))
    crouch = dict(gather, pel=(14, 34, -4), tor=-12, fwa=(262, 296), bw=blade(292), jaw=-28)
    spring = dict(held, pel=(-4, -26, -2), tor=-12, head=-10, fwa=(256, 238), bw=blade(300), cape=26, loin=-14, tail=(-6, 6, 8), jaw=-32)
    keys = [(-0.75, held), (-0.42, gather, "s"), (-0.24, crouch, "s"), (-0.11, spring, "o"), (-0.045, dict(c["over"], pel=(-10, -6, 2), fwa=(206, 300), bw=blade(236)), "i"), (0.0, c["hit"], "l"), (0.09, c["sink"], "o"),
            (0.2, c["yank"], "s"), (0.34, dict(c["yank"], pel=(4, 18, 3)), "s"), (0.65, {}, "s")]
    out["atk_ripper_3"] = mw.walk_clip(rig, "atk_ripper_3", keys, [(-9, -0.20, -52, 0), (-0.10, -0.08, -40, -34), (-0.005, 0.2, -26, 0), (0.34, 9, 0, 0)],
                                       [(-9, -0.18, -6, 0), (-0.10, -0.08, -6, -30), (0.0, 0.3, 6, 0), (0.42, 9, 0, 0)], still,
                                       {"eyes": [[0.0, 0.8, "s"], [0.4, 1.0, "s"], [0.9, 1.0, "s"], [1.4, 0.2, "s"]], "impact": mw.pulses(-0.75, 0.65, (0.0, 0.12))}, extra={"z": HEAD_OVER})
    return out


# ---- the lunge, its false start, and the cleave it runs into in the frenzy ----
LUNGE_MARCH = [[-0.2, 0.0], [-0.15, 0.09], [-0.1, 0.34], [-0.05, 0.7], [0.0, 1.0]]
FEINT_MARCH = [[-0.6, 0.0], [-0.53, 0.1], [-0.2, 0.1], [-0.15, 0.18], [-0.1, 0.41], [-0.05, 0.73], [0.0, 1.0]]
# crouched with the cleaver drawn back to the hip and levelled like a spear
AIM = {"pel": (18, 28, 6), "tor": 16, "head": -12, "fwa": (300, 436), "bw": blade(178), "ab": (12, -4, 0), "cape": 8, "loin": -6, "tail": (-20, -10, -6), "jaw": -10}
DRAWN = dict(AIM, pel=(28, 40, 9), tor=20, head=-16, fwa=(316, 442), bw=blade(177), ab=(16, -10, 0), tail=(-34, -14, -8), jaw=-18)
FLY = {"pel": (-22, 26, 15), "tor": 28, "head": -20, "fwa": (268, 430), "bw": blade(180), "ab": (34, 20, 8), "cape": -38, "loin": 22, "tail": (-44, -18, -8), "jaw": -24}
RAN = dict(FLY, pel=(-40, 30, 14), tor=30, head=-20, fwa=(170, 420), bw=blade(181), ab=(44, 24, 10), cape=-48, jaw=-30)
DEEP = dict(RAN, pel=(-46, 33, 14), fwa=(164, 422), cape=-26, tail=(-24, -14, -10))
# the serrated edge torn out: he throws his weight back and drags the blade home, low
TORN = {"pel": (0, 22, 0), "tor": 4, "head": -4, "fwa": (292, 420), "bw": blade(172), "ab": (6, 6, 2), "cape": 14, "loin": -10, "tail": (-8, -6, -4), "jaw": -26}


# the sword arm works on his far side: drawn under the body (over the front thigh) while the blade is levelled
UNDER = {"arm_front": 11, "fore_front": 12, "cleaver": 13, "claw_front": 14, "pelvis": 15, "loincloth": 16, "torso": 17, "arm_back": 18, "fore_back": 19, "claw_back": 20}


def _under(a: float, b: float) -> dict:
    return {p: [[round(a, 3), round(b, 3), z]] for p, z in UNDER.items()}


def _lunge(rig, name: str, march: list, t0: float, lead: list, front_in: list, back_in: list) -> dict:
    way = mw.way_of(march, 240.0)
    E = -way.far
    keys = lead + [(-0.24, DRAWN, "s"), (-0.2, dict(DRAWN, pel=(30, 42, 10)), "s"), (-0.11, FLY, "i"), (0.0, RAN, "o"), (0.06, DEEP, "o"), (0.17, dict(DEEP, pel=(-44, 34, 14)), "s"),
                   (0.3, TORN, "o"), (0.42, dict(TORN, pel=(4, 16, 1), jaw=-14), "s"), (0.8, {}, "s")]
    front = front_in + [(-0.02, 0.44, E - 44, 0), (0.58, 9, E, 0)]
    back = back_in + [(0.05, 0.24, E + 74, 0), (0.36, 9, E + 8, 0)]
    fx = {"eyes": [[0.0, 0.0, "s"], [round(-t0 - 0.5, 3), 0.5, "s"], [round(-t0 - 0.22, 3), 1.0, "s"], [round(-t0 + 0.2, 3), 1.0, "s"], [round(-t0 + 0.6, 3), 0.0, "s"]]}
    return mw.walk_clip(rig, name, keys, front, back, way, fx, extra={"blend": 0.12, "z": HEAD_OVER, "zt": _under(0.1, round(-t0 + 0.62, 3))})


def lunges(rig, c: dict) -> dict:
    out = {"atk_dash": _lunge(rig, "atk_dash", LUNGE_MARCH, -1.2, [(-1.2, {}), (-0.88, AIM, "s"), (-0.5, dict(AIM, pel=(20, 32, 7)), "s")], [(-9, -0.2, 0, 0)], [(-9, -0.12, 0, 0)])}
    # the false start: he stamps and stabs half way, blade short, then draws straight back
    false = dict(FLY, pel=(-6, 30, 12), tor=24, fwa=(262, 432), cape=-18, tail=(-26, -12, -8), jaw=-22)
    out["atk_dash_feint"] = _lunge(rig, "atk_dash_feint", FEINT_MARCH, -1.5, [(-1.5, {}), (-1.18, AIM, "s"), (-0.72, dict(AIM, pel=(24, 34, 8)), "s"), (-0.62, dict(AIM, pel=(24, 35, 8)), "s"),
                                    (-0.52, false, "o"), (-0.46, dict(false, pel=(-8, 32, 12)), "s"), (-0.34, DRAWN, "s")], [(-9, -0.6, 0, 0), (-0.52, -0.2, -62, 0)], [(-9, -0.12, 0, 0)])
    # the frenzy: the torn-out blade is heaved straight up for one more chop (its last 0.19 s are Heavy Cleave's own)
    still = lambda t: 0.0
    still.far = 0.0
    heave = dict(c["high"], pel=(10, 10, -3), tor=-6, head=-8, fwa=(300, 330), bw=blade(212), jaw=-18)
    high = dict(c["high"], bw=blade(-8), jaw=-24)
    leap = {"pel": (6, -8, -2), "tor": 6, "head": -8, "jaw": -14, "fw": (-6, -10), "bw": 8, "ab": (-20, -10, -4), "cape": -24, "loin": 12, "tail": (-16, -10, -10)}
    land = {"pel": (4, 24, 4), "tor": 14, "head": -4, "jaw": -8, "fw": (4, 2), "bw": -4, "ab": (12, 8, 2), "cape": 14, "loin": -8, "tail": (-4, 0, 2)}
    keys = [(-1.0, dict(TORN, pel=(4, 16, 1), jaw=-14)), (-0.8, dict(TORN, pel=(10, 26, 0), tor=0, jaw=-10), "s"), (-0.6, heave, "s"), (-0.44, high, "o"), (-0.19, dict(c["creep"], bw=blade(-3), jaw=-26), "s"),
            (-0.12, dict(c["dip"], bw=blade(2), jaw=-30), "s"), (-0.05, c["over"], "i"), (0.0, c["hit"], "l"), (0.09, c["sink"], "o"), (0.2, c["jerk"], "s"), (0.32, c["yank"], "o"), (0.42, leap, "s"),
            (0.58, land, "i"), (0.72, dict(land, pel=(3, 18, 3)), "s"), (1.05, {}, "s")]
    out["atk_cleave_chain"] = mw.walk_clip(rig, "atk_cleave_chain", keys, [(-9, -0.98, -44, 0), (-0.84, -0.11, 4, 0), (-0.005, 0.32, -26, 0), (0.46, 0.46, -8, -30), (0.58, 9, 0, 0)],
                                           [(-9, 0.34, 8, 0), (0.44, 0.46, 6, -26), (0.60, 9, 0, 0)], still,
                                           {"eyes": [[0.0, 0.6, "s"], [0.6, 1.0, "s"], [1.1, 1.0, "s"], [1.6, 0.0, "s"]], "impact": mw.pulses(-1.0, 1.05, (0.0, 0.12))}, extra={"blend": 0.12, "z": HEAD_OVER, "zt": _under(0.0, 0.36)})
    return out


# ---- Horn Charge: the bull's rush, the toss, the stomp ----
HORN_MARCH = [[-0.68, 0.0], [-0.52, 0.15], [-0.36, 0.40], [-0.18, 0.72], [-0.05, 0.96], [0.0, 1.0]]
# head down, horns levelled at the hero, the cleaver trailing behind him
LEVEL = {"pel": (10, 24, 8), "tor": 24, "head": 30, "tip": (440, 602), "bw": blade(44), "ab": (6, -4, 0), "cape": 2, "loin": 2, "tail": (-26, -10, -6), "jaw": -6, "sp": 8}
RUSH = dict(LEVEL, pel=(-16, 20, 14), tor=30, head=30, ab=(10, -14, 0), cape=-30, loin=18, tail=(-40, -14, -8), jaw=-10, sp=12)
GORE = dict(RUSH, pel=(-40, 24, 18), tor=32, head=26, cape=-40, jaw=-14)
TOSS = {"pel": (-22, 0, -4), "tor": -8, "head": -30, "tip": (430, 602), "bw": blade(52), "ab": (4, -22, -4), "cape": 18, "loin": -10, "tail": (-8, -14, -20), "jaw": -36, "sp": -6}
STAND = dict(TOSS, pel=(-6, 6, -7), tor=-8, head=-12, cape=10, tail=(-14, -8, -8), jaw=-20)


def horn(rig) -> dict:
    way = mw.way_of(HORN_MARCH, 190.0)
    E = -way.far
    low = dict(LEVEL, pel=(16, 32, 8), tor=26, head=34, tail=(-34, -14, -8))
    keys = [(-1.5, {}), (-1.24, LEVEL, "s"), (-1.12, dict(LEVEL, pel=(14, 20, 6)), "s"), (-0.94, dict(LEVEL, pel=(12, 28, 9), head=33), "s"), (-0.74, low, "s"), (-0.56, dict(RUSH, pel=(-6, 26, 14)), "s"), (-0.42, dict(RUSH, pel=(-16, 12, 14)), "s"),
            (-0.28, dict(RUSH, pel=(-18, 26, 15)), "s"), (-0.14, dict(RUSH, pel=(-24, 14, 16)), "s"), (0.0, GORE, "s"), (0.05, dict(GORE, pel=(-38, 18, 10), tor=18, head=6, jaw=-20), "l"), (0.13, TOSS, "o"), (0.32, STAND, "s")]
    front = [(-9, -1.22, 0, 0), (-1.06, -1.06, -26, -34), (-0.98, -0.86, 30, 0), (-0.72, -0.62, -8, 0), (-0.46, -0.30, -170, 0), (-0.03, 9, E - 34, 0)]
    back = [(-9, -0.5, 0, 0), (-0.26, -0.12, -250, 0), (0.12, 9, E + 26, 0)]
    fx = {"eyes": [[0.0, 0.0, "s"], [0.5, 0.6, "s"], [0.9, 1.0, "s"], [1.82, 0.8, "s"]], "drag": mw.pulses(-1.5, 0.32, (-0.66, 0.02))}
    out = {"atk_horn": mw.walk_clip(rig, "atk_horn", keys, front, back, way, fx, extra={"blend": 0.12, "z": HEAD_OVER, "zt": _under(0.1, 9.0)})}
    # the stomp: the knee drawn up under his chest, held (the tell), then the whole weight through one foot
    still = lambda t: 0.0
    still.far = 0.0
    up = dict(STAND, pel=(10, -4, -8), tor=-10, head=-14, tip=(440, 602), bw=blade(46), ab=(8, -34, -6), cape=14, loin=-14, jaw=-26, tail=(-20, -10, -8))
    top = dict(up, pel=(14, -8, -10), tor=-13, head=-18, ab=(6, -42, -8), jaw=-34)
    slam = {"pel": (-26, 34, 12), "tor": 24, "head": -4, "tip": (430, 602), "bw": blade(50), "ab": (26, 14, 6), "cape": -34, "loin": 18, "tail": (-4, -16, -22), "jaw": -30, "sp": 10}
    leap = {"pel": (6, -8, -2), "tor": 6, "head": -8, "jaw": -12, "fw": (0, -10), "bw": 6, "ab": (-24, -10, -4), "cape": -22, "loin": 12, "tail": (-16, -10, -10)}
    land = {"pel": (4, 22, 4), "tor": 13, "head": -4, "jaw": -8, "fw": (6, -4), "bw": -2, "ab": (12, 8, 2), "cape": 12, "loin": -8, "tail": (-4, 0, 2)}
    keys = [(-0.6, STAND), (-0.36, up, "o"), (-0.12, top, "s"), (-0.045, dict(slam, pel=(-14, 10, 4), tor=8, head=-10), "i"), (0.0, slam, "l"), (0.08, dict(slam, pel=(-26, 42, 13), tor=27, cape=-14), "o"),
            (0.22, dict(slam, pel=(-18, 32, 9), tor=18, cape=2), "s"), (0.3, dict(slam, pel=(-6, 14, 4), tor=12, cape=-10, tip=(336, 588), bw=blade(88), ab=(4, 0, 0)), "s"), (0.36, leap, "s"), (0.52, land, "i"), (0.86, {}, "s")]
    out["atk_stomp"] = mw.walk_clip(rig, "atk_stomp", keys, [(-9, -0.6, -34, 0), (-0.38, -0.06, -40, -96), (0.0, 0.26, -72, 0), (0.4, 0.4, -8, -30), (0.52, 9, 0, 0)],
                                    [(-9, 0.28, 26, 0), (0.4, 0.4, 8, -26), (0.54, 9, 0, 0)], still,
                                    {"eyes": [[0.0, 0.8, "s"], [0.3, 1.0, "s"], [0.8, 1.0, "s"], [1.3, 0.2, "s"]]}, extra={"z": HEAD_OVER, "zt": _under(0.0, 0.92)})
    return out


# ---- Tail Whip: the hero stands behind him ----
def tailwhip(rig) -> dict:
    """He hunches forward, the tail reared up behind him (the tell), then stamps a step back and it cracks out and down through the hero, onto the floor."""
    still = lambda t: 0.0
    still.far = 0.0
    hunch = {"pel": (-12, 20, 6), "tor": 20, "head": 4, "jaw": -12, "fw": (10, -10), "bw": -8, "ab": (16, 8, 0), "cape": 4, "loin": 10, "tail": (-52, -14, 6)}
    rear = dict(hunch, pel=(-20, 26, 9), tor=26, head=8, cape=8, tail=(-78, -14, 14), jaw=-20)
    lash = {"pel": (44, 16, -8), "tor": -4, "head": -16, "jaw": -34, "fw": (0, -14), "bw": -6, "ab": (10, 4, 0), "cape": 14, "loin": -16, "tail": (-26, 6, 16)}
    flat = dict(lash, pel=(48, 24, -6), tor=2, head=-8, tail=(-8, 8, 10))
    keys = [(-0.56, {}), (-0.36, hunch, "s"), (-0.16, rear, "o"), (-0.09, dict(rear, pel=(-22, 28, 10), tail=(-82, -16, 12)), "s"), (-0.035, dict(lash, pel=(20, 14, 0), tail=(-64, -4, -14)), "i"), (0.0, lash, "l"),
            (0.05, flat, "o"), (0.2, dict(flat, pel=(44, 22, -5)), "s"), (0.34, dict(hunch, pel=(14, 8, 2), tor=6, head=0, tail=(-10, -4, -2), ab=(4, 0, 0)), "s"), (0.52, {}, "s")]
    return {"atk_tailwhip": mw.walk_clip(rig, "atk_tailwhip", keys, [(-9, 0.02, 0, 0), (0.12, 0.2, 26, 0), (0.42, 9, 0, 0)], [(-9, -0.1, 0, 0), (-0.01, 0.26, 78, 0), (0.4, 9, 0, 0)], still,
                                         {"eyes": [[0.0, 0.2, "s"], [0.3, 1.0, "s"], [0.7, 0.8, "s"], [1.08, 0.0, "s"]]}, extra={"blend": 0.08, "z": HEAD_OVER})}


# ---- Frenzied Howl: what opens his second phase ----
def roar(rig) -> dict:
    """He folds up and draws breath, the spines on his back kindling (the tell), then rears, stamps, and howls straight at the hero until the jaws shake."""
    still = lambda t: 0.0
    still.far = 0.0
    inhale = {"pel": (10, 20, 2), "tor": 14, "head": 16, "jaw": -4, "tip": (436, 602), "bw": blade(46), "ab": (10, -20, 0), "cape": 6, "loin": -4, "tail": (-12, -6, -4), "sp": 6}
    full = dict(inhale, pel=(22, 36, 0), tor=8, head=22, ab=(14, -34, -4), cape=12, tail=(-30, -14, -10), sp=12)
    howl = {"pel": (-20, 12, 2), "tor": 12, "head": -24, "jaw": -44, "tip": (430, 602), "bw": blade(50), "ab": (4, -40, -8), "cape": -36, "loin": 20, "tail": (-48, -20, -12), "sp": -8}
    def shiver(i: int) -> dict:
        w = 1 if i % 2 else -1
        return dict(howl, pel=(-20 - 1.5 * w, 12 + w, 2), tor=12 + 0.8 * w, head=-24 - 2.5 * w, jaw=-44 + 3 * w, cape=-36 - 7 * w, loin=20 + 4 * w, tail=(-48 - 2 * w, -20 + 2 * w, -12 + 5 * w))
    keys = [(-1.55, {}), (-1.2, inhale, "s"), (-0.5, full, "s"), (-0.36, dict(full, pel=(23, 38, 0)), "s"), (-0.24, howl, "i")] + [(-0.24 + 0.06 * (i + 1), shiver(i), "s") for i in range(11)]
    keys += [(0.6, dict(howl, pel=(-10, 16, 4), tor=14, head=-8, jaw=-20, cape=-12, loin=6, tail=(-20, -8, -6)), "o"), (0.75, dict(inhale, pel=(-2, 12, 3), tor=9, head=-4, jaw=-12, ab=(2, -6, 0), tip=(336, 588), bw=blade(88)), "s"), (1.05, {}, "s")]
    fx = {"eyes": [[0.0, 0.2, "s"], [1.0, 0.9, "s"], [2.2, 1.0, "s"], [2.6, 0.5, "s"]], "spines": mw.pulses(-1.55, 1.05, (-0.85, 0.75)), "roar": mw.pulses(-1.55, 1.05, (-0.24, 0.42))}
    return {"atk_roar": mw.walk_clip(rig, "atk_roar", keys, [(-9, -0.34, 0, 0), (-0.22, 0.6, -44, 0), (0.78, 9, 0, 0)], [(-9, 9, 0, 0)], still, fx, extra={"blend": 0.12, "z": HEAD_OVER, "zt": _under(0.1, 2.28)})}


def build(rig, c: dict) -> dict:
    return {"atk_cleave": cleave(rig, c), "atk_claw": claw(rig), **ripper(rig, c), **lunges(rig, c), **horn(rig), **tailwhip(rig), **roar(rig)}
