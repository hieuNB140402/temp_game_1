"""The hand that grips the dawn (KingReveal): the sun that has got free, its end in his fist, the ember in his chest that beats in the dark; and Syzareth, burnt to coal where he stands, whose
shell comes off him.
  python -I reveal.py <out dir> <source/syzareth_open.png> [sheet ...]"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from fluid import Fluid, drift  # noqa: E402
from kit import FIRE, GOLD, LIGHT, RED, WINE, Frame, save  # noqa: E402

rng = np.random.default_rng(7)


SUN = 17.0                     # its radius, in the hero's pixels


def face(h: int, w: int, cx: float, cy: float, r: float, ph: float, a: np.ndarray, seed: int = 21) -> None:
    """The sun's own surface into picture a: grains of light that boil (ph 0..1 goes round once), darker towards its edge."""
    g = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w] + 0.5; n1, n2, n3, n4 = (drift(96, 96, g, z) for z in (2.0, 2.0, 3.6, 3.6)); c, z = math.cos(ph * math.tau), math.sin(ph * math.tau)
    tex = (n1 * c + n2 * z) * 0.62 + (n3 * math.cos(ph * math.tau + 1) + n4 * math.sin(ph * math.tau + 1)) * 0.5; k = SUN / max(1.0, r)
    q = np.hypot(x - cx, y - cy); iy, ix = ((y - cy) * k + 48).astype(int) % 96, ((x - cx) * k + 48).astype(int) % 96; v = 1.05 - 0.62 * (q / max(0.1, r)) ** 3 + 0.17 * tex[iy, ix]; m = q <= r
    for lim, col in ((-9, FIRE), (0.5, (255, 160, 52)), (0.68, GOLD), (0.94, (255, 224, 146)), (1.12, LIGHT)): a[m & (v > lim)] = (*col, 255)


def sun() -> list:
    """Its corona flows; the last frames melt into the first."""
    S, n, mix = 96, 40, 12; c = S / 2; f = Fluid(S, S, 3, cool=3.4, lift=14, curl=22); r = f.r; ang = np.arctan2(f.y + 0.5 - c, f.x + 0.5 - c); q = np.hypot(f.x + 0.5 - c, f.y + 0.5 - c); heat = []
    for k in range(50 + n + mix):
        t = k / 24
        for _ in range(2):
            jet = 0.35 + 0.3 * np.sin(ang * 4 + 0.7 * t + 0.8) + 0.55 * np.sin(ang * 9 - 1.7 * t) + 0.55 * np.sin(ang * 14 + 2.3 * t + 2) + 0.35 * np.sin(ang * 21 - 3 * t); ring = np.exp(-((q - SUN) / 1.7) ** 2); f.q = np.maximum(f.q, ring * np.clip(0.6 + 0.4 * jet, 0, 1.1)); push = ring * np.clip(jet, -0.3, 2) * 46
            f.u += push * np.cos(ang) + ring * r.normal(0, 3, f.u.shape); f.v += push * np.sin(ang) + ring * r.normal(0, 3, f.u.shape); f.step(1 / 48)
        if k >= 50: heat.append(f.q.copy())
    out = []
    for k in range(n):
        h = heat[k + mix] if k < n - mix else heat[k + mix] * (1 - (k - n + mix + 1) / (mix + 1)) + heat[k - n + mix] * ((k - n + mix + 1) / (mix + 1)); a = f.paint(h); face(S, S, c, c, SUN, k / n, a); out.append(a)
    return out


def grip() -> list:
    """The fist shuts: the sun is dragged into it, its fire winding round after it, and what cannot get in is pressed out between the fingers. Pivot: the palm; the sun's middle lies PALM to its left."""
    W, H, n = 190, 150, 46; px, py = 118.0, 75.0; f = Fluid(W, H, 5, cool=1.5, lift=10, curl=20); q = np.hypot(f.x + 0.5 - px, f.y + 0.5 - py); ang = np.arctan2(f.y + 0.5 - py, f.x + 0.5 - px); out = []; hole = np.exp(-(q / 5.0) ** 2)
    for k in range(n):
        t = k / 60; u = min(1.0, t / 0.36); w = u ** 2.1; r = SUN * (1 - w) ** 0.8; cx, cy = px - PALM * (1 - w ** 0.7), py + 4 * math.sin(u * 3.1)
        d = np.hypot(f.x + 0.5 - cx, f.y + 0.5 - cy)
        for _ in range(2):
            if u < 1:
                a9 = np.arctan2(f.y + 0.5 - cy, f.x + 0.5 - cx); rg = np.exp(-((d - r - 1) / 2.6) ** 2) * (0.75 + 0.35 * np.sin(a9 * 7 + 9 * t) + 0.3 * np.sin(a9 * 12 - 14 * t)); f.q = np.maximum(f.q, rg); f.u += rg * np.cos(a9) * 26 * (1 - u); f.v += rg * np.sin(a9) * 26 * (1 - u); swirl = 700 * u * np.exp(-(q / 40) ** 2); f.u += (-np.sin(ang) * swirl - np.cos(ang) * swirl * 0.8) / 8; f.v += (np.cos(ang) * swirl - np.sin(ang) * swirl * 0.8) / 8
                f.step(1 / 120, sink=hole * 420 * u)
            else:
                if t < 0.45:
                    jet = np.clip(np.sin(ang * 5 + 0.7) + 0.8 * np.sin(ang * 9 + 2), 0, 2); f.q = np.maximum(f.q, np.exp(-(q / 4.5) ** 2) * 1.2); f.u += np.exp(-(q / 7) ** 2) * jet * np.cos(ang) * 900; f.v += np.exp(-(q / 7) ** 2) * jet * np.sin(ang) * 900
                f.step(1 / 120, sink=-hole * (45 if t < 0.45 else 0))
        a = f.paint()
        if r > 1.2: face(H, W, cx, cy, r, 0.2 + t, a)
        out.append(a)
    return out


PALM = 13.0


def ember() -> list:
    """0: barely alive; 1 to 4: a beat, swelling and falling."""
    out = []
    for r in (1.7, 4.2, 8.4, 6.4, 3.6):
        f = Frame(44, 44); c = 22.0
        for i, a in enumerate((-90, 0, 90, 180)):
            L = r * (1.9 if i % 2 == 0 else 1.5); f.line(c, c, c + math.cos(math.radians(a)) * L, c + math.sin(math.radians(a)) * L, r * 0.9, 0.4, RED)
        f.disc(c, c, r, RED); f.disc(c, c, r * 0.68, FIRE)
        if r > 2: f.disc(c, c, r * 0.4, LIGHT if r > 3 else GOLD)
        out.append(f)
    return out


CORE = (122.8, 145.5)          # of the picture: where his ring was; his ground point is (125, 215)
OY, CH = 40, 196               # the sheets of his body: the picture's rows OY to OY + CH
COALS = np.array([(12, 9, 12), (28, 22, 25), (48, 38, 40), (74, 60, 58)], np.uint8)


def body(src: Path) -> tuple:
    """-> the thrown-open pose (tools/rig/pose_dump.gd), its mask, and the same burnt to coal with the hole the sun has left in its chest."""
    im = np.array(Image.open(src).convert("RGBA")); m = im[..., 3] > 127; H, W = m.shape; yy, xx = np.mgrid[0:H, 0:W]; lum = im[..., :3] @ np.array([0.3, 0.59, 0.11])
    c = COALS[np.digitize(lum, (44, 92, 160))]; r = np.random.default_rng(3); ys, xs = np.nonzero(m); p = r.choice(len(ys), 26, replace=False)
    d = np.sort(np.hypot(yy[..., None] - ys[p], (xx[..., None] - xs[p]) * 1.25), -1); k = m & (d[..., 1] - d[..., 0] < 0.7) & (r.random((H, W)) < 0.8); c[k] = WINE; c[k & (r.random((H, W)) < 0.3)] = RED
    a, q = np.arctan2(yy + 0.5 - CORE[1], xx + 0.5 - CORE[0]), np.hypot(xx + 0.5 - CORE[0], (yy + 0.5 - CORE[1]) * 0.86); e = 6.2 + 1.5 * np.sin(a * 5 + 0.6) + 0.9 * np.sin(a * 9)
    c[m & (q < e + 1.5)] = RED; c[m & (q < e)] = (6, 4, 7); return im, m, c


def husk(src: Path) -> list:
    """What stands there: the fire still goes about in its cracks."""
    im, m, c = body(src); r = np.random.default_rng(6); H, W = m.shape; a1, a2, b1, b2 = (drift(H, W, r, 6) for _ in range(4)); out = []; k = (c == np.array(WINE)).all(-1) | (c == np.array(RED)).all(-1)
    for i in range(30):
        p = i / 30 * math.tau; v = a1 * math.cos(p) + a2 * math.sin(p) + 0.5 * (b1 * math.cos(2 * p) + b2 * math.sin(2 * p)); a = np.zeros((H, W, 4), np.uint8); a[..., :3] = c; a[k & (v <= 0), :3] = WINE; a[k & (v > 0), :3] = RED; a[k & (v > 0.9), :3] = FIRE; a[k & (v > 1.7), :3] = GOLD
        a[..., 3] = m * 255; out.append(a[OY:OY + CH])
    return out


def burning(src: Path) -> list:
    """The coal runs over him from the ring in his chest outwards, white hot at its front."""
    im, m, c = body(src); H, W = m.shape; d = front(m); out = []
    for k in range(56):
        f = 999 if k == 55 else reach(k); a = np.zeros((H, W, 4), np.uint8); on = m & (d < f); a[..., :3] = c; g = f - d
        for w, col in ((15, WINE), (10, RED), (6.5, FIRE), (3.6, GOLD), (1.6, LIGHT)): a[on & (g < w), :3] = col
        a[on, 3] = 255; out.append(a[OY:OY + CH])
    return out


def burst() -> list:
    """What he held in his chest gets out: fire thrown on every side in gusts, rolling over itself; when the sun has gone, only smoke-red shreds of it."""
    W, H, n = 250, 240, 96; cx, cy = 125.0, 112.0; f = Fluid(W, H, 8, cool=2.7, lift=60, curl=24); q = np.hypot(f.x - cx, f.y - cy); ang = np.arctan2(f.y - cy, f.x - cx); core = np.exp(-(q / 8.0) ** 2); turb = [(drift(H, W, f.r, 5), drift(H, W, f.r, 5)) for _ in range(6)]; out = []
    for k in range(n):
        t = k / 60; on = min(1.0, t / 0.05) * max(0.0, 1 - max(0.0, t - 0.62) / 0.16); gust = 0.7 + 0.45 * math.sin(t * 23) + 0.3 * math.sin(t * 41 + 1)
        for _ in range(2):
            tu, tv = turb[(k // 7) % 6]; jet = np.clip(0.35 + np.sin(ang * 3 + 2.2 * math.sin(t * 5)) * 0.6 + 0.6 * np.sin(ang * 7 - 6 * t + 1) + 0.6 * np.sin(ang * 11 + 9 * t), 0, 2.2); hot = np.clip(f.q, 0, 1); f.u += tu * hot * 34; f.v += tv * hot * 34
            f.q = np.maximum(f.q, core * 1.25 * on); f.u += core * jet * np.cos(ang) * 420 * on * gust; f.v += core * jet * np.sin(ang) * 420 * on * gust; f.step(1 / 120, sink=-core * 110 * on)
        out.append(f.paint())
    return out


def blaze(src: Path) -> list:
    """The fire of his burning: it stands on the front that runs over him and is drawn upwards."""
    im, m, c = body(src); fr = front(m); H, W = CH, m.shape[1]; f = Fluid(W, H, 12, cool=5.2, lift=420, curl=20); n = 84; out = []; mm = m[OY:OY + CH]
    for k in range(n):
        for _ in range(2):
            g = reach(k) - fr[OY:OY + CH]; on = mm & (g > 0) & (g < 8); f.q = np.maximum(f.q, on * (0.72 + 0.4 * f.r.random((H, W)))); f.u += on * f.r.normal(0, 40, (H, W)); f.step(1 / 120)
        out.append(f.paint())
    return out


def front(m: np.ndarray) -> np.ndarray:
    """When the coal gets to each pixel of him: from the ring outwards, along torn lines."""
    H, W = m.shape; yy, xx = np.mgrid[0:H, 0:W]; r = np.random.default_rng(11); return np.hypot(xx - CORE[0], yy - CORE[1]) + 9 * drift(H, W, r, 5) + 3.5 * drift(H, W, r, 1.4)


def reach(k: int) -> float: return 6 + (k / 52) ** 1.25 * 112


def moon() -> list:
    """The moon goes off the sun: black in front of it, then its own silver as it slides away to the right; free, it falls to dust. Pivot: the sun's middle."""
    out = []; n = 96; r = np.random.default_rng(9); R = SUN + 0.6; S = 40; c0 = S / 2; y, x = np.mgrid[0:S, 0:S] + 0.5; q = np.hypot(x - c0, y - c0); m = q <= R; sea = drift(S, S, r, 3.4) + 0.4 * drift(S, S, r, 1.3); v = 0.92 - 0.5 * np.hypot(x - c0 + 5, y - c0 + 5) / R - 0.17 * np.clip(sea, -0.6, 2) + 0.05 * drift(S, S, r, 0.8)
    silver = np.zeros((S, S, 3)); silver[:] = (70, 78, 122)
    for lim, col in ((0.22, (104, 112, 158)), (0.40, (142, 152, 196)), (0.56, (182, 192, 226)), (0.74, (220, 228, 248))): silver[v > lim] = col
    ys, xs = np.nonzero(m); col = silver[ys, xs]; go = drift(S, S, r, 2.6)[ys, xs] * 0.17 + 0.3 * r.random(len(ys)) + 0.45 * (1 - xs / S); go = (go - go.min()) / (go.max() - go.min()); w1, w2 = r.normal(0, 1, len(ys)), r.normal(0, 1, len(ys)); side = np.hypot(xs + 0.5 - c0, ys + 0.5 - c0)
    for k in range(n):
        a = np.zeros((150, 190, 4), np.uint8); t = k / 60; u = min(1.0, t / 0.95); u = u * u * u * (u * (6 * u - 15) + 10); mx, my = 60 + 52 * u, 90 - 20 * u - 5 * math.sin(u * math.pi); lit = np.clip((u - 0.08) / 0.5 * 1.7 - (xs / S) * 0.7, 0, 1); lit = np.floor(lit * 5)[:, None] / 5
        c = np.array((8, 6, 12)) * (1 - lit) + col * lit; rim = (side > R - 1.3) & (xs < c0 + 4) & (u > 0.03) & (u < 0.55); c[rim] = (255, 210, 130)      # the sun behind it
        s = np.maximum(0.0, t - 0.72 - go * 0.6); X = np.round(mx - c0 + xs + s * (34 + 16 * w1) + 26 * s * s).astype(int); Y = np.round(my - c0 + ys - s * 10 + 74 * s * s + 7 * s * w2 + 4 * (np.sin(s * 9 + w1) - np.sin(w1))).astype(int)
        on = (s == 0) | (w1 * 7919 % 1.0 > 0.25 + s * 1.15); on &= (X >= 0) & (X < 190) & (Y >= 0) & (Y < 150); fade = (s > 0.22)[:, None]; c = np.where(fade, c * 0.72, c); a[Y[on], X[on], :3] = c[on]; a[Y[on], X[on], 3] = 255; out.append(a)
    return out


def hole() -> list:
    """The chest breaking open from inside: black, a hot torn rim, splinters thrown at the hero."""
    out = []; teeth = [(i / 13 * math.tau, 1.0 + 0.42 * math.sin(i * 2.7) * (1 if i % 2 else 0.5)) for i in range(13)]; r2 = np.random.default_rng(5)
    bits = [(math.radians(r2.uniform(150, 260)), r2.uniform(50, 130), r2.uniform(1.6, 3.8), r2.uniform(0, 6)) for _ in range(15)]
    for k in range(48):
        f = Frame(120, 110); cx, cy, t = 74.0, 44.0, k / 60; g = 1.0 if t > 0.05 else 0.6
        for grow, col in ((1.22, GOLD if t < 0.1 else FIRE), (1.08, RED), (0.95, (6, 4, 7))):
            for (a, q), (b, w) in zip(teeth, teeth[1:] + teeth[:1]): f.poly([(cx, cy), (cx + math.cos(a) * 8.5 * q * g * grow, cy + math.sin(a) * 10.5 * q * g * grow), (cx + math.cos(b) * 8.5 * w * g * grow, cy + math.sin(b) * 10.5 * w * g * grow)], col)
        for a, v, z, sp in bits:
            x, y = cx + math.cos(a) * v * t, cy + math.sin(a) * v * t + 150 * t * t
            if t < 0.6: f.shard(x, y, sp + 9 * t, z, (28, 22, 25), (74, 60, 58), FIRE if t < 0.25 else RED)
        out.append(f)
    return out


def shell(src: Path) -> list:
    """The coal stands cracked and alight for a moment, then goes in plates, each worn away from its edge as it falls."""
    im, mask, coal = body(src); ys, xs = np.nonzero(mask); tone = coal[ys, xs]
    P = 46; pick = rng.choice(len(ys), P, replace=False); sy, sx = ys[pick].astype(float), xs[pick].astype(float)
    d = np.hypot(ys[:, None] - sy, (xs[:, None] - sx) * 1.25); o = np.sort(d, 1); own = d.argmin(1); crack = o[:, 1] - o[:, 0] < 1.3; edge = np.clip((o[:, 1] - o[:, 0]) / 11.0, 0, 1)
    W, H = mask.shape[1], CH; frames = []; n = 78; noise = 0.72 * edge + 0.28 * rng.random(len(ys))
    vx = (sx - CORE[0]) * rng.uniform(0.7, 1.2, P); vy = (sy - CORE[1]) * 0.5 - rng.uniform(8, 34, P); go = 0.13 + np.hypot(sx - CORE[0], sy - CORE[1]) / 420 + rng.uniform(0, 0.05, P); spin = rng.uniform(-3.4, 3.4, P); floor = 217.0
    for k in range(n):
        t = k / 60; a = np.zeros((H, W, 4), np.uint8); s = np.maximum(0.0, t - go); ang = spin * s; dx, dy = vx * s * 1.5, vy * s * 1.5 + 0.5 * 210 * s * s
        rx, ry = xs - sx[own], ys - sy[own]; c, z = np.cos(ang[own]), np.sin(ang[own]); x = sx[own] + dx[own] + rx * c - ry * z; y = np.minimum(sy[own] + dy[own] + rx * z + ry * c, floor + noise * 5); life = s[own]
        keep = noise > life * 1.25 - 0.12; hot = crack & (t < go[own] + 0.32); front = (noise < life * 1.25 - 0.05) & (s[own] > 0.05)
        col = tone.copy(); col[hot] = LIGHT if t < 0.07 else GOLD if t < 0.2 else FIRE; col[front & ~hot] = FIRE if t < 0.7 else RED
        X, Y = np.round(x).astype(int), np.round(y - OY).astype(int); m = keep & (X >= 0) & (X < W) & (Y >= 0) & (Y < H); a[Y[m], X[m], :3] = col[m]; a[Y[m], X[m], 3] = 255
        hole = a[..., 3] == 0; nb = sum(np.roll(a[..., 3] > 0, q, ax).astype(int) for q in (1, -1) for ax in (0, 1)); fill = hole & (nb >= 3); a[fill] = np.roll(a, 1, 1)[fill]      # turned plates leave pinholes
        frames.append(a)
    return frames


if __name__ == "__main__":
    o, src, P = Path(sys.argv[1]), Path(sys.argv[2]), (125, 215 - OY)
    jobs = {"dawn_sun": (sun, (48, 48), True, 24), "dawn_moon": (moon, (60, 90)), "dawn_grip": (grip, (118, 75)), "king_ember": (ember, (22, 22), False, 20), "chest_burst": (burst, (125, 112)), "blaze": (lambda: blaze(src), P),
            "burning": (lambda: burning(src), P), "husk": (lambda: husk(src), P, True, 20), "husk_break": (hole, (74, 44)), "shell_fall": (lambda: shell(src), P)}
    for name in (sys.argv[3:] or jobs): save(o, name, jobs[name][0](), *jobs[name][1:])
