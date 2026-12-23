"""Clips in which the game carries Malvok to the hero while he walks ("march" in data/enemies.json): the body is posed on keys like every
other clip, the legs are solved every 1/60 s so each foot stands on the stones he is passing over. Times are on the blow's clock (0 = it lands)."""
import math

import malvok_anims as ma
import numpy as np

DISPLAY = 0.8271
HOME, HERO = 820.8, 259.2      # where the two stand (px at 1080 wide)


def way_of(march: list, reach: float):
    """How far (rig px) the game has carried him at t."""
    far = (HOME - HERO - reach) / DISPLAY

    def way(t: float) -> float:
        for (a, u), (b, v) in zip(march, march[1:]):
            if t <= b: return far * (u + (v - u) * max(0.0, min(1.0, (t - a) / (b - a))))
        return far
    way.far = far
    return way


def _foot(steps: list, t: float, way, lift: float) -> tuple:
    """steps [(from, to, x, y)]: the ankle stands x px from its rest place (negative = towards the hero) on the ground he left, from..to; it swings
    in an arc between two stands. Returns (dx, dy, foot rotation) in the rig."""
    for i, (a, b, x, y) in enumerate(steps):
        if t <= b or i == len(steps) - 1:
            if t >= a or i == 0: return x + way(t), y, 0.0
            _, b0, x0, y0 = steps[i - 1]
            u = (t - b0) / (a - b0)
            su = u * u * (3 - 2 * u)
            h = lift * min(1.0, abs(x - x0) / 90.0)
            return x0 + (x - x0) * su + way(t), y0 + (y - y0) * su - h * math.sin(math.pi * u), -16.0 * math.sin(2 * math.pi * u) * min(1.0, h / lift)
    return 0.0, 0.0, 0.0


KNEE = (410.0, 507.0)      # where the back knee is drawn (its joint in the rig sits 40 px behind it)


def _back_leg(rig, loc: dict, ankle: tuple, foot_rot: float, root: tuple) -> float:
    """The far leg bent at the knee cap: the shin is turned AND shifted so that its top stays in the thigh. A leg trailing too far behind lifts its
    heel (the toes stay down). Returns how short it still falls."""
    th, sh, ft = ma.LEGS["back"]
    w = rig.fk(loc, root)
    hip, base = w[th][0], w[rig.parent[th]][1]
    v1, v2 = ma._sub(KNEE, rig.piv[th]), ma._sub(rig.piv[ft], KNEE)
    l1, l2 = ma._len(v1), ma._len(v2)
    reach, heel = l1 + l2 - 1.0, 0.0
    d = ma._sub(ankle, hip)
    err = 0.0
    if ma._len(d) > reach:
        if abs(d[0]) < reach * 0.98:
            y = math.sqrt(reach * reach - d[0] * d[0])
            heel = d[1] - y
            d = (d[0], y)
        else:
            err = ma._len(d) - reach
            d = (d[0] * reach / ma._len(d), d[1] * reach / ma._len(d))
        err = max(err, heel - 46.0)
    dist = max(ma._len(d), abs(l1 - l2) + 1.0)
    alpha = math.degrees(math.acos(max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))))
    a1 = ma._ang(d) + alpha                                    # the knee points at the hero
    knee = ma._add(hip, (l1 * math.cos(math.radians(a1)), l1 * math.sin(math.radians(a1))))
    tw = a1 - ma._ang(v1)
    sw = ma._ang(ma._sub(ma._add(hip, d), knee)) - ma._ang(v2)
    joint = ma._add(knee, ma._rot(ma._sub(rig.piv[sh], KNEE), sw))          # where the rig's own shin joint has to be
    off = ma._sub(ma._rot(ma._sub(joint, hip), -tw), rig.off[sh])
    loc[th][2] = tw - base
    loc[sh] = [off[0], off[1], sw - tw]
    loc[ft][2] = foot_rot - 0.9 * heel - sw
    return err


FRONT_ARM = ("arm_front", "fore_front", "claw_front")
SINK = 9.0            # how deep the tip may bite into the stones (the chop buries it that far on purpose)


def walk_clip(rig, name: str, keys: list, front: list, back: list, way, fx: dict = None, lift: float = 34.0, extra: dict = None, hand: list = None, wrap: float = None, swap: list = None) -> dict:
    """hand: [(t, x, y, claw angle, ease)]: the free wrist carried along straight lines between these points (rig px), whatever the body does; from
    hand[0][0] (its point is ignored) it leaves the pose's own arm, after the last entry (point ignored too) it is back on it.
    wrap: after this time the free arm's angle is brought back into -180..180, so nothing that follows winds it round.
    swap: [(from, to, part, [(t, world angle)])]: a drawn hand (malvok_hand.py) shown in place of claw_back, turned to these angles."""
    t0, t1 = keys[0][0], keys[-1][0]
    solved = []
    for k in keys:
        pose = {n: v for n, v in k[1].items() if n not in ("ff", "bf", "ffr", "bfr")}
        solved.append((k[0], ma.solve_pose(rig, pose, "%s@%.2f" % (name, k[0])), k[2] if len(k) > 2 else "s"))
    n = int(round((t1 - t0) * 60))
    parts = [""] + list(rig.parts)
    tr = {p: [] for p in parts}
    prev, worst, last = {}, {}, {}
    swaps = [(*s, []) for s in swap or []]
    shown = []
    # unwrap the key rotations once, so every sample turns the way the keys do
    for i, (t, loc, e) in enumerate(solved):
        for p in parts:
            v = loc.setdefault(p, [0.0, 0.0, 0.0])
            if i: v[2] = ma._unwrap(solved[i - 1][1][p][2], v[2])
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        j = next((q for q in range(1, len(solved)) if t <= solved[q][0] + 1e-6), len(solved) - 1)
        (ta, la, _), (tb, lb, e) = solved[j - 1], solved[j]
        u = ma._ease(max(0.0, min(1.0, (t - ta) / max(1e-6, tb - ta))), e)
        loc = {p: [la[p][c] + (lb[p][c] - la[p][c]) * u for c in range(3)] for p in parts}
        root = tuple(loc[""][:2])
        for side, steps in (("front", front), ("back", back)):
            chain = ma.LEGS[side]
            dx, dy, fr = _foot(steps, t, way, lift)
            if side == "back":
                err = _back_leg(rig, loc, ma._add(ma._add(rig.piv[chain[2]], (dx, dy)), root), fr, root)
            else:
                err = rig.ik(loc, chain, ma._add(ma._add(rig.piv[chain[2]], (dx, dy)), root), fr, root)
            if err > 2.0: worst[side] = max(worst.get(side, (0, 0)), (round(err, 1), round(t, 2)))
            for p in chain:
                loc[p][2] = ma._unwrap(last.get(p, 0.0), loc[p][2])
                last[p] = loc[p][2]
        if hand and hand[0][0] < t < hand[-1][0]:
            arm = ma.BACK_ARM
            w = rig.fk(loc, root)
            own = (*w[arm[2]][0], w[arm[2]][1])
            q = next(k for k in range(1, len(hand)) if t <= hand[k][0])
            pa = own if q == 1 else hand[q - 1][1:4]
            pb = own if q == len(hand) - 1 else hand[q][1:4]
            v = ma._ease((t - hand[q - 1][0]) / (hand[q][0] - hand[q - 1][0]), hand[q][4])
            g = [m + (k - m) * v for m, k in zip(pa, pb)]
            e2 = rig.ik(loc, arm, (g[0], g[1]), g[2], root)
            if e2 > 2.0: worst["hand"] = max(worst.get("hand", (0, 0)), (round(e2, 1), round(t, 2)))
        w = rig.fk(loc, root)                                    # the blade never swings through the floor: the sword hand lifts it over
        deep = ma._add(w["cleaver"][0], ma._rot(rig.tip, w["cleaver"][1]))[1] - 600.0 - SINK
        if deep > 0.0:
            wrist = w["claw_front"]
            rig.ik(loc, FRONT_ARM, (wrist[0][0], wrist[0][1] - deep), wrist[1], root)
            for p in FRONT_ARM: loc[p][2] = ma._unwrap(last.get(p, 0.0), loc[p][2])
        for p in FRONT_ARM: last[p] = loc[p][2]
        for p in ma.BACK_ARM: loc[p][2] = ma._unwrap(last.get(p, 0.0), loc[p][2])
        if wrap is not None and t >= wrap:                       # once: the same pose, written with small angles
            wrap = None
            for p in ma.BACK_ARM:
                tr[p].append([round(t - t0 - 0.0006, 4), round(loc[p][0], 2), round(loc[p][1], 2), round(loc[p][2], 2), 1, 1, "l"])
                loc[p][2] = (loc[p][2] + 180.0) % 360.0 - 180.0
        for p in ma.BACK_ARM: last[p] = loc[p][2]
        for p in parts:
            tr[p].append([round(t - t0, 4), round(loc[p][0], 2), round(loc[p][1], 2), round(loc[p][2], 2), 1, 1, "l"])
        if swaps:
            fore = rig.fk(loc, root)[ma.BACK_ARM[1]][1]
            for a, b, part, angs, ks in swaps:
                on = 1 if a <= t < b else 0
                w = float(np.interp(t, [q[0] for q in angs], [q[1] for q in angs])) - fore
                if ks: w = ma._unwrap(ks[-1][3], w)
                if ks and ks[-1][4] != on: ks.append([round(t - t0 - 0.0004, 4), 0, 0, round(w, 2), 1 - on, 1 - on, "l"])
                ks.append([round(t - t0, 4), 0, 0, round(w, 2), on, on, "l"])
            shown.append([round(t - t0, 4), int(not any(a <= t < b for a, b, *_ in swaps))])
    if swaps:                                                    # the hanging hand is away while a drawn one is there
        ks, j = [], 0
        for k in tr[ma.BACK_ARM[2]]:
            while shown[j][0] < k[0] - 0.001: j += 1
            if ks and ks[-1][4] != shown[j][1]: ks.append([round(k[0] - 0.0004, 4), *k[1:4], ks[-1][4], ks[-1][4], "l"])
            ks.append([*k[:4], shown[j][1], shown[j][1], "l"])
        tr[ma.BACK_ARM[2]] = ks
        for _, _, part, _, ks in swaps: tr[part] = ks
    if worst: print("WARN walk", name, "leg short by", worst)
    tracks = [{"part": p, "keys": ks} for p, ks in tr.items() if any(abs(k[1]) > 0.01 or abs(k[2]) > 0.01 or abs(k[3]) > 0.01 for k in ks)]
    a = {"duration": round(t1 - t0, 3), "loop": False, "tracks": tracks, "hit": round(-t0, 3), "fx": fx or {}}
    if extra: a.update(extra)
    return a


def pulses(t0: float, t1: float, *spans) -> list:
    """An fx track (on the clip's clock) that is up during each (from, to) on the blow's clock."""
    ks = [[0.0, 0.0, "l"]]
    for a, b in spans:
        ks += [[round(a - t0 - 0.001, 4), 0.0, "l"], [round(a - t0, 4), 1.0, "l"], [round(b - t0, 4), 1.0, "l"], [round(b - t0 + 0.001, 4), 0.0, "l"]]
    return ks + [[round(t1 - t0, 4), 0.0, "l"]]
