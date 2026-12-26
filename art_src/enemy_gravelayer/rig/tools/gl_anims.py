"""The Gravelayer's clips (gl_pose.py has the words of a spec)."""
import math

import gl_pose as gp
import gl_attacks
from gl_pose import clip, collapse, span

STAND: dict = {}


def dense(k: list, d: float, hot, fps: int = 30) -> list:
    """The keys sampled finely, so that the light of the names can change without cutting an ease."""
    out = []
    for i in range(int(round(d * fps)) + 1):
        t = min(d, i / fps); s = gp.sample([(q[0], q[1], q[2] if len(q) > 2 else "s") for q in k], t); s["hot"] = hot(t); out.append((t, s, "l"))
    return out


def idle(r) -> dict:
    """Stone that waits (6.0 s). The legs do not stir. The chest fills and sinks as slowly as earth settles, the fists hang and lag behind it; once a loop he bends his head to look
    at the one who should be lying down, and the names cut into him light up."""
    B = {"hip": (0, 1.0, 0), "tor": -0.6, "hd": (0, 0.6, 0), "head": 0.4, "al": (0.2, 0.6, 0), "ar": (-0.2, 0.7, 0)}; I = {"hip": (0, -0.1, 0), "tor": 0.9, "hd": (0, -0.5, 0), "head": -0.6, "al": (-0.8, -0.7, 2), "ar": (0.8, -0.8, -2), "pl": -2, "pr": 2}
    L = {"hip": (-0.8, 1.0, 0), "tor": -2.6, "hd": (-1.2, 1.2, 0), "head": -6.0, "al": (-0.6, 0.6, 3), "ar": (-0.8, -0.4, 4)}
    k = [(0.0, B), (1.4, I), (2.8, B), (3.7, L), (4.6, dict(L, head=-7.0)), (6.0, B)]
    return clip(r, dense(k, 6.0, lambda t: 1 if 3.5 <= t < 4.9 else 0), 6.0, True)


def pulse(t: float, d: float, w: float = 0.05) -> list: return span(d, (t, min(d, t + w)))


def _p(a: dict, **b) -> dict:
    """a with b added to it"""
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in gp.FLAGS or k in ("wl", "wr") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


REST = {"hip": (0, 1.0, 0), "tor": -0.6, "hd": (0, 0.6, 0), "head": 0.4, "al": (0.2, 0.6, 0), "ar": (-0.2, 0.7, 0)}      # as the idle begins
HIT = {"hip": (2.0, 0.6, 3), "tor": 7, "hd": (1.6, -0.6, 0), "head": 12, "al": (1.0, -5.0, -14), "ar": (5.0, -4.0, -12), "pl": 6, "pr": 8, "hot": 2}


def hurt(r) -> dict:
    """It takes a lot to move stone (0.6 s): the feet stay, the chest is knocked back, chips fly; the weight comes forward again and the fists swing after it."""
    fore = {"hip": (-0.6, 2.0, -1), "tor": -6, "hd": (-1.0, 1.4, 0), "head": -6, "al": (-1.0, 1.0, 6), "ar": (-3.0, 1.0, 8), "pl": -3, "pr": -4, "hot": 1}
    return clip(r, [(0.0, REST), (0.05, HIT, "o"), (0.13, _p(HIT, tor=1, head=2, hot=2), "l"), (0.32, fore, "s"), (0.45, _p(REST, tor=-1.5, head=-1, ar=(-0.8, 0.2, 2)), "s"), (0.6, REST, "s")], 0.6, False, {"chips": pulse(0.02, 0.6)})


# Fallen forward on one fist, the names gone dark, the head hanging between the shoulders.
SLUMP = {"hip": (1.0, 8.5, -3), "tor": -13, "hd": (-2.0, 4.0, 0), "head": -15, "wl": 1, "al": (-7.0, 14.0, 8), "wr": 1, "ar": (-6.0, 10.0, 14), "lf": (-4.0, 0, 0), "rf": (5.0, 0, 0), "pl": 4, "pr": -8, "hot": 3}


def stagger(r) -> dict:
    """Break (1.0 s): the names flare and go out, and with them what held the stones up. He sways back, and falls forward on his fist."""
    d = 1.0; away = _p(HIT, hip=(1.5, 0.4, 2), tor=3, head=4, al=(-1, -6, -8), ar=(1, -5, -6)); slip = {"hip": (2.0, 2.6, 0), "tor": -2, "hd": (-0.5, 1.5, 0), "head": -4, "wl": 0.3, "al": (-3.0, -1.0, 0), "wr": 0.3, "ar": (-1.0, 1.0, 0), "lf": (-4.0, 0, 0), "rf": (5.0, 0, 0), "hot": 3}
    return clip(r, [(0.0, REST), (0.06, away, "o"), (0.2, _p(away, tor=1, hot=0), "l"), (0.26, _p(away, tor=1, hot=2), "l"), (0.32, _p(away, hot=3), "l"), (0.46, slip, "s"), (0.6, _p(SLUMP, hip=(0, 1.4, 0), tor=-3, head=-7, hot=3), "i"), (0.74, _p(SLUMP, hip=(0, -0.7, 0), tor=1.5, head=4, hot=3), "o"), (d, SLUMP, "s")],
                d, False, {"chips": pulse(0.02, d), "slam": pulse(0.59, d)}, next="stunned")


def stunned(r) -> dict:
    """A heap that has not fallen yet (2.4 s loop): it sinks and lifts on the planted fist, grit runs out of the joints, and one after another the names try to light."""
    w = lambda t, k, lag: math.sin(2 * math.pi * (k * t - lag)) - math.sin(-2 * math.pi * lag)
    keys = [(i / 48 * 2.4, _p(SLUMP, hip=(0.3 * w(i / 48, 1, 0), 0.7 * w(i / 48, 1, 0.1), 0), tor=1.6 * w(i / 48, 1, 0.05), head=4.5 * w(i / 48, 1, 0.2), ar=(1.2 * w(i / 48, 1, 0.25), 0.7 * w(i / 48, 1, 0.1), 3 * w(i / 48, 1, 0.25)), hot=0 if i in (22, 23, 26) else 3), "l") for i in range(49)]
    return clip(r, keys, 2.4, True, {"grit": span(2.4, (0, 2.4))})


def hurt_stunned(r) -> dict:
    d = 0.42; jolt = _p(SLUMP, hip=(1.6, -0.6, 3), tor=8, head=16, ar=(3, -3, -10), pr=8, hot=0)
    return clip(r, [(0.0, SLUMP), (0.05, jolt, "o"), (0.12, _p(jolt, head=3, hot=3), "l"), (0.27, _p(SLUMP, tor=-3, head=-5, hip=(0, 0.8, 0), hot=3), "s"), (d, SLUMP, "s")], d, False, {"chips": pulse(0.02, d)})


def recover(r) -> dict:
    """The names come back (1.1 s), he pushes the floor away and stands up to his full height, and lets the weight settle."""
    d = 1.1; tall = {"hip": (0, -1.0, 1), "tor": 5, "hd": (0.5, -1.4, 0), "head": 6, "al": (-4.0, -7.0, 14), "ar": (4.0, -7.0, -14), "lf": (-3.0, 0, 0), "rf": (4.0, 0, 0), "pl": -7, "pr": 7, "hot": 2}
    return clip(r, [(0.0, SLUMP), (0.14, _p(SLUMP, hot=0), "s"), (0.2, _p(SLUMP, hip=(0, 0.8, 0), tor=-1, hot=3), "s"), (0.28, _p(SLUMP, hip=(0, 1.2, 0), tor=-2, head=4, hot=1), "s"), (0.6, tall, "s"), (0.76, _p(tall, tor=1, head=1, hot=1), "l"),
                    (0.94, _p(REST, hip=(0, 1.2, 0), tor=-2.5, head=-3, al=(0, 1, 0), ar=(0, 1, 0), lf=(-1, 0, 0), rf=(1.5, 0, 0)), "s"), (d, REST, "s")], d, False, {"grit": span(d, (0, 0.5))}, next="idle")


def defeated(r) -> dict:
    """He is let go (1.8 s). He holds his fists out and looks at the names; they rise off him one after another and nobody is left written there. Then the stones lie down on each other
    as he always laid the dead, the head last: a cairn with a face."""
    d = 1.8; T = 0.72; look = {"hip": (0.5, 3.4, -1), "tor": -6, "hd": (-1.2, 2.6, 0), "head": -10, "wl": 0, "al": (-4.5, -22.0, 60), "el": -1, "ar": (-21.0, -13.0, 22), "lf": (-2.0, 0, 0), "rf": (2.0, 0, 0), "pl": 5, "pr": -6}
    end = _p(look, hip=(0, 2.2, 0), tor=-3, head=-6, al=(-2, 5, 6), ar=(2, 5, -6), hot=3)
    keys = [(0.0, REST), (0.06, _p(HIT, tor=3, head=4, el=-1), "o"), (0.14, _p(HIT, tor=3, head=5, hot=2, el=-1), "l"), (0.38, _p(look, hot=1), "s"), (0.44, _p(look, head=-2, hot=2), "s"),
            (0.54, _p(look, head=-2, hot=0), "s"), (0.62, _p(look, hip=(0, 0.6, 0), head=-3, hot=3), "s"), (T, end, "q"), (d, end, "l")]
    return clip(r, keys, d, False, {"chips": pulse(0.02, d), "names": pulse(0.34, d), "heap": pulse(T + 0.16, d), "fade": [[0.0, 0.0, "l"], [1.25, 0.0, "l"], [1.74, 1.0, "s"], [d, 1.0, "l"]]}, collapse(r, DROPS(T)))


def DROPS(T: float) -> dict:   # part: let go at, vx, vy, spin, how it comes to lie, how high the heap is there (px)
    return {"fist_far": (T, -60, -40, -60, -20, 0), "fore_far": (T + 0.02, -30, -60, -80, -70, 0), "upper_far": (T + 0.05, -40, 0, -60, -60, 3), "pad_far": (T + 0.07, -30, 0, -40, -28, 5),
            "fist_near": (T, 60, -40, 60, 24, 0), "fore_near": (T + 0.02, 30, -60, 80, 72, 0), "upper_near": (T + 0.05, 30, 0, 60, 60, 3), "pad_near": (T + 0.07, 30, 0, 40, 26, 5),
            "thigh_far": (T + 0.0, -30, 0, -60, -70, 1), "shin_far": (T, -50, 0, -60, -84, 0), "thigh_near": (T + 0.0, 30, 0, 60, 64, 1), "shin_near": (T, 50, 0, 60, 84, 0), "foot_far": (T, -30, 0, 0, 0, 0), "foot_near": (T, 30, 0, 0, 0, 0),
            "hips": (T + 0.03, 0, 0, 0, 0, 1), "torso": (T + 0.06, 0, 0, -10, -7, 3), "head": (T + 0.13, 10, -120, 10, -5, 14)}


def gather(r, heap: dict, when: dict, secs: float = 0.17):
    """A `post` for bake(): the cairn comes together. Each stone lies where the heap has it, then leaps to its place in the pose: when = {part: (starts at, how high it hops, art px)}."""
    def post(t: float, pose: dict) -> dict:
        for n in r.names:
            if n not in when: continue
            t0, hop = when[n]; u = (t - t0) / secs
            if u >= 1: continue
            pose.setdefault(n, (0.0, 0.0, 0.0)); x, y, a = heap[n]
            if u > 0:
                e = u * u * (2.2 - 1.2 * u); X, Y, A = r.world(pose, n); x, y, a = x + (X - x) * e, y + (Y - y) * e - hop * gp.G * 4 * u * (1 - u), a + gp.wrap(A - a) * e
            elif t > 0.03: x += 1.0 * gp.G * (1 if int(t * 30 + len(n)) % 2 else 0) * (t0 < 0.4)          # it trembles before it goes
            pose[n] = gp.local(r, pose, n, x, y, a)
        return pose
    return post


def enter(r) -> dict:
    """A cairn lies there, as he will lie at the end, with a headstone behind it. The names light up, stone after stone leaps to its place from the feet upwards, he shoves himself off the
    floor with both fists, and the head comes last and drops between the shoulders (1.3 s)."""
    d = 1.3; low = {"hip": (0.0, 15.0, 0), "tor": -16, "hd": (-1, 2, 0), "head": 6, "wl": 1, "al": (1.0, 21.0, 0), "wr": 1, "ar": (0.0, 20.0, 0), "lf": (-3, 0, 0), "rf": (3, 0, 0), "hot": 1}
    shove = _p(low, hip=(0, -8.0, 0), tor=8, al=(0, -1.0, 0), ar=(0, -1.0, 0)); rise = {"hip": (1.0, 0.5, 0), "tor": 6, "hd": (0, -1.0, 0), "head": -8, "wl": 0, "al": (-5.0, -8.0, 20), "wr": 0, "ar": (6.0, -9.0, -22), "lf": (-3, 0, 0), "rf": (3, 0, 0), "pl": 5, "pr": -5, "hot": 2}
    sink = {"hip": (0.0, 4.5, 0), "tor": -7, "hd": (-1.0, 1.6, 0), "head": -5, "wl": 0, "al": (-1.0, 3.0, 4), "wr": 0, "ar": (1.0, 3.0, -4), "lf": (-3, 0, 0), "rf": (3, 0, 0), "hot": 2}
    T = 0.02; fall = gp.bake(r, [(0.0, dict(sink, hot=3)), (1.2, dict(sink, hot=3))], 1.2, False, collapse(r, DROPS(T)))[-1][1]; heap = {n: r.world(fall, n) for n in r.names}
    when = {"foot_far": (0.12, 2), "foot_near": (0.12, 2), "shin_far": (0.15, 3), "shin_near": (0.16, 3), "thigh_far": (0.19, 3), "thigh_near": (0.2, 3), "hips": (0.23, 2), "torso": (0.28, 4), "upper_far": (0.33, 5), "upper_near": (0.34, 5), "pad_far": (0.38, 7), "pad_near": (0.4, 7),
            "fore_far": (0.37, 4), "fore_near": (0.38, 4), "fist_far": (0.41, 4), "fist_near": (0.42, 4), "head": (0.56, 24)}
    keys = [(0.0, dict(low, hot=3)), (0.07, dict(low, hot=0), "l"), (0.2, low, "s"), (0.5, low, "s"), (0.6, shove, "s"), (0.76, rise, "o"), (0.86, _p(rise, hip=(0, 1.0, 0), head=2), "s"), (0.98, sink, "q"), (1.06, _p(sink, hot=1), "s"), (d, dict(STAND, hot=0), "s")]
    return clip(r, keys, d, False, {}, gather(r, heap, when), blend=0.0)


def build(r) -> dict: return {"idle": idle(r), "hurt": hurt(r), "stagger": stagger(r), "stunned": stunned(r), "hurt_stunned": hurt_stunned(r), "recover": recover(r), "defeated": defeated(r), "enter": enter(r), **gl_attacks.build(r, REST)}
