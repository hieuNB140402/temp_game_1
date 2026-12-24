"""The end of Syzygy: sun and moon meet over the hero. python -I skies.py <rig dir> <out dir>   On the hero's own pixel (4.96 pt), flat tones. Pivot: the hero's feet.
From 1.10 s before the blow: a sun burns in the dark, the moon slides over it while its own face goes red with shadow; beads of light, one diamond, and it is whole: black, its crown half
gold, half silver. All round it, near and far, other suns and moons go out the same way, one after another. The blow falls out of it. 24 fps."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import Frame, save  # noqa: E402
from umbra import MOON, SUN, VOID, noise  # noqa: E402

OUT = Path(sys.argv[2]); W, H, HX, HY = 222, 178, 54.0, 160.0; CX, CY, R = 138.0, 93.0, 29.5; TAU = math.tau
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))
T_SUN, T_MOON = np.array((VOID,) + SUN, np.uint8), np.array((VOID,) + MOON, np.uint8)      # 0 night .. 6 white
BLOOD = np.array([VOID, (30, 8, 14), (62, 16, 20), (104, 32, 26), (150, 58, 36), (196, 100, 58), (232, 160, 104)], np.uint8)      # the moon inside the shadow
TOTAL = -0.40      # the great one is whole


def put(f: Frame, m, tone, i) -> None:
    f.a[m, :3] = tone[i[m] if isinstance(i, np.ndarray) else i]; f.a[m, 3] = 255


def crown(f: Frame, x, y, r, t, grow, seed, tones=None, seam=0.0) -> None:
    """The light round a covered sun: long still streamers, a fine torn edge, four flat steps. tones None: gold to the hero's side, silver to the other."""
    dx, dy = f.x - x, f.y - y; d = np.hypot(dx, dy) - r; an = np.arctan2(dy, dx); g = np.random.default_rng(int(seed) + 100); n = 30 if r > 12 else 11; L = np.zeros_like(d) + 0.10
    for i in range(n):      # pointed streamers all the way round, two broad fans of them along its belt
        a = TAU * (i + g.uniform(-0.35, 0.35)) / n; belt = abs(math.cos(a - 0.35)) ** 2.5; ln = (0.22 + g.uniform(0, 0.38) + belt * g.uniform(0.35, 1.0)) * (1 + 0.10 * math.sin(t * (5 + i % 4) + i * 2.1)); w = g.uniform(0.10, 0.17) * (1 + 0.5 * belt) * (30 / n) ** 0.6
        q = np.abs((an - a + math.pi) % TAU - math.pi) / w; L = np.maximum(L, ln * np.clip(1 - q, 0, 1) ** 1.25)
    L = np.maximum(L * r * grow, 1.2 * (grow > 0)); left = dx < 1.6 * (np.floor(3 * noise(f.y * 0.3, f.x * 0)) - 1) + seam
    for tn, hf in (((T_SUN, left), (T_MOON, ~left)) if tones is None else ((tones, np.ones_like(left)),)):
        for i, u in ((1, 1.0), (2, 0.72), (3, 0.46), (4, 0.26), (5, 0.13)): put(f, hf & (d >= -0.5) & (d < L * u), tn, i)
        put(f, hf & (d >= -0.5) & (d < 1.0), tn, 6 if grow > 0.5 else 4)


def sun_face(f: Frame, x, y, r, t, seed) -> None:
    dx, dy = f.x - x, f.y - y; d = np.hypot(dx, dy); m = d < r; n = noise(f.x * 0.16 + seed, f.y * 0.16 + t * 1.2) * 0.6 + noise(f.x * 0.37, f.y * 0.37 - t * 2) * 0.4; e = d / r
    i = np.where(e > 0.93, 3, np.where(e > 0.80, 4, 5)); i = np.where((n > 0.60) & (e < 0.88), i + 1, i); i = np.where((n < 0.33) & (e < 0.9), i - 1, i); put(f, m, T_SUN, np.clip(i, 1, 6))


def moon_face(f: Frame, x, y, r, seed, shade, lit=1.0, sx=1.0) -> None:
    """Its face, and the shadow that crosses it from the side `sx` (shade 0..1); inside the shadow it is the colour of old blood."""
    dx, dy = f.x - x, f.y - y; d = np.hypot(dx, dy); m = d < r; e = d / r; sea = noise(dx * (4.2 / r) + seed, dy * (4.2 / r) + seed * 2); i = np.where(sea > 0.56, 3, np.where(sea > 0.42, 4, 5)); i = np.where(e > 0.92, i - 1, i)
    if r > 12:
        for k in range(5): a, q, s = (k * 2.4 + seed), 0.25 + 0.09 * k, r * (0.07 + 0.02 * (k % 3)); h = np.hypot(dx - math.cos(a) * r * q, dy - math.sin(a) * r * q); i = np.where(h < s, 3, i); i = np.where((h >= s) & (h < s + 1.0) & (np.arctan2(dy - math.sin(a) * r * q, dx - math.cos(a) * r * q) > 0.2) & (np.arctan2(dy - math.sin(a) * r * q, dx - math.cos(a) * r * q) < 1.9), 6, i)
    put(f, m, T_MOON, np.clip(i, 2, 6))
    R2 = r * 2.6; X = x - sx * (R2 + r) + sx * shade * (R2 + r) * 0.93; w = (np.hypot(f.x - X, dy * 1.0) < R2) & m; j = np.clip(i - 2, 1, 4); put(f, w, BLOOD, j); edge = w & (np.hypot(f.x - X, dy) > R2 - max(1.2, r * 0.10)); put(f, edge, BLOOD, 1)


def small(f: Frame, x, y, r, u, live, is_sun, t, seed) -> None:
    """One of the others. u: how far its eclipse has come (0 whole light, 1 total)."""
    r = r * live
    if r < 1.0:
        if live > 0.05: put(f, (np.abs(f.x - x) < 1) & (np.abs(f.y - y) < 1), T_SUN if is_sun else T_MOON, 5)
        return
    way = 1 if int(seed) % 2 else -1
    if is_sun:
        if u >= 1: crown(f, x, y, r, t, 0.75, seed, T_SUN); put(f, np.hypot(f.x - x, f.y - y) < r - 0.2, T_SUN, 0); return
        sun_face(f, x, y, r, t, seed); d = 2.1 * r * (1 - u); a = 0.4 * way; put(f, (np.hypot(f.x - x - way * d * math.cos(a), f.y - y - d * math.sin(a)) < r * 1.02) & (np.hypot(f.x - x, f.y - y) < r + 0.6), T_SUN, 0)
    else:
        moon_face(f, x, y, r, seed, min(1.0, u * 1.15), 1.0, way)
        if u >= 1: h = np.hypot(f.x - x, f.y - y); put(f, (h >= r - 0.2) & (h < r + 1.0) & (noise(f.x * 0.5 + seed, f.y * 0.5) > 0.35), BLOOD, 4)


def scatter() -> list:
    r = np.random.default_rng(44); got = []
    for _ in range(20000):
        n = len(got)
        if n >= 20: break
        z = r.uniform(7.5, 11) if n < 6 else (r.uniform(4.5, 6.5) if n < 12 else r.uniform(2.4, 3.6)); x, y = r.uniform(z, W - z), r.uniform(8, HY - 4 - z * 0.5)
        if math.hypot((x - CX) / 1.25, y - CY) < 56 + z or (abs(x - HX) < 22 + z and y > HY - 56 - z) or (24 - z < x < 198 + z and 38 - z < y < 62 + z): continue
        if any(math.hypot(x - q[0], y - q[1]) < (z + q[2]) * 1.45 + 2 for q in got): continue
        got.append((x, y, z, r.uniform(-0.98, -0.62), r.uniform(-0.55, -0.10), r.uniform(0.22, 0.42), float(int(r.uniform(1, 60)))))
    return got


def main() -> None:
    fps = 24.0; fr = []; oth = scatter()
    for k in range(int((1.10 + 0.62) * fps)):
        t = -1.10 + (k + 0.5) / fps; f = Frame(W, H)
        for x, y, z, born, whole, shut, sd in oth:
            if t < born: continue
            live = min(1.0, 1.12 * sm((t - born) / 0.12)) * (1 - sm((t - shut) / 0.10)); small(f, x, y, z, min(1.0, max(0.0, (t - born - 0.05) / (whole - born - 0.05))), live, x < CX, t, sd)
        live = sm((t + 1.10) / 0.16); end = sm((t - 0.34) / 0.16); r = R * (0.25 + 0.75 * live) * (1 + 0.10 * sm((t + 0.05) / 0.05)) * (1 - end)
        jx = (1 if k % 2 else -1) * 0.5 * (t > -0.30) * (t < 0.3)
        if r > 1.5:
            x, y = CX + jx, CY; h = np.hypot(f.x - x, f.y - y)
            if t < TOTAL:
                u = sm((t + 1.00) / (TOTAL + 1.00)); gap = 2.15 * r * (1 - u); mx, my = x + gap * 0.96, y - gap * 0.26; crown(f, x, y, r, t, 0.16 + 0.10 * u, 7.0, T_SUN); sun_face(f, x, y, r, t, 7.0)
                if u < 0.97: moon_face(f, mx, my, r * 1.01, 5.0, 0.12 + 0.88 * u, 1.0, 1.0)
                over = (np.hypot(f.x - mx, f.y - my) < r * 1.01) & (h < r); put(f, over & (np.hypot(f.x - mx, f.y - my) > r * 1.01 - 1.2), T_SUN, 0)      # a dark lip where it bites
                if u > 0.55: hid = np.hypot(f.x - mx, f.y - my) < r * 1.01 * sm((u - 0.55) / 0.4); put(f, hid, T_MOON, 0)
            else:
                z = t - TOTAL; grow = 0.35 + 0.75 * sm(z / 0.10) - 0.18 * sm((z - 0.10) / 0.2) + 0.55 * sm((t + 0.05) / 0.05) * (1 - 0.5 * sm(t / 0.2)); crown(f, x, y, r, t, grow, 7.0); put(f, h < r - 0.1, T_SUN, 0)
                an = np.arctan2(f.y - y, f.x - x); rim = (h >= r - 1.6) & (h < r + 0.6)
                if z < 0.16: bead = noise(an * 9 + 30, an * 0 + math.floor(z * 24)) > 0.42 + z * 2; put(f, rim & bead & (an > -2.4) & (an < 1.2), T_SUN, 6)
                if z < 0.24:      # the diamond: the last of the sun on the shoulder that faces the hero
                    s = (1 - z / 0.24) * 15; ox, oy = x - r * 0.80, y + r * 0.60; ax, ay = np.abs(f.x - ox), np.abs(f.y - oy); star = (ax * ay < 1.1 + s * 0.16) & (ax + ay < s); put(f, star, T_SUN, 5); put(f, (ax + ay < s * 0.42), T_SUN, 6)
                if t > -0.05:      # it bears down: light runs round its edge
                    w = noise(an * 5 - t * 9, an * 0 + 3) > 0.55; put(f, (h < r) & (h > r - 1.6) & w & (f.x < x), T_SUN, 4); put(f, (h < r) & (h > r - 1.6) & w & (f.x >= x), T_MOON, 4)
        elif end < 1: put(f, (np.abs(f.y - CY) < 1) & (np.abs(f.x - CX) < 14 * (1 - end) + 3), T_SUN, 6)
        fr.append(f)
    save(OUT, "sky_eclipse", fr, (HX, HY), fps=fps)


if __name__ == "__main__": main()
