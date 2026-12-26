"""Valeria's skeleton and solver. A pose is written in art px and degrees, in the picture's own space:
  hips (dx, dy, rot), torso rot, head rot, blade (dx, dy, rot: the grip's move and turn on the screen), foot_n / foot_f (dx, dy, rot),
  shrug_n / shrug_f (dx, dy of the shoulders), and rot of the loose parts (hair, skirts...).
The feet and the grip lead: legs and arms are solved to them (two bones, bent to the side of the rest pose, stretched when too short)."""
import math

from cells64 import CELL, SOLE, UNIT, U
from small_head import GROUP, at as small  # noqa: E402
from sword import LONG, TURN

JOINTS = {   # part: (parent, pivot in picture cells); turned into units below
    "hips": ("", (28.5, 37.5)), "torso": ("hips", (28.5, 34)), "head": ("torso", (28.5, 19)), "hair_back": ("head", (22, 15)), "hair_tips": ("hair_back", (15.5, 17.5)),
    "hair_a": ("hair_back", (14.5, 14)), "hair_b": ("hair_tips", (12.5, 18)), "hair_c": ("hair_tips", (13, 20)), "hair_d": ("hair_back", (18, 20)),
    "skirt_up": ("skirt_n", (17, 39.5)), "skirt_end": ("skirt_tip", (7.5, 47)), "skirt_fend": ("skirt_f", (32.3, 50)), "tabard_end": ("tabard", (28.5, 43)),
    "blade": ("torso", (38.3, 32.6)), "hand_n": ("blade", (35.6, 34.4)), "hand_f": ("blade", (38.8, 31.8)),
    "upper_n": ("torso", (22.6, 22)), "fore_n": ("upper_n", (24.2, 30.6)), "pauldron_n": ("upper_n", (22.5, 20.5)), "upper_f": ("torso", (33.4, 22.4)), "fore_f": ("upper_f", (35, 28.2)),
    "pauldron_f": ("upper_f", (32.8, 20.8)), "raise_n": ("torso", (22.6, 22)), "raise_f": ("torso", (33.4, 22.4)), "tabard": ("hips", (28.5, 37)), "tasset_n": ("hips", (24, 35)), "tasset_f": ("hips", (33, 36.5)),
    "skirt_n": ("hips", (20.5, 40.5)), "skirt_tip": ("skirt_n", (15.5, 42)), "skirt_c": ("hips", (27, 42)), "skirt_f": ("hips", (32.5, 43)),
    "thigh_n": ("hips", (23.4, 39)), "shin_n": ("thigh_n", (19.6, 46.8)), "foot_n": ("shin_n", (12.2, 57)),
    "thigh_f": ("hips", (33.8, 39.5)), "shin_f": ("thigh_f", (39, 46)), "foot_f": ("shin_f", (42.6, 57)),
}
JOINTS = {n: (p, U(*(small(*at) if n in GROUP else at))) for n, (p, at) in JOINTS.items()}
LEG = (SOLE - 39.2) * CELL / UNIT / 34.0   # her legs against those the crouches were written for
LIMBS = {"n": ("thigh_n", "shin_n", "foot_n"), "f": ("thigh_f", "shin_f", "foot_f")}
ARMS = {"n": ("upper_n", "fore_n", "hand_n"), "f": ("upper_f", "fore_f", "hand_f")}


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def wrap(a):
    return (a + 180) % 360 - 180


class Solver:
    def __init__(self):
        self.out, self.w = {}, {}

    def put(self, n, dx=0.0, dy=0.0, rot=0.0, sx=1.0):
        par, piv = JOINTS[n]
        px, py, pa = self.w[par] if par else (0.0, 0.0, 0.0)
        pp = JOINTS[par][1] if par else (0.0, 0.0)
        v = _rot((piv[0] - pp[0] + dx, piv[1] - pp[1] + dy), pa)
        self.w[n] = (px + v[0], py + v[1], pa + rot)
        self.out[n] = (dx, dy, rot, sx)

    def put_world(self, n, x, y, a, sx=1.0):
        par, piv = JOINTS[n]
        px, py, pa = self.w[par]
        pp = JOINTS[par][1]
        l = _rot((x - px, y - py), -pa)
        self.put(n, l[0] - (piv[0] - pp[0]), l[1] - (piv[1] - pp[1]), wrap(a - pa), sx)

    def limb(self, names, tx, ty, flip=False, reach=0.0):
        """Two bones from the placed parent to (tx, ty)."""
        a, b, e = names
        A, B, E = JOINTS[a][1], JOINTS[b][1], JOINTS[e][1]
        rx, ry, _ = self.w[a]
        l1, l2 = math.dist(A, B), reach or math.dist(B, E)
        d = math.dist((rx, ry), (tx, ty))
        k = max(1.0, d / (0.999 * (l1 + l2)))
        l1, l2 = l1 * k, l2 * k
        d = max(d, abs(l1 - l2) + 0.05)
        side = (B[0] - A[0]) * (E[1] - A[1]) - (B[1] - A[1]) * (E[0] - A[0])
        sg = (-1 if side > 0 else 1) * (-1 if flip else 1)
        base = _ang((tx - rx, ty - ry))
        c = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        t1 = base + sg * math.degrees(math.acos(c))
        kx, ky = rx + l1 * math.cos(math.radians(t1)), ry + l1 * math.sin(math.radians(t1))
        t2 = _ang((tx - kx, ty - ky))
        self.put_world(a, rx, ry, wrap(t1 - _ang((B[0] - A[0], B[1] - A[1]))))
        self.put_world(b, kx, ky, wrap(t2 - _ang((E[0] - B[0], E[1] - B[1]))))
        return k


def _stones(gy, ba, floor=80.0):
    """The point does not go through the floor: a blade that would is laid flatter, but for one swinging past straight down."""
    a = math.radians(ba - 49.9); sn, cs = math.sin(a), math.cos(a)
    if gy + LONG * sn <= floor or sn <= 0: return ba
    k = max(0.0, min(1.0, (abs(cs) - 0.30) / 0.30)); k = k * k * (3 - 2 * k); b = math.asin(max(-1.0, min(1.0, (floor - gy) / LONG)))
    b = b if cs > 0 else math.pi - b; return ba + k * wrap(math.degrees(b - a))


def solve(p: dict) -> dict:
    s = Solver()
    g = lambda n, k=3: tuple(p.get(n, (0.0,) * k))
    r = lambda n: float(p.get(n, 0.0))
    hx, hy, hr = g("hips"); s.put("hips", hx, hy * LEG if hy > 0 else hy, hr)
    s.put("torso", rot=r("torso"))
    s.put("head", rot=r("head"))
    for n in ("hair_back", "hair_tips", "hair_a", "hair_b", "hair_c", "hair_d", "tabard", "tabard_end", "tasset_n", "tasset_f", "skirt_n", "skirt_tip", "skirt_up", "skirt_end", "skirt_c", "skirt_f", "skirt_fend"):
        s.put(n, rot=r(n))
    bx, by, ba = g("blade")
    P = JOINTS["blade"][1]
    ba = _stones(P[1] + by, ba)
    s.put_world("blade", P[0] + bx, P[1] + by, ba)
    u = min(1.0, abs(wrap(ba)) / 16.0); s.out["blade"] = (*s.out["blade"][:2], s.out["blade"][2] + TURN * u * u * (3 - 2 * u), 1.0)   # w keeps the sword's true line for the clips and the effects
    s.put("raise_n"); s.put("raise_f")
    line = _rot((7 / 6, 0.0), -44.9); turned = s.out["blade"][2] - s.w["blade"][2] + s.w["torso"][2]
    for k in "nf":   # free: (x, y, 1) lets go of the sword and holds the hand that far from its place in the guard; slide: cells up the blade
        fx, fy, free = g("free_" + k); d = r("slide_" + k); (x, y), (a, b) = JOINTS["hand_" + k][1], P; dx, dy = line[0] * d, line[1] * d; full = s.w["blade"][2] + turned
        v = _rot((x - a + dx, y - b + dy), full); hx_, hy_ = s.w["blade"][0] + v[0], s.w["blade"][1] + v[1]
        if free:
            hx_, hy_ = hx_ + (x + fx - hx_) * free, hy_ + (y + fy - hy_) * free; v = _rot((hx_ - s.w["blade"][0], hy_ - s.w["blade"][1]), -full); dx, dy = v[0] - (x - a), v[1] - (y - b)
        s.put("hand_" + k, dx, dy, rot=r("hand_" + k) + (wrap(-full) * free if free else 0.0))
        if d or free: s.w["hand_" + k] = (hx_, hy_, s.w["hand_" + k][2])
    s.stretch = {}
    for k in "nf":
        a, b, e = ARMS[k]
        dx, dy = g("shrug_" + k, 2)
        s.put(a, dx, dy)
        s.stretch["arm_" + k] = s.limb((a, b, e), *s.w[e][:2], flip=bool(p.get("elbow_" + k)), reach=float(p.get("reach_" + k, 0.0)))   # reach: the length of a forearm drawn longer than the guard shows it
        o, c, turn = JOINTS["pauldron_" + k][1], JOINTS[a][1], s.out[a][2]   # cap: 1 = the plate stays on top of the shoulder however high the arm goes
        off = (o[0] - c[0], o[1] - c[1]); v = _rot(off, -float(p.get("cap_" + k, 0.0)) * 0.85 * turn)
        s.put("pauldron_" + k, v[0] - off[0], v[1] - off[1], -0.6 * turn + r("pauldron_" + k))
    for k in "nf":
        a, b, e = LIMBS[k]
        fx, fy, fa = g("foot_" + k)
        E = JOINTS[e][1]
        s.put(a)
        s.stretch["leg_" + k] = s.limb((a, b, e), E[0] + fx, E[1] + fy)
        s.put_world(e, E[0] + fx, E[1] + fy, fa)
    return s
