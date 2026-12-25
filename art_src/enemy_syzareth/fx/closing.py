"""The Closing Night: python -I closing.py <rig dir> <out dir> [names]. The walls are his own wing pictures, the bite his own skull, grown; the night burns off their edges.
  wing_1 / _2 / _3 (until the defence), _out (drawn back), _off (thrown back by a parry); 3 has only _out: it shuts      stroke_1 / _2 / _3 the night the claws tear, before the hero
  eyes       in the black, nearer each time, then the open jaws (behind him)      jaws (before him, until the defence)      bite   they shut and are gone      lift   the night is torn off"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure import UP, Figure  # noqa: E402
import syzareth_closing as cl  # noqa: E402
import syzareth_pose as vp  # noqa: E402
from figure import field  # noqa: E402
from hunt import STONE, gash, sm  # noqa: E402
from kit import Frame, save  # noqa: E402
from umbra import TOTAL, VOID, abyss, capsule, noise, smoke, thread  # noqa: E402

RIG, OUT, ONLY = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
fig = Figure(RIG); W, H, HX, HY = 232, 164, 60.0, 152.0; BX = HX + 561.6 / 4.96; OWN = 2 * 0.9594 / 4.96


def epx(a: np.ndarray) -> np.ndarray:
    """Twice as large with its slopes kept clean (Scale2x)."""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0))); c, u, d, l, r = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; q = lambda x, y: (x == y).all(-1)
    o = np.repeat(np.repeat(a, 2, 0), 2, 1); ok = ~q(u, d) & ~q(l, r)
    for (i, j), m, s in (((0, 0), q(l, u), l), ((0, 1), q(u, r), r), ((1, 0), q(l, d), l), ((1, 1), q(d, r), r)): k = ok & m; o[i::2, j::2][k] = s[k]
    return o


def part(name: str) -> np.ndarray:
    i = np.asarray(Image.open(RIG / fig.P[name]["texture"]).convert("RGBA")); n = fig.d["flicker"]["frames"]; i = i[:, : i.shape[1] // n] if name in fig.d["flicker"]["parts"] else i; return epx(i[::4, ::4])      # a texel stays 2 rig px, half of one of his pixels


SK = Path(__file__).resolve().parents[1] / "source/skull_256"; PP = dict(fig.P, **json.loads((SK / "joints.json").read_text()))      # the great skull needs more than the ten pixels of his face: it is the skull of his first, finer pictures
NAMES = [n for n in fig.P if n.startswith("wing")] + ["head", "jaw", "horn_l"]; RAW = {n: part(n) if n.startswith("wing") else np.asarray(Image.open(SK / (n + ".png")).convert("RGBA")) for n in NAMES}
_all = np.concatenate([RAW[n].reshape(-1, 4) for n in NAMES]); _pal = Image.fromarray(_all[None, _all[:, 3] > 100, :3].astype(np.uint8)).quantize(150, dither=Image.Dither.NONE)      # one byte a pixel: 150 colours for him, the rest for the night
TEX = {}
for _n, _a in RAW.items(): _q = np.asarray(Image.fromarray(_a[..., :3]).quantize(palette=_pal, dither=Image.Dither.NONE).convert("RGB")); TEX[_n] = epx(epx(np.dstack([_q, np.where(_a[..., 3] > 100, 255, 0).astype(np.uint8)])))
rot = lambda d: np.array([[math.cos(math.radians(d)), -math.sin(math.radians(d))], [math.sin(math.radians(d)), math.cos(math.radians(d))]])


def lay(f: Frame, name: str, M: np.ndarray, at: np.ndarray, dim=None) -> np.ndarray:
    """One picture, its joint on `at`, through M (cells for a texel). Returns where it is."""
    t = TEX[name]; p = PP[name]; piv = np.array([(p["pivot"][i] - p["origin"][i]) / 2 for i in (0, 1)]); I = np.linalg.inv(M); dx, dy = f.x - at[0], f.y - at[1]
    u = np.floor((I[0, 0] * dx + I[0, 1] * dy + piv[0]) * 4).astype(int); v = np.floor((I[1, 0] * dx + I[1, 1] * dy + piv[1]) * 4).astype(int); k = (u >= 0) & (v >= 0) & (u < t.shape[1]) & (v < t.shape[0]); s = t[np.clip(v, 0, t.shape[0] - 1), np.clip(u, 0, t.shape[1] - 1)]; k &= s[..., 3] > 100
    if dim is not None: k = k & dim
    f.a[k] = s[k]; return k


def wing(f: Frame, side: str, root, sc: float, a: float, m: float, t: float, T: float, fade: float = 0.0, burn: float = 1.0) -> np.ndarray:
    """a, m, t: turns of the arm, the hand and the outer finger, + clockwise on the screen. fade 0..1: the night eats it from the edges. Returns the tip of the outer claw."""
    pre = "wing_%s_" % side; A = rot(a) * sc; root = np.array(root, float); g = Frame(f.a.shape[1], f.a.shape[0]); J = lambda n: root + A @ np.array([(fig.P[pre + n]["pivot"][i] - fig.P[pre + "arm"]["pivot"][i]) / 2 for i in (0, 1)])
    where = np.zeros(f.x.shape, bool)
    for n, d in (("mid", m), ("tip", t), ("arm", 0.0)): where |= lay(g, pre + n, rot(d) @ A, J(n) if n != "arm" else root)
    s = field(where); n = noise(f.x * 0.10 + 3, f.y * 0.10 - T * 1.6)
    if fade > 0: s = s - 26 * fade + 22 * (n - 0.5) * min(1, fade * 3)
    if burn > 0 or fade > 0: abyss(f, smoke(f, s + 1.6 * burn + 3.0 * (noise(f.x * 0.2, f.y * 0.2 + T * 5) - 0.5), T, 9 * burn, 0.5 if side == "l" else -0.5, 4.0), TOTAL, T, 0.2, 5.0, stars=0.012, light=(-0.6 if side == "l" else 0.6, -0.7))
    k = where & (s > 1.2 if fade > 0 else True); f.a[k] = g.a[k]; o = J("tip"); c = np.array([-60.0, 34.0]) if side == "l" else np.array([80.0, 37.0]); return o + rot(t) @ A @ c


def key(ks: list, t: float) -> np.ndarray:
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (t0, a, *_), (t1, b, *e) in zip(ks, ks[1:]):
        if t <= t1: u = (t - t0) / (t1 - t0); u = {"i": u ** 2.8, "o": 1 - (1 - u) ** 2.8, "l": u}.get(e[0] if e else "s", u * u * (3 - 2 * u)); return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * u
    return np.array(ks[-1][1], float)


def shoulder(n: int, side: str) -> np.ndarray:
    """Where a wing is rooted as blow n lands; in the game the sheet hangs on that shoulder and moves with him."""
    c = fig.d["anims"]["atk_closing_%d" % n]; x, y = fig.at(vp.sample(c, -cl.SPAN[n][0]), "wing_%s_arm" % side, (0, 0), UP, 0.0, 0.0); return np.array([BX + x, HY + y])


# [scale, arm, hand, outer finger]
LOW_, HIGH_ = [1.42, -24, -20, -28], [1.44, 32, 20, 30]
N1 = [(-0.84, [OWN, 22, 4, 10]), (-0.36, [1.15, 74, 10, 24]), (-0.12, [1.30, 86, 14, 30], "s"), (0.0, [1.42, -14, -10, -14], "i"), (0.10, [1.44, -20, -16, -20], "o"), (0.36, [1.44, -19, -15, -18], "l")]
N1O = [(0.0, [1.44, -20, -16, -20]), (0.26, LOW_, "s"), (0.80, LOW_, "l")]
N1P = [(0.0, [1.44, -20, -16, -20]), (0.09, [1.42, 26, 22, 32], "o"), (0.34, LOW_, "s"), (0.80, LOW_, "l")]
N2 = [(-0.37, LOW_), (-0.14, [1.30, -56, -50, -84]), (-0.09, [1.30, -58, -52, -87], "l"), (0.0, [1.44, -17, -1, 4], "i"), (0.10, [1.46, 14, 14, 24], "o"), (0.36, [1.46, 17, 15, 25], "l")]
N2O = [(0.0, [1.46, 14, 14, 24]), (0.20, HIGH_, "o"), (0.70, HIGH_, "l")]
N2P = [(0.0, [1.46, 14, 14, 24]), (0.09, [1.42, 62, 34, 46], "o"), (0.30, HIGH_, "s"), (0.70, HIGH_, "l")]
N3 = [(-0.54, HIGH_), (-0.12, [1.5, 90, 18, 28]), (0.0, [1.56, -4, -4, -6], "i"), (0.10, [1.60, -12, -10, -12], "o"), (0.62, [1.62, -14, -11, -13], "l")]
F3 = [(-0.54, [OWN, -30, -4, -14]), (-0.12, [1.34, -66, -16, -26]), (0.0, [1.50, 24, 10, 14], "i"), (0.10, [1.56, 36, 16, 20], "o"), (0.62, [1.58, 39, 17, 21], "l")]
WAYS = {1: ("l", {"": N1, "_out": N1O, "_off": N1P}), 2: ("l", {"": N2, "_out": N2O, "_off": N2P}), 3: ("l", {"": N3}), 4: ("r", {"": F3})}      # 4: the right wing in the third blow


def walls(n: int, what: str) -> None:
    side, ways = WAYS[n]; ks = ways[what]; hit = min(n, 3); fr = []; t0, t1 = ks[0][0], ks[-1][0]; r = np.random.default_rng(n); bits = [(r.uniform(-90, 90), r.uniform(-150, 10), r.uniform(1.5, 4), r.uniform(-10, 10)) for _ in range(16)]; w, h, dy = 268, 190, 26.0; S = shoulder(hit, side) + np.array([0, dy]); still = next((k[0] for k, q in zip(ks[1:], ks[2:]) if k[1] == q[1]), 9.0)
    for k in range(int(round((t1 - t0) * 60))):
        t = t0 + (k + 1) / 60; f = Frame(w, h); T = cl.IMPACT[hit] + (min(t, still) if what else t); p = key(ks, t); wing(f, side, S, p[0], p[1], p[2], p[3], T)
        if n >= 3 and t > 0.10:      # shut: the light under the skin of the walls goes out
            g = sm((t - 0.10) / 0.34); q = noise(f.x * 0.06, f.y * 0.06 + 4) < 1.3 * g - 0.1; on = f.a[..., 3] > 0; c = f.a[on, :3].astype(float); v = np.maximum(1, c.max(1, keepdims=True)); f.a[on, :3] = c * (np.floor(v / 24) * 24 / v) // 8 * 8
            if n == 3: f.put(q, VOID)
            else: f.put(q & on, VOID)
        f.a[f.y > HY + dy + 8] = 0
        if what == "_off":
            for i, (vx, vy, z, sp) in enumerate(bits):
                x, y = HX + 6 + vx * t, HY + dy - 34 + vy * t + 260 * t * t; an = sp * t + i
                if y < HY + dy and t < 0.4: f.poly([(x + z * 1.6 * math.cos(an), y + z * 1.6 * math.sin(an)), (x - z * math.sin(an), y + z * math.cos(an)), (x - z * math.cos(an), y - z * math.sin(an))], (30, 24, 28)); f.line(x + z * 1.6 * math.cos(an), y + z * 1.6 * math.sin(an), x - z * math.sin(an), y + z * math.cos(an), 0.9, 0.9, TOTAL[4])
        fr.append(f)
    save(OUT, "wing_%d%s" % (n, what), fr, tuple(S))


def stroke(n: int) -> None:
    """The air the claws have cut, before the hero: a torn arc that follows the tip; dust where they meet the floor."""
    fr = []; ps = {}
    for t in np.arange(-0.13, 0.02, 0.004):
        f0 = Frame(4, 4); ps[round(float(t), 3)] = [wing(f0, WAYS[m][0], shoulder(n, WAYS[m][0]), *key(WAYS[m][1][""], t), 0.0, burn=0) for m in (n,)]
    ts = sorted(ps); r = np.random.default_rng(n + 9); dust = [(r.uniform(-1, 1), r.uniform(20, 70), r.uniform(1, 3)) for _ in range(26)]
    for k in range(24):
        t = -0.075 + (k + 1) / 60; f = Frame(W, H); s = np.full_like(f.x, -9.0); die = sm((t - 0.03) / 0.2)
        for j in range(len(ps[ts[0]])):
            q = [ps[z][j] for z in ts if t - 0.11 - 0.05 * die <= z <= t + 0.004 and ps[z][j][0] < HX + 58]
            for i in range(len(q) - 1):
                u = (i + 1) / len(q); w = 8.5 * u ** 0.8 * math.sin(math.pi * min(1, 0.25 + 0.75 * u)) ** 0.4 * (1 - die) + 0.6 * (1 - die)
                if np.hypot(*(q[i + 1] - q[i])) > 0.05: s = np.maximum(s, capsule(f, *q[i], *q[i + 1], w, w))
        s = np.where(s > -5, s + 5 * (noise(f.x * 0.16, f.y * 0.16 + t * 9) - 0.5), s); abyss(f, s, TOTAL, t + 1, 0.9 * (1 - die), 2.0, stars=0.04, flow=(20, 20), glow=1.4)
        if t > 0:
            for a, v, z in dust:
                x, y = HX + a * (14 + v * 1.6 * t ** 0.6 * 1.6), HY + 1 - abs(math.sin(a * 9)) * 16 * math.sin(min(1, t / 0.32) * math.pi); zz = z * (1 - t / 0.33)
                if zz > 0.3: f.disc(x, y, zz, STONE[2] if a > 0 else STONE[3], 0.7)
        fr.append(f)
    save(OUT, "stroke_%d" % n, fr, (HX, HY))


_h = TEX["head"]; _r, _g, _b = (_h[..., q].astype(int) for q in range(3)); _yy, _xx = np.mgrid[0:_h.shape[0], 0:_h.shape[1]]; EYES = (_h[..., 3] > 0) & (_r > 105) & (_r > _g * 1.75) & (_yy > 0.44 * _h.shape[0]) & (_yy < 0.86 * _h.shape[0])
_th = RAW["head"]; _n = int(_th.shape[0] * 0.855); _t = TEX["head"][_n * 4:][::-1].copy(); TEETH = _t      # his lower teeth: the upper ones turned over


def skull(f: Frame, at, sc: float, gape: float, only_eyes: bool = False, tilt: float = 0.0, lit: float = 1.0, lower: bool = True, T: float = 0.0) -> None:
    """`at`: the middle between the jaws. gape: cells between them."""
    M = rot(tilt) * sc; H0 = PP["head"]; at = np.array(at, float); up = at + np.array([5.0 * sc, -gape / 2 + 2 * sc])      # the head's joint lies behind the jaw's hinge
    if only_eyes:
        keep = TEX["head"]; g = keep.copy(); l = np.clip((_r - 105) / 95.0 + _g / 160.0, 0, 1); g[..., :3] = np.where(l[..., None] > 0.62, TOTAL[5], np.where(l[..., None] > 0.30, TOTAL[4], TOTAL[3])); g[~EYES, 3] = 0; TEX["head"] = g; lay(f, "head", M, up); TEX["head"] = keep; return
    cx, cy = up + M @ np.array([5.0, -34.0]); r = np.hypot(f.x - cx, f.y - cy) / sc; th = np.arctan2(f.y - cy, f.x - cx)      # the corona that burns behind him
    if lower:
        s = 25.4 + 7.5 * (noise(th * 5.1 + 20, r * 0.10 - T * 3.0) - 0.35) + 4.0 * (noise(th * 13.0 + 60, r * 0.2 - T * 6.0) - 0.5) - r; ring = r > 21.6
        for w, c in ((0.0, TOTAL[1]), (1.2, TOTAL[2]), (2.6, TOTAL[3]), (3.9, TOTAL[4]), (4.8, TOTAL[5])): f.put(ring & (s > w), c)
    horn = (np.array(PP["horn_l"]["pivot"]) - H0["pivot"]) / 2; lay(f, "horn_l", M, up + M @ horn); jaw = (np.array(PP["jaw"]["pivot"]) - H0["pivot"]) / 2
    if lower: lay(f, "jaw", rot(-gape * 0.16) @ M, up + M @ jaw + np.array([0, gape]))
    if lower and gape > 6:
        TEX["_t"] = TEETH; PP["_t"] = {"pivot": [H0["pivot"][0], H0["origin"][1] + _t.shape[0] / 2], "origin": H0["origin"]}; lay(f, "_t", rot(-gape * 0.05) @ M @ np.diag([0.92, 1.0]), up + np.array([0, gape + 1.0 * sc]))
    lay(f, "head", M, up)
    if lit < 1:      # it comes out of the black: only what the fire of its eyes reaches
        g = np.hypot(f.x - at[0], f.y - (up[1] - 14 * sc)) / (26 * sc) + 0.7 * (noise(f.x * 0.12, f.y * 0.12 + T) - 0.5); f.a[(f.a[..., 3] > 0) & (g > lit * 1.5)] = 0


# the way of the eyes: (time, x from the hero, y of the jaws' middle, size) and when they are open
EY = [(-1.24, 100, 88, 0.55, 0.40), (-0.78, 52, 92, 1.05, 0.30), (-0.42, 22, 96, 1.7, 0.16)]


def eyes() -> None:
    fr = []
    for k in range(int(1.55 * 60)):
        t = -1.28 + (k + 1) / 60; f = Frame(W, H)
        for t0, dx, y, sc, life in EY:
            u = (t - t0) / life
            if 0 < u < 1:
                g = Frame(W, H); skull(g, (HX + dx, y - 6 * u), sc * (1 + 0.10 * u), 0.0, True); op = min(1, 6 * u, 5 * (1 - u)); my = np.nonzero(g.a[..., 3])[0]
                if len(my): c = (my.min() + my.max()) / 2; hgt = (my.max() - my.min()) / 2 + 1; g.a[np.abs(f.y - c) > hgt * op] = 0
                q = g.a[..., 3] > 0; f.a[q] = g.a[q]
                if op > 0.6 and q.any(): d = field(q); h = (d <= 0) & (d > -1.0 - 1.3 * sc) & (noise(f.x * 0.4, f.y * 0.4 + t * 9) > 0.40); f.put(h, TOTAL[1]); f.put(h & (d > -1.1), TOTAL[2])
        if t > -0.25:      # the throat, behind the hero
            p = jawkey(t); s = (1 - np.hypot((f.x - HX - p[0]) / (24 * p[2] / 2.1), (f.y - p[1]) / (p[3] / 2 + 9))) * 24 + 20 * (noise(f.x * 0.12, f.y * 0.12 + t * 4) - 0.55); abyss(f, s, TOTAL, t + 2, 0.3, 8.0, light=(0, 0.3), stars=0.03, flow=(0, 60)); core = 1 - np.hypot((f.x - HX - p[0]) / 13, (f.y - p[1]) / (p[3] * 0.30 + 1)); n = noise(f.x * 0.2, f.y * 0.2 + t * 14)
            f.put((core + 0.8 * (n - 0.5) > 0.25) & (s > 3), TOTAL[2]); f.put((core + 0.8 * (n - 0.5) > 0.5) & (s > 3), TOTAL[3]); f.put((core + 0.8 * (n - 0.5) > 0.78) & (s > 3), TOTAL[4])
        fr.append(f)
    save(OUT, "eyes", fr, (HX, HY))


JW = [(-0.26, [30, 100, 1.75, 8]), (-0.10, [3, 104, 2.15, 88], "o"), (-0.055, [1, 104, 2.2, 92], "l"), (0.0, [0, 124, 2.2, 50], "i"), (0.05, [0, 125, 2.2, 47], "o"), (0.36, [0, 125, 2.2, 49], "l")]
jawkey = lambda t: key(JW, t)


def jaws() -> None:
    fr = []
    for k in range(int(0.62 * 60)):
        t = -0.26 + (k + 1) / 60; f = Frame(W, H); p = jawkey(t); j = 0.8 * math.sin(t * 95) * (t > 0); skull(f, (HX + p[0] + j, p[1]), p[2], p[3], lit=min(1.0, 0.35 + (t + 0.26) * 6), T=t); fr.append(f)
    save(OUT, "jaws", fr, (HX, HY))


def bite() -> None:
    """They shut on him, or on nothing; then the skull goes to pieces of night."""
    fr = []; r = np.random.default_rng(3); chip = [(r.uniform(-120, 120), r.uniform(-190, 30), r.uniform(1.2, 3.0), r.uniform(-12, 12)) for _ in range(26)]
    for k in range(40):
        t = (k + 1) / 60; f = Frame(W, H); g = Frame(W, H); gape = 49 * (1 - min(1, t / 0.05)) ** 1.5 + 3; skull(g, (HX + 1.2 * math.sin(t * 110) * math.exp(-t * 9), 125 + 5 * min(1, t / 0.05)), 2.2, gape); on = g.a[..., 3] > 0; s = field(on); u = sm((t - 0.13) / 0.40); s = s - 34 * u + 30 * (noise(f.x * 0.10, f.y * 0.10 + 2 - t * 1.5) - 0.5) * min(1, u * 4)
        if u > 0: abyss(f, smoke(f, s + 2.5, t, 11, 0.2), TOTAL, t, 0.4, 9.0, stars=0.03)
        q = on & (s > 0.8 if u > 0 else True); f.a[q] = g.a[q]
        for vx, vy, z, sp in chip:
            x, y = HX + 0.12 * vx + vx * t, HY - 26 + vy * t + 330 * t * t; an = sp * t
            if 0.03 < t < 0.42 and y < HY + 2: f.poly([(x + z * 1.5 * math.cos(an), y + z * 1.5 * math.sin(an)), (x - z * math.sin(an), y + z * math.cos(an)), (x - z * math.cos(an), y - z * math.sin(an))], (222, 204, 158) if z > 2 else (158, 136, 100))
        fr.append(f)
    save(OUT, "bite", fr, (HX, HY))


def lift() -> None:
    """The night comes apart from the middle and is drawn back to him."""
    fr = []
    for k in range(int(0.75 * 60)):
        t = (k + 1) / 60; u = t / 0.72; f = Frame(W, H); n = 0.6 * noise(f.x * 0.045 + 3, f.y * 0.06) + 0.4 * noise(f.x * 0.13, f.y * 0.16 + t); d = np.hypot((f.x - BX) / 190, (f.y - 80) / 120); s = (n + 0.55 * (1 - d) - 1.45 * sm(u) - 0.02) * 26; abyss(f, s, TOTAL, t, 0.5, 6.0, light=(-0.9, -0.2), stars=0.006, flow=(-90 * u, 0)); f.put((s > 5 + 5 * n) & (noise(f.x * 0.05 + 40, f.y * 0.05) < 0.74), VOID); f.a[f.y > HY + 8] = 0; fr.append(f)
    save(OUT, "lift", fr, (HX, HY))


CUTS = {"gash_n1": ([(30, -40, -14, 24, 8.4, -5), (38, -20, 4, 28, 3.0, -4), (14, -40, -26, 6, 3.4, -4)], [(150, 330, 5.4, .44), (164, 380, 6.6, .48), (138, 290, 4.6, .4)]),
        "gash_n2": ([(34, 24, -26, -30, 8.4, 5), (24, 32, -34, -8, 3.0, 4), (38, 4, -8, -40, 3.4, 4)], [(196, 330, 5.4, .44), (214, 380, 6.6, .48), (180, 290, 4.6, .4)]),
        "gash_n3": ([(32, -30, -28, 26, 7.4, -4), (-32, -30, 28, 26, 7.4, 4)], [(196, 340, 6.0, .46), (-16, 340, 6.0, .46), (214, 260, 4.4, .42), (-34, 260, 4.4, .42)]),
        "gash_n4": ([(-26, -30, -20, 20, 5.0, -3), (-9, -36, -7, 26, 6.4, -2), (9, -36, 7, 26, 6.4, 2), (26, -30, 20, 20, 5.0, 3)], [(-92, 330, 6.0, .46), (-70, 380, 7.0, .5), (-112, 340, 5.6, .46), (-40, 280, 4.4, .42), (-140, 280, 4.4, .42)])}


def main() -> None:
    A = {"wing_1": lambda: [walls(1, w) for w in ("", "_out", "_off")], "wing_2": lambda: [walls(2, w) for w in ("", "_out", "_off")], "wing_3": lambda: walls(3, ""), "wing_4": lambda: walls(4, ""), "eyes": eyes, "jaws": jaws, "bite": bite, "lift": lift, "gash_n": lambda: [gash(n, *c) for n, c in CUTS.items()], "stroke": lambda: [stroke(n) for n in (1, 2, 3)]}
    for n in ONLY or A: A[n]()


if __name__ == "__main__": main()
