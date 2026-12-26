"""King Auremont's end (KingDawn): the light that gets out between his fingers, the sun on its way home, the last black moon going off it; and the king, whose armour goes to ash and leaves an old man.
  python -I dawn.py <out dir> <rig dir> <pose.npy: the rig's clip "defeated" at SPENT_AT, 150 x 150 (dw.py)> [sheet ...]"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
import oldman  # noqa: E402
import reveal  # noqa: E402
from fluid import TONES, Fluid, drift  # noqa: E402
from kit import FIRE, GOLD, LIGHT, RED, WINE, save  # noqa: E402

DISC = 24.0      # the black sun of chapter 5 in the sky (art_src/sky): the real one stands behind it


def torn(seed: int, H: int, W: int, cx: float, cy: float):
    """Fire that streams away from a point: -> f(speed run so far, stretch): torn noise, long along the ray and narrow across it, bent a little."""
    r = np.random.default_rng(seed); n1, n2, n3 = drift(128, 128, r, 2.6), drift(128, 128, r, 1.3), drift(H, W, r, 7); y, x = np.mgrid[0:H, 0:W] + 0.5; q = np.hypot(x - cx, y - cy); ang = np.arctan2(y - cy, x - cx) + n3 * 0.10 * np.clip(q / 26, 0, 1)
    def at(run: float, long: float = 1.0) -> np.ndarray:
        u = (ang / math.tau + 0.5) * 128; v = np.sqrt(q + 1) * 3.6 / long - run; f = lambda n, k, w: map_coordinates(n, [np.mod(v * w, 128), np.mod(u * k, 128)], order=1, mode="wrap"); return 0.6 * f(n1, 2, 1) + 0.4 * f(n2, 3, 2)
    return at, q, ang


def heat(h: np.ndarray, q: np.ndarray = None) -> np.ndarray:
    a = np.zeros((*h.shape, 4), np.uint8)
    for lim, col in TONES: a[h > lim] = (*col, 255)
    return a


def leak() -> list:
    """Out between his fingers: thin tongues at first, each longer than the last; at 0.72 s it has them open and gets out on every side, and is gone after the sun."""
    W, H, n = 170, 160, 84; cx, cy = 85.0, 86.0; at, q, ang = torn(5, H, W, cx, cy); out = []
    gaps = ((-2.7, 0.0, 26), (-1.95, 0.12, 34), (-1.2, 0.24, 40), (2.75, 0.34, 26), (-0.45, 0.42, 34), (1.95, 0.52, 24))
    for k in range(n):
        t = k / 60; N = at(t * 34); h = np.zeros((H, W))
        for a, t0, L in gaps:
            w = min(1.0, max(0.0, t - t0) / 0.14) * (0.72 + 0.28 * math.sin(29 * t + a * 7)) * (1 - ease(t, 0.72, 0.84))
            if w <= 0: continue
            l = L * w * (0.7 + 0.7 * t); d = np.abs(np.angle(np.exp(1j * (ang - a - 0.10 * math.sin(8 * t + a * 3))))) * q; wide = 1.0 + 3.6 * np.clip(q / l, 0, 1) * np.clip(1.25 - q / l, 0, 1) * 1.6; h = np.maximum(h, np.where(q < l * 1.2, 1.15 - 0.75 * q / l - 0.55 * (d / wide) ** 2 + 0.20 * N, 0))
        g = t - 0.72
        if g > 0:
            R = 62 * (1 - math.exp(-g * 7)); on = 1 - ease(g, 0.22, 0.60); hole = np.clip((q - 95 * max(0.0, g - 0.14) + 7 * N) / 12, 0, 1) if g > 0.16 else 1; h = np.maximum(h, (1.25 - q / max(4.0, R) + 0.50 * N * np.clip(q / 9, 0, 1)) * on * hole)
        out.append(heat(h * np.clip((78 - q) / 10, 0, 1)))
    return out


def homing() -> list:
    """The sun in flight, up and to the left: the air it flies through lays its fire out behind it; it slows down as it comes home. Pivot: its middle."""
    W, H, n = 190, 160, 66; cx, cy = 66.0, 58.0; R = reveal.SUN; f = Fluid(W, H, 6, cool=2.7, lift=0, curl=22); q = np.hypot(f.x + 0.5 - cx, f.y + 0.5 - cy); ang = np.arctan2(f.y + 0.5 - cy, f.x + 0.5 - cx); ring = np.exp(-((q - R) / 1.8) ** 2); out = []; al = math.atan2(0.61, 0.79)
    for k in range(-20, n):
        t = max(0, k) / 60; u = min(1.0, t / 0.9); wind = 150 * math.sin(math.pi * u) ** 0.8
        for _ in range(2):
            jet = 0.55 + 0.4 * np.sin(ang * 7 - 9 * t) + 0.35 * np.sin(ang * 12 + 13 * t); f.q = np.maximum(f.q, ring * np.clip(jet, 0.2, 1.1)); f.u += ring * np.cos(ang) * 9; f.v += ring * np.sin(ang) * 9
            far = np.clip((q - R + 2) / 6, 0, 1); f.u += (wind * math.cos(al) - f.u) * 0.16 * far; f.v += (wind * math.sin(al) - f.v) * 0.16 * far; f.step(1 / 120)
        if k < 0: continue
        a = f.paint(); reveal.face(H, W, cx, cy, R, 0.35 * t, a); out.append(a)
    return out


def big(fn):
    """The reveal's own sun and moon, at the size of the one in the sky."""
    def run() -> list:
        old = reveal.SUN; reveal.SUN = DISC
        try: return fn()
        finally: reveal.SUN = old
    return run


def day_sun() -> list:
    """The real sun, calm: a boiling face and a low torn corona that runs outwards; it goes round without a seam."""
    S, n = 112, 40; c = S / 2; at, q, ang = torn(8, S, S, c, c); out = []
    for k in range(n):
        N = at(k / n * 128, 1.0); a = heat((0.80 - (q - DISC) / 11.0 + 0.26 * N) * (q < DISC + 20)); reveal.face(S, S, c, c, DISC, k / n, a); out.append(a)
    return out


def day_moon() -> list:
    """The last black moon: off the sun to the right, silver as it goes, then dust. Pivot: the sun's middle. (reveal.moon at the sky's size, in a wider picture)"""
    n = 104; r = np.random.default_rng(9); R = DISC + 0.6; S = 54; c0 = S / 2; W, H, ox, oy = 236, 176, 74, 92; y, x = np.mgrid[0:S, 0:S] + 0.5; m = np.hypot(x - c0, y - c0) <= R; sea = drift(S, S, r, 4.6) + 0.4 * drift(S, S, r, 1.6); v = 0.92 - 0.5 * np.hypot(x - c0 + 7, y - c0 + 7) / R - 0.17 * np.clip(sea, -0.6, 2) + 0.05 * drift(S, S, r, 0.8); silver = np.zeros((S, S, 3)); silver[:] = (70, 78, 122); out = []
    for lim, col in ((0.22, (104, 112, 158)), (0.40, (142, 152, 196)), (0.56, (182, 192, 226)), (0.74, (220, 228, 248))): silver[v > lim] = col
    ys, xs = np.nonzero(m); col = silver[ys, xs]; go = drift(S, S, r, 3.4)[ys, xs] * 0.17 + 0.3 * r.random(len(ys)) + 0.45 * (1 - xs / S); go = (go - go.min()) / (go.max() - go.min()); w1, w2 = r.normal(0, 1, len(ys)), r.normal(0, 1, len(ys)); side = np.hypot(xs + 0.5 - c0, ys + 0.5 - c0)
    for k in range(n):
        a = np.zeros((H, W, 4), np.uint8); t = k / 60; u = min(1.0, t / 1.0); u = u * u * u * (u * (6 * u - 15) + 10); mx, my = ox + 72 * u, oy - 16 * u - 6 * math.sin(u * math.pi); lit = np.clip((u - 0.08) / 0.5 * 1.7 - (np.hypot(xs - c0 + 44, ys - c0) - 17) / S * 0.75 + 0.02 * w1, 0, 1); lit = np.floor(lit * 7)[:, None] / 7; c = np.array((8, 6, 12)) * (1 - lit) + col * lit
        rim = (side > R - 1.3) & (xs < c0 + 5) & (u > 0.03) & (u < 0.55); c[rim] = (255, 210, 130); s = np.maximum(0.0, t - 0.74 - go * 0.6); X = np.round(mx - c0 + xs + s * (34 + 16 * w1) + 26 * s * s).astype(int); Y = np.round(my - c0 + ys - s * 10 + 74 * s * s + 7 * s * w2 + 4 * (np.sin(s * 9 + w1) - np.sin(w1))).astype(int)
        on = (s == 0) | (w1 * 7919 % 1.0 > 0.25 + s * 1.15); on &= (X >= 0) & (X < W) & (Y >= 0) & (Y < H); c = np.where((s > 0.22)[:, None], c * 0.72, c); a[Y[on], X[on], :3] = c[on]; a[Y[on], X[on], 3] = 255; out.append(a)
    return out


YX = np.mgrid[0:150, 0:150] + 0.5
TILT, HEAD = -32.0, sys.argv[3].replace('.npy', '_head.npy')      # how his head hangs at SPENT_AT
FPS, X0, X1, Y0 = 30, 30, 150, 26      # of "sleep": the canvas columns X0..X1 + ROOM, from row Y0 down
ROOM, ARMOUR, SIT, SHUT, GO, SEC = 34, (0.0, 1.55), (1.35, 2.35), 2.75, (3.3, 4.35), 5.0


def ease(t: float, a: float, b: float) -> float: u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def away(im: np.ndarray, when: np.ndarray, t: float, a: np.ndarray, rnd: tuple, tones: tuple, hot: tuple, share: float) -> None:
    """The picture `im` onto a, without what has gone by now; a share of what goes is seen drifting off to the upper right, thinning out."""
    on = im[..., 3] > 0; left = when - t; keep = on & (left > 0); H, W = on.shape; a[:, :W][keep] = im[keep]
    for w, col in hot[::-1]: k = keep & (left < w); a[:, :W][k] = (*col, 255)
    r0, r1, r2 = rnd; ys, xs = np.nonzero(on & (left <= 0) & (r0 < share)); s = -left[ys, xs]; p, q = r1[ys, xs], r2[ys, xs]; live = s < 0.45 + 0.75 * np.abs(p) % 0.8
    X = np.round(xs + 10 * s + (46 + 14 * p) * s * s + 2.4 * np.sin(5 * s + 6 * q)).astype(int); Y = np.round(ys - (20 + 9 * q) * s - 10 * s * s + 2.0 * np.sin(7 * s + 5 * p)).astype(int); k = live & (X >= 0) & (X < a.shape[1]) & (Y >= 0) & (Y < H); c = np.array(tones, np.uint8)[np.clip((s * 3.2).astype(int), 0, len(tones) - 1)]; a[Y[k], X[k], :3] = c[k]; a[Y[k], X[k], 3] = 255


def flakes(r, S: int) -> tuple:
    """One draw for each flake, 2 to 6 pixels of the picture that go together."""
    n = S * S // 5; py, px = r.uniform(0, S, n), r.uniform(0, S, n); own = cKDTree(np.stack([py, px * 0.8], 1)).query(np.stack([YX[0][:S, :S].ravel(), YX[1][:S, :S].ravel() * 0.8], 1))[1].reshape(S, S); return tuple(v[own] for v in (r.random(n), r.normal(0, 1, n), r.normal(0, 1, n)))


def sleep(rig: Path, pose: np.ndarray) -> list:
    """The hem catches; the ash climbs through cape and plates to the horns. Under it the old man looks up into the light, sits back, shuts his eyes; and is gone with the wind himself."""
    r = np.random.default_rng(12); S = 150; yy, xx = np.mgrid[0:S, 0:S] + 0.0; rnd = flakes(r, S); torn = 0.10 * drift(S, S, r, 5) + 0.05 * drift(S, S, r, 1.6)
    up = (137 - yy) / 90.0; when = ARMOUR[0] + 0.05 + (ARMOUR[1] - 0.2) * np.clip(up, 0, 1) ** 0.85 + torn * 0.55 + 0.06 * rnd[0]; head = rig / "head.png"; out = []
    hd = np.load(HEAD); pose = pose.copy(); pose[hd[..., 3] > 0] = 0; ys, xs = np.nonzero(hd[..., 3]); own = np.zeros((S, S, 4), np.uint8); oldman.turned(oldman.head(head, 0), (71.2, 75.2), TILT, own); y2, x2 = np.nonzero(own[..., 3]); neck = (np.median(xs) - np.median(x2) - 0.5, np.median(ys) - np.median(y2))
    end = GO[0] + (GO[1] - GO[0]) * np.clip((118 - xx) / 62.0 * 0.62 + (yy - 58) / 76.0 * 0.38, 0, 1) + torn * 0.4 + 0.07 * rnd[0]
    for k in range(int(SEC * FPS)):
        t = k / FPS; a = np.zeros((S, S + ROOM, 4), np.uint8); lift = ease(t, 0.85, 1.75); sit = ease(t, *SIT); slump = ease(t, SHUT, SHUT + 0.55); eyes = 0 if t < 1.0 else 1 if t < SHUT - 0.1 else 2
        m = oldman.figure(head, sit, TILT + (16 - TILT) * lift - 17 * slump, math.sin(t * 2.6) * (1 - 0.5 * slump) + 1.4 * ease(t, 1.9, 2.3) * (1 - ease(t, 2.4, 2.9)), eyes, slump, (neck[0] * (1 - lift), neck[1] * (1 - lift)))
        face = np.zeros((S, S), bool); face[:78] = True; face &= hd[..., 3] > 0
        if t < ARMOUR[1] + 0.2: m[(when > t) & (pose[..., 3] == 0) & ~face] = 0      # he is only seen where the armour has gone
        away(m, end, t, a, rnd, ((255, 236, 190), (232, 200, 150), (190, 156, 124)), ((0.022, LIGHT), (0.055, (255, 222, 150))), 0.36)
        if t < ARMOUR[1] + 1.4: away(pose, when, t, a, rnd, (FIRE, RED, (74, 60, 58), (48, 38, 40)), ((0.014, LIGHT), (0.032, GOLD), (0.058, FIRE), (0.09, RED), (0.115, WINE)), 0.30)
        out.append(a[Y0:140, X0:X1 + ROOM])
    return out


if __name__ == "__main__":
    o, rig, pose = Path(sys.argv[1]), Path(sys.argv[2]), np.load(sys.argv[3])
    jobs = {"end_leak": (leak, (85, 86)), "end_sun": (homing, (66, 58)), "day_sun": (day_sun, (56, 56), True, 20), "day_moon": (day_moon, (74, 92)), "end_sleep": (lambda: sleep(rig, pose), (80 - X0, 133.5 - Y0), False, FPS)}
    for name in (sys.argv[4:] or jobs): save(o, name, jobs[name][0](), *jobs[name][1:])
