"""Malvok's attacks in the iron he melted down (Task 20.182): python -I molten.py <rig dir> <out dir> [names]    then pack.py. 60 fps, 1 px = 4.96 pt.
He was the keeper of the keys, melted them and drove them into his bones. So: wakes are torn black iron with a red-hot heart that drips and cools to rust; what goes into the hero is his keys; the floor gives
up chains. No smooth crescent, no ring.
  cleave_arc, rip_arc, fall_arc, claw_rake, horn_arc   the wakes, laid on the way the edge really goes (run again after changing a clip). Pivot = the rig point "knee", 0.1 s before the blow.
  cleave_burst   the blade in the floor: a seam of molten iron, slabs, keys driven up out of it. Pivot = the bite.
  claw_out       ("on" HIT) four furrows that glow and drip. Pivot = the hero's chest.      chain_out   (HIT, Ripper 2) a chain torn up out of the floor through him, breaking. Pivot = his ground.
  lunge_pierce   the point's wake.    key_front, key_back   (HIT) one great key through him, bow in front, bit behind; it turns, as in a lock. Pivot = his chest.
  horn_out       (HIT) three keys thrown out of his back.
  stomp_quake    the paving breaks round the foot.   stomp_back, stomp_front   chains up out of it round him; the front ones (HIT) go across him.
  tail_chain     what the tail throws: a chain with a lock at its end (loop, drawn flying left).   chain_lash   (HIT) it wraps him and rusts through.
  howl_breath, howl_storm, howl_gust   the voice: a torn breath, then everything loose on him driven at the hero: keys, links, scales of rust."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1] / "enemy_gargoyle" / "fx"), str(HERE)]
import gritkit as gk  # noqa: E402
from gritkit import Chips, Frame, dust, lattice, save  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), set(sys.argv[3:])
INK, DARK, MID, LIT, PALE = (17, 13, 16), (46, 37, 40), (88, 71, 68), (142, 119, 106), (190, 168, 148)
HEAT = ((104, 20, 16), (190, 52, 20), (244, 138, 46), (255, 224, 156))
RUST = ((62, 27, 20), (112, 50, 29), (164, 86, 46))
gk.INK, gk.DARK, gk.MID, gk.LIT, gk.PALE = INK, INK, DARK, MID, LIT
gk.DUST = ((60, 48, 46), (96, 76, 68), (134, 110, 94))
rig = json.loads((RIG / "rig.json").read_text()); P = {p["name"]: p for p in rig["parts"]}; K = rig["display"] / 4.96


def pose_at(clip, t):
    out = {}
    for tr in clip["tracks"]:
        ks = tr["keys"]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); a, b = ks[j - 1], ks[j]; u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0]))); out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3, 4))
    return out


def world(pose, n):
    dx, dy, rot, sx = pose.get(n, (0.0, 0.0, 0.0, 1.0)); sx = 1.0 if n == "claw_back" else sx; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    if n == "": return np.array([[c * sx, -s, dx], [s * sx, c, dy], [0, 0, 1]])
    par = P[n]["parent"]; px, py = P[par]["pivot"] if par else (0.0, 0.0); return world(pose, par) @ np.array([[c * sx, -s, P[n]["pivot"][0] - px + dx], [s * sx, c, P[n]["pivot"][1] - py + dy], [0, 0, 1]])


def at(pose, point, inner=1.0, side=0.0):
    n, loc = rig["fx_points"][point]; L = math.hypot(*loc); x, y, _ = world(pose, n) @ (loc[0] * inner - loc[1] / L * side, loc[1] * inner + loc[0] / L * side, 1); return (x - rig["ground"][0] - 10) * K, (y - rig["ground"][1] - 2) * K


def heat_of(u): return HEAT[3] if u < 0.12 else HEAT[2] if u < 0.3 else HEAT[1] if u < 0.5 else HEAT[0] if u < 0.68 else RUST[1]


class Drops:
    """Molten iron let go: it falls, drawn out, cools from pale yellow to rust, and lies on the floor as a scale for a moment."""
    def __init__(self): self.d = []

    def add(self, x, y, vx, vy, t0, life, z=1.0): self.d.append((x, y, vx, vy, t0, life, z))

    def draw(self, f, t, floor=1e9, g=420.0):
        for x0, y0, vx, vy, t0, life, z in self.d:
            u = t - t0
            if u < 0 or u > life: continue
            x, y, v = x0 + vx * u, y0 + vy * u + g * u * u / 2, vy + g * u; c = heat_of(u / life)
            if y >= floor: f.line(x - 1.2 * z, floor, x + 1.2 * z, floor, 1.0, 1.0, c); continue
            q = 0.022; f.line(x, y, x - vx * q, y - v * q, 1.5 * z, 0.7, c)
            if u < 0.3 * life: f.put((np.abs(f.x - x) < 0.7 * z) & (np.abs(f.y - y) < 0.7 * z), HEAT[3])


def band(f, pts, wid, col, grain, eat):
    d = np.hypot(f.x[..., None] - pts[:, 0], f.y[..., None] - pts[:, 1]); i = d.argmin(-1); q = np.take_along_axis(d, i[..., None], -1)[..., 0]; f.put((q <= wid[i]) & (grain > (eat[i] if isinstance(eat, np.ndarray) else eat)), col)


def key(f, x, y, ang, L, s, heat=0.0, eat=0.0, grain=None, roll=0.0, part=None):
    """A big old key: its bow (three lobes) at (x, y), its shaft along ang (0 = right, 90 = down) for L cells, the bit at the far end. heat 0..1 of it glows from the bit up; roll (radians) turns it about its shaft."""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang)); u, v = (f.x - x) * c + (f.y - y) * sn, -(f.x - x) * sn + (f.y - y) * c; h = math.cos(roll); r = 2.5 * s; k = max(0.32, abs(h))
    lobe = lambda g: np.min([np.hypot(u - a * s, (v - b * s * k) / k) for a, b in ((-2.6, 0), (0.3, -2.7), (0.3, 2.7))], axis=0) - r < g
    hole = np.min([np.hypot(u - a * s, (v - b * s * k) / k) for a, b in ((-2.6, 0), (0.3, -2.7), (0.3, 2.7))], axis=0) < 1.15 * s
    def body(g):
        m = (lobe(g) & ~(hole if g == 0 else np.hypot(u, v) < 0)) | ((u > 0) & (u < L + g) & (np.abs(v) < 0.95 * s + g)) | ((np.abs(u - 5.2 * s) < 0.9 * s + g) & (np.abs(v) < 1.9 * s + g))
        w = v * np.sign(h) if h else v; top = 5.4 * s * abs(h); tooth = (u > L - 6.2 * s - g) & (u < L - 0.6 * s + g) & (w > -g) & (w < top + g) & ~((np.abs(u - (L - 3.4 * s)) < 0.75 * s - g) & (w > 0.42 * top + g)) & ~((u < L - 4.4 * s - g) & (w > 0.74 * top + g)) & ~((np.abs(u - (L - 1.5 * s)) < 0.5 * s - g) & (np.abs(w - 0.55 * top) < 0.9 * s - g))
        return m | tooth
    keep = (grain > eat) if eat > 0 else np.ones(f.x.shape, bool)
    if part is not None: keep = keep & part
    f.put(body(1.0) & keep, INK); m = body(0.0) & keep; lit = v if abs(c) > abs(sn) and c > 0 else -v if abs(c) > abs(sn) else -u * 0 + (f.x - x) * 1.0
    f.put(m, DARK); f.put(m & (lit < 0.35 * s), MID); f.put(m & (lit < -0.45 * s), LIT)
    if grain is not None: f.put(m & (grain > 0.62), RUST[1]); f.put(m & (grain > 0.74), RUST[2])
    if heat > 0:
        z = u / L - 0.10 * np.clip(lit / s, -1.5, 5) * 0.5 - (0.22 * grain if grain is not None else 0.0) + 0.11                                   # cooler on its lower side and where it is pitted
        for lim, col in ((1.0, HEAT[0]), (0.78, HEAT[1]), (0.5, HEAT[2]), (0.2, HEAT[3])): f.put(m & (z > 1 - lim * heat), col)


def link(f, x, y, a, flat, s=1.0, col=None):
    c, sn = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * sn, -(f.x - x) * sn + (f.y - y) * c
    if flat:
        d = np.hypot(np.maximum(np.abs(u) - 1.5 * s, 0), v); f.put((d < 2.9 * s) & (d > 0.35 * s), INK); m = (d < 2.1 * s) & (d > 1.0 * s); f.put(m, col or MID); f.put(m & (f.x - x + f.y - y < -0.8 * s), LIT if not col else HEAT[3])
    else:
        f.put((np.abs(u) < 3.3 * s) & (np.abs(v) < 1.7 * s), INK); m = (np.abs(u) < 2.5 * s) & (np.abs(v) < 0.8 * s); f.put(m, col or DARK); f.put(m & (v < 0) if abs(c) > abs(sn) else m & (u * 0 + f.x - x < 0), LIT if not col else HEAT[2])


def chain(f, pts, s=1.0, gone=None, hot=0.0, first=0):
    """Links laid along pts (n, 2). gone(i, n) -> True leaves a link out; hot 0..1 of its start glows."""
    pts = np.asarray(pts, float); far = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; n = int(far[-1] / (4.0 * s))
    P2 = [(np.interp((i + 0.5) * 4.0 * s, far, pts[:, 0]), np.interp((i + 0.5) * 4.0 * s, far, pts[:, 1])) for i in range(n)]
    for flat in (0, 1):
        for i in range(n):
            if (i + first) % 2 != flat or (gone and gone(i, n)): continue
            a, b = P2[max(0, i - 1)], P2[min(n - 1, i + 1)]; q = i / max(1, n); link(f, *P2[i], math.atan2(b[1] - a[1], b[0] - a[0]), flat, s, (HEAT[1] if q < 0.6 * hot else HEAT[0]) if q < hot else None)
    return P2


def flakes(r, n, at_, spread, way, v, t0=(0.0, 0.05), life=(0.2, 0.55), g=210.0):
    return [(at_[0] + r.uniform(*spread[0]), at_[1] + r.uniform(*spread[1]), math.radians(r.uniform(*way)), r.uniform(*v), r.uniform(*t0), r.uniform(*life), int(r.integers(0, 3)), r.uniform(7, 17), g * r.uniform(0.6, 1.2)) for _ in range(n)]


def shed(f, fl, t, floor=1e9):
    for x0, y0, a, v, t0, life, c, w, g in fl:
        u = t - t0
        if 0 <= u <= life: x, y = x0 + v * u * math.cos(a) * (1 - 0.6 * u) + 1.3 * math.sin(w * u), min(floor, y0 - v * u * math.sin(a) * (1 - 0.6 * u) + g * u * u / 2); f.put((np.abs(f.x - x) < (1.1 if abs(math.sin(w * u + c)) > 0.5 else 0.6)) & (np.abs(f.y - y) < 0.6), RUST[c])


SHEETS = []


def sheet(fn): SHEETS.append(fn); return fn


def wake(name, clip_id, edges, t0, t1, size, seed, own=0.16, drops=26, wid=2.0, hot=0.55):
    """edges: [((point, inner, side), width factor, share of `own`)]: one strand each, the first is the edge itself and carries the heat."""
    W, H, PX, PY = size; clip = rig["anims"][clip_id]; r = np.random.default_rng(seed); grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); tm = np.linspace(t0, t1, 150); poses = [pose_at(clip, clip["hit"] + t) for t in tm]
    S = [(np.array([at(p, *e) for p in poses]) + (PX, PY), w, o, h) for e, w, o, h in edges]; D = Drops(); fr = []
    for _ in range(drops):
        i = int(r.integers(30, 149)); q = S[int(r.integers(0, len(S)))][0]; v = (q[i] - q[i - 4]) / (tm[i] - tm[i - 4]); D.add(*q[i], v[0] * 0.05 + r.uniform(-14, 14), min(20.0, v[1] * 0.04) + r.uniform(-20, 20), tm[i] + r.uniform(0.0, 0.07), r.uniform(0.22, 0.46), r.uniform(0.7, 1.3))
    for k in range(int((0.1 + t1 + own + 0.32) * 60)):
        now = -0.1 + k / 60; f = Frame(W, H)
        for Q, w, o, glow in S[::-1]:
            m = (tm <= now) & (tm > now - own * o)
            if m.sum() < 4: continue
            age = (now - tm[m]) / (own * o); n = np.arange(m.sum()); wd = np.maximum(0.45, wid * w * (1 - age) ** 0.6 * np.minimum(1, (n + 2) / 12)); eat = 0.05 + 0.7 * age ** 1.3; gk.strand(f, Q[m], wd, 1, grain, eat)
            if glow:
                for lim, col, z in ((hot * 1.35, HEAT[0], 0.75), (hot, HEAT[1], 0.6), (hot * 0.62, HEAT[2], 0.45), (hot * 0.3, HEAT[3], 0.3)):
                    g = age < lim
                    if g.sum() > 2: band(f, Q[m][g], np.maximum(0.4, wd[g] * z), col, grain, eat[g] + 0.12)
        D.draw(f, now, PY); f.put(f.y > PY + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, 60.0, (PX, PY))


def blade(w=1.0): return [(("tip", 1.0, 0), 1.0 * w, 1.0, True), (("tip", 0.82, 0), 0.75 * w, 0.72, False), (("tip", 0.6, 0), 0.5 * w, 0.55, False)]
BIG = (150, 126, 88.0, 116.0)
@sheet
def cleave_arc(): wake("cleave_arc", "atk_cleave", blade(1.15), -0.11, 0.005, BIG, 5, 0.17, 34, 2.2)
@sheet
def rip_arc(): wake("rip_arc", "atk_ripper_2", blade(), -0.085, 0.075, BIG, 11, 0.17, 30, 2.1)
@sheet
def fall_arc(): wake("fall_arc", "atk_ripper_3", blade(1.1), -0.1, 0.005, BIG, 13, 0.17, 32, 2.2)
@sheet
def claw_rake(): wake("claw_rake", "atk_claw", [(("claw", 1.1, o), 0.62, z, True) for o, z in ((-30, 0.8), (-10, 1.0), (10, 0.95), (30, 0.75))], -0.075, 0.03, BIG, 9, 0.14, 16, 2.0, 0.4)
@sheet
def horn_arc(): wake("horn_arc", "atk_horn", [(("horn", 1.06, -14), 0.8, 1.0, True), (("horn", 1.0, 14), 0.6, 0.75, False)], -0.03, 0.12, BIG, 17, 0.15, 14, 1.8, 0.35)


@sheet
def cleave_burst():
    r = np.random.default_rng(21); W, H, cx, gy = 132, 84, 62.0, 74.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); D = Drops(); fr = []
    seam = [(-44, 1.4), (-34, -0.6), (-25, 1.2), (-15, -0.8), (-7, 0.9), (0, 0), (8, 1.1), (17, -0.6), (27, 0.8)]; stones = Chips(r, 30, (cx, gy - 2), (35, 150), (70, 230), (0.6, 2.6), g=560.0, ground=gy + 2, life=(0.35, 0.8))
    puffs = [(cx + x, gy - 1, x * 0.7, -r.uniform(3, 14), r.uniform(3, 7), r.uniform(0, 0.06), r.uniform(0.35, 0.7)) for x in r.uniform(-34, 26, 24)]
    keys = [(-27, -112, 24, 1.15, 0.05), (-8, -78, 30, 1.35, 0.015), (13, -58, 21, 1.05, 0.04)]                             # x, way, length, size, delay: driven up out of the seam, bit first
    for _ in range(34): a = math.radians(r.uniform(35, 145)); v = r.uniform(70, 200); D.add(cx + r.uniform(-22, 14), gy, v * math.cos(a), -v * math.sin(a), r.uniform(0, 0.04), r.uniform(0.3, 0.6), r.uniform(0.7, 1.4))
    fl = flakes(r, 60, (cx - 6, gy), ((-24, 24), (-26, -2)), (0, 180), (3, 26), (0.34, 0.5), (0.2, 0.4))
    for k in range(56):
        f, t = Frame(W, H), k / 60; run = min(1.0, (t + 0.02) / 0.07); eat = max(0.0, (t - 0.36) / 0.24) ** 1.2; cool = t / 0.62
        for (x0, y0), (x1, y1) in zip(seam, seam[1:]):
            if max(abs(x0), abs(x1)) > 46 * run or cool > 1.25: continue
            w = 3.2 * (1 - abs(x0 + x1) / 110) * min(1.0, 2.4 - 1.9 * cool); f.line(cx + x0, gy + y0, cx + x1, gy + y1, w + 1.8, w + 1.6, INK); f.line(cx + x0, gy + y0, cx + x1, gy + y1, w, w * 0.9, heat_of(0.35 + 0.45 * cool)); cool < 0.6 and f.line(cx + x0, gy + y0, cx + x1, gy + y1, 0.5 * w, 0.4 * w, heat_of(0.1 + 0.6 * cool))
        if eat < 1:
            for x, a, L, s, late in keys:
                q = min(1.0, max(0.0, (t - late) / 0.07)); q = 1 - (1 - q) ** 2.4
                if q > 0.05: c, sn = math.cos(math.radians(a)), math.sin(math.radians(a)); out = L * q * 0.86; key(f, cx + x + c * (out - L), gy + sn * (out - L), a, L, s, max(0.0, 0.85 - 1.7 * t), eat, grain, 0.0, f.y < gy + 0.5)
        dust(f, puffs, t, grain, 0.1); stones.draw(f, t); D.draw(f, t, gy + 1); shed(f, fl, t, gy + 1); f.put(f.y > gy + 4, (0, 0, 0), 0); fr.append(f)
    save(OUT, "cleave_burst", fr, 60.0, (cx, gy))


@sheet
def claw_out():
    r = np.random.default_rng(33); W, H, cx, cy = 60, 74, 32.0, 28.0; D = Drops(); fr = []; M = []
    for i in range(4):
        x0 = -11 + i * 6.6; N = 20; u = np.linspace(0, 1, N); pts = np.stack([cx + x0 + 5 - 9 * u + 4 * u * u, cy - 17 + (2, 0, 1, 4)[i] + (28, 33, 31, 25)[i] * u], 1); pts[:, 0] += np.convolve(r.uniform(-1.4, 1.4, N + 2), (0.25, 0.5, 0.25), "valid"); M.append((pts, (1.5, 2.0, 1.9, 1.4)[i] * np.sin(np.pi * np.clip(u + 0.05, 0, 0.97) ** 0.8) * r.uniform(0.7, 1.25, N)))
        for _ in range(6): j = int(r.integers(4, N)); D.add(*pts[j], r.uniform(-9, 5), r.uniform(0, 20), 0.03 + r.uniform(0, 0.16), r.uniform(0.25, 0.42), r.uniform(0.7, 1.2))
    for k in range(34):
        f, t = Frame(W, H), k / 60; c = max(0.0, (t - 0.2) / 0.26)
        for i, (pts, w) in enumerate(M):
            n = int(len(pts) * min(1.0, (t + 0.02) / 0.05)); lo = int(0.8 * c * len(pts))
            for g, col in ((1.0, INK), (0.0, heat_of(0.35 + 1.1 * t)), (-0.65, heat_of(0.05 + 1.4 * t)), (-1.25, INK)):
                for j in range(lo, n - 1):
                    a, b = w[j] * (1 - 0.7 * c) + g, w[j + 1] * (1 - 0.7 * c) + g
                    if max(a, b) > 0.2: f.line(*pts[j], *pts[j + 1], max(0.8, 2 * a), max(0.8, 2 * b), col)
        D.draw(f, t, cy + 34); fr.append(f)
    save(OUT, "claw_out", fr, 60.0, (cx, cy))


@sheet
def chain_out():
    r = np.random.default_rng(35); W, H, cx, gy = 84, 118, 42.0, 106.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); fr = []; stones = Chips(r, 18, (cx + 6, gy - 1), (45, 135), (60, 190), (0.5, 2.0), g=560.0, ground=gy + 2, life=(0.3, 0.6)); D = Drops()
    for _ in range(16): D.add(cx + r.uniform(-8, 12), gy - r.uniform(4, 60), r.uniform(-40, 30), r.uniform(-60, 10), r.uniform(0.02, 0.14), r.uniform(0.25, 0.45), r.uniform(0.7, 1.2))
    fly = [(r.uniform(-70, 50), r.uniform(-150, -20), r.uniform(-13, 13), r.uniform(0.25, 0.42)) for _ in range(40)]; fl = flakes(r, 40, (cx, gy), ((-10, 12), (-80, -4)), (0, 360), (4, 30), (0.12, 0.3), (0.2, 0.4))
    for k in range(40):
        f, t = Frame(W, H), k / 60; up = 92 * (1 - (1 - min(1.0, (t + 0.03) / 0.09)) ** 2); u = np.linspace(0, 1, 30); pts = np.stack([cx + 12 - 22 * u + 5 * np.sin(5 * u - 26 * t) * (1 - 0.4 * u), gy + 2 - up * u], 1); snap = 0.11
        if t < snap: chain(f, pts, 1.0, hot=max(0.0, 0.9 - 6 * t))
        else:
            v = t - snap; far = up / 4.0
            for i in range(int(far)):
                vx, vy, w, life = fly[i]
                if v < life: x, y = np.interp(i / far, u, pts[:, 0]) + vx * v, gy - up * i / far + vy * v + 230 * v * v; y < gy and link(f, x, y, 1.6 + w * v, (i + int(w * v / 1.6)) % 2, 1.0)
        dust(f, [(cx + 10 + x, gy - 1, x, -9, 4.5, 0.0, 0.4) for x in (-12, -4, 5, 13)], t, grain, 0.1); stones.draw(f, t); D.draw(f, t, gy + 1); shed(f, fl, t, gy + 1); f.put(f.y > gy + 3, (0, 0, 0), 0); fr.append(f)
    save(OUT, "chain_out", fr, 60.0, (cx, gy))


@sheet
def lunge_pierce():
    r = np.random.default_rng(37); W, H, cx, cy = 118, 48, 26.0, 24.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); D = Drops(); fr = []
    for _ in range(30): x = r.uniform(4, 74); D.add(cx + x, cy + r.uniform(-1.5, 1.5), r.uniform(-30, 0), r.uniform(-18, 12), -0.06 + 0.05 * (1 - x / 74) + r.uniform(0, 0.08), r.uniform(0.2, 0.4), r.uniform(0.7, 1.2))
    fl = flakes(r, 34, (cx, cy), ((0, 70), (-3, 3)), (0, 360), (4, 30), (0.0, 0.1), (0.2, 0.42))
    for k in range(34):
        f, t = Frame(W, H), (k - 6) / 60
        for dy, L, w, late, glow in ((-4.6, 46, 0.8, 0.014, 0), (4.2, 60, 0.9, 0.008, 0), (0.0, 84, 2.1, 0.0, 1)):
            q = min(1.0, max(0.0, (t + 0.07 - late) / 0.07)); head = cx + abs(dy) * 1.3 + 72 * (1 - q) ** 1.5; tail = cx + L - max(0.0, t - 0.02) * 190
            if q <= 0 or tail - head < 4: continue
            u = np.linspace(0, 1, 50); pts = np.stack([head + (tail - head) * u, cy + dy * (1 - 0.4 * u) + 0.6 * np.sin(8 * u + dy)], 1); wd = np.maximum(0.45, w * (1 - u) ** 0.4); eat = 0.06 + max(0.0, t) * 2.6 + 0.3 * u; gk.strand(f, pts, wd, 1, grain, eat)
            if glow:
                for lim, col, z in ((0.75, HEAT[0], 0.75), (0.55, HEAT[1], 0.6), (0.34, HEAT[2], 0.45), (0.16, HEAT[3], 0.35)):
                    g = u < lim * max(0.0, 1 - max(0.0, t) * 4.5)
                    if g.sum() > 2: band(f, pts[g], np.maximum(0.4, wd[g] * z), col, grain, eat[g] + 0.1)
        D.draw(f, t); shed(f, fl, t); fr.append(f)
    save(OUT, "lunge_pierce", fr, 60.0, (cx, cy))


@sheet
def great_key():
    """It goes in with the blow, is held for a beat, turns half round, and rusts through."""
    r = np.random.default_rng(39); W, H, cx, cy = 132, 76, 68.0, 32.0; grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2); A, B = [], []; D = Drops(); E = Drops()
    for _ in range(16): D.add(cx - r.uniform(20, 38), cy + r.uniform(-2, 5), r.uniform(-60, 10), r.uniform(-60, 0), r.uniform(0.0, 0.05), r.uniform(0.25, 0.45), r.uniform(0.8, 1.4))
    for _ in range(18): a = math.radians(r.uniform(90, 270)); D.add(cx - 36, cy, 110 * math.cos(a) * r.uniform(0.4, 1), 90 * math.sin(a) * r.uniform(0.4, 1), 0.2 + r.uniform(0, 0.02), r.uniform(0.18, 0.34), r.uniform(0.7, 1.2))
    fb = flakes(r, 60, (cx, cy), ((-44, -6), (-4, 8)), (0, 360), (3, 24), (0.32, 0.46), (0.2, 0.42)); ff = flakes(r, 50, (cx, cy), ((4, 40), (-7, 7)), (0, 360), (3, 24), (0.32, 0.46), (0.2, 0.42))
    for k in range(52):
        t = k / 60; f, b = Frame(W, H), Frame(W, H); q = 1 - (1 - min(1.0, (t + 0.03) / 0.06)) ** 2; turn = min(1.0, max(0.0, (t - 0.14) / 0.08)); roll = math.pi * turn * turn * (3 - 2 * turn); eat = max(0.0, (t - 0.32) / 0.22) ** 1.2; jolt = 1.4 * math.sin(t * 120) * math.exp(-max(0.0, t - 0.2) / 0.03) if t > 0.2 else 0.0
        x = cx + 27 + 26 * (1 - q); heat = max(0.0, 0.75 - 1.7 * t) if t < 0.2 else max(0.0, 0.7 - 3.0 * (t - 0.2))
        if eat < 1: key(b, x, cy + jolt, 180, 66, 1.75, heat, eat, grain, roll, b.x < cx - 2); key(f, x, cy + jolt, 180, 66, 1.75, 0.0, eat, grain, roll, f.x > cx + 4)
        D.draw(b, t, cy + 38); shed(b, fb, t, cy + 38); shed(f, ff, t, cy + 38); A.append(f); B.append(b)
    save(OUT, "key_front", A, 60.0, (cx, cy)); save(OUT, "key_back", B, 60.0, (cx, cy))


@sheet
def horn_out():
    r = np.random.default_rng(41); W, H, cx, cy = 104, 104, 70.0, 66.0; grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2); D = Drops(); fr = []
    for _ in range(24): a = math.radians(r.uniform(105, 200)); v = r.uniform(60, 190); D.add(cx - 8, cy - 4, v * math.cos(a), -v * math.sin(a), r.uniform(0, 0.03), r.uniform(0.25, 0.5), r.uniform(0.7, 1.3))
    K3 = [(152, 150, 20, 1.0, 9.0, 0.0), (122, 175, 24, 1.15, -7.0, 0.012), (96, 140, 17, 0.9, 11.0, 0.02)]; fl = flakes(r, 40, (cx, cy), ((-52, -4), (-46, 4)), (0, 360), (3, 20), (0.26, 0.42), (0.2, 0.36))
    for k in range(44):
        f, t = Frame(W, H), k / 60
        for a, v, L, s, w, late in K3:
            u = t - late; eat = max(0.0, (t - 0.3) / 0.22)
            if u < 0 or eat >= 1: continue
            q = math.radians(a); d = 6 + v * u * (1 - 0.75 * u); x, y = cx + d * math.cos(q), cy - d * math.sin(q) + 150 * u * u; g = -a + math.degrees(w * u); mx, my = math.cos(math.radians(g)), math.sin(math.radians(g)); key(f, x - mx * L * 0.45, y - my * L * 0.45, g, L, s, max(0.0, 0.8 - 2.6 * u), eat, grain, 3 * u)
        D.draw(f, t); shed(f, fl, t); fr.append(f)
    save(OUT, "horn_out", fr, 60.0, (cx, cy))


@sheet
def stomp_quake():
    r = np.random.default_rng(44); W, H, cx, gy = 144, 70, 72.0, 56.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); D = Drops(); fr = []; cr = []
    for a in (10, 48, 96, 140, 176, 208, 250, 300, 338):
        q = math.radians(a + r.uniform(-6, 6)); x = y = 0.0; p = [(0.0, 0.0)]
        for _ in range(int(r.integers(4, 6))): q += r.uniform(-0.45, 0.45); L = r.uniform(8, 14); x, y = x + L * math.cos(q), y + L * math.sin(q) * 0.24; p.append((x, y))
        cr.append(p)
    stones = Chips(r, 46, (cx, gy - 2), (25, 155), (60, 210), (0.6, 2.8), g=520.0, ground=gy + 3, life=(0.35, 0.85)); stones.p = [(cx + r.uniform(-34, 34), *q[1:]) for q in stones.p]; puffs = [(cx + x, gy + r.uniform(-1, 6), x * 0.8, -r.uniform(3, 12), r.uniform(3, 7.5), r.uniform(0, 0.08), r.uniform(0.4, 0.75)) for x in r.uniform(-44, 44, 34)]
    for _ in range(30): a = math.radians(r.uniform(30, 150)); v = r.uniform(60, 190); D.add(cx + r.uniform(-30, 30), gy, v * math.cos(a), -v * math.sin(a), r.uniform(0, 0.05), r.uniform(0.3, 0.6), r.uniform(0.7, 1.3))
    for k in range(56):
        f, t = Frame(W, H), k / 60; grow = min(1.0, (t + 0.02) / 0.09); cool = t / 0.6
        for p in cr:
            n = grow * (len(p) - 1)
            for i in range(len(p) - 1):
                if i >= n or cool > 1.3: break
                u = min(1.0, n - i); (x0, y0), (x1, y1) = p[i], p[i + 1]; w = (2.8 - 0.4 * i) * min(1.0, 2.4 - 1.8 * cool); q = (cx + x0, gy + y0, cx + x0 + (x1 - x0) * u, gy + y0 + (y1 - y0) * u); f.line(*q, w + 1.6, w + 1.2, INK); f.line(*q, w, 0.8 * w, heat_of(0.32 + 0.08 * i + 0.4 * cool)); cool + 0.1 * i < 0.45 and f.line(*q, 0.45 * w, 0.4 * w, heat_of(0.06 + 0.1 * i + 0.7 * cool))
        dust(f, puffs, t, grain, 0.12); stones.draw(f, t); D.draw(f, t, gy + 2); f.put(f.y > gy + 12, (0, 0, 0), 0); fr.append(f)
    save(OUT, "stomp_quake", fr, 60.0, (cx, gy))


def coil(t, side, far, tall, seed):
    """A chain out of the floor at `far` cells beside him: it shoots up, bends over him and is pulled tight."""
    u = np.linspace(0, 1, 40); up = 1 - (1 - min(1.0, max(0.0, (t + 0.02) / 0.1))) ** 2; pull = min(1.0, max(0.0, (t - 0.07) / 0.07)); pull = pull * pull * (3 - 2 * pull); sway = 3.0 * np.sin(6 * u - 30 * t + seed) * (1 - pull)
    x0 = side * far * (1 - 0.0 * u) - side * (far * 0.35 * np.sin(np.pi * u / 2)) + sway; y0 = -tall * up * u; x1 = side * far * (1 - 2 * u); y1 = -(tall * 0.62) * np.minimum(1.0, 1.25 * np.sin(np.pi * np.clip(0.06 + 0.8 * u, 0, 1)))
    return np.stack([x0 + (x1 - x0) * pull, y0 + (y1 - y0) * pull], 1)


@sheet
def stomp_chains():
    W, H, cx, gy = 110, 92, 55.0, 80.0; r = np.random.default_rng(47); grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); gone = r.uniform(0, 1, 64)
    for name, set_, low in (("stomp_back", ((-1, 34, 66, 1), (1, 30, 74, 4), (-1, 15, 80, 2)), 0.0), ("stomp_front", ((1, 26, 50, 3), (-1, 28, 62, 6)), 4.0)):
        fr = []; D = Drops(); fl = flakes(r, 70, (cx, gy), ((-32, 32), (-58, -2)), (0, 360), (3, 22), (0.26, 0.46), (0.2, 0.4)); st = Chips(r, 16, (cx, gy + low), (50, 130), (40, 150), (0.5, 1.8), g=560.0, ground=gy + low + 2, life=(0.3, 0.55)); st.p = [(cx + set_[i % len(set_)][0] * set_[i % len(set_)][1] + r.uniform(-3, 3), *q[1:]) for i, q in enumerate(st.p)]
        for i in range(18): s, x, *_ = set_[i % len(set_)]; D.add(cx + s * x + r.uniform(-2, 2), gy + low, r.uniform(-40, 40), -r.uniform(60, 170), r.uniform(0, 0.04), r.uniform(0.28, 0.5), r.uniform(0.7, 1.2))
        for k in range(48):
            f, t = Frame(W, H), k / 60; eat = max(0.0, (t - 0.26) / 0.24)
            for s, x, tall, sd in set_:
                pts = coil(t, s, x, tall, sd) + (cx, gy + low); ln = np.hypot(*np.diff(pts, axis=0).T).sum()
                if ln > 5: chain(f, pts, 1.0, (lambda i, n, o=sd: gone[(i * 7 + o * 11) % 64] < eat * 1.1), max(0.0, 0.6 - 4 * t)); f.line(cx + s * x - 3, gy + low + 1, cx + s * x + 3.5, gy + low + 1, 1.8, 1.0, INK)
            st.draw(f, t); D.draw(f, t, gy + low + 1); shed(f, fl, t, gy + low + 1); f.put(f.y > gy + low + 3, (0, 0, 0), 0); fr.append(f)
        save(OUT, name, fr, 60.0, (cx, gy))


def lock(f, x, y, a, s=1.0):
    c, sn = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * sn, -(f.x - x) * sn + (f.y - y) * c; d = np.hypot(np.maximum(u - 3 * s, 0), v); f.put((u > 2.5 * s) & (d < 4.2 * s) & (d > 1.6 * s), INK); f.put((u > 3 * s) & (d < 3.4 * s) & (d > 2.4 * s), MID)
    f.put((np.abs(u + 1.5 * s) < 5.2 * s) & (np.abs(v) < 5 * s), INK); m = (np.abs(u + 1.5 * s) < 4.3 * s) & (np.abs(v) < 4.1 * s); f.put(m, MID); f.put(m & (f.y - y + f.x - x < -2.5 * s), LIT); f.put(m & (f.y - y + f.x - x > 4 * s), DARK); f.put((np.hypot(u + 0.6 * s, v) < 1.2 * s) | ((u < 0) & (u > -4 * s) & (np.abs(v) < 0.7 * s)), INK)


@sheet
def tail_chain():
    fr = []; W, H, cx, cy = 92, 34, 12.0, 17.0
    for k in range(12):
        f = Frame(W, H); q = k / 12 * 2 * math.pi; u = np.linspace(0, 1, 40); pts = np.stack([cx + 5 + 72 * u, cy + 6.5 * u ** 0.8 * np.sin(7.5 * u - q)], 1); chain(f, pts, 1.0, hot=0.3); lock(f, cx, cy, 0.25 * math.sin(q), 0.95)
        for i in range(3): y = cy + (-9, 3, 10)[i]; x = cx + 14 + 9 * i + (k * 5 + i * 7) % 12; f.line(x, y, x + 20 - 4 * i, y, 1.0, 0.5, DARK)
        fr.append(f)
    save(OUT, "tail_chain", fr, 60.0, (cx, cy), True)


@sheet
def chain_lash():
    r = np.random.default_rng(49); W, H, cx, cy = 92, 70, 48.0, 30.0; gone = r.uniform(0, 1, 64); fr = []; D = Drops(); fl = flakes(r, 60, (cx, cy), ((-18, 30), (-14, 14)), (0, 360), (4, 30), (0.16, 0.34), (0.2, 0.4))
    for _ in range(14): a = math.radians(r.uniform(100, 260)); D.add(cx - 10, cy, 130 * math.cos(a) * r.uniform(0.3, 1), 90 * math.sin(a) * r.uniform(0.3, 1), r.uniform(0, 0.04), r.uniform(0.22, 0.4), r.uniform(0.7, 1.2))
    for k in range(38):
        f, t = Frame(W, H), k / 60; q = min(1.0, (t + 0.03) / 0.07); eat = max(0.0, (t - 0.16) / 0.24); slack = 5 * max(0.0, t - 0.1) * 6
        if eat < 1:
            for j, (y0, y1) in enumerate(((-9, -3), (-1, 5), (7, 11))):
                n = min(1.0, max(0.0, q * 3 - j))
                if n > 0.1: u = np.linspace(0, n, 24); chain(f, np.stack([cx + 15 - 31 * u + 2 * np.sin(np.pi * u), cy + y0 + (y1 - y0) * u + 4.5 * np.sin(np.pi * u) + slack * u * u * 0.3], 1), 1.0, lambda i, m, o=j: gone[(i * 7 + o * 13) % 64] < eat * 1.1)
            u = np.linspace(0, 1, 20); chain(f, np.stack([cx + 15 + 28 * u, cy - 9 + 3 * u + (3 + slack * 2.2) * np.sin(np.pi * u * 0.9)], 1), 1.0, lambda i, m: gone[(i * 5 + 3) % 64] < eat * 1.6); lock(f, cx - 13, cy + 13 + slack * 0.4, 0.4 - t, 0.9) if eat < 0.7 else None
        D.draw(f, t, cy + 36); shed(f, fl, t, cy + 36); fr.append(f)
    save(OUT, "chain_lash", fr, 60.0, (cx, cy))


@sheet
def howl_breath():
    r = np.random.default_rng(51); W, H, cx, cy = 92, 74, 84.0, 34.0; grain = 0.6 * lattice(r, H, W, 3.0) + 0.4 * lattice(r, H, W, 1.2); fr = []; D = Drops(); ways = [(a, r.uniform(0.7, 1.1), r.uniform(0, 6)) for a in (152, 163, 172, 181, 190, 200, 211)]
    for _ in range(40): a = math.radians(r.uniform(150, 212)); v = r.uniform(110, 260); D.add(cx - 6, cy, v * math.cos(a), v * math.sin(a), r.uniform(0, 0.5), r.uniform(0.16, 0.34), r.uniform(0.6, 1.1))
    for k in range(44):
        f, t = Frame(W, H), k / 60; g = min(1.0, t / 0.05) * (1 - max(0.0, t - 0.5) / 0.22)
        for a, z, ph in ways:
            L = 66 * z * g * (0.8 + 0.2 * math.sin(k * 1.7 + ph)); u = np.linspace(0, 1, 26); q = np.radians(a + 5 * np.sin(6 * u - k * 0.7 + ph)); s0 = 4 + 7 * ((k * 0.37 + ph) % 1)
            if L > s0 + 6: d = s0 + (L - s0) * u; pts = np.stack([cx + d * np.cos(q), cy + d * np.sin(q)], 1); wd = np.maximum(0.45, 1.9 * z * (1 - u) ** 0.6); gk.strand(f, pts, wd, 1, grain, 0.12 + 0.55 * u); h = u < 0.42; band(f, pts[h], np.maximum(0.4, 0.6 * wd[h]), HEAT[1], grain, 0.25); h = u < 0.2; band(f, pts[h], np.maximum(0.4, 0.5 * wd[h]), HEAT[2], grain, 0.25)
        D.draw(f, t, g=90.0); fr.append(f)
    save(OUT, "howl_breath", fr, 60.0, (cx, cy))


@sheet
def howl_storm():
    """One wave of what the voice tears loose, drawn flying left; three of them follow one another. It comes out of him small in number and close together and spreads as it goes."""
    r = np.random.default_rng(53); W, H, cx, cy = 148, 112, 54.0, 56.0; grain = 0.6 * lattice(r, H, W, 3.4) + 0.4 * lattice(r, H, W, 1.3); fr = []
    th = [(r.uniform(-34, 60), r.uniform(-1, 1), i % 5, r.uniform(0, 6), r.uniform(-16, 16), r.uniform(0.7, 1.05)) for i in range(12)]; fl = [(r.uniform(-40, 78), r.uniform(-1, 1), r.uniform(3, 11), int(r.integers(0, 3)), r.uniform(0, 30)) for _ in range(60)]; st = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(20, 44)) for _ in range(13)]
    for k in range(34):
        f, t = Frame(W, H), k / 60; open_ = 0.22 + 0.78 * min(1.0, t / 0.34); out = max(0.0, (t - 0.36) / 0.2); hh = 44 * open_
        for y, p, L in st:
            u = np.linspace(0, 1, 18); x0 = cx - 30 + 90 * ((p - k * 0.021) % 1)
            if x0 - cx + L > 330 * t: continue
            pts = np.stack([x0 + L * u, cy + y * hh + 2 * np.sin(5 * u + k * 0.4 + p * 9)], 1); band(f, pts, np.maximum(0.45, 0.8 * (1 - u) ** 0.5), DARK if L < 34 else INK, grain, 0.3 + 0.3 * u + out)
        for x, y, L, c, ph in fl:
            if ((ph * 7) % 1) < out: continue
            if x * (0.5 + 0.5 * open_) + 4 > 330 * t: continue                      # not out of his mouth yet
            X, Y = cx + x * (0.5 + 0.5 * open_) - 26 * out, cy + y * hh + 1.6 * math.sin(k * 0.5 + ph); f.line(X, Y, X + L * 0.5, Y, 1.2, 0.6, RUST[c])
        for x, y, kind, a, w, s in th:
            if out and ((a * 5) % 1) < out: continue
            if x * (0.45 + 0.55 * open_) + 9 > 330 * t: continue
            X, Y = cx + x * (0.45 + 0.55 * open_) - 30 * out, cy + y * hh * 0.86 + 2 * math.sin(k * 0.3 + a); g = a + w * t
            if kind in (0, 2, 3): L = 19 * s; key(f, X - math.cos(g) * L * 0.45, Y - math.sin(g) * L * 0.45, math.degrees(g), L, 1.05 * s, max(0.0, 0.5 - 1.6 * t), 0.0, grain, 0.5 * math.sin(5 * t + a))
            elif kind == 4: chain(f, [(X + i * 3.6 * math.cos(g + 0.3 * i), Y + i * 3.6 * math.sin(g + 0.3 * i)) for i in range(5)], 0.95 * s)
            else: link(f, X, Y, g, int(g) % 2, 0.95 * s)
        fr.append(f)
    save(OUT, "howl_storm", fr, 60.0, (cx, cy))


@sheet
def howl_gust():
    r = np.random.default_rng(55); W, H, cx, gy = 156, 46, 146.0, 40.0; grain = 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2); V = 146 / 0.42; fr = []
    puffs = [(cx - d, gy - r.uniform(0, 3), -r.uniform(8, 26), -r.uniform(3, 14), r.uniform(2.5, 6.5), d / V + r.uniform(0, 0.07), r.uniform(0.3, 0.5)) for d in r.uniform(0, 138, 60)]; fl = [(cx - d, gy - 2, math.radians(r.uniform(110, 175)), r.uniform(40, 120), d / V, r.uniform(0.25, 0.5), int(r.integers(0, 3)), r.uniform(7, 17), 240.0) for d in r.uniform(0, 132, 60)]
    for k in range(48): f, t = Frame(W, H), k / 60; dust(f, puffs, t, grain, 0.06); shed(f, fl, t, gy); f.put(f.y > gy + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, "howl_gust", fr, 60.0, (cx, gy))


if __name__ == "__main__":
    from multiprocessing import Pool
    todo = [i for i, s in enumerate(SHEETS) if not ONLY or s.__name__ in ONLY]
    with Pool(6) as p: [q.get() for q in [p.apply_async(SHEETS[i]) for i in todo]]
