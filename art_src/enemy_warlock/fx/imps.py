"""Imp Rush's effects, 60 fps, one cell = one art px (4.96 pt): python -I imps.py <out dir>   All pivots: the hero's feet; the imps come from the right (the lantern hangs about 88 px away).
  imp_one    the first imp: a gob of lantern fire lands, an imp stands up out of it, two bounds and a leap, claws in at 0.80 s (= the blow), hangs on (1.1 s)
  imp_two    the second, bigger one: born with the first, it waits snarling, then leaps high over (blow at 1.55 s, 1.85 s in all)
  imp_rake   it tears at him and springs off into flame (when the blow lands, 0.55 s)
  imp_cut    parried: it is flung back and burns away (0.6 s)
  imp_miss   dodged: it claws the bare stones and goes up in flame (0.6 s)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from soulfire import *  # noqa: E402,F403

OUT = Path(sys.argv[1])
W, H, CX, GY = 128, 84, 26.0, 78.0
NO = Noise(51, 24, 24)
BONE_D, BONE, BONE_L = (84, 88, 112), (152, 160, 186), (232, 240, 248)
# h: hip above its ground, lean: of the back towards the left, a/b: near / far arm (upper, fore; 0 right, 90 down, 180 left, 270 up), p/q: near / far foot from the hip's foot point (x, up), tail, mouth
CROUCH = dict(h=5.5, lean=50, a=(120, 160), b=(95, 140), p=(-3, 0), q=(4, 0), tail=-30, mouth=0.0)
SNARL = dict(h=7.6, lean=44, a=(148, 232), b=(172, 258), p=(-3.5, 0), q=(4, 0), tail=-60, mouth=1.0)
GATHER = dict(h=6.5, lean=62, a=(70, 105), b=(95, 125), p=(-4, 0.5), q=(-1, 0), tail=-10, mouth=0.4)
STRETCH = dict(h=7.5, lean=72, a=(172, 190), b=(192, 205), p=(9, 3), q=(7, 5), tail=10, mouth=0.6)
LEAP = dict(h=7.0, lean=30, a=(252, 222), b=(275, 240), p=(5, 2), q=(7.5, 4), tail=30, mouth=1.0)
STRIKE = dict(h=7.0, lean=56, a=(165, 128), b=(185, 150), p=(1, 2), q=(6, 4), tail=-50, mouth=1.0)
CLING = dict(h=6.0, lean=34, a=(178, 160), b=(196, 180), p=(-5, 2), q=(-3, 5), tail=40, mouth=1.0)
FLUNG = dict(h=6.0, lean=-34, a=(215, 175), b=(300, 260), p=(-7, 5), q=(-4, 8), tail=70, mouth=1.0)


def mix(a: dict, b: dict, u: float) -> dict:
    u = max(0.0, min(1.0, u)); m = lambda x, y: tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return {k: m(a[k], b[k]) for k in a}


def curve(x, y, a, bend, L, n=4):
    p = [(x, y)]
    for i in range(n): q = math.radians(a + bend * (i + 0.5) / n); p.append((p[-1][0] + L / n * math.cos(q), p[-1][1] + L / n * math.sin(q)))
    return p


def horn(f, pts, w, near=True):
    stroke(f, pts, w, 0.7, INK, 1.0); stroke(f, pts, w, 0.7, BONE_D); stroke(f, [(x - 0.3, y - 0.5) for x, y in pts[:-1]], w * 0.55, 0.7, BONE if near else BONE_D)
    if near: f.line(pts[1][0] - 0.4, pts[1][1] - 0.7, pts[2][0] - 0.4, pts[2][1] - 0.7, 0.9, 0.8, BONE_L)


def imp(f, x: float, y: float, s: float, P: dict, k: int = 0) -> None:
    """(x, y): the point on the ground under its hip. A starved thing: bones and knobbly joints, a hollow belly under a cage of ribs, spikes down the back, a long jaw full of teeth."""
    c = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a))); hx, hy = x, y - P["h"] * s; le = math.radians(P["lean"]); nx, ny = hx - 8.4 * s * math.sin(le), hy - 8.4 * s * math.cos(le); hd = (nx - 2.8 * s, ny - 2.4 * s)

    def limb(pts, w, near):
        for g in (1.0, 0.0):
            for i, (a, b) in enumerate(zip(pts, pts[1:])): f.line(*a, *b, (w * (0.62, 0.5)[i]) * s + 2 * g, (w * (0.5, 0.42)[i]) * s + 2 * g, INK if g else (FLESH if near else FLESH_D))
            for i, q in enumerate(pts): f.disc(*q, w * (0.44, 0.46, 0.36)[i] * s + g, INK if g else (FLESH if near else FLESH_D))
        if near: [f.disc(q[0] - 0.3, q[1] - 0.6, 0.75 * s, FLESH_L) for q in pts[:2]]

    def arm(sh, a, near):
        e = (sh[0] + 5.8 * s * c(a[0])[0], sh[1] + 5.8 * s * c(a[0])[1]); w = (e[0] + 6.2 * s * c(a[1])[0], e[1] + 6.2 * s * c(a[1])[1])
        for o in (-34, -4, 26): horn(f, curve(*w, a[1] + o, -46 if a[1] > 215 else 46 if a[1] < 145 else -30, 6.4 * s, 3), 1.7 * s, near)
        limb([sh, e, w], 3.6, near)

    def leg(p, off, near):
        hp = (hx + off * s, hy); ft = (x + p[0] * s, y - p[1] * s); dx, dy = ft[0] - hp[0], ft[1] - hp[1]; L = 5.2 * s; d = max(0.5, min(math.hypot(dx, dy), 2 * L - 0.2)); b = math.acos(max(-1, min(1, d / (2 * L)))); a0 = math.atan2(dy, dx); kn = (hp[0] + L * math.cos(a0 + b), hp[1] + L * math.sin(a0 + b))
        for o in (0.0, 1.5): f.line(ft[0], ft[1] - o * 0.4, ft[0] - 4.0 * s, ft[1] + 0.2 - o, 1.9, 1.2, INK); f.line(ft[0], ft[1] - o * 0.4, ft[0] - 3.6 * s, ft[1] - o, 1.0, 0.8, BONE if near else BONE_D)
        limb([hp, kn, ft], 4.0, near)
    sh = (nx + 1.0 * s, ny + 1.6 * s); leg(P["q"], 1.0, False); arm((sh[0] - 1.6 * s, sh[1] - 0.8), P["b"], False)
    t0 = P["tail"]; tl = [(hx + 1.2 * s, hy)]
    for i in range(6): tl.append((tl[-1][0] + 2.5 * s * c(t0 - i * 17)[0], tl[-1][1] + 2.5 * s * c(t0 - i * 17)[1]))
    for col, g in ((INK, 1.0), (FLESH, 0.0)): stroke(f, tl, 1.5 * s, 0.8, col, g)
    tx, ty = tl[-1]; fl = 1 if k // 3 % 2 else -1; f.disc(tx, ty - 0.6, 2.8 * s, FIRE[1]); f.line(tx, ty, tx + fl, ty - 6 * s, 3.2 * s, 0.8, FIRE[1]); f.disc(tx, ty - 0.4, 1.8 * s, FIRE[2]); f.disc(tx, ty, 1.0 * s, FIRE[4])
    ux, uy = (nx - hx) / (8.4 * s), (ny - hy) / (8.4 * s); bx, by = -uy, ux                                                             # along the spine, and out of the back
    if bx * 1.0 + by * -0.5 < 0: bx, by = -bx, -by
    at = lambda u, o=0.0: (hx + ux * 8.4 * s * u + bx * o * s, hy + uy * 8.4 * s * u + by * o * s)
    for u, L in ((0.12, 2.6), (0.42, 3.6), (0.72, 4.2), (0.98, 3.4)): a = math.degrees(math.atan2(by - uy * 0.5, bx - ux * 0.5)); (stroke(f, curve(*at(u, 0.4), a, 14, (L + 1.4) * s, 2), 2.2 * s, 0.7, INK, 0.8), stroke(f, curve(*at(u, 0.4), a, 14, (L + 1.2) * s, 2), 1.6 * s, 0.7, BONE_D))
    spine = [at(0.0), at(0.34, 1.0), at(0.7, 1.1), at(1.0)]; wd = (2.2, 1.7, 3.0, 2.3)
    for g in (1.0, 0.0):
        for i in range(3): f.line(*spine[i], *spine[i + 1], wd[i] * 2 * s * 0.9 + 2 * g, wd[i + 1] * 2 * s * 0.9 + 2 * g, INK if g else FLESH_D)
        for q, w in zip(spine, wd): f.disc(*q, w * s * 0.92 + g, INK if g else FLESH_D)
    stroke(f, [at(0.05, 0.9), at(0.4, 1.8), at(0.95, 1.4)], 1.4 * s, 1.6 * s, FLESH)
    for u in (0.52, 0.72, 0.92): a, b = at(u, 1.6), at(u - 0.12, -1.7); f.line(*a, *b, 0.9, 0.9, FLESH_L)                              # the ribs
    leg(P["p"], -0.6, True)
    X, Y, m = hd[0], hd[1], P["mouth"]                                                                                          # the head: far horn, skull, jaws, near horn
    horn(f, curve(X - 1.0 * s, Y - 2.4 * s, -74, 78, 9.0 * s), 2.2 * s, False); ja = math.radians(172 - 34 * m); jw = (X - 0.6 * s, Y + 1.6 * s); jt = (jw[0] + 6.4 * s * math.cos(ja), jw[1] + 6.4 * s * math.sin(ja)); mz = (X - 6.6 * s, Y + 0.7 * s)
    for col, g in ((INK, 1.0), (FLESH_D, 0.0)): f.line(*jw, *jt, 2.6 * s + 2 * g, 1.3 * s + 2 * g, col)
    if m > 0.2: [f.line(X - 1.0 * s, Y + 1.8 * s, X - 5.4 * s, Y + (1.9 + v * m) * s, 1.2, 1.0, RED_D) for v in (0.4, 1.4, 2.4)]
    for col, g in ((INK, 1.0), (FLESH, 0.0)): f.disc(X, Y, 3.4 * s + g, col); f.line(X - 1.0 * s, Y - 0.2 * s, *mz, 4.6 * s + 2 * g, 2.0 * s + 2 * g, col); f.line(X + 1.6 * s, Y, X + 6.4 * s, Y - 1.4 * s, 2.2 * s + 2 * g, 0.7 + g, col)
    f.line(X + 0.4, Y - 1.8 * s, X - 5.0 * s, Y - 0.6 * s, 1.3 * s, 0.9, FLESH_L)
    for q in (6.0, 4.4, 2.8, 1.4): px = math.floor(X - q * s) + 0.5; f.put((f.x == px) & (f.y > Y + 1.1 * s) & (f.y < Y + 2.3 * s + 0.4), BONE_L)
    if m > 0.3:
        for q in (0.5, 0.92): px, py = jw[0] + (jt[0] - jw[0]) * q, jw[1] + (jt[1] - jw[1]) * q; f.put((f.x == math.floor(px) + 0.5) & (f.y < py) & (f.y > py - 1.7), BONE_L)
    ex, ey = math.floor(X - 1.8 * s) + 0.5, math.floor(Y - 0.6 * s) + 0.5; f.put((np.abs(f.x - ex) < 1.6) & (f.y == ey), RED); f.put((f.x == ex + 1) & (f.y == ey - 1), RED); f.put((f.x == ex - 1) & (f.y == ey), RED_H)
    horn(f, curve(X + 1.4 * s, Y - 2.6 * s, -62, 84, 10.5 * s), 2.6 * s); arm(sh, P["a"], True)


def burn(f, k: int, u: float) -> None:
    """Eats the picture away as fire: u 0 whole, 1 gone."""
    if u <= 0: return
    n = NO.at(f.x / 5.0, f.y / 5.0 + k * 0.12) * 0.8 + 0.1 + (f.y - f.y.min()) * 0; on = f.a[..., 3] > 0; e = n - u * 1.1
    f.a[on & (e < 0)] = 0
    for lv, col in ((0.16, FIRE[1]), (0.11, FIRE[2]), (0.05, FIRE[4])): f.put(on & (e >= 0) & (e < lv), col)


def blaze(f, x: float, y: float, r: float, hgt: float, k: int, gain: float) -> None:
    if gain <= 0.03: return
    dx, up = f.x - x, y - f.y; s = np.clip(up / max(1.0, hgt * gain), 0, 2); heat(f, np.where(up > -1.5, 1.2 - s - (np.abs(dx) / r) ** 3 + (NO.at(f.x / 5.0 + x, f.y / 6.0 + k * 0.2) - 0.5) * (0.6 + 0.6 * s) - 0.7 * (1 - gain), -1))


def gob(f, x: float, y: float, dx: float, dy: float, k: int) -> None:
    d = max(0.1, math.hypot(dx, dy)); ux, uy = dx / d, dy / d
    for g, col in ((1.2, FIRE[0]), (0.0, FIRE[1]), (-1.2, FIRE[2]), (-2.4, FIRE[4])):
        for i in range(7): q = 4.6 * (1 - i / 7.5) + g; (q > 0.4) and f.disc(x - ux * i * 2.0, y - uy * i * 2.0 + math.sin(k * 0.9 + i) * 0.5, q, col)


def rush(name: str, s: float, total: float, hit: float, land: tuple, wait: float, spring: tuple, peak: float, seed: int) -> None:
    """land = (time it lands, x); wait: when it starts to run; spring = (time of the leap, x)."""
    fr = []; lt, lx = land; st, sx = spring; dust = []
    for k in range(int(round(total * FPS))):
        f, t = Frame(W, H), k / FPS; X, Y, P, sc, b = None, GY, None, s, 0.0
        if t < lt:
            u = t / lt; x = CX + 88 + (lx - 88) * u; y = GY - (22 * (1 - u) + 26 * 4 * u * (1 - u)); gob(f, x, y, lx - 88, 22 - 104 * (1 - 2 * u), k)
        elif t < wait:
            u = min(1.0, (t - lt) / 0.16); X, sc = CX + lx, s * (0.35 + 0.65 * ease(u)); hold = t - lt - 0.16
            P = mix(CROUCH, SNARL, min(1, hold / 0.14)) if hold > 0 and wait - lt > 0.3 else dict(CROUCH)
            if hold > 0 and wait - lt > 0.3: P = dict(P, h=P["h"] + 0.8 * math.sin(t * 16), a=(P["a"][0], P["a"][1] + 14 * math.sin(t * 13)), b=(P["b"][0], P["b"][1] + 14 * math.sin(t * 13 + 1)), tail=P["tail"] + 16 * math.sin(t * 9)); P = mix(P, CROUCH, (t - (wait - 0.1)) / 0.1)
            b = 0.55 * (1 - u)
        elif t < st:
            u = (t - wait) / (st - wait); X = CX + lx + (sx - lx) * u; n = 2 * u % 1.0; Y = GY - 6.5 * math.sin(math.pi * n); P = mix(GATHER, STRETCH, math.sin(math.pi * n)); (k % 3 == 0 and n < 0.4) and dust.append((X + 5, t))
        elif t < hit:
            u = (t - st) / (hit - st); X = CX + sx + (9 - sx) * u; Y = GY - (15 * u + peak * 4 * u * (1 - u)); P = mix(mix(STRETCH, LEAP, u / 0.45), STRIKE, (u - 0.72) / 0.28)
        else:
            u = (t - hit) / (total - hit); X, Y = CX + 9 + 0.5 * math.sin(t * 60), GY - 15 + 2 * u; P = mix(STRIKE, CLING, u * 4); b = max(0.0, (u - 0.72) / 0.28)
        if P: imp(f, X, Y, sc, P, k); burn(f, k, b)
        if lt <= t < lt + 0.45: blaze(f, CX + lx, GY, 9 + 3 * s, 20, k, 1 - (t - lt) / 0.45)
        for x, t0 in dust:
            u = (t - t0) / 0.3
            if u < 1: q = 2.6 * (1 - u) + 0.6; f.disc(x + 5 * u, GY - q * 0.6 - 2 * u, q, ASH if u < 0.5 else ASH_D)
        if hit - 0.02 <= t < hit + 0.09:                                                                                            # the claws' three bright paths
            u = (t - hit + 0.02) / 0.11
            for i in range(3): x0, y0 = CX + 8 - i * 4, GY - 46 + i * 2; f.line(x0 + 4, y0, x0 + 4 - 13 * min(1, 0.4 + u * 1.4), y0 + 26 * min(1, 0.4 + u * 1.4), 0.8, 2.2 * (1 - u) + 0.6, FIRE[4] if u < 0.6 else FIRE[2])
        f.put(f.y > GY + 1.5, (0, 0, 0), 0); fr.append(f)
    save(OUT, name, fr, FPS, (CX, GY))


def sparks(r, n: int, a0: float, a1: float, v0: float, v1: float) -> list: return [(r.uniform(a0, a1), r.uniform(v0, v1), r.uniform(0.18, 0.45), r.uniform(0.8, 1.8), i % 3) for i in range(n)]


def fly(f, sp: list, x: float, y: float, t: float, cols=((FIRE[1], FIRE[3]), (FIRE[1], FIRE[4]), (RED_D, RED))) -> None:
    for a, v, life, z, c in sp:
        if 0 < t < life: q, d, e = math.radians(a), 4 + v * t * (1 - 0.8 * t), 1 - t / life; X, Y = x + d * math.cos(q), y + d * math.sin(q) + 90 * t * t; f.put((np.abs(f.x - X) < z * e + 0.6) & (np.abs(f.y - Y) < z * e + 0.6), cols[c][0]); f.put((np.abs(f.x - X) < z * e) & (np.abs(f.y - Y) < z * e), cols[c][1])


def endings() -> None:
    r = np.random.default_rng(8); s = 1.12; a, b, c = [], [], []; s1, s2, s3 = sparks(r, 20, 110, 250, 60, 170), sparks(r, 24, -80, 50, 60, 200), sparks(r, 18, 190, 350, 50, 140)
    for k in range(36):
        t = k / FPS; f = Frame(W, H); u = min(1.0, t / 0.34)                                                                       # torn at: marks over the chest, it springs off to the right
        imp(f, CX + 9 + 24 * ease(u, 1.6), GY - (15 * (1 - u) + 15 * 4 * u * (1 - u)), s, mix(mix(CLING, STRIKE, t / 0.05), LEAP if t < 0.2 else CROUCH, (t - 0.05) / 0.15), k); burn(f, k, (t - 0.2) / 0.3)
        g = [0.5, 1, 1, 1, 1, 0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1][k] if k < 15 else 0
        if g:
            for i in range(3):
                x0, y0 = CX + 15 - i * 1.5, GY - 47 + i * 9; pts = [(x0, y0), (x0 - 9, y0 + 7), (x0 - 20, y0 + 17), (x0 - 27, y0 + 27)][:2 + min(2, k)]
                for w, col in ((5.4, FIRE[1]), (3.6, RED), (1.8, FIRE[4])): n = len(pts); [f.line(*pts[j], *pts[j + 1], w * g * (0.35 + 0.65 * math.sin(math.pi * (j + 0.4) / 3.4)), w * g * (0.35 + 0.65 * max(0, math.sin(math.pi * (j + 1.3) / 4.4))), col) for j in range(n - 1)]
        fly(f, s1, CX, GY - 34, t); f.put(f.y > GY + 1.5, (0, 0, 0), 0); a.append(f)
        f = Frame(W, H); u = min(1.0, t / 0.42); X, Y = CX + 9 + 44 * ease(u, 1.7), GY - (18 * (1 - u) + 24 * 4 * u * (1 - u))                    # parried
        imp(f, X, Y, s, mix(CLING, FLUNG, t / 0.06), k); burn(f, k, (t - 0.16) / 0.34)
        if k < 7: L = (10, 22, 26, 24, 18, 12, 6)[k]; f.line(CX + 12 - L * 0.4, GY - 28 + L, CX + 12 + L * 0.4, GY - 28 - L, 3.4, 0.6, FIRE[3]); f.line(CX + 12 - L * 0.3, GY - 28 + L * 0.7, CX + 12 + L * 0.3, GY - 28 - L * 0.7, 1.6, 0.6, FIRE[4])
        fly(f, s2, CX + 10, GY - 28, t); f.put(f.y > GY + 1.5, (0, 0, 0), 0); b.append(f)
        f = Frame(W, H); u = min(1.0, t / 0.12); imp(f, CX + 9 - 9 * u - 3 * ease((t - 0.12) / 0.2), GY - 15 * (1 - u ** 2), s, mix(STRIKE, CROUCH, (t - 0.08) / 0.08), k); burn(f, k, (t - 0.24) / 0.3)   # dodged
        if t > 0.1:
            u = (t - 0.1) / 0.26
            if u < 1: [f.line(CX - 8 - i * 4 + 6 * u, GY - 1 - i % 2, CX - 16 - i * 4, GY, 1.6 * (1 - u) + 0.6, 0.6, FIRE[3]) for i in range(3)]
            fly(f, s3, CX - 8, GY - 2, t - 0.1, ((ASH_D, ASH_L), (FIRE[1], FIRE[3]), (ASH_D, ASH)))
        blaze(f, CX - 3, GY, 11, 18, k, max(0.0, 1 - abs(t - 0.4) / 0.2)); f.put(f.y > GY + 1.5, (0, 0, 0), 0); c.append(f)
    save(OUT, "imp_rake", a, FPS, (CX, GY)); save(OUT, "imp_cut", b, FPS, (CX, GY)); save(OUT, "imp_miss", c, FPS, (CX, GY))


rush("imp_one", 1.0, 1.1, 0.80, (0.17, 64), 0.32, (0.60, 28), 10, 1)
rush("imp_two", 1.22, 1.85, 1.55, (0.20, 74), 1.05, (1.27, 44), 26, 2)
endings()
