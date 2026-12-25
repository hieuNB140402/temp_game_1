"""The Lantern Warlock's clips (warlock_pose.py has the spec's words)."""
import warlock_attacks
import warlock_enter
import warlock_pose as wp


def idle(r) -> dict:
    """He stands holding the lantern out (4.8 s): two slow breaths, the robe and the torn sleeve stirring as in a draught. After the first he lifts the lantern a
    little and leans his hood towards it, as if it had spoken; after the second his eyes flare at the hero."""
    a = {}
    up = {"hip": (0.2, -0.7, 0), "tor": -1.2, "head": 1.0, "lu": -1.5, "lf": -1.5, "fu": 1.5, "sf": 2.5, "sm": -1, "sb": -4, "fl": -3}
    listen = {"hip": (-0.8, 0.3, 0), "tor": -3.5, "head": -5.0, "lu": 9.0, "lf": 8.0, "lh": -5.0, "fu": 4.0, "fl": 4, "sf": 1, "sb": 1.5}
    keys = [(0.0, a), (0.75, up, "s"), (1.35, {"hip": (0, 0.2, 0), "sf": -1, "sb": 2, "fl": 2}, "s"), (1.95, listen, "s"), (2.65, dict(listen, head=-6.0, lu=10.5), "s"), (3.15, {"hip": (0, 0.1, 0), "sb": -1}, "s"),
            (3.85, dict(up, head=-2.0, sb=-5, sf=3.5), "s"), (4.8, a, "s")]
    return wp.clip(r, keys, 4.8, True, {"eyes": [[0.0, 0.15, "s"], [1.9, 0.1, "s"], [3.3, 0.2, "s"], [3.75, 0.7, "o"], [4.4, 0.3, "s"], [4.8, 0.15, "s"]]})


REEL = {"hip": (2.5, 0, 7), "tor": 15, "head": 14, "lu": 26, "lf": 14, "lh": -8, "fu": -58, "fl": -30, "sf": -12, "sm": -6, "sb": -10, "ff": (0.5, 0, 0), "fb": (3, 0, 0)}
KNEEL = {"hip": (2.0, 9.5, -3), "tor": -13, "head": -15, "lf": -6, "lh": 4, "set": 1.0, "fu": 24, "fl": 8, "sf": 7, "sb": -12, "sm": 0, "ff": (-1.5, 0, 0), "fb": (5, 0, 0)}


def _p(a: dict, **b) -> dict:
    o = dict(a)
    for k, v in b.items(): o[k] = tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def hurt(r) -> dict:
    """Struck in the chest: thrown back off his heels, the hood snapping up, the lantern flung out on its handle (0.6 s). He lands half a step back, folds over the blow
    and pulls the swinging lantern in to guard its flame."""
    air = _p(REEL, hip=(0.5, -1.5, 0), ff=(1.5, -2, 0), fb=(1, -2.5, 0))
    keys = [(0.0, {}), (0.06, air, "o"), (0.14, _p(REEL, hip=(1.5, 0, 0), tor=2), "s"), (0.26, {"hip": (3.5, 3.0, -4), "tor": -12, "head": -9, "lu": -6, "lf": 6, "fu": 34, "fl": 30, "sf": 5, "sb": 4, "ff": (2, 0, 0), "fb": (4, 0, 0)}, "s"),
            (0.4, {"hip": (2.0, 1.6, -3), "tor": -8, "head": -4, "lu": 4, "lf": 6, "fu": 24, "fl": 20, "ff": (1.2, 0, 0), "fb": (2.5, 0, 0)}, "s"), (0.6, {}, "s")]
    return wp.clip(r, keys, 0.6, False, {"spark": wp.pulse(0.02, 0.6), "dust": wp.pulse(0.2, 0.6), "eyes": [[0.0, 0.15, "l"], [0.4, 0.2, "l"], [0.5, 0.8, "o"], [0.6, 0.15, "l"]]})


def stagger(r) -> dict:
    """Break: he reels with both arms flung out, totters a step, his knees go under the robe and the lantern hits the stones first: he hangs on to it (0.95 s)."""
    tot = {"hip": (1.0, 2.0, -4), "tor": -6, "head": 6, "lu": 8, "fu": 22, "fl": 14, "sf": 8, "sb": 6, "ff": (-2.5, 0, 0), "fb": (4, 0, 0)}
    keys = [(0.0, {}), (0.08, _p(REEL, hip=(1, -1.5, 1), tor=4, head=4, ff=(0, -2, 0)), "o"), (0.24, _p(REEL, hip=(2, 0, 2), tor=4, fu=-16), "s"), (0.46, tot, "s"), (0.62, _p(tot, hip=(1, 4, 1), lu=-10, tor=-6, head=-14), "i"),
            (0.72, _p(KNEEL, hip=(0, 1.6, -2), tor=-7, head=-8), "i"), (0.82, _p(KNEEL, hip=(0, -0.8, 1), head=5), "s"), (0.95, KNEEL, "s")]
    return wp.clip(r, keys, 0.95, False, {"spark": wp.pulse(0.02, 0.95), "dust": wp.pulse(0.71, 0.95), "wisps": wp.span(0.74, 0.95, 0.95)}, next="stunned")


def stunned(r) -> dict:
    """On his knees, his weight on the lantern, the hood rolling (2.4 s loop)."""
    import math
    keys = []
    for i in range(25):
        t = i / 24; w = lambda k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
        keys.append((t * 2.4, _p(KNEEL, hip=(0.7 * w(1, 0), 0.5 * w(2, 0.1), 1.2 * w(1, 0)), tor=2.6 * w(1, 0.05), head=6.5 * w(1, 0.15), fu=4 * w(1, 0.2), sb=2 * w(1, 0.2)), "l"))
    return wp.clip(r, keys, 2.4, True, {"wisps": wp.on(2.4)})


def hurt_stunned(r) -> dict:
    jolt = _p(KNEEL, hip=(1.8, -1.2, 5), tor=14, head=17, fu=-34, fl=-12, sf=-5)
    return wp.clip(r, [(0.0, KNEEL), (0.06, jolt, "o"), (0.14, jolt, "l"), (0.42, KNEEL, "s")], 0.42, False, {"spark": wp.pulse(0.02, 0.42), "wisps": wp.on(0.42)}, next="stunned")


def recover(r) -> dict:
    """The flame leaps up inside the glass and he with it: he pulls himself up on the lantern, lifts it and the light is in his eyes again (0.95 s)."""
    up = {"hip": (0.5, -0.5, 1), "tor": 5, "head": 5, "lu": 20, "lf": 14, "lh": -8, "fu": -26, "fl": -14, "sf": -3, "sb": -5}
    keys = [(0.0, KNEEL), (0.14, _p(KNEEL, hip=(-0.5, 1.4, -2), tor=-4, head=-3), "s"), (0.42, dict(up, hip=(0.5, 0.5, 1), lu=2, head=-6), "s"), (0.58, up, "o"), (0.7, dict(up, lu=21), "l"), (0.95, {}, "s")]
    return wp.clip(r, keys, 0.95, False, {"wisps": wp.span(0.0, 0.12, 0.95), "fire": [[0.0, 1.0, "l"], [0.1, 1.0, "l"], [0.105, 0.0, "l"], [0.8, 0.0, "l"], [0.805, 1.0, "l"], [0.95, 1.0, "l"]],
                                               "flare": wp.span(0.105, 0.8, 0.95), "eyes": [[0.0, 0.1, "s"], [0.5, 0.2, "s"], [0.6, 1.0, "o"], [0.8, 0.8, "s"], [0.95, 0.15, "s"]]}, next="idle")


def defeated(r) -> dict:
    """The lantern slips from his hand, falls over and breaks. What was shut in it is free: the blue fire runs across the stones to him, black demon hands rise in it and
    pull him down while he burns to ash (3.0 s)."""
    dur, t0 = 3.0, 0.24
    clutch = {"hip": (3.5, 1.5, -2), "tor": -9, "head": -6, "lu": 6, "lf": 34, "lh": 10, "fu": 36, "fl": 40, "sf": 5, "sb": 3, "ff": (1, 0, 0), "fb": (5, 0, 0)}
    reach = {"hip": (2.0, 9.0, -4), "tor": -15, "head": 8, "lu": -14, "lf": -10, "lh": 0, "fu": 18, "fl": 8, "sf": 7, "sb": -12, "ff": (-1.5, 0, 0), "fb": (5, 0, 0)}
    back = dict(reach, hip=(3.0, 8.0, 3), tor=9, head=12, lu=20, lf=20, fu=-40, fl=-30)
    down = {"hip": (2.0, 14.5, -5), "tor": -26, "head": -24, "lu": 2, "lf": 0, "fu": 26, "fl": 10, "sf": 9, "sb": -16, "ff": (-1.5, 0, 0), "fb": (5, 0, 0)}
    keys = [(0.0, {}), (0.08, _p(REEL, hip=(1, -1.5, 1), tor=5, head=5), "o"), (0.24, _p(REEL, hip=(2, 0, 2), tor=4), "s"), (0.5, clutch, "s"), (0.74, dict(clutch, hip=(3, 9.5, -2), tor=-14, head=-14), "i"), (0.84, dict(clutch, hip=(3, 8.6, -2), tor=-12, head=-10), "s"),
            (1.08, reach, "s"), (1.3, dict(reach, head=5, lu=-10), "s"), (1.46, back, "o"), (1.62, dict(back, tor=6), "s"), (2.1, down, "i"), (3.0, _p(down, hip=(0, 1.5, 0)), "l")]
    mem = {}

    def fall(t, pose):
        if t < t0: return pose
        if "a" not in mem: mem["a"] = r.world(pose, "lantern")
        x0, y0, a0 = mem["a"]; T = 0.26; u = min(1.0, (t - t0) / T); land = wp.FLOOR - wp.LAMP_FOOT; xf, _ = r.at(15.0, 61.0)
        v = max(0.0, min(1.0, (t - t0 - T - 0.04) / 0.26)); ang = -86.0 * v ** 2.1; hop = max(0.0, min(1.0, (t - t0 - 0.56) / 0.16)); ang += 9 * 4 * hop * (1 - hop)
        x = x0 + (xf - x0) * u; foot = wp.LAMP_FOOT
        import math
        q = math.radians(-ang); y = (y0 + (land - y0) * u * u) if v <= 0 else wp.FLOOR - foot * math.cos(q) - 5.4 * wp.G * math.sin(q)
        return wp.place(r, pose, "lantern", x - (foot * math.sin(q) if v > 0 else 0.0), y, a0 * (1 - u) + ang)
    fx = {"spark": wp.pulse(0.02, dur), "fire": wp.span(0.0, 0.8, dur), "crash": wp.pulse(0.79, dur), "dust": wp.pulse(0.73, dur), "claim": wp.pulse(1.02, dur),
          "smoke": [[0.0, 0.0, "s"], [1.95, 0.0, "s"], [2.0, 1.0, "s"], [2.7, 1.0, "l"], [dur, 0.0, "l"]], "fade": [[0.0, 0.0, "s"], [1.85, 0.0, "s"], [2.45, 1.0, "l"], [dur, 1.0, "l"]]}
    return wp.clip(r, keys, dur, False, fx, fall)


def build(r) -> dict:
    return dict({"idle": idle(r), "enter": warlock_enter.enter(r), "hurt": hurt(r), "stagger": stagger(r), "stunned": stunned(r), "hurt_stunned": hurt_stunned(r), "recover": recover(r), "defeated": defeated(r)}, **warlock_attacks.build(r))
