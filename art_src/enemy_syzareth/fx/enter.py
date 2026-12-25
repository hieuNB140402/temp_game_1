"""Syzareth comes into a fight (rig/tools/syzareth_enter.py): python -I enter.py <rig dir> <out dir> [names]. Pivot: his place on the floor; the hero's pixel.
night: the dark closes over the whole field, hero and all, towards one point, the last light running in ahead of it; he tears it off with him as he goes.
door: the eclipse he wears, as large as a door. wake: the night and fire he drags out of it. lip: before him, the face of the door over all of him that is still inside.
pit: the same eclipse in the floor; it goes up after him and locks behind his skull. rim: its near edge, before him. weight: his landing. press: the dark that leans in while he gathers himself, and what he
draws into his chest. scream_back, scream_front: the dark thrown out of him on every side."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "rig/tools")]
from figure import SHOW, UP, Figure  # noqa: E402
from kit import Frame, save  # noqa: E402
import syzareth_solve as sv  # noqa: E402
from umbra import TOTAL, VOID, capsule, noise  # noqa: E402
import syzareth_enter as mv  # noqa: E402

RIG, OUT = Path(sys.argv[1]), Path(sys.argv[2]); PLANE = mv.DOOR[0]; TAU = math.tau
SKULL = (0.0, -75.8)      # the point the light runs to
cl = lambda u: min(1.0, max(0.0, u)); out3 = lambda u: 1 - (1 - cl(u)) ** 3


WIDE, LEFT = 404, 30      # a sheet over the whole field: also on a square screen (LEFT: the cells before the 0 all its numbers count from)


def field(w: int, h: int) -> Frame: f = Frame(w, h); f.x = f.x - LEFT; return f


def rays(th: np.ndarray, t: float, k: float, o: float) -> np.ndarray: return noise(np.cos(th) * k + 30 + o, np.sin(th) * k + 30 + t)


def night() -> None:
    W, H, O, fps = WIDE, 206, (222.0, 176.0), 20.0; r = np.random.default_rng(9); fr = []; cx, cy = O[0] + SKULL[0], O[1] + SKULL[1]
    li = [(r.uniform(0, TAU), r.uniform(0, .40), r.uniform(.18, .32), r.uniform(.6, 1.45)) for _ in range(60)]
    for i in range(round((mv.BURST + .46) * fps)):
        t = (i + .5) / fps; f = field(W, H); X, Y = (f.x - cx) * .74, (f.y - cy) * 1.05; d, th = np.hypot(X, Y), np.arctan2(Y, X); tn = TOTAL
        if t < mv.BURST:
            u = cl((t - mv.PULL) / (mv.GONE - mv.PULL)); R = 190 * (1 - u ** 1.25); a = min(1.0, R / 40)      # long torn fingers of it reach in ahead
            q = d - R + a * (52 * (rays(th, t * .5, 5.5, 0) - .45) + 22 * (rays(th, -t, 13, 9) - .5) + 9 * (noise(f.x * .13, f.y * .13 + t * 3) - .5))
            if u >= 1: f.put(np.ones_like(d, bool), VOID)
            else:
                f.put(q > -3.2, tn[1]); f.put((q > -1.6) & (rays(th, t * 2, 9, 40) > .42), tn[3]); f.put(q > 0, VOID); f.put((q > 0) & (q < 26) & (noise(f.x * .05 + 3, f.y * .09 - t) > .60), tn[0])
                for q0, t0, life, w in li:      # what light there was: threads that run to the point, ever faster
                    v = (t - t0) / life
                    if not 0 < v < 1: continue
                    D = lambda s: 150 * (1 - cl(s) ** 1.7) * min(1.0, .35 + R / 130); g = lambda s: (cx + D(s) * math.cos(q0 + .5 * s) / .74, cy + D(s) * math.sin(q0 + .5 * s) / 1.05)
                    for b, c in ((.26, tn[3]), (.15, tn[4]), (.06, tn[5])): f.put(capsule(f, *g(v), *g(v - b), w, .4) > 0, c)
                if u > .45:      # what is left of it: a crooked star that is squeezed out
                    k = math.sin(math.pi * cl((u - .45) / .55)) ** .7
                    for j in range(7): an = j * 2.3 + 7 * t; l = (5 + 9 * noise(j * 3.1, t * 9)) * k; f.put(capsule(f, cx, cy, cx + l * math.cos(an), cy + l * math.sin(an), 1.5 * k, .2) > 0, tn[4])
                    f.disc(cx, cy, 1.7 * k, tn[5])
        else:
            e = t - mv.BURST; ax, ay = O[0] + max(mv.road(t)[0], -150) * .7, O[1] - 74; X, Y = (f.x - ax) * .72, (f.y - ay) * 1.25; d, th = np.hypot(X, Y), np.arctan2(Y, X); R = 4 + 300 * cl(e / .46) ** 1.3; gone = cl((e - .14) / .30)
            q = d - R + 34 * (rays(th, t * .4, 6.5, 70) - .5) + 16 * (noise(f.x * .10, f.y * .10 - t * 2) - .5); hold = noise(f.x * .075 + 5, f.y * .11 + t * 2.2)
            m = (q > 0) & (hold > gone * 1.02); rim = (q > 0) & (q < 1.7) & (hold > gone * 1.02) | m & (hold < gone * 1.02 + .02) & (gone > 0)
            f.put(m, VOID); f.put(m & (q < 20) & (noise(f.x * .06, f.y * .1 + t) > .6), tn[0]); f.put(rim, tn[2]); f.put(rim & (noise(f.x * .2, f.y * .2 + t * 4) > .55) & (e < .4), tn[4])
        fr.append(f)
    save(OUT, "enter_night", fr, (O[0] + LEFT, O[1]), fps=fps)


A0, B0, MID = 34.5, 49.5, mv.DOOR; F = Figure(RIG)
# his own eclipse, dyed in its own colours and drawn as large as a door: from its picture (12 pictures of its fire), never a new one
INK = ((28, 23, 29), (52, 26, 38), (100, 33, 38), (184, 76, 31), (225, 92, 36), (244, 150, 60), (249, 210, 111), (255, 238, 178)); STEPS = (3.6, 6.0, 9.4, 12.4, 15.2, 18.4, 21.6)
CX, CY, PIX, RIM = 13.4, 14.9, 4 * SHOW, 12.0


def halo() -> list:
    a = np.array(Image.open(RIG / "corona.png").convert("RGBA"))[2::4, 2::4].astype(float); n = F.d["flicker"]["frames"]; w = a.shape[1] // n; out = []; yy, xx = np.mgrid[0:a.shape[0], 0:w]; r, th = np.hypot(xx - CX, yy - CY), np.arctan2(yy - CY, xx - CX)
    for k in range(n):
        f = a[:, k * w:(k + 1) * w]; L = (f[..., 0] * 3 + f[..., 1] * 5 + f[..., 2]) / 90; o = f[..., 3] > 0; g = L.copy()
        for y, x in zip(*np.nonzero((np.abs(r - 11.2) < 1.1) & (~o | (L < 9)))):      # a horn was cut out of the ring: it is whole again
            m = (np.abs(r - r[y, x]) < .9) & (np.abs((th - th[y, x] + math.pi) % TAU - math.pi) < .6) & o & (L >= 9); g[y, x] = L[m].mean() if m.any() else 13; o[y, x] = True
        g = np.where((r > 12.4) & (L < 9), 11, g); out.append((np.pad(g, 3, mode="edge"), np.pad(o.astype(float), 3)))
    return out


HALO = halo(); LAND = F.at(F.pose(sv.at(mv.KEYS, mv.JOIN)), "corona", (CX * 4 - 56 + 2, CY * 4 - 68 + 2), UP, *mv.road(mv.JOIN))


def door(f: Frame, t: float, O: tuple, pit: bool = False) -> np.ndarray:
    """The eclipse as it stands at t, upright or in the floor. Gives back how far a cell lies outside it."""
    ring, burst, A_, B_, M = (mv.PIT, mv.RISE, 47.0, 11.5, (0.0, -1.0)) if pit else (mv.RING, mv.BURST, A0, B0, MID)
    z0 = cl((t - mv.TOP + .06) / (mv.JOIN - mv.TOP + .06)) if pit else cl((t - mv.BURST - .12) / .16); z = 1 - (1 - z0) ** 2.2 if pit else 0.0; go = z0 ** 1.4 if pit else 0.0; hush = cl((t - burst + .14) / .10) * (t < burst)
    give = 2.6 * math.exp(-max(0, t - burst) / .10) * (t >= burst) - .9 * hush      # it holds its breath, then he bursts it
    small = RIM * PIX; A, B = (R_ + (small - R_) * z + 2.2 * give for R_ in (A_, B_)); A, B = (A, max(.5, B * (1 - z0 ** 2))) if not pit else (A, B); c = [O[j] + M[j] + (LAND[j] - M[j]) * go for j in (0, 1)]
    X, Y = f.x - c[0], f.y - c[1]; rho = np.maximum(np.hypot(X / A, Y / B), .02); d = np.hypot(X, Y) * (1 - 1 / rho); th = np.arctan2(Y / B, X / A); fine = 1 - z
    j1 = fine * (.75 * (noise(f.x * .22, f.y * .22 - t * 5) - .5) + .5 * (noise(f.x * .6, f.y * .6 + t * 8) - .5)); g, o = HALO[int(t * 24) % len(HALO)]; q = np.where(rho > .5, 1 + (rho - 1) * (1 + .95 * fine), rho) * (1 + .05 * j1) * RIM / rho; at = [Y / B * q + CY + 3 + j1, X / A * q + CX + 3 + j1]      # so large, its fire is drawn half as thick
    L = ndimage.map_coordinates(g, at, order=1, mode="nearest"); on = ndimage.map_coordinates(o, at, order=1) > .5
    run = cl((t - ring) / .22) ** .8; far = np.abs((th - math.radians(-75) + math.pi) % TAU - math.pi) / math.pi; lit = cl((t - ring - .05) / .20); edge = far < run      # it catches fire from its crown, both ways round
    on &= edge & (rho > 1 - 1.02 * lit); L = L + 7 * np.exp(-((far - run) / .07) ** 2) * (run < 1) * (rho > .85) + 3.5 * give * (rho > .90); f.put(on, INK[0])
    warm = fine * (rho < .9) * np.clip(9.5 * rho ** 1.6 + 7 * (noise(X * .06 + 4, Y * .06 + t * 1.6) - .5), 0, 9.2); L = np.where(rho < .90, np.maximum(L, warm), L)      # deep in it something smoulders: he is seen against that
    for lim, k in zip(STEPS, INK[1:]): f.put(on & (L > lim), k)
    return d


def rags(f: Frame, bits: list, e: float, o: tuple, g: float = 60.0) -> None:
    """Rags of fire torn off a rim: they fly, cool and end."""
    for x, y, vx, vy, w, life in bits:
        u = e / life
        if 0 < u < 1: q = lambda s: (o[0] + x + vx * (s - .9 * s * s), o[1] + y + vy * s + g * s * s); f.put(capsule(f, *q(e), *q(max(0, e - .05)), w * (1 - u) ** .7, .4) > 0, INK[6 if u < .25 else 5 if u < .5 else 4 if u < .75 else 3])


def gate() -> None:
    W, H, O, fps = 200, 168, (134.0, 150.0), 30.0; fr = []; r = np.random.default_rng(6); bits = [(A0 * .97 * math.cos(q), B0 * .97 * math.sin(q), r.uniform(-300, -60), r.uniform(-110, 60), r.uniform(1.0, 3.2), r.uniform(.22, .5)) for q in r.uniform(0, TAU, 44)]
    for i in range(round((mv.BURST + .46 - mv.RING) * fps)):
        t = mv.RING + (i + .5) / fps; f = Frame(W, H); door(f, t, O) if t < mv.BURST + .28 else None; rags(f, bits, t - mv.BURST, (O[0] + MID[0], O[1] + MID[1])); fr.append(f)
    save(OUT, "enter_door", fr, O, fps=fps)


def pit() -> None:
    W, H, O, fps = 150, 180, (75.0, 160.0), 30.0; fr = []; r = np.random.default_rng(16); bits = [(47 * math.cos(q), 11 * math.sin(q), 70 * math.cos(q), r.uniform(-300, -90), r.uniform(.7, 2.0), r.uniform(.3, .6)) for q in r.uniform(0, TAU, 46)]
    up = [(r.uniform(-38, 38), r.random(), r.uniform(26, 74), r.uniform(.8, 2.0)) for _ in range(30)]
    for i in range(round((mv.JOIN - mv.PIT) * fps)):
        t = mv.PIT + (i + .5) / fps; f = Frame(W, H); on = cl((t - mv.PIT - .14) / .14) * cl((mv.TOP - .04 - t) / .12); door(f, t, O, True)
        for x, p, h, w in up:      # light and ash go up out of it
            u = (p + (t - mv.PIT) * 2.6) % 1.0
            if on > 0: y = O[1] - 2 - h * u; f.put(capsule(f, O[0] + x * (1 - .25 * u), y, O[0] + x * (1 - .25 * u), y + 9 * (1 - u) + 2, w * on * (1 - u) ** .6, .3) > 0, INK[5 if u < .25 else 4 if u < .6 else 3])
        rags(f, bits, t - mv.RISE, O, 260.0); fr.append(f)
    save(OUT, "enter_pit", fr, O, fps=fps)


def rim() -> None:
    W, H, O, fps = 130, 40, (65.0, 20.0), 30.0; fr = []
    for i in range(round((mv.TOP - .06 - mv.RISE) * fps)):
        t = mv.RISE + (i + .5) / fps; f = Frame(W, H); d = door(f, t, O, True); f.a[(f.y < O[1] + 1) | (d < -3.4) & (f.y < O[1] + mv.EDGE / mv.CELL)] = 0; fr.append(f)
    save(OUT, "enter_rim", fr, O, fps=fps)


def lip() -> None:
    W, H, O, fps = 170, 160, (80.0, 142.0), 60.0; fr = []
    for i in range(round(.12 * fps)):
        t = mv.BURST + (i + .5) / fps; f = Frame(W, H); f.put(np.ones_like(f.x, bool), VOID); door(f, t, O); edge = O[0] + PLANE + 6 * (noise(f.y * .16 + 7, np.full_like(f.x, t * 9)) - .5); f.a[f.x < edge] = 0; fr.append(f)
    save(OUT, "enter_lip", fr, O, fps=fps)


def wake() -> None:
    """What he drags after him: torn night with fire in it, broad behind him, that thins and breaks from its beginning."""
    W, H, O, fps = 260, 190, (220.0, 180.0), 30.0; fr = []; r = np.random.default_rng(3); own = [(r.uniform(-20, 20), r.uniform(.8, 2.0), r.uniform(0, .10), r.uniform(.05, .11)) for _ in range(15)]
    P = lambda t: (lambda q: (O[0] + min(q[0], 16.0), O[1] + q[1] - 58))(mv.road(t))
    for i in range(round(.50 * fps)):
        t = mv.BURST + .02 + (i + .5) / fps; f = Frame(W, H); a = min(t, mv.AWAY); b = mv.BURST + cl((t - mv.BURST - .07) / .40) ** 1.3 * (mv.AWAY - mv.BURST); s = np.full_like(f.x, -9.0); old = cl((t - mv.AWAY) / .36)
        if a - b > .006:
            ts = np.linspace(a, b, 20)
            for k in range(19): w = lambda q: 24 * (1 - q) ** .55 * (1 - old) + 1; s = np.maximum(s, capsule(f, *P(ts[k]), *P(ts[k + 1]), w(k / 19), w((k + 1) / 19)))
            s += 15 * (noise(f.x * .045 + t * 5, f.y * .19) - .62) + 4 * (noise(f.x * .17 + t * 9, f.y * .33) - .5) - 6 * old
            f.put(s > -1.6, INK[3]); f.put(s > 0, INK[1]); f.put((s > 0) & (noise(f.x * .05 + t * 6, f.y * .25 + 9) > .60), INK[2]); f.put((s > 1.5) & (noise(f.x * .04 + t * 7, f.y * .36 + 40) > .74), INK[4]); f.put((s > -1.6) & (s < .2) & (noise(f.x * .14 + t * 9, f.y * .2) > .55), INK[5])
        for y, w, lag, ln in own:      # threads of its fire, stretched along his way
            h = min(mv.AWAY, t - lag); g = max(mv.BURST + cl((t - mv.BURST - .08) / .26) * (mv.AWAY - mv.BURST), h - ln)
            if t - lag > mv.BURST and g < h - .004: x0, y0 = P(h); x1, y1 = P(g); f.put(capsule(f, x0, y0 + y * .8, x1, y1 + y, w * (1 - old), .4) > 0, INK[6 if y * w % 3 > 1.4 else 5])
        fr.append(f)
    save(OUT, "enter_wake", fr, O, fps=fps)


def crag(f: Frame, x, y, a, z, lit) -> None:
    """A stone: faceted, its under side lit by the fire."""
    p = [(x + z * k * math.cos(a + q), y + z * k * math.sin(a + q)) for q, k in ((0, 1.0), (1.2, .8), (2.3, 1.05), (3.5, .75), (4.8, .95))]; f.poly(p, (30, 24, 32)); f.poly([p[0], p[1], p[2]], INK[3] if lit else (52, 42, 54))


def weight() -> None:
    """All his weight on the stones: they break and stand up, the dark in them is pressed out along the floor."""
    W, H, O, fps = 230, 90, (115.0, 72.0), 30.0; fr = []; r = np.random.default_rng(8); st = [(s * r.uniform(8, 46), s * r.uniform(40, 190), r.uniform(-230, -70), r.uniform(1.6, 5.0), r.uniform(-14, 14), r.uniform(0, 6)) for s in (-1, 1) for _ in range(15)]
    for i in range(round(.75 * fps)):
        t = (i + .5) / fps; f = Frame(W, H); u = t / .75; R = 14 + 92 * out3(u); dx = np.abs(f.x - O[0]); n = noise(f.x * .10, np.full_like(f.x, t * 2.2)); m = noise(f.x * .36 + 9, f.y * .16 + t * 6)
        h = (30 * (1 - u) ** 1.3 * np.exp(-((dx - R) / (13 + 16 * u)) ** 2) * (.25 + 1.6 * n) + 6 * (dx < R) * (1 - u)) * (.6 + .8 * m); s = np.where(dx < R + 22, np.minimum(h - (O[1] + 2 - f.y), 7), -9); s = np.where(f.y > O[1] + 4 + 2 * m, -9, s)
        for a, l in ((-8, 58), (-24, 40), (-172, 60), (-158, 38), (-55, 20), (-126, 22)):      # the floor is split from under his feet
            q = math.radians(a); L = l * out3(t / .10); x, y = O[0], O[1] + 1; k = 1 - u
            for j in range(6): x1, y1 = x + L / 6 * math.cos(q), y - L / 6 * math.sin(q) * -.22 + 1.6 * (-1) ** j; f.line(x, y, x1, y1, 2.6 * k, 2.2 * k, INK[4 if u < .3 else 3]); f.line(x, y, x1, y1, 1.2 * k, 1.0 * k, INK[6 if u < .15 else 5 if u < .35 else 2]); x, y = x1, y1
        f.put(s > 0, INK[0]); f.put((s > 0) & (m > .55), INK[1]); f.put((s > 0) & (s < 1.5) & (m > .34), INK[3 if u > .4 else 4]); f.put((s > 0) & (s < 1.0) & (m > .60) & (u < .4), INK[5])
        for x, vx, vy, z, sp, a in st:
            y = O[1] - 1 + vy * t + 420 * t * t
            if y < O[1] + 3 and u < .95: crag(f, O[0] + x + vx * t, y, a + sp * t, z * (1 - .5 * u), t < .16)
        fr.append(f)
    save(OUT, "enter_weight", fr, O, fps=fps)


def core(t: float) -> tuple: return F.at(F.pose(sv.at(mv.KEYS, t)), "core", (0, 0), UP, 0.0, 0.0)


def press() -> None:
    W, H, O, fps = WIDE, 206, (222.0, 176.0), 20.0; r = np.random.default_rng(19); fr = []; T0, T1 = mv.GATHER, mv.SCREAM; li = [(r.uniform(0, TAU), r.uniform(70, 170), T0 + (T1 - T0 - .12) * r.random() ** .8, r.uniform(.16, .30), r.uniform(.7, 1.9), r.uniform(-.9, .9)) for _ in range(80)]
    peb = [(r.uniform(-90, 70), r.uniform(1.2, 3.4), r.uniform(6, 34), r.uniform(0, 6), r.uniform(0, .3)) for _ in range(26)]
    for i in range(round((T1 - T0 + .30) * fps)):
        t = T0 + (i + .5) / fps; f = field(W, H); cx, cy = (O[j] + core(t)[j] for j in (0, 1)); X, Y = (f.x - cx) * .74, (f.y - cy) * 1.05; d, th = np.hypot(X, Y), np.arctan2(Y, X); u = cl((t - T0) / (T1 - T0)); e = max(0.0, t - T1)
        R = 205 - 142 * u ** 1.1 + 900 * e; q = d - R + 44 * (rays(th, t * .5, 5.5, 0) - .45) + 18 * (rays(th, -t, 13, 9) - .5) + 9 * (noise(f.x * .13, f.y * .13 + t * 3) - .5)
        f.put(q > -1.4, INK[1]); f.put((q > -1.4) & (rays(th, t * 2, 9, 40) > .52), INK[3]); f.put(q > 0, VOID); f.put((q > 0) & (q < 22) & (noise(f.x * .05 + 3, f.y * .09 - t) > .60), TOTAL[0])
        if e <= 0:
            for q0, D0, t0, life, w, tw in li:      # all the light there is runs into his chest
                v = (t - t0) / life
                if 0 < v < 1: g = lambda s: (lambda k: (cx + D0 * (1 - k ** 1.8) * math.cos(q0 + tw * k), cy + D0 * (1 - k ** 1.8) * math.sin(q0 + tw * k) * .8))(cl(s)); [f.put(capsule(f, *g(v), *g(v - b), w, .3) > 0, INK[c]) for b, c in ((.30, 3), (.18, 4), (.07, 6))]
            for x, z, h, a, dl in peb: y = O[1] + 1 - h * cl((u - dl) / .7) ** 1.5 + 1.2 * math.sin(t * 60 + a); crag(f, O[0] + x, y, a + t * 2, z, True) if u > dl else None
        fr.append(f)
    save(OUT, "enter_press", fr, (O[0] + LEFT, O[1]), fps=fps)


def scream(front: bool) -> None:
    """The dark thrown out of him: torn waves on every side, each with a burning edge, tongues of black fire along them, stones driven off the floor. Four pushes, the first the greatest."""
    W, H, O, fps = WIDE, 206, (222.0, 176.0), 20.0; fr = []; r = np.random.default_rng(23); D = mv.SPENT - mv.SCREAM + .16; T = ((0.0, 1.0, 11), (.17, .72, 23), (.36, .78, 37), (.56, .60, 51)); st = [(r.uniform(0, TAU), r.uniform(170, 420), r.uniform(1.6, 5.2), r.uniform(-12, 12), r.uniform(0, .5)) for _ in range(44)]
    for i in range(round(D * fps)):
        t = (i + .5) / fps; f = field(W, H); cx, cy = O[0] - 6, O[1] - 78; X, Y = f.x - cx, (f.y - cy) * 1.12; d, th = np.hypot(X, Y), np.arctan2(Y, X); out = cl((D - t) / .24)
        for t0, big, sd in T:
            e = t - t0
            if not 0 < e < .46: continue
            u = e / .46; R = 20 + 215 * u ** .72; spike = rays(th, e * 1.2, 9, sd) + .5 * rays(th, -e * 2, 21, sd + 5) - .75; w = (40 * big * (1 - u) ** .7 + 2) * (.55 + 1.5 * np.clip(spike + .35, 0, 1.2)); lead = R + 54 * np.clip(spike, -.2, .8) * (.4 + .6 * u)
            hold = .55 * noise(f.x * .045 + sd, f.y * .045 + t * 2) + .45 * rays(th, e, 6, sd + 11) + .10 > .34 + u * .55; s = np.where(hold, np.minimum(lead - d, d - lead + w), -9) + 2.4 * (noise(f.x * .3, f.y * .3 + t * 9) - .5); s = s * out - 3 * (1 - out)
            if front: s = np.where((d < 46) | (noise(f.x * .035 + sd, f.y * .035) < .56), -9, s)      # only pieces of a wave pass before him
            f.put(s > 0, INK[0]); f.put((s > 0) & (noise(f.x * .08 + sd, f.y * .08 - t * 3) > .56), INK[1]); near = (s > 0) & (lead - d < 3.2); f.put(near, INK[2]); f.put((s > 0) & (lead - d < 2.0) & (spike > -.30), INK[3 if u > .55 else 4]); f.put((s > 0) & (lead - d < 1.3) & (spike > -.02) & (u < .6), INK[5 if u > .2 else 6])
        if not front:      # the eclipse behind his skull flares with it: long torn tongues
            h = F.at(F.pose(sv.at(mv.KEYS, mv.SCREAM + min(t, .8))), "corona", (CX * 4 - 54, CY * 4 - 66), UP, *O); X, Y = f.x - h[0], f.y - h[1]; d, th = np.hypot(X, Y), np.arctan2(Y, X); g = (math.exp(-t / .16) * 1.1 + .75 + .25 * math.sin(t * 40)) * cl((D - .12 - t) / .3)
            k = np.clip(d / 34, 0, 1.5); a2 = th + (.10 * np.sin(d * .085 - t * 19) + .24 * (noise(f.x * .045, f.y * .045 - t * 4) - .5)) * k      # it burns, it does not shine: tongues broad at the root that lean and tear
            tall = np.clip(rays(a2, t * 3, 9.0, 80) * .5 + rays(a2, -t * 5, 21, 90) * .5 - .28, 0, 1); L = 10 + g * (1 + .4 * np.clip(-np.sin(th), -.6, 1)) * (8 + 88 * tall); m = (L - d) * .5 + 8 * (noise(f.x * .14, f.y * .11 + t * 11) - .52) * k; [f.put((m > lim) & (g > .03), INK[c]) for lim, c in ((0, 2), (1.2, 3), (3.4, 4), (8.0, 5), (13.0, 6))]
        else:
            for q, v, z, sp, dl in st:
                e = t - dl; x, y = O[0] + 10 * math.cos(q) + v * e * math.cos(q), O[1] - 6 + 4 * math.sin(q) - abs(v) * .42 * e + 330 * e * e
                if 0 < e < .5 and y < O[1] + 14: crag(f, x, y, q + sp * e, z * (1 - e), e < .14)
        fr.append(f)
    save(OUT, "enter_scream_" + ("front" if front else "back"), fr, (O[0] + LEFT, O[1]), fps=fps)


def scream_back() -> None: scream(False)
def scream_front() -> None: scream(True)


if __name__ == "__main__":
    for n in sys.argv[3:] or ("night", "gate", "lip", "wake", "pit", "rim", "weight", "press", "scream_back", "scream_front"): globals()[n]()
