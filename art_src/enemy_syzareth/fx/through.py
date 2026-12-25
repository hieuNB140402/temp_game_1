"""Tail Through the Dark: python -I through.py <rig dir> <out dir> [names]. Every sheet twice: the black form's coals, and *_twin, gold to the hero's side and silver behind.
  home        his own long tail: reared, driven into his shadow, running down through it, torn out again (30 fps; pivot = the floor under him)
  under_*     the dark under the hero, from before the first blow to the end (30 fps)      lash_1 / lash_2   it comes out before / behind him and strikes (until the defence)
  lash_n_out  it has passed: it whips on and sinks      lash_n_off  parried: flung back, scales broken off      spear_*   it winds round his legs, then stands up through the floor"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import UP, Figure  # noqa: E402  (puts the rig's tools on the path)
import syzareth_pose as vp  # noqa: E402
import syzareth_through as th  # noqa: E402
from hunt import STONE, gash, sm  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, TOTAL, abyss, capsule, noise, smoke, thread, west  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
fig = Figure(RIG); FINE = True
BONE = ((13, 10, 15), (30, 25, 30), (56, 48, 54), (104, 92, 94), (170, 156, 148))


def bez(p, n: int = 60) -> np.ndarray:
    u = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.array(q, float) for q in p); return a * (1 - u) ** 3 + 3 * b * u * (1 - u) ** 2 + 3 * c * u * u * (1 - u) + d * u ** 3


def keyed(keys: list, t: float):
    """keys [(t, [4 points], ease)]"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a, *_), (t1, b, *e) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = {"i": u ** 2.6, "o": 1 - (1 - u) ** 2.6, "l": u}.get(e[0] if e else "s", u * u * (3 - 2 * u)); return [tuple(x + (y - x) * u for x, y in zip(p, q)) for p, q in zip(a, b)]
    return keys[-1][1]


FL = []      # the flame at the tip of his tail, cut from his own picture (both forms), one picture a frame
for _d in ("", "twin"):
    _i = np.asarray(Image.open(RIG / _d / "flame_tail.png").convert("RGBA")); _n = fig.d["flicker"]["frames"]; _w = _i.shape[1] // _n; FL.append([_i[::2, k * _w:(k + 1) * _w:2] if FINE else _i[:, k * _w:(k + 1) * _w] for k in range(_n)])
for _k, _s in enumerate(FL):      # 48 colours are enough for it, and then a sheet keeps one byte a pixel
    _a = np.concatenate(_s, 1); _q = np.asarray(Image.fromarray(_a[..., :3]).quantize(48, dither=Image.Dither.NONE).convert("RGB")); _a = np.dstack([_q, np.where(_a[..., 3] > 100, 255, 0).astype(np.uint8)]); FL[_k] = np.split(_a, len(_s), 1)
ROOT = ((fig.P["flame_tail"]["pivot"][0] - fig.P["flame_tail"]["origin"][0]) / 2, (fig.P["flame_tail"]["pivot"][1] - fig.P["flame_tail"]["origin"][1]) / 2)      # where it is rooted, in its pixels
#        black edge, dark, hide, worn, sheen, bright sheen, rust, ember of the belly
HIDE = (((9, 7, 9), (20, 16, 19), (33, 28, 31), (50, 43, 46), (72, 63, 66), (102, 91, 92), (62, 24, 18), (128, 46, 22)),
        ((9, 8, 16), (22, 21, 34), (38, 38, 58), (58, 60, 86), (86, 90, 122), (128, 136, 170), (58, 48, 110), (112, 110, 190)))


def fine(f: Frame) -> Frame:
    """What is painted so far, on cells half as large: his tail has a finer grain than the void."""
    g = Frame(f.a.shape[1] * 2, f.a.shape[0] * 2); g.a[:] = f.a.repeat(2, 0).repeat(2, 1); return g


def settle(f: Frame) -> Frame:
    g = getattr(f, "hi", None) or fine(Frame(f.a.shape[1], f.a.shape[0])); t = f.a.repeat(2, 0).repeat(2, 1); k = t[..., 3] > 0; g.a[k] = t[k]; return g


def spine(f: Frame, pts: np.ndarray, w0: float, w1: float, t: float, a: tuple, b: tuple, cx: float, feed: float = 0.0, head: bool = True, keep=None, floor: float = 1e9, vel=(0.0, 0.0), out: int = 1, big: float = 1.5) -> None:
    """His own tail, as in the picture: smooth black hide with a worn sheen along it, embers (moonlight in the twin form) under it, thin black thorns on the outer side, and the fire at its tip."""
    g = settle(f); f.a[:] = 0; f.hi = g; look = HIDE[1 if b else 0]
    pts = np.asarray(pts, float) * 2; pts = pts[np.concatenate([[True], np.hypot(*np.diff(pts, axis=0).T) > 0.01])]
    if len(pts) < 3: return
    d = np.hypot(*np.diff(pts, axis=0).T); L = np.concatenate([[0], np.cumsum(d)]); T = L[-1]
    if T < 5: return
    n = max(6, int(T / 3)); S = np.linspace(0, T, n + 1); q = np.stack([np.interp(S, L, pts[:, 0]), np.interp(S, L, pts[:, 1])], 1); W = lambda s: 2 * (w0 + (w1 - w0) * (s / T) ** 0.8) * (1 if not head else np.clip((T - s) / 14 + 0.35, 0.35, 1))
    x0, y0 = np.maximum(0, q.min(0) - 2 * w0 - 3).astype(int); x1, y1 = (q.max(0) + 2 * w0 + 3).astype(int); X, Y = g.x[y0:y1, x0:x1], g.y[y0:y1, x0:x1]
    if X.size == 0: return
    best = np.full(X.shape, 9.0); at = np.zeros(X.shape); off = np.zeros(X.shape); nx = np.zeros(X.shape); ny = np.zeros(X.shape)
    for i in range(n):
        if keep and not keep((S[i] + S[i + 1]) / 4): continue
        v = q[i + 1] - q[i]; l = np.hypot(*v); v = v / l; r = (X - q[i][0]) * v[0] + (Y - q[i][1]) * v[1]; c = np.clip(r, 0, l); ex, ey = X - q[i][0] - c * v[0], Y - q[i][1] - c * v[1]; e = np.hypot(ex, ey) / W(S[i] + c); k = e < best
        best[k] = e[k]; at[k] = (S[i] + c)[k]; sd = -ex * v[1] + ey * v[0]; off[k] = (np.sign(sd) * e)[k]; nx[k], ny[k] = -v[1], v[0]
    on = (best < 1) & (Y <= floor * 2); u = at - feed * 2; lit = off * (nx * -0.50 + ny * -0.86); lit = lit + 0.18 * out * off
    m1 = noise(u * 0.09, off * 3.2 + 7); m2 = noise(u * 0.26 + 40, off * 5.0); ring = 0.10 * np.sin(u * 0.55 + off * 1.6); z = lit + 0.55 * (m1 - 0.5) + 0.30 * (m2 - 0.5) + ring
    def put(k, c):
        k = k & on; w = g.a[y0:y1, x0:x1]; w[k] = (*c, 255)
    put(on, look[2]); put(z < -0.18, look[1]); put((z > 0.16) & (best < 0.9), look[3]); put((z > 0.32) & (z < 0.72) & (best < 0.82), look[4]); put((z > 0.44) & (z < 0.62) & (m2 > 0.46) & (best < 0.78), look[5])
    put((lit < -0.42) & (m1 > 0.36), look[6]); put((lit < -0.52) & (m1 > 0.50) & (m2 > 0.44), look[7]); put(best > 0.88, look[0]); put((best > 0.84) & (lit > 0.30), look[5]); put((best > 0.84) & (lit > 0.05) & (lit <= 0.30), look[4]); put((best > 0.86) & (lit < -0.5) & (m1 > 0.42), look[7])
    P = lambda s: np.array([np.interp(s, S, q[:, 0]), np.interp(s, S, q[:, 1])]); st = 17.0
    for i in range(int(T / st) + 2):      # thorns, thin and bent back, none like the last
        s = i * st + (feed * 2) % st; h = (i - int(feed * 2 // st)); r = abs(math.sin(h * 12.9898) * 43758.5) % 1; s += 7 * r
        if s > T - 12 or s < 4 or (keep and not keep(s / 2)): continue
        c, v = P(s), P(min(T, s + 2)) - P(s - 2); v /= np.hypot(*v) + 1e-6; m = np.array([-v[1], v[0]]) * out; w = float(W(s)); z = 4 + 7 * r
        a0, a1, tip = c + m * (w - 1.5) + v * 2.2, c + m * (w - 1.5) - v * 2.0, c + m * (w + z) - v * (3 + z * 0.9)
        if max(a0[1], tip[1]) < floor * 2: g.poly([tuple(a0), tuple(a1), tuple(tip)], look[1]); g.line(*a0, *tip, 1.1, 0.7, look[3] if r > 0.4 else look[0])
    if head and (keep is None or keep(T / 2)) and P(T)[1] < floor * 2:
        e = P(T); v = P(T) - P(T - 8); v /= np.hypot(*v) + 1e-6; up = np.array([0.0, -1.0]) * 260 - np.array(vel, float) * 0.8 + v * 60; up /= np.hypot(*up); im = FL[1 if b else 0][int(t * 12) % len(FL[0])]; side = np.array([-up[1], up[0]])
        xi, yi = (g.x - e[0] + v[0] * 3) / big, (g.y - e[1] + v[1] * 3) / big; tx = np.floor(ROOT[0] + xi * side[0] + yi * side[1]).astype(int); ty = np.floor(ROOT[1] - (xi * up[0] + yi * up[1])).astype(int)
        k = (tx >= 0) & (ty >= 0) & (tx < im.shape[1]) & (ty < im.shape[0]) & (g.y < floor * 2); s = im[np.clip(ty, 0, im.shape[0] - 1), np.clip(tx, 0, im.shape[1] - 1)]; k &= s[..., 3] > 100; g.a[k] = s[k]; g.a[k, 3] = 255


def keep2(name, frames, piv, fps=60.0) -> None: save(OUT, name, [settle(f) for f in frames], (piv[0] * 2, piv[1] * 2), fps=fps)


def well(f, t, cx, cy, rx, ry, a, b, heat=0.0, seed=5.0) -> None:
    if rx < 1.5: return
    s = (1 - np.hypot((f.x - cx) / rx, (f.y - cy) / ry)) * ry + 2.0 * (noise(f.x * 0.22 + t * 1.5, f.y * 0.5) - 0.5); abyss(f, s, a, t, heat, seed, right=b, cx=cx, light=(0.0, -1.0), flow=(0, 14), stars=0.02)


def lights(f, t, cx, cy, spread, tall, a, b, n=7, w=1.7) -> None:
    """Light standing up out of the hole. t 0..1"""
    if not 0 < t < 1: return
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 2 * spread / n + 0.35 * spread * math.sin(i * 5 + 1); z = (0.5 + 0.5 * abs(math.sin(i * 7.7 + 1))) * tall * math.sin(math.pi * t ** 0.6); tn = a if (x < cx or not b) else b
        if z > 3: thread(f, [(x, cy + 1), (x + (x - cx) * 0.12, cy - z * 0.5), (x + (x - cx) * 0.28, cy - z)], w * (0.45 + 0.75 * abs(math.sin(i * 3.1 + 2))) * (1 - 0.6 * t), 0.3, (tn[3], tn[4], tn[5]))


FORMS = {"": (TOTAL, None), "_twin": (SUN, MOON)}


def home(sfx: str) -> None:
    a, b = FORMS[sfx]; w, h, cx, cy = 176, 200, 76.0, 182.0; hole = (33.0, 1.0); fr = []; T0 = th.IMPACT[1] + th.OUT; T1 = th.IMPACT[3] + th.BACK
    def hip(T):
        n = 1 if T < th.IMPACT[1] + 0.19 else (2 if T < th.IMPACT[2] + 0.29 else 3); n = 2 if n == 1 and T > th.IMPACT[2] + th.SPAN[2][0] else n; n = 3 if T > th.IMPACT[3] + th.SPAN[3][0] else n
        c = fig.d["anims"]["atk_through_%d" % n]; p = vp.sample(c, min(c["duration"], max(0, T - th.IMPACT[n] - th.SPAN[n][0]))); x, y = fig.at(p, "tail_a", (0, 0), UP, cx, cy); return x - cx, y - cy
    N = int((T1 - T0) * 30)
    for k in range(N):
        T = T0 + (k + 0.5) / 30; f = Frame(w, h); hx, hy = hip(T); t = T - th.IMPACT[1]; e = T - th.IMPACT[3]; H = (hx, hy)
        rest = [H, (hx + 26, hy + 30), (hx + 46, hy + 18), (hx + 32, hy - 16)]; high = [H, (hx + 42, hy + 16), (hx + 54, hy - 78), (hx - 6, hy - 98)]; high2 = [H, (hx + 46, hy + 14), (hx + 60, hy - 82), (hx + 6, hy - 110)]
        arc = [H, (hx + 20, hy - 60), (hole[0] + 12, hy - 66), (hole[0], 12)]; taut = [H, (hx + 14, hy - 38), (hole[0] + 3, hy - 40), (hole[0], 12)]; slack = [H, (hx + 24, hy - 78), (hole[0] + 20, hy - 72), (hole[0], 12)]
        ks = [(-1.36, rest), (-1.08, high), (-0.98, high2, "o"), (-0.89, arc, "i"), (-0.2, slack), (0.0, taut, "i"), (0.22, arc), (0.44, slack), (0.62, taut, "i"), (0.86, arc), (1.45, slack), (1.62, [H, (hx + 14, hy - 20), (hole[0] - 4, hy - 26), (hole[0], 12)], "s"), (1.70, taut, "i"), (1.95, arc), (2.14, high, "o"), (2.5, rest)]
        pts = bez(keyed(ks, t)) + np.array([cx, cy]); inn = -0.90 < t < 1.98; g = 1.0 + 0.4 * math.exp(-max(0, t + 0.9) * 8) if inn else 0.0
        if inn or -1.0 < t < 2.3:
            z = sm((t + 1.0) / 0.12) * (1 - sm((t - 2.0) / 0.28)); well(f, t + 3, cx + hole[0], cy + hole[1], 17 * z * max(1, g), 4.6 * z * max(1, g), a, b, 0.6 * max(0, g - 1))
        lights(f, (t + 0.9) / 0.34, cx + hole[0], cy, 13, 50, a, b); lights(f, (t - 1.97) / 0.3, cx + hole[0], cy, 12, 40, a, b)
        run = 0 if t < -0.88 else (90 * (min(t, -0.25) + 0.88) if t < 1.7 else 57 - 150 * (t - 1.7)); spine(f, pts, 6.2, 3.0 if not inn else 4.6, t + 3, a, b, cx + 10, run, not inn, floor=cy + hole[1] + 1.5 if inn else 1e9, out=-1, vel=(0, 0))
        fr.append(f)
    keep2("home" + sfx, fr, (cx, cy), 30.0)


def under(sfx: str) -> None:
    """Clock 0 = 0.62 s before the first blow."""
    a, b = FORMS[sfx]; w, h, cx, cy = 130, 60, 62.0, 46.0; B = [0.62, 0.62 + 0.62, 0.62 + 1.70]; sets = [], []
    for k in range(int((B[2] + 0.75) * 30)):
        t = (k + 0.5) / 30; z = sm(t / 0.4) * (1 - sm((t - B[2] - 0.38) / 0.34)); kick = sum(math.exp(-max(0, t - q + 0.3) * 7) * (t > q - 0.3) for q in B[:2]) + 1.3 * math.exp(-max(0, t - B[2]) * 6) * (t > B[2]); boil = sm((t - B[2] + 0.8) / 0.6) * (t < B[2] + 0.1)
        f = Frame(w, h); well(f, t, cx, cy, 44 * z * (1 + 0.10 * kick), (7.6 + 1.5 * boil) * z * (1 + 0.2 * kick), a, b, 0.5 * kick + 0.5 * boil)
        for q, x in ((B[0] - 0.36, 34), (B[1] - 0.32, -36)): lights(f, (t - q) / 0.3, cx + x, cy, 11, 40, a, b, 5)
        sets[0].append(f)
    save(OUT, "under" + sfx, sets[0], (cx, cy), fps=30.0)


W, H, CX, CY = 188, 168, 84.0, 152.0
LASH = {1: ([(-0.34, [(34, 3), (34, -2), (34, -7), (34, -12)]), (-0.20, [(34, 3), (38, -44), (72, -58), (52, -96)], "o"), (-0.09, [(34, 3), (44, -52), (84, -74), (50, -108)], "s"), (0.0, [(34, 3), (54, -66), (44, -96), (-3, -44)], "i"), (0.35, [(34, 3), (52, -60), (36, -90), (-9, -36)], "o")],
            [(0.0, [(34, 3), (54, -66), (44, -96), (-3, -44)]), (0.12, [(34, 3), (50, -52), (18, -66), (-30, -14)], "o"), (0.40, [(34, 6), (36, 2), (35, 0), (34, 4)], "s")],
            [(0.0, [(34, 3), (54, -66), (44, -96), (-3, -44)]), (0.10, [(34, 3), (40, -54), (58, -96), (86, -104)], "o"), (0.24, [(34, 3), (46, -46), (76, -72), (88, -60)], "s"), (0.44, [(34, 6), (36, 2), (35, 0), (34, 4)], "s")]),
        2: ([(-0.34, [(-36, 3), (-36, -2), (-36, -7), (-36, -12)]), (-0.20, [(-36, 3), (-46, -30), (-58, -62), (-30, -88)], "o"), (-0.09, [(-36, 3), (-48, -30), (-64, -72), (-38, -100)], "s"), (0.0, [(-36, 3), (-56, -40), (-52, -92), (6, -48)], "i"), (0.35, [(-36, 3), (-54, -36), (-46, -86), (13, -42)], "o")],
            [(0.0, [(-36, 3), (-56, -40), (-52, -92), (6, -48)]), (0.12, [(-36, 3), (-50, -30), (-16, -76), (36, -20)], "o"), (0.40, [(-36, 6), (-36, 2), (-36, 0), (-36, 4)], "s")],
            [(0.0, [(-36, 3), (-56, -40), (-52, -92), (6, -48)]), (0.10, [(-36, 3), (-40, -50), (-44, -90), (-50, -112)], "o"), (0.24, [(-36, 3), (-46, -40), (-54, -70), (-58, -60)], "s"), (0.44, [(-36, 6), (-36, 2), (-36, 0), (-36, 4)], "s")])}


def lash(n: int, what: int, sfx: str) -> None:
    a, b = FORMS[sfx]; ks = LASH[n][what]; t0, t1 = ks[0][0], ks[-1][0]; fr = []; r = np.random.default_rng(6 + n); prev = None
    bits = [(r.uniform(0.35, 1.0), r.uniform(-120, 160), r.uniform(-190, -20), r.uniform(-12, 12), r.uniform(1.6, 3.4)) for _ in range(18)]
    for k in range(int(round((t1 - t0) * 60))):
        t = t0 + (k + 1) / 60; f = Frame(W, H); pts = bez(keyed(ks, t)) + np.array([CX, CY]); u = (t - t0) / (t1 - t0)
        if what == 0 and -0.075 < t < 0.10:      # the way the blade has come: a torn slit in the air
            s = np.full_like(f.x, -9.0); q = [bez(keyed(ks, z))[-1] + np.array([CX, CY]) for z in np.linspace(max(-0.085, t - 0.08), min(t, 0.0), 12)]
            for i in range(11): s = np.maximum(s, capsule(f, *q[i], *q[i + 1], 5.2 * (i / 11) ** 0.6 * (1 - max(0, t) * 9), 5.2 * ((i + 1) / 11) ** 0.6 * (1 - max(0, t) * 9)))
            abyss(f, s + 1.5 * (noise(f.x * 0.4, f.y * 0.4 + t * 6) - 0.5), a, t, 0.9, 2.0, right=b, cx=CX, stars=0.03)
        spine(f, pts, 5.8, 2.9, t + 2, a, b, CX + (12 if n == 1 else -12), 60 * (t - t0) * (1 if what == 0 and t < -0.09 else 0.2), floor=CY + 2.5, vel=tuple((bez(keyed(ks, t + 0.008))[-1] - bez(keyed(ks, t - 0.008))[-1]) / 0.016 * 1.0), out=1 if n == 1 else -1)
        if what == 2:
            hit = np.array([CX - 3 if n == 1 else CX + 6, CY - 46.0])
            for i, (u0, vx, vy, sp, z) in enumerate(bits):
                e = t; x, y = hit[0] + vx * e * (1 if n == 1 else -1), hit[1] + vy * e + 300 * e * e; an = sp * e + i
                if y < CY and e < 0.25 + 0.2 * u0: c, sn = math.cos(an) * z, math.sin(an) * z; f.poly([(x + c * 1.5, y + sn * 1.5), (x - sn, y + c), (x - c, y - sn), (x + sn * 0.8, y - c * 0.8)], BONE[1 + i % 3]); f.line(x + c * 1.5, y + sn * 1.5, x - sn, y + c, 0.8, 0.8, a[4] if (i % 2 or not b) else b[4])
        fr.append(f)
    keep2("lash_%d%s%s" % (n, ("", "_out", "_off")[what], sfx), fr, (CX, CY))


def spear(front: bool, sfx: str) -> None:
    """Clock 0 = 0.86 s before the blow."""
    a, b = FORMS[sfx]; B = 0.86; w, h, cx, cy = 176, 200, 88.0, 176.0; fr = []; r = np.random.default_rng(23); TURNS = 2.3
    slab = [(r.uniform(-24, 24), r.uniform(150, 300), r.uniform(4, 8), r.uniform(2.4, 4), r.uniform(-8, 8), r.uniform(0, 3), i % 2) for i in range(14)] + [(r.uniform(-20, 20), r.uniform(240, 420), r.uniform(1.4, 2.8), r.uniform(1, 2), r.uniform(-14, 14), 0, i % 2) for i in range(16)]
    for k in range(int((B + 0.72) * 60)):
        t = (k + 1) / 60; e = t - B; f = Frame(w, h)
        if e < -0.035:      # it winds round his legs and draws tight
            g = sm(t / 0.46); R = 37 - 19 * sm((t - 0.2) / 0.46) - 2.5 * sm((t - 0.70) / 0.14) + 0.7 * math.sin(t * 70) * (t > 0.66); th_ = np.linspace(0.25, 0.25 + 2 * math.pi * TURNS * max(0.05, g), 110); rise = np.linspace(0, 1, 110) * g
            pts = np.stack([cx + R * np.cos(th_) * (1 - 0.14 * rise), cy + 1 - 25 * rise + R * 0.27 * np.sin(th_)], 1); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); near = lambda s: (math.sin(np.interp(s, d, th_)) > 0) == front
            spine(f, pts, 5.0, 2.7, t, a, b, cx, 46 * t, keep=near, floor=cy + 9, out=-1)
        else:
            up = 1 - (1 - min(1, (e + 0.045) / 0.075)) ** 3; down = sm((e - 0.30) / 0.36); tall = 132 * up * (1 - down); sway = 5 * math.sin(e * 13) * math.exp(-e * 3)
            if not front and tall > 6: spine(f, bez([(cx + 2, cy + 8), (cx + 8 + sway, cy - tall * 0.33), (cx - 8 - sway, cy - tall * 0.66), (cx + 1, cy + 4 - tall)]), 8.8, 2.8, t, a, b, cx, 200 * e * (e < 0.1) - 60 * down, floor=cy + 4, vel=(0, -1500 * (e < 0.05) + 500 * (e > 0.34)), big=1.9)
        if not front: lights(f, (e + 0.03) / 0.42, cx, cy, 36, 128, a, b, 8, 3.0)
        if front and e > -0.02:
            q = np.abs(f.x - cx); A = 40 * max(0, math.sin(math.pi * min(1, (e + 0.02) / 0.42) ** 0.5)); n = noise(f.x * 0.3 + 9, np.full_like(f.x, 4 + t)); s = np.minimum(A * np.exp(-((q - 14 - 40 * e) / 11) ** 2) * (0.1 + 2.1 * np.clip(n - 0.28, 0, 1) ** 1.3) - (cy + 4 - f.y) - 0.8, cy + 5 - f.y); abyss(f, s, a, t, max(0, 1 - e / 0.12), 4.0, right=b, cx=cx, light=(0, -1))
        for x0, v, z, y1, sp, q0, sd in slab:
            if sd != front or e <= 0: continue
            y = cy + (3 if front else -3) - v * e + 430 * e * e; x = cx + x0 + x0 * 3.4 * e
            if y > cy + 4 and e > 0.05: continue
            an = q0 + sp * e; c, sn = math.cos(an), math.sin(an); ax, bx = z * c, y1 * (0.45 + 0.55 * abs(math.sin(an * 1.3 + q0))); P = lambda u_, v_: (x + ax * u_ - bx * v_ * sn, y + z * sn * 0.7 * u_ + bx * v_); quad = [P(-1, -0.8), P(0.85, -1), P(1, 0.7), P(-0.75, 1)]
            f.poly(quad, STONE[0]); f.poly([(x + (p[0] - x) * 0.72, y - 0.7 + (p[1] - y) * 0.72) for p in quad], STONE[1] if (an % 3) < 1.6 else STONE[2])
            if z > 3.5: f.line(*quad[0], *quad[1], 1.1, 0.8, STONE[3]); f.line(*quad[3], *quad[2], 1.3, 0.9, (a if x < cx or not b else b)[4])
        fr.append(f)
    keep2("spear_%s%s" % ("front" if front else "back", sfx), fr, (cx, cy))


CUTS = {"gash_t1": ([(30, -22, -26, 16, 6.2, -5), (22, 4, -10, 30, 2.4, 3)], [(196, 330, 5.4, .44), (180, 380, 6.6, .48), (164, 290, 4.6, .4), (214, 230, 3.4, .36)]),
        "gash_t2": ([(-32, -26, 28, 20, 6.2, 5), (-24, 6, 8, 32, 2.4, -3)], [(-16, 330, 5.4, .44), (0, 380, 6.6, .48), (16, 290, 4.6, .4), (-34, 230, 3.4, .36)]),
        "gash_t3": ([(3, 46, -4, -50, 9.0, 4), (-15, 34, -20, -16, 3.0, -3), (17, 30, 22, -22, 3.4, 3)], [(-92, 330, 6.0, .46), (-74, 380, 7.0, .5), (-112, 340, 5.6, .46), (-55, 260, 4.4, .42), (-130, 250, 4.0, .4)])}


def main() -> None:
    A = {"home": home, "under": under, "spear": lambda s: (spear(True, s), spear(False, s))}
    for n in (1, 2): A["lash_%d" % n] = lambda s, n=n: [lash(n, q, s) for q in range(3)]
    for n, c in CUTS.items(): A[n] = lambda s, n=n, c=c: gash(n, *c, tones=FORMS[s], sfx=s)
    for n in ONLY or [x + s for x in A for s in FORMS]:
        s = "_twin" if n.endswith("_twin") else ""; A[n[: len(n) - len(s)]](s)


if __name__ == "__main__": main()
