"""Night of the Filling: the armour pours itself out and what rises behind it is the knight it was made for: two cuts and a chop. One timeline from the start of the attack (s), two layers: behind the
armour (body, far arm, pool) and in front of everything (near arm, glaive, its wakes). Usage: python -I filled.py <rig.json> <vfx dir>"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "rig/tools"))
import blood as B  # noqa: E402
import bm_pose as bp  # noqa: E402
import gore  # noqa: E402
import iron as I  # noqa: E402
from rag import Rag  # noqa: E402
import loose as L  # noqa: E402
from flesh import Flesh  # noqa: E402
from fxkit import save  # noqa: E402

HERO = -560 / 4.96
H1, H2, H3 = 1.25, 1.75, 3.6
START, END = 0.42, 4.5
SC = 1.5                          # how much larger than the armour it is
RISE = [(START, 0.0, "l"), (0.62, 0.42, "q"), (0.9, 1.04, "o"), (1.02, 1.0, "s"), (3.95, 1.0, "l"), (4.36, 0.0, "q")]
# The armour's own pictures on the armour's own skeleton (bm_pose), dyed. Specs as in bm_attacks.py; x: where its feet stand (cells from the armour)
UP = {"hip": (0, 1, 1), "tor": 3, "head": -3, "gl": (2, -20, 118), "fg": 0, "gd": -7, "lf": (-3, 0, 0), "rf": (3, 0, 0), "fu": 20, "ff": -10, "hot": 2, "x": 8}
def _k(**b): o = dict(UP); o.update(b); return o
def _l(**b): o = _k(hip=(-14, 6.5, -8), tor=-14, head=8, lf=(-22, 0, 0), rf=(-3, 0, 0), fu=-52, ff=-30, x=-39, sl=9); o.update(b); return o       # the lunge: a long stride over its own armour
KEYS = [(0.42, _k(gl=(1, -8, 64), fu=36), "l"), (0.85, _k(gl=(3, -14, 104), fu=50), "s"), (1.02, _k(hip=(2, 2, 4), tor=8, head=-8, gl=(6, -21, 146), fu=58, ff=22, x=10), "s"), (1.12, _k(hip=(-3, 1, -1), tor=1, gl=(-4, -28, 112), lf=(-9, -2, 6), fu=30, x=2), "q"),
        (H1, _l(gl=(-33, -12, 34)), "l"), (1.31, _l(gl=(-32, -5, 14)), "l"), (1.42, _l(gl=(-31, -3, 7), tor=-16), "o"), (1.6, _l(gl=(-30, -2, 4), tor=-17), "s"),
        (H2, _l(gl=(-33, -11, 33), tor=-10), "q"), (1.83, _k(hip=(-7, 3, -2), tor=-1, gl=(-15, -28, 88), lf=(-12, 0, 0), rf=(1, 0, 0), fu=-10, x=-20, sl=4), "l"), (1.96, _k(hip=(1, 1, 3), tor=8, head=-6, gl=(1, -28, 134), fu=24, x=2), "o"),
        (2.3, _k(hip=(1, 1, 3), tor=7, head=-6, gl=(1, -27, 140), fu=60, ff=30), "s"), (2.7, _k(hip=(1, 1.5, 4), tor=8, head=-7, gl=(-3, -28, 142), fg=1), "s"), (3.36, _k(hip=(2, 2.5, 5), tor=11, head=-10, gl=(-2, -28, 150), fg=1, x=9), "s"), (3.47, _k(hip=(-3, 0, -1), tor=1, gl=(-10, -31, 108), fg=1, lf=(-9, -3, 8), x=0), "q"),
        (H3, _l(gl=(-31, 1, 22), fg=1, gd=-8, tor=-20, sl=8), "l"), (3.68, _l(gl=(-31, 3, 19), fg=1, gd=-8, tor=-22, sl=8), "o"), (3.95, _l(gl=(-31, 3, 19), fg=1, gd=-8, tor=-21, sl=8), "s"), (4.2, _k(hip=(-6, 4, -4), gl=(-18, 2, 26), fg=1, tor=-20, lf=(-10, 0, 0), x=-14), "s"), (4.5, _k(gl=(-14, 0, 30), fg=1, tor=-16, x=4), "s")]
FRONT = ("near_upper", "pad_near", "glaive", "near_fore", "near_hand")
# the drawing keeps every tone it has, on the scale of blood: ink, wine, red, the light on the edges; the cracks burn through
DYE = [(0, (15, 6, 11)), (22, (22, 7, 14)), (32, (48, 11, 20)), (40, (72, 15, 25)), (48, (92, 19, 28)), (58, (114, 23, 31)), (75, (142, 28, 35)), (100, (178, 40, 42)), (125, (214, 58, 48)), (150, (238, 92, 62)), (200, (255, 158, 108)), (256, (255, 210, 160))]
ST: dict = {}
bp.Rig.at = staticmethod(lambda x, y: [438 + (x - 33.0) * 6, 660 + (y - 61.0) * 6])      # art px -> rig px, as build_bloodmail.to_rig


def dyed(im):
    z = np.asarray(im.convert("RGBA")).copy(); c = z[..., :3].astype(float); L = c @ np.array([0.33, 0.42, 0.25]); o = np.stack([np.interp(L, [k for k, _ in DYE], [v[n] for _, v in DYE]) for n in range(3)], -1); r = c[..., 0] - c[..., 2]
    cloth = (r > 20) & (r < 60) & (c[..., 0] < 100); o[cloth] = o[cloth] * np.array([0.62, 0.5, 0.62]); o[r > 150] = (240, 92, 50); o[(r > 170) & (c[..., 1] > 90)] = (255, 170, 98); o[(c[..., 0] > 240) & (c[..., 1] > 190)] = (255, 240, 208); z[..., :3] = o.astype(np.uint8); return z


def ready(ar) -> None:
    names = [p for p in ar.d["parts"] if not p["name"].endswith(("_h1", "_h2", "_h3"))]; r = bp.Rig({p["name"]: p for p in names}); ST["r"] = r; ST["P"] = ar.P; ST["Z"] = [p["name"] for p in sorted(names, key=lambda p: p["z"]) if p["texture"] != "_empty.png"]
    ST["pic"] = {(n, h): dyed(ar.pic(n + s if n + s in ar.P else n)) for n in ST["Z"] for h, s in enumerate(("", "_h1", "_h2", "_h3"))}; ks = [(k[0] - START, k[1], k[2]) for k in KEYS]; r.short = {}; ST["bake"] = bp.bake(r, ks, END - START)
    if r.short: print("  short", {k: round(v / 6, 1) for k, v in r.short.items()})


def stand(t):
    """its joint values at t, and where rig px 0, 0 is in cells"""
    b = ST["bake"]; u = min(len(b) - 1.001, max(0.0, (t - START) * 60)); i = int(u); u -= i; p, q = b[i][1], b[i + 1][1]; po = {n: (p[n][0] + (q[n][0] - p[n][0]) * u, p[n][1] + (q[n][1] - p[n][1]) * u, p[n][2] + bp.wrap(q[n][2] - p[n][2]) * u) for n in p if n != "_hot"}
    for a, c in zip(KEYS, KEYS[1:]):
        if t <= c[0]: x = a[1]["x"] + (c[1]["x"] - a[1]["x"]) * bp._ease((t - a[0]) / (c[0] - a[0]), c[2]); break
    else: x = KEYS[-1][1]["x"]
    g = min(1.0, float(I.path(RISE, t))); return po, x - 438 / 6 * SC, -660 / 6 * SC + (1 - g) * 92 + 0.5


def at(t, part, x, y):
    """a point of a part (art px as drawn) in cells"""
    po, ox, oy = stand(t); r = ST["r"]; q = r.at(x, y); wx, wy, a = r.world(po, part); vx, vy = bp.rot(q[0] - r.pivot[part][0], q[1] - r.pivot[part][1], a); return np.array([(wx + vx) / 6 * SC + ox, (wy + vy) / 6 * SC + oy])


def blade(t): return at(t, "glaive", *bp.TIP), at(t, "glaive", *bp.HEAD)


def knight(f, a, z, t):
    """z: the layer behind the armour, a: the one in front"""
    g = float(I.path(RISE, t))
    if g < 0.02: return
    po, ox, oy = stand(t); r = ST["r"]; held = 2.25 < t; hot = 2
    for n in ST["Z"]:
        p = ST["P"][n]; to = a if n in FRONT or (n == "far_hand" and held) else z; wx, wy, tu = r.world(po, n); c, s = math.cos(math.radians(tu)), math.sin(math.radians(tu)); px, py = p["origin"][0] - r.pivot[n][0], p["origin"][1] - r.pivot[n][1]
        M = np.linalg.inv(np.array([[c, -s, c * px - s * py + wx], [s, c, s * px + c * py + wy], [0, 0, 1.0]])); X, Y = (f.X - ox) * 6 / SC + 0.006, (f.Y - oy) * 6 / SC + 0.006; u, v = M[0, 0] * X + M[0, 1] * Y + M[0, 2], M[1, 0] * X + M[1, 1] * Y + M[1, 2]; im = ST["pic"][(n, hot)]
        ok = (u >= 0) & (v >= 0) & (u < im.shape[1]) & (v < im.shape[0]) & (f.Y < 2.2); q = np.zeros((f.h, f.w, 4), np.uint8); q[ok] = im[v[ok].astype(int), u[ok].astype(int)]; on = q[..., 3] > 127; to[on] = q[on]; to[on, 3] = 255


def pool(f, z, t):
    r = float(I.path([(0.36, 0.0, "l"), (0.75, 30.0, "o"), (4.12, 32.0, "l"), (4.49, 0.0, "q")], t))
    if r < 2: return
    fx = min(at(t, "foot_far", 26, 60)[0], at(t, "foot_near", 40, 60)[0]) - 9; fx = fx if t < 4.12 else fx * r / 32.0; lo, hi = min(-r + 2, fx if t > 0.9 else 0), r + 2; x = f.X - (lo + hi) / 2; r = (hi - lo) / 2; e = r * (1 + 0.05 * np.sin(x * 0.7 + t * 6)); m = (np.abs(x) < e) & (np.abs(f.Y - 1.2) < 3.4 * np.sqrt(np.clip(1 - (x / e) ** 2, 0, 1)) + 0.3); a = z; a[m] = (*I.BLACK, 255); q = m & (f.Y < 1.2 - 3.4 * np.sqrt(np.clip(1 - (x / e) ** 2, 0, 1)) + 0.9); a[q] = (*I.RIM, 255)
    for k in range(3): u = (t * 0.9 + k / 3) % 1; a[m & (np.abs(np.hypot(x / 9, (f.Y - 1.2)) - u * r / 9) < 0.16)] = (*I.WINE, 255)


def pour(f, a, t, J):
    """what runs out of the armour, and what still holds it up: the knight hangs on to it"""
    out = float(I.path([(0.3, 0.0, "l"), (0.48, 1.0, "q"), (0.8, 1.0, "l"), (1.05, 0.0, "s"), (4.02, 0.0, "l"), (4.2, 1.0, "s"), (4.4, 1.0, "l"), (4.52, 0.0, "s")], t))
    if out < 0.03: return
    F = Flesh(f)
    for n, (p, dx) in enumerate(J): y0 = p[1]; ln = (0.5 - y0) * min(1.0, out * 1.2); F.strand([(*p, 1), (p[0] + dx + 0.8 * math.sin(t * 16 + n * 2), y0 + ln * 0.45, 1.4), (p[0] + dx * 1.7 + 0.8 * math.sin(t * 13 + n), y0 + ln, 1)], [1.2 * out, 1.5 * out, 0.8 * out], wet=0.5)
    F.paint(a)


def strings(ropes, ink, a, t, dt, J, rng):
    """the empty armour hangs from the knight's ribs by three ropes of blood: it is one body still. They sag, whip when it strikes, and drip."""
    k = float(I.path([(0.8, 0.0, "l"), (1.05, 1.0, "o"), (3.95, 1.0, "l"), (4.1, 0.0, "q")], t)); ink.clear()
    if k > 0.05:
        for n, (p, q) in enumerate(zip(J, (at(t, "torso", 27, 30), at(t, "torso", 25, 33), at(t, "torso", 38, 33)))):
            e = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
            if n not in ropes: ropes[n] = gore.Rope(rng, p, e, n=18, r=(1.25, 1.05), home=0.0, drip=1.2)
            m = max(1, round(dt * 240)); [ropes[n].step(t - (m - 1 - j) / 240, 1 / 240, p, e, (.14, .20, .10)[n]) for j in range(m)]; ropes[n].draw(ink, t, .1, min(1, k * 1.2))
    ink.paint(a)


def main() -> None:
    ar = I.Armour(Path(sys.argv[1]).parent); ready(ar); o = Path(sys.argv[2]); P = L.Pose(ar); C = "atk_filled_1"; h = ar.d["anims"][C]["hit"]; q = lambda n, x, y: P.point(C, h, n, (x, y)); J = [(q("head", 28.5, 19), -1.5), (q("torso", 25, 27), -3), (q("torso", 40, 27), 3), (q("torso", 32, 34), 0.5)]; JS = [q("head", 32, 8), q("pad_far", 25, 18), q("pad_near", 41, 17)]
    ox, oy, W, H = 134, 118, 186, 126; F, K, D = [], [], []; t = START
    rng = np.random.default_rng(2); ink = gore.Ink(W, H, ox, oy); ropes, wakes, fl = {}, [], []
    for n, (lo, hi, wd, life) in enumerate(((H1 - 0.1, H1 + 0.075, 11, .22), (H2 - 0.11, H2 + 0.09, 11, .22), (H3 - 0.125, H3 + 0.012, 14, .26))):
        s = np.linspace(lo, hi, 260); b = [blade(v) for v in s]; tp, nk = np.array([p[0] for p in b]), np.array([p[1] for p in b]); d = nk - tp; d /= np.hypot(*d.T)[:, None]; wakes.append((Rag(tp + (ox, oy), d, s, wd, life, 40 + 3 * n, (H, W), thin=.5, climb=(0, 14)), s)); vel = np.gradient(tp, s, axis=0)
        for k in rng.integers(70, 250, 4): v = vel[k] * rng.uniform(.10, .30); fl.append(gore.Fling(rng, 1, *tp[k], math.atan2(v[1], v[0]), 0, (np.hypot(*v), np.hypot(*v) + 1), s[k], (.9, 1.8), 5, .02, home=0.0))
    last = 1 / 60
    while t < END:
        fast = any(a <= t < b for a, b in ((1.08, 1.50), (1.62, 2.02), (3.42, 3.95))); f = I.Sheet(W, H, ox, oy); a, z = f.new(), f.new(); pool(f, z, t); knight(f, a, z, t); arm = a.copy(); a[:] = 0
        for w, s in wakes: w.draw(a, t)
        on = arm[..., 3] > 0; a[on] = arm[on]; pour(f, a, t, J); strings(ropes, ink, a, t, last, JS, rng); m = max(1, round(last * 240)); ink.clear(); [q.step(t - (m - 1 - j) / 240, 1 / 240) for j in range(m) for q in fl]; [q.draw(ink, t, .02, gather=True) for q in fl]; ink.paint(a)
        F.append(B.F(a)); K.append(B.F(z)); D.append(1 / 60 if fast else 1 / 30); last = D[-1]; t += D[-1]
    for n, fr in (("filled", F), ("filled_back", K)):
        save(o, n, fr, 60, (ox, oy)); j = json.loads((o / n / "sheet.json").read_text())
        for q, d in zip(j["frames"], D): q["duration"] = round(d * 1000, 3)
        (o / n / "sheet.json").write_text(json.dumps(j))
    F, K = [], []; ink = gore.Ink(210, 120, 110, 106); f = I.Sheet(210, 120, 110, 106); rng = np.random.default_rng(77); ru = gore.Rubble(rng, 64, 2, 40, (110, 430), 20); up = gore.Fling(rng, 4, 0, -1, -math.pi / 2, .8, (240, 520), .0, (.9, 1.9), 9, .05, home=112.0, drag=3.4)
    x0 = np.linspace(-52, 46, 40); y0 = 1.0 + np.cumsum(rng.normal(0, .55, 40)) * .4                                       # where the chop lands: the floor splits along the blade, stones jump, a little of what is under it comes up
    for k in range(66):
        t = k / 60; a = f.new(); reach = min(1, t / .05); shut = max(0, (t - .55) / .5)
        for n in range(39):
            c = abs(x0[n]) / 52
            if c < reach and c < 1 - shut: w = (2.4 * (1 - c) + .5) * (1 - shut); m = (f.X >= x0[n]) & (f.X < x0[n + 1]) & (np.abs(f.Y - y0[n]) < w); a[m] = (*gore.PIT, 255); a[m & (f.Y < y0[n] - w + 1.1)] = (*(I.WHITE if t < .04 else gore.THIN if t < .16 else gore.BODY), 255)
        ru.draw(a, ink, t); [up.step(t - (3 - j) / 240, 1 / 240) for j in range(4)]; ink.clear(); up.draw(ink, t, .1, gather=True); ink.paint(a); F.append(B.F(a))
    save(o, "filled_floor", F, 60, (110, 106)); rng = np.random.default_rng(78)
    jets = [gore.Fling(rng, 3, 0, -36, 2.6, .5, (320, 780), .0, (.9, 1.9), 10, .05, home=112.0, drag=4.2), gore.Fling(rng, 3, 2, -30, -.5, .5, (320, 760), .012, (.9, 1.9), 10, .05, home=112.0, drag=4.2)]      # cut from the helm to the belt: it goes out on both sides
    for k in range(66):
        t = k / 60; a = f.new(); [q.step(t - (3 - j) / 240, 1 / 240) for j in range(4) for q in jets]; ink.clear(); [q.draw(ink, t, .02, gather=True) for q in jets]
        if .02 < t < .32: w = 2.4 * (1 - (t - .02) / .3) ** .7; ink.cap((3, -54), (0, -32), .2, w); ink.cap((0, -32), (-3, -10), w, .2)
        ink.paint(a); gore.flash(a, ink, 0, -32, math.radians(97), 46, k, 2.0); K.append(B.F(a))
    save(o, "chop_wound", K, 60, (110, 106))


if __name__ == "__main__": main()
