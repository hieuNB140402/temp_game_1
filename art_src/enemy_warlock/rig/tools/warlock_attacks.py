"""The Lantern Warlock's spells. He stays where he stands: the demons do the hitting (fx/*.py, data/enemies.json `fx`). "hit" = when the blow of the clip lands.
The free arm is drawn over the head while it is up (zt)."""
import warlock_pose as wp

OVER = lambda a, b: {"arm_free_upper": [[a, b, 30]], "arm_free_lower": [[a, b, 31]]}


def grasp(r) -> dict:
    """Demon Grasp: he heaves the lantern up and drives it down on the stones (0.42): its fire spills and runs to the hero. The empty hand comes up from below before his
    face, talons spread; then he clenches it and drags it down, and the hand of the pit does the same (hit 1.30)."""
    lift = {"hip": (1.0, -0.6, 2), "tor": 6, "head": 4, "lu": 30, "lf": 18, "lh": -10, "fu": -14, "fl": -8, "sf": -4, "sb": -6}
    slam = {"hip": (-1.5, 5.0, -4), "tor": -13, "head": -4, "lf": -4, "set": 1.0, "fu": -26, "fl": -20, "sf": 6, "sb": -8, "ff": (-3, 0, 0), "fb": (2, 0, 0)}
    call = {"hip": (0.5, 0.5, 1), "tor": 3, "head": 3, "lu": -8, "lf": -2, "fu": 120, "fl": 26, "sf": 2, "sb": -4, "ff": (-3, 0, 0), "fb": (2, 0, 0)}
    crush = {"hip": (-1.5, 4.0, -4), "tor": -12, "head": -9, "lu": 4, "lf": 6, "fu": 80, "fl": 40, "sf": 6, "sb": -7, "ff": (-3, 0, 0), "fb": (2, 0, 0)}
    keys = [(0.0, {}), (0.26, lift, "s"), (0.32, lift, "l"), (0.42, slam, "i"), (0.52, dict(slam, hip=(-1.5, 4.4, -4)), "o"), (0.72, dict(call, fu=66, fl=44, tor=-2, head=-2, hip=(-0.5, 2.0, -1), lu=-14), "s"), (0.96, call, "s"), (1.14, dict(call, tor=4, fu=126, hip=(0.8, 0.2, 1)), "l"),
            (1.3, crush, "i"), (1.42, dict(crush, tor=-14, hip=(-1.5, 4.6, -4)), "o"), (1.86, dict(crush, tor=-13, fu=77), "l"), (2.35, {}, "s")]
    fx = {"fire": wp.span(0.0, 0.2, 2.35), "flare": wp.span(0.2, 0.44, 2.35), "eyes": [[0.0, 0.15, "l"], [0.7, 0.3, "l"], [1.0, 1.0, "s"], [1.8, 0.9, "l"], [2.35, 0.15, "l"]]}
    fx["fire"] = [[0.0, 1.0, "l"], [0.195, 1.0, "l"], [0.2, 0.0, "l"], [0.435, 0.0, "l"], [0.44, 1.0, "l"], [2.35, 1.0, "l"]]
    fx["palm"] = wp.span(0.62, 1.28, 2.35)
    return wp.clip(r, keys, 2.35, False, fx, hit=1.3, steady=True, zt=OVER(0.6, 2.1))


THROW = {"hip": (-2.0, 2.2, -5), "tor": -12, "head": -4, "lu": 22, "lf": 26, "lh": -8, "fu": -30, "fl": -18, "sf": 6, "sb": -9, "ff": (-4, 0, 0), "fb": (2, 0, 0)}
POINT = {"hip": (-1.5, 1.6, -4), "tor": -8, "head": -5, "lu": -4, "lf": 2, "fu": 92, "fl": 14, "sf": 5, "sb": -7, "ff": (-4, 0, 0), "fb": (2, 0, 0)}


def imps_1(r) -> dict:
    """Imp Rush: he swings the lantern back, slings it forward (0.44): two gobs of its fire fly out. Then the empty hand comes up before his face and points: go (hit 1.24)."""
    back = {"hip": (2.0, 1.2, 4), "tor": 9, "head": 2, "lu": -46, "lf": -26, "lh": 6, "fu": 14, "fl": 10, "sf": -5, "sb": 4}
    keys = [(0.0, {}), (0.24, back, "s"), (0.33, dict(back, tor=11, lu=-50), "l"), (0.44, THROW, "i"), (0.54, dict(THROW, lu=28, lf=30), "o"), (0.8, dict(POINT, fu=52, fl=50, lu=8, lf=8, tor=-5, hip=(-1, 1.0, -2)), "s"),
            (0.96, dict(POINT, fu=112, fl=30, tor=-2, head=0), "s"), (1.12, POINT, "o"), (1.5, dict(POINT, hip=(-1.5, 1.9, -4), fu=90), "l"), (2.0, {}, "s")]
    fx = {"fire": wp.span(0.0, 0.16, 2.0), "flare": wp.span(0.16, 0.47, 2.0), "eyes": [[0.0, 0.15, "l"], [0.6, 0.3, "l"], [1.0, 1.0, "s"], [1.5, 0.8, "l"], [2.0, 0.15, "l"]]}
    fx["fire"] = [[0.0, 1.0, "l"], [0.155, 1.0, "l"], [0.16, 0.0, "l"], [0.465, 0.0, "l"], [0.47, 1.0, "l"], [2.0, 1.0, "l"]]
    return wp.clip(r, keys, 2.0, False, fx, hit=1.24, steady=True, zt=OVER(0.7, 1.95))


def imps_2(r) -> dict:
    """The second one: the pointing hand goes up and drops like a headsman's (hit 0.56)."""
    up = dict(POINT, hip=(0.5, 0.2, 1), tor=4, head=3, fu=132, fl=22, lu=2); drop = dict(POINT, hip=(-2.5, 3.6, -6), tor=-14, head=-10, fu=66, fl=26, lu=6)
    keys = [(0.0, POINT), (0.26, up, "s"), (0.42, dict(up, fu=136), "l"), (0.56, drop, "i"), (0.66, dict(drop, tor=-15), "o"), (0.95, dict(drop, hip=(-2.5, 3.2, -6)), "l"), (1.4, {}, "s")]
    return wp.clip(r, keys, 1.4, False, {"eyes": [[0.0, 0.8, "l"], [0.4, 1.0, "l"], [0.95, 0.8, "l"], [1.4, 0.15, "l"]]}, hit=0.56, steady=True, zt=OVER(0.0, 1.35))


OPEN = {"hip": (1.0, -0.8, 2), "tor": 7, "head": 7, "lu": 44, "lf": 22, "lh": -8, "fu": 128, "fl": 20, "sf": -4, "sb": -7, "ff": (-2.5, 0, 0), "fb": (2.5, 0, 0)}


def gate_1(r) -> dict:
    """Hellgate: he heaves the lantern and the empty hand up to the sky (0.45) and the gate tears open behind him; the raised hand comes down like a claw and the thing in the gate
    does as he does (hit 1.35)."""
    dip = {"hip": (0, 3.0, -2), "tor": -8, "head": -8, "lu": -14, "lf": -6, "fu": 40, "fl": 34, "sf": 4, "sb": 3, "ff": (-2.5, 0, 0), "fb": (2.5, 0, 0)}
    down = dict(OPEN, hip=(-2, 2.6, -5), tor=-10, head=-6, lu=26, lf=20, fu=64, fl=30, sf=6, sb=-8)
    keys = [(0.0, {}), (0.22, dip, "s"), (0.45, OPEN, "o"), (0.75, dict(OPEN, tor=8, head=9), "s"), (1.0, dict(OPEN, tor=9, fu=134, hip=(1.4, -1, 3)), "s"), (1.22, dict(OPEN, tor=10, fu=138), "l"), (1.35, down, "i"), (1.45, dict(down, tor=-12), "o"), (2.05, down, "l"), (2.4, {}, "s")]
    fx = {"fire": [[0.0, 1.0, "l"], [0.295, 1.0, "l"], [0.3, 0.0, "l"], [2.3, 0.0, "l"], [2.305, 1.0, "l"], [2.4, 1.0, "l"]], "flare": wp.span(0.3, 2.3, 2.4), "eyes": [[0.0, 0.15, "l"], [0.45, 1.0, "s"], [2.4, 0.9, "l"]], "palm": wp.span(0.4, 1.32, 2.4)}
    return wp.clip(r, keys, 2.4, False, fx, hit=1.35, steady=True, zt=OVER(0.2, 2.35))


def gate_2(r) -> dict:
    """The fist: he throws the lantern and the hand up again and brings them down (hit 0.52)."""
    a = dict(OPEN, hip=(-2, 2.6, -5), tor=-12, head=-6, lu=26, lf=20, fu=64, fl=30, sf=6, sb=-8); up = dict(OPEN, tor=10, head=9, fu=138, hip=(1.6, -1.2, 3)); low = dict(a, hip=(-2.6, 4.4, -6), tor=-17, head=-9, fu=52, fl=26, lu=10, lf=10)
    keys = [(0.0, a), (0.24, up, "s"), (0.4, dict(up, tor=12), "l"), (0.52, low, "i"), (0.62, dict(low, tor=-19), "o"), (1.0, low, "l"), (1.4, {}, "s")]
    return wp.clip(r, keys, 1.4, False, {"fire": wp.span(1.3, 1.4, 1.4), "flare": wp.span(0.0, 1.295, 1.4), "eyes": wp.on(1.4, 0.9)}, hit=0.52, steady=True, zt=OVER(0.0, 1.35))


def gate_3(r) -> dict:
    """The breath: he draws both arms in and bows low under it, the lantern on the stones, as the fire goes over his head (hit 0.92)."""
    up = dict(OPEN, tor=11, head=10, fu=140); bow = {"hip": (0.5, 8.0, -4), "tor": -18, "head": -16, "lf": -6, "lh": 4, "set": 1.0, "fu": 86, "fl": 20, "sf": 7, "sb": -11, "ff": (-3.5, 0, 0), "fb": (4.5, 0, 0)}
    keys = [(0.0, dict(OPEN, hip=(-2.6, 4.4, -6), tor=-17, head=-9, fu=52, fl=26, lu=10, lf=10)), (0.34, up, "s"), (0.52, dict(up, tor=12), "l"), (0.7, bow, "i"), (0.8, dict(bow, hip=(0.5, 7.4, -4)), "s"), (1.62, dict(bow, tor=-19), "s"), (2.1, {}, "s")]
    return wp.clip(r, keys, 2.1, False, {"fire": wp.span(1.75, 2.1, 2.1), "flare": wp.span(0.0, 1.745, 2.1), "eyes": [[0.0, 1.0, "l"], [1.6, 1.0, "l"], [2.1, 0.15, "l"]]}, hit=0.92, steady=True, zt=OVER(0.0, 1.95))


def build(r) -> dict:
    return {"atk_wgate_1": gate_1(r), "atk_wgate_2": gate_2(r), "atk_wgate_3": gate_3(r), "atk_wgrasp": grasp(r), "atk_wimps_1": imps_1(r), "atk_wimps_2": imps_2(r)}
