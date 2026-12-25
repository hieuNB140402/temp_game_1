"""The counter from the air (the owner's call, 2026-12-25): the last dodge took him off the ground, so he answers from above. Clip "counter_air", started by the
press of the dodge; AirCounter carries the body (up to 0.20 s, down 0.475-0.54). He goes up behind the shield with the knees drawn in, looks down over its rim while
the sword climbs behind his shoulder, and falls with all his weight: from JOIN on the arms are those of the counter (aldric_counter.py, LEAD later), the blow at 0.56 s."""
import aldric_basic as B
import aldric_counter as K
import aldric_rend as R
import aldric_slam as S
import aldric_v3 as V

LEAD, JOIN, HIT = 0.30, 0.42, K.IMPACT + 0.30
DUR, SWAP = K.DUR + LEAD, (0.03, K.SWAP[1] + LEAD)
at = lambda n: B._ease(K.CH[n], JOIN - LEAD)
CH = {
    "hx": [(0, -1), (0.08, 0), (0.24, 0.5), (JOIN, at("hx"))],
    "hy": [(0, 4), (0.05, 1), (0.12, -1), (0.28, 0.5), (JOIN, at("hy"))],
    "torso": [(0, 9), (0.06, 3), (0.14, -3), (0.28, 17), (0.35, 15), (JOIN, at("torso"))],
    "head": [(0, -6), (0.06, -8), (0.14, 0), (0.28, -6), (0.35, -6), (JOIN, at("head"))],
    "turn": [(0, -0.4), (0.12, -1.1), (0.30, -1.3), (JOIN, at("turn"))],
    "sx": [(0, 46), (0.08, 50), (0.18, 53), (0.32, 56), (JOIN, at("sx"))],
    "sy": [(0, 34), (0.08, 29), (0.18, 27), (0.32, 29), (JOIN, at("sy"))],
    "srot": [(0, 0), (0.08, -4), (0.18, 4), (0.32, 16), (JOIN, at("srot"))],
    "wide": [(0, 1), (JOIN, at("wide"))],
    "handx": [(0, 17.5), (0.10, 15), (0.24, 12), (0.34, 10), (JOIN, at("handx"))],
    "handy": [(0, 39), (0.10, 41), (0.24, 38), (0.34, 25), (JOIN, at("handy"))],
    "ang": [(0, 26), (0.10, 58), (0.24, 96), (0.34, 190), (JOIN, 360 + at("ang"))],
    "tabard": [(0, 0), (0.06, 22), (0.18, 14), (0.28, -6), (0.36, 2), (JOIN, at("tabard"))],
}
FEET = {"l": ([(0, 38.5), (0.08, 39), (0.24, 44), (0.47, 45), (HIT, None)], [(0, 0), (0.06, 1), (0.20, 15), (0.46, 17), (HIT, None)], [(0, 0), (0.06, 24), (0.20, 14), (0.46, 10), (HIT, None)]),
        "r": ([(0, 20.5), (0.08, 19), (0.24, 14), (0.47, 11), (HIT, None)], [(0, 0), (0.06, 1), (0.20, 6), (0.46, 9), (HIT, None)], [(0, 0), (0.06, 30), (0.20, 34), (0.46, 28), (HIT, None)])}


def _feet(t):
    out = {}
    for s, rows in FEET.items():
        end = K.foot(s, K.IMPACT)
        out[s] = tuple(B._ease([(a, end[i] if v is None else v) for a, v in keys], t) for i, keys in enumerate(rows))
    return out


def pose(t):
    if t >= HIT: return K.pose(t - LEAD)
    if t >= JOIN:                                                   # falling: the counter's own arms and body over legs that are still in the air
        out, ln = K.pose(t - LEAD); V.legs(out, _feet(t)); return out, ln
    c = {k: B._ease(v, t) for k, v in CH.items()}; k = c["turn"]; c["sh_r"] = ((5.0 if k > 0 else 1.6) * k, 0.6 * abs(k))
    out = V.body(c, _feet(t), (c["handx"] + c["hx"], c["handy"] + c["hy"]), c["ang"], None); S.shield(c, out)
    return out, 1.0


def build():
    a, z = SWAP; wide = CH["wide"] + [(q + LEAD, v) for q, v in K.CH["wide"] if q + LEAD > JOIN]
    return R.baked(pose, DUR, S.faces(wide, SWAP, DUR), {p: [[a, z, v]] for p, v in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}, blend=0.0)
