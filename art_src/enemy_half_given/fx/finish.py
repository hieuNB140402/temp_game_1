"""Finish It. Usage: python -I finish.py <vfx dir> <rig dir> [names]     anchor of the doors: the hero's feet
door1: behind the hero, the point comes at his back   door2: over his head, it comes down   door3: before him, and the whole blade swings through   run_through, severed: on the hero
The blade is his own (the rig's sword with his blood on it), at the hero's pixel, which makes it half as large again."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
from kit import COAL, FINE, FIRE, INK, LIGHT, RED, TILE, WINE, Frame, Gore, save  # noqa: E402
from loose import wound  # noqa: E402
from states import slit  # noqa: E402

W, H, PX, PY = 230, 184, 104, 158; EYE = (24.0, 51.0); LONG = 54.8; cl = lambda q: min(1.0, max(0.0, q)); ez = lambda q: cl(q) ** 2 * (3 - 2 * cl(q))
SWORD = None


def steel(f: Frame, ex, ey, ang: float, keep, big: float = 1.0) -> None:
    """The blade: its foot at (ex, ey), pointing to `ang` (0 = right, 90 = down), drawn where `keep`."""
    a = math.radians(ang); dx, dy = f.x - ex, f.y - ey; al, ov = (dx * math.cos(a) + dy * math.sin(a)) / big, (dy * math.cos(a) - dx * math.sin(a)) / big; ux, uy = -0.4155, -0.9096
    sx, sy = np.floor(EYE[0] + al * ux - ov * uy).astype(int), np.floor(EYE[1] + al * uy + ov * ux).astype(int); h, w = SWORD.shape[:2]; m = keep & (al > 6.5) & (sx >= 0) & (sy >= 0) & (sx < w) & (sy < h); q = np.zeros(f.x.shape, bool); q[m] = SWORD[sy[m], sx[m], 3] > 0; f.a[q] = SWORD[sy[q], sx[q]]


def cut_open(f: Frame, cx, cy, h, w, t, light, flat: bool = False) -> None:
    """states.slit, standing or lying"""
    if h < 1: return
    if light < 1:                                                           # not open yet: a scratch in the air, thick in the middle and gone at both ends, that will not hold still
        P = [(3.2 * (FINE[(i * 5 + int(t * 15) * 7) % TILE, 33] - 0.5), -h + 2 * h * i / 16) for i in range(17)]; P = [(cy + a, cx + b)[::-1] if flat else (cx + a, cy + b) for a, b in P]
        for m, col in ((3.0, WINE), (1.9, FIRE), (0.9, LIGHT)):
            for i in range(16): z = m * math.sin(math.pi * (i + 0.5) / 16) ** 0.8; z > 0.55 and f.line(*P[i], *P[i + 1], z, z, col)
        return
    if not flat: slit(f, cx, cy, h, w, t, light); return
    g = Frame(f.a.shape[0], f.a.shape[1]); slit(g, cy, cx, h, w, t, light); a = g.a.transpose(1, 0, 2); m = a[..., 3] > 0; f.a[m] = a[m]


def opening(t: float, hit: float, shut: float, early: float = 0.07) -> tuple:
    """-> how long, how wide, how bright: a hair line runs out, stands and trembles, is thrown open as the blade comes, and shuts from both ends."""
    a = ez(t / 0.16); b = cl((t - hit + early) / 0.05); c = cl((t - shut) / 0.11); return a * (1 - 0.94 * c * c), (0.5 + 0.5 * b * (1 - c)) * (1 - 0.3 * c), 1.0 if b > 0 and c < 1 else 0.6


def door(o: Path, n: int) -> None:
    global SWORD
    hit = (0.46, 0.42, 0.50)[n - 1]; r = np.random.default_rng(90 + n); g = Gore(PY + 4, 420.0); L, M = [], []; stay, shut = (0.17, 0.42) if n < 3 else (0.0, 0.34); X, Y = ((PX - 33, PY - 37), (PX, PY - 93), (PX + 45, PY - 40))[n - 1]
    way = (0, 90, 180)[n - 1]
    for k in range((12, 12, 26)[n - 1]):
        if n < 3: a = math.radians(way + r.uniform(-38, 38)); v = r.uniform(60, 190); g.add(hit - 0.055 + r.uniform(0, 0.03), r.uniform(0.35, 0.6), X + 3 * math.cos(a), Y + 3 * math.sin(a) + r.uniform(-5, 5) * (n == 1), v * math.cos(a), v * math.sin(a), r.uniform(0.8, 2.2))
        else: a = math.radians(r.uniform(100, 215)); v = r.uniform(80, 230); q = r.uniform(30, 62); g.add(hit - 0.02 + (215 - math.degrees(a)) / 115 * 0.03, r.uniform(0.4, 0.7), X + q * math.cos(a), Y + q * math.sin(a), v * math.sin(a), -v * math.cos(a) * 0.8, r.uniform(0.9, 2.6))
    for k in range(int((hit + shut + 0.40) * 60)):
        t = k / 60; f, q = Frame(W, H), Frame(W, H); lg, wd, li = opening(t, hit, hit + shut, 0.07 if n < 3 else 0.15); size, broad = ((25, 5.0), (23, 5.0), (43, 7.5))[n - 1]; e = f if n == 1 else q
        if t < hit + shut + 0.11: cut_open(e, X, Y, size * lg, broad * wd * (0.35 if li < 1 else 1), t, li, n == 2)
        u = t - hit
        if n < 3 and u > -0.055:
            come = 1 - (1 - cl((u + 0.055) / 0.055)) ** 2; go = cl((u - stay) / 0.16) ** 2; d = (LONG + 4) * (1 - come + go) - 1.5 * math.sin(60 * cl(u / 0.1)) * (0 < u < 0.1)
            if n == 1: steel(q, X - d, Y, 0, q.x > X, 1.05)
            else: steel(q, X, Y - d, 90, q.y > Y, 1.05)
            if u < 0.03:                                                    # the way it came, for three frames
                for i, w in enumerate((7.0, 3.0)): A, B = 4, (LONG - 6) * come; c = (INK, FIRE)[i]; q.line(X + A * (n == 1), Y + A * (n == 2), X + B * (n == 1), Y + B * (n == 2), 0.5, w * (1 - 0.4 * (u > 0)), c) if u < 0 else None
        elif n == 3 and u > -0.13:
            s = lambda v: -84 - 146 * (cl((v + 0.13) / 0.15) ** 1.5); now, tail = s(u), s(u - 0.075) if u < 0.05 else s(-0.025 + (u - 0.05) * 0.95); R = LONG * 1.18; an = np.degrees(np.arctan2(q.y - Y, q.x - X)); an = np.where(an > -80, an - 360, an); rr = np.hypot(q.x - X, q.y - Y); v = np.clip((tail - an) / max(1e-3, tail - now), 0, 1); on = (an <= tail) & (an >= now) & (q.x < X + 1)
            no = FINE[np.floor(rr * 1.4).astype(int) % TILE, np.floor(an * 0.18).astype(int) % TILE]; deep = R * (0.74 * v ** 0.8 * (0.72 + 0.5 * no)) * (1 - 0.7 * cl((u - 0.05) / 0.1))
            if tail - now > 1: q.put(on & (rr < R) & (rr > R - deep), INK); q.put(on & (rr < R - 3) & (rr > R - deep * 0.45), COAL); q.put(on & (rr < R) & (rr > R - 4.5 * v), WINE); q.put(on & (rr < R) & (rr > R - 3.0 * v), RED); q.put(on & (rr < R) & (rr > R - 2.0 * v), FIRE); u < 0.06 and q.put(on & (rr < R) & (rr > R - 1.1) & (v > 0.45), LIGHT)
            back = cl((u - 0.13) / 0.16) ** 2; back < 1 and steel(q, X + (LONG + 6) * 1.18 * back * -math.cos(math.radians(now)), Y - (LONG + 6) * 1.18 * back * math.sin(math.radians(now)), now, q.x < X, 1.18)
        g.draw(q, t, 0.6); L.append(f); M.append(q)
    if n == 1: save(o, "door1_back", L, (PX, PY)); save(o, "door1_front", M, (PX, PY))
    else: save(o, f"door{n}", M, (PX, PY))


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["door1", "door2", "door3", "run_through", "severed"]; SWORD = np.asarray(Image.open(rig / "sword_t1.png").convert("RGBA"))[2::4, 2::4]
    for n in (1, 2, 3): f"door{n}" in names and door(o, n)
    if "run_through" in names: wound(o, "run_through", [(-24, 3, 24, 1, 9.0, -2)], 95, (-28, 28))
    if "severed" in names: wound(o, "severed", [(20, -34, -16, 32, 12.0, -9), (24, -20, -8, 34, 5.0, -8)], 96, (110, 215))
