"""His heels push off (kick), and where he stands during Broken Loose (body). The attack itself is maul.py since Task 20.183. Usage: python -I loose.py <vfx dir> <rig dir>"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rig" / "tools"))
from given_loose import HIT_1, UP_AT  # noqa: E402
from world import SPAN, Fire, Frame, dust, fade, save  # noqa: E402

REACH = 235.0 / 4.96


def body(clip, t): return REACH if clip.endswith("2") else SPAN + (REACH - SPAN) * max(0.0, min(1.0, (t - UP_AT) / (HIT_1 - UP_AT)))


def kick(o: Path) -> None:
    r = np.random.default_rng(61); w, h, px, py, n = 96, 44, 48, 36, 32; F = Fire(61); F.floor = py + 2; L = []; rk = [(r.uniform(-20, 105), r.uniform(40, 125), r.uniform(1.0, 2.4), r.uniform(-12, 12)) for _ in range(10)]
    for _ in range(28): v = r.uniform(30, 160); s = 1 if r.random() < 0.8 else -0.6; F.add(r.uniform(0, 0.03), r.uniform(0.2, 0.44), px + r.uniform(-6, 8), py, s * v, -r.uniform(4, 38), 2.4, r.uniform(3.2, 5.2), 0, 5)
    for k in range(n):
        t = k / 60; f = Frame(w, h); dust(f, F, t)
        for vx, vy, s, z in rk: y = py - vy * t + 260 * t * t; y < py + 2 and f.rock(px + vx * t, y, z * t, s, 0)
        fade(f, max(0, (t - 0.32) / 0.2)); L.append(f)
    save(o, "kick", L, (px, py))


if __name__ == "__main__": kick(Path(sys.argv[1]))
