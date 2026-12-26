"""Open Mouth. Usage: python -I breath.py <vfx dir> <rig dir> [names]. Every sheet hangs on his own place ("base"): the fire is sent out of the mouth where the rig has it in that frame.
draw_in: the embers he breathes in   stream_1..3: the fire (behind the hero), root_1..3: the same fire where it leaves the mouth (over his face)   part_1..3: what breaks on the hero (in front)   choke: what gets out between his claws   stomp: his steps"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
from kit import FIRE, GOLD, LIGHT, RED, WINE, Fire, Frame, save, sparks  # noqa: E402
from leap import Cracks, dust, fade  # noqa: E402
from kit import INK, heat  # noqa: E402
from pyre_breath import HIT_1, HIT_2, HIT_3  # noqa: E402

K = 0.775 / 4.96; HERO = -561.6 / 4.96                                     # rig px -> cells of the arena; where the hero stands
W, H, PX, PY = 300, 136, 272, 120


def mouths(rig: Path):
    a = sys.argv; sys.argv = ["pose", str(rig)]; sp = importlib.util.spec_from_file_location("pose", HERE / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = a; part, (ox, oy) = m.R["fx_points"]["mouth"]
    def at(clip: str, t: float) -> tuple:
        tr = {k["part"]: k["keys"] for k in m.R["anims"][clip]["tracks"]}
        def world(n):
            p = m.P[n]; v = m.val(tr[n], t) if n in tr else [0, 0, 0]; par = p["parent"]; o = m.P[par]["pivot"] if par else (0, 0); lx, ly = p["pivot"][0] - o[0] + v[0], p["pivot"][1] - o[1] + v[1]
            if not par: return lx, ly, v[2]
            x, y, r = world(par); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return x + lx * c - ly * s, y + lx * s + ly * c, r + v[2]
        x, y, r = world(part); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return (x + ox * c - oy * s - 500) * K + PX, (y + ox * s + oy * c - 860) * K + PY
    return at


def jet(F: Fire, r, at, clip, t0, t1, off, aim, speed, r0, r1, dense=260, spread=0.05, life=(0.20, 0.30)) -> None:
    """Fire out of the mouth from clip time t0 to t1; aim(t) is the cell it is sent to; off: clip time of the sheet's first frame."""
    n = int((t1 - t0) * dense)
    mouth = at; at = lambda c, t: (mouth(c, t)[0] - 1.0, mouth(c, t)[1] + 2.6)   # the open jaw hangs lower than the point between the closed teeth
    for i in range(n):
        t = t0 + (t1 - t0) * (i + r.uniform(0, 1)) / n; x, y = at(clip, t); gx, gy = aim(t); a = math.atan2(gy - y, gx - x) + r.normal(0, spread); v = speed * r.uniform(0.86, 1.1); fade_ = 1.0 if t < t1 - 0.12 else 0.55 + 0.45 * (t1 - t) / 0.12
        F.add(t - off, r.uniform(*life), x, y, math.cos(a) * v, math.sin(a) * v, r0 * fade_, r1 * r.uniform(0.75, 1.1) * fade_, 0, 1.2)


def lerp(t, a, b, x, y): q = max(0.0, min(1.0, (t - a) / (b - a))); return x + (y - x) * q


def soul(f: Frame, x, y, s, t, ph, q) -> None:
    """One of the dead, torn out with the breath: he flies head first at the hero, both arms stretched for him, the mouth open."""
    c, d = (INK, WINE) if q > 0.25 else (WINE, RED); w = math.sin(t * 16 + ph)
    f.line(x + 9 * s, y + 0.6 * w, x + 21 * s, y + (2.6 * w + 1) * s, 5.4 * s, 0.8, d); f.line(x + 1.5 * s, y, x + 11 * s, y + 0.8 * w, 6.4 * s, 4.6 * s, c); f.disc(x - 3.4 * s, y - 1.2 * s, 3.1 * s, c, 0.9)
    f.dot(x - 5.2 * s, y - 2.4 * s, LIGHT, 1, 1); f.dot(x - 6.0 * s, y - 0.6 * s, GOLD, max(2, round(1.6 * s)), max(2, round(1.5 * s)))
    for k, e in ((-1, 0.0), (1, 1.6)):
        z = math.sin(t * 13 + ph + e); ex, ey = x - 4.5 * s, y + (k * 6.4 + z * 0.6) * s; hx, hy = x - 13 * s, y + (k * 4.0 + z) * s; f.line(x + 3 * s, y + k * 2.4 * s, ex, ey, 2.6 * s, 2.0 * s, c); f.line(ex, ey, hx, hy, 2.0 * s, 1.6 * s, c)
        for g in (-1.6, 0.0, 1.6): f.line(hx, hy, hx - 3.4 * s, hy + g * s, 1.2, 1.0, c)


def frames(o, name, F, n, extra=None, **kw) -> None:
    L = []
    for k in range(n):
        t = k / 60; f = Frame(W, H)
        if extra: extra(f, t, 0)
        F.paint(f, t, **kw)
        if extra: extra(f, t, 1)
        L.append(f)
    if not name.startswith("stream"): save(o, name, L, (PX, PY)); return
    cut = int(PX + HERO) + 24
    for q, a, b in ((name, cut, W), (name.replace("stream", "root"), 0, cut)):
        M = []
        for f in L: g = Frame(W, H); g.a[:] = f.a; g.a[:, a:b] = 0; M.append(g)
        save(o, q, M, (PX, PY))


HX = PX + HERO


def stream(o: Path, at, k: int) -> None:
    r = np.random.default_rng({1: 77, 2: 42, 3: 43}[k]); F = Fire(40 + k); F.floor = PY + 2; sp = []
    if k == 1:                                                             # sheet from clip 1.06; the blow at 0.24
        off = 1.06; aim = lambda t: (lerp(t, 1.08, 1.24, PX - 56, HX - 6), PY - lerp(t, 1.24, 1.55, 1, 9)); jet(F, r, at, "atk_breath_1", 1.08, 1.55, off, aim, 760, 2.6, 10.0)
        for i in range(70): x = PX - 46 - r.uniform(0, 1) * (PX - 46 - 14); b = 0.10 + (PX - 46 - x) / 640 + r.uniform(0, 0.42); F.add(b, r.uniform(0.2, 0.42), x, PY, r.uniform(-60, 0), -r.uniform(10, 60), 4.5, 1.5, 60, 3)
        n = 62
    elif k == 2:                                                           # sheet from clip 0.0; the blow at 0.50
        off = 0.0; aim = lambda t: (HX - 4, PY - lerp(t, 0.12, 0.44, 9, 50)); jet(F, r, at, "atk_breath_2", 0.0, 0.76, off, aim, 780, 2.8, 11.0)
        for i in range(46): x = PX - 46 - r.uniform(0, 1) * (PX - 46 - 14); F.add(r.uniform(0, 0.4), r.uniform(0.2, 0.42), x, PY, r.uniform(-50, 0), -r.uniform(10, 50), 3.8, 1.5, 60, 3)
        n = 64
    else:                                                                  # sheet from clip 0.94; the blow at 0.08
        off = 0.94; aim = lambda t: (HX, PY - 34); jet(F, r, at, "atk_breath_3", 0.965, 1.28, off, aim, 1120, 3.6, 26, 440, 0.075, (0.20, 0.27))
        for i in range(60): x = PX - 40 - r.uniform(0, 1) * (PX - 40 - 14); b = 0.08 + r.uniform(0, 0.4); F.add(b, r.uniform(0.25, 0.5), x, PY, r.uniform(-90, 0), -r.uniform(20, 90), 5.5, 2, 80, 3)
        n = 62
    x0, y0 = at("atk_breath_%d" % k, {1: 1.18, 2: 0.3, 3: 1.05}[k]); m = {1: 30, 2: 36, 3: 60}[k]; sp = [(r.uniform(0.04, n / 60 - 0.5), r.uniform(0.2, 0.4), x0 - 6, y0, -r.uniform(200, 520), r.uniform(-90, 60)) for _ in range(m)]
    men = [] if k < 3 else [(0.05 + i * 0.075, (-9.0, 11.0, -3.0, 7.0)[i], (1.25, 1.0, 1.4, 1.1)[i], i * 1.7) for i in range(4)]
    def extra(f, t, last):
        if not last: return
        keep = f.a.copy(); lip = int(x0) - 2                                # they come out of the mouth: nothing of them this side of it
        for b, dy, s, ph in men:
            a = (t - b) / 0.34
            if 0 < a < 1: e = 1 - (1 - a) ** 1.4; soul(f, x0 + (HX - 14 - x0) * e, y0 + 2.6 + (PY - 38.6 + dy - y0) * e, s * (0.6 + 0.8 * e), t, ph, 1 - a * a)
        f.a[:, lip:] = keep[:, lip:]
        sparks(f, t, sp, 60)
    frames(o, "stream_%d" % k, F, n, extra, tear=0.62 if k < 3 else 0.7, climb=60, drift=300, smoke=k == 3, warp=5.0, gain=1.08)


def part(o: Path, k: int) -> None:
    """In front of the hero: it breaks on him and goes past, over and under. The blow is at 0.0."""
    r = np.random.default_rng(50 + k); F = Fire(50 + k); F.floor = PY + 5; n = 34; y = PY - {1: 9, 2: 44, 3: 34}[k]; big = 1.45 if k == 3 else 1.0
    for i in range(int(58 * big)): s = r.choice([-1, 1]); b = r.uniform(0, 0.20); a = math.pi + s * r.uniform(0.25, 1.15) * (1 if k > 1 else (1 if s > 0 else 0.4)); v = r.uniform(120, 300) * big; F.add(b, r.uniform(0.10, 0.22), HX + 13 + r.uniform(-2, 5), y + s * r.uniform(2, 9) * big, math.cos(a) * v, math.sin(a) * v, 4.6 * big, 2.0, 30, 4)
    sp = [(r.uniform(0, 0.18), r.uniform(0.2, 0.42), HX + 12, y, -r.uniform(-60, 260), r.uniform(-190, 90)) for _ in range(int(26 * big))]; frames(o, "part_%d" % k, F, n, lambda f, t, last: last and sparks(f, t, sp, 120), tear=0.85, smoke=False, drift=120)


def draw_in(o: Path, at) -> None:
    """0.62 s from clip 0.36: embers off the floor and out of the air fall into his mouth, faster and faster; a glow stands in the throat."""
    r = np.random.default_rng(61); L = []; n = 40; em = []
    for i in range(64): b = r.uniform(0, 0.44); a = r.uniform(-math.pi, math.pi); d = r.uniform(26, 62); em.append((b, r.uniform(0.18, 0.3), math.cos(a) * d - 12, math.sin(a) * d * 0.8 + 6, r.uniform(-0.8, 0.8)))
    for k in range(n):
        t = k / 60; f = Frame(W, H); x, y = at("atk_breath_1", 0.36 + t)
        for b, life, dx, dy, tw in em:
            q = (t - b) / life
            if not 0 <= q < 1: continue
            for j in range(4):                                             # a short tail behind it
                e = 1 - max(0.0, q - j * 0.045) ** 2.2; an = tw * (1 - e); c, s = math.cos(an), math.sin(an); X, Y = x + (dx * c - dy * s) * e, y + (dx * s + dy * c) * e
                if Y < PY + 2: f.dot(X, Y, [LIGHT if q > 0.6 else GOLD, GOLD if q > 0.6 else FIRE, FIRE, RED][j], 2 if j == 0 and q > 0.35 else 1, 2 if j == 0 and q > 0.35 else 1)
        L.append(f)
    save(o, "draw_in", L, (PX, PY))


def choke(o: Path, at) -> None:
    """0.74 s from clip 0.18 of the third: it swells behind his claws; tongues squeeze out, thicker each time, then nothing at all."""
    r = np.random.default_rng(62); F = Fire(62); L = []; n = 40; sp = []
    for c, d, m in ((0.06, 200, 0.7), (0.16, -100, 0.8), (0.25, 165, 1.0), (0.33, -60, 1.1), (0.40, 215, 1.3), (0.46, -110, 1.4)):
        for i in range(9): b = c + i * 0.009; x, y = at("atk_breath_3", 0.18 + b); a = math.radians(d + r.uniform(-16, 16)); v = r.uniform(70, 150) * m; F.add(b, r.uniform(0.09, 0.16), x + math.cos(a) * 4, y + math.sin(a) * 4, math.cos(a) * v, math.sin(a) * v, 2.6 * m, 1.2, 60, 5)
        x, y = at("atk_breath_3", 0.18 + c); sp += [(c, r.uniform(0.15, 0.3), x, y, math.cos(math.radians(d)) * 120 + r.uniform(-40, 40), math.sin(math.radians(d)) * 120 + r.uniform(-40, 40)) for _ in range(5)]
    for k in range(n): f = Frame(W, H); F.paint(f, k / 60, tear=0.7, smoke=False); sparks(f, k / 60, sp, 90); L.append(f)
    save(o, "choke", L, (PX, PY))


ALL = ("draw_in", "stream_1", "stream_2", "stream_3", "part_1", "part_2", "part_3", "choke")
if __name__ == "__main__":
    O, at, names = Path(sys.argv[1]), mouths(Path(sys.argv[2])), sys.argv[3:] or ALL
    for q in names: k = int(q[-1]) if q[-1].isdigit() else 0; stream(O, at, k) if q.startswith("stream") else part(O, k) if q.startswith("part") else globals()[q](O, at)
