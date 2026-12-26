"""The Welltaster's attacks. Times in the tables are seconds from the blow. He never walks: one beat of the wings throws him forward (`WAY`, written into enemies.json by fx/wire.py), and he offers
the water in his hand to everyone: first as one scoops it out of a well, then pressed on them."""
import wt_pose as wp
from wt_pose import clip, span

PX = 4.96                       # screen pt an effect px (the hero's pixel); his own cells are 3.31


def _p(a: dict, **b) -> dict:
    """a with b added to it (flags and places of the world are set)"""
    o = dict(a)
    for k, v in b.items(): o[k] = v if k in wp.FLAGS or k in ("wl", "wr", "fl", "fr") else tuple(p + q for p, q in zip(a.get(k, (0, 0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0.0) + v
    return o


def blow(r, keys: list, hit: float, fx: dict = None, post=None, **extra) -> dict:
    ks = [(round(k[0] + hit, 4), k[1], k[2] if len(k) > 2 else "s") for k in keys]; return clip(r, ks, ks[-1][0], False, fx or {}, post, hit=hit, **extra)


BEAT = 0.41                     # s from one stroke of the wings to the next, the same through a whole move


def wings(keys: list, strokes: list, S: dict, fps: int = 60) -> list:
    """The wings beat in time, and every stroke does something. strokes = [(t, force), ...]: at t the arms pass the middle of the way down, quick; they are raised slowly before the next. The body
    answers: carried up by the stroke, sinking while the wings go up. The middle and the outer piece of each fan come after the arm, so the skin bends back on the stroke and whips through at its
    end. The arms are held against the lean of the body, or a wing would reach the floor. The keys come back sampled finely."""
    w0 = S["vl"][0]; B = [(keys[0][0], {"tor": w0}, "s")]
    for t, f in strokes: B += [(t - 0.105, {"tor": -33.0 * f}, "s"), (t + 0.075, {"tor": 27.0 * f}, "s")]
    B = [k for k in B if k[0] < keys[-1][0] - 0.1] + [(keys[-1][0], {"tor": w0}, "s")]; T0, T1 = keys[0][0], keys[-1][0]; arm = lambda t: wp.sample(B, min(max(t, T0), T1))["tor"]; fan = lambda v: max(-24.0, min(8.5, v)); out = []
    for i in range(int(round((T1 - T0) * fps)) + 1):
        t = min(T1, T0 + i / fps); s = wp.sample(keys, t); end = max(0.0, min(1.0, (T1 - t) / 0.15, (t - T0) / 0.1)); a = arm(t); lean = s["hip"][2] + s["tor"]; m, o = 0.62 * (a - arm(t - 0.05)) - 3.0, 0.8 * (a - arm(t - 0.09)) - 4.0; m, o = (fan(v) * end + S["vl"][j] * (1 - end) for j, v in ((1, m), (2, o)))
        s["vl"] = (a + 0.95 * min(0.0, lean), m, o); s["vr"] = (a - 0.45 * min(0.0, lean), m, o); s["hip"] = (s["hip"][0], s["hip"][1] - 0.075 * a * end, s["hip"][2]); out.append((t, s, "l"))
    return out


# ---- 1. A Sip: he looks at the water. The wings go up, and one stroke throws him straight across to the hero, the hand dipping to the stones as he comes; the next stroke
# throws him up and the hand scoops through the hero (1). He hangs a beat, the water brought back to his chest, wings up; the stroke after that drives the open palm at the hero's breast (2) ----
REACH_1 = 222
GO_1 = -0.47                    # the stroke that sends him
WAY_1 = [[-0.52, 0.0], [-0.45, 0.16], [-0.24, 0.88], [-0.13, 1.0]]
JOIN_1, LEAD_1 = 0.2, 2 * BEAT - 0.2      # the second clip takes over so long after the first blow, and its own blow falls LEAD_1 later
START_1 = 1.4


def sip(r, S: dict) -> dict:
    look = {"hip": (2.0, 1.0, 3), "tor": 2, "hd": (-0.8, 1.0, 0), "head": -9, "al": (5.0, -4.0, 6), "ar": (2.0, -2.0, -6), "ta": 1, "tb": 2, "tc": 3, "hot": 1}
    back = {"hip": (5.0, 1.5, 5), "tor": 5, "hd": (-1.0, 0.5, 0), "head": -8, "al": (12.0, 5.0, -14), "ar": (-1.0, -4.0, -8), "lf": (1.0, 1.0, 6), "rf": (2.0, 0.0, 5), "ta": -1, "tb": -1, "tc": 3, "hot": 1}
    fly = {"hip": (-5.0, 1.0, -22), "tor": -12, "hd": (0.2, -1.5, 0), "head": 24, "al": (12.0, 9.0, -34), "ar": (6.0, -3.0, -18), "lf": (12.0, -5.0, 32), "rf": (14.0, -7.0, 36), "tt": 14, "ta": 1, "tb": 0, "tc": -1, "hot": 1}
    dip = {"hip": (-5.0, 13.0, -20), "tor": -18, "hd": (0.5, -1.0, 0), "head": 24, "al": (4.0, 13.0, -38), "ar": (10.0, -4.0, -32), "lf": (10.0, -4.0, 26), "rf": (13.0, -6.0, 32), "tt": 10, "ta": 2, "tb": 2, "tc": 2, "hot": 1}
    hit = {"hip": (-11.0, 3.0, -8), "tor": -10, "hd": (0, 0, 0), "head": 12, "al": (-15.0, 0.0, 30), "ar": (12.0, -4.0, -30), "lf": (3.0, 1.0, 8), "rf": (8.0, -2.0, 16), "tt": 4, "ta": 1, "tb": 3, "tc": 6, "hot": 1}
    high = {"hip": (-9.0, -5.0, 5), "tor": 12, "hd": (0.5, -1.5, 0), "head": 4, "al": (-6.0, -32.0, 80), "ar": (8.0, -2.0, -18), "lf": (-3.0, 0.0, -10), "rf": (1.0, -1.0, -4), "tt": -8, "ta": -2, "tb": -4, "tc": -5, "hot": 1}
    held = _p(high, hip=(1.0, 0.6, 1), tor=2, head=-3, al=(1.0, 1.0, 6), hot=1); home = [(k * BEAT, f) for k, f in ((1, 0.85), (2, 0.6))]
    one = blow(r, wings([(-START_1, S), (-1.1, look, "s"), (-0.96, _p(look, head=-2, hot=1), "s"), (-0.66, back, "s"), (-0.54, _p(back, hip=(1.0, 1.5, 2), tor=2, hot=1), "s"), (-0.4, fly, "o"), (-0.13, dip, "s"), (-0.08, dip, "l"),
                         (0.0, hit, "q"), (0.09, high, "o"), (JOIN_1, held, "s"), (0.6, _p(S, hip=(0, 0.6, 0)), "s"), (0.95, S, "s")], [(GO_1, 1.2), (0.02, 1.05)] + home, S), START_1, {"flame": span(START_1 + 0.95, (0, START_1 + 0.95))})
    cup = {"hip": (-4.0, 1.0, 6), "tor": 8, "hd": (-1.5, 2.0, 0), "head": -16, "al": (13.0, -10.0, 30), "ar": (-14.0, -8.0, 20), "lf": (3.0, 0.0, 6), "rf": (4.0, 0.0, 6), "tt": 2, "ta": 1, "tb": 2, "tc": 3, "hot": 1}; tight = _p(cup, hip=(2.5, 1.4, 4), tor=5, head=2, al=(4.0, 1.0, 10), hot=1)
    push = {"hip": (-15.0, 2.0, -14), "tor": -20, "hd": (0.0, -1.0, 0), "head": 22, "al": (-19.0, -15.0, 96), "ar": (13.0, -6.0, -40), "lf": (8.0, -2.0, 18), "rf": (14.0, -4.0, 26), "tt": 8, "ta": 3, "tb": 3, "tc": 2, "hot": 1}; L = LEAD_1; end = 2.4 * BEAT
    two = blow(r, wings([(-L, held), (-0.36, cup, "s"), (-0.2, tight, "s"), (-0.1, _p(tight, hip=(0.6, 0.2, 1), hot=1), "l"), (0.0, push, "i"), (0.05, _p(push, hip=(-1.5, 0.2, -1), tor=-3, al=(-1.5, 0.0, 0), hot=1), "o"), (0.22, _p(push, hip=(-1.0, 0.0, 0), tor=-2, hot=1), "l"),
                         (0.46, _p(S, hip=(3.0, -1.0, 6), tor=5, head=2, al=(2.0, -4.0, 6)), "s"), (0.72, _p(S, hip=(0.5, 0.8, 0)), "s"), (end, S, "s")], [(-2 * BEAT + 0.02, 1.05), (-BEAT, 0.8), (0.0, 1.15), (BEAT, 1.0), (2 * BEAT, 0.7)], S), L, {"flame": span(L + end, (0, L), (L + 0.36, L + end))})
    return {"atk_sip_1": one, "atk_sip_2": two}


# ---- 2. The Well Rope: he stays where he hangs. The tail is drawn up behind him like a rope on its drum, the wings go up, and it runs out along the floor, on and on, round behind the hero's
# legs; the next stroke hauls it in (1). It swings up over his shoulder as he rises, and the stroke after that brings it down on the hero from above (2). From OUT_2 on the tail is a drawn film
# (fx/rope.py: his own tail, longer), the rig's own is put away ----
START_2, OUT_2 = 1.5, -1.3
JOIN_2, LEAD_2 = 0.2, 2 * BEAT - 0.2
BACK_2 = 0.72                   # s after the second blow: the tail is his own again


def rope(r, S: dict) -> dict:
    draw = {"hip": (3.0, 2.0, 9), "tor": 6, "hd": (-1.0, 0.8, 0), "head": -12, "al": (4.0, -5.0, 10), "ar": (1.0, -5.0, -14), "lf": (-2.0, 0.0, -8), "rf": (-1.0, 0.0, -6), "tt": -20, "ta": -4, "tb": -4, "tc": -4, "hot": 1}
    pay = {"hip": (-4.0, 0.0, -11), "tor": -8, "hd": (-0.5, 0.0, 0), "head": 10, "al": (-3.0, -4.0, 20), "ar": (5.0, -6.0, -26), "lf": (5.0, -1.0, 14), "rf": (6.0, -2.0, 18), "tt": 0, "hot": 1}
    haul = {"hip": (8.0, -2.0, 13), "tor": 12, "hd": (0.5, 0.0, 0), "head": -10, "al": (8.0, 2.0, -16), "ar": (6.0, -8.0, -30), "lf": (-5.0, 1.0, -16), "rf": (-3.0, 0.0, -12), "hot": 1}
    rear = {"hip": (5.0, -7.0, 8), "tor": 8, "hd": (0.0, -0.5, 0), "head": -6, "al": (4.0, -8.0, 16), "ar": (4.0, -9.0, -24), "lf": (-3.0, 1.0, -10), "rf": (-1.0, 0.0, -8), "hot": 1}
    lash = {"hip": (-9.0, 3.0, -20), "tor": -17, "hd": (-0.5, 1.0, 0), "head": 14, "al": (-4.0, -2.0, 18), "ar": (9.0, -5.0, -34), "lf": (9.0, -3.0, 24), "rf": (12.0, -5.0, 30), "hot": 1}
    one = blow(r, wings([(-START_2, S), (-1.24, _p(draw, hip=(-1, 0, -3)), "s"), (-0.96, draw, "s"), (-0.86, _p(draw, hip=(0.6, 0.6, 1), hot=1), "l"), (-0.64, pay, "o"), (-0.2, _p(pay, hip=(-1.0, 1.4, -2), tor=-2, hot=1), "s"), (-0.08, _p(pay, hip=(-1.0, 1.8, -2), tor=-3, hot=1), "l"), (0.05, haul, "o"),
                         (JOIN_2, _p(haul, hip=(-1.0, -1.5, -1), tor=-1, hot=1), "s"), (0.62, _p(S, hip=(0, 0.6, 0)), "s"), (0.95, S, "s")], [(-0.74, 1.0), (0.0, 1.1), (BEAT, 0.8), (2 * BEAT, 0.6)], S), START_2, {"flame": span(START_2 + 0.95, (0, START_2 + 0.95))}, wp.gone("tail_00", START_2 + OUT_2, START_2 + 0.95))
    L, end = LEAD_2, 2.4 * BEAT; join = _p(haul, hip=(-1.0, -1.5, -1), tor=-1, hot=1)
    two = blow(r, wings([(-L, join), (-0.3, rear, "s"), (-0.12, _p(rear, hip=(1.0, -1.0, 2), tor=2, hot=1), "s"), (-0.02, lash, "q"), (0.06, _p(lash, hip=(-1.0, 1.0, -2), tor=-3, hot=1), "o"), (0.24, _p(lash, hip=(0.5, 0.0, 1), hot=1), "l"), (0.56, _p(S, hip=(1.0, 0.0, 3), tor=2), "s"), (end, S, "s")],
                         [(-2 * BEAT, 1.1), (-BEAT, 0.8), (-0.02, 1.15), (BEAT, 0.8), (2 * BEAT, 0.6)], S), L, {"flame": span(L + end, (0, L + end))}, wp.gone("tail_00", 0.0, L + BACK_2))
    return {"atk_rope_1": one, "atk_rope_2": two}


# ---- 3. The Bottom of the Well: one great stroke takes him up. From there two strokes, each throws a sheet of burning wind (1, 2). Then he turns his hand over and lets the water run out of it;
# the stones of a well come up round the hero's feet, the light climbs in it, and with the last stroke he hauls: the water comes up (3) ----
START_3, UP_3 = 1.55, -34.0
FLY_3 = 0.27                    # s the wind is on its way
JOIN_3, LEAD_3 = 0.2, 0.44      # clip 1 > 2
LEAD_4 = 1.12                   # clip 2 > 3
OPEN_3 = -0.92                  # s before the last blow the well opens


def well(r, S: dict) -> dict:
    crouch = {"hip": (2.0, 5.0, 4), "tor": 4, "hd": (-0.5, 1.5, 0), "head": -8, "al": (5.0, 2.0, -6), "ar": (-1.0, 1.0, 4), "lf": (2.0, -2.0, 10), "rf": (3.0, -3.0, 12), "ta": 1, "tb": 3, "tc": 4, "hot": 1}
    aloft = {"hip": (0.0, UP_3, 2), "tor": 3, "hd": (-0.8, 1.0, 0), "head": -12, "al": (4.0, -5.0, 10), "ar": (3.0, -5.0, -16), "lf": (1.0, 2.0, 4), "rf": (2.0, 2.0, 8), "tt": 8, "ta": -3, "tb": -2, "tc": 2, "hot": 1}
    rear = _p(aloft, hip=(6.0, -3.0, 10), tor=7, head=-6, al=(3.0, -6.0, 6), ar=(3.0, -4.0, -10), ta=2, tb=2, hot=1); throw = _p(aloft, hip=(-7.0, 4.0, -16), tor=-13, head=12, al=(1.0, 8.0, -26), ar=(6.0, 2.0, -14), lf=(7.0, -2.0, 18), rf=(8.0, -3.0, 20), tt=-4, ta=2, tb=3, hot=1)
    one = blow(r, wings([(-START_3, S), (-1.22, crouch, "s"), (-1.12, _p(crouch, hip=(0, 1.0, 0), hot=1), "s"), (-0.8, _p(aloft, hip=(0, -3.0, 0), hot=1), "o"), (-0.62, aloft, "s"), (-FLY_3 - 0.12, rear, "s"), (-FLY_3 + 0.04, throw, "o"), (0.0, _p(throw, hip=(1.0, 0.0, 4), tor=3, hot=1), "s"), (JOIN_3, _p(aloft, hip=(2.0, -1.0, 3), tor=2), "s"), (0.7, _p(S, hip=(0, -8.0, 0)), "s"), (1.05, S, "s")],
                        [(-1.0, 1.25), (-0.62, 0.7), (-FLY_3, 1.2), (LEAD_3 + JOIN_3 - FLY_3, 1.0), (0.85, 0.7)], S), START_3, {"flame": span(START_3 + 1.05, (0, START_3 + 1.05))})
    j2 = _p(aloft, hip=(2.0, -1.0, 3), tor=2); two = blow(r, wings([(-LEAD_3, j2), (-FLY_3 - 0.09, rear, "s"), (-FLY_3 + 0.04, throw, "o"), (0.0, _p(throw, hip=(1.0, 0.0, 4), tor=3, hot=1), "s"), (JOIN_3, _p(aloft, hip=(0, 1.0, 0)), "s"), (0.7, _p(S, hip=(0, -8.0, 0)), "s"), (1.05, S, "s")],
                        [(-LEAD_3 - JOIN_3 - FLY_3, 1.2), (-FLY_3, 1.2), (0.2, 0.75), (0.62, 0.7)], S), LEAD_3, {"flame": span(LEAD_3 + 1.05, (0, LEAD_3 + 1.05))})
    pour = _p(aloft, hip=(-3.0, 1.0, -8), tor=-8, head=-8, al=(-9.0, 4.0, -64), ar=(2.0, -2.0, -6), hot=1); grip = _p(pour, hip=(-1.0, 3.0, -4), tor=-4, al=(0.0, 7.0, 20), hot=2); haul = _p(aloft, hip=(4.0, -9.0, 10), tor=12, head=6, al=(-3.0, -26.0, 66), ar=(6.0, -9.0, -34), lf=(-2, 2, -8), rf=(-1, 2, -6), hot=1); L = LEAD_4; end = 1.0
    three = blow(r, wings([(-L, _p(aloft, hip=(0, 1.0, 0))), (-0.86, pour, "s"), (-0.5, _p(pour, hip=(0, 1.0, 0), tor=-1, hot=1), "s"), (-0.3, grip, "s"), (-0.1, _p(grip, hip=(-0.5, 1.5, -1), hot=2), "s"), (0.03, haul, "o"), (0.3, _p(haul, hip=(0, -1.0, 0), hot=1), "s"), (0.7, _p(S, hip=(0, -7.0, 0)), "s"), (end, S, "s")],
                          [(-L, 0.75), (-L + BEAT + 0.04, 0.7), (-0.31, 0.7), (0.0, 1.25), (BEAT, 0.8), (2 * BEAT, 0.6)], S), L, {"flame": span(L + end, (0, 0.25), (L, L + end))})
    return {"atk_well_1": one, "atk_well_2": two, "atk_well_3": three}


def build(r, S: dict) -> dict: return {**sip(r, S), **rope(r, S), **well(r, S)}
