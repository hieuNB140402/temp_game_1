"""Valeria's skeleton and solver. A pose is written in art px and degrees, in the picture's own space:
  hips (dx, dy, rot), torso rot, head rot, blade (dx, dy, rot: the grip's move and turn on the screen), foot_n / foot_f (dx, dy, rot),
  shrug_n / shrug_f (dx, dy of the shoulders), and rot of the loose parts (hair, skirts...).
The feet and the grip lead: legs and arms are solved to them (two bones, bent to the side of the rest pose, stretched when too short)."""
import math

from sword import TURN

JOINTS = {   # part: (parent, pivot in cells)
    "hips": ("", (38.5, 42)), "torso": ("hips", (38.5, 38)), "head": ("torso", (40, 20.5)), "hair_back": ("head", (33.5, 17)), "hair_tips": ("hair_back", (22.5, 20)),
    "hair_a": ("hair_back", (24.5, 15.8)), "hair_b": ("hair_tips", (18, 20)), "hair_c": ("hair_tips", (19.5, 24.5)), "hair_d": ("hair_back", (28, 28)),
    "skirt_up": ("skirt_n", (19.5, 44.5)), "skirt_end": ("skirt_tip", (9.8, 56)), "skirt_fend": ("skirt_f", (44, 59)), "tabard_end": ("tabard", (38.5, 48)),
    "blade": ("torso", (50, 35.3)), "hand_n": ("blade", (48.5, 36.7)), "hand_f": ("blade", (51.3, 34)),
    "upper_n": ("torso", (35, 23.5)), "fore_n": ("upper_n", (36.5, 32)), "pauldron_n": ("upper_n", (33.5, 21)), "upper_f": ("torso", (45, 24)), "fore_f": ("upper_f", (47, 30.5)),
    "pauldron_f": ("upper_f", (44, 22)), "raise_n": ("torso", (35, 23.5)), "raise_f": ("torso", (45, 24)), "tabard": ("hips", (38.5, 41.5)), "tasset_n": ("hips", (34, 38)), "tasset_f": ("hips", (45, 40)),
    "skirt_n": ("hips", (29, 44)), "skirt_tip": ("skirt_n", (17.5, 47)), "skirt_c": ("hips", (37, 46)), "skirt_f": ("hips", (44, 48)),
    "thigh_n": ("hips", (31.5, 44)), "shin_n": ("thigh_n", (27.5, 54)), "foot_n": ("shin_n", (14.5, 71.5)),
    "thigh_f": ("hips", (45, 44)), "shin_f": ("thigh_f", (52, 52.5)), "foot_f": ("shin_f", (57, 66.5)),
}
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


def solve(p: dict) -> dict:
    s = Solver()
    g = lambda n, k=3: tuple(p.get(n, (0.0,) * k))
    r = lambda n: float(p.get(n, 0.0))
    s.put("hips", *g("hips"))
    s.put("torso", rot=r("torso"))
    s.put("head", rot=r("head"))
    for n in ("hair_back", "hair_tips", "hair_a", "hair_b", "hair_c", "hair_d", "tabard", "tabard_end", "tasset_n", "tasset_f", "skirt_n", "skirt_tip", "skirt_up", "skirt_end", "skirt_c", "skirt_f", "skirt_fend"):
        s.put(n, rot=r(n))
    bx, by, ba = g("blade")
    P = JOINTS["blade"][1]
    s.put_world("blade", P[0] + bx, P[1] + by, ba)
    u = min(1.0, abs(wrap(ba)) / 16.0); s.out["blade"] = (*s.out["blade"][:2], s.out["blade"][2] + TURN * u * u * (3 - 2 * u), 1.0)   # w keeps the sword's true line for the clips and the effects
    s.put("raise_n"); s.put("raise_f")
    s.put("hand_n", rot=r("hand_n")); s.put("hand_f", rot=r("hand_f"))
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
