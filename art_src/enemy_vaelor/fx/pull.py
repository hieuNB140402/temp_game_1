"""Vaelor's attacks as the pull of the Rift (Task 20.182): python -I pull.py <rig dir> <out dir> [names]    then pack.py. 60 fps, 1 px = 4.96 pt (lava_drag alone keeps the rig's 3.31).
The Rift has soaked into his blade and it grows heavier with every swing. So: the sword's way is a thin black tear that closes behind it, and the floor comes after it: slabs, chips and dust are dragged
along, let go and fall. A blow draws everything into one point of the hero, then lets it burst. No fire, no smooth crescent, no ring. Greys of the floor, black, one cold pale rim.
  gravity_arc, rain_rise, rain_fall, rain_claw   the wakes, on the way the edge really goes (run again after changing a clip). Pivot = the rig point "base"; frame 0 is 0.12 s before the blow.
  slab_rip_back, slab_rip_front   the paving torn up after the sword; it hangs, then falls. Pivot = the floor.       crush_s, crush_l   ("on" HIT) drawn in for 0.06 s, then out. Pivot = the hero's chest.
  claw_shut (HIT)   four tears that pull shut.      void_pierce   the thrust's way, 0.05 s before the blow.      void_out (HIT, behind)   what it drags out of his back.
  stab_crack   the point in the floor.      lava_drag   the point trailing as he walks (loop).
  abyssal_fissure (its front: RUN cells/s, VaelorRiftFx.gd), abyssal_swell_<s|l>_<back|front> (the tell), abyssal_spike_<s|l>_<back|front> (from frame STRIKE * 60 on the stones go through him)
  roar_draw   the breath he takes: all that is loose comes to his mouth.    roar_ring_<m|l>_<back|front>   8 stages of 6 frames: a wall of blown dust and stones, not a ring.    roar_wake, roar_quake_<back|front>
  ash_ember_burst   the blast at his mouth, and on the hero as a wave lands."""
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
VOID, NIGHT, HAZE, RIM, COLD = (7, 5, 12), (30, 24, 42), (66, 58, 88), (136, 126, 164), (212, 206, 230)
INK, DARK, MID, LIT, PALE = (20, 19, 27), (50, 51, 62), (86, 89, 102), (128, 132, 143), (182, 184, 190)      # the floor he stands on
gk.INK, gk.DARK, gk.MID, gk.LIT, gk.PALE = INK, DARK, MID, LIT, PALE
gk.DUST = ((56, 56, 68), (88, 90, 102), (124, 127, 138))
RUN, STRIKE, TILT = 180.0, 0.25, 0.32
rig = json.loads((RIG / "rig.json").read_text()); P = {p["name"]: p for p in rig["parts"]}; K = rig["display"] / 4.96
SHEETS = []


def sheet(fn): SHEETS.append(fn); return fn


def pose_at(clip, t):
    out = {}
    for tr in clip["tracks"]:
        ks = tr["keys"]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); a, b = ks[j - 1], ks[j]; u = max(0.0, min(1.0, (t - a[0]) / max(1e-6, b[0] - a[0]))); out[tr["part"]] = tuple(a[i] + (b[i] - a[i]) * u for i in range(1, 5))
    return out


def world(pose, n):
    dx, dy, rot, sx = pose.get(n, (0.0, 0.0, 0.0, 1.0)); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    if n == "": return np.array([[c * sx, -s, dx], [s * sx, c, dy], [0, 0, 1]])
    par = P[n]["parent"]; px, py = P[par]["pivot"] if par else (0.0, 0.0); return world(pose, par) @ np.array([[c * sx, -s, P[n]["pivot"][0] - px + dx], [s * sx, c, P[n]["pivot"][1] - py + dy], [0, 0, 1]])


def at(pose, point, inner=1.0, side=0.0):
    n, loc = rig["fx_points"][point]; L = math.hypot(*loc); x, y, _ = world(pose, n) @ (loc[0] * inner - loc[1] / L * side, loc[1] * inner + loc[0] / L * side, 1); return (x - rig["ground"][0] - 10) * K, (y - rig["ground"][1] - 2) * K


def near(f, pts):
    d = np.hypot(f.x[..., None] - pts[:, 0], f.y[..., None] - pts[:, 1]); i = d.argmin(-1); return np.take_along_axis(d, i[..., None], -1)[..., 0], i


def tear(f, pts, wid, grain, fresh=None, rim=0.95):
    """A slit in the air along pts, half width wid: nothing in it, bent light on its lips; `fresh` (n, bool) is where the lips are still bright."""
    if len(pts) < 2: return
    d, i = near(f, pts); w = wid[i]; on = w > 0.12; f.put(on & (d <= w + rim) & (grain > 0.3), HAZE); f.put(on & (d <= w + rim) & (grain > 0.52), RIM)
    if fresh is not None: f.put(on & (d <= w + rim) & fresh[i] & (grain > 0.4), COLD)
    f.put(on & (d <= np.maximum(w, 0.5)), VOID)


def slab(f, x, y, w, h, a, part=None):
    """A paving slab, w x h half sizes, turned by a: a flat worn face, the thickness of it dark below, one corner broken off."""
    c, s = math.cos(a), math.sin(a); u, v = (f.x - x) * c + (f.y - y) * s, -(f.x - x) * s + (f.y - y) * c; ok = np.ones(f.x.shape, bool) if part is None else part; k = 0.35 * v                          # sheared: seen from above
    box = lambda g: (np.abs(u + k) < w + g) & (np.abs(v) < h + g) & ~((u + k > 0.45 * w + g) & (v < -0.3 * h - g)); f.put(ok & box(0.9), INK); m = ok & box(0.0); f.put(m, DARK); top = m & (v < 0.25 * h); f.put(top, LIT); f.put(top & (u + k > 0.1 * w), MID)
    f.put(top & (v < -0.55 * h) & (u + k < 0), PALE); f.put(m & (np.abs(u + 0.15 * w - 0.7 * v) < 0.55) & (v > -0.5 * h) & (v < 0.6 * h), INK)


def mote(f, x, y, vx, vy, col, k=0.02): f.line(x, y, x - vx * k, y - vy * k, 1.0, 0.6, col)


def noise(r, H, W): return 0.6 * lattice(r, H, W, 3.2) + 0.4 * lattice(r, H, W, 1.2)


def wake(name, clip_id, edges, t0, t1, size, seed, own=0.17, stones=16, wid=1.9, big=2.4):
    W, H, PX, PY = size; clip = rig["anims"][clip_id]; r = np.random.default_rng(seed); grain = noise(r, H, W); tm = np.linspace(t0, t1, 150); poses = [pose_at(clip, clip["hit"] + t) for t in tm]; fr = []; LEAD = 0.12
    S = [(np.array([at(p, *e) for p in poses]) + (PX, PY), w, o) for e, w, o in edges]; Q = S[0][0]; vel = np.gradient(Q, tm, axis=0); path = lambda t: np.array([np.interp(t, tm, Q[:, 0]), np.interp(t, tm, Q[:, 1])]); G = []
    for _ in range(stones):                                    # taken up from the floor or the air behind the edge, drawn along after it, let go
        ta = r.uniform(t0 + 0.012, t1 - 0.02); q = path(ta); a = r.uniform(0, 2 * math.pi); R = r.uniform(9, 24); s = q + (R * math.cos(a), R * math.sin(a)); s[1] = min(s[1], PY - 1); lag = r.uniform(0.012, 0.05); tr = min(t1, ta + r.uniform(0.05, 0.12)); i = int(np.searchsorted(tm, tr)); v = vel[min(149, i)] * r.uniform(0.08, 0.26)
        v = v * min(1.0, 170 / max(1e-6, float(np.hypot(*v)))); G.append((s, ta, lag, tr + lag, v + r.uniform(-20, 20, 2), r.uniform(-7.5, 7.5, 2), r.uniform(0.7, big), r.uniform(-14, 14), r.uniform(0, 6), r.uniform(0.2, 0.36)))
    puffs = [(*Q[i], vel[i][0] * 0.03, vel[i][1] * 0.03, r.uniform(1.8, 4.2), tm[i] + 0.015, r.uniform(0.18, 0.32)) for i in r.integers(20, 149, 20)]
    for k in range(int((LEAD + t1 + 0.42) * 60)):
        now = -LEAD + k / 60; f = Frame(W, H); dust(f, puffs, now, grain, 0.18)
        for pts, w, o in S[::-1]:
            m = (tm <= now) & (tm > now - own * o)
            if m.sum() < 4: continue
            age = (now - tm[m]) / (own * o); n = np.arange(m.sum()); tear(f, pts[m], wid * w * (1 - age) ** 0.7 * np.minimum(1, (n + 2) / 10), grain, age < 0.3)
        for s, ta, lag, tr, v, off, z, sp, a0, life in G:
            up = ta - 0.05
            if now < up or now > tr + life: continue
            if now < ta: u = ((now - up) / 0.05) ** 2; p = s + (path(ta - lag) + off - s) * u
            elif now < tr: p = path(now - lag) + off
            else: u = now - tr; p = path(tr - lag) + off + v * u + (0, 250 * u * u)
            if p[1] > PY - 1: p[1] = PY - 1
            if now > tr + 0.8 * life and k % 2: continue
            gk.block(f, *p, z, a0 + sp * now)
        f.put(f.y > PY + 1, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, 60.0, (PX, PY))


BLADE = [(("edge", 1.0, 0), 1.0, 1.0), (("edge", 0.8, 0), 0.5, 0.7)]
BIG = (150, 138, 88.0, 126.0)
@sheet
def gravity_arc(): wake("gravity_arc", "atk_cleave_1", BLADE, -0.075, 0.1, BIG, 5, 0.2, 30, 2.4, 3.2)
@sheet
def rain_rise(): wake("rain_rise", "atk_flurry_1", BLADE, -0.06, 0.06, BIG, 7, 0.16, 14)
@sheet
def rain_fall(): wake("rain_fall", "atk_flurry_2", BLADE, -0.07, 0.035, BIG, 9, 0.17, 16, 2.0)
@sheet
def rain_claw(): wake("rain_claw", "atk_flurry_3", [(("claw", q, o), w, l) for q, o, w, l in ((2.15, -16, 0.6, 1.0), (1.72, -4, 0.7, 0.95), (1.29, 6, 0.6, 0.85), (0.86, 16, 0.5, 0.75))], -0.06, 0.045, BIG, 13, 0.15, 9, 1.6, 1.7)


@sheet
def slab_rip():
    """Seven slabs follow the sword up, hang turning in what is left of its pull, and come down."""
    r = np.random.default_rng(21); W, H, cx, gy = 136, 104, 66.0, 92.0; grain = noise(r, H, W)
    SL = [(-41, 15, 5.4, 3.2, -0.5, 0.05, 1), (-25, 40, 7.2, 4.0, 0.6, 0.025, 0), (-8, 60, 6.0, 3.6, -0.7, 0.01, 0), (12, 51, 8.0, 4.4, 0.4, 0.0, 0), (31, 27, 7.0, 3.8, -0.55, 0.035, 1), (46, 13, 5.0, 3.0, 0.7, 0.055, 1)]
    A = {0: [], 1: []}; small = [(r.uniform(-48, 48), r.uniform(8, 74), r.uniform(0.7, 1.9), r.uniform(0, 0.07), r.uniform(-9, 9), r.uniform(0, 6), int(r.integers(0, 2))) for _ in range(44)]
    def lift(top, late, t, fall):
        u = max(0.0, t - late); up = top * (1 - math.exp(-u * 26)) + 3.0 * u; g = max(0.0, t - fall); return max(0.0, up - 330 * g * g)
    for k in range(60):
        t = k / 60
        for layer in (0, 1):
            f = Frame(W, H)
            for x, top, w, h, a, late, l in SL:
                if l != layer: continue
            open_ = min(1.0, (t + 0.02) / 0.08) * min(1.0, max(0.0, (0.9 - t) / 0.22)); e = np.hypot((f.x - cx - 2) / (47 * open_ + 0.01), (f.y - gy) / (6.0 * open_ + 0.01)) + 0.7 * (grain - 0.5); mine = f.y >= gy if layer else f.y < gy     # one ragged pit where they lay
            f.put(mine & (e < 1.12), HAZE); f.put(mine & (e < 1.12) & (f.y > gy), RIM); f.put(mine & (e < 0.98), VOID)
            for x, top, z, late, sp, a0, l in small:
                if l != layer: continue
                fall = 0.3 + late; q = lift(top, late, t, fall)
                if t > late and (q > 0 or t < fall + 0.62): gk.block(f, cx + x * (1 - 0.25 * min(1.0, t * 4)), gy - 1 - q, z, a0 + sp * min(t, 0.6))
            for x, top, w, h, a, late, l in SL:
                if l != layer: continue
                fall = 0.32 + late; q = lift(top, late, t, fall); g = max(0.0, t - fall); down = q == 0 and t > fall
                if not down: slab(f, cx + x, gy - 1 - q, w, h, a * min(1.0, q / 12) * (1 + 1.6 * t + 3 * g))
                elif t < 0.98 - late: slab(f, cx + x, gy - 1, w, h, 0.12 * a)
                land = fall + math.sqrt((top + 1) / 330); dust(f, [(cx + x + d, gy, d * 2.4, -r.uniform(2, 4), 4.4, land, 0.32) for d in (-5, 0, 5)], t, grain, 0.16)
            f.put(f.y > gy + 5, (0, 0, 0), 0); A[layer].append(f)
    save(OUT, "slab_rip_back", A[0], 60.0, (cx, gy)); save(OUT, "slab_rip_front", A[1], 60.0, (cx, gy))


def crush(name, seed, R, n, reach, ball):
    r = np.random.default_rng(seed); W = H = int(2 * R + 10); W += 16; cx, cy = W / 2 + 6, H / 2 - 2; grain = noise(r, H, W); fr = []; IN = 0.06
    st = [(r.uniform(0, 2 * math.pi), r.uniform(0.45, 1.0) * reach, r.uniform(0.7, 2.3), r.uniform(-12, 12), r.uniform(0, 6)) for _ in range(n)]; out = Chips(r, n, (cx, cy), (70, 235), (50, 190), (0.6, 2.4), g=300.0, t0=IN, life=(0.25, 0.5))
    cr = [(a + r.uniform(-14, 14), r.uniform(0.5, 1.0) * reach * 0.72) for a in range(20, 380, 45)]; puffs = [(cx, cy, 26 * math.cos(a), 20 * math.sin(a), r.uniform(3, 6), IN + r.uniform(0, 0.02), r.uniform(0.25, 0.4)) for a in r.uniform(0, 6.28, 12)]
    for k in range(38):
        f, t = Frame(W, H), k / 60; u = min(1.0, (t + 0.02) / (IN + 0.02))
        dust(f, puffs, t, grain, 0.22)
        if t < IN:
            for a, d, z, sp, a0 in st:
                q = d * (1 - u * u); x, y = cx + q * math.cos(a), cy + q * math.sin(a); L = 7 * u * d / reach + 2; f.line(x, y, x + L * math.cos(a), y + L * math.sin(a), 1.0, 0.5, RIM if z < 1.4 else HAZE); gk.block(f, x, y, z, a0 + sp * t)
        for a, L in cr:                                          # the cracks run out as it lets go, and close
            if t < IN - 0.02: continue
            v = t - IN + 0.02; e = min(1.0, v / 0.04); c = max(0.0, (v - 0.07) / 0.16)
            if c >= 1: continue
            s = np.linspace(c * 0.8, e, 12); g = math.radians(a); jag = 1.5 * np.sin(s * 9 + a); pts = np.stack([cx + s * L * math.cos(g) - jag * math.sin(g), cy + s * L * math.sin(g) + jag * math.cos(g)], 1); tear(f, pts, 1.5 * (1 - s) ** 0.6 * (1 - c), grain, s > 0.3 if v < 0.06 else None, 0.8)
        b = ball * (u ** 2 if t < IN else max(0.0, 1 - (t - IN) / 0.09))
        if b > 0.6: d = np.hypot(f.x - cx, f.y - cy) + 1.6 * (grain - 0.5); f.put(d < b + 1.7, RIM); f.put((d < b + 1.7) & (f.x - cx + f.y - cy < 0), COLD); f.put(d < b, VOID)
        out.draw(f, t); fr.append(f)
    save(OUT, name, fr, 60.0, (cx, cy))


@sheet
def crush_s(): crush("crush_s", 31, 30, 18, 24, 3.4)
@sheet
def crush_l(): crush("crush_l", 33, 44, 34, 38, 6.0)


@sheet
def claw_shut():
    r = np.random.default_rng(35); W, H, cx, cy = 64, 74, 34.0, 32.0; grain = noise(r, H, W); fr = []; M = []; mo = [(r.uniform(0, 6.28), r.uniform(12, 24), int(r.integers(0, 4)), r.uniform(0.0, 0.12)) for _ in range(30)]
    for i in range(4): u = np.linspace(0, 1, 22); x = -12 + 7.4 * i; M.append((np.stack([cx + x + 5 - 9 * u + 4 * u * u + np.convolve(r.uniform(-1.2, 1.2, 24), (0.25, 0.5, 0.25), "valid"), cy - 17 + (2, 0, 1, 4)[i] + (29, 34, 32, 25)[i] * u], 1), (1.7, 2.3, 2.0, 1.5)[i] * np.sin(np.pi * np.clip(u * 0.92 + 0.05, 0, 1)) ** 0.7))
    for k in range(30):
        f, t = Frame(W, H), k / 60; e = min(1.0, (t + 0.02) / 0.05); c = max(0.0, (t - 0.14) / 0.16)
        for pts, w in M:
            n = max(2, int(22 * e))
            if c < 1: tear(f, pts[:n], w[:n] * (1 - c) ** 0.8, grain, np.full(n, t < 0.09))
        for a, d, i, late in mo:
            u = (t - late) / 0.14
            if 0 <= u < 1: p = M[i][0][11]; q = d * (1 - u * u); f.line(p[0] + q * math.cos(a), p[1] + q * math.sin(a), p[0] + (q + 3) * math.cos(a), p[1] + (q + 3) * math.sin(a), 1.2, 0.6, LIT if i % 2 else RIM)
        fr.append(f)
    save(OUT, "claw_shut", fr, 60.0, (cx, cy))


@sheet
def void_pierce():
    r = np.random.default_rng(37); W, H, cx, cy = 148, 56, 72.0, 28.0; grain = noise(r, H, W); fr = []; st = [(r.uniform(6, 66), r.uniform(4, 17) * r.choice((-1, 1)), r.uniform(0.6, 1.9), r.uniform(0.0, 0.03), r.uniform(-12, 12)) for _ in range(26)]
    for k in range(32):
        f, t = Frame(W, H), (k - 3) / 60; q = min(1.0, max(0.0, (t + 0.06) / 0.07)); head = cx + 66 - 122 * q ** 1.3; tail = cx + 66 - max(0.0, t - 0.0) * 260
        if tail - head > 4:
            u = np.linspace(0, 1, 60); pts = np.stack([head + (tail - head) * u, cy + 0.9 * np.sin(9 * u)], 1); shut = max(0.0, 1 - max(0.0, t - 0.03) / 0.17); tear(f, pts, 3.0 * np.minimum(1, u * 9) ** 0.8 * (1 - 0.55 * u) * shut, grain, u < 0.35 if t < 0.05 else None)
            for dy, a, b, w in ((-6.5, 0.08, 0.5, 0.5), (6.0, 0.16, 0.72, 0.6)): s = np.linspace(a, b, 24); tear(f, np.stack([head + (tail - head) * s, cy + dy * (1 - 0.35 * s)], 1), w * shut * np.sin(np.pi * (s - a) / (b - a)) + 0.02, grain, None, 0.6)
        for x, dy, z, late, sp in st:                             # drawn into its line and along it, then dropped
            v = t + 0.04 - late
            if v < 0 or v > 0.5: continue
            u = min(1.0, v / 0.09); g = max(0.0, v - 0.09); gk.block(f, cx + x - 60 * u * u - 90 * g * math.exp(-3 * g), cy + dy * (1 - 0.75 * u) + 240 * g * g, z, sp * v)
        fr.append(f)
    save(OUT, "void_pierce", fr, 60.0, (cx, cy))


@sheet
def void_out():
    """Behind him: the point tears a hole and all that followed it comes out."""
    r = np.random.default_rng(39); W, H, cx, cy = 116, 88, 84.0, 42.0; grain = noise(r, H, W); fr = []; out = Chips(r, 34, (cx - 12, cy), (150, 208), (90, 300), (0.7, 3.0), g=330.0, ground=cy + 38, t0=0.0, life=(0.3, 0.62))
    puffs = [(cx - 14, cy, -r.uniform(18, 62), r.uniform(-16, 14), r.uniform(3, 7), r.uniform(0, 0.05), r.uniform(0.28, 0.46)) for _ in range(18)]
    for k in range(40):
        f, t = Frame(W, H), k / 60; o = min(1.0, (t + 0.02) / 0.05) * max(0.0, 1 - max(0.0, t - 0.12) / 0.16); dust(f, puffs, t, grain, 0.16)
        for a, L in ((172, 58), (188, 50), (157, 34), (205, 32)):
            c = max(0.0, t - 0.05) / 0.16
            if c < 1: s = np.linspace(c * 0.9, min(1.0, (t + 0.02) / 0.05), 24); g = math.radians(a); tear(f, np.stack([cx - 12 + s * L * math.cos(g), cy - s * L * math.sin(g) + 1.2 * np.sin(8 * s + a)], 1), 2.0 * (1 - s) ** 0.7 * (1 - c), grain, s < 0.5 if t < 0.05 else None)
        if o > 0.08: d = np.hypot((f.x - cx + 13) / 0.62, f.y - cy) + 5 * (grain - 0.5); f.put(d < 12 * o + 1.6, HAZE); f.put((d < 12 * o + 1.6) & (f.x < cx - 13), COLD if t < 0.07 else RIM); f.put(d < 12 * o, VOID)
        out.draw(f, t); fr.append(f)
    save(OUT, "void_out", fr, 60.0, (cx, cy))


def cracks(r, n, long, flat=TILT):
    C = []
    for i in range(n):
        q = 2 * math.pi * i / n + r.uniform(-0.3, 0.3); x = y = 0.0; p = [(0.0, 0.0)]
        for _ in range(int(r.integers(3, 5))): q += r.uniform(-0.5, 0.5); L = r.uniform(0.2, 0.36) * long; x, y = x + L * math.cos(q), y + L * math.sin(q) * flat; p.append((x, y))
        C.append(np.array(p))
    return C


def draw_cracks(f, C, cx, gy, grow, shut, w=1.7, keep=None):
    for p in C:
        n = grow * (len(p) - 1)
        for i in range(len(p) - 1):
            if i >= n: break
            u = min(1.0, n - i); a, b = p[i], p[i] + (p[i + 1] - p[i]) * u; z = (w - 0.32 * i) * shut
            if z > 0.25: f.line(cx + a[0], gy + a[1] + 0.9, cx + b[0], gy + b[1] + 0.9, 2 * z, 2 * z, RIM if shut > 0.75 else HAZE); f.line(cx + a[0], gy + a[1], cx + b[0], gy + b[1], 2 * z, 2 * z, VOID)


@sheet
def stab_crack():
    r = np.random.default_rng(41); W, H, cx, gy = 104, 56, 52.0, 44.0; grain = noise(r, H, W); C = cracks(r, 7, 34); st = [(r.uniform(6, 34) * r.choice((-1, 1)), r.uniform(5, 26), r.uniform(0.7, 2.0), r.uniform(-9, 9)) for _ in range(20)]; fr = []
    puffs = [(cx + x, gy, x * 0.8, -r.uniform(3, 9), r.uniform(3, 5.5), r.uniform(0, 0.04), r.uniform(0.3, 0.5)) for x in r.uniform(-18, 18, 14)]
    for k in range(48):
        f, t = Frame(W, H), k / 60; draw_cracks(f, C, cx, gy, min(1.0, (t + 0.02) / 0.08), min(1.0, max(0.0, (0.78 - t) / 0.3))); dust(f, puffs, t, grain, 0.16)
        for x, h, z, sp in st:                                    # they hop in towards the blade
            u = min(1.0, t / 0.34)
            if t < 0.62: gk.block(f, cx + x * (1 - 0.6 * u), gy - 1 - 4 * h * u * (1 - u), z, sp * min(t, 0.34))
        f.put(f.y > gy + 9, (0, 0, 0), 0); fr.append(f)
    save(OUT, "stab_crack", fr, 60.0, (cx, gy))


@sheet
def lava_drag():
    r = np.random.default_rng(43); W, H, cx, gy = 112, 46, 10.0, 40.0; grain = noise(r, H, W); fr = []; n = 24; st = [(r.uniform(0, 1), r.uniform(4, 13), r.uniform(34, 72), r.uniform(0.6, 2.0), r.uniform(-9, 9)) for _ in range(17)]
    for k in range(n):
        f = Frame(W, H); p = k / n
        for i in range(9): u = (p + i / 9) % 1; dust(f, [(cx + 4 + 74 * u, gy - 1, 6, -5, 4.0, 0.0, 1.0)], 0.12 + 0.8 * u, grain, 0.12)
        x = np.linspace(cx, cx + 78, 60); ph = 2 * math.pi * p; pts = np.stack([x, gy + 0.8 * np.sin(0.35 * x - 3 * ph)], 1); tear(f, pts, 1.7 * (1 - (x - cx) / 80) ** 0.8, np.roll(grain, int(W * p), 1), x < cx + 14, 0.8)
        for q, h, L, z, sp in st: u = (p + q) % 1; gk.block(f, cx + 3 + L * u, gy - 1 - 4 * h * u * (1 - u), z, sp * u)
        f.put(f.y > gy + 3, (0, 0, 0), 0); fr.append(f)
    save(OUT, "lava_drag", fr, 60.0, (cx, gy), True)


@sheet
def abyssal_fissure():
    """The floor torn from the blade to beyond him: a black gulf, slabs tipped along both lips, what is loose hangs over it. It grinds shut."""
    r = np.random.default_rng(45); FAR = 90.0; W, H, cx, gy = 112, 50, 102.0, 32.0; grain = noise(r, H, W); fr = []; n1, n2 = np.convolve(r.uniform(-1, 1, 124), np.ones(5) / 3, "same")[:W], np.convolve(r.uniform(-1, 1, 124), np.ones(5) / 3, "same")[:W]
    SL = [(x + r.uniform(-6, 6), side, r.uniform(4.6, 7.2), r.uniform(2.6, 3.4), r.uniform(0.2, 0.5)) for side in (-1, 1) for x in np.arange(5, FAR - 4, 17) + 6 * side if r.uniform() < 0.82]; st = [(r.uniform(3, FAR), r.uniform(5, 22), r.uniform(0.6, 1.9), r.uniform(-7, 7), r.uniform(0, 6)) for _ in range(34)]
    for k in range(76):
        f, t = Frame(W, H), k / 60; front = min(FAR, RUN * t + 3); shut = min(1.0, max(0.0, (1.22 - t) / 0.24)); d = cx - f.x; i = np.clip(f.x.astype(int), 0, W - 1); h = 6.4 * np.clip((front - d) / 16, 0, 1) ** 0.7 * np.clip((d + 4) / 7, 0, 1) * shut; on = (d < front) & (d > -4) & (h > 0.35)
        top, bot = gy - h - n1[i] * np.minimum(1, h / 3), gy + h * 0.8 + n2[i] * np.minimum(1, h / 3)
        f.put(on & (f.y > top - 1) & (f.y < bot + 1.6), INK); f.put(on & (f.y > bot) & (f.y < bot + 1.3), RIM); f.put(on & (f.y > bot) & (f.y < bot + 1.3) & (d > front - 20) & (t < 0.52), COLD); f.put(on & (f.y > top) & (f.y < bot), VOID)
        wall = on & (f.y > top) & (f.y < top + 0.85 * h); f.put(wall & (grain > 0.42), NIGHT); f.put(wall & (grain > 0.55) & (f.y < top + 0.5 * h), HAZE); f.put(wall & (f.y < top + 1.1), MID)
        for x, h0, z, sp, a0 in st:
            u = t - x / RUN - 0.03
            if u < 0 or shut < 0.12: continue
            y = h0 * (1 - math.exp(-7 * u)) * min(1.0, shut * 1.6) + 1.2 * math.sin(5 * u + a0); gk.block(f, cx - x, gy - y, z, a0 + sp * u)
        for x, side, w, hh, a in SL:
            u = min(1.0, max(0.0, (t - x / RUN) / 0.07))
            if u > 0 and shut > 0.05: slab(f, cx - x, gy + (-(7.8 * shut) if side < 0 else 7.6 * shut), w, hh, side * a * u * shut)
        dust(f, [(cx - x, gy, 0, -7, 4.2, x / RUN, 0.3) for x in range(6, 90, 8)], t, grain, 0.2); f.put(f.y > gy + 14, (0, 0, 0), 0); fr.append(f)
    save(OUT, "abyssal_fissure", fr, 60.0, (cx, gy))


@sheet
def swell():
    """The tell: the paving under him comes loose and floats, black below it, a cold light round the edge of what will be hit."""
    for tag, rx, lift, seed in (("s", 19.0, 3.4, 51), ("l", 26.0, 5.2, 53)):
        r = np.random.default_rng(seed); W, H = int(2 * rx + 16), int(2 * rx * TILT + 40); cx, cy = W / 2, H - rx * TILT - 7; grain = noise(r, H, W); A = {0: [], 1: []}; T = []
        for ring, (a, b, n) in enumerate(((0.0, 0.52, 5), (0.52, 1.0, 11))): T += [(a, b, 2 * math.pi * i / n + ring * 0.3, 2 * math.pi / n, r.uniform(0.5, 1.2), r.uniform(0, 6)) for i in range(n)]
        st = [(r.uniform(0, 6.28), r.uniform(0.75, 1.1), r.uniform(6, 24), r.uniform(0.6, 1.7), r.uniform(0, 0.25), r.uniform(-7, 7)) for _ in range(26)]; base = Frame(W, H); X, Y = (base.x - cx) / rx, (base.y - cy) / (rx * TILT)
        for k in range(27):
            t = k / 60; u = min(1.0, t / 0.16); go = t / 0.45; F = {0: Frame(W, H), 1: Frame(W, H)}; rad = np.hypot(X, Y) + 0.42 * (grain - 0.5)
            for l, f in F.items():
                part = (f.y < cy) if l == 0 else (f.y >= cy); edge = part & (rad < 1.12 * min(1.0, 0.35 + 3 * u)); f.put(edge, HAZE); f.put(edge & (rad > 0.94) & (grain > 0.2), RIM); f.put(edge & (rad > 0.97) & (grain > (0.4 if (k // 3) % 2 or go > 0.75 else 0.55)), COLD); f.put(part & (rad < 1.0 * min(1.0, 0.35 + 3 * u)), VOID)
            for a, b, th, dth, hi, ph in T:
                L = lift * hi * u * (0.7 + 0.5 * go) + 0.7 * math.sin(16 * t + ph); mid = th + dth / 2; l = 0 if math.sin(mid) * (a + b) / 2 < 0.02 else 1; f = F[l]
                def inside(up):
                    y = (f.y + up - cy) / (rx * TILT); R = np.hypot(X, y); ang = (np.arctan2(y, X) - th) % (2 * math.pi); g = 0.045 + 0.03 * u; return (R > a + g) & (R < b - g) & (ang > g / np.maximum(R, 0.12)) & (ang < dth - g / np.maximum(R, 0.12))
                side = np.zeros(f.x.shape, bool)
                for q in range(int(max(0, L - 2)), int(L) + 1): side |= inside(q)
                f.put(side, DARK); m = inside(L); f.put(m, MID); f.put(m & (grain > 0.5), LIT); f.put(m & (grain > 0.72), PALE)
            for a, R, h, z, late, sp in st:
                v = t - late
                if v > 0: y0 = cy + R * rx * TILT * math.sin(a); gk.block(F[0 if y0 < cy else 1], cx + R * rx * math.cos(a) * (1 - 0.4 * go), y0 - h * v / 0.3, z, sp * v)
            for l in (0, 1): A[l].append(F[l])
        save(OUT, "abyssal_swell_%s_back" % tag, A[0], 60.0, (cx, cy)); save(OUT, "abyssal_swell_%s_front" % tag, A[1], 60.0, (cx, cy))


def monolith(f, x, y, h, w, lean, up, r_id, tone, grain):
    """A stone torn up out of the depth, its foot at (x, y): three faces, a broken head with a piece of the paving still on it. up 0..1 of it stands out of the floor."""
    if h * up < 1.5: return
    v = (y - f.y) / h; v2 = v + (1 - up); step = np.floor(v2 * 6 + 0.3 * r_id) * 1.7 + r_id; wide = np.clip(1.0 - 0.46 * v2 + 0.10 * np.sin(step), 0.3, 1.2)                # it narrows in breaks, not in a curve
    u = (f.x - x - lean * h * v2) / (w * wide); head = 1.0 - 0.16 * (u + 0.35) ** 2 - 0.10 * (np.abs(u - 0.3) < 0.28) - 0.05 * (u > 0.55); edge = 0.22 + 0.16 * np.sin(step * 1.3)
    f.put((v > 0) & (v2 < head + 1.0 / h) & (np.abs(u) < 1 + 1.0 / (w * wide)), INK); m = (v > 0) & (v2 < head) & (np.abs(u) < 1); f.put(m, tone[1]); f.put(m & (u > edge), tone[2]); f.put(m & (u < edge - 0.75), tone[0]); f.put(m & (v2 > head - 2.6 / h) & (u < edge), PALE if tone[0] == LIT else tone[0])
    f.put(m & (np.abs((v2 * 6 + 0.3 * r_id) % 1 - 0.08) < 0.35 / (h / 6)) & (u > -0.5) & (grain > 0.45), INK)


@sheet
def spike():
    FARR, NEAR = (MID, DARK, INK), (LIT, MID, DARK)
    for tag, rx, seed, back, front in (("s", 19.0, 55, ((-21, 34, 7.0, 0.26), (20, 40, 7.4, -0.22), (-2, 54, 8.4, 0.0)), ((-19, 16, 5.0, 0.35), (18, 19, 5.4, -0.35))),
                                       ("l", 26.0, 57, ((-28, 45, 8.0, 0.28), (27, 54, 8.6, -0.24), (-11, 68, 9.0, 0.08), (7, 84, 10.0, -0.02)), ((-27, 22, 6.2, 0.4), (26, 27, 6.6, -0.4)))):
        r = np.random.default_rng(seed); tall = max(q[1] for q in back); W, H = int(2 * rx + 76), int(tall + 38); cx, cy = W / 2, H - rx * TILT - 9; grain = noise(r, H, W); A = {0: [], 1: []}; n = int(rx * 1.5)
        rim = [(2 * math.pi * i / 13 + r.uniform(-0.15, 0.15), r.uniform(5, 9), r.uniform(2.0, 3.0)) for i in range(13)]; C = {l: Chips(r, n, (cx, cy - 2), (25, 155), (70, 250), (0.7, 2.7), g=430.0, ground=cy + (6 if l else -1), t0=STRIKE, life=(0.35, 0.62)) for l in (0, 1)}
        puffs = [(cx + x, cy + r.uniform(-3, 4), x * 1.1, -r.uniform(3, 16), r.uniform(4, 7.5), STRIKE + r.uniform(0, 0.06), r.uniform(0.3, 0.5)) for x in r.uniform(-rx, rx, 24)]
        for k in range(54):
            t = k / 60; go = min(1.0, (t + 0.02) / 0.1); s = t - STRIKE; up = 0.0 if s < 0 else min(1.0, (s + 0.02) / 0.05); sink = max(0.0, (t - 0.6) / 0.26) ** 1.6; shut = min(1.0, max(0.0, (0.9 - t) / 0.14))
            for l in (0, 1):
                f = Frame(W, H); X, Y = (f.x - cx) / rx, (f.y - cy) / (rx * TILT); rad = np.hypot(X, Y) + 0.2 * (grain - 0.5); part = (f.y < cy) if l == 0 else (f.y >= cy); q = go * shut
                if q > 0.1: f.put(part & (rad < 1.16 * q), HAZE); f.put(part & (rad < 1.16 * q) & (Y > 0), COLD if s < 0 else RIM); f.put(part & (rad < 1.02 * q), VOID)
                for i, (x, h, w, lean) in enumerate(back if l == 0 else front):
                    if up > 0: monolith(f, cx + x, cy + (-3 + 2 * abs(x) / rx if l == 0 else 5 - 2 * abs(x) / rx), h, w, lean, max(0.0, up * (1.05 if s < 0.04 else 1.0) - sink), i * 1.7 + seed, FARR if l == 0 and i % 2 == (0 if tag == 's' else 0) and i < len(back) - 1 else NEAR, grain)
                for a, h, w in rim:                                   # the short ones that close round his feet first
                    y = cy + rx * TILT * math.sin(a)
                    if (y < cy) == (l == 0): monolith(f, cx + rx * math.cos(a), y + 1, h, w, -0.6 * math.cos(a), max(0.0, min(1.0, go * 1.1) - sink), a * 3, NEAR if l else FARR, grain)
                C[l].draw(f, t); dust(f, puffs[l::2], t, grain, 0.18); f.put(f.y > cy + rx * TILT + 7, (0, 0, 0), 0); A[l].append(f)
        save(OUT, "abyssal_spike_%s_back" % tag, A[0], 60.0, (cx, cy)); save(OUT, "abyssal_spike_%s_front" % tag, A[1], 60.0, (cx, cy))


@sheet
def roar_draw():
    r = np.random.default_rng(61); W, H, cx, cy = 92, 84, 78.0, 36.0; grain = noise(r, H, W); fr = []; D = []
    for _ in range(64): a = math.radians(r.uniform(112, 262)); D.append((a, r.uniform(26, 74), r.uniform(0.0, 0.2), r.uniform(0.12, 0.2), r.uniform(-0.5, 0.5), r.uniform(0.6, 1.7), int(r.integers(0, 3)), r.uniform(-9, 9)))
    for k in range(24):
        f, t = Frame(W, H), k / 60
        for a, R, late, life, tw, z, kind, sp in D:
            u = (t - late) / life
            if u < 0 or u > 1: continue
            pos = lambda w: (cx + R * (1 - w * w) * math.cos(a + tw * w), cy - R * (1 - w * w) * math.sin(a + tw * w)); x, y = pos(u); q = pos(max(0.0, u - 0.22))
            if kind == 0: gk.block(f, x, y, z, sp * t)
            else: f.line(x, y, *q, 1.1, 0.5, RIM if kind == 1 else HAZE)
        fr.append(f)
    save(OUT, "roar_draw", fr, 60.0, (cx, cy))


@sheet
def roar_ring():
    """Not a ring: a bowed wall of air, dust and stones, blown from right to left. 8 stages of 6 frames: born (0), flying (1 to 4), breaking up (5 to 7)."""
    for tag, R, n, seed in (("m", 25.0, 30, 63), ("l", 32.0, 44, 65)):
        r = np.random.default_rng(seed); W, H = int(2.1 * R + 48), int(2 * R + 26); cx, cy = 34.0, H / 2; G = [noise(r, H, W * 2) for _ in range(2)]; A = {0: [], 1: []}
        st = [(r.uniform(-1, 1), r.uniform(-2, 30) if i % 3 else r.uniform(-4, 5), r.uniform(0.7, 2.7), r.uniform(-14, 14), r.uniform(0, 6), r.uniform(-90, 10), r.uniform(-60, 40), i % 5 < 2) for i in range(n)]
        pf = [(r.uniform(-0.95, 0.95), r.uniform(3, 34), r.uniform(3.0, 7.0), r.uniform(0, 1), i % 5 < 2) for i in range(46)]; bow = lambda q: 13.0 * q * q - 7.0
        for k in range(48):
            s = k / 6; go = min(1.0, 0.45 + 0.55 * s); br = max(0.0, (s - 5) / 3); t = k / 60
            for l in (0, 1):
                f = Frame(W, H); sh = (k * 5) % W; grain = G[l][:, sh:sh + W]
                for q, back, rad, ph, fr_ in pf:
                    if fr_ != bool(l): continue
                    p = (ph + 1.7 * t) % 1; z = rad * (0.55 + 0.6 * math.sin(math.pi * p)) * go * (1 + 0.4 * br); x, y = cx + bow(q) * go + back * go * (0.55 + 0.6 * p) + 6 * br, cy + q * R * go * (1 + 0.15 * br)
                    for i, col in enumerate(gk.DUST): m = ((f.x - x) / 1.5) ** 2 + (f.y - y - 0.5 * i) ** 2 < max(0.0, z - 1.3 * i) ** 2; f.put(m & (grain > 0.33 + 0.03 * back / 5 + 0.7 * br), col)
                for j, (off, w, a, b) in enumerate(((0.0, 1.4, -0.94, 0.94), (4.5, 0.9, -0.7, 0.82), (9.0, 0.7, -0.86, 0.5))):            # the front of it, bent light
                    if (j == 0) != bool(l) and j < 2: continue
                    q = (f.y - cy) / (R * go); d = np.abs(f.x - (cx + bow(q) * go + off + 0.9 * np.sin(q * 11 + 9 * t * (j + 2)))); m = (q > a) & (q < b) & (d < w + 0.7) & (grain > 0.44 + 0.75 * br); f.put(m, HAZE if j else RIM); f.put(m & (d < w * 0.6), COLD if j == 0 else RIM)
                for i, (q, back, z, sp, a0, vx, vy, fr_) in enumerate(st):
                    if fr_ != bool(l) or (br > 0.75 and (k + i) % 2): continue
                    u = 0.24 * br; x, y = cx + bow(q) * go + back * go + 1.4 * math.sin(23 * t + a0) + vx * u, cy + q * R * go + 1.2 * math.cos(19 * t + a0) + vy * u + 300 * u * u; L = (6 + 2 * z) * (1 - br)
                    if L > 1: f.line(x + z, y, x + z + L, y, 1.0, 0.5, HAZE)
                    gk.block(f, x, y, z, a0 + sp * t)
                A[l].append(f)
        save(OUT, "roar_ring_%s_back" % tag, A[0], 60.0, (cx, cy)); save(OUT, "roar_ring_%s_front" % tag, A[1], 60.0, (cx, cy))


@sheet
def roar_wake():
    r = np.random.default_rng(67); W, H, cx, gy = 84, 34, 20.0, 27.0; grain = noise(r, H, W); fr = []; st = [(r.uniform(0, 0.5), r.uniform(4, 15), r.uniform(18, 54), r.uniform(0.6, 1.9), r.uniform(-9, 9)) for _ in range(30)]; pf = [(r.uniform(0, 0.52), r.uniform(-6, 8), r.uniform(20, 42), r.uniform(2.6, 5.0)) for _ in range(34)]
    for k in range(45):
        f, t = Frame(W, H), k / 60; dust(f, [(cx + x, gy, v, -7, R, t0, 0.24) for t0, x, v, R in pf], t, grain, 0.14)
        for t0, h, L, z, sp in st:
            u = (t - t0) / 0.24
            if 0 <= u <= 1: gk.block(f, cx - 4 + L * u, gy - 1 - 4 * h * u * (1 - u), z, sp * u)
        f.put(f.y > gy + 3, (0, 0, 0), 0); fr.append(f)
    save(OUT, "roar_wake", fr, 60.0, (cx, gy))


@sheet
def roar_quake():
    r = np.random.default_rng(69); W, H, cx, gy = 128, 52, 64.0, 34.0; grain = noise(r, H, W); C = cracks(r, 9, 40); A = {0: [], 1: []}
    st = [(r.uniform(-46, 46), r.uniform(5, 20), r.uniform(0.7, 2.2), r.uniform(-9, 9), r.uniform(0, 0.05), int(r.integers(0, 2))) for _ in range(34)]; pf = [(x, r.uniform(3.5, 6.5), r.uniform(0, 0.05), r.uniform(0.3, 0.5), int(r.integers(0, 2))) for x in r.uniform(-30, 30, 34)]
    for k in range(36):
        t = k / 60
        for l in (0, 1):
            f = Frame(W, H); y = gy + (4 if l else -3)
            if l == 0: draw_cracks(f, C, cx, gy, min(1.0, (t + 0.02) / 0.09), min(1.0, max(0.0, (0.55 - t) / 0.22)), 1.4)
            dust(f, [(cx + x, y, x * 1.25, -8, R, t0, L) for x, R, t0, L, q in pf if q == l], t, grain, 0.18)
            for x, h, z, sp, late, q in st:
                u = (t - late) / 0.36
                if q == l and 0 <= u <= 1: gk.block(f, cx + x * (1 + 0.16 * u), y - 4 * h * u * (1 - u), z, sp * u)
            A[l].append(f)
    save(OUT, "roar_quake_back", A[0], 60.0, (cx, gy)); save(OUT, "roar_quake_front", A[1], 60.0, (cx, gy))


@sheet
def ash_ember_burst():
    r = np.random.default_rng(71); W, H, cx, cy = 84, 70, 58.0, 32.0; grain = noise(r, H, W); fr = []; ch = Chips(r, 24, (cx, cy), (130, 228), (70, 230), (0.6, 2.2), g=260.0, life=(0.25, 0.48)); pf = [(cx, cy, -r.uniform(12, 46), r.uniform(-17, 17), r.uniform(2.6, 5.4), r.uniform(0, 0.08), r.uniform(0.24, 0.4)) for _ in range(20)]
    ln = [(math.radians(r.uniform(140, 220)), r.uniform(80, 210), r.uniform(0, 0.08), r.uniform(0.1, 0.2)) for _ in range(20)]
    for k in range(34):
        f, t = Frame(W, H), k / 60; dust(f, pf, t, grain, 0.2)
        for a, v, t0, L in ln:
            u = t - t0
            if 0 <= u <= L: d = 4 + v * u; f.line(cx + d * math.cos(a), cy - d * math.sin(a), cx + (d + 7) * math.cos(a), cy - (d + 7) * math.sin(a), 1.2, 0.6, RIM if u < 0.5 * L else HAZE)
        ch.draw(f, t); fr.append(f)
    save(OUT, "ash_ember_burst", fr, 60.0, (cx, cy))


def _run(i): SHEETS[i]()


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(6) as pool: pool.map(_run, [i for i, s in enumerate(SHEETS) if not ONLY or s.__name__ in ONLY], 1)
