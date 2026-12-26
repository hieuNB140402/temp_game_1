"""Rake the Coals. Usage: python -I rake.py <vfx dir> <rig dir> [names]. Every sheet hangs on the hero's place; his claw is read off the rig, so the trails are the claw's own way.
dig: the claw goes in   furrow: what it opens in the floor (behind)   spray: what it throws up on the way   rip_back / rip_front: torn up into the hero   coals: they go up with the first blow and
come down on the second   smite_back / smite_front: the claw comes down   gash: on the hero"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rig" / "tools"))
from kit import ASH, COAL, FINE, FIRE, GOLD, INK, LIGHT, RED, SLAG, WINE, Fire, Frame, heat, save, sparks  # noqa: E402
from leap import Cracks, dust, fade, out, rag, slab  # noqa: E402
from pyre_rake import AIR, HIT_1, HIT_2  # noqa: E402

K = 0.775 / 4.96; REACH, SPAN = 146.0 / 4.96, 561.6 / 4.96                 # where he stands from the hero: at the blow, and at home
W, H, PX, PY = 220, 132, 74, 118


def rig_point(rig: Path, name: str):
    a = sys.argv; sys.argv = ["pose", str(rig)]; sp = importlib.util.spec_from_file_location("pose", HERE / "pose.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = a; part, (ox, oy) = m.R["fx_points"][name]
    def at(clip: str, t: float) -> tuple:
        """cells from the hero's place"""
        tr = {k["part"]: k["keys"] for k in m.R["anims"][clip]["tracks"]}
        def world(n):
            p = m.P[n]; v = m.val(tr[n], t) if n in tr else [0, 0, 0]; par = p["parent"]; o = m.P[par]["pivot"] if par else (0, 0); lx, ly = p["pivot"][0] - o[0] + v[0], p["pivot"][1] - o[1] + v[1]
            if not par: return lx, ly, v[2]
            x, y, r = world(par); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return x + lx * c - ly * s, y + lx * s + ly * c, r + v[2]
        x, y, r = world(part); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); b = REACH if clip.endswith("2") else SPAN + (REACH - SPAN) * max(0.0, min(1.0, (t - AIR[0]) / (AIR[1] - AIR[0])))
        return (x + ox * c - oy * s - 500) * K + b, (y + ox * s + oy * c - 860) * K
    return at


def trail(f: Frame, at, clip: str, now: float, t0: float, t1: float, keep: float, wide: float) -> None:
    """Three claws through the air, each a cut of its own: they start one after the other, swell and run out to a point; coal black, torn, only the outer edge on fire.
    now: clip time; it was cut between t0 and t1."""
    n = 90; P = [(t0 + (t1 - t0) * i / n) for i in range(n + 1)]; Q = [at(clip, q) for q in P]; D = [0.0]
    for a, b in zip(Q, Q[1:]): D.append(D[-1] + math.dist(a, b))
    head = D[max([i for i in range(n + 1) if P[i] <= now + 1e-6] or [0])]; gone = max(0.0, (now - t1) / keep)
    for lane, (off, k, late, reach) in enumerate(((7.5, 0.62, 0.20, 0.72), (0.5, 1.0, 0.0, 1.0), (-6.5, 0.72, 0.12, 0.84))):
        lead = head * (1 - 0.05 * lane); tail = max(D[-1] * late, lead - 92 * reach) + gone * 60; runs = []
        for i in range(n):
            if D[i] < tail or D[i + 1] > lead or lead - tail < 4: continue
            u = (D[i] - tail) / (lead - tail); (ax, ay), (bx, by) = Q[i], Q[i + 1]; d = math.hypot(bx - ax, by - ay)
            if d < 0.05: continue
            tear = 0.72 + 0.56 * FINE[(i * 3 + lane * 31) % 128, (lane * 17 + 5) % 128]; w = wide * k * (u ** 0.8) * min(1.0, (1 - u) * 5 + 0.12) * tear * (1 - gone * 0.8); runs.append((ax, ay, bx, by, -(by - ay) / d, (bx - ax) / d, w))
        for col, a, b, least in ((RED, 0.62, -0.62, 0.7), (FIRE, 0.62, 0.1, 1.0), (GOLD if gone < 0.4 else RED, 0.60, 0.34, 1.6), (INK, 0.34, -0.46, 1.3)):
            for ax, ay, bx, by, nx, ny, w in runs:
                if w < least: continue
                m, th = off * 1.0 + w * (a + b) / 2, max(1.0, w * (a - b)); f.line(PX + ax + nx * m, PY + ay + ny * m, PX + bx + nx * m, PY + by + ny * m, th, th, col)


def dig(o: Path) -> None:
    r = np.random.default_rng(71); w, h, px, py, n = 84, 54, 42, 44, 34; C = Cracks(71, 9, 8, 22, px, py); F = Fire(71); L = []; rk = [(math.radians(r.uniform(-150, -30)), r.uniform(50, 130), r.uniform(1.0, 2.4), r.uniform(-12, 12)) for _ in range(12)]; sp = [(0, r.uniform(0.2, 0.45), px, py - 2, r.uniform(-90, 90), r.uniform(-150, -30)) for _ in range(16)]
    for i in range(18): s = r.choice([-1, 1]); a = r.uniform(0, 0.5); v = r.uniform(40, 120); F.add(r.uniform(0, 0.04), r.uniform(0.2, 0.4), px + s * 5, py - 1, s * math.cos(a) * v, -math.sin(a) * v, 2.6, r.uniform(3.5, 6), 10, 5)
    for k in range(n):
        t = k / 60; f = Frame(w, h); g = 1 - t / 0.55; C.draw(f, t / 0.05, 2.8, INK); C.draw(f, t / 0.05, 1.3, heat(max(0.1, g))); dust(f, F, t)
        for a, v, s, z in rk: e = (1 - math.exp(-2 * t)) / 2; y = py + math.sin(a) * v * e + 180 * t * t; y < py + 4 and f.rock(px + math.cos(a) * v * e, y, z * t, s, 1 - t * 2)
        sparks(f, t, sp, 160); fade(f, max(0, (t - 0.36) / 0.2)); L.append(f)
    save(o, "dig", L, (px, py))


def furrow(o: Path, at) -> None:
    """Sheet from clip AIR[0]: three grooves run after the claw, white where it has just been, red, then dead stone; lumps of the broken edge stand along them."""
    r = np.random.default_rng(72); n = 84; L = []; T0 = AIR[0]; x0 = at("atk_rake_1", T0)[0]; w = [r.uniform(-1, 1, 70) for _ in range(3)]; st = [(r.uniform(-18, x0), r.choice([-1, 1]), r.uniform(2.5, 5.5), r.uniform(2, 6), r.uniform(-0.5, 0.1)) for _ in range(34)]
    when = lambda x: max(0.0, min(0.36, (x0 - x) / (x0 - at("atk_rake_1", AIR[1])[0]) * (AIR[1] - AIR[0]))); end = at("atk_rake_1", HIT_1 - 0.09)[0]; F = Fire(72)
    for i in range(70): x = r.uniform(end, x0); F.add(when(x) + r.uniform(0.01, 0.25), r.uniform(0.16, 0.36), PX + x, PY + r.uniform(-2, 3), r.uniform(0, 26), -r.uniform(14, 60), 2.6, 1.2, 50, 3)
    for k in range(n):
        t = k / 60; f = Frame(W, H); lead = at("atk_rake_1", min(HIT_1 - 0.09, T0 + t))[0]
        for wd, dark in ((4.4, True), (2.4, False)):
            for g in range(3):
                x = x0
                while x > lead:
                    y = PY + (g - 1) * 4.2 + w[g][int(abs(x)) // 4 % 70] * 1.3; age = t - when(x); q = 1 - age / 0.95; taper = min(1.0, max(0.0, x0 - x - (9, 0, 5)[g]) / 16) * (0.75 + 0.5 * abs(w[g][int(abs(x)) // 3 % 70])) * min(1.0, max(0.0, x - lead - (4, 0, 7)[g]) / 6 + 0.1); f.line(PX + x, y, PX + max(lead, x - 2.2), PY + (g - 1) * 4.2 + w[g][int(abs(x - 2.2)) // 4 % 70] * 1.3, *([wd * taper] * 2), INK if dark else heat(q) if q > 0.04 else COAL); x -= 2.0
        F.paint(f, t, tear=0.7, smoke=False)
        for x, s, sw, sh, le in st:
            if lead < x < x0 and x > end - 2: slab(f, PX + x, PY + s * 6.5 + (0 if s < 0 else 1), sw, sh * out(t - when(x) - 0.01), le, 1 - (t - when(x)) * 1.6)
        fade(f, max(0, (t - 1.0) / 0.4)); L.append(f)
    save(o, "furrow", L, (PX, PY))


def spray(o: Path, at) -> None:
    """While he flies: coals and fire torn out behind the claw, up and back."""
    r = np.random.default_rng(73); n = 48; F = Fire(73); L = []; rk = []; sp = []; T0 = AIR[0]
    for i in range(150):
        b = r.uniform(0, HIT_1 - 0.10 - T0); x, y = at("atk_rake_1", T0 + b); a = math.radians(r.uniform(-62, -8)); v = r.uniform(70, 220); F.add(b, r.uniform(0.12, 0.28), PX + x, PY - 1, math.cos(a) * v, math.sin(a) * v, 4.2, 1.6, 40, 4)
        if i % 5 == 0: rk.append((b, PX + x, a, r.uniform(90, 230), r.uniform(1.0, 2.8), r.uniform(-15, 15)))
        if i % 3 == 0: sp.append((b, r.uniform(0.2, 0.45), PX + x, PY - 2, math.cos(a) * v * 1.2, math.sin(a) * v * 1.4))
    for k in range(n):
        t = k / 60; f = Frame(W, H); F.paint(f, t, tear=0.85, smoke=False)
        for b, x, a, v, s, z in rk: q = t - b; y = PY + math.sin(a) * v * q + 270 * q * q; 0 <= q < 0.6 and y < PY + 3 and f.rock(x + math.cos(a) * v * q * 0.8, y, z * q, s, 1 - q * 1.6)
        sparks(f, t, sp, 190); fade(f, max(0, (t - 0.62) / 0.18)); L.append(f)
    save(o, "spray", L, (PX, PY))


def rip(o: Path, at, names) -> None:
    """Sheets from clip HIT_1 - 0.10; the blow at 0.10."""
    r = np.random.default_rng(74); T0 = HIT_1 - 0.10; x0, _ = at("atk_rake_1", T0); n = 48; C = Cracks(74, 11, 14, 34, PX + x0 - 6, PY); F = Fire(74); G = Fire(75); L = []; M = []
    for i in range(90): b = 0.02 + r.uniform(0, 1) ** 1.6 * 0.16; a = math.radians(-112 + r.normal(0, 17)); v = r.uniform(130, 420); (F if i % 2 else G).add(b, r.uniform(0.16, 0.36), PX + x0 - 4 - r.uniform(0, 14), PY - 2, math.cos(a) * v, math.sin(a) * v, 5.4, 2.2, 40, 4)
    st = [(x0 - 6 + s * d, s, r.uniform(5, 9), r.uniform(8, 17), s * r.uniform(0.3, 0.7)) for s, d in ((-1, 14), (-1, 24), (1, 9), (1, 20), (-1, 33))]; sp = [(0.04, r.uniform(0.25, 0.5), PX + x0 - 6, PY - 4, r.uniform(-190, 70), r.uniform(-420, -120)) for _ in range(34)]
    for k in range(n):
        t = k / 60; f = Frame(W, H); g = 1 - t / 0.7; C.draw(f, t / 0.07, 3.6, INK); g > 0.05 and C.draw(f, t / 0.07, 1.8, heat(g)); G.paint(f, t, tear=0.8, climb=110, smoke=False); [slab(f, PX + x, PY - 1, w, h * out(t - 0.05), l, g) for x, s, w, h, l in st]; fade(f, max(0, (t - 0.55) / 0.25)); L.append(f)
        f = Frame(W, H); F.paint(f, t, tear=0.85, climb=110, smoke=False); trail(f, at, "atk_rake_1", T0 + t, T0 + 0.005, HIT_1 + 0.03, 0.13, 8.0); sparks(f, t, sp, 160); fade(f, max(0, (t - 0.55) / 0.25)); M.append(f)
    if "rip_back" in names: save(o, "rip_back", L, (PX, PY))
    if "rip_front" in names: save(o, "rip_front", M, (PX, PY))


FALL = 0.72                                                                # the second blow comes so long after the first (wire.py)


def embers(o: Path, at) -> None:
    """From the first blow on: torn up, they hang in the air over the hero, and come down round him as the claw does; each jumps once and glows out."""
    r = np.random.default_rng(76); n = 88; L = []; x0, _ = at("atk_rake_1", HIT_1 - 0.08); C = []
    for i in range(30): T = FALL + r.uniform(-0.10, 0.12); top = r.uniform(34, 88); C.append((PX + x0 - 5 + r.uniform(-8, 5), PX + r.uniform(-52, 50), PY + r.uniform(-5, 8), T, top, r.uniform(1.4, 4.0), r.uniform(-11, 11), r.uniform(-14, 14)))
    for k in range(n):
        t = k / 60; f = Frame(W, H)
        for x, gx, gy, T, top, s, z, j in sorted(C, key=lambda c: c[2]):
            q = t / T
            if q < 1:
                y = lambda u: gy - 6 * (1 - u) - top * 4 * u * (1 - u); X = x + (gx - x) * q
                for b in range(3, 0, -1): u = max(0.0, q - b * 0.028); f.disc(x + (gx - x) * u, y(u), max(0.8, s * (1 - b * 0.24)), (GOLD, FIRE, RED)[b - 1])
                f.rock(X, y(q), z * t, s, 1.0)
            else:
                u = (t - T) / 0.26; X = gx + j * min(1.0, u); f.rock(X, gy - 9 * max(0.0, 4 * u * (1 - u)) if u < 1 else gy, z * (T + 0.26 * min(1, u)), s * (0.9 if u < 1 else 0.8), 1 - (t - T) * 1.5)
                if u < 0.7: [f.dot(gx + c * u * 9, gy - abs(c) * 7 * u * (1.4 - u), heat(0.9 - u)) for c in (-1.2, -0.5, 0.6, 1.1)]
        fade(f, max(0, (t - 1.12) / 0.32)); L.append(f)
    save(o, "embers", L, (PX, PY))


def smite(o: Path, at, names) -> None:
    """Sheets from clip HIT_2 - 0.10; the blow at 0.10."""
    r = np.random.default_rng(78); T0 = HIT_2 - 0.10; x1, _ = at("atk_rake_2", HIT_2); n = 62; C = Cracks(78, 13, 24, 56, PX + x1, PY + 1); D = Fire(78); E = Fire(79); L = []; M = []; cx = PX + x1
    for i in range(54): s = r.choice([-1, 1]); a = r.uniform(0.0, 0.5); v = r.uniform(70, 260); D.add(0.10 + r.uniform(0, 0.05), r.uniform(0.3, 0.7), cx + s * r.uniform(5, 22), PY + r.uniform(-4, 4), s * math.cos(a) * v, -math.sin(a) * v, 3.8, r.uniform(6, 11), 14, 5)
    for i in range(44): a = math.radians(r.uniform(-170, -10)); v = r.uniform(110, 330); E.add(0.10 + r.uniform(0, 0.04), r.uniform(0.14, 0.32), cx + math.cos(a) * 8, PY - 2, math.cos(a) * v, math.sin(a) * v, 5.6, 2.2, 0, 7)
    st = [(cx + math.cos(a) * R, PY + math.sin(a) * R * 0.3, r.uniform(6, 11), r.uniform(8, 19), math.cos(a) * 0.55, math.sin(a)) for a, R in ((2 * math.pi * (i + r.uniform(-0.3, 0.3)) / 11, r.uniform(20, 34)) for i in range(11))]; sp = [(0.10, r.uniform(0.25, 0.55), cx, PY - 3, math.cos(a) * v, math.sin(a) * v) for a, v in ((math.radians(r.uniform(-172, -8)), r.uniform(110, 380)) for _ in range(40))]
    for k in range(n):
        t = k / 60; u = t - 0.10; f = Frame(W, H); g = Frame(W, H)
        if u >= 0:
            q = min(1.0, u / 0.06); h = max(0.0, 1 - u / 0.8); C.draw(f, q, 3.8, INK); h > 0.05 and C.draw(f, q, 1.9, heat(0.3 + 0.7 * h)); rag(f, cx, PY + 1, 24 * q + 2, 7 * q + 1, INK, 5, 0.3); h > 0.3 and rag(f, cx, PY + 2, 16 * q, 4 * q, heat(h * 0.7), k // 5, 0.5); dust(f, D, t)
            for x, y, w, hh, l, s in sorted(st, key=lambda c: c[1]): slab(f if s < 0.1 else g, x, y, w, hh * (1 if s < 0.1 else 0.6) * out(u) * (1 - max(0, u - 0.6) * 1.2), l, h)
            E.paint(g, t, tear=0.8, smoke=False)
        trail(g, at, "atk_rake_2", T0 + t, T0, HIT_2, 0.12, 8.6); u >= 0 and sparks(g, t, sp, 190); [fade(q, max(0, (u - 0.62) / 0.28)) for q in (f, g)]; L.append(f); M.append(g)
    if "smite_back" in names: save(o, "smite_back", L, (PX, PY))
    if "smite_front" in names: save(o, "smite_front", M, (PX, PY))


def gash(o: Path) -> None:
    """Three burning cuts across him, open for a beat, then only smoke and sparks."""
    r = np.random.default_rng(80); w, h, px, py, n = 70, 74, 35, 40, 30; L = []; F = Fire(80); sp = [(r.uniform(0, 0.08), r.uniform(0.2, 0.42), px + r.uniform(-14, 14), py + r.uniform(-14, 14), r.uniform(-110, 40), r.uniform(-130, 20)) for _ in range(26)]
    for i in range(26): u = r.uniform(-1, 1); F.add(r.uniform(0.02, 0.14), r.uniform(0.12, 0.26), px + u * 13, py - u * 15, r.uniform(-60, 0), -r.uniform(20, 70), 3.2, 1.2, 40, 4)
    for k in range(n):
        t = k / 60; f = Frame(w, h); F.paint(f, t, tear=0.95, smoke=False); q = min(1.0, t / 0.05); a = max(0.0, 1 - t / 0.30)
        for lane, l in ((-9, 0.75), (0, 1.0), (9, 0.8)):
            X = lambda u: (px + lane * 0.8 + (u * 17 + 3 * math.cos(u * 1.6)) * l, py + lane * 0.7 - u * 20 * l); m = 9
            for col, g in ((RED, 2.4), (FIRE, 1.2), (LIGHT if t < 0.09 else INK, 0.0)):
                for i in range(m): u0, u1 = -1 + 2 * i / m * q, -1 + 2 * (i + 1) / m * q; z = math.sin(math.pi * (i + 0.5) / m); b = (3.4 * z + g) * a; b > 0.8 and f.line(*X(u0), *X(u1), b, b, col)
        sparks(f, t, sp, 60); L.append(f)
    save(o, "gash", L, (px, py))


ALL = ("dig", "furrow", "spray", "rip_back", "rip_front", "embers", "smite_back", "smite_front", "gash")
if __name__ == "__main__":
    O, at, names = Path(sys.argv[1]), rig_point(Path(sys.argv[2]), "claw_l"), sys.argv[3:] or ALL
    if any(q.startswith("rip") for q in names): rip(O, at, names)
    if any(q.startswith("smite") for q in names): smite(O, at, names)
    for q in names: q in ("dig", "gash") and globals()[q](O); q in ("furrow", "spray", "embers") and globals()[q](O, at)
    print("claw goes in at", [round(v * 4.96) for v in at("atk_rake_1", 0.27)], "of the hero; up at", [round(v * 4.96) for v in at("atk_rake_1", HIT_1)], "down at", [round(v * 4.96) for v in at("atk_rake_2", HIT_2)])
