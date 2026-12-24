"""Clips from specs: a spec names a few things (hips, spine, arms, wings, feet), solve() makes the pose of them, clip() bakes it 30 times a second, so the feet
stay where they are planted however the hips move. Everything defaults to the rest pose, which is the owner's picture.
  pel (dx, dy, rot) hips in rig px; bel, tor, head, jaw degrees (+ = clockwise: away from the hero)
  al, ar (upper arm, forearm, hand) degrees, + lifts either arm outward and up; wing, wm, wt degrees, + opens and lifts both wings (wl / wr one alone)
  tail (a, b, c, flame) degrees; lf, rf (dx, dy, rot) the feet; ty the whole body's lift (flight); core the size of the ring;
  shl, shr a shoulder thrown forward (rig px, negative = towards the hero): the twist of the chest"""
import syzareth_pose as vp

FIELDS = {"pel": 3, "al": 3, "ar": 3, "tail": 4, "lf": 3, "rf": 3}
SCALARS = ("bel", "tor", "head", "jaw", "wing", "wm", "wt", "wl", "wr", "ty", "tdy", "core", "shl", "shr")


def norm(s: dict) -> dict:
    o = {k: tuple(s.get(k, (0.0,) * n)) for k, n in FIELDS.items()}
    o.update({k: float(s.get(k, 0.0)) for k in SCALARS})
    o["core"] = float(s.get("core", 1.0))
    return o


def solve(rig: vp.Rig, spec: dict, warn: list = None) -> dict:
    s = norm(spec)
    p = {"pelvis": (s["pel"][0], s["pel"][1] - s["ty"], s["pel"][2]), "belly": (0.0, 0.0, s["bel"]), "torso": (0.0, s["tdy"], s["tor"]), "head": (0.0, 0.0, s["head"]), "jaw": (0.0, 0.0, s["jaw"])}
    for side, k in (("l", 1.0), ("r", -1.0)):
        a = s["a" + side]
        p["arm_" + side], p["forearm_" + side], p["hand_" + side] = [(0.0, 0.0, k * v) for v in a]
        w = s["wing"] + s["w" + side]
        p["wing_%s_arm" % side] = (0.0, 0.0, k * w)
        p["wing_%s_mid" % side] = (0.0, 0.0, k * s["wm"])
        p["wing_%s_tip" % side] = (0.0, 0.0, k * s["wt"])
    for side in ("l", "r"):   # a shoulder thrown forward
        if s["sh" + side]: p["arm_" + side] = (s["sh" + side], abs(s["sh" + side]) * 0.12, p["arm_" + side][2])
    if abs(s["core"] - 1.0) > 1e-4: p["core"] = (0.0, 0.0, 0.0, s["core"], s["core"])
    for n, v in zip(("tail_a", "tail_b", "tail_c", "flame_tail"), s["tail"]): p[n] = (0.0, 0.0, v)
    for side in ("l", "r"):
        f = s[side + "f"]; px, py = rig.pivot[vp.LEGS[side][2]]
        rig.plant(p, side, ankle=(px + f[0], py + f[1] - s["ty"]), foot_rot=f[2], warn=warn)
    return p


def blend(a: dict, b: dict, u: float) -> dict:
    a, b = norm(a), norm(b)
    return {k: tuple(x + (y - x) * u for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}


def at(keys: list, t: float) -> dict:
    if t <= keys[0][0]: return norm(keys[0][1])
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1: return blend(a, b, vp.ease((t - t0) / (t1 - t0), e))
    return norm(keys[-1][1])


def clip(rig: vp.Rig, keys: list, fx: dict = None, nxt: str = "", loop: bool = False, tweak=None, warn: list = None, **extra) -> dict:
    """keys [(t, spec, ease of the way to it)]; the last key's time is the clip's length. tweak(t, spec) may stir each baked frame."""
    dur = keys[-1][0]
    n = max(2, round(dur * 30))
    times = sorted(set([round(i * dur / n, 3) for i in range(n + (0 if loop else 1))] + [round(k[0], 3) for k in keys if not (loop and k[0] >= dur)]))
    out = []
    for t in times:
        s = at(keys, t)
        if tweak: s = norm(tweak(t, s))
        out.append((t, solve(rig, s, warn), "l"))
    c = {"duration": dur, "loop": loop, "tracks": vp.tracks(out, list(rig.parts)), "fx": fx or {}}
    if nxt: c["next"] = nxt
    c.update(extra)
    return c


def pulse(dur: float, *spans) -> list:
    k = [[0.0, 1.0 if spans and spans[0][0] <= 0 else 0.0, "l"]]
    for a, b in spans:
        if a > 0: k += [[round(a - 0.001, 3), 0.0, "l"], [a, 1.0, "l"]]
        k.append([b, 1.0, "l"])
        if b < dur: k.append([round(b + 0.001, 3), 0.0, "l"])
    if k[-1][0] < dur: k.append([dur, 0.0 if spans and spans[-1][1] < dur else 1.0, "l"])
    return k
