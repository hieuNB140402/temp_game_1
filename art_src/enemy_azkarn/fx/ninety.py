"""The Ninetieth Beat: python -I ninety.py <rig dir> <out dir> [names]. rise: the ring leaves him and is the eclipse; sky: it stands there (loop); shade_1..5: his shadow before it, from his own
clips, with the beat of the corona under it; cut_1..5: what its blade tears; still: the heart stops, only a hair of fire is left; dead (loop); part: the sun in two; fall: the last cut, in front;
gash_1..6 on the hero. Pivots: the hero's feet, or his chest. Clock: 0 = the blow (sky, rise: the first one)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from blade import PX, SHOW, Blade, vp  # noqa: E402
from char import CRACK, FACET, FINE, PITCH, HAZE, PLATE, SMOKE, SOFT, TONE, at, chip, smoke  # noqa: E402
from cuts import Trail, clamp, out3, wound  # noqa: E402
import azkarn_ninety as mv  # noqa: E402
from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame, save  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); W, H, O = 226, 150, (56.0, 130.0); C = np.array(mv.SUN); R = 41.0; GX, S = 60.0, 1.5; HOME = mv.HOME / 4.96; CX, CY = C + O
RAY = np.random.default_rng(90).random(48)


def corona(f: Frame, x: float, y: float, r: float, t: float, power: float, flare: float = 0.0, off=(0.0, 0.0), only=None) -> None:
    """The fire round a black sun: long torn streamers, not a ring; they lean and flow outwards. off, only: half a sun, moved."""
    X, Y = f.x - x, f.y - y; d = np.hypot(X, Y); a = np.arctan2(Y, X) / math.tau * 48 + 1.4 * np.sin(d / 13 - t * 2.2); i = np.floor(a).astype(int); u = a - i; u = u * u * (3 - 2 * u); n = RAY[i % 48] * (1 - u) + RAY[(i + 1) % 48] * u
    big = np.maximum(0, np.cos(np.arctan2(Y, X) * 4 + .5)) ** 7; g = at(FINE, f, int(-t * 14) * 3, int(t * 11) * 2); L = np.maximum(.5, r * (.07 + .50 * n ** 2.2 + .30 * big + flare * (.16 + .85 * n ** 3)) * power); v = np.exp(-np.maximum(0, d - r) / L) + (g - .5) * .20
    m = (d >= r - 1) & (power > .02)
    if only is not None: m &= only
    for col, k in ((WINE, .26), (RED, .40), (FIRE, .58), (GOLD, .76), (LIGHT, .92)): f.put(m & (v > k), col)


def disc(f: Frame, x: float, y: float, r: float, hot: float = 0.0, only=None) -> None:
    d = np.hypot(f.x - x, f.y - y); m = d < r; m = m if only is None else m & only; dx, dy = int(CX - x), int(CY - y); tone, crack = at(TONE, f, dx, dy), at(CRACK, f, dx, dy)
    f.put(m, PITCH); f.put(m & (tone > .62), INK); c = m & (crack < .5) & (d > r * (1 - .5 * hot) - 5 * at(SOFT, f, dx, dy)); f.put(c, WINE); f.put(c & (d > r * (1 - .28 * hot)) & (hot > .3), RED)


def rise() -> None:
    """-2.32: off his back; up and wider, a trail of fire behind it; as it stops the black runs together in it."""
    fr = []; a0 = np.array([HOME + 6.0, -67.0])
    for i in range(72):
        t = i / 60; f = Frame(W, H); u = clamp(t / .80); u = u * u * (3 - 2 * u); way = lambda q: a0 * (1 - q) ** 2 + np.array([HOME - 2, -108.0]) * 2 * q * (1 - q) + C * q * q; p = way(u) + O; r = 27 + (R - 27) * u; g = clamp((t - .62) / .40)
        if u < 1:
            for m in (.24, .16, .08): q = way(max(0, u - m)) + O; d = np.hypot(f.x - q[0], f.y - q[1]); e = 27 + (R - 27) * max(0, u - m); f.put((np.abs(d - e) < 1.6 - 4 * m) & (at(FINE, f, i) > .3 + m), RED if m < .12 else WINE)
        if g > 0: disc(f, *p, r * out3(g) + 1, .6); corona(f, *p, r, t, .25 + .75 * out3(g), .9 * math.sin(math.pi * clamp((t - .72) / .45)))
        if g < 1:
            d = np.hypot(f.x - p[0], f.y - p[1]); a = (np.arctan2(f.y - p[1], f.x - p[0]) / math.tau * 8 + t * 1.1) % 1; tooth = np.maximum(0, 1 - np.abs(a - .5) * 9) * 7
            for col, k in ((RED, 2.6), (FIRE, 1.9), (GOLD, 1.0)): f.put((d > r - k * .6) & (d < r + k * .7 + tooth * k / 2.6), col)
        fr.append(f)
    save(OUT, "ninety_rise", fr, O)


def sky() -> None:
    fr = []; n = 20
    for i in range(n):      # two times of it laid over each other, so the end meets the beginning
        f = Frame(W, H); corona(f, CX, CY, R, 1.2 + .35 * math.sin(math.tau * i / n), .92 + .06 * math.sin(math.tau * i / n * 2)); disc(f, CX, CY, R, .5); fr.append(f)
    save(OUT, "ninety_sky", fr, O, loop=True, fps=12)


class Giant(Blade):
    def __init__(self, clip: str): super().__init__(RIG, clip, [[0, 0]])
    def at(self, t: float, point: str) -> tuple: x, y = super().at(t, point); return x * S + GX, y * S


IMG = {}
def giant(b: Giant, t: float) -> np.ndarray:
    """His picture, S times as large, on the sheet's own cells."""
    d = b.d; P = {p["name"]: p for p in d["parts"]}; rot = vp.sample(b.a, min(b.a["duration"], max(0.0, t + b.a["hit"]))); K = PX / SHOW / S; im = Image.new("RGBA", (W, H)); gx, gy = GX + O[0], O[1]
    for k in sorted(P, key=lambda k: P[k]["z"]):
        if k in d["swaps"]["halo"]: continue
        if k not in IMG: i = Image.open(RIG / P[k]["texture"]).convert("RGBA"); IMG[k] = i.crop((0, 0, i.width // d["flicker"]["frames"], i.height)) if k in d["flicker"]["parts"] else i
        a, c, e, g, x, y = b.rig.matrix(rot, k); o = P[k]["origin"]; ox, oy = o[0] - P[k]["pivot"][0], o[1] - P[k]["pivot"][1]; M = np.array([[a / K, c / K, (a * ox + c * oy + x - d["ground"][0]) / K + gx], [e / K, g / K, (e * ox + g * oy + y - d["ground"][1]) / K + gy], [0, 0, 1]])
        if abs(np.linalg.det(M)) > 1e-6: im.alpha_composite(IMG[k].transform((W, H), Image.AFFINE, tuple(np.linalg.inv(M)[:2].flatten()), Image.NEAREST))
    return np.asarray(im)


def shadow(f: Frame, a: np.ndarray, there: float, beat: float) -> None:
    """Black against the fire; its edge is lit from the sun behind it; what burns on him burns. there 0..1: how much of it stands (it grows out of the floor)."""
    m = a[..., 3] > 127; lum = a[..., :3].astype(int).sum(-1); hot = (a[..., 0].astype(int) > 170) & (a[..., 0].astype(int) - a[..., 2] > 70); n = (at(SOFT, f) - .5) * 30 + (at(FINE, f) - .5) * 10; m &= (f.y + n > O[1] + 14 - 160 * there) & (f.y - O[1] + n * .35 < 1)
    g = m.copy(); g[1:] &= m[:-1]; g[:-1] &= m[1:]; g[:, 1:] &= m[:, :-1]; g[:, :-1] &= m[:, 1:]; d = np.hypot(f.x - CX, f.y - CY)
    f.put(m, PLATE); f.put(m & (lum > 105), FACET); f.put(m & (lum > 150), SMOKE); f.put(m & (lum > 215), HAZE); f.put(m & (f.y > O[1] - 16 + n * .5), PLATE); e = m & ~g; f.put(e, RED); f.put(e & (d < R * (1.3 + .4 * beat)), FIRE); f.put(e & (d < R * (.4 + 1.0 * beat)) & (beat > .1), GOLD); f.a[m & hot] = a[m & hot]


def shade(k: int) -> None:
    b = Giant("atk_ninety_%d" % k); L = mv.LEAD; t0 = mv.RISE if k == 1 else -L[k - 1]; t1 = mv.GAPS[k] - mv.GAPS[k - 1] - L[k] if k < 5 else .62; fr = []; last = 0
    for i in range(round((t1 - t0) * 30) + 1):
        t = t0 + i / 30; f = Frame(W, H); beat = max(0.0, 1 - t / .34) ** 1.6 if t >= 0 else .45 * max(0.0, 1 - abs(t + .20) / .10); there = out3((t - t0) / .62) if k == 1 else 1 - clamp((t - .16) / .40) ** 1.3 if k == 5 else 1.0
        if beat > .04: corona(f, CX, CY, R, 1.2, .92 + .25 * beat, .75 * beat)
        if beat > .04: disc(f, CX, CY, R, .5 + .5 * beat)
        shadow(f, giant(b, t), there, beat); fr.append(f)
    save(OUT, "ninety_shade_%d" % k, fr, O, fps=30)


def cut(k: int) -> None: Trail(Giant("atk_ninety_%d" % k), -.10, .085, .16, 60 + k, n=46, deep=1.0).sheet(OUT, "ninety_cut_%d" % k, 226, 150, O, -.10, 44)


def still() -> None:
    """The heart stops: the fire falls in to a hair."""
    fr = []
    for i in range(30):
        t = i / 60; f = Frame(W, H); u = out3(t / .42); corona(f, CX, CY, R, 1.2 + t, .92 * (1 - u) + .045, .8 * max(0, 1 - t / .10)); disc(f, CX, CY, R, .5 * (1 - u)); fr.append(f)
    save(OUT, "ninety_still", fr, O)


def dead() -> None:
    fr = []
    for i in range(12): f = Frame(W, H); corona(f, CX, CY, R, 1.7, .045); disc(f, CX, CY, R, 0); fr.append(f)
    save(OUT, "ninety_dead", fr, O, loop=True, fps=12)


D = C / np.hypot(*C); Q = np.array([-D[1], D[0]])      # the last cut: from beyond the sun, through its middle, to the hero


def part() -> None:
    """Behind them: a line through the black sun; the two halves slide along it and apart, the real light stands between them; then they are coal, and fall."""
    r = np.random.default_rng(14); fr = []; ch = []
    for _ in range(90):
        a, q = r.uniform(0, math.tau), R * math.sqrt(r.uniform(.02, 1)); p = np.array([math.cos(a), math.sin(a)]) * q; ch.append((p, 1 if p @ Q > 0 else -1, r.uniform(1.6, 5.2), r.uniform(0, 6), r.uniform(-5, 5), .34 + .30 * r.random(), r.uniform(-14, 14)))
    for i in range(96):
        t = i / 60; f = Frame(W, H); X, Y = f.x - CX, f.y - CY; side = X * Q[0] + Y * Q[1]; along = X * D[0] + Y * D[1]; o = 11 * out3(t / .35) + 9 * clamp(t / .9); s = 7 * out3(t / .4) + 10 * clamp(t / .9) ** 2; gone = clamp((t - .34) / .42)
        wide = (1.2 + o) * (1 - clamp((t - .55) / .55) ** 1.5); q_ = (along + 90) / 6 + 0 * t; i_ = np.floor(q_).astype(int); w_ = q_ - i_; w_ = w_ * w_ * (3 - 2 * w_); ray = .82 + .36 * (RAY[i_ % 48] * (1 - w_) + RAY[(i_ + 1) % 48] * w_) + .10 * (at(FINE, f, 0, int(t * 20)) - .5)
        if t < .95:
            z = np.abs(side) / max(.3, wide); reach = (R + 52) * (1 - .5 * clamp((t - .4) / .5)); taper = np.clip(1.15 - np.abs(along) / reach, 0, 1)
            for col, k in ((WINE, 1.7), (RED, 1.42), (FIRE, 1.18), (GOLD, .92), (LIGHT, .66)): f.put(z < k * ray * taper, col)
        for h in (1, -1):
            cx, cy = CX + Q[0] * h * o + D[0] * h * s, CY + Q[1] * h * o + D[1] * h * s; half = ((f.x - cx) * Q[0] + (f.y - cy) * Q[1]) * h > 0; wear = at(SOFT, f, int(-Q[0] * h * o), int(-Q[1] * h * o)) * .8 + at(FINE, f) * .2 > gone * 1.15 - .1
            if gone < 1:
                corona(f, cx, cy, R, 1.7 + t, (.045 + .5 * out3(t / .1)) * (1 - gone) ** 1.5, .5 * max(0, 1 - t / .3), only=half & wear & (side * h > 0)); disc(f, cx, cy, R, 1.0, half & wear); e = ((f.x - cx) * Q[0] + (f.y - cy) * Q[1]) * h; dd = np.hypot(f.x - cx, f.y - cy)
                f.put(half & wear & (dd < R) & (e < 3.4), RED); f.put(half & wear & (dd < R) & (e < 2.3), FIRE); f.put(half & wear & (dd < R) & (e < 1.2), LIGHT)
        for p, h, z, a, w, t0, vx in ch:
            u = t - t0
            if 0 < u < .8: q = p + Q * h * o + D * h * s + (vx * u + Q[0] * h * 26 * u, 190 * u * u); chip(f, q[0] + CX, min(q[1] + CY, O[1] + 1), a + w * u, z * (1 - .75 * u / .8), .9 - 1.6 * u)
        fr.append(f)
    save(OUT, "ninety_part", fr, O)


def fall() -> None:
    """In front: the blade's own dark from the sun down to the stones, the floor breaks, sparks of daylight go up."""
    b = Blade(RIG, "atk_ninety_6", mv.PATH6); tr = Trail(b, -.12, .08, .22, 71, n=64, deep=1.2); r = np.random.default_rng(15); fr = []; st = [(r.uniform(-30, 26), r.uniform(-110, 90), r.uniform(-210, -60), r.uniform(1.4, 5.0), r.uniform(0, 6), r.uniform(.4, .8)) for _ in range(40)]; up = [(r.uniform(-44, 60), r.uniform(-6, 0), r.uniform(40, 120), r.uniform(0, 6), r.uniform(.5, 1.1), r.uniform(0, .3)) for _ in range(34)]
    for i in range(80):
        t = -.12 + i / 60; f = Frame(W, H); hx, hy = O
        if -.02 < t < .16:      # the line itself, sun to hero
            u = clamp((t + .02) / .18); a, e = C + D * 58, C * -.06 + (0, 0); w = 5.0 * (1 - u) ** 1.2
            for col, k in ((FIRE, 1.5), (GOLD, 1.0), (LIGHT, .6)): f.line(a[0] + hx, a[1] + hy, e[0] + hx, e[1] + hy, w * k * .5, w * k, col)
        tr.draw(f, O, t)
        if t > 0:
            z = 1 - clamp((t - .5) / .4)
            for x, l, dy in ((-52, 1, 4), (-30, .8, 9), (34, .9, 9), (62, 1, 4), (6, .6, 12)): g = out3(t / .07); f.line(hx - 4, hy - 1, hx - 4 + x * l * g, hy + dy * g, 6.5 * z, .9, INK); f.line(hx - 4, hy - 2, hx - 4 + x * l * g, hy + dy * g - 1, 2.8 * z, .5, LIGHT if t < .06 else GOLD if t < .16 else FIRE if t < .32 else RED)
        for x, vx, vy, z, a, life in st:
            e = t / life
            if 0 < e < 1: chip(f, hx - 4 + x + vx * t, min(0, vy * t + 240 * t * t) + hy, a + 9 * t, z * (1 - .5 * e), 1.1 - 1.5 * e)
        for x, y, v, ph, life, t0 in up:
            u = (t - t0) / life
            if 0 < u < 1 and t > 0: f.disc(hx + x + 3 * math.sin(ph + u * 7), hy + y - v * u * life, .9 * (1 - u) + .5, (LIGHT, GOLD, FIRE, RED)[min(3, int(u * 4))])
        fr.append(f)
    save(OUT, "ninety_fall", fr, O)


def gash(k: int) -> None:
    a, c, w, pull = {1: ((14, -28), (-14, 26), 7.0, (-120, 90)), 2: ((-22, 14), (22, -12), 7.0, (140, -60)), 3: ((20, -24), (-20, 20), 7.0, (-120, 90)), 4: ((-24, 4), (24, -4), 7.5, (150, -20)), 5: ((8, -30), (-8, 30), 8.0, (-90, 140)), 6: ((30, -32), (-28, 30), 14.0, (150, -170))}[k]
    wound(OUT, "ninety_gash_%d" % k, a, c, w, 70 + k, pull, (120, 104) if k < 6 else (150, 140), .12 if k < 6 else .28)


if __name__ == "__main__":
    for n in sys.argv[3:]: globals()[n[:-2]](int(n[-1])) if n[-2] == "_" else globals()[n]()
