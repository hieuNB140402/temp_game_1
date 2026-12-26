"""Broken Loose. Usage: python -I loose.py <vfx dir> <rig dir> [names]
kick: heels push off   hew_*: the leap ends in the stone   rip_*: the blade comes out again, upwards   cloven, ripped: on the hero, from above and from below"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
from kit import Gore  # noqa: E402
from given_loose import HIT_1, HIT_2, UP_AT  # noqa: E402
from world import FINE, FIRE, INK, LIGHT, RED, SPAN, WINE, Cracks, Fire, Frame, blade, dust, fade, heat, save, stage  # noqa: E402

REACH = 235.0 / 4.96; W, H, PX, PY = 230, 176, 104, 154


def body(clip, t): return REACH if clip.endswith("2") else SPAN + (REACH - SPAN) * max(0.0, min(1.0, (t - UP_AT) / (HIT_1 - UP_AT)))


def stroke(f: Frame, P: list, w: float, tones: list, sharp: float = 0.8) -> None:
    """A tapered tear along P (tail first): tones [(share of the width, colour)], widest first."""
    n = len(P) - 1
    for m, col in tones:
        for i in range(n): a, b = (i / n) ** sharp, ((i + 1) / n) ** sharp; w * m * b > 0.35 and f.line(*P[i], *P[i + 1], max(0.9, w * m * a), max(0.9, w * m * b), col)


def kick(o: Path) -> None:
    r = np.random.default_rng(61); w, h, px, py, n = 96, 44, 48, 36, 32; F = Fire(61); F.floor = py + 2; L = []; rk = [(r.uniform(-20, 105), r.uniform(40, 125), r.uniform(1.0, 2.4), r.uniform(-12, 12)) for _ in range(10)]
    for _ in range(28): v = r.uniform(30, 160); s = 1 if r.random() < 0.8 else -0.6; F.add(r.uniform(0, 0.03), r.uniform(0.2, 0.44), px + r.uniform(-6, 8), py, s * v, -r.uniform(4, 38), 2.4, r.uniform(3.2, 5.2), 0, 5)
    for k in range(n):
        t = k / 60; f = Frame(w, h); dust(f, F, t)
        for vx, vy, s, z in rk: y = py - vy * t + 260 * t * t; y < py + 2 and f.rock(px + vx * t, y, z * t, s, 0)
        fade(f, max(0, (t - 0.32) / 0.2)); L.append(f)
    save(o, "kick", L, (px, py))


def hew(o: Path, at, names) -> None:
    """From HIT - 0.10. The edge falls through him and stands in the stone: a gash as long as the blade, red at the bottom, cracks out of it, chips and dust to both sides."""
    T0 = HIT_1 - 0.10; r = np.random.default_rng(62); tx, _ = at("atk_loose_1", HIT_1); mx, _ = at("atk_loose_1", HIT_1, "mid"); cx = PX + 0.62 * tx + 0.38 * mx; C = Cracks(62, 9, 13, 40, cx, PY + 2); D = Fire(62); D.floor = PY + 6; L, M = [], []; g = Gore(PY + 3, 430.0)
    for _ in range(44): s = r.choice([-1, 1]); v = r.uniform(50, 210); D.add(0.10 + r.uniform(0, 0.04), r.uniform(0.25, 0.52), cx + s * r.uniform(4, 16), PY + r.uniform(-2, 5), s * v, -r.uniform(4, 50), 3.0, r.uniform(4.0, 7.0), 6, 5)
    rk = [(cx + r.uniform(-22, 22), r.uniform(-120, 120), r.uniform(70, 230), r.uniform(1.2, 3.2), r.uniform(-14, 14)) for _ in range(17)]
    for _ in range(12): a = math.radians(r.uniform(200, 330)); v = r.uniform(70, 190); g.add(0.10 + r.uniform(0, 0.02), r.uniform(0.4, 0.7), PX + r.uniform(-6, 6), PY - r.uniform(8, 40), v * math.cos(a), v * math.sin(a), r.uniform(0.9, 2.5))
    for k in range(58):
        t = k / 60; u = t - 0.10; f, q = Frame(W, H), Frame(W, H)
        if u >= 0:
            z = min(1.0, u / 0.05); h = max(0.0, 1 - u / 0.62); C.draw(f, z, 3.4, INK); h > 0.1 and C.draw(f, z, 1.4, heat(h * 0.62), 0.0); a, b = PX + tx - 3, PX + mx + 5
            stroke(f, [(a + (b - a) * c, PY + 3 - 2 * c) for c in np.linspace(0, 1, 12)], 6.0, [(1.0, INK)], 0.25); h > 0.12 and stroke(f, [(a + 3 + (b - a - 4) * c, PY + 3 - 2 * c) for c in np.linspace(0, 1, 12)], 2.4, [(1.0, heat(h * 0.8))], 0.25); dust(f, D, t)
            for x, vx, vy, s, w in rk: y = PY - vy * u + 250 * u * u; y < PY + 5 and (q if vx < 0 else f).rock(x + vx * u, y, w * u, s, h * 0.35)
        blade(q, at, "atk_loose_1", T0 + t, HIT_1 - 0.062, HIT_1, PX, PY, 0.13, 0.80, 0.10, 0.62, 62); g.draw(q, t, 0.6); [fade(c, max(0, (u - 0.56) / 0.28)) for c in (f, q)]; L.append(f); M.append(q)
    if "hew_back" in names: save(o, "hew_back", L, (PX, PY))
    if "hew_front" in names: save(o, "hew_front", M, (PX, PY))


def rip(o: Path, at, names) -> None:
    """From HIT - 0.12. The blade comes out of the gash and up through him; the blood that lay on it is flung on, up and away."""
    T0 = HIT_2 - 0.12; r = np.random.default_rng(64); L, M = [], []; g = Gore(PY + 2, 360.0); tx, _ = at("atk_loose_2", HIT_2 - 0.09); D = Fire(64); D.floor = PY + 5
    for i in range(16): a = math.radians(-112 + 3.4 * i + r.uniform(-4, 4)); v = r.uniform(150, 240); g.add(0.115 + 0.003 * i, r.uniform(0.45, 0.8), PX - 8 + 1.4 * i, PY - 30 - 2.6 * i, v * math.cos(a), v * math.sin(a), r.uniform(1.0, 3.0))
    for _ in range(30): D.add(0.05 + r.uniform(0, 0.03), r.uniform(0.25, 0.5), PX + tx + r.uniform(-4, 22), PY + 2, r.uniform(-90, 60), -r.uniform(20, 100), 2.6, r.uniform(3.5, 6.0), 4, 4)
    rk = [(PX + tx + r.uniform(-4, 20), r.uniform(-90, 50), r.uniform(100, 240), r.uniform(1.2, 3.0), r.uniform(-12, 12)) for _ in range(13)]
    for k in range(54):
        t = k / 60; f, q = Frame(W, H), Frame(W, H); u = t - 0.05; u > 0 and dust(f, D, t)
        for x, vx, vy, s, z in rk:
            y = PY - vy * u + 250 * u * u
            if u > 0 and y < PY + 4: f.rock(x + vx * u, y, z * u, s, 0)
        blade(q, at, "atk_loose_2", T0 + t, HIT_2 - 0.085, HIT_2 + 0.05, PX, PY, 0.13, 0.78, 0.11, 0.62, 65); g.draw(q, t, 0.65); fade(f, max(0, (t - 0.5) / 0.3)); L.append(f); M.append(q)
    if "rip_back" in names: save(o, "rip_back", L, (PX, PY))
    if "rip_front" in names: save(o, "rip_front", M, (PX, PY))


def wound(o: Path, name: str, cuts: list, seed: int, gush: tuple) -> None:
    """On the hero: tears that open, stand for a beat and shut; black blood goes the way the blow went."""
    w, h, px, py = 84, 92, 42, 44; r = np.random.default_rng(seed); g = Gore(None, 330.0); L = []
    for _ in range(12): a = math.radians(r.uniform(*gush)); v = r.uniform(50, 170); g.add(r.uniform(0, 0.05), r.uniform(0.25, 0.46), px + r.uniform(-7, 7), py + r.uniform(-12, 12), v * math.cos(a), v * math.sin(a), r.uniform(0.8, 2.1))
    for k in range(30):
        t = k / 60; f = Frame(w, h); g.draw(f, t, 0.6)
        for i, (x0, y0, x1, y1, wd, bend) in enumerate(cuts):
            u = t - 0.012 * i; q = min(1.0, u / 0.04); z = max(0.0, (u - 0.13) / 0.17)
            if u < 0 or z >= 1: continue
            for m, col in ((1.5, WINE), (1.15, FIRE if u < 0.1 else RED), (0.7, INK), (0.22, LIGHT if u < 0.07 else INK)):
                for j in range(40):
                    v, v2 = j / 40, (j + 1) / 40
                    if v > q: break
                    P = [(px + x0 + (x1 - x0) * c + bend * math.sin(math.pi * c), py + y0 + (y1 - y0) * c) for c in (v, v2)]; ww = wd * m * math.sin(math.pi * (v + 0.012)) ** 0.7 * (1 - z) * (0.75 + 0.5 * FINE[j * 3 % 128, seed % 128]); ww > 0.5 and f.line(*P[0], *P[1], ww, ww, col)
        L.append(f)
    save(o, name, L, (px, py))


if __name__ == "__main__":
    o, rig = Path(sys.argv[1]), Path(sys.argv[2]); names = sys.argv[3:] or ["kick", "hew_back", "hew_front", "rip_back", "rip_front", "cloven", "ripped"]; at = stage(rig, body)
    if "kick" in names: kick(o)
    if any(x.startswith("hew") for x in names): hew(o, at, names)
    if any(x.startswith("rip_") for x in names): rip(o, at, names)
    if "cloven" in names: wound(o, "cloven", [(12, -32, -12, 32, 11.0, 4)], 66, (100, 240))
    if "ripped" in names: wound(o, "ripped", [(-15, 28, 13, -30, 8.0, 5)], 67, (240, 320))
