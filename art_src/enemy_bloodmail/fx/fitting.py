"""A Fitting: the armour in pieces, what stood inside it, and the armour shut round somebody else. Usage: python -I fitting.py <rig.json> <vfx dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
import blood as B  # noqa: E402
import gore  # noqa: E402
import iron as I  # noqa: E402
from flesh import Flesh  # noqa: E402
import loose as L  # noqa: E402
from bm_attacks import OPEN, SHUT  # noqa: E402
from fxkit import save  # noqa: E402

FAR = -560 / 4.96                 # it never leaves its place: the armour crosses the whole floor
# piece: its parts back to front, what it leaves in its place in the row, where it hangs open round the hero (cells from its place in the shut suit), its tilt there, behind him?
PIECES = {"fa": (("far_upper", "far_fore_h2", "far_hand"), 0, (25, 9), 34, True), "pf": (("pad_far_h2",), 1, (20, -19), 48, True), "torso": (("torso_h2",), 4, (27, -6), 16, False),
          "na": (("near_upper", "near_fore_h2", "near_hand"), 2, (-25, 7), -38, False), "pn": (("pad_near_h2",), 3, (-21, -17), -52, False), "head": (("head_h2",), 5, (-1, -25), -20, False)}
SPIN = {"fa": -360, "pf": 360, "torso": -360, "na": 360, "pn": -360, "head": 360}
SHUT_T, BURST = 0.0, 0.27


def heart(f, a, t, k, hand, J):
    """What stood inside: a flayed body of blood, exactly as large as the armour (its joints J are the armour's own), grown out of the hips: its sinews come up through the belt and grip the thighs.
    k 0 .. 1: still pressed into the plates .. free; hand 0 open .. 1 clenched. Returns the tips of its fingers."""
    F = Flesh(f); w = lambda q, p: math.sin(t * q + p); br = 0.5 * w(6, 0); fat = 0.78 + 0.22 * k
    lean = math.radians(-4.0 * hand + 1.0 * w(3, 1)); cx, cy = -0.5, -22
    def B(q, on=1.0):                                                                                # rest cells of the drawing -> where the chest is now, with the lean
        x, y = J["torso"](*q); x, y = x - cx, y - cy; c, s = math.cos(lean * on), math.sin(lean * on); return cx + x * c - y * s, cy + x * s + y * c
    def H(q): x, y = J["head"](*q); x, y = x - cx, y - cy; c, s = math.cos(lean), math.sin(lean); return cx + x * c - y * s - 1.2 * hand, cy + x * s + y * c + 0.5 * hand
    S = lambda pts, rad, **o: F.strand(pts, [r * fat for r in rad], **o); p3 = lambda q, z: (*q, z)
    # the back and its few spines, behind everything
    for n, (x, y, l) in enumerate(((40.5, 24, 5), (39.5, 29, 4.5), (37.5, 33.5, 3.5))): u, v = B((x, y)); S([(u - 2, v + 1, -5), (u + l * k * 0.6, v - 1.5, -5), (u + l * k + 0.4 * w(7, n), v - 4.0 * k, -5)], [1.6, 1.1, 0.4])
    # the spine and the belly: long sinews, wide in the hips, drawn together at the waist, fanning out under the ribs
    S([(1.5, -20, -3.5), p3(B((34.5, 34)), -3.5), p3(B((34, 24)), -3)], [2.6, 2.2, 2.6])
    for n, (x0, x1, x2, z) in enumerate(((-6.2, 28.6, 25.0, 0.2), (5.6, 36.6, 39.6, 0.0), (-3.8, 30.4, 28.4, 1.2), (3.4, 34.8, 35.8, 1.1), (-1.0, 32.4, 31.8, 1.7))):
        u, v = B((x1, 34.0), 0.4); S([(x0, -22.6 + 4.1 * k, z - 1.2), (x0 * 0.8, -22.8, z), (u + 0.25 * w(6, n), v, z + 0.2), p3(B((x2, 29.0)), z)], [1.9, 2.1, 1.6, 1.3], wet=0.25 * (n % 2))
    for y in (33.2, 36.2): S([p3(B((29.6, y), 0.4), 2.0), p3(B((32.4, y + 0.9), 0.3), 2.7), p3(B((35.6, y), 0.4), 1.9)], [0.55, 0.75, 0.55])                 # bands across the belly
    # what holds it to the legs: roots that come over the belt, run down the thighs and dig in
    for n, pts in enumerate((((-4.6, -23), (-6.6, -19), (-7.4, -14.5), (-9.4, -10.5)), ((-2.6, -22), (-3.6, -18.5), (-2.8, -15.0), (-4.2, -12.5)), ((3.2, -22.5), (4.6, -18.5), (6.6, -14.5), (6.4, -9.5)), ((5.4, -23), (7.6, -19.5), (9.6, -15), (10.6, -12)), ((0.4, -21), (0.9, -17.5), (0.2, -15.5)))):
        q = 0.3 * w(8, n); g = max(0.0, min(1.0, k * 1.25 - 0.05 * n)); x0, y0 = pts[0]
        if g < 0.05: continue
        S([(x0 + (x - x0) * g + q * (i / 3), y0 + (y - y0) * g, 3.2 - 0.2 * i) for i, (x, y) in enumerate(pts)], [1.7, 1.35, 1.0, 0.45][-len(pts):] if len(pts) == 4 else [1.3, 0.9, 0.4], wet=0.35)
    # the open chest: the furnace first, the ribs over it, the collar bones, the heavy muscle of the shoulders
    c0 = B((32.2, 27.0)); S([p3(B((32.0, 23)), -1.6), p3(B((32.4, 31)), -1.6)], [6.6, 4.2], tag=900, flat=0.25)
    for n, y in enumerate((21.8, 24.6, 27.3, 29.8)):
        for sd in (-1, 1): r = (7.6, 7.8, 6.8, 5.0)[n] + 0.35 * br; S([p3(B((32.2 + sd * 0.9, y + 1.3)), 2.6), p3(B((32.2 + sd * r * 0.62, y + 1.9)), 2.4), p3(B((32.2 + sd * r, y + 0.2)), 0.4), p3(B((32.2 + sd * (r - 0.5), y - 1.5)), -1.5)], [0.8, 0.95, 1.0, 0.9])
    S([p3(B((32.1, 21.0)), 2.8), p3(B((32.3, 30.4)), 2.9)], [1.15, 0.8])
    arms = {}
    for q, sd in (("far", -1), ("near", 1)):
        s0, e0, w0 = J[q]; s0 = B(J[q + "0"]); z = -2.6 if sd < 0 else 2.2; ex, ey = e0; wx, wy = w0
        S([p3(B((32.2 + sd * 1.2, 20.2)), 1.6), p3(B((32.2 + sd * 5.5, 19.8)), 1.8), p3(s0, z + 0.6)], [1.1, 1.3, 1.5]); S([p3(B((32.2 + sd * 2.0, 23.4)), 2.7), p3(B((32.2 + sd * 5.2, 22.4)), 2.8), p3(s0, z + 0.8)], [0.9, 1.9, 1.4], wet=0.2)                     # collar bone, breast
        S([p3(s0, z), p3(s0, z)], [3.0, 3.0], wet=0.2); dx, dy = ex - s0[0], ey - s0[1]; l = math.hypot(dx, dy) + 1e-6; nx, ny = -dy / l, dx / l; at = lambda u, o: (s0[0] + dx * u + nx * o, s0[1] + dy * u + ny * o)
        S([p3(at(0.05, -1.0), z), p3(at(0.5, -1.3), z + 0.3), p3(at(1.0, -0.4), z)], [1.5, 1.75, 1.0]); S([p3(at(0.05, 1.0), z + 0.4), p3(at(0.55, 1.2), z + 0.6), p3(at(1.0, 0.3), z + 0.2)], [1.4, 1.5, 0.9], wet=0.25)
        fx, fy = wx - ex, wy - ey; l = math.hypot(fx, fy) + 1e-6; nx, ny = -fy / l, fx / l; at = lambda u, o: (ex + fx * u + nx * o, ey + fy * u + ny * o)
        S([p3((ex, ey), z), p3((ex, ey), z)], [1.7, 1.7]); S([p3((ex, ey), z), (ex + 3.0 * k * (1 if sd > 0 else 0.7), ey + 2.6 * k, z - 0.5)], [1.4, 0.4])
        for o, r, zz in ((-0.95, 1.35, 0.2), (0.9, 1.3, 0.5), (0.0, 1.0, 1.0)): S([p3(at(0.0, o * 0.7), z + zz), p3(at(0.4, o * 1.15), z + zz), p3(at(1.0, o * 0.5), z + zz)], [r, r * 1.05, 0.75], wet=0.2 if o == 0 else 0)
        arms[q] = ((wx, wy), math.degrees(math.atan2(-fy, fx)), z)
    # the hand that works the threads
    (wx, wy), an, z = arms["far"]; S([p3((wx, wy), z + 0.5), p3((wx - 1.6, wy - 0.2), z + 0.8)], [1.5, 1.7]); tips = []
    for n, (o, ln) in enumerate(((-46, 6.0), (-16, 7.6), (12, 7.6), (40, 6.2), (104, 4.4))):
        q = math.radians(an - o + (48 * hand if n < 4 else -60 * hand)); q2 = q + math.radians((16 + 62 * hand) * (1 if n < 4 else -1)); ln *= 0.25 + 0.75 * k; l1, l2 = ln * 0.52, ln * 0.52; x0, y0 = wx - 1.4, wy - 0.2; kx, ky = x0 + (l1 + 1) * math.cos(q), y0 - (l1 + 1) * math.sin(q); tx, ty = kx + l2 * math.cos(q2), ky - l2 * math.sin(q2)
        S([(x0, y0, z + 0.6), (kx, ky, z + 1.4), (tx, ty, z + 1.2)], [0.95, 0.85, 0.4], wet=0.3); tips.append((tx, ty))
    (wx, wy), _, z = arms["near"]; gx, gy = J["grip"]; S([p3((wx, wy), z), p3((gx, gy), z)], [1.6, 1.5])
    # neck and head: the size of the helm; two horns where the helm has its own
    for sd in (-1, 1): S([p3(B((32.2 + sd * 3.0, 21.0)), 1.2), p3(H((31.0 + sd * 1.3, 17.0)), 1.4)], [1.3, 1.1])
    S([p3(H((31.5, 19)), 0), p3(H((31.5, 15)), 0)], [1.8, 2.0]); jaw = 0.4 + 2.6 * hand
    for x, y, x1, y1, x2, y2, r in ((35.0, 10.5, 37.4, 7.6, 37.8, 4.6, 1.5), (27.8, 10.5, 26.4, 7.8, 26.6, 5.2, 1.3)): S([p3(H((x, y)), 0), p3(H((x + (x1 - x) * k, y + (y1 - y) * k)), 0), p3(H((x + (x2 - x) * k, y + (y2 - y) * k)), 0)], [r, r * 0.8, 0.4])
    S([p3(H((32.6, 12.2)), 0.2), p3(H((31.0, 13.4)), 0.8)], [4.0, 3.7])                                    # the skull
    S([p3(H((34.4, 15.2)), 1.6), p3(H((32.0, 18.0 + jaw * 0.4)), 1.8), p3(H((27.2, 18.2 + jaw)), 2.0)], [1.1, 1.1, 0.8])                      # jaw
    S([p3(H((32.4, 14.6)), 2.4), p3(H((29.4, 15.6)), 3.0), p3(H((26.6, 15.4)), 2.6)], [1.7, 1.5, 1.0], wet=0.2)                               # cheek and muzzle
    S([p3(H((34.6, 11.4)), 2.8), p3(H((30.8, 12.4)), 3.8), p3(H((27.0, 13.0)), 3.2)], [0.9, 1.15, 0.8], wet=0.3); S([p3(H((33.4, 9.0)), 2.6), p3(H((29.6, 10.2)), 2.8)], [1.1, 1.0])          # brow, crown
    m = F.paint(a, (*c0, 11.0), 1.2 * w(9, 0) + 1.5 * hand)
    core = F.id == 900; d = np.hypot(f.X - c0[0], (f.Y - c0[1]) * 0.8); hot = 5.6 + 0.8 * w(9, 0) + 1.0 * hand; a[core] = (*I.WINE, 255); a[core & (d < hot)] = (*I.RED, 255); a[core & (d < hot - 1.8)] = (*I.RIM, 255); a[core & (d < hot - 3.4)] = (*I.GLOW, 255)
    for x, y, l in ((28.6, 14.0, 0.75), (31.6, 13.6, 1.15)):
        u, v = H((x, y)); q = (np.abs(f.X - u) < l + 0.4 * hand) & (np.abs(f.Y - v - (f.X - u) * -0.3) < 0.55); a[q & m] = (*(I.WHITE if hand > 0.4 else I.GLOW), 255)
    if hand > 0.15: u, v = H((29.0, 17.0 + jaw * 0.35)); q = (np.abs(f.X - u) < 2.4) & (np.abs(f.Y - v) < 0.3 + jaw * 0.32) & m; a[q] = (*(I.GLOW if hand > 0.6 else I.RIM), 255); a[q & (np.floor(f.X) % 2 == 0) & (f.Y < v)] = (*I.BLACK, 255)
    return tips


def joints_of(P, C, h):
    """the armour's joints while the body stands free"""
    at = lambda n: (lambda x, y: tuple(P.point(C, h, n, (x, y)))); q = lambda n, p: tuple(P.point(C, h, n, p))
    return {"torso": at("torso"), "head": at("head"), "far0": (24.0, 25.5), "near0": (40.5, 26.0), "far": (q("far_upper", (24.0, 25.5)), q("far_fore", (22.2, 31.6)), q("far_hand", (21.3, 37.6))),
            "near": (q("near_upper", (40.5, 26.0)), q("near_fore", (44.2, 31.2)), q("near_hand", (44.0, 38.6))), "grip": q("glaive", (43.6, 40.4))}


def main() -> None:
    ar = I.Armour(Path(sys.argv[1]).parent); o = Path(sys.argv[2]); P = L.Pose(ar); C = "atk_fitting"; h = ar.d["anims"][C]["hit"]; base = lambda n: n.replace("_h2", "")
    own = {n: P.world(C, h, base(n)) for g in PIECES.values() for n in g[0]}; worn = {n: P.world("idle", 0.0, base(n)) for n in own}; gl = P.world(C, h, "glaive"); hand = P.world(C, h, "near_hand")
    def mid(src, n):
        p = ar.P[n]; im = ar.pic(n); w = src[n]; return (I.mat(*w) @ np.array([(p["origin"][0] - p["pivot"][0] + im.width / 2) / 6, (p["origin"][1] - p["pivot"][1] + im.height / 2) / 6, 1]))[:2]
    ref = {k: mid(own, v[0][len(v[0]) // 2]) for k, v in PIECES.items()}; rw = {k: mid(worn, v[0][len(v[0]) // 2]) for k, v in PIECES.items()}
    def state(k, t):
        """centre, turn, mirrored"""
        _, i, d, tilt, _ = PIECES[k]; go, come = OPEN + 0.05 + 0.03 * i, OPEN + 0.34 + 0.03 * i; home = ref[k]; shut = np.array([2 * 0 + FAR - rw[k][0], rw[k][1]]); d = np.array(d, float); hang = shut + d
        if t < go: return home, 0.0, False
        if t < come: u = I.ease((t - go) / (come - go), "s"); c = (home + hang) / 2 + np.array([0, -24 - 5 * (i % 3)]); p = home * (1 - u) ** 2 + c * 2 * u * (1 - u) + hang * u * u; return p, (SPIN[k] + tilt) * u, u > 0.5
        if t < SHUT_T:
            r = float(I.path([(come, 1.0, "l"), (-0.17, 1.12, "s"), (-0.075, 1.32, "o"), (0.0, 0.0, "q")], t)); return shut + d * r + np.array([0, 0.6 * math.sin(t * 13 + i)]) * min(1, r), tilt * r, True
        if t < BURST: q = t - SHUT_T; return shut - d / np.hypot(*d) * (1.0 if q < 0.05 else 0.0), 0.0, True
        out, b0, b1 = shut + d * 0.75, BURST + 0.07 + 0.02 * i, BURST + 0.32 + 0.022 * i
        if t < BURST + 0.07: u = I.ease((t - BURST) / 0.07, "o"); return shut + d * 0.75 * u, tilt * u, True
        if t < b0: return out, tilt, True
        if t < b1: u = I.ease((t - b0) / (b1 - b0), "s"); c = (home + out) / 2 + np.array([0, -16 - 4 * (i % 3)]); return out * (1 - u) ** 2 + c * 2 * u * (1 - u) + home * u * u, tilt + (SPIN[k] - tilt) * u, u < 0.5
        return home, 0.0, False
    J = joints_of(P, C, h); ox, oy, W, H = 170, 96, 204, 104; F, K = [], []; order = ("fa", "pf", "torso", "na", "pn", "head"); rng = np.random.default_rng(12); ropes = {}; ink = gore.Ink(W, H, ox, oy); fl = []
    for i in range(int(round((SHUT - OPEN + 0.02) * 60))):
        t = OPEN + i / 60; f = I.Sheet(W, H, ox, oy); a, z = f.new(), f.new(); hold = float(I.path([(-0.12, 0.0, "l"), (0.0, 1.0, "q"), (BURST, 1.0, "l"), (BURST + 0.08, 0.0, "o")], t))
        free = float(I.path([(OPEN + 0.08, 0.0, "l"), (OPEN + 0.3, 1.0, "o"), (BURST + 0.3, 1.0, "l"), (BURST + 0.42, 0.0, "s")], t)); tips = heart(f, a, t, free, hold, J)
        s = {k: state(k, t) for k in order}; Gm = {k: I.mat(*s[k][0], s[k][1], s[k][2]) @ I.mat(*(-(rw if s[k][2] else ref)[k])) for k in order}
        for k, (_, n, _, _, _) in PIECES.items():                                        # a plate does not come away clean: sinews hold it, stretch and tear
            for g0, sg in ((OPEN + 0.05 + 0.03 * n, 1), (BURST + 0.32 + 0.022 * n, -1)):
                q = (t - g0) * sg
                if 0 < q < 0.15:
                    c = s[k][0]; u = q / 0.15; e = ref[k] + (c - ref[k]) * (1.0 if u < 0.55 else 1.0 - (u - 0.55) * 1.9)
                    T2 = Flesh(f); v = e - ref[k]; nv = np.array([-v[1], v[0]]) / (np.hypot(*v) + 1e-6)
                    for sd in ((-1.7, 0.2, 1.9) if sg > 0 else (0.0,)): b0, b2 = ref[k] + nv * sd * 1.5, e + nv * sd * 0.6; b1 = (b0 + b2) / 2 - nv * sd * 0.5 + np.array([0, 1.2 * (1 - u)]); T2.strand([(*b0, 0), (*b1, 0.4 * sd), (*b2, 0)], [1.5 * (1 - u * 0.5), 0.75 * (1 - u * 0.4), 0.9 * (1 - u * 0.5)], wet=0.8)
                    T2.paint(a)
        ar.put(f, a, "glaive_h2", np.eye(3), gl)
        if -0.36 < t < 0.20 and free > 0.5:                                      # ropes of blood from its fingers to the pieces: they hang, are pulled tight, and let go
            slack = float(I.path([(-0.36, 0.16, "l"), (-0.17, 0.05, "s"), (-0.02, 0.0, "q"), (0.05, 0.0, "l"), (0.2, 0.12, "o")], t)); thin = float(I.path([(-0.36, 0.3, "l"), (-0.24, 1.0, "s"), (0.06, 1.0, "l"), (0.19, 0.0, "q")], t))
            for q, k in ((tips[1], "torso"),):                                           # one, thin (the owner: less of it)
                if k not in ropes: ropes[k] = gore.Rope(rng, q, s[k][0], n=34, r=(1.0, 0.85), home=0.0, drip=0.0)
                for j in range(4): ropes[k].step(t - (3 - j) / 240, 1 / 240, q, s[k][0], slack, 1.0 if -0.05 < t < 0.12 else 0.0)
                ink.clear(); ropes[k].draw(ink, t, .02, thin, wound=False); ink.paint(a if k == "torso" else z)
        shell = np.zeros((H, W), bool)
        for k in order:
            _, n, d, _, back = PIECES[k]; c = z if back and s[k][2] else a; p0 = state(k, t - 1 / 60)[0]; v = s[k][0] - p0; sp = float(np.hypot(*v))
            if sp > 3.0 and rng.random() < .10: vv = v * 60 * rng.uniform(.25, .5); fl.append(gore.Fling(rng, 1, *s[k][0], math.atan2(vv[1], vv[0]), .2, (np.hypot(*vv), np.hypot(*vv) + 1), t, (.7, 1.5), 4, .02, home=0.0))            # what a piece in flight loses
            on = np.zeros((H, W), bool)
            for nm in PIECES[k][0]: on |= ar.put(f, c, nm, Gm[k], (worn if s[k][2] else own)[nm])
            if c is a: shell |= on
        if 0 <= t < BURST:                                                               # shut: the seams glow and go out
            m = shell; e, r = I.near(m); q = t / BURST; a[e] = (*(I.WHITE if q < 0.10 else gore.THIN if q < 0.45 else gore.WET), 255)       # it is squeezed out of the seams
            if q < 0.2: a[r] = (*gore.WET, 255)
        ink.clear(); [q.step(t - (3 - j) / 240, 1 / 240) for j in range(4) for q in fl]; [q.draw(ink, t, .02, gather=True) for q in fl]; ink.paint(a)
        if i < 1: a[:] = 0
        F.append(B.F(a)); K.append(B.F(z))
    save(o, "suit", F, 60, (ox, oy)); save(o, "suit_back", K, 60, (ox, oy)); F = []
    ink = gore.Ink(190, 116, 95, 100); rng = np.random.default_rng(31); f = I.Sheet(190, 116, 95, 100)                     # squeezed out of its seams, at the collar, under the arms and at the belt
    jets = [gore.Fling(rng, n, x, y, math.radians(g), .30, v, .012 * i, rr, 9, .05, home=113.0, drag=4.2) for i, (n, x, y, g, v, rr) in enumerate(((2, -2, -45, -118, (300, 620), (.9, 1.8)), (1, 9, -36, -24, (300, 640), (.8, 1.6)), (1, -10, -34, -160, (300, 600), (.8, 1.6)), (1, 6, -23, 20, (220, 420), (.8, 1.4))))]
    for k in range(66):
        t = k / 60; [q.step(t - (3 - j) / 240, 1 / 240) for j in range(4) for q in jets]; a = f.new(); ink.clear(); [q.draw(ink, t, .02, gather=True) for q in jets]; ink.paint(a)
        gore.flash(a, ink, 0, -44, 0.05, 17, k, 1.3); gore.flash(a, ink, 0, -23, -0.05, 20, k, 1.5); F.append(B.F(a))
    save(o, "suit_wound", F, 60, (95, 100))


if __name__ == "__main__": main()
