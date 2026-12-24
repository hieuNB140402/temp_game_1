"""The Skullbeak's states (all but the idle), baked: hurt, stagger, stunned, hurt_stunned, recover, defeated. The owner's round of 2026-12-24."""
import math

import skullbeak_bake as bk
import skullbeak_pose as vp

W = {"wing_l_inner": 1, "wing_l_outer": 1, "wing_l_tips": 1, "wing_r_inner": -1, "wing_r_outer": -1, "wing_r_tips": -1}


def wing(side: str, inner: float, outer: float, tips: float = 0.0) -> dict:
    """One wing: + lifts and opens it, - drops and folds it."""
    return {"wing_%s_%s" % (side, n): (0, 0, W["wing_%s_%s" % (side, n)] * v) for n, v in (("inner", inner), ("outer", outer), ("tips", tips))}


def both(inner: float, outer: float, tips: float = 0.0) -> dict:
    return dict(wing("l", inner, outer, tips), **wing("r", inner, outer, tips))


def body(px: float, py: float, hip: float, chest: float, neck: float, head: float, jaw: float, tail: float = 0.0) -> dict:
    """Hips (moved and turned), then the turns; the jaw opens with a positive number here."""
    return {"pelvis": (px, py, hip), "torso": (0, 0, chest), "neck": (0, 0, neck), "head": (0, 0, head), "jaw": (0, 0, -jaw), "tail": (0, 0, tail)}


def _pulse(t: float, dur: float, width: float = 0.06) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, t - 0.005), 0.0, "l"], [t, 1.0, "l"], [round(t + width, 3), 0.0, "l"], [dur, 0.0, "l"]]


def _hold(on_at: float, dur: float) -> list:
    return [[0.0, 0.0, "l"], [max(0.0, on_at - 0.005), 0.0, "l"], [on_at, 1.0, "l"], [dur, 1.0, "l"]]


def _clip(rig, keys, dur, warn, fx, nxt="", loop=False, sway=None) -> dict:
    out = {"duration": dur, "loop": loop, "tracks": bk.bake(rig, keys, dur, warn, loop, sway=sway), "fx": fx}
    if nxt: out["next"] = nxt
    return out


def hurt(rig, warn):
    """Struck from the left: thrown up off the near foot with the wings flung open, it lands a step back, hunches with raised hackles and
    snaps its beak at the hero before it straightens."""
    hit = {**body(30, -12, 9, 15, 14, 27, 26, 26), **wing("l", 34, 24, 10), **wing("r", 30, 34, 16), "@l": (22, -26, 18), "@r": (8, 0, 0)}
    land = {**body(30, 22, 0, -8, -8, -12, 8, -14), **both(-8, -4, -8), "@l": (26, 0, 0), "@r": (14, 0, 0)}
    snap = {**body(14, 16, -3, -13, 2, 6, 30, -6), **wing("l", 12, 10, 4), **wing("r", 14, 12, 6), "@l": (26, 0, 0), "@r": (14, 0, 0)}
    back = {**body(6, 6, 0, -3, 0, 0, 0, 0), "@l": (13, -8, 6), "@r": (6, 0, 0)}
    d = 0.62
    return _clip(rig, [(0.0, {}, "s"), (0.07, hit, "o"), (0.21, land, "i"), (0.33, snap, "o"), (0.41, snap, "l"), (0.51, back, "s"), (d, {}, "s")], d, warn, {"spark": _pulse(0.02, d)})


# stunned: down on its haunches, the chest almost on the stones, propped on both wings like crutches, the skull hanging from a slack neck
SLUMP = {**body(26, 56, 2, -27, -16, -30, 12, 20), **wing("l", 20, 22, 6), **wing("r", -52, 10, 4), "@l": (-6, 0, 0), "@r": (20, 0, 0)}


def stagger(rig, warn):
    """Break: flung upright with the wings wide, two stumbling steps back on beating wings, a knee gives, it crashes onto its wings."""
    reel = {**body(34, -14, 12, 17, 14, 28, 30, 26), **wing("l", 42, 30, 14), **wing("r", 38, 40, 18), "@l": (26, -30, 20), "@r": (6, 0, 0)}
    step = {**body(50, 10, 4, 4, 2, 6, 18, -8), **both(-6, 6, -10), "@l": (34, 0, 0), "@r": (34, -14, 10)}
    flail = {**body(46, 4, 2, 8, 6, 12, 24, 16), **wing("l", 22, 26, 10), **wing("r", 30, 34, 12), "@l": (30, 0, 0), "@r": (44, 0, 0)}
    crash = vp.add(SLUMP, {"pelvis": (0, 10, -2), "torso": (0, 0, -5), "head": (0, 0, -12), "jaw": (0, 0, -14)})
    lift = vp.add(SLUMP, {"pelvis": (0, -8, 1), "torso": (0, 0, 5), "head": (0, 0, 12)})
    d = 1.1
    keys = [(0.0, {}, "s"), (0.09, reel, "o"), (0.2, reel, "l"), (0.34, step, "i"), (0.48, flail, "s"), (0.7, crash, "i"), (0.84, lift, "o"), (d, SLUMP, "s")]
    return _clip(rig, keys, d, warn, {"spark": _pulse(0.02, d), "stars": _hold(0.72, d), "dust": _pulse(0.68, d)}, "stunned")


def _sway(dur: float):
    s = lambda t, late=0.0, k=1: math.sin(math.tau * (k * t / dur - late))
    return lambda t: {"pelvis": (3.0 * s(t), 3.0 * s(t, 0.1, 2), 0), "torso": (0, 0, 2.6 * s(t, 0.05, 2)), "neck": (0, 0, 5.0 * s(t, 0.12)), "head": (0, 0, 9.0 * s(t, 0.22)),
                      "jaw": (0, 0, -5.0 * s(t, 0.15, 2)), "wing_r_inner": (0, 0, 2.4 * s(t, 0.1, 2)), "wing_l_inner": (0, 0, -2.0 * s(t, 0.1, 2)), "tail": (0, 0, 3.0 * s(t, 0.3))}


def stunned(rig, warn):
    """Loop: heavy breaths shake the props, the skull swings on its slack neck under the circling crows."""
    d = 2.4
    return _clip(rig, [(0.0, SLUMP, "s"), (d, SLUMP, "l")], d, warn, {"stars": [[0.0, 1.0, "l"], [d, 1.0, "l"]]}, loop=True, sway=_sway(d))


def hurt_stunned(rig, warn):
    """Struck while down: one wing slips from under it, the skull is knocked up, it drops back onto its props."""
    slip = vp.add(SLUMP, {"pelvis": (16, -12, 4), "torso": (0, 0, 15), "neck": (0, 0, 14), "head": (0, 0, 30), "jaw": (0, 0, -20), "tail": (0, 0, 12)}, wing("l", 18, 14, 8), wing("r", 16, 18, 8))
    sag = vp.add(SLUMP, {"pelvis": (6, 6, 0), "torso": (0, 0, -4), "head": (0, 0, -10)})
    d = 0.46
    return _clip(rig, [(0.0, SLUMP, "s"), (0.07, slip, "o"), (0.26, sag, "i"), (d, SLUMP, "s")], d, warn, {"spark": _pulse(0.02, d), "stars": [[0.0, 1.0, "l"], [d, 1.0, "l"]]}, "stunned")


def recover(rig, warn):
    """It gathers its wings, heaves off the stones with one beat, screams with the wings spread, shakes the skull and settles."""
    gather = vp.add(SLUMP, {"pelvis": (0, 8, 0), "torso": (0, 0, -4), "head": (0, 0, 10)}, wing("l", -4, -10, -6), wing("r", 10, 6, 0))
    beat = {**body(8, 6, 2, 2, 0, 4, 10, -14), **both(-14, -6, -16), "@l": (0, 0, 0), "@r": (10, 0, 0)}
    scream = {**body(2, -6, 2, 12, 6, 20, 34, 14), **wing("l", 40, 26, 10), **wing("r", 36, 40, 14), "@r": (4, 0, 0)}
    shake = lambda s: {**body(0, 4, 0, -2, 4 * s, 12 * s, 4, 4 * s), **both(6, 4, 2)}
    d = 1.1
    keys = [(0.0, SLUMP, "s"), (0.16, gather, "s"), (0.36, beat, "i"), (0.5, scream, "o"), (0.68, scream, "l"), (0.8, shake(-1), "s"), (0.89, shake(1), "s"), (0.97, shake(-0.4), "s"), (d, {}, "s")]
    return _clip(rig, keys, d, warn, {"stars": [[0.0, 1.0, "l"], [0.12, 0.0, "l"], [d, 0.0, "l"]], "dust": _pulse(0.36, d)}, "idle")


def defeated(rig, warn):
    """The last blow: it reels, crouches and throws itself into the air to flee, two beats up, the near wing breaks, it drops like a stone,
    bounces on its chest and lies with the wings spread; then it comes apart into black feathers that whirl up and away."""
    reel = {**body(34, -10, 12, 17, 14, 28, 30, 26), **wing("l", 40, 30, 14), **wing("r", 36, 38, 18), "@l": (26, -26, 20), "@r": (8, 0, 0)}
    duck = {**body(24, 40, -6, -14, 4, 8, 14, -10), **both(26, 30, 14), "@l": (10, 0, 0), "@r": (12, 0, 0)}
    up = {**body(34, -96, 6, 6, 0, -4, 26, -12), **both(-16, -14, -18), "@l": (18, 18, 40), "@r": (10, 22, 40), "air": (1, 0, 0)}
    top = {**body(44, -150, 4, 4, 8, 14, 32, 16), **wing("l", 38, 30, 12), **wing("r", 34, 36, 14), "@l": (14, 14, 34), "@r": (8, 20, 34), "air": (1, 0, 0)}
    snapw = {**body(50, -152, -4, -6, 12, 24, 36, 10), **wing("l", 10, -30, -24), **wing("r", 42, 44, 20), "@l": (6, 6, 20), "@r": (4, 14, 20), "air": (1, 0, 0)}
    drop = {**body(42, 0, -18, -14, 10, 22, 30, 24), **wing("l", 50, 40, 16), **wing("r", 48, 46, 20), "@l": (-6, -14, 0), "@r": (14, -10, 0), "air": (0.6, 0, 0)}
    down = {**body(30, 80, -10, -30, 18, 30, 4, 18), **wing("l", 14, 50, 10), **wing("r", -92, 40, 6), "@l": (-14, 0, 0), "@r": (36, 0, 0)}
    hop = vp.add(down, {"pelvis": (0, -18, 3), "torso": (0, 0, 7), "head": (0, 0, 14), "jaw": (0, 0, -14)}, wing("l", 6, 6, 6), wing("r", 6, 6, 6))
    last = vp.add(down, {"neck": (0, 0, 10), "head": (0, 0, 16), "jaw": (0, 0, -16)})
    d = 3.2
    keys = [(0.0, {}, "s"), (0.09, reel, "o"), (0.2, reel, "l"), (0.42, duck, "s"), (0.56, up, "o"), (0.76, top, "s"), (0.84, snapw, "o"), (0.92, snapw, "l"), (1.14, drop, "i"), (1.2, down, "l"),
            (1.3, hop, "o"), (1.42, down, "i"), (1.62, last, "s"), (1.74, last, "l"), (1.92, down, "s"), (d, down, "l")]
    fx = {"spark": _pulse(0.03, d), "gust": _pulse(0.46, d), "dust": _pulse(1.18, d), "plumes": _pulse(1.86, d),
          "eyes": [[0.0, 0.0, "l"], [0.1, 1.0, "o"], [1.2, 0.9, "l"], [1.62, 1.0, "l"], [1.95, 0.0, "s"], [d, 0.0, "l"]],
          "fade": [[0.0, 0.0, "s"], [1.95, 0.0, "s"], [2.75, 1.0, "l"], [d, 1.0, "l"]]}
    return _clip(rig, keys, d, warn, fx)


def build(rig, warn) -> dict:
    return {f.__name__: f(rig, warn) for f in (hurt, stagger, stunned, hurt_stunned, recover, defeated)}
